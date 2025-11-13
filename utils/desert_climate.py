"""
DESERT-001 Protocol: Desert Climate Analysis
Specialized calculations for solar PPA projects in desert environments
"""
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple
from utils.config import (
    DEFAULT_PANEL_EFFICIENCY,
    DEFAULT_PANEL_WATTAGE,
    SYSTEM_LOSSES,
    DEGRADATION_RATE,
    DESERT_CLIMATE_ZONES,
    DESERT_RISK_WEIGHTS,
    DESERT_OM_MULTIPLIERS,
    DESERT_MONTHLY_RADIATION_MULTIPLIERS,
    DESERT_ENVIRONMENTAL_RISKS,
    DESERT_INFRASTRUCTURE_FACTORS
)


def identify_desert_zone(latitude: float, longitude: float) -> str:
    """
    Identify the desert climate zone based on geographic location

    Args:
        latitude: Site latitude in degrees
        longitude: Site longitude in degrees

    Returns:
        Desert climate zone name
    """
    abs_lat = abs(latitude)

    # Classify based on latitude ranges and known desert regions
    for zone_name, zone_data in DESERT_CLIMATE_ZONES.items():
        lat_min, lat_max = zone_data['latitude_range']
        if lat_min <= abs_lat <= lat_max:
            # Additional logic based on longitude for coastal deserts
            if zone_name == 'Coastal Desert':
                # Coastal deserts typically near western coastlines
                # Simplified logic - in production would use more sophisticated geographic data
                if abs(longitude) > 100:  # Western coastlines
                    return zone_name
            elif zone_name == 'Cold Desert':
                if abs_lat >= 35:
                    return zone_name
            elif zone_name == 'Hot Dry Desert':
                if abs_lat <= 30:
                    return zone_name
            elif zone_name == 'Hot Semi-Arid':
                return zone_name

    # Default to Hot Semi-Arid if no specific match
    return 'Hot Semi-Arid'


def calculate_desert_solar_potential(
    latitude: float,
    longitude: float,
    system_capacity_kw: float,
    panel_tilt: float = None,
    cleaning_frequency_days: int = None
) -> Dict:
    """
    Calculate solar potential with desert-specific adjustments

    Args:
        latitude: Site latitude in degrees
        longitude: Site longitude in degrees
        system_capacity_kw: System capacity in kW
        panel_tilt: Panel tilt angle (defaults to latitude)
        cleaning_frequency_days: Days between cleaning (defaults to zone recommendation)

    Returns:
        Dictionary with desert-adjusted production estimates
    """
    # Identify desert zone
    desert_zone = identify_desert_zone(latitude, longitude)
    zone_data = DESERT_CLIMATE_ZONES[desert_zone]

    # Use zone defaults if not specified
    if panel_tilt is None:
        panel_tilt = abs(latitude)
    if cleaning_frequency_days is None:
        cleaning_frequency_days = zone_data['cleaning_frequency_days']

    # Calculate base annual radiation
    avg_daily_radiation = zone_data['avg_annual_radiation']
    annual_radiation_kwh_m2 = avg_daily_radiation * 365

    # Calculate monthly production with desert radiation profile
    monthly_production = {}
    total_annual_kwh = 0

    for month in range(1, 13):
        # Apply desert monthly multiplier
        multiplier = DESERT_MONTHLY_RADIATION_MULTIPLIERS[month]
        monthly_radiation = avg_daily_radiation * multiplier

        # Days in month (simplified)
        days_in_month = 30 if month in [4, 6, 9, 11] else (28 if month == 2 else 31)

        # Calculate monthly energy
        monthly_radiation_kwh_m2 = monthly_radiation * days_in_month

        # Base production (kWh = radiation * capacity * efficiency * (1 - system_losses))
        base_monthly_kwh = (monthly_radiation_kwh_m2 * system_capacity_kw *
                           DEFAULT_PANEL_EFFICIENCY * (1 - SYSTEM_LOSSES))

        # Apply dust soiling factor
        dust_factor = calculate_dust_impact(desert_zone, cleaning_frequency_days)

        # Apply temperature impact
        avg_temp = calculate_avg_temperature(desert_zone, month)
        temp_factor = calculate_temperature_impact(avg_temp, zone_data['temperature_coefficient'])

        # Final monthly production
        adjusted_monthly_kwh = base_monthly_kwh * dust_factor * temp_factor
        monthly_production[month] = adjusted_monthly_kwh
        total_annual_kwh += adjusted_monthly_kwh

    # Calculate capacity factor
    theoretical_max = system_capacity_kw * 8760  # kW * hours in year
    capacity_factor = (total_annual_kwh / theoretical_max) * 100

    # Calculate 25-year production with degradation
    yearly_production = []
    for year in range(1, 26):
        degradation_factor = (1 - DEGRADATION_RATE) ** (year - 1)
        yearly_kwh = total_annual_kwh * degradation_factor
        yearly_production.append({
            'year': year,
            'production_kwh': yearly_kwh,
            'degradation_factor': degradation_factor
        })

    return {
        'desert_zone': desert_zone,
        'annual_kwh_year1': total_annual_kwh,
        'capacity_factor': capacity_factor,
        'monthly_production': monthly_production,
        'yearly_production': yearly_production,
        'avg_daily_radiation': avg_daily_radiation,
        'dust_soiling_factor': dust_factor,
        'temperature_impact_avg': temp_factor,
        'cleaning_frequency_days': cleaning_frequency_days,
        'zone_characteristics': zone_data
    }


