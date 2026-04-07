from abc import ABC, abstractmethod
from typing import List, Optional
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
from pathlib import Path


class GenericModel(ABC):
    """Abstract base class for AI models used in code fixing.
    
    This class defines the interface that all AI models must implement
    to be used with the Donbroke decorator.
    """

    def __init__(self, system_prompt: Optional[str|Path] = None, api_key: Optional[str] = None, model_name: str = "") -> None:
        """Initialize the model.
        
        Args:
            system_prompt: System prompt to configure model behavior
            api_key: API key for the model service
            model_name: Name/identifier of the specific model to use
        """
        if system_prompt and isinstance(system_prompt, Path):
            system_prompt = system_prompt.read_text()
        self.system_prompt = system_prompt
        self.api_key = api_key
        self.model_name = model_name
        
    @property
    @abstractmethod
    def model(self):
        """The underlying model instance. Must be implemented by subclasses."""
        pass

    def generate_response(self, prompt: str, timeout_seconds: Optional[float] = None) -> str:
        """Generate a response from the AI model.
        
        Args:
            prompt: The user prompt to send to the model
            timeout_seconds: Optional request timeout in seconds
            
        Returns:
            The model's response as a string
        """
        messages = self._prepare_messages(prompt)
        invoke_kwargs = {}
        if timeout_seconds is not None:
            invoke_kwargs["timeout"] = timeout_seconds

        response = self.model.invoke(messages, **invoke_kwargs)
        return self._extract_response_content(response)
    
    def _prepare_messages(self, prompt: str) -> List[BaseMessage]:
        """Prepare the message list for the model.
        
        Args:
            prompt: The user prompt
            
        Returns:
            List of messages for the model
        """
        messages = []

        if self.system_prompt:
            messages.append(SystemMessage(content=self.system_prompt))

        messages.append(HumanMessage(content=prompt))
        return messages
    
    def _extract_response_content(self, response) -> str:
        """Extract text content from model response.
        
        Args:
            response: Raw response from the model
            
        Returns:
            Extracted text content
        """
        if hasattr(response, 'content'):
            if isinstance(response.content, list):
                return "\n".join(
                    block["text"]
                    for block in response.content
                    if isinstance(block, dict) and block.get("type") == "text"
                )
            return response.content
        return str(response)

    def fix_code(
        self,
        code: str,
        error: str,
        context: str,
        timeout_seconds: Optional[float] = None,
    ) -> str:
        """Fix failing code using the AI model.
        
        Args:
            code: The failing function source code
            error: The error traceback/message
            context: Additional context (e.g., HTML soup)
            timeout_seconds: Optional request timeout in seconds
            
        Returns:
            Fixed code from the model
        """
        prompt = self._build_fix_prompt(code, error, context)
        return self.generate_response(prompt, timeout_seconds=timeout_seconds)
    
    def _build_fix_prompt(self, code: str, error: str, context: str) -> str:
        """Build the prompt for code fixing.
        
        Args:
            code: The failing code
            error: The error message
            context: Additional context
            
        Returns:
            Formatted prompt string
        """
        return f"""
The code is:
{code}

The static soup:
{context}

Please fix the code to solve this error:
{error}
"""