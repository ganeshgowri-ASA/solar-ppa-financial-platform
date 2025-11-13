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

# DIEL-001 Dielectric Withstand Test Protocol (IEC 61215 MQT02)
DIEL_001_CONFIG = {
    'protocol_id': 'DIEL-001',
    'protocol_name': 'Dielectric Withstand Test',
    'standard': 'IEC 61215 MQT02',
    'version': '1.0.0',

    # Test voltage parameters
    'voltage': {
        'base_voltage': 1000,  # V
        'multiplier': 2,  # 2× system voltage
        'min_test_voltage': 1000,  # V
        'max_test_voltage': 5000,  # V
        'tolerance': 50,  # V
        'ramp_rate': 500,  # V/s
    },

    # Test duration
    'duration': {
        'nominal': 60,  # seconds
        'min': 60,  # seconds
        'max': 120,  # seconds
    },

    # Electrical parameters
    'electrical': {
        'frequency': 60,  # Hz (50 or 60)
        'test_type': 'AC',
        'max_leakage_current': 50,  # μA
        'measurement_interval': 1,  # seconds
        'min_insulation_resistance': 400,  # MΩ
    },

    # Environmental conditions
    'environment': {
        'temperature_min': 20,  # °C
        'temperature_max': 25,  # °C
        'temperature_tolerance': 2,  # °C
        'humidity_min': 45,  # %RH
        'humidity_max': 75,  # %RH
        'humidity_tolerance': 5,  # %RH
        'pressure_min': 86,  # kPa
        'pressure_max': 106,  # kPa
        'pressure_nominal': 101.325,  # kPa
    },

    # Pass/Fail criteria
    'pass_fail': {
        'max_leakage_current': 50,  # μA
        'min_insulation_resistance': 400,  # MΩ
        'allow_transient_spikes': True,
        'transient_spike_duration': 1,  # seconds
        'transient_spike_threshold': 75,  # μA
    },

    # Test sequence timing
    'sequence': {
        'pre_inspection': 300,  # seconds
        'stabilization': 1800,  # seconds
        'ramp_up_max': 10,  # seconds
        'hold_duration': 60,  # seconds
        'ramp_down_max': 10,  # seconds
        'post_inspection': 300,  # seconds
    },

    # Data logging
    'logging': {
        'voltage_sample_rate': 1,  # Hz
        'current_sample_rate': 1,  # Hz
        'save_raw_data': True,
        'data_format': 'CSV',
    },

    # Quality assurance
    'qa': {
        'equipment_cal_frequency': 'Annual',
        'measurement_tolerance': 0.02,  # ±2%
        'require_repeatability': True,
        'min_repeat_tests': 3,
        'variance_threshold': 0.05,  # 5%
    },

    # Risk levels for result categorization
    'risk_levels': {
        'pass': {'min': 0.0, 'max': 0.20, 'label': 'Pass - Excellent', 'color': '#2ECC71'},
        'marginal': {'min': 0.20, 'max': 0.40, 'label': 'Pass - Marginal', 'color': '#F39C12'},
        'warning': {'min': 0.40, 'max': 0.60, 'label': 'Warning - Retest', 'color': '#E67E22'},
        'fail': {'min': 0.60, 'max': 1.00, 'label': 'Fail', 'color': '#E74C3C'},
    }
}
