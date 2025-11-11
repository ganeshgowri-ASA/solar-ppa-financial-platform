"""
Shared utility functions for the Solar PPA Financial Platform.

This module provides common utility functions used across different modules
for configuration loading, logging setup, data formatting, and validation.
"""

import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import yaml
from loguru import logger

from core.constants import (
    CONVERSION_FACTORS,
    UNIT_DISPLAY_NAMES,
    ValidationLimits,
)


def load_config(config_file: str = "config/app_settings.yaml") -> Dict[str, Any]:
    """
    Load configuration from YAML file.

    Args:
        config_file: Path to configuration file

    Returns:
        Dictionary containing configuration settings

    Raises:
        FileNotFoundError: If configuration file doesn't exist
        yaml.YAMLError: If configuration file is invalid
    """
    config_path = Path(config_file)
    
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_file}")
    
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        return config or {}
    except yaml.YAMLError as e:
        logger.error(f"Error parsing configuration file: {e}")
        raise


def load_api_keys(keys_file: str = "config/api_keys.yaml") -> Dict[str, Any]:
    """
    Load API keys from YAML file.

    Args:
        keys_file: Path to API keys file

    Returns:
        Dictionary containing API keys

    Raises:
        FileNotFoundError: If API keys file doesn't exist
    """
    keys_path = Path(keys_file)
    
    if not keys_path.exists():
        logger.warning(f"API keys file not found: {keys_file}")
        return {}
    
    try:
        with open(keys_path, "r", encoding="utf-8") as f:
            keys = yaml.safe_load(f)
        return keys or {}
    except yaml.YAMLError as e:
        logger.error(f"Error parsing API keys file: {e}")
        return {}


def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    rotation: str = "10 MB",
    retention: str = "30 days",
) -> None:
    """
    Configure logging with loguru.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (None for console only)
        rotation: Log rotation size
        retention: Log retention period
    """
    # Remove default handler
    logger.remove()
    
    # Add console handler
    logger.add(
        sys.stderr,
        level=log_level,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
        colorize=True,
    )
    
    # Add file handler if specified
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.add(
            log_file,
            level=log_level,
            format=(
                "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
                "{name}:{function}:{line} - {message}"
            ),
            rotation=rotation,
            retention=retention,
            compression="zip",
        )
    
    logger.info(f"Logging configured at level: {log_level}")


def validate_coordinates(
    latitude: float, longitude: float
) -> Tuple[bool, Optional[str]]:
    """
    Validate geographic coordinates.

    Args:
        latitude: Latitude value
        longitude: Longitude value

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(latitude, (int, float)) or not isinstance(
        longitude, (int, float)
    ):
        return False, "Coordinates must be numeric values"
    
    if not (ValidationLimits.MIN_LATITUDE <= latitude <= ValidationLimits.MAX_LATITUDE):
        return (
            False,
            f"Latitude must be between {ValidationLimits.MIN_LATITUDE} "
            f"and {ValidationLimits.MAX_LATITUDE}",
        )
    
    if not (
        ValidationLimits.MIN_LONGITUDE <= longitude <= ValidationLimits.MAX_LONGITUDE
    ):
        return (
            False,
            f"Longitude must be between {ValidationLimits.MIN_LONGITUDE} "
            f"and {ValidationLimits.MAX_LONGITUDE}",
        )
    
    return True, None


def convert_area(area_sqm: float, to_unit: str) -> float:
    """
    Convert area from square meters to specified unit.

    Args:
        area_sqm: Area in square meters
        to_unit: Target unit (sqm, sqft, acres, hectares)

    Returns:
        Converted area value

    Raises:
        ValueError: If unit is not supported
    """
    if to_unit not in CONVERSION_FACTORS:
        raise ValueError(f"Unsupported unit: {to_unit}")
    
    return area_sqm / CONVERSION_FACTORS[to_unit]


def format_area(area_sqm: float, unit: str, decimals: int = 2) -> str:
    """
    Format area value with unit label.

    Args:
        area_sqm: Area in square meters
        unit: Display unit
        decimals: Number of decimal places

    Returns:
        Formatted area string
    """
    try:
        converted = convert_area(area_sqm, unit)
        unit_name = UNIT_DISPLAY_NAMES.get(unit, unit)
        return f"{converted:,.{decimals}f} {unit_name}"
    except ValueError:
        return f"{area_sqm:,.{decimals}f} m²"


def ensure_directory(directory: str) -> Path:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        directory: Directory path

    Returns:
        Path object for the directory
    """
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_project_root() -> Path:
    """
    Get the project root directory.

    Returns:
        Path to project root
    """
    return Path(__file__).parent.parent


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning default if denominator is zero.

    Args:
        numerator: Numerator value
        denominator: Denominator value
        default: Default value to return if division by zero

    Returns:
        Result of division or default value
    """
    try:
        if denominator == 0:
            return default
        return numerator / denominator
    except (TypeError, ZeroDivisionError):
        return default


def truncate_string(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """
    Truncate string to maximum length with suffix.

    Args:
        text: Text to truncate
        max_length: Maximum length including suffix
        suffix: Suffix to append if truncated

    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def format_number(value: float, decimals: int = 2, thousands_sep: str = ",") -> str:
    """
    Format number with thousands separator and decimal places.

    Args:
        value: Number to format
        decimals: Number of decimal places
        thousands_sep: Thousands separator character

    Returns:
        Formatted number string
    """
    format_str = f"{{:,.{decimals}f}}"
    formatted = format_str.format(value)
    
    if thousands_sep != ",":
        formatted = formatted.replace(",", thousands_sep)
    
    return formatted


def parse_bool(value: Any) -> bool:
    """
    Parse boolean value from various input types.

    Args:
        value: Value to parse

    Returns:
        Boolean value
    """
    if isinstance(value, bool):
        return value
    
    if isinstance(value, str):
        return value.lower() in ("true", "yes", "1", "on")
    
    return bool(value)


def get_file_size_mb(file_path: str) -> float:
    """
    Get file size in megabytes.

    Args:
        file_path: Path to file

    Returns:
        File size in MB
    """
    try:
        size_bytes = os.path.getsize(file_path)
        return size_bytes / (1024 * 1024)
    except OSError:
        return 0.0


def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """
    Recursively merge two dictionaries.

    Args:
        dict1: First dictionary
        dict2: Second dictionary (takes precedence)

    Returns:
        Merged dictionary
    """
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
    
    return result
