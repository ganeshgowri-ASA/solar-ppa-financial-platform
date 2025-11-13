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

# IEC 62716 NH3 Exposure Testing Constants
IEC_62716_STANDARD_VERSION = 'IEC 62716:2013'

# NH3 Exposure Test Parameters (per IEC 62716)
NH3_TEST_PARAMS = {
    'standard_concentration_ppm': 500,  # 500 ppm NH3
    'min_concentration_ppm': 450,
    'max_concentration_ppm': 550,
    'test_temperature_c': 50,  # 50°C ± 2°C
    'temperature_tolerance_c': 2,
    'relative_humidity_percent': 85,  # 85% ± 5%
    'humidity_tolerance_percent': 5,
    'total_exposure_hours': 768,  # 32 days = 768 hours
    'cycle_duration_hours': 24,  # 24-hour cycles
    'chamber_pressure_kpa': 101.325,  # Standard atmospheric pressure
    'stabilization_hours': 2  # Stabilization period before measurement
}

# Pass/Fail Criteria (IEC 62716)
NH3_PASS_FAIL_CRITERIA = {
    'max_power_degradation_percent': 5.0,  # Maximum 5% power degradation
    'max_voc_degradation_percent': 5.0,
    'max_isc_degradation_percent': 5.0,
    'max_fill_factor_degradation_percent': 5.0,
    'visual_defects_fail': [
        'corrosion',
        'delamination',
        'cell_cracks',
        'junction_box_failure',
        'frame_degradation'
    ]
}

# Module Technology Types
MODULE_TECHNOLOGY_TYPES = [
    'Mono-crystalline Silicon',
    'Multi-crystalline Silicon',
    'Thin Film CdTe',
    'Thin Film CIGS',
    'Thin Film a-Si',
    'HIT/HJT',
    'PERC',
    'Bifacial'
]

# Measurement Types
MEASUREMENT_TYPES = [
    'initial',
    'during_exposure',
    'post_exposure',
    'final_certification'
]

# Test Status Values
TEST_STATUS = {
    'not_started': 'Not Started',
    'in_progress': 'In Progress',
    'paused': 'Paused',
    'completed': 'Completed',
    'failed': 'Failed',
    'aborted': 'Aborted'
}

# QA Log Types
QA_LOG_TYPES = [
    'data_entry',
    'data_validation',
    'calibration',
    'equipment_check',
    'anomaly_detected',
    'corrective_action',
    'audit'
]
