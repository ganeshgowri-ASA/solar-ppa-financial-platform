"""Utility functions for Solar PPA Financial Platform."""

import os
import yaml
import logging
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to configuration file

    Returns:
        Dictionary containing configuration
    """
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Configuration loaded from {config_path}")
        return config
    except Exception as e:
        logger.error(f"Error loading configuration: {e}")
        return {}


def get_env_variable(key: str, default: Optional[str] = None) -> Optional[str]:
    """
    Get environment variable value.

    Args:
        key: Environment variable key
        default: Default value if key not found

    Returns:
        Environment variable value or default
    """
    return os.getenv(key, default)


def calculate_area(coordinates: list) -> float:
    """
    Calculate area of polygon using Shoelace formula.

    Args:
        coordinates: List of (lat, lon) tuples

    Returns:
        Area in square meters
    """
    if len(coordinates) < 3:
        return 0.0

    # Convert to numpy array for easier computation
    coords = np.array(coordinates)

    # Shoelace formula
    x = coords[:, 1]
    y = coords[:, 0]

    area = 0.5 * np.abs(
        np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))
    )

    # Convert from degrees² to m² (approximate)
    # 1 degree ≈ 111 km at equator
    area_sqm = area * (111000 ** 2)

    return area_sqm


def convert_area(
    area: float,
    from_unit: str,
    to_unit: str
) -> float:
    """
    Convert area between different units.

    Args:
        area: Area value
        from_unit: Source unit (sqm, acres, hectares)
        to_unit: Target unit (sqm, acres, hectares)

    Returns:
        Converted area value
    """
    # Convert to square meters first
    if from_unit == "sqm":
        area_sqm = area
    elif from_unit == "acres":
        area_sqm = area * 4046.86
    elif from_unit == "hectares":
        area_sqm = area * 10000
    else:
        raise ValueError(f"Unknown unit: {from_unit}")

    # Convert from square meters to target unit
    if to_unit == "sqm":
        return area_sqm
    elif to_unit == "acres":
        return area_sqm * 0.000247105
    elif to_unit == "hectares":
        return area_sqm * 0.0001
    else:
        raise ValueError(f"Unknown unit: {to_unit}")


def haversine_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float
) -> float:
    """
    Calculate distance between two points using Haversine formula.

    Args:
        lat1, lon1: First point coordinates
        lat2, lon2: Second point coordinates

    Returns:
        Distance in kilometers
    """
    R = 6371  # Earth's radius in km

    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(a))

    return R * c


def calculate_sun_position(
    latitude: float,
    longitude: float,
    timestamp: datetime
) -> Tuple[float, float]:
    """
    Calculate sun position (altitude and azimuth) for given location and time.

    Args:
        latitude: Location latitude
        longitude: Location longitude
        timestamp: Date and time

    Returns:
        Tuple of (altitude, azimuth) in degrees
    """
    # Simplified solar position calculation
    # For production use, use pvlib library
    day_of_year = timestamp.timetuple().tm_yday
    hour = timestamp.hour + timestamp.minute / 60.0

    # Declination angle
    declination = 23.45 * np.sin(np.radians(360 * (284 + day_of_year) / 365))

    # Hour angle
    hour_angle = 15 * (hour - 12)

    # Altitude
    altitude = np.degrees(np.arcsin(
        np.sin(np.radians(latitude)) * np.sin(np.radians(declination)) +
        np.cos(np.radians(latitude)) * np.cos(np.radians(declination)) *
        np.cos(np.radians(hour_angle))
    ))

    # Azimuth (simplified)
    azimuth = 180  # Placeholder - use pvlib for accurate calculation

    return altitude, azimuth


def calculate_irradiance(
    ghi: float,
    altitude: float,
    tilt: float,
    azimuth: float
) -> Dict[str, float]:
    """
    Calculate POA irradiance from GHI.

    Args:
        ghi: Global Horizontal Irradiance (W/m²)
        altitude: Sun altitude angle (degrees)
        tilt: Panel tilt angle (degrees)
        azimuth: Panel azimuth angle (degrees)

    Returns:
        Dictionary with irradiance components
    """
    # Simplified calculation - use pvlib for production
    altitude_rad = np.radians(max(0, altitude))
    tilt_rad = np.radians(tilt)

    # Direct and diffuse components (rough estimate)
    dni = ghi * 1.2 if altitude > 0 else 0
    dhi = ghi * 0.3

    # POA irradiance
    cos_incidence = max(0, np.cos(altitude_rad - tilt_rad))
    poa = ghi * cos_incidence

    return {
        "ghi": ghi,
        "dni": dni,
        "dhi": dhi,
        "poa": poa,
    }


def calculate_dc_power(
    irradiance: float,
    temperature: float,
    capacity_kw: float,
    temp_coefficient: float = -0.4
) -> float:
    """
    Calculate DC power output considering temperature.

    Args:
        irradiance: Plane of Array irradiance (W/m²)
        temperature: Module temperature (°C)
        capacity_kw: System capacity (kW)
        temp_coefficient: Temperature coefficient (%/°C)

    Returns:
        DC power output (kW)
    """
    # Power at STC
    power_stc = capacity_kw * (irradiance / 1000)

    # Temperature derating
    temp_loss = temp_coefficient * (temperature - 25) / 100
    power_dc = power_stc * (1 + temp_loss)

    return max(0, power_dc)


def calculate_ac_power(
    dc_power: float,
    inverter_efficiency: float = 0.98
) -> float:
    """
    Calculate AC power from DC power.

    Args:
        dc_power: DC power (kW)
        inverter_efficiency: Inverter efficiency (0-1)

    Returns:
        AC power output (kW)
    """
    return dc_power * inverter_efficiency


def calculate_energy(
    power: float,
    duration_hours: float = 1.0
) -> float:
    """
    Calculate energy from power and duration.

    Args:
        power: Power (kW)
        duration_hours: Duration in hours

    Returns:
        Energy (kWh)
    """
    return power * duration_hours


def calculate_pr(
    actual_energy: float,
    theoretical_energy: float
) -> float:
    """
    Calculate Performance Ratio.

    Args:
        actual_energy: Actual energy production (kWh)
        theoretical_energy: Theoretical energy at STC (kWh)

    Returns:
        Performance Ratio (%)
    """
    if theoretical_energy == 0:
        return 0.0
    return (actual_energy / theoretical_energy) * 100


def calculate_cuf(
    energy_kwh: float,
    capacity_kw: float,
    hours: float = 8760
) -> float:
    """
    Calculate Capacity Utilization Factor (CUF).

    Args:
        energy_kwh: Energy generated (kWh)
        capacity_kw: System capacity (kW)
        hours: Time period in hours

    Returns:
        CUF (%)
    """
    if capacity_kw == 0 or hours == 0:
        return 0.0
    return (energy_kwh / (capacity_kw * hours)) * 100


def create_date_range(
    start_date: datetime,
    end_date: datetime,
    freq: str = 'D'
) -> pd.DatetimeIndex:
    """
    Create date range for time series analysis.

    Args:
        start_date: Start date
        end_date: End date
        freq: Frequency ('D' for daily, 'H' for hourly, 'M' for monthly)

    Returns:
        Pandas DatetimeIndex
    """
    return pd.date_range(start=start_date, end=end_date, freq=freq)


def format_currency(
    amount: float,
    currency: str = "INR",
    decimals: int = 2
) -> str:
    """
    Format currency value.

    Args:
        amount: Amount to format
        currency: Currency code
        decimals: Number of decimal places

    Returns:
        Formatted currency string
    """
    if currency == "INR":
        if amount >= 10000000:  # Crores
            return f"₹{amount/10000000:.{decimals}f} Cr"
        elif amount >= 100000:  # Lakhs
            return f"₹{amount/100000:.{decimals}f} L"
        else:
            return f"₹{amount:,.{decimals}f}"
    else:
        return f"{currency} {amount:,.{decimals}f}"


def format_number(
    number: float,
    decimals: int = 2,
    unit: str = ""
) -> str:
    """
    Format number with unit.

    Args:
        number: Number to format
        decimals: Number of decimal places
        unit: Unit to append

    Returns:
        Formatted string
    """
    formatted = f"{number:,.{decimals}f}"
    if unit:
        formatted += f" {unit}"
    return formatted


def ensure_directory(path: str) -> None:
    """
    Ensure directory exists, create if not.

    Args:
        path: Directory path
    """
    Path(path).mkdir(parents=True, exist_ok=True)


def save_dataframe(
    df: pd.DataFrame,
    filepath: str,
    format: str = 'csv'
) -> None:
    """
    Save DataFrame to file.

    Args:
        df: Pandas DataFrame
        filepath: Output file path
        format: File format ('csv', 'excel', 'json')
    """
    ensure_directory(os.path.dirname(filepath))

    if format == 'csv':
        df.to_csv(filepath, index=False)
    elif format == 'excel':
        df.to_excel(filepath, index=False)
    elif format == 'json':
        df.to_json(filepath, orient='records')
    else:
        raise ValueError(f"Unsupported format: {format}")

    logger.info(f"DataFrame saved to {filepath}")


def load_dataframe(
    filepath: str,
    format: Optional[str] = None
) -> pd.DataFrame:
    """
    Load DataFrame from file.

    Args:
        filepath: Input file path
        format: File format (auto-detected if None)

    Returns:
        Pandas DataFrame
    """
    if format is None:
        format = Path(filepath).suffix[1:]

    if format == 'csv':
        return pd.read_csv(filepath)
    elif format in ['xls', 'xlsx']:
        return pd.read_excel(filepath)
    elif format == 'json':
        return pd.read_json(filepath)
    else:
        raise ValueError(f"Unsupported format: {format}")
