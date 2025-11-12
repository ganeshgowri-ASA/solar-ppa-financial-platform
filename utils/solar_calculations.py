"""
Solar energy calculation utilities
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from utils.config import (
    DEFAULT_PANEL_EFFICIENCY,
    DEFAULT_PANEL_WATTAGE,
    DEFAULT_PANEL_AREA,
    SYSTEM_LOSSES,
    DEGRADATION_RATE,
    MONTHLY_AVG_SOLAR_RADIATION
)


def calculate_solar_angles(latitude: float, day_of_year: int, hour: float) -> Tuple[float, float]:
    """
    Calculate solar altitude and azimuth angles

    Args:
        latitude: Site latitude in degrees
        day_of_year: Day of year (1-365)
        hour: Hour of day (0-24)

    Returns:
        Tuple of (altitude, azimuth) in degrees
    """
    # Declination angle
    declination = 23.45 * np.sin(np.radians(360 / 365 * (day_of_year - 81)))

    # Hour angle
    hour_angle = 15 * (hour - 12)

    # Solar altitude
    lat_rad = np.radians(latitude)
    dec_rad = np.radians(declination)
    ha_rad = np.radians(hour_angle)

    altitude = np.degrees(np.arcsin(
        np.sin(lat_rad) * np.sin(dec_rad) +
        np.cos(lat_rad) * np.cos(dec_rad) * np.cos(ha_rad)
    ))

    # Solar azimuth
    azimuth = np.degrees(np.arccos(
        (np.sin(dec_rad) * np.cos(lat_rad) -
         np.cos(dec_rad) * np.sin(lat_rad) * np.cos(ha_rad)) /
        np.cos(np.radians(altitude))
    ))

    if hour > 12:
        azimuth = 360 - azimuth

    return altitude, azimuth


def calculate_panel_orientation_factor(
    panel_tilt: float,
    panel_azimuth: float,
    solar_altitude: float,
    solar_azimuth: float
) -> float:
    """
    Calculate the cosine of angle of incidence for solar radiation

    Args:
        panel_tilt: Panel tilt angle from horizontal (degrees)
        panel_azimuth: Panel azimuth angle (degrees, 0=North, 90=East)
        solar_altitude: Solar altitude angle (degrees)
        solar_azimuth: Solar azimuth angle (degrees)

    Returns:
        Orientation factor (0-1)
    """
    # Convert to radians
    pt = np.radians(panel_tilt)
    pa = np.radians(panel_azimuth)
    sa = np.radians(solar_altitude)
    saz = np.radians(solar_azimuth)

    # Calculate angle of incidence
    cos_aoi = (
        np.sin(sa) * np.cos(pt) +
        np.cos(sa) * np.sin(pt) * np.cos(saz - pa)
    )

    return max(0, cos_aoi)


def calculate_shadow_loss(
    obstacles: List[Dict],
    sun_position: Tuple[float, float]
) -> float:
    """
    Calculate shading loss based on obstacles and sun position

    Args:
        obstacles: List of obstacle dictionaries with 'height', 'distance', 'azimuth'
        sun_position: Tuple of (altitude, azimuth)

    Returns:
        Shadow loss factor (0-1, where 0 = no loss, 1 = complete shade)
    """
    if not obstacles:
        return 0.0

    sun_altitude, sun_azimuth = sun_position

    max_obstruction = 0.0
    for obstacle in obstacles:
        # Calculate obstacle elevation angle
        obstacle_angle = np.degrees(np.arctan(
            obstacle['height'] / obstacle['distance']
        ))

        # Check if obstacle is in sun's direction (within ±30 degrees)
        azimuth_diff = abs(obstacle['azimuth'] - sun_azimuth)
        if azimuth_diff > 180:
            azimuth_diff = 360 - azimuth_diff

        if azimuth_diff <= 30:
            # Calculate obstruction factor
            if sun_altitude <= obstacle_angle:
                obstruction = 1.0 - (azimuth_diff / 30.0) * 0.3
                max_obstruction = max(max_obstruction, obstruction)

    return max_obstruction


def calculate_daily_energy_production(
    system_capacity_kw: float,
    latitude: float,
    panel_tilt: float,
    panel_azimuth: float,
    day_of_year: int,
    obstacles: List[Dict] = None,
    solar_radiation_kwh_m2: float = None
) -> float:
    """
    Calculate energy production for a single day

    Args:
        system_capacity_kw: System capacity in kW
        latitude: Site latitude
        panel_tilt: Panel tilt angle
        panel_azimuth: Panel azimuth angle
        day_of_year: Day of year (1-365)
        obstacles: List of obstacles for shadow analysis
        solar_radiation_kwh_m2: Daily solar radiation (if known)

    Returns:
        Daily energy production in kWh
    """
    if obstacles is None:
        obstacles = []

    # Use provided solar radiation or estimate from month
    if solar_radiation_kwh_m2 is None:
        month = datetime(2024, 1, 1) + timedelta(days=day_of_year - 1)
        solar_radiation_kwh_m2 = MONTHLY_AVG_SOLAR_RADIATION[month.month]

    # Calculate hourly production (sunrise to sunset)
    daily_production = 0.0

    for hour in range(5, 20):  # Approximate daylight hours
        # Get solar position
        altitude, azimuth = calculate_solar_angles(latitude, day_of_year, hour)

        if altitude > 0:  # Sun is above horizon
            # Calculate orientation factor
            orientation_factor = calculate_panel_orientation_factor(
                panel_tilt, panel_azimuth, altitude, azimuth
            )

            # Calculate shadow loss
            shadow_loss = calculate_shadow_loss(obstacles, (altitude, azimuth))

            # Hourly solar radiation (approximate distribution)
            hour_fraction = np.sin(np.radians(altitude)) ** 1.5
            hourly_radiation = solar_radiation_kwh_m2 * hour_fraction / 8  # Normalized

            # Calculate production for this hour
            hourly_production = (
                system_capacity_kw *
                orientation_factor *
                (1 - shadow_loss) *
                (1 - SYSTEM_LOSSES) *
                hourly_radiation / 5.0  # Normalize to peak sun hours
            )

            daily_production += hourly_production

    return daily_production


def calculate_annual_energy_production(
    system_capacity_kw: float,
    latitude: float,
    panel_tilt: float,
    panel_azimuth: float,
    obstacles: List[Dict] = None,
    monthly_radiation: Dict[int, float] = None
) -> Dict[str, any]:
    """
    Calculate annual energy production with monthly breakdown

    Returns:
        Dictionary with monthly and annual production data
    """
    if monthly_radiation is None:
        monthly_radiation = MONTHLY_AVG_SOLAR_RADIATION

    monthly_production = {}
    annual_total = 0.0

    for month in range(1, 13):
        month_start = datetime(2024, month, 1)
        if month < 12:
            month_end = datetime(2024, month + 1, 1)
        else:
            month_end = datetime(2025, 1, 1)

        days_in_month = (month_end - month_start).days
        month_production = 0.0

        for day in range(days_in_month):
            day_of_year = (month_start + timedelta(days=day)).timetuple().tm_yday
            daily_prod = calculate_daily_energy_production(
                system_capacity_kw,
                latitude,
                panel_tilt,
                panel_azimuth,
                day_of_year,
                obstacles,
                monthly_radiation[month]
            )
            month_production += daily_prod

        monthly_production[month] = month_production
        annual_total += month_production

    return {
        'annual_kwh': annual_total,
        'monthly_kwh': monthly_production,
        'capacity_factor': (annual_total / (system_capacity_kw * 8760)) * 100
    }


def calculate_system_size(
    annual_consumption_kwh: float,
    latitude: float,
    target_offset_percent: float = 100.0
) -> Dict[str, any]:
    """
    Calculate recommended system size based on consumption

    Args:
        annual_consumption_kwh: Annual energy consumption
        latitude: Site latitude
        target_offset_percent: Percentage of consumption to offset

    Returns:
        Dictionary with system sizing recommendations
    """
    # Estimate optimal tilt (roughly equal to latitude)
    optimal_tilt = latitude if latitude > 0 else -latitude

    # Estimate production per kW (rough estimate based on latitude)
    base_production_per_kw = 1200  # Base for mid-latitudes
    latitude_factor = 1.0 + (abs(latitude) - 35) * 0.01  # Adjust for latitude
    estimated_production_per_kw = base_production_per_kw * latitude_factor

    # Calculate required system size
    target_production = annual_consumption_kwh * (target_offset_percent / 100)
    system_size_kw = target_production / estimated_production_per_kw

    # Calculate number of panels
    num_panels = int(np.ceil(system_size_kw * 1000 / DEFAULT_PANEL_WATTAGE))
    actual_system_size_kw = (num_panels * DEFAULT_PANEL_WATTAGE) / 1000

    # Estimate roof area needed (assuming 1.5x panel area for spacing)
    roof_area_sqm = num_panels * DEFAULT_PANEL_AREA * 1.5

    return {
        'recommended_size_kw': actual_system_size_kw,
        'num_panels': num_panels,
        'estimated_annual_production_kwh': actual_system_size_kw * estimated_production_per_kw,
        'roof_area_required_sqm': roof_area_sqm,
        'optimal_tilt': optimal_tilt,
        'production_per_kw': estimated_production_per_kw
    }


def calculate_performance_ratio(
    actual_production_kwh: float,
    system_capacity_kw: float,
    solar_radiation_kwh_m2: float,
    panel_area_m2: float
) -> float:
    """
    Calculate system performance ratio

    Returns:
        Performance ratio (0-1)
    """
    theoretical_production = (
        solar_radiation_kwh_m2 * panel_area_m2 * DEFAULT_PANEL_EFFICIENCY
    )

    if theoretical_production > 0:
        return actual_production_kwh / theoretical_production
    return 0.0
