from decouple import config as env
from .logging_config import LoggingConfig


class Settings:
    """Configuration management for the DonBroke application.
    
    This class handles loading and validating configuration values
    from environment variables.
    """
    
    def __init__(self) -> None:
        """Initialize settings and validate required configuration."""
        self._load_config()
        LoggingConfig.configure_debug_level(self.DEBUG)
        self.logger = LoggingConfig.get_logger(__name__)
        self._validate_config()
    
    def _load_config(self) -> None:
        """Load configuration from environment variables."""
        self.GOOGLE_API_KEY: str = env('GOOGLE_API_KEY', cast=str, default='')
        
        # Add other configuration options here as needed
        self.DEBUG: bool = env('DEBUG', cast=bool, default=False)
        self.MAX_RETRIES: int = env('MAX_RETRIES', cast=int, default=5)
        self.FIX_TIMEOUT_SECONDS: float = env('FIX_TIMEOUT_SECONDS', cast=float, default=30.0)
    
    def _validate_config(self) -> None:
        """Validate that required configuration is present."""
        if not self.GOOGLE_API_KEY:
            self.logger.warning(
                "GOOGLE_API_KEY not found in environment variables. "
                "The application may not function correctly."
            )
    
    def is_configured(self) -> bool:
        """Check if all required configuration is present.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        return bool(self.GOOGLE_API_KEY)
