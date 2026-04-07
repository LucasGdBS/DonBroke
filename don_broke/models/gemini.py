from typing import Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from .generic_model import GenericModel
from pathlib import Path

class Gemini(GenericModel):
    """Gemini AI model implementation for code fixing.
    
    This class provides integration with Google's Gemini AI model
    through the LangChain interface.
    """
    
    def __init__(
        self, 
        system_prompt: Optional[str|Path] = None, 
        api_key: Optional[str] = None, 
        model_name: str = "gemini-2.5-flash",
        timeout_seconds: Optional[float] = None,
    ) -> None:
        """Initialize the Gemini model.
        
        Args:
            system_prompt: System prompt for the model
            api_key: Google AI API key
            model_name: Specific Gemini model to use
            timeout_seconds: Optional request timeout in seconds
        """
        super().__init__(system_prompt, api_key, model_name)
        
        self._model = ChatGoogleGenerativeAI(
            model=model_name, 
            temperature=0.7, 
            max_output_tokens=4096, 
            api_key=api_key,
            timeout=timeout_seconds,
        )
    
    @property
    def model(self) -> ChatGoogleGenerativeAI:
        """Get the underlying Gemini model instance."""
        return self._model
