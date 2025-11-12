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
