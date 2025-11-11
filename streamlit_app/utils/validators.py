"""
Input validation utilities for the Solar PPA Financial Platform
"""
import re
from typing import Tuple, Optional, Any


def validate_number(
    value: Any,
    min_val: Optional[float] = None,
    max_val: Optional[float] = None,
    allow_zero: bool = True
) -> Tuple[bool, str]:
    """Validate numeric input

    Args:
        value: Value to validate
        min_val: Minimum allowed value
        max_val: Maximum allowed value
        allow_zero: Whether to allow zero values

    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        num = float(value)

        if not allow_zero and num == 0:
            return False, "Value cannot be zero"

        if min_val is not None and num < min_val:
            return False, f"Value must be at least {min_val}"

        if max_val is not None and num > max_val:
            return False, f"Value must be at most {max_val}"

        return True, ""

    except (ValueError, TypeError):
        return False, "Please enter a valid number"


def validate_percentage(value: Any) -> Tuple[bool, str]:
    """Validate percentage input (0-100)

    Args:
        value: Value to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    return validate_number(value, min_val=0, max_val=100)


def validate_coordinates(lat: Any, lon: Any) -> Tuple[bool, str]:
    """Validate geographic coordinates

    Args:
        lat: Latitude value
        lon: Longitude value

    Returns:
        Tuple of (is_valid, error_message)
    """
    lat_valid, lat_msg = validate_number(lat, min_val=-90, max_val=90)
    if not lat_valid:
        return False, f"Latitude error: {lat_msg}"

    lon_valid, lon_msg = validate_number(lon, min_val=-180, max_val=180)
    if not lon_valid:
        return False, f"Longitude error: {lon_msg}"

    return True, ""


def validate_email(email: str) -> Tuple[bool, str]:
    """Validate email address format

    Args:
        email: Email address to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if not email:
        return False, "Email address is required"

    if not re.match(pattern, email):
        return False, "Please enter a valid email address"

    return True, ""


def validate_phone(phone: str) -> Tuple[bool, str]:
    """Validate phone number format

    Args:
        phone: Phone number to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    # Remove common separators
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)

    if not cleaned.isdigit():
        return False, "Phone number should contain only digits"

    if len(cleaned) < 10 or len(cleaned) > 15:
        return False, "Phone number should be 10-15 digits"

    return True, ""


def validate_required(value: Any, field_name: str = "This field") -> Tuple[bool, str]:
    """Validate that a field is not empty

    Args:
        value: Value to validate
        field_name: Name of the field for error message

    Returns:
        Tuple of (is_valid, error_message)
    """
    if value is None or (isinstance(value, str) and not value.strip()):
        return False, f"{field_name} is required"

    return True, ""


def validate_positive_number(value: Any, field_name: str = "Value") -> Tuple[bool, str]:
    """Validate that a number is positive

    Args:
        value: Value to validate
        field_name: Name of the field for error message

    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        num = float(value)
        if num <= 0:
            return False, f"{field_name} must be greater than zero"
        return True, ""
    except (ValueError, TypeError):
        return False, f"{field_name} must be a valid number"


def validate_date_range(start_date, end_date) -> Tuple[bool, str]:
    """Validate that end date is after start date

    Args:
        start_date: Start date
        end_date: End date

    Returns:
        Tuple of (is_valid, error_message)
    """
    if start_date >= end_date:
        return False, "End date must be after start date"

    return True, ""


def validate_file_extension(filename: str, allowed_extensions: list) -> Tuple[bool, str]:
    """Validate file extension

    Args:
        filename: Name of the file
        allowed_extensions: List of allowed extensions (e.g., ['.csv', '.xlsx'])

    Returns:
        Tuple of (is_valid, error_message)
    """
    ext = '.' + filename.split('.')[-1].lower() if '.' in filename else ''

    if ext not in allowed_extensions:
        return False, f"File must be one of: {', '.join(allowed_extensions)}"

    return True, ""


def validate_capacity_range(capacity_kw: float) -> Tuple[bool, str]:
    """Validate solar system capacity

    Args:
        capacity_kw: System capacity in kW

    Returns:
        Tuple of (is_valid, error_message)
    """
    if capacity_kw <= 0:
        return False, "System capacity must be greater than zero"

    if capacity_kw > 50000:  # 50 MW max
        return False, "System capacity exceeds maximum (50,000 kW)"

    return True, ""


def validate_efficiency(efficiency: float) -> Tuple[bool, str]:
    """Validate efficiency percentage

    Args:
        efficiency: Efficiency value (0-100)

    Returns:
        Tuple of (is_valid, error_message)
    """
    if efficiency <= 0 or efficiency > 100:
        return False, "Efficiency must be between 0 and 100%"

    if efficiency > 25:  # Current typical max for solar panels
        return False, "Efficiency seems unrealistic (>25%). Please verify."

    return True, ""


def validate_ppa_rate(rate: float) -> Tuple[bool, str]:
    """Validate PPA rate

    Args:
        rate: PPA rate in $/kWh

    Returns:
        Tuple of (is_valid, error_message)
    """
    if rate <= 0:
        return False, "PPA rate must be greater than zero"

    if rate > 1.0:  # $1/kWh seems too high
        return False, "PPA rate seems unrealistic (>$1/kWh). Please verify."

    return True, ""


def validate_project_lifetime(years: int) -> Tuple[bool, str]:
    """Validate project lifetime

    Args:
        years: Project lifetime in years

    Returns:
        Tuple of (is_valid, error_message)
    """
    if years < 1:
        return False, "Project lifetime must be at least 1 year"

    if years > 50:
        return False, "Project lifetime exceeds typical maximum (50 years)"

    if years < 10:
        return False, "Warning: Project lifetime is unusually short (<10 years)"

    return True, ""


def validate_discount_rate(rate: float) -> Tuple[bool, str]:
    """Validate discount rate

    Args:
        rate: Discount rate as percentage

    Returns:
        Tuple of (is_valid, error_message)
    """
    if rate < 0:
        return False, "Discount rate cannot be negative"

    if rate > 50:
        return False, "Discount rate seems unrealistic (>50%)"

    return True, ""


def validate_all_inputs(inputs: dict, rules: dict) -> Tuple[bool, dict]:
    """Validate multiple inputs against defined rules

    Args:
        inputs: Dictionary of field_name: value pairs
        rules: Dictionary of field_name: validation_function pairs

    Returns:
        Tuple of (all_valid, errors_dict)
    """
    errors = {}

    for field, value in inputs.items():
        if field in rules:
            is_valid, error_msg = rules[field](value)
            if not is_valid:
                errors[field] = error_msg

    return len(errors) == 0, errors