def calculate_dust_impact(desert_zone: str, cleaning_frequency_days: int) -> float:
    """
    Calculate the impact of dust soiling on panel performance

    Args:
        desert_zone: Desert climate zone name
        cleaning_frequency_days: Days between cleaning

    Returns:
        Dust soiling factor (0-1, where 1 = no impact)
    """
    zone_data = DESERT_CLIMATE_ZONES[desert_zone]
    base_soiling_factor = zone_data['dust_soiling_factor']
    recommended_frequency = zone_data['cleaning_frequency_days']

    # If cleaning more frequently than recommended, better performance
    # If cleaning less frequently, worse performance
    frequency_ratio = cleaning_frequency_days / recommended_frequency

    if frequency_ratio <= 1:
        # Cleaning at or better than recommended frequency
        return base_soiling_factor + (1 - base_soiling_factor) * (1 - frequency_ratio) * 0.5
    else:
        # Cleaning less frequently than recommended
        additional_loss = (frequency_ratio - 1) * 0.03  # 3% additional loss per ratio unit
        return max(0.7, base_soiling_factor - additional_loss)  # Minimum 70% efficiency


def calculate_temperature_impact(avg_temp_celsius: float, temp_coefficient: float) -> float:
    """
    Calculate temperature impact on panel performance

    Args:
        avg_temp_celsius: Average temperature in Celsius
        temp_coefficient: Temperature coefficient (negative value)

    Returns:
        Temperature factor (0-1, where 1 = rated performance at 25°C)
    """
    # Standard test condition temperature
    stc_temp = 25.0

    # Calculate temperature difference
    temp_diff = avg_temp_celsius - stc_temp

    # Apply coefficient (negative coefficient means loss above 25°C)
    factor = 1 + (temp_coefficient * temp_diff)

    return max(0.7, factor)  # Minimum 70% efficiency


def calculate_avg_temperature(desert_zone: str, month: int) -> float:
    """
    Calculate average temperature for a given month in a desert zone

    Args:
        desert_zone: Desert climate zone name
        month: Month number (1-12)

    Returns:
        Average temperature in Celsius
    """
    zone_data = DESERT_CLIMATE_ZONES[desert_zone]
    temp_min, temp_max = zone_data['temp_range']

    # Simplified seasonal variation
    # Summer months (6-8) are hottest, winter months (12-2) are coolest
    if month in [6, 7, 8]:  # Summer
        return temp_max - 2
    elif month in [12, 1, 2]:  # Winter
        return temp_min + 5
    elif month in [3, 4, 5]:  # Spring
        return (temp_min + temp_max) / 2 + 3
    else:  # Fall (9, 10, 11)
        return (temp_min + temp_max) / 2 - 3


def assess_desert_environmental_risks(
    latitude: float,
    longitude: float,
    system_capacity_kw: float
) -> Dict:
    """
    Assess desert-specific environmental risks

    Args:
        latitude: Site latitude in degrees
        longitude: Site longitude in degrees
        system_capacity_kw: System capacity in kW

    Returns:
        Dictionary with risk assessment results
    """
    desert_zone = identify_desert_zone(latitude, longitude)

    # Get risk factors for this desert zone
    risk_factors = {}
    total_risk_score = 0

    for risk_type, zones_data in DESERT_ENVIRONMENTAL_RISKS.items():
        risk_info = zones_data[desert_zone]
        risk_factors[risk_type] = risk_info
        total_risk_score += risk_info['risk_score']

    # Average risk score
    avg_risk_score = total_risk_score / len(DESERT_ENVIRONMENTAL_RISKS)

    # Calculate weighted risk by category
    weighted_risks = {}
    for category, weight in DESERT_RISK_WEIGHTS.items():
        if category == 'dust_soiling':
            zone_data = DESERT_CLIMATE_ZONES[desert_zone]
            dust_risk_map = {'High': 0.8, 'Moderate': 0.5, 'Low': 0.3}
            weighted_risks[category] = dust_risk_map.get(zone_data['dust_risk'], 0.5) * weight
        elif category == 'temperature_extremes':
            weighted_risks[category] = DESERT_ENVIRONMENTAL_RISKS['extreme_heat'][desert_zone]['risk_score'] * weight
        elif category == 'water_scarcity':
            weighted_risks[category] = DESERT_ENVIRONMENTAL_RISKS['water_scarcity'][desert_zone]['risk_score'] * weight
        elif category == 'infrastructure':
            grid_reliability = DESERT_INFRASTRUCTURE_FACTORS['grid_reliability'][desert_zone]
            road_access = DESERT_INFRASTRUCTURE_FACTORS['road_access'][desert_zone]
            infra_risk = 1 - ((grid_reliability + road_access) / 2)
            weighted_risks[category] = infra_risk * weight
        else:  # labor_availability
            # Inversely related to infrastructure
            weighted_risks[category] = weighted_risks.get('infrastructure', 0.5) * weight

    overall_risk_score = sum(weighted_risks.values())

    # Risk rating
    if overall_risk_score < 0.3:
        risk_rating = 'A (Low Risk)'
    elif overall_risk_score < 0.5:
        risk_rating = 'B (Moderate-Low Risk)'
    elif overall_risk_score < 0.65:
        risk_rating = 'C (Moderate Risk)'
    elif overall_risk_score < 0.8:
        risk_rating = 'D (Moderate-High Risk)'
    else:
        risk_rating = 'F (High Risk)'

    return {
        'desert_zone': desert_zone,
        'overall_risk_score': overall_risk_score,
        'risk_rating': risk_rating,
        'environmental_risks': risk_factors,
        'weighted_risks': weighted_risks,
        'mitigation_recommendations': generate_risk_mitigation_recommendations(
            desert_zone, weighted_risks
        )
    }


def generate_risk_mitigation_recommendations(
    desert_zone: str,
    weighted_risks: Dict[str, float]
) -> List[str]:
    """
    Generate risk mitigation recommendations based on risk assessment

    Args:
        desert_zone: Desert climate zone name
        weighted_risks: Dictionary of weighted risk scores

    Returns:
        List of mitigation recommendations
    """
    recommendations = []

    # Dust soiling
    if weighted_risks.get('dust_soiling', 0) > 0.15:
        recommendations.append(
            "Implement automated cleaning system or establish bi-weekly manual cleaning schedule"
        )
        recommendations.append(
            "Consider anti-soiling coatings on panels to reduce dust accumulation"
        )

    # Temperature extremes
    if weighted_risks.get('temperature_extremes', 0) > 0.12:
        recommendations.append(
            "Use high-temperature rated panels with better temperature coefficients"
        )
        recommendations.append(
            "Ensure adequate ventilation under panels to reduce operating temperature"
        )

    # Water scarcity
    if weighted_risks.get('water_scarcity', 0) > 0.10:
        recommendations.append(
            "Invest in waterless or water-minimizing cleaning technologies"
        )
        recommendations.append(
            "Establish water storage and recycling systems for panel cleaning"
        )

    # Infrastructure
    if weighted_risks.get('infrastructure', 0) > 0.12:
        recommendations.append(
            "Install battery energy storage system (BESS) to mitigate grid reliability issues"
        )
        recommendations.append(
            "Establish local spare parts inventory to reduce downtime from supply chain delays"
        )

    # Labor availability
    if weighted_risks.get('labor_availability', 0) > 0.12:
        recommendations.append(
            "Develop partnerships with local technical schools for skilled labor pipeline"
        )
        recommendations.append(
            "Implement comprehensive remote monitoring to reduce on-site labor needs"
        )

    return recommendations


def calculate_desert_om_costs(
    base_om_cost_per_kw: float,
    desert_zone: str,
    system_capacity_kw: float,
    project_years: int = 25
) -> Dict:
    """
    Calculate desert-adjusted O&M costs

    Args:
        base_om_cost_per_kw: Base O&M cost per kW
        desert_zone: Desert climate zone name
        system_capacity_kw: System capacity in kW
        project_years: Number of project years (default 25)

    Returns:
        Dictionary with O&M cost projections
    """
    # Get desert multiplier
    om_multiplier = DESERT_OM_MULTIPLIERS[desert_zone]

    # Adjusted base O&M cost
    adjusted_om_per_kw = base_om_cost_per_kw * om_multiplier
    annual_base_om = adjusted_om_per_kw * system_capacity_kw

    # Calculate yearly O&M with escalation
    yearly_om_costs = []
    om_escalation = 0.02  # 2% annual escalation

    for year in range(1, project_years + 1):
        yearly_cost = annual_base_om * ((1 + om_escalation) ** (year - 1))
        yearly_om_costs.append({
            'year': year,
            'om_cost': yearly_cost
        })

    total_om_25_years = sum(item['om_cost'] for item in yearly_om_costs)

    return {
        'desert_zone': desert_zone,
        'om_multiplier': om_multiplier,
        'adjusted_om_per_kw_year1': adjusted_om_per_kw,
        'annual_om_year1': annual_base_om,
        'yearly_om_costs': yearly_om_costs,
        'total_om_25_years': total_om_25_years,
        'additional_cost_vs_base': total_om_25_years - (base_om_cost_per_kw * system_capacity_kw * project_years)
    }


