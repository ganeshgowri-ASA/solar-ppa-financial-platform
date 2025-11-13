"""
Configuration constants for Solar PPA Financial Platform
"""

# Solar panel specifications
DEFAULT_PANEL_EFFICIENCY = 0.20  # 20% efficiency
DEFAULT_PANEL_WATTAGE = 400  # watts
DEFAULT_PANEL_AREA = 2.0  # square meters
SYSTEM_LOSSES = 0.14  # 14% system losses (inverter, wiring, soiling, etc.)
DEGRADATION_RATE = 0.005  # 0.5% annual degradation

# Financial constants
DEFAULT_INFLATION_RATE = 0.025  # 2.5%
DEFAULT_DISCOUNT_RATE = 0.08  # 8%
DEFAULT_ELECTRICITY_ESCALATION = 0.03  # 3% annual increase
DEFAULT_O_M_ESCALATION = 0.02  # 2% annual increase

# Weather data constants (when API not available)
MONTHLY_AVG_SOLAR_RADIATION = {
    1: 3.5, 2: 4.2, 3: 5.0, 4: 5.8, 5: 6.5, 6: 7.0,
    7: 6.8, 8: 6.2, 9: 5.4, 10: 4.5, 11: 3.7, 12: 3.2
}  # kWh/m²/day

# Risk factors
RISK_WEIGHTS = {
    'technical': 0.25,
    'financial': 0.30,
    'regulatory': 0.20,
    'environmental': 0.15,
    'operational': 0.10
}

# Report styling
REPORT_COLORS = {
    'primary': '#FF6B35',
    'secondary': '#004E89',
    'success': '#2ECC71',
    'warning': '#F39C12',
    'danger': '#E74C3C',
    'info': '#3498DB'
}

# AI Insights categories
AI_INSIGHT_CATEGORIES = [
    'System Design Optimization',
    'Financial Performance',
    'Risk Mitigation',
    'Energy Production',
    'Cost Reduction',
    'Regulatory Compliance'
]

# DESERT-001 Protocol: Desert Climate Constants
DESERT_CLIMATE_ZONES = {
    'Hot Dry Desert': {
        'temp_range': (25, 50),  # °C
        'humidity_range': (5, 20),  # %
        'dust_risk': 'High',
        'avg_annual_radiation': 7.5,  # kWh/m²/day
        'temperature_coefficient': -0.0045,  # Performance loss per °C above 25°C
        'dust_soiling_factor': 0.92,  # 8% loss without cleaning
        'cleaning_frequency_days': 14,  # Recommended cleaning every 2 weeks
        'latitude_range': (15, 35),
    },
    'Hot Semi-Arid': {
        'temp_range': (20, 45),  # °C
        'humidity_range': (10, 30),  # %
        'dust_risk': 'Moderate',
        'avg_annual_radiation': 6.8,  # kWh/m²/day
        'temperature_coefficient': -0.004,
        'dust_soiling_factor': 0.95,  # 5% loss without cleaning
        'cleaning_frequency_days': 21,  # Recommended cleaning every 3 weeks
        'latitude_range': (10, 40),
    },
    'Cold Desert': {
        'temp_range': (-10, 35),  # °C
        'humidity_range': (10, 25),  # %
        'dust_risk': 'Moderate',
        'avg_annual_radiation': 6.2,  # kWh/m²/day
        'temperature_coefficient': -0.0038,
        'dust_soiling_factor': 0.96,  # 4% loss without cleaning
        'cleaning_frequency_days': 28,  # Recommended cleaning every 4 weeks
        'latitude_range': (35, 50),
    },
    'Coastal Desert': {
        'temp_range': (15, 35),  # °C
        'humidity_range': (20, 50),  # %
        'dust_risk': 'Low',
        'avg_annual_radiation': 6.0,  # kWh/m²/day
        'temperature_coefficient': -0.0042,
        'dust_soiling_factor': 0.97,  # 3% loss without cleaning
        'cleaning_frequency_days': 30,  # Recommended cleaning every month
        'latitude_range': (20, 30),
    }
}

# Desert-specific risk assessment weights
DESERT_RISK_WEIGHTS = {
    'dust_soiling': 0.25,
    'temperature_extremes': 0.20,
    'water_scarcity': 0.15,
    'infrastructure': 0.20,
    'labor_availability': 0.20
}

# Desert-specific O&M cost multipliers
DESERT_OM_MULTIPLIERS = {
    'Hot Dry Desert': 1.4,  # 40% higher O&M costs
    'Hot Semi-Arid': 1.25,  # 25% higher O&M costs
    'Cold Desert': 1.20,  # 20% higher O&M costs
    'Coastal Desert': 1.15  # 15% higher O&M costs
}

# Desert monthly radiation profiles (multipliers of average)
DESERT_MONTHLY_RADIATION_MULTIPLIERS = {
    1: 0.80, 2: 0.90, 3: 1.05, 4: 1.15, 5: 1.25, 6: 1.30,
    7: 1.28, 8: 1.20, 9: 1.10, 10: 1.00, 11: 0.85, 12: 0.75
}

# Desert environmental risk factors
DESERT_ENVIRONMENTAL_RISKS = {
    'sandstorms': {
        'Hot Dry Desert': {'frequency': 'High', 'severity': 'High', 'risk_score': 0.8},
        'Hot Semi-Arid': {'frequency': 'Moderate', 'severity': 'Moderate', 'risk_score': 0.5},
        'Cold Desert': {'frequency': 'Low', 'severity': 'Moderate', 'risk_score': 0.3},
        'Coastal Desert': {'frequency': 'Low', 'severity': 'Low', 'risk_score': 0.2}
    },
    'extreme_heat': {
        'Hot Dry Desert': {'frequency': 'High', 'severity': 'High', 'risk_score': 0.9},
        'Hot Semi-Arid': {'frequency': 'High', 'severity': 'Moderate', 'risk_score': 0.7},
        'Cold Desert': {'frequency': 'Low', 'severity': 'Low', 'risk_score': 0.2},
        'Coastal Desert': {'frequency': 'Moderate', 'severity': 'Low', 'risk_score': 0.4}
    },
    'water_scarcity': {
        'Hot Dry Desert': {'frequency': 'High', 'severity': 'High', 'risk_score': 0.85},
        'Hot Semi-Arid': {'frequency': 'Moderate', 'severity': 'High', 'risk_score': 0.65},
        'Cold Desert': {'frequency': 'Moderate', 'severity': 'Moderate', 'risk_score': 0.5},
        'Coastal Desert': {'frequency': 'Low', 'severity': 'Moderate', 'risk_score': 0.35}
    }
}

# Desert infrastructure challenges
DESERT_INFRASTRUCTURE_FACTORS = {
    'grid_reliability': {
        'Hot Dry Desert': 0.75,  # 75% reliability
        'Hot Semi-Arid': 0.82,
        'Cold Desert': 0.85,
        'Coastal Desert': 0.90
    },
    'road_access': {
        'Hot Dry Desert': 0.70,
        'Hot Semi-Arid': 0.80,
        'Cold Desert': 0.75,
        'Coastal Desert': 0.88
    }
}
