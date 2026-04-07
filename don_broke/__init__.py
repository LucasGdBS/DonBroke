"""DonBroke: Auto-fixing decorator for Python functions using AI.

This package provides an intelligent decorator that automatically fixes
failing functions using AI models, particularly useful for web scraping
and data extraction tasks.

Example:
    >>> from don_broke.donbroke import Donbroke
    >>> from don_broke.models.gemini import Gemini
    >>> 
    >>> # Setup AI model
    >>> gemini = Gemini(api_key="your_key")
    >>> donbroke = Donbroke(model=gemini)
    >>> 
    >>> # Decorate your function
    >>> @donbroke(override=True)
    ... def extract_data(soup):
    ...     return soup.select_one(".data").text.strip()
"""

from .donbroke import Donbroke
from .settings import Settings
from .models.gemini import Gemini
__all__ = ["Donbroke", "Settings", "Gemini"]

__version__ = "0.1.0"
__author__ = "LucasGdBs"
__email__ = "lgbs@cesar.school"

__all__ = ["Donbroke", "Settings"]