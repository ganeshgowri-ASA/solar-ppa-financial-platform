"""
DIEL-001 Dielectric Withstand Test - Validation Module

This module provides validation functions for test parameters, environmental conditions,
and test results according to IEC 61215 MQT02 requirements.
"""

from typing import Dict, List, Tuple, Any
from utils.config import DIEL_001_CONFIG


def validate_test_parameters(parameters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate test parameters against IEC 61215 MQT02 requirements.

    Args:
        parameters: Dictionary containing test parameters
            - system_voltage: Maximum system voltage (V)
            - test_voltage: Calculated test voltage (V)
            - test_duration: Test duration (seconds)
            - frequency: Test frequency (Hz)

    Returns:
        Dictionary containing:
            - valid: Boolean indicating if parameters are valid
            - errors: List of validation errors
            - warnings: List of validation warnings
            - validated_parameters: Corrected/validated parameters
    """
    errors = []
    warnings = []
    validated = {}

    # Validate system voltage
    system_voltage = parameters.get('system_voltage', 0)
    if system_voltage <= 0:
        errors.append("System voltage must be greater than 0V")
    elif system_voltage < 50:
        warnings.append(f"System voltage ({system_voltage}V) is unusually low")
    elif system_voltage > 1500:
        warnings.append(f"System voltage ({system_voltage}V) is unusually high")
    validated['system_voltage'] = system_voltage

    # Validate test voltage
    config_voltage = DIEL_001_CONFIG['voltage']
    calculated_test_voltage = config_voltage['base_voltage'] + (config_voltage['multiplier'] * system_voltage)
    test_voltage = parameters.get('test_voltage', calculated_test_voltage)

    if test_voltage < config_voltage['min_test_voltage']:
        errors.append(f"Test voltage ({test_voltage}V) below minimum ({config_voltage['min_test_voltage']}V)")
    elif test_voltage > config_voltage['max_test_voltage']:
        errors.append(f"Test voltage ({test_voltage}V) exceeds maximum ({config_voltage['max_test_voltage']}V)")

    # Check if test voltage matches calculated value
    voltage_difference = abs(test_voltage - calculated_test_voltage)
    if voltage_difference > config_voltage['tolerance']:
        warnings.append(
            f"Test voltage ({test_voltage}V) differs from calculated value "
            f"({calculated_test_voltage}V) by more than tolerance ({config_voltage['tolerance']}V)"
        )

    validated['test_voltage'] = test_voltage
    validated['calculated_test_voltage'] = calculated_test_voltage

    # Validate test duration
    config_duration = DIEL_001_CONFIG['duration']
    test_duration = parameters.get('test_duration', config_duration['nominal'])

    if test_duration < config_duration['min']:
        errors.append(f"Test duration ({test_duration}s) below minimum ({config_duration['min']}s)")
    elif test_duration > config_duration['max']:
        errors.append(f"Test duration ({test_duration}s) exceeds maximum ({config_duration['max']}s)")

    validated['test_duration'] = test_duration

    # Validate frequency
    config_electrical = DIEL_001_CONFIG['electrical']
    frequency = parameters.get('frequency', config_electrical['frequency'])

    if frequency not in [50, 60]:
        errors.append(f"Test frequency ({frequency}Hz) must be 50Hz or 60Hz")

    validated['frequency'] = frequency

    # Validate ramp rate
    ramp_rate = parameters.get('ramp_rate', config_voltage['ramp_rate'])
    if ramp_rate <= 0:
        errors.append("Voltage ramp rate must be greater than 0 V/s")
    elif ramp_rate > 1000:
        warnings.append(f"Ramp rate ({ramp_rate}V/s) is very high - may cause transients")

    validated['ramp_rate'] = ramp_rate

    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings,
        'validated_parameters': validated
    }


def validate_environment(conditions: Dict[str, float]) -> Dict[str, Any]:
    """
    Validate environmental conditions for the test.

    Args:
        conditions: Dictionary containing environmental measurements
            - temperature: Temperature in °C
            - humidity: Relative humidity in %
            - pressure: Atmospheric pressure in kPa

    Returns:
        Dictionary containing:
            - valid: Boolean indicating if conditions are acceptable
            - errors: List of validation errors
            - warnings: List of validation warnings
            - status: 'optimal', 'acceptable', or 'out_of_spec'
    """
    errors = []
    warnings = []
    config_env = DIEL_001_CONFIG['environment']

    # Validate temperature
    temperature = conditions.get('temperature', 22.5)
    temp_min = config_env['temperature_min']
    temp_max = config_env['temperature_max']
    temp_tolerance = config_env['temperature_tolerance']

    if temperature < temp_min - temp_tolerance:
        errors.append(f"Temperature ({temperature}°C) below acceptable range ({temp_min - temp_tolerance}°C)")
    elif temperature < temp_min:
        warnings.append(f"Temperature ({temperature}°C) below optimal ({temp_min}°C)")
    elif temperature > temp_max + temp_tolerance:
        errors.append(f"Temperature ({temperature}°C) above acceptable range ({temp_max + temp_tolerance}°C)")
    elif temperature > temp_max:
        warnings.append(f"Temperature ({temperature}°C) above optimal ({temp_max}°C)")

    # Validate humidity
    humidity = conditions.get('humidity', 60)
    humid_min = config_env['humidity_min']
    humid_max = config_env['humidity_max']
    humid_tolerance = config_env['humidity_tolerance']

    if humidity < humid_min - humid_tolerance:
        errors.append(f"Humidity ({humidity}%RH) below acceptable range ({humid_min - humid_tolerance}%RH)")
    elif humidity < humid_min:
        warnings.append(f"Humidity ({humidity}%RH) below optimal ({humid_min}%RH)")
    elif humidity > humid_max + humid_tolerance:
        errors.append(f"Humidity ({humidity}%RH) above acceptable range ({humid_max + humid_tolerance}%RH)")
    elif humidity > humid_max:
        warnings.append(f"Humidity ({humidity}%RH) above optimal ({humid_max}%RH)")

    # Validate atmospheric pressure
    pressure = conditions.get('pressure', config_env['pressure_nominal'])
    pressure_min = config_env['pressure_min']
    pressure_max = config_env['pressure_max']

    if pressure < pressure_min:
        errors.append(f"Atmospheric pressure ({pressure}kPa) below minimum ({pressure_min}kPa)")
    elif pressure > pressure_max:
        errors.append(f"Atmospheric pressure ({pressure}kPa) above maximum ({pressure_max}kPa)")

    # Determine status
    if len(errors) > 0:
        status = 'out_of_spec'
    elif len(warnings) > 0:
        status = 'acceptable'
    else:
        status = 'optimal'

    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings,
        'status': status,
        'temperature_ok': temp_min <= temperature <= temp_max,
        'humidity_ok': humid_min <= humidity <= humid_max,
        'pressure_ok': pressure_min <= pressure <= pressure_max
    }


def validate_test_results(results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate test results and determine pass/fail status.

    Args:
        results: Dictionary containing test results
            - max_leakage_current: Maximum measured leakage current (μA)
            - avg_leakage_current: Average leakage current (μA)
            - breakdown_occurred: Boolean indicating if breakdown occurred
            - post_test_insulation: Post-test insulation resistance (MΩ)

    Returns:
        Dictionary containing:
            - test_result: 'PASS', 'FAIL', or 'MARGINAL'
            - pass_fail_reasons: List of reasons for result
            - risk_score: Numerical risk score (0-1)
            - risk_level: Risk category
            - recommendations: List of recommendations
    """
    reasons = []
    config_pf = DIEL_001_CONFIG['pass_fail']
    config_electrical = DIEL_001_CONFIG['electrical']

    # Check for breakdown
    breakdown = results.get('breakdown_occurred', False)
    if breakdown:
        return {
            'test_result': 'FAIL',
            'pass_fail_reasons': ['Dielectric breakdown occurred during test'],
            'risk_score': 1.0,
            'risk_level': 'fail',
            'recommendations': [
                'Module has failed catastrophically',
                'Do not use this module',
                'Investigate root cause of failure',
                'Check for manufacturing defects'
            ]
        }

    # Check leakage current
    max_leakage = results.get('max_leakage_current', 0)
    avg_leakage = results.get('avg_leakage_current', 0)
    max_allowed = config_pf['max_leakage_current']

    leakage_pass = True
    if max_leakage > max_allowed:
        leakage_pass = False
        reasons.append(f"Maximum leakage current ({max_leakage:.2f}μA) exceeds limit ({max_allowed}μA)")

    # Check post-test insulation resistance
    post_insulation = results.get('post_test_insulation', 0)
    min_insulation = config_pf['min_insulation_resistance']

    insulation_pass = True
    if post_insulation < min_insulation:
        insulation_pass = False
        reasons.append(
            f"Post-test insulation resistance ({post_insulation:.1f}MΩ) "
            f"below minimum ({min_insulation}MΩ)"
        )

    # Calculate risk score
    leakage_ratio = max_leakage / max_allowed if max_allowed > 0 else 0
    insulation_ratio = min_insulation / post_insulation if post_insulation > 0 else 1
    risk_score = (leakage_ratio * 0.6 + insulation_ratio * 0.4)
    risk_score = min(1.0, max(0.0, risk_score))

    # Determine risk level
    risk_level = 'pass'
    for level_name, level_config in DIEL_001_CONFIG['risk_levels'].items():
        if level_config['min'] <= risk_score < level_config['max']:
            risk_level = level_name
            break

    # Determine overall result
    if not leakage_pass or not insulation_pass:
        test_result = 'FAIL'
    elif risk_score > 0.2:
        test_result = 'MARGINAL'
        reasons.append('Test parameters indicate marginal performance')
    else:
        test_result = 'PASS'
        reasons.append('All test criteria met successfully')

    # Generate recommendations
    recommendations = _generate_recommendations(
        test_result, max_leakage, avg_leakage, post_insulation, risk_score
    )

    return {
        'test_result': test_result,
        'pass_fail_reasons': reasons,
        'risk_score': risk_score,
        'risk_level': risk_level,
        'recommendations': recommendations
    }


def _generate_recommendations(
    test_result: str,
    max_leakage: float,
    avg_leakage: float,
    post_insulation: float,
    risk_score: float
) -> List[str]:
    """Generate recommendations based on test results."""
    recommendations = []
    config_pf = DIEL_001_CONFIG['pass_fail']

    if test_result == 'PASS':
        recommendations.append('Module passed dielectric withstand test')
        if risk_score < 0.1:
            recommendations.append('Excellent insulation integrity')
        recommendations.append('Module suitable for installation')
        recommendations.append('Maintain proper installation practices')

    elif test_result == 'MARGINAL':
        recommendations.append('Module performance is marginal')
        recommendations.append('Consider retesting to confirm results')

        if max_leakage > config_pf['max_leakage_current'] * 0.8:
            recommendations.append('Leakage current approaching maximum limit')
            recommendations.append('Investigate potential insulation degradation')

        if post_insulation < config_pf['min_insulation_resistance'] * 1.2:
            recommendations.append('Insulation resistance is lower than ideal')
            recommendations.append('Monitor module performance closely after installation')

        recommendations.append('Perform additional quality checks')

    else:  # FAIL
        recommendations.append('Module failed dielectric withstand test')
        recommendations.append('Do not install this module')

        if max_leakage > config_pf['max_leakage_current']:
            recommendations.append('Excessive leakage current indicates insulation damage')

        if post_insulation < config_pf['min_insulation_resistance']:
            recommendations.append('Insufficient insulation resistance')

        recommendations.append('Return module to manufacturer')
        recommendations.append('Investigate root cause of failure')

    return recommendations


def validate_test_sequence(sequence_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate that test sequence was executed correctly.

    Args:
        sequence_data: Dictionary containing test sequence information
            - steps_completed: List of completed steps
            - step_durations: Dictionary of step durations
            - sequence_interrupted: Boolean indicating interruption

    Returns:
        Dictionary containing:
            - valid: Boolean indicating if sequence is valid
            - errors: List of sequence violations
            - warnings: List of sequence warnings
    """
    errors = []
    warnings = []
    config_seq = DIEL_001_CONFIG['sequence']

    required_steps = [
        'pre_inspection',
        'stabilization',
        'ramp_up',
        'hold_duration',
        'ramp_down',
        'post_inspection'
    ]

    steps_completed = sequence_data.get('steps_completed', [])
    step_durations = sequence_data.get('step_durations', {})

    # Check all required steps completed
    for step in required_steps:
        if step not in steps_completed:
            errors.append(f"Required step '{step}' was not completed")

    # Validate step durations
    if 'hold_duration' in step_durations:
        hold_time = step_durations['hold_duration']
        if hold_time < config_seq['hold_duration']:
            errors.append(
                f"Hold duration ({hold_time}s) less than required "
                f"({config_seq['hold_duration']}s)"
            )

    # Check for interruptions
    if sequence_data.get('sequence_interrupted', False):
        errors.append('Test sequence was interrupted')

    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings
    }
