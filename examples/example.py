"""Example of using Donbroke with a custom function to extract price from HTML.

This example demonstrates:
1. Proper configuration setup
2. AI model initialization with custom prompts
3. Function decoration with auto-fixing capabilities
4. Error handling and logging
"""

from bs4 import BeautifulSoup

from pathlib import Path

from don_broke.settings import Settings
from don_broke.donbroke import Donbroke
from don_broke.models.gemini import Gemini
from don_broke.logging_config import LoggingConfig

# Configure logging
logger = LoggingConfig.get_logger(__name__)

# Using the Settings class to load environment variables, including the Google API key
# Note: This will be moved inside main() function for better structure
settings = Settings()

if not settings.is_configured():
    logger.error("Configuration validation failed. Please check your environment variables.")

# Setup the AI model with optimized prompt
try:
    gemini = Gemini(
        api_key=settings.GOOGLE_API_KEY,
        system_prompt=Path("prompts/scraping_prompt.md"),
        model_name="gemini-2.5-flash-lite"
    )
    logger.debug("Gemini model initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Gemini model: {e}")

# Create the auto-fixing decorator
donbroke = Donbroke(
    model=gemini
)

# The auto-fixing decorator will be applied to this function
# The function intentionally has a wrong selector to demonstrate the repair process
@donbroke(override=True)
def extract_price(soup: BeautifulSoup):
    """Extract price from HTML using BeautifulSoup.
    
    Args:
        soup: BeautifulSoup object with parsed HTML
        
    Returns:
        Extracted price text or None if not found
        
    Note:
        This function intentionally looks for the wrong class (.price instead of .new-price)
        to trigger an error and demonstrate the auto-repair functionality.
    """
    
    # Intentionally wrong selector to trigger auto-fix
    return soup.select_one(".price").text.strip()

# Example HTML with price information
html = """
<html>
    <body>
        <span class="new-price">R$ 199</span>
    </body>
</html>
"""

# Parse HTML
soup = BeautifulSoup(html, "html.parser")

# Demonstrate auto-fixing functionality
result = extract_price(soup)
print(result)
