"""
Core utilities and shared components for Solar PPA Financial Platform.

This package provides foundational functionality used across all modules:
- Database operations and ORM models
- Configuration management
- Logging utilities
- Common constants and enumerations
- Shared utility functions
"""

from core.constants import (
    AREA_UNITS,
    CONVERSION_FACTORS,
    DEFAULT_MAP_CENTER,
    DEFAULT_ZOOM,
)
from core.database import Database, get_database
from core.utils import (
    format_area,
    load_config,
    setup_logging,
    validate_coordinates,
)

__version__ = "1.0.0"
__author__ = "ganeshgowri-ASA"

__all__ = [
    # Constants
    "AREA_UNITS",
    "CONVERSION_FACTORS",
    "DEFAULT_MAP_CENTER",
    "DEFAULT_ZOOM",
    # Database
    "Database",
    "get_database",
    # Utils
    "format_area",
    "load_config",
    "setup_logging",
    "validate_coordinates",
]
