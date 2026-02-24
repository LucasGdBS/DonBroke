"""AI Models for DonBroke.

This module contains implementations of various AI models that can be used
with the DonBroke decorator for automatic code fixing.

Available models:
- Gemini: Google's Gemini AI model implementation
"""

from .generic_model import GenericModel
from .gemini import Gemini

__all__ = ["GenericModel", "Gemini"]