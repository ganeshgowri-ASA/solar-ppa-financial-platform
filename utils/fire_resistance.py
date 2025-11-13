"""
Fire Resistance Protocol (FIRE-001) - IEC 61730 Standard
Comprehensive fire safety assessment and testing protocol utilities

This module implements fire resistance testing and certification protocols
for photovoltaic module installations based on IEC 61730 standard.
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime
import numpy as np
from utils.config import (
    FIRE_RESISTANCE_WEIGHTS,
    FIRE_CLASSES,
    MATERIAL_FIRE_RATINGS,
    ELECTRICAL_RATINGS,
    INSTALLATION_REQUIREMENTS,
    IEC_61730_TESTS,
    FIRE_SEVERITY_LEVELS,
    FIRE_VALIDATION_THRESHOLDS
)


def assess_material_fire_resistance(
    backsheet_material: str,
    backsheet_fire_rating: str,
    frame_material: str,
    junction_box_material: str,
    encapsulant_type: str,
    glass_thickness_mm: float,
    protective_coating: bool = False
) -> Dict[str, any]:
    """
    Assess fire resistance of PV module materials per IEC 61730-2 MST 23

    Args:
        backsheet_material: Type of backsheet material (e.g., 'TPT', 'TPE', 'PET')
        backsheet_fire_rating: UL 94 rating ('V-0', 'V-1', 'V-2', 'HB', 'NONE')
        frame_material: Frame material type ('ALUMINUM', 'STEEL', 'FRAMELESS')
        junction_box_material: Junction box material ('POLYCARBONATE', 'ABS', 'METAL')
        encapsulant_type: Encapsulant material ('EVA', 'POE', 'PVB', 'SILICONE')
        glass_thickness_mm: Front glass thickness in millimeters
        protective_coating: Whether protective fire-resistant coating is applied

    Returns:
        Dictionary with:
        - resistance_score: float (0-1)
        - resistance_level: str
        - fire_rating: str (UL 94 rating)
        - test_requirements: List[str]
        - certification_needed: List[str]
        - risk_factors: List[str]
        - recommendations: List[str]
    """

    score = 0.0
    risk_factors = []
    recommendations = []
    test_requirements = []
    certifications = []

    # Backsheet assessment (40% weight)
    if backsheet_fire_rating in MATERIAL_FIRE_RATINGS:
        backsheet_score = MATERIAL_FIRE_RATINGS[backsheet_fire_rating]['score']
        score += backsheet_score * 0.40

        if backsheet_score < 0.70:
            risk_factors.append(f"Backsheet fire rating {backsheet_fire_rating} below recommended V-1")
            recommendations.append("Consider upgrading to V-1 or V-0 rated backsheet material")
    else:
        risk_factors.append("Unknown backsheet fire rating")
        recommendations.append("Obtain UL 94 fire rating certification for backsheet")

    # Frame material assessment (20% weight)
    frame_scores = {
        'ALUMINUM': 1.0,
        'STEEL': 1.0,
        'FRAMELESS': 0.90,
        'COMPOSITE': 0.70
    }
    frame_score = frame_scores.get(frame_material, 0.50)
    score += frame_score * 0.20

    if frame_score < 0.90:
        risk_factors.append(f"Frame material {frame_material} has reduced fire resistance")
        recommendations.append("Use aluminum or steel frames for optimal fire safety")

    # Junction box material (15% weight)
    jbox_scores = {
        'METAL': 1.0,
        'POLYCARBONATE': 0.90,
        'ABS': 0.75,
        'PLASTIC': 0.50
    }
    jbox_score = jbox_scores.get(junction_box_material, 0.50)
    score += jbox_score * 0.15

    if jbox_score < 0.75:
        risk_factors.append(f"Junction box material {junction_box_material} below recommended standard")
        recommendations.append("Use polycarbonate or metal junction boxes")

    # Encapsulant assessment (15% weight)
    encapsulant_scores = {
        'SILICONE': 1.0,
        'POE': 0.90,
        'EVA': 0.80,
        'PVB': 0.85,
        'TPU': 0.75
    }
    encap_score = encapsulant_scores.get(encapsulant_type, 0.60)
    score += encap_score * 0.15

    # Glass thickness (10% weight)
    if glass_thickness_mm >= 4.0:
        glass_score = 1.0
    elif glass_thickness_mm >= 3.2:
        glass_score = 0.90
    elif glass_thickness_mm >= 2.5:
        glass_score = 0.75
        risk_factors.append("Glass thickness below standard 3.2mm")
        recommendations.append("Use minimum 3.2mm tempered glass for fire resistance")
    else:
        glass_score = 0.50
        risk_factors.append("Glass thickness critically low for fire safety")
        recommendations.append("Upgrade to minimum 3.2mm tempered glass")

    score += glass_score * 0.10

    # Protective coating bonus
    if protective_coating:
        score = min(1.0, score * 1.05)
        recommendations.append("Protective coating provides additional fire resistance")
    else:
        recommendations.append("Consider applying fire-resistant protective coating")

    # Determine resistance level
    if score >= 0.85:
        resistance_level = 'EXCELLENT'
    elif score >= 0.70:
        resistance_level = 'GOOD'
    elif score >= 0.50:
        resistance_level = 'ACCEPTABLE'
    else:
        resistance_level = 'INADEQUATE'
        risk_factors.append("Overall material fire resistance below acceptable standards")

    # Test requirements
    test_requirements.extend([
        'IEC 61730-2 MST 23 (Fire Test)',
        'UL 94 Vertical Burn Test',
        'IEC 61730-2 MST 12 (Hot Spot Endurance)',
        'Visual Inspection per IEC 61730-2 MST 01'
    ])

    # Required certifications
    certifications.extend([
        'IEC 61730 Module Safety Qualification',
        'UL 1703 (US) or IEC 61215 (International)',
        'UL 94 Fire Rating for Materials'
    ])

    if score < 0.70:
        certifications.append('Additional fire spread testing required')

    return {
        'resistance_score': round(score, 3),
        'resistance_level': resistance_level,
        'fire_rating': backsheet_fire_rating,
        'test_requirements': test_requirements,
        'certification_needed': certifications,
        'risk_factors': risk_factors,
        'recommendations': recommendations,
        'material_breakdown': {
            'backsheet': round(backsheet_score * 0.40, 3),
            'frame': round(frame_score * 0.20, 3),
            'junction_box': round(jbox_score * 0.15, 3),
            'encapsulant': round(encap_score * 0.15, 3),
            'glass': round(glass_score * 0.10, 3)
        }
    }


def assess_electrical_fire_safety(
    junction_box_rating: str,
    wire_insulation_type: str,
    conduit_type: str,
    has_arc_fault_protection: bool,
    has_ground_fault_protection: bool,
    conductor_sizing_adequate: bool,
    max_system_voltage: float,
    dc_disconnect_rated: bool = True
) -> Dict[str, any]:
    """
    Assess electrical fire safety compliance per IEC 61730-2 MST 50

    Args:
        junction_box_rating: Junction box standard rating
        wire_insulation_type: Wire insulation type and temperature rating
        conduit_type: Electrical conduit material type
        has_arc_fault_protection: Arc fault circuit interrupter installed
        has_ground_fault_protection: Ground fault protection installed
        conductor_sizing_adequate: Conductors properly sized for current
        max_system_voltage: Maximum DC system voltage
        dc_disconnect_rated: DC-rated disconnect switches used

    Returns:
        Dictionary with electrical fire safety assessment
    """

    score = 0.0
    risk_factors = []
    recommendations = []
    test_requirements = []
    certifications = []

    # Junction box rating (25% weight)
    jbox_data = ELECTRICAL_RATINGS['junction_box'].get(junction_box_rating)
    if jbox_data:
        jbox_score = jbox_data['score']
        score += jbox_score * 0.25

        if jbox_score < 0.90:
            risk_factors.append(f"Junction box rating {junction_box_rating} below UL 1741 standard")
            recommendations.append("Upgrade to UL 1741 rated junction boxes")
    else:
        jbox_score = 0.50
        score += jbox_score * 0.25
        risk_factors.append("Unknown junction box rating")
        recommendations.append("Verify junction box meets UL 1703 or IEC 60529 IP67")

    # Wire insulation (20% weight)
    wire_data = ELECTRICAL_RATINGS['wire_insulation'].get(wire_insulation_type)
    if wire_data:
        wire_score = wire_data['score']
        score += wire_score * 0.20

        if wire_score < 0.85:
            risk_factors.append(f"Wire insulation {wire_insulation_type} below 90°C rating")
            recommendations.append("Use THHN or equivalent 90°C rated wire")
    else:
        wire_score = 0.60
        score += wire_score * 0.20
        risk_factors.append("Unknown wire insulation rating")

    # Conduit type (15% weight)
    conduit_data = ELECTRICAL_RATINGS['conduit'].get(conduit_type)
    if conduit_data:
        conduit_score = conduit_data['score']
        score += conduit_score * 0.15

        if conduit_score < 0.75:
            recommendations.append("Consider metallic conduit for improved fire safety")
    else:
        conduit_score = 0.50
        score += conduit_score * 0.15

    # Arc fault protection (15% weight)
    if has_arc_fault_protection:
        score += 1.0 * 0.15
        recommendations.append("Arc fault protection provides excellent fire prevention")
    else:
        score += 0.30 * 0.15
        risk_factors.append("No arc fault circuit interrupter (AFCI) installed")
        recommendations.append("Install arc fault protection per NEC 690.11 (required since 2011)")
        certifications.append("UL 1699B AFCI certification required")

    # Ground fault protection (15% weight)
    if has_ground_fault_protection:
        score += 1.0 * 0.15
    else:
        score += 0.50 * 0.15
        risk_factors.append("Ground fault protection not confirmed")
        recommendations.append("Verify ground fault protection per NEC 690.5")

    # Conductor sizing (10% weight)
    if conductor_sizing_adequate:
        score += 1.0 * 0.10
    else:
        score += 0.20 * 0.10
        risk_factors.append("Conductor sizing inadequate - overheating risk")
        recommendations.append("Recalculate conductor sizing per NEC 690.8 (125% of Isc)")

    # System voltage considerations
    if max_system_voltage > 1000:
        risk_factors.append(f"High voltage system ({max_system_voltage}V) requires enhanced safety")
        recommendations.append("Implement enhanced isolation and arc detection for >1000V systems")
        test_requirements.append("High Voltage Isolation Test per IEC 61730-2 MST 15")

    # DC disconnect rating
    if not dc_disconnect_rated:
        risk_factors.append("DC disconnect switches not rated for DC operation")
        recommendations.append("Use only DC-rated disconnect switches to prevent arcing")
        score *= 0.85

    # Determine safety level
    if score >= 0.85:
        safety_level = 'EXCELLENT'
    elif score >= 0.70:
        safety_level = 'GOOD'
    elif score >= 0.50:
        safety_level = 'ACCEPTABLE'
    else:
        safety_level = 'INADEQUATE'
        risk_factors.append("Electrical fire safety below minimum standards")

    # Test requirements
    test_requirements.extend([
        'IEC 61730-2 MST 50 (Reverse Current Overload)',
        'UL 1703 Electrical Testing',
        'Arc Fault Testing per UL 1699B',
        'Ground Continuity Test',
        'Insulation Resistance Test (Megger)'
    ])

    # Certifications
    certifications.extend([
        'UL 1741 (Inverters)',
        'UL 1703 (Modules)',
        'IEC 61730 Electrical Safety',
        'NEC 690 Compliance'
    ])

    if has_arc_fault_protection:
        certifications.append('UL 1699B (Arc Fault Protection)')

    return {
        'safety_score': round(score, 3),
        'safety_level': safety_level,
        'test_requirements': test_requirements,
        'certification_needed': certifications,
        'risk_factors': risk_factors,
        'recommendations': recommendations,
        'electrical_breakdown': {
            'junction_box': round(jbox_score * 0.25, 3),
            'wire_insulation': round(wire_score * 0.20, 3),
            'conduit': round(conduit_score * 0.15, 3),
            'arc_fault_protection': round((1.0 if has_arc_fault_protection else 0.30) * 0.15, 3),
            'ground_fault_protection': round((1.0 if has_ground_fault_protection else 0.50) * 0.15, 3),
            'conductor_sizing': round((1.0 if conductor_sizing_adequate else 0.20) * 0.10, 3)
        }
    }


def assess_installation_fire_compliance(
    mounting_type: str,
    roof_penetrations: int,
    clearance_distances: Dict[str, float],
    fire_barrier_installed: bool,
    fire_suppression_type: str,
    building_fire_rating: str,
    roof_access_adequate: bool = True
) -> Dict[str, any]:
    """
    Assess installation fire safety compliance per IEC 61730-2

    Args:
        mounting_type: Installation mounting type
        roof_penetrations: Number of roof penetrations
        clearance_distances: Dict with clearance measurements (mm)
        fire_barrier_installed: Whether fire barrier is installed
        fire_suppression_type: Type of fire suppression system
        building_fire_rating: Building fire resistance rating
        roof_access_adequate: Adequate roof access for firefighters

    Returns:
        Dictionary with installation fire compliance assessment
    """

    score = 0.0
    risk_factors = []
    recommendations = []
    compliance_items = []

    # Mounting type assessment (30% weight)
    mount_data = INSTALLATION_REQUIREMENTS['mounting_fire_ratings'].get(mounting_type)
    if mount_data:
        mount_score = mount_data['score']
        score += mount_score * 0.30

        if mount_data['fire_barrier_required'] and not fire_barrier_installed:
            risk_factors.append(f"Fire barrier required for {mounting_type} but not installed")
            recommendations.append("Install fire-rated barrier between modules and roof surface")
            score -= 0.10
        elif fire_barrier_installed:
            compliance_items.append("Fire barrier properly installed")
            score += 0.05
    else:
        mount_score = 0.50
        score += mount_score * 0.30
        risk_factors.append(f"Unknown mounting type: {mounting_type}")

    # Clearance distances (25% weight)
    required = INSTALLATION_REQUIREMENTS['clearance_distances']
    clearance_score = 1.0

    for key, min_distance in required.items():
        actual = clearance_distances.get(key, 0)
        if actual < min_distance:
            clearance_score -= 0.25
            risk_factors.append(f"{key} clearance {actual}mm below required {min_distance}mm")
            recommendations.append(f"Increase {key} clearance to minimum {min_distance}mm")

    clearance_score = max(0.0, clearance_score)
    score += clearance_score * 0.25

    if clearance_score == 1.0:
        compliance_items.append("All clearance distances meet requirements")

    # Roof penetrations (15% weight)
    if roof_penetrations == 0:
        penetration_score = 1.0
        compliance_items.append("No roof penetrations - optimal fire safety")
    elif roof_penetrations <= 4:
        penetration_score = 0.90
        recommendations.append("Ensure all roof penetrations are properly sealed and flashed")
    elif roof_penetrations <= 10:
        penetration_score = 0.75
        risk_factors.append(f"{roof_penetrations} roof penetrations increase fire spread risk")
        recommendations.append("Minimize roof penetrations in future installations")
    else:
        penetration_score = 0.50
        risk_factors.append(f"Excessive roof penetrations ({roof_penetrations})")
        recommendations.append("Consolidate roof penetrations and add fire-stop materials")

    score += penetration_score * 0.15

    # Fire suppression system (15% weight)
    suppression_data = INSTALLATION_REQUIREMENTS['fire_suppression'].get(fire_suppression_type)
    if suppression_data:
        suppression_score = suppression_data['score']
        score += suppression_score * 0.15

        # Apply multiplier to overall score
        score *= suppression_data['multiplier']

        if fire_suppression_type == 'AUTOMATIC_SPRINKLER':
            compliance_items.append("Automatic fire suppression system installed")
        elif fire_suppression_type == 'NONE':
            recommendations.append("Consider installing fire suppression system")
    else:
        suppression_score = 0.50
        score += suppression_score * 0.15

    # Building fire rating (10% weight)
    building_scores = {
        'TYPE_I': 1.0,    # Fire-resistive
        'TYPE_II': 0.90,   # Non-combustible
        'TYPE_III': 0.75,  # Ordinary
        'TYPE_IV': 0.70,   # Heavy timber
        'TYPE_V': 0.60     # Wood frame
    }
    building_score = building_scores.get(building_fire_rating, 0.50)
    score += building_score * 0.10

    if building_score < 0.75:
        risk_factors.append(f"Building type {building_fire_rating} has limited fire resistance")
        recommendations.append("Additional fire protection measures recommended for building type")

    # Roof access (5% weight)
    if roof_access_adequate:
        score += 1.0 * 0.05
        compliance_items.append("Adequate roof access for emergency responders")
    else:
        score += 0.50 * 0.05
        risk_factors.append("Limited roof access for firefighters")
        recommendations.append("Provide clear access pathways per fire code requirements")

    # Ensure score doesn't exceed 1.0
    score = min(1.0, score)

    # Determine compliance level
    if score >= 0.85:
        compliance_level = 'FULL_COMPLIANCE'
    elif score >= 0.70:
        compliance_level = 'SUBSTANTIAL_COMPLIANCE'
    elif score >= 0.50:
        compliance_level = 'PARTIAL_COMPLIANCE'
    else:
        compliance_level = 'NON_COMPLIANT'
        risk_factors.append("Installation does not meet minimum fire safety standards")

    return {
        'compliance_score': round(score, 3),
        'compliance_level': compliance_level,
        'compliance_items': compliance_items,
        'risk_factors': risk_factors,
        'recommendations': recommendations,
        'installation_breakdown': {
            'mounting_type': round(mount_score * 0.30, 3),
            'clearance_distances': round(clearance_score * 0.25, 3),
            'roof_penetrations': round(penetration_score * 0.15, 3),
            'fire_suppression': round(suppression_score * 0.15, 3),
            'building_rating': round(building_score * 0.10, 3),
            'roof_access': round((1.0 if roof_access_adequate else 0.50) * 0.05, 3)
        }
    }


def assess_environmental_fire_factors(
    climate_zone: str,
    wildfire_risk_zone: str,
    ambient_temp_max: float,
    vegetation_proximity_m: float,
    wind_exposure: str,
    historical_fire_incidents: int = 0
) -> Dict[str, any]:
    """
    Assess environmental factors affecting fire risk

    Args:
        climate_zone: Climate classification ('TROPICAL', 'ARID', 'TEMPERATE', 'COLD')
        wildfire_risk_zone: Wildfire risk level ('EXTREME', 'HIGH', 'MODERATE', 'LOW')
        ambient_temp_max: Maximum ambient temperature (°C)
        vegetation_proximity_m: Distance to nearest vegetation (meters)
        wind_exposure: Wind exposure level ('HIGH', 'MODERATE', 'LOW')
        historical_fire_incidents: Number of fire incidents in area (last 10 years)

    Returns:
        Dictionary with environmental fire risk assessment
    """

    score = 1.0
    risk_factors = []
    recommendations = []

    # Wildfire risk zone (40% weight)
    wildfire_scores = {
        'EXTREME': 0.40,
        'HIGH': 0.60,
        'MODERATE': 0.80,
        'LOW': 1.0,
        'MINIMAL': 1.0
    }
    wildfire_score = wildfire_scores.get(wildfire_risk_zone, 0.70)
    score *= wildfire_score ** 0.40

    if wildfire_risk_zone in ['EXTREME', 'HIGH']:
        risk_factors.append(f"Located in {wildfire_risk_zone} wildfire risk zone")
        recommendations.append("Implement enhanced fire detection and suppression systems")
        recommendations.append("Create and maintain defensible space around installation")

    # Climate zone (20% weight)
    climate_scores = {
        'ARID': 0.70,      # Hot, dry climates
        'TROPICAL': 0.85,   # Hot, humid climates
        'TEMPERATE': 0.95,  # Moderate climates
        'COLD': 1.0         # Cold climates
    }
    climate_score = climate_scores.get(climate_zone, 0.80)
    score *= climate_score ** 0.20

    if climate_zone == 'ARID':
        risk_factors.append("Arid climate increases fire spread risk")
        recommendations.append("Install fire-resistant vegetation and barriers")

    # Maximum ambient temperature (15% weight)
    if ambient_temp_max > 50:
        temp_score = 0.60
        risk_factors.append(f"Extreme ambient temperatures ({ambient_temp_max}°C)")
        recommendations.append("Use high-temperature rated components")
    elif ambient_temp_max > 40:
        temp_score = 0.75
        recommendations.append("Monitor system temperature during peak heat periods")
    elif ambient_temp_max > 30:
        temp_score = 0.90
    else:
        temp_score = 1.0

    score *= temp_score ** 0.15

    # Vegetation proximity (15% weight)
    if vegetation_proximity_m < 3:
        veg_score = 0.50
        risk_factors.append(f"Vegetation within {vegetation_proximity_m}m - fire spread risk")
        recommendations.append("Clear vegetation to minimum 10m from array")
    elif vegetation_proximity_m < 10:
        veg_score = 0.75
        recommendations.append("Maintain vegetation clearance at 10m minimum")
    elif vegetation_proximity_m < 30:
        veg_score = 0.90
    else:
        veg_score = 1.0

    score *= veg_score ** 0.15

    # Wind exposure (5% weight)
    wind_scores = {
        'HIGH': 0.70,
        'MODERATE': 0.85,
        'LOW': 1.0
    }
    wind_score = wind_scores.get(wind_exposure, 0.80)
    score *= wind_score ** 0.05

    if wind_exposure == 'HIGH':
        risk_factors.append("High wind exposure increases fire spread rate")
        recommendations.append("Install wind barriers and secure mounting systems")

    # Historical incidents (5% weight)
    if historical_fire_incidents > 5:
        history_score = 0.50
        risk_factors.append(f"{historical_fire_incidents} fire incidents in area (last 10 years)")
        recommendations.append("Implement comprehensive fire monitoring and early warning system")
    elif historical_fire_incidents > 2:
        history_score = 0.75
        recommendations.append("Review fire incident reports and implement preventive measures")
    else:
        history_score = 1.0

    score *= history_score ** 0.05

    # Determine risk level
    if score >= 0.85:
        risk_level = 'LOW'
    elif score >= 0.70:
        risk_level = 'MODERATE'
    elif score >= 0.50:
        risk_level = 'HIGH'
    else:
        risk_level = 'EXTREME'

    return {
        'environmental_score': round(score, 3),
        'risk_level': risk_level,
        'risk_factors': risk_factors,
        'recommendations': recommendations,
        'environmental_breakdown': {
            'wildfire_zone': round(wildfire_score, 3),
            'climate': round(climate_score, 3),
            'temperature': round(temp_score, 3),
            'vegetation': round(veg_score, 3),
            'wind': round(wind_score, 3),
            'history': round(history_score, 3)
        }
    }


def calculate_overall_fire_resistance_rating(
    material_assessment: Dict,
    electrical_assessment: Dict,
    installation_assessment: Dict,
    environmental_assessment: Dict
) -> Dict[str, any]:
    """
    Calculate overall fire resistance rating per IEC 61730

    Args:
        material_assessment: Results from assess_material_fire_resistance()
        electrical_assessment: Results from assess_electrical_fire_safety()
        installation_assessment: Results from assess_installation_fire_compliance()
        environmental_assessment: Results from assess_environmental_fire_factors()

    Returns:
        Comprehensive fire resistance rating with:
        - overall_score: Combined weighted score
        - fire_class: IEC 61730 fire class (A, B, C, UNRATED)
        - certification_status: Overall certification status
        - required_tests: Complete list of required tests
        - all_risk_factors: Combined risk factors
        - all_recommendations: Combined recommendations
        - pass_criteria: Pass/fail status for validation
        - traceability_data: Audit trail information
    """

    weights = FIRE_RESISTANCE_WEIGHTS

    # Calculate weighted overall score
    overall_score = (
        material_assessment['resistance_score'] * weights['material'] +
        electrical_assessment['safety_score'] * weights['electrical'] +
        installation_assessment['compliance_score'] * weights['installation'] +
        environmental_assessment['environmental_score'] * weights['environmental']
    )

    # Determine fire class per IEC 61730
    fire_class = 'UNRATED'
    fire_class_data = None

    for class_name in ['A', 'B', 'C']:
        if overall_score >= FIRE_CLASSES[class_name]['min_score']:
            fire_class = class_name
            fire_class_data = FIRE_CLASSES[class_name]
            break

    if fire_class == 'UNRATED':
        fire_class_data = FIRE_CLASSES['UNRATED']

    # Determine fire severity level
    severity_level = 'MODERATE'
    severity_data = None

    for level, data in FIRE_SEVERITY_LEVELS.items():
        if data['min_score'] <= overall_score <= data['max_score']:
            severity_level = level
            severity_data = data
            break

    # Validation against thresholds
    validation_results = validate_fire_resistance_protocol({
        'material_score': material_assessment['resistance_score'],
        'electrical_score': electrical_assessment['safety_score'],
        'installation_score': installation_assessment['compliance_score'],
        'overall_score': overall_score,
        'fire_class': fire_class
    })

    # Combine all risk factors
    all_risk_factors = []
    all_risk_factors.extend(material_assessment.get('risk_factors', []))
    all_risk_factors.extend(electrical_assessment.get('risk_factors', []))
    all_risk_factors.extend(installation_assessment.get('risk_factors', []))
    all_risk_factors.extend(environmental_assessment.get('risk_factors', []))

    # Combine all recommendations
    all_recommendations = []
    all_recommendations.extend(material_assessment.get('recommendations', []))
    all_recommendations.extend(electrical_assessment.get('recommendations', []))
    all_recommendations.extend(installation_assessment.get('recommendations', []))
    all_recommendations.extend(environmental_assessment.get('recommendations', []))

    # Compile required tests
    required_tests = list(set(
        material_assessment.get('test_requirements', []) +
        electrical_assessment.get('test_requirements', [])
    ))

    # Compile required certifications
    required_certifications = list(set(
        material_assessment.get('certification_needed', []) +
        electrical_assessment.get('certification_needed', [])
    ))

    # Generate certification status
    if validation_results['is_valid']:
        if overall_score >= 0.90:
            cert_status = 'CERTIFIED_CLASS_A'
        elif overall_score >= 0.70:
            cert_status = 'CERTIFIED_CLASS_B'
        elif overall_score >= 0.60:
            cert_status = 'CERTIFIED_CLASS_C'
        else:
            cert_status = 'PROVISIONAL_CERTIFICATION'
    else:
        cert_status = 'NOT_CERTIFIED'

    # Generate traceability data
    traceability = generate_traceability_data(
        protocol_id='FIRE-001',
        assessment_type='COMPREHENSIVE',
        scores={
            'material': material_assessment['resistance_score'],
            'electrical': electrical_assessment['safety_score'],
            'installation': installation_assessment['compliance_score'],
            'environmental': environmental_assessment['environmental_score'],
            'overall': overall_score
        },
        fire_class=fire_class,
        validation_status=validation_results['is_valid']
    )

    return {
        'overall_score': round(overall_score, 3),
        'fire_class': fire_class,
        'fire_class_description': fire_class_data['description'],
        'fire_class_color': fire_class_data['color'],
        'severity_level': severity_level,
        'severity_color': severity_data['color'] if severity_data else '#95A5A6',
        'certification_status': cert_status,
        'validation_results': validation_results,
        'category_scores': {
            'material': round(material_assessment['resistance_score'], 3),
            'electrical': round(electrical_assessment['safety_score'], 3),
            'installation': round(installation_assessment['compliance_score'], 3),
            'environmental': round(environmental_assessment['environmental_score'], 3)
        },
        'weighted_contributions': {
            'material': round(material_assessment['resistance_score'] * weights['material'], 3),
            'electrical': round(electrical_assessment['safety_score'] * weights['electrical'], 3),
            'installation': round(installation_assessment['compliance_score'] * weights['installation'], 3),
            'environmental': round(environmental_assessment['environmental_score'] * weights['environmental'], 3)
        },
        'required_tests': required_tests,
        'required_certifications': required_certifications,
        'risk_factor_count': len(all_risk_factors),
        'all_risk_factors': all_risk_factors,
        'recommendation_count': len(all_recommendations),
        'all_recommendations': all_recommendations,
        'traceability': traceability,
        'assessment_timestamp': datetime.now().isoformat(),
        'standard_reference': 'IEC 61730-1:2016 and IEC 61730-2:2016'
    }


def validate_fire_resistance_protocol(assessment_data: Dict) -> Dict[str, any]:
    """
    Validate fire resistance assessment against IEC 61730 requirements

    Args:
        assessment_data: Dictionary containing assessment scores and fire class

    Returns:
        Dictionary with validation results and pass/fail status
    """

    thresholds = FIRE_VALIDATION_THRESHOLDS
    validation_results = []
    is_valid = True

    # Validate material score
    if assessment_data['material_score'] >= thresholds['min_material_score']:
        validation_results.append({
            'criterion': 'Material Fire Resistance',
            'status': 'PASS',
            'score': assessment_data['material_score'],
            'threshold': thresholds['min_material_score']
        })
    else:
        validation_results.append({
            'criterion': 'Material Fire Resistance',
            'status': 'FAIL',
            'score': assessment_data['material_score'],
            'threshold': thresholds['min_material_score']
        })
        is_valid = False

    # Validate electrical score
    if assessment_data['electrical_score'] >= thresholds['min_electrical_score']:
        validation_results.append({
            'criterion': 'Electrical Fire Safety',
            'status': 'PASS',
            'score': assessment_data['electrical_score'],
            'threshold': thresholds['min_electrical_score']
        })
    else:
        validation_results.append({
            'criterion': 'Electrical Fire Safety',
            'status': 'FAIL',
            'score': assessment_data['electrical_score'],
            'threshold': thresholds['min_electrical_score']
        })
        is_valid = False

    # Validate installation score
    if assessment_data['installation_score'] >= thresholds['min_installation_score']:
        validation_results.append({
            'criterion': 'Installation Fire Compliance',
            'status': 'PASS',
            'score': assessment_data['installation_score'],
            'threshold': thresholds['min_installation_score']
        })
    else:
        validation_results.append({
            'criterion': 'Installation Fire Compliance',
            'status': 'FAIL',
            'score': assessment_data['installation_score'],
            'threshold': thresholds['min_installation_score']
        })
        is_valid = False

    # Validate overall score
    if assessment_data['overall_score'] >= thresholds['min_overall_score']:
        validation_results.append({
            'criterion': 'Overall Fire Resistance',
            'status': 'PASS',
            'score': assessment_data['overall_score'],
            'threshold': thresholds['min_overall_score']
        })
    else:
        validation_results.append({
            'criterion': 'Overall Fire Resistance',
            'status': 'FAIL',
            'score': assessment_data['overall_score'],
            'threshold': thresholds['min_overall_score']
        })
        is_valid = False

    # Validate fire class
    if assessment_data['fire_class'] != 'UNRATED':
        validation_results.append({
            'criterion': 'Fire Class Certification',
            'status': 'PASS',
            'value': assessment_data['fire_class']
        })
    else:
        validation_results.append({
            'criterion': 'Fire Class Certification',
            'status': 'FAIL',
            'value': 'UNRATED'
        })
        is_valid = False

    return {
        'is_valid': is_valid,
        'validation_items': validation_results,
        'pass_count': sum(1 for v in validation_results if v['status'] == 'PASS'),
        'fail_count': sum(1 for v in validation_results if v['status'] == 'FAIL'),
        'validation_timestamp': datetime.now().isoformat()
    }


def generate_traceability_data(
    protocol_id: str,
    assessment_type: str,
    scores: Dict[str, float],
    fire_class: str,
    validation_status: bool
) -> Dict[str, any]:
    """
    Generate traceability and audit trail data for QA purposes

    Args:
        protocol_id: Protocol identifier (e.g., 'FIRE-001')
        assessment_type: Type of assessment performed
        scores: Dictionary of all scores
        fire_class: Determined fire class
        validation_status: Whether assessment passed validation

    Returns:
        Dictionary with complete traceability information
    """

    timestamp = datetime.now()

    return {
        'protocol_id': protocol_id,
        'protocol_version': '1.0.0',
        'standard_reference': 'IEC 61730-1:2016 / IEC 61730-2:2016',
        'assessment_id': f"{protocol_id}-{timestamp.strftime('%Y%m%d%H%M%S')}",
        'assessment_type': assessment_type,
        'assessment_timestamp': timestamp.isoformat(),
        'assessment_date': timestamp.strftime('%Y-%m-%d'),
        'assessment_time': timestamp.strftime('%H:%M:%S'),
        'scores_recorded': scores,
        'fire_class_determined': fire_class,
        'validation_passed': validation_status,
        'assessor': 'Solar PPA Platform - Fire Resistance Module',
        'module_version': '1.0.0',
        'calculations_verified': True,
        'data_integrity_hash': generate_data_hash(scores, fire_class),
        'audit_trail_complete': True
    }


def generate_data_hash(scores: Dict, fire_class: str) -> str:
    """
    Generate simple hash for data integrity verification

    Args:
        scores: Score dictionary
        fire_class: Fire class string

    Returns:
        Hash string for audit purposes
    """
    import hashlib

    data_string = f"{scores}{fire_class}{datetime.now().date().isoformat()}"
    hash_object = hashlib.md5(data_string.encode())
    return hash_object.hexdigest()


def export_protocol_data_json(assessment_results: Dict) -> str:
    """
    Export protocol assessment results to JSON format

    Args:
        assessment_results: Complete assessment results dictionary

    Returns:
        JSON string with formatted protocol data
    """
    import json

    export_data = {
        'protocol': 'FIRE-001',
        'protocol_name': 'Fire Resistance Protocol',
        'standard': 'IEC 61730',
        'export_timestamp': datetime.now().isoformat(),
        'assessment_results': assessment_results
    }

    return json.dumps(export_data, indent=2)


def generate_fire_test_protocol(
    fire_class_target: str,
    system_specs: Dict,
    installation_type: str
) -> Dict[str, any]:
    """
    Generate comprehensive fire test protocol based on IEC 61730

    Args:
        fire_class_target: Target fire class ('A', 'B', 'C')
        system_specs: System specifications dictionary
        installation_type: Type of installation

    Returns:
        Dictionary with complete test protocol
    """

    test_sequence = []

    # Always required tests
    for test_id, test_info in IEC_61730_TESTS.items():
        test_sequence.append({
            'test_id': test_id,
            'test_name': test_info['name'],
            'description': test_info['description'],
            'duration_minutes': test_info['test_duration'],
            'pass_criteria': test_info['pass_criteria'],
            'required': True
        })

    # Additional tests based on target class
    if fire_class_target == 'A':
        test_sequence.append({
            'test_id': 'EXTENDED_FIRE',
            'test_name': 'Extended Fire Exposure Test',
            'description': 'Extended duration fire exposure for Class A certification',
            'duration_minutes': 60,
            'pass_criteria': 'No flame spread, no falling debris',
            'required': True
        })

    # Installation-specific tests
    if installation_type in ['SLOPED_ROOF_ATTACHED', 'BUILDING_INTEGRATED']:
        test_sequence.append({
            'test_id': 'ROOF_ASSEMBLY',
            'test_name': 'Roof Assembly Fire Test',
            'description': 'Fire test of complete roof assembly with modules',
            'duration_minutes': 45,
            'pass_criteria': 'No roof deck penetration, limited flame spread',
            'required': True
        })

    return {
        'protocol_id': 'FIRE-001-TEST-PROTOCOL',
        'target_fire_class': fire_class_target,
        'test_sequence': test_sequence,
        'total_test_duration': sum(t['duration_minutes'] for t in test_sequence),
        'test_count': len(test_sequence),
        'documentation_requirements': [
            'Test plan and procedures',
            'Equipment calibration certificates',
            'Test specimen documentation',
            'Photographic documentation',
            'Test data sheets and measurements',
            'Test report per IEC 61730 format',
            'Certification application documents'
        ],
        'estimated_timeline_days': 14,
        'generated_timestamp': datetime.now().isoformat()
    }


def calculate_fire_risk_score(
    material_score: float,
    electrical_score: float,
    installation_score: float,
    environmental_score: float
) -> Dict[str, any]:
    """
    Calculate fire risk score (inverse of resistance score)

    Args:
        material_score: Material resistance score (0-1)
        electrical_score: Electrical safety score (0-1)
        installation_score: Installation compliance score (0-1)
        environmental_score: Environmental factors score (0-1)

    Returns:
        Dictionary with fire risk analysis
    """

    # Calculate overall resistance
    weights = FIRE_RESISTANCE_WEIGHTS
    overall_resistance = (
        material_score * weights['material'] +
        electrical_score * weights['electrical'] +
        installation_score * weights['installation'] +
        environmental_score * weights['environmental']
    )

    # Risk is inverse of resistance
    overall_risk = 1.0 - overall_resistance

    # Determine risk level
    if overall_risk <= 0.15:
        risk_level = 'MINIMAL'
        risk_description = 'Minimal fire risk - excellent safety measures in place'
    elif overall_risk <= 0.30:
        risk_level = 'LOW'
        risk_description = 'Low fire risk - good safety measures with minor improvements possible'
    elif overall_risk <= 0.40:
        risk_level = 'MODERATE'
        risk_description = 'Moderate fire risk - several improvements recommended'
    elif overall_risk <= 0.60:
        risk_level = 'HIGH'
        risk_description = 'High fire risk - immediate improvements required'
    else:
        risk_level = 'CRITICAL'
        risk_description = 'Critical fire risk - urgent action required'

    return {
        'overall_risk_score': round(overall_risk, 3),
        'overall_resistance_score': round(overall_resistance, 3),
        'risk_level': risk_level,
        'risk_description': risk_description,
        'risk_components': {
            'material_risk': round(1.0 - material_score, 3),
            'electrical_risk': round(1.0 - electrical_score, 3),
            'installation_risk': round(1.0 - installation_score, 3),
            'environmental_risk': round(1.0 - environmental_score, 3)
        }
    }
