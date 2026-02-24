"""Custom exceptions for the DonBroke package.

This module defines specific exception types that can be raised
during the auto-fixing process, providing better error handling
and debugging capabilities.
"""


class DonBrokeError(Exception):
    """Base exception class for DonBroke-related errors."""
    
    def __init__(self, message: str, function_name: str = None, attempt: int = None) -> None:
        super().__init__(message)
        self.function_name = function_name
        self.attempt = attempt


class CodeFixError(DonBrokeError):
    """Raised when AI model fails to generate valid code fix."""
    pass


class SyntaxValidationError(DonBrokeError):
    """Raised when generated code fails syntax validation."""
    pass


class FunctionValidationError(DonBrokeError):
    """Raised when fixed function fails execution validation."""
    pass


class MaxRetriesExceededError(DonBrokeError):
    """Raised when maximum retry attempts are exceeded."""
    
    def __init__(self, message: str, function_name: str, max_retries: int, last_error: Exception = None) -> None:
        super().__init__(message, function_name)
        self.max_retries = max_retries
        self.last_error = last_error


class ModelConfigurationError(DonBrokeError):
    """Raised when AI model is not properly configured."""
    pass


class FileUpdateError(DonBrokeError):
    """Raised when source file cannot be updated with fixed code."""
    
    def __init__(self, message: str, file_path: str, function_name: str = None) -> None:
        super().__init__(message, function_name)
        self.file_path = file_path