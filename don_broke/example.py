"""Example of using Donbroke with a custom function to extract price from HTML.

This example demonstrates:
1. Proper configuration setup
2. AI model initialization with custom prompts
3. Function decoration with auto-fixing capabilities
4. Error handling and logging
"""

from bs4 import BeautifulSoup

from settings import Settings
from donbroke import Donbroke
from models.gemini import Gemini
from logging_config import LoggingConfig

# Configure logging
logger = LoggingConfig.get_logger(__name__)

# Using the Settings class to load environment variables, including the Google API key
# Note: This will be moved inside main() function for better structure

SYSTEM_PROMPT = """
You are a Python function repair engine specialized in web scraping.

You will receive:
- The original function source code
- The runtime error traceback  
- The HTML/context used for scraping

Your task:
1. Analyze the error and HTML structure
2. Return ONLY the corrected full function
3. Keep the SAME function name
4. Ensure the function works with the provided HTML structure

Important rules:
- Do NOT add explanations or comments
- Do NOT use markdown formatting
- Do NOT wrap in ``` code blocks
- Do NOT add decorators
- Return valid Python code only
- Focus on correct CSS selectors based on the actual HTML structure
"""


settings = Settings()

if not settings.is_configured():
    logger.error("Configuration validation failed. Please check your environment variables.")

# Setup the AI model with optimized prompt
try:
    gemini = Gemini(
        api_key=settings.GOOGLE_API_KEY,
        system_prompt=SYSTEM_PROMPT,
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
