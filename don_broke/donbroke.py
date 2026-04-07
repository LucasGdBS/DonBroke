from datetime import datetime
from functools import wraps
import traceback
import inspect
from typing import Any, Callable, Optional, Union
from .models.generic_model import GenericModel
import textwrap
import ast
from pathlib import Path

from .exceptions import (
    CodeFixError, 
    SyntaxValidationError, 
    FunctionValidationError,
    MaxRetriesExceededError,
    FileUpdateError
)
from .logging_config import LoggingConfig
from .settings import Settings


class Donbroke:
    """Auto-fixing decorator for Python functions using AI models.
    
    This decorator monitors function execution and automatically fixes
    failing functions using LLM models when errors occur.
    
    Args:
        model: The LLM model to use for fixing code
        max_retries: Maximum number of fix attempts (default: 5)
        
    Example:
        >>> gemini = Gemini(api_key="your_key")
        >>> donbroke = Donbroke(model=gemini)
        >>> @donbroke(override=True)
        ... def extract_price(soup):
        ...     return soup.select_one(".price").text.strip()
    """
    
    _settings = Settings()
    DEFAULT_MAX_RETRIES = _settings.MAX_RETRIES
    DEFAULT_FIX_TIMEOUT_SECONDS = _settings.FIX_TIMEOUT_SECONDS
    MAX_CONTEXT_LENGTH = 8000
    
    def __init__(
        self,
        model: GenericModel,
        max_retries: int = DEFAULT_MAX_RETRIES,
        fix_timeout_seconds: float = DEFAULT_FIX_TIMEOUT_SECONDS,
    ) -> None:
        if max_retries < 1:
            raise ValueError("max_retries must be at least 1")
        if fix_timeout_seconds < 0:
            raise ValueError("fix_timeout_seconds must be non-negative")
            
        self.llm_model = model
        self.max_retries = max_retries
        self.fix_timeout_seconds = fix_timeout_seconds
        self.logger = LoggingConfig.get_logger(__name__)
    
    def _validate_syntax(self, code: str, expected_name: str) -> bool:
        """Validate that the code has correct syntax and contains the expected function.
        
        Args:
            code: The Python code to validate
            expected_name: The expected function name
            
        Returns:
            True if syntax is valid and function exists, False otherwise
        """
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            self.logger.warning(f"Syntax error in generated code: {e}")
            return False

        # Ensure that there is a FunctionDef with the expected name
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name == expected_name:
                return True

        self.logger.warning(f"Function '{expected_name}' not found in generated code")
        return False

    def _validate_code(self, func: Callable, args: tuple, kwargs: dict) -> Any:
        """Validate that the fixed function executes correctly.
        
        Args:
            func: The function to validate
            args: Positional arguments for the function
            kwargs: Keyword arguments for the function
            
        Returns:
            The function result if validation passes
            
        Raises:
            RuntimeError: If function execution fails
            ValueError: If function returns invalid result
        """
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            self.logger.error(f"Function execution failed during validation: {e}")
            raise RuntimeError(f"Function execution failed during validation: {e}")

        if result is None:
            raise ValueError("Validation failed: function returned None")

        if isinstance(result, str) and result.strip() == "":
            raise ValueError("Validation failed: function returned empty string")

        return result
        

    def _extract_function_def_only(self, text: str) -> str:
        """Extract only the function definition from the AI-generated text.
        
        Args:
            text: Text containing the function definition
            
        Returns:
            The extracted function definition
        """
        text = self._extract_code(text)
        
        lines = text.strip().splitlines()
        
        def_index = None
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("def "):
                def_index = i
                break
        
        if def_index is not None:
            function_lines = lines[def_index:]
            return "\n".join(function_lines).strip()
        
        return text.strip()

    def _compose_replacement_function(self, old_source: str, new_function_def: str) -> str:
        """Compose the complete replacement function preserving decorators."""
        old_source_lines = old_source.splitlines()

        # Preserve decorators from the currently tracked source.
        decorator_lines = []
        for line in old_source_lines:
            if line.strip().startswith("@") or line.strip() == "":
                decorator_lines.append(line)
            elif line.strip().startswith("def "):
                break

        return "\n".join(decorator_lines) + "\n" + new_function_def

    def _replace_function_in_file(self, file_path: str, old_source: str, new_function_def: str) -> bool:
        """Replace a function in the source file with the corrected version.
        
        Args:
            file_path: Path to the source file
            old_source: Original function source code
            new_function_def: New function definition
            
        Returns:
            True if replacement was successful
            
        Raises:
            ValueError: If original function source not found
            IOError: If file operations fail
        """
        try:
            file_path_obj = Path(file_path)
            original_code = file_path_obj.read_text(encoding="utf-8")
        except IOError as e:
            self.logger.error(f"Failed to read file {file_path}: {e}")
            raise

        if old_source not in original_code:
            raise ValueError(f"Original function source not found in file: {file_path}")

        new_complete_function = self._compose_replacement_function(old_source, new_function_def)
        updated_code = original_code.replace(old_source, new_complete_function)

        try:
            file_path_obj.write_text(updated_code, encoding="utf-8")
            self.logger.info(f"Successfully updated function in {file_path}")
            return True
        except IOError as e:
            self.logger.error(f"Failed to write to file {file_path}: {e}")
            raise FileUpdateError(str(e), file_path, new_function_def)
    
    def _save_function_history(self, file_path: str, func_name: str, source_code: str) -> None:
        """Save a copy of the original function source code to a history directory.
        
        Args:
            file_path: Path to the original source file
            func_name: Name of the function being saved
            source_code: The original function source code
            
        Raises:
            IOError: If file operations fail
        """
        history_dir = Path("function_history")
        history_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        history_file_name = f"{func_name}_{timestamp}.py"
        history_file_path = history_dir / history_file_name

        try:
            history_file_path.write_text(source_code, encoding="utf-8")
            self.logger.info(f"Saved function history to {history_file_path}")
        except IOError as e:
            self.logger.error(f"Failed to save function history: {e}")
            raise IOError(f"Failed to save function history: {e}")

    def _extract_code(self, text: str) -> str:
        """Extract Python code from text that may contain markdown or other formatting.
        
        Args:
            text: Text that may contain code blocks
            
        Returns:
            Extracted Python code
        """
        # Handle markdown code blocks
        if "```" in text:
            parts = text.split("```")
            for part in parts:
                if "def " in part:
                    text = part
                    break

        lines = text.strip().splitlines()

        # Find the start of the function (could have decorators)
        start_index = None
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("@") or stripped.startswith("def "):
                start_index = i
                break

        if start_index is not None:
            lines = lines[start_index:]

        return "\n".join(lines).strip()
    
    def _strip_decorators(self, code: str) -> str:
        """Remove decorators from function code.
        
        Args:
            code: Function code that may contain decorators
            
        Returns:
            Function code without decorators
        """
        text = self._extract_code(code)

        index = text.find("def ")
        if index != -1:
            text = text[index:]

        return text.strip()
    
    def __call__(self, func: Optional[Callable] = None, *, override: bool = False) -> Union[Callable, Callable[[Callable], Callable]]:
        """Make the class callable as a decorator.
        
        Args:
            func: Function to decorate (when used as @donbroke)
            override: Whether to update the original file with fixed code
            
        Returns:
            Decorated function or decorator
        """
        if callable(func):
            return self._decorate(func, override=False)
        
        def decorator(real_func: Callable) -> Callable:
            return self._decorate(real_func, override=override)

        return decorator
    
    def _decorate(self, func: Callable, override: bool) -> Callable:
        """Create the actual decorator wrapper for a function.
        
        Args:
            func: Function to wrap
            override: Whether to update the source file with fixes
            
        Returns:
            Wrapped function
        """
        # Keep a stable source snapshot. After func.__code__ is replaced, inspect.getsource
        # may no longer resolve only this function block.
        tracked_file_path = inspect.getsourcefile(func)
        tracked_source = inspect.getsource(func)

        @wraps(func)
        def wrapper(*args, **kwargs):
            nonlocal tracked_source
            attempts = 0
            result = None

            while attempts < self.max_retries:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempts += 1
                    self.logger.warning(f"Function {func.__name__} failed (attempt {attempts}): {e}")

                    if attempts >= self.max_retries:
                        self.logger.error(f"Max retries ({self.max_retries}) reached for {func.__name__}")
                        raise MaxRetriesExceededError(
                            f"Failed to fix function {func.__name__} after {self.max_retries} attempts",
                            func.__name__,
                            self.max_retries,
                            e
                        )

                    try:
                        result, updated_source = self._attempt_fix(
                            func,
                            args,
                            kwargs,
                            attempts,
                            override,
                            tracked_source,
                            tracked_file_path,
                        )
                        tracked_source = updated_source
                        if result is not None:
                            break
                    except Exception as fix_error:
                        self.logger.warning(f"Fix attempt {attempts} failed: {fix_error}")
                        continue
            
            return result
        return wrapper

    def _attempt_fix(
        self,
        func: Callable,
        args: tuple,
        kwargs: dict,
        attempt: int,
        override: bool,
        current_source: str,
        file_path: Optional[str],
    ) -> tuple[Any, str]:
        """Attempt to fix a failing function using the AI model.
        
        Args:
            func: The failing function
            args: Function arguments 
            kwargs: Function keyword arguments
            attempt: Current attempt number
            override: Whether to update the source file
            current_source: Current tracked function source
            file_path: Source file path for the function
            
        Returns:
            Tuple with function result and updated tracked source
            
        Raises:
            Various exceptions if fix fails
        """
        self.logger.info(f"Attempting to fix function {func.__name__} (attempt {attempt})")
        
        # Gather context for the AI model
        source = current_source
        error_traceback = traceback.format_exc()
        context = str(args[0])[:self.MAX_CONTEXT_LENGTH] if args else ""

        # Get AI-generated fix
        timeout_seconds = self.fix_timeout_seconds if self.fix_timeout_seconds > 0 else None
        new_source = self.llm_model.fix_code(
            code=source,
            error=error_traceback,
            context=context,
            timeout_seconds=timeout_seconds,
        )

        new_function_def = self._extract_function_def_only(new_source)
        self.logger.debug(f"Generated new function definition:\n{new_function_def}")

        # Validate the generated code
        if not self._validate_syntax(new_function_def, func.__name__):
            raise SyntaxValidationError(
                "Generated code failed syntax validation",
                func.__name__, 
                attempt
            )

        # Execute and test the new function
        namespace = {}
        try:
            code_obj = compile(new_function_def, file_path, "exec")
            exec(code_obj, func.__globals__, namespace)
        except Exception as e:
            raise CodeFixError(
                f"Failed to execute generated code: {e}",
                func.__name__,
                attempt
            )
        
        if func.__name__ not in namespace:
            raise CodeFixError(
                f"Function {func.__name__} not found in generated code",
                func.__name__,
                attempt
            )
            
        new_func = namespace[func.__name__]

        try:
            result = self._validate_code(new_func, args, kwargs)
        except Exception as e:
            raise FunctionValidationError(
                f"Generated function failed validation: {e}",
                func.__name__,
                attempt
            )
        
        # Update the original function
        func.__code__ = new_func.__code__

        # Optionally update the source file
        formatted_function_def = textwrap.dedent(new_function_def)
        updated_source = self._compose_replacement_function(source, formatted_function_def)

        if override and file_path:
            try:
                self._save_function_history(file_path, func.__name__, source)
                self._replace_function_in_file(file_path, source, formatted_function_def)
            except Exception as e:
                # Don't fail the entire operation if file update fails
                self.logger.warning(f"Could not update function in file: {e}")
                # Optionally raise a specific exception if file updates are critical
                # raise FileUpdateError(str(e), file_path, func.__name__)

        self.logger.info(f"Successfully fixed function {func.__name__}")
        return result, updated_source
