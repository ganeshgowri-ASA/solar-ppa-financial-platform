"""Constants for Solar PPA Financial Platform."""

from typing import Dict, Any

# Physical Constants
SOLAR_CONSTANT = 1367  # W/m² - Solar constant
EARTH_RADIUS = 6371  # km
STANDARD_TEST_CONDITIONS_IRRADIANCE = 1000  # W/m²
STANDARD_TEST_CONDITIONS_TEMPERATURE = 25  # °C

# Unit Conversions
SQM_TO_ACRES = 0.000247105
SQM_TO_HECTARES = 0.0001
ACRES_TO_SQM = 4046.86
HECTARES_TO_SQM = 10000
KW_TO_MW = 0.001
MW_TO_KW = 1000

# Financial Constants
DAYS_PER_YEAR = 365
MONTHS_PER_YEAR = 12
QUARTERS_PER_YEAR = 4
HOURS_PER_DAY = 24
HOURS_PER_YEAR = 8760

# PV Module Types
MODULE_TYPES: Dict[str, Dict[str, Any]] = {
    "mono_perc": {
        "name": "Monocrystalline PERC",
        "efficiency": 20.5,
        "temperature_coefficient": -0.35,
        "cost_per_wp": 18.0,
    },
    "mono_standard": {
        "name": "Monocrystalline Standard",
        "efficiency": 19.0,
        "temperature_coefficient": -0.40,
        "cost_per_wp": 16.0,
    },
    "poly": {
        "name": "Polycrystalline",
        "efficiency": 17.5,
        "temperature_coefficient": -0.45,
        "cost_per_wp": 14.0,
    },
    "bifacial": {
        "name": "Bifacial PERC",
        "efficiency": 21.0,
        "temperature_coefficient": -0.35,
        "cost_per_wp": 20.0,
    },
}

# Inverter Types
INVERTER_TYPES: Dict[str, Dict[str, Any]] = {
    "string": {
        "name": "String Inverter",
        "efficiency": 98.0,
        "cost_per_kw": 3500,
        "max_power_kw": 150,
    },
    "central": {
        "name": "Central Inverter",
        "efficiency": 98.5,
        "cost_per_kw": 3000,
        "max_power_kw": 3000,
    },
    "micro": {
        "name": "Microinverter",
        "efficiency": 97.0,
        "cost_per_kw": 5000,
        "max_power_kw": 0.5,
    },
}

# Cable Types
CABLE_TYPES: Dict[str, Dict[str, Any]] = {
    "dc_1.5": {"type": "DC", "size": 1.5, "current_capacity": 18, "cost_per_m": 45},
    "dc_2.5": {"type": "DC", "size": 2.5, "current_capacity": 25, "cost_per_m": 65},
    "dc_4.0": {"type": "DC", "size": 4.0, "current_capacity": 34, "cost_per_m": 95},
    "dc_6.0": {"type": "DC", "size": 6.0, "current_capacity": 46, "cost_per_m": 135},
    "ac_2.5": {"type": "AC", "size": 2.5, "current_capacity": 25, "cost_per_m": 70},
    "ac_4.0": {"type": "AC", "size": 4.0, "current_capacity": 34, "cost_per_m": 100},
    "ac_6.0": {"type": "AC", "size": 6.0, "current_capacity": 46, "cost_per_m": 145},
}

# Risk Categories
RISK_CATEGORIES = [
    "earthquake",
    "flood",
    "cyclone",
    "lightning",
    "hailstorm",
    "landslide",
]

RISK_LEVELS = {
    "low": {"min": 0, "max": 3, "color": "green"},
    "medium": {"min": 3, "max": 6, "color": "orange"},
    "high": {"min": 6, "max": 10, "color": "red"},
}

# Weather Parameters
WEATHER_PARAMETERS = [
    "GHI",  # Global Horizontal Irradiance
    "DNI",  # Direct Normal Irradiance
    "DHI",  # Diffuse Horizontal Irradiance
    "temperature",
    "wind_speed",
    "rainfall",
    "humidity",
    "uv_index",
    "cloud_cover",
]

# Financial Metrics
FINANCIAL_METRICS = [
    "IRR",  # Internal Rate of Return
    "NPV",  # Net Present Value
    "LCOE",  # Levelized Cost of Energy
    "DSCR",  # Debt Service Coverage Ratio
    "ROE",  # Return on Equity
    "ROA",  # Return on Assets
    "Payback Period",
]

# Standards
STANDARDS = {
    "shading": "IEC 61724 - Photovoltaic System Performance",
    "lightning": "IEC 62305 - Protection Against Lightning",
    "wind": "IS 875 - Code of Practice for Design Loads",
    "electrical_nec": "NEC - National Electrical Code",
    "electrical_iec": "IEC - International Electrotechnical Commission",
}

# Color Schemes for Visualization
COLOR_SCHEMES = {
    "financial": ["#004E89", "#1A659E", "#00A9A5", "#4CB5AE", "#92DCE5"],
    "risk": ["#2ECC40", "#FFDC00", "#FF851B", "#FF4136", "#85144b"],
    "energy": ["#FFD700", "#FFA500", "#FF8C00", "#FF6347", "#FF4500"],
}

# Report Templates
REPORT_SECTIONS = [
    "Executive Summary",
    "Site Information",
    "Solar Resource Assessment",
    "Technical Design",
    "Financial Analysis",
    "Risk Assessment",
    "Conclusion & Recommendations",
]
