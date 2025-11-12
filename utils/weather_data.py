"""
Weather data utilities and simulations
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List
from utils.config import MONTHLY_AVG_SOLAR_RADIATION


def generate_monthly_weather_data(
    latitude: float,
    longitude: float,
    year: int = 2024
) -> Dict[int, Dict[str, float]]:
    """
    Generate synthetic monthly weather data based on location

    Args:
        latitude: Site latitude
        longitude: Site longitude
        year: Year for data generation

    Returns:
        Dictionary with monthly weather statistics
    """
    monthly_data = {}

    # Latitude adjustment factor for solar radiation
    lat_factor = 1.0 + (abs(latitude) - 35) * 0.01

    for month in range(1, 13):
        # Base solar radiation from config, adjusted for latitude
        base_radiation = MONTHLY_AVG_SOLAR_RADIATION[month] * lat_factor

        # Add some realistic variation
        radiation = base_radiation * np.random.uniform(0.9, 1.1)

        # Temperature estimation (simplified model)
        # Warmer in summer months, cooler in winter
        if latitude >= 0:  # Northern hemisphere
            temp_base = 15 + 15 * np.sin(np.pi * (month - 3) / 6)
        else:  # Southern hemisphere
            temp_base = 15 + 15 * np.sin(np.pi * (month - 9) / 6)

        avg_temp = temp_base + np.random.uniform(-2, 2)

        # Cloud cover estimation (inverse relationship with radiation)
        cloud_cover = (1 - radiation / (base_radiation * 1.1)) * 100

        # Precipitation (more in winter for northern hemisphere)
        precip_factor = 1 - abs(np.sin(np.pi * (month - 1) / 6))
        precipitation_mm = 50 + 50 * precip_factor + np.random.uniform(-10, 10)

        monthly_data[month] = {
            'solar_radiation_kwh_m2_day': radiation,
            'avg_temperature_c': avg_temp,
            'cloud_cover_percent': cloud_cover,
            'precipitation_mm': precipitation_mm,
            'peak_sun_hours': radiation / 1.0  # Approximate conversion
        }

    return monthly_data


def generate_daily_weather_profile(
    month: int,
    monthly_avg_radiation: float,
    num_days: int = 30
) -> pd.DataFrame:
    """
    Generate daily weather profile for a month

    Args:
        month: Month number (1-12)
        monthly_avg_radiation: Monthly average solar radiation
        num_days: Number of days to generate

    Returns:
        DataFrame with daily weather data
    """
    dates = pd.date_range(
        start=datetime(2024, month, 1),
        periods=num_days,
        freq='D'
    )

    daily_data = []

    for i, date in enumerate(dates):
        # Add day-to-day variation
        radiation = monthly_avg_radiation * np.random.uniform(0.7, 1.3)

        # Simulate weather patterns (some correlation between days)
        if i > 0 and np.random.random() < 0.3:
            # 30% chance of similar weather to previous day
            radiation = daily_data[-1]['radiation'] * np.random.uniform(0.9, 1.1)

        # Temperature variation
        temp = 15 + 15 * np.sin(np.pi * (month - 3) / 6) + np.random.uniform(-5, 5)

        # Cloud cover (inversely related to radiation)
        max_radiation = monthly_avg_radiation * 1.3
        cloud_cover = (1 - radiation / max_radiation) * 100

        daily_data.append({
            'date': date,
            'radiation': radiation,
            'temperature': temp,
            'cloud_cover': cloud_cover
        })

    return pd.DataFrame(daily_data)


def calculate_weather_impact_on_production(
    weather_data: Dict[int, Dict[str, float]],
    base_production: float
) -> Dict[int, float]:
    """
    Calculate monthly production adjustments based on weather

    Args:
        weather_data: Monthly weather data dictionary
        base_production: Base monthly production (kWh)

    Returns:
        Dictionary of monthly adjusted production values
    """
    adjusted_production = {}

    for month, data in weather_data.items():
        # Radiation impact (primary factor)
        radiation_factor = data['solar_radiation_kwh_m2_day'] / 5.0  # Normalize to ~5 kWh/m²/day

        # Temperature impact (panels lose efficiency in heat)
        # Optimal temperature around 25°C
        temp_deviation = abs(data['avg_temperature_c'] - 25)
        temp_factor = 1.0 - (temp_deviation * 0.004)  # 0.4% loss per degree deviation

        # Cloud cover impact (already reflected in radiation, but add small additional factor)
        cloud_factor = 1.0 - (data['cloud_cover_percent'] / 100) * 0.1

        # Combined impact
        total_factor = radiation_factor * temp_factor * cloud_factor

        adjusted_production[month] = base_production * total_factor

    return adjusted_production


def estimate_annual_weather_variability(
    location_latitude: float,
    num_years: int = 25
) -> List[float]:
    """
    Estimate year-to-year weather variability for long-term projections

    Args:
        location_latitude: Site latitude
        num_years: Number of years to project

    Returns:
        List of annual variability factors (1.0 = average year)
    """
    # Climate variability parameters
    mean_factor = 1.0
    std_deviation = 0.08  # 8% standard deviation in annual production

    # Generate correlated random variations (some persistence year-to-year)
    variations = []
    previous = 0

    for year in range(num_years):
        # AR(1) model for some correlation
        random_component = np.random.normal(0, std_deviation)
        current = 0.3 * previous + 0.7 * random_component
        variation_factor = mean_factor + current

        # Clamp to reasonable range (±20%)
        variation_factor = np.clip(variation_factor, 0.8, 1.2)

        variations.append(variation_factor)
        previous = current

    return variations


def get_climate_zone_characteristics(latitude: float) -> Dict[str, any]:
    """
    Get climate zone characteristics based on latitude

    Args:
        latitude: Site latitude

    Returns:
        Dictionary with climate zone information
    """
    abs_lat = abs(latitude)

    if abs_lat < 23.5:
        zone = "Tropical"
        characteristics = {
            'avg_annual_radiation': 6.0,
            'seasonal_variation': 'Low',
            'typical_cloud_cover': 'Moderate to High',
            'production_consistency': 'High'
        }
    elif abs_lat < 35:
        zone = "Subtropical"
        characteristics = {
            'avg_annual_radiation': 5.5,
            'seasonal_variation': 'Moderate',
            'typical_cloud_cover': 'Low to Moderate',
            'production_consistency': 'High'
        }
    elif abs_lat < 50:
        zone = "Temperate"
        characteristics = {
            'avg_annual_radiation': 4.5,
            'seasonal_variation': 'High',
            'typical_cloud_cover': 'Moderate',
            'production_consistency': 'Moderate'
        }
    else:
        zone = "Polar/Subpolar"
        characteristics = {
            'avg_annual_radiation': 3.0,
            'seasonal_variation': 'Very High',
            'typical_cloud_cover': 'High',
            'production_consistency': 'Low'
        }

    return {
        'zone': zone,
        'latitude': latitude,
        **characteristics
    }


def calculate_extreme_weather_risk(
    latitude: float,
    longitude: float
) -> Dict[str, any]:
    """
    Assess extreme weather risks based on location

    Args:
        latitude: Site latitude
        longitude: Site longitude

    Returns:
        Dictionary with weather risk assessment
    """
    abs_lat = abs(latitude)

    # Hurricane/Typhoon risk (tropical and subtropical regions)
    if 10 < abs_lat < 30:
        hurricane_risk = "High"
        hurricane_prob = 0.15
    elif 5 < abs_lat <= 10 or 30 <= abs_lat < 40:
        hurricane_risk = "Moderate"
        hurricane_prob = 0.05
    else:
        hurricane_risk = "Low"
        hurricane_prob = 0.01

    # Snow/Ice risk (higher latitudes)
    if abs_lat > 40:
        snow_risk = "High"
        snow_load_factor = 1.3
    elif abs_lat > 30:
        snow_risk = "Moderate"
        snow_load_factor = 1.1
    else:
        snow_risk = "Low"
        snow_load_factor = 1.0

    # Hail risk (mid-latitudes)
    if 30 < abs_lat < 50:
        hail_risk = "Moderate"
        hail_prob = 0.10
    else:
        hail_risk = "Low"
        hail_prob = 0.03

    # Wind risk
    if abs_lat < 30:
        wind_risk = "High"
        design_wind_speed = 150  # mph
    else:
        wind_risk = "Moderate"
        design_wind_speed = 120  # mph

    return {
        'hurricane_risk': hurricane_risk,
        'hurricane_annual_probability': hurricane_prob,
        'snow_risk': snow_risk,
        'snow_load_factor': snow_load_factor,
        'hail_risk': hail_risk,
        'hail_annual_probability': hail_prob,
        'wind_risk': wind_risk,
        'design_wind_speed_mph': design_wind_speed,
        'overall_weather_risk_score': (
            hurricane_prob * 10 + hail_prob * 5 + (snow_load_factor - 1) * 3
        )
    }


def generate_hourly_radiation_profile(
    day_of_year: int,
    latitude: float,
    daily_total_kwh_m2: float
) -> List[Dict[str, float]]:
    """
    Generate hourly radiation profile for a day

    Args:
        day_of_year: Day of year (1-365)
        latitude: Site latitude
        daily_total_kwh_m2: Total daily radiation

    Returns:
        List of hourly radiation values
    """
    hourly_data = []

    # Day length calculation (simplified)
    declination = 23.45 * np.sin(np.radians(360 / 365 * (day_of_year - 81)))
    lat_rad = np.radians(latitude)
    dec_rad = np.radians(declination)

    hour_angle = np.arccos(-np.tan(lat_rad) * np.tan(dec_rad))
    day_length = 2 * np.degrees(hour_angle) / 15  # hours

    sunrise = 12 - day_length / 2
    sunset = 12 + day_length / 2

    for hour in range(24):
        if sunrise <= hour <= sunset:
            # Use sine curve to distribute radiation
            solar_noon = 12
            angle = np.pi * (hour - sunrise) / (sunset - sunrise)
            intensity_factor = np.sin(angle)

            # Normalize to daily total
            hourly_radiation = daily_total_kwh_m2 * intensity_factor / (day_length / 2)
        else:
            hourly_radiation = 0

        hourly_data.append({
            'hour': hour,
            'radiation_kwh_m2': hourly_radiation
        })

    return hourly_data
