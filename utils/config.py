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

# Fire Resistance Protocol (FIRE-001) - IEC 61730 Standard
FIRE_RESISTANCE_WEIGHTS = {
    'material': 0.35,
    'electrical': 0.30,
    'installation': 0.20,
    'environmental': 0.15
}

# IEC 61730 Fire Classes
FIRE_CLASSES = {
    'A': {
        'name': 'Class A',
        'description': 'Effective against severe external fire exposure',
        'spread_rating': 'Flame spread 0-25',
        'min_score': 0.90,
        'color': '#2ECC71'
    },
    'B': {
        'name': 'Class B',
        'description': 'Effective against moderate external fire exposure',
        'spread_rating': 'Flame spread 26-75',
        'min_score': 0.70,
        'color': '#F39C12'
    },
    'C': {
        'name': 'Class C',
        'description': 'Effective against light external fire exposure',
        'spread_rating': 'Flame spread 76-200',
        'min_score': 0.50,
        'color': '#E67E22'
    },
    'UNRATED': {
        'name': 'Unrated',
        'description': 'Does not meet minimum fire resistance requirements',
        'spread_rating': 'Flame spread >200',
        'min_score': 0.0,
        'color': '#E74C3C'
    }
}

# Material Fire Ratings (UL 94 / IEC 61730)
MATERIAL_FIRE_RATINGS = {
    'V-0': {'score': 1.0, 'description': 'Self-extinguishing within 10 seconds'},
    'V-1': {'score': 0.85, 'description': 'Self-extinguishing within 30 seconds'},
    'V-2': {'score': 0.70, 'description': 'Self-extinguishing with dripping allowed'},
    'HB': {'score': 0.50, 'description': 'Slow horizontal burn rate'},
    'NONE': {'score': 0.0, 'description': 'No fire rating'}
}

# Electrical Component Fire Ratings
ELECTRICAL_RATINGS = {
    'junction_box': {
        'UL_1741': {'score': 1.0, 'temp_rating': 90},
        'UL_1703': {'score': 0.95, 'temp_rating': 85},
        'IEC_60529_IP67': {'score': 0.90, 'temp_rating': 80},
        'BASIC': {'score': 0.50, 'temp_rating': 60}
    },
    'wire_insulation': {
        'THHN_90C': {'score': 1.0, 'temp_rating': 90},
        'THWN_75C': {'score': 0.85, 'temp_rating': 75},
        'TW_60C': {'score': 0.60, 'temp_rating': 60}
    },
    'conduit': {
        'METALLIC': {'score': 1.0, 'fire_resistance': 'Excellent'},
        'PVC_SCHEDULE_40': {'score': 0.75, 'fire_resistance': 'Good'},
        'PVC_SCHEDULE_80': {'score': 0.85, 'fire_resistance': 'Very Good'},
        'FLEXIBLE': {'score': 0.50, 'fire_resistance': 'Fair'}
    }
}

# Installation Fire Safety Requirements (IEC 61730-2)
INSTALLATION_REQUIREMENTS = {
    'clearance_distances': {
        'roof_penetration_min': 100,  # mm
        'junction_box_spacing': 50,  # mm
        'combiner_box_clearance': 150,  # mm
        'inverter_clearance': 300  # mm
    },
    'mounting_fire_ratings': {
        'GROUND_MOUNT': {'score': 1.0, 'fire_barrier_required': False},
        'FLAT_ROOF_BALLASTED': {'score': 0.90, 'fire_barrier_required': True},
        'SLOPED_ROOF_ATTACHED': {'score': 0.85, 'fire_barrier_required': True},
        'BUILDING_INTEGRATED': {'score': 0.80, 'fire_barrier_required': True}
    },
    'fire_suppression': {
        'AUTOMATIC_SPRINKLER': {'score': 1.0, 'multiplier': 1.15},
        'MANUAL_EXTINGUISHER': {'score': 0.70, 'multiplier': 1.05},
        'NONE': {'score': 0.50, 'multiplier': 1.0}
    }
}

# IEC 61730 Test Requirements
IEC_61730_TESTS = {
    'MST_23': {
        'name': 'Fire Test',
        'description': 'Module subjected to external fire exposure',
        'test_duration': 30,  # minutes
        'pass_criteria': 'No flame spread beyond specified limits'
    },
    'MST_01': {
        'name': 'Visual Inspection',
        'description': 'Visual examination for damage and defects',
        'test_duration': 0,
        'pass_criteria': 'No visible defects or damage'
    },
    'MST_12': {
        'name': 'Hot Spot Endurance',
        'description': 'Elevated temperature testing',
        'test_duration': 240,  # minutes
        'pass_criteria': 'No ignition or sustained combustion'
    },
    'MST_50': {
        'name': 'Reverse Current Overload',
        'description': 'Electrical fire safety under fault conditions',
        'test_duration': 120,  # minutes
        'pass_criteria': 'No fire, melting, or dangerous conditions'
    }
}

# Fire Risk Severity Levels
FIRE_SEVERITY_LEVELS = {
    'CRITICAL': {'min_score': 0.0, 'max_score': 0.40, 'color': '#E74C3C'},
    'HIGH': {'min_score': 0.40, 'max_score': 0.60, 'color': '#E67E22'},
    'MODERATE': {'min_score': 0.60, 'max_score': 0.75, 'color': '#F39C12'},
    'LOW': {'min_score': 0.75, 'max_score': 0.90, 'color': '#3498DB'},
    'MINIMAL': {'min_score': 0.90, 'max_score': 1.0, 'color': '#2ECC71'}
}

# Validation Thresholds
FIRE_VALIDATION_THRESHOLDS = {
    'min_material_score': 0.50,
    'min_electrical_score': 0.60,
    'min_installation_score': 0.50,
    'min_overall_score': 0.60,
    'required_certifications': ['UL_1703', 'IEC_61730'],
    'max_acceptable_risk': 'MODERATE'
}
