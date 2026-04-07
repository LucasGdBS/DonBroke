import pytest
from bs4 import BeautifulSoup

from don_broke.donbroke import Donbroke
from don_broke.models.gemini import Gemini
from don_broke.settings import Settings
from don_broke.logging_config import LoggingConfig
from pathlib import Path

# Configure logging
logger = LoggingConfig.get_logger(__name__)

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
    logger.debug(f"Gemini system prompt: {gemini.system_prompt}")
except Exception as e:
    logger.error(f"Failed to initialize Gemini model: {e}")

donbroke = Donbroke(
    model=gemini
)

@pytest.fixture
def load_page_soup():
    def _load_page_soup(page_name):
        with open(f'tests/pages/{page_name}', "r", encoding="utf-8") as f:
            html_content = f.read()
        return BeautifulSoup(html_content, "html.parser")
    return _load_page_soup

@pytest.fixture
def extract_ear_phone_price():
    @donbroke
    def _extract_ear_phone_price(soup: BeautifulSoup):
        """Extract ear phone price from HTML using BeautifulSoup."""
        # This selector is intentionally wrong to trigger the auto-fixing mechanism
        product_cards = soup.select(".product-cards")
        for card in product_cards:
            product_name = card.select_one(".product-name").text.strip()
            if "Fone de Ouvido Bluetooth ANC Pro Max".lower() in product_name.lower():
                price = card.select_one(".product-price").text.strip()
                return price
        raise ValueError("Price not found for the specified product.")
    return _extract_ear_phone_price