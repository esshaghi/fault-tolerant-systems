"""ftsys - teaching toolkit for the Fault-Tolerant Systems course."""
from .ctmc import CTMC
from .models import get_models, ALL_MODELS

__all__ = ["CTMC", "get_models", "ALL_MODELS"]
__version__ = "0.1.0"