def generate_desert_weather_profile(
    desert_zone: str,
    year: int = None
) -> Dict:
    """
    Generate detailed desert weather profile for a year

    Args:
        desert_zone: Desert climate zone name
        year: Year number (for variability simulation)

    Returns:
        Dictionary with monthly weather data
    """
    zone_data = DESERT_CLIMATE_ZONES[desert_zone]

    # Set random seed for reproducibility if year provided
    if year:
        np.random.seed(year)

    monthly_data = []

    for month in range(1, 13):
        # Temperature
        avg_temp = calculate_avg_temperature(desert_zone, month)
        temp_variability = np.random.normal(0, 2)  # ±2°C variability
        monthly_avg_temp = avg_temp + temp_variability

        # Radiation
        base_radiation = zone_data['avg_annual_radiation']
        monthly_multiplier = DESERT_MONTHLY_RADIATION_MULTIPLIERS[month]
        radiation_variability = np.random.normal(1, 0.1)  # ±10% variability
        monthly_radiation = base_radiation * monthly_multiplier * radiation_variability

        # Humidity
        humidity_min, humidity_max = zone_data['humidity_range']
        humidity_avg = (humidity_min + humidity_max) / 2
        humidity_variability = np.random.normal(0, 5)  # ±5% variability
        monthly_humidity = np.clip(humidity_avg + humidity_variability, humidity_min, humidity_max)

        monthly_data.append({
            'month': month,
            'avg_temperature_celsius': round(monthly_avg_temp, 1),
            'avg_radiation_kwh_m2_day': round(monthly_radiation, 2),
            'avg_humidity_percent': round(monthly_humidity, 1),
            'dust_risk': zone_data['dust_risk']
        })

    return {
        'desert_zone': desert_zone,
        'monthly_weather': monthly_data,
        'zone_characteristics': zone_data
    }


def calculate_cleaning_cost_benefit(
    desert_zone: str,
    system_capacity_kw: float,
    electricity_rate_per_kwh: float,
    cleaning_frequencies: List[int] = None
) -> Dict:
    """
    Calculate cost-benefit analysis of different cleaning frequencies

    Args:
        desert_zone: Desert climate zone name
        system_capacity_kw: System capacity in kW
        electricity_rate_per_kwh: Electricity rate in $/kWh
        cleaning_frequencies: List of cleaning frequencies to analyze (in days)

    Returns:
        Dictionary with cost-benefit analysis
    """
    if cleaning_frequencies is None:
        cleaning_frequencies = [7, 14, 21, 28, 30]

    # Assume cleaning cost per visit (scales with system size)
    cost_per_cleaning = 50 + (system_capacity_kw * 2)  # $50 base + $2 per kW

    # Calculate base annual production (with no cleaning)
    base_production = calculate_desert_solar_potential(
        latitude=30.0,  # Mid-latitude for zone
        longitude=-110.0,
        system_capacity_kw=system_capacity_kw,
        cleaning_frequency_days=365  # Never clean
    )['annual_kwh_year1']

    analysis_results = []

    for frequency in cleaning_frequencies:
        # Calculate production with this cleaning frequency
        production_data = calculate_desert_solar_potential(
            latitude=30.0,
            longitude=-110.0,
            system_capacity_kw=system_capacity_kw,
            cleaning_frequency_days=frequency
        )

        annual_production = production_data['annual_kwh_year1']
        additional_production = annual_production - base_production
        additional_revenue = additional_production * electricity_rate_per_kwh

        # Calculate annual cleaning cost
        cleanings_per_year = 365 / frequency
        annual_cleaning_cost = cleanings_per_year * cost_per_cleaning

        # Net benefit
        net_annual_benefit = additional_revenue - annual_cleaning_cost

        analysis_results.append({
            'cleaning_frequency_days': frequency,
            'cleanings_per_year': round(cleanings_per_year, 1),
            'annual_production_kwh': round(annual_production, 0),
            'additional_production_kwh': round(additional_production, 0),
            'additional_revenue': round(additional_revenue, 2),
            'annual_cleaning_cost': round(annual_cleaning_cost, 2),
            'net_annual_benefit': round(net_annual_benefit, 2),
            'roi_percent': round((net_annual_benefit / annual_cleaning_cost * 100), 1) if annual_cleaning_cost > 0 else 0
        })

    # Find optimal frequency
    optimal = max(analysis_results, key=lambda x: x['net_annual_benefit'])

    return {
        'desert_zone': desert_zone,
        'system_capacity_kw': system_capacity_kw,
        'analysis_results': analysis_results,
        'optimal_frequency': optimal,
        'recommendation': f"Optimal cleaning frequency: every {optimal['cleaning_frequency_days']} days"
    }
