"""
IEC 62716 NH3 Exposure Testing Utility Module
Calculation functions, validation, and compliance checking for ammonia corrosion testing
"""

import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from utils.config import (
    NH3_TEST_PARAMS,
    NH3_PASS_FAIL_CRITERIA,
    IEC_62716_STANDARD_VERSION
)


class NH3ExposureCalculator:
    """Handles calculations for NH3 exposure testing per IEC 62716"""

    @staticmethod
    def calculate_degradation_percent(initial_value: float, current_value: float) -> float:
        """
        Calculate percentage degradation from initial to current value

        Args:
            initial_value: Initial measurement value
            current_value: Current measurement value

        Returns:
            Degradation percentage (positive value indicates degradation)
        """
        if initial_value == 0:
            return 0.0
        degradation = ((initial_value - current_value) / initial_value) * 100
        return round(degradation, 2)

    @staticmethod
    def calculate_fill_factor(voc: float, isc: float, pmax: float) -> float:
        """
        Calculate fill factor from V_oc, I_sc, and P_max

        Args:
            voc: Open circuit voltage (V)
            isc: Short circuit current (A)
            pmax: Maximum power (W)

        Returns:
            Fill factor (0-1)
        """
        if voc == 0 or isc == 0:
            return 0.0
        ff = pmax / (voc * isc)
        return round(ff, 4)

    @staticmethod
    def calculate_total_exposure_hours(cycles: List[Dict]) -> float:
        """
        Calculate total NH3 exposure hours from cycle data

        Args:
            cycles: List of exposure cycle dictionaries

        Returns:
            Total exposure hours
        """
        total_hours = sum(cycle.get('exposure_duration_hours', 0) for cycle in cycles)
        return round(total_hours, 2)

    @staticmethod
    def calculate_exposure_dose(concentration_ppm: float, duration_hours: float) -> float:
        """
        Calculate NH3 exposure dose in ppm·hours

        Args:
            concentration_ppm: NH3 concentration in ppm
            duration_hours: Exposure duration in hours

        Returns:
            Exposure dose (ppm·hours)
        """
        return round(concentration_ppm * duration_hours, 2)

    @staticmethod
    def estimate_remaining_cycles(current_cycle: int, total_hours: float) -> int:
        """
        Estimate remaining test cycles

        Args:
            current_cycle: Current cycle number
            total_hours: Total exposure hours so far

        Returns:
            Estimated remaining cycles
        """
        target_hours = NH3_TEST_PARAMS['total_exposure_hours']
        hours_remaining = max(0, target_hours - total_hours)
        cycle_duration = NH3_TEST_PARAMS['cycle_duration_hours']
        remaining_cycles = int(np.ceil(hours_remaining / cycle_duration))
        return remaining_cycles

    @staticmethod
    def calculate_degradation_rate(measurements: List[Dict]) -> float:
        """
        Calculate average degradation rate per hour

        Args:
            measurements: List of measurement dictionaries with timestamps and degradation

        Returns:
            Degradation rate (%/hour)
        """
        if len(measurements) < 2:
            return 0.0

        # Sort by datetime
        sorted_measurements = sorted(
            measurements,
            key=lambda x: datetime.fromisoformat(str(x['measurement_datetime']))
        )

        first = sorted_measurements[0]
        last = sorted_measurements[-1]

        time_diff = datetime.fromisoformat(str(last['measurement_datetime'])) - \
                   datetime.fromisoformat(str(first['measurement_datetime']))
        hours = time_diff.total_seconds() / 3600

        if hours == 0:
            return 0.0

        degradation_diff = last.get('degradation_percent', 0) - first.get('degradation_percent', 0)
        rate = degradation_diff / hours
        return round(rate, 6)

    @staticmethod
    def project_final_degradation(current_degradation: float, current_hours: float,
                                  target_hours: float = None) -> float:
        """
        Project final degradation based on current rate

        Args:
            current_degradation: Current degradation percentage
            current_hours: Current exposure hours
            target_hours: Target total exposure hours

        Returns:
            Projected final degradation percentage
        """
        if target_hours is None:
            target_hours = NH3_TEST_PARAMS['total_exposure_hours']

        if current_hours == 0:
            return current_degradation

        # Assume linear degradation (conservative estimate)
        rate = current_degradation / current_hours
        projected = rate * target_hours
        return round(projected, 2)


class NH3TestValidator:
    """Validates test parameters and compliance with IEC 62716"""

    @staticmethod
    def validate_nh3_concentration(concentration_ppm: float) -> Tuple[bool, str]:
        """
        Validate NH3 concentration is within acceptable range

        Args:
            concentration_ppm: NH3 concentration in ppm

        Returns:
            Tuple of (is_valid, message)
        """
        min_conc = NH3_TEST_PARAMS['min_concentration_ppm']
        max_conc = NH3_TEST_PARAMS['max_concentration_ppm']
        target = NH3_TEST_PARAMS['standard_concentration_ppm']

        if concentration_ppm < min_conc:
            return False, f"NH3 concentration {concentration_ppm} ppm is below minimum {min_conc} ppm"
        elif concentration_ppm > max_conc:
            return False, f"NH3 concentration {concentration_ppm} ppm exceeds maximum {max_conc} ppm"
        else:
            return True, f"NH3 concentration {concentration_ppm} ppm is within acceptable range ({min_conc}-{max_conc} ppm, target: {target} ppm)"

    @staticmethod
    def validate_temperature(temperature_c: float) -> Tuple[bool, str]:
        """
        Validate test temperature is within acceptable range

        Args:
            temperature_c: Temperature in Celsius

        Returns:
            Tuple of (is_valid, message)
        """
        target = NH3_TEST_PARAMS['test_temperature_c']
        tolerance = NH3_TEST_PARAMS['temperature_tolerance_c']
        min_temp = target - tolerance
        max_temp = target + tolerance

        if temperature_c < min_temp:
            return False, f"Temperature {temperature_c}°C is below minimum {min_temp}°C"
        elif temperature_c > max_temp:
            return False, f"Temperature {temperature_c}°C exceeds maximum {max_temp}°C"
        else:
            return True, f"Temperature {temperature_c}°C is within acceptable range ({min_temp}-{max_temp}°C)"

    @staticmethod
    def validate_humidity(humidity_percent: float) -> Tuple[bool, str]:
        """
        Validate relative humidity is within acceptable range

        Args:
            humidity_percent: Relative humidity percentage

        Returns:
            Tuple of (is_valid, message)
        """
        target = NH3_TEST_PARAMS['relative_humidity_percent']
        tolerance = NH3_TEST_PARAMS['humidity_tolerance_percent']
        min_rh = target - tolerance
        max_rh = target + tolerance

        if humidity_percent < min_rh:
            return False, f"Humidity {humidity_percent}% is below minimum {min_rh}%"
        elif humidity_percent > max_rh:
            return False, f"Humidity {humidity_percent}% exceeds maximum {max_rh}%"
        else:
            return True, f"Humidity {humidity_percent}% is within acceptable range ({min_rh}-{max_rh}%)"

    @staticmethod
    def validate_exposure_duration(total_hours: float) -> Tuple[bool, str]:
        """
        Validate total exposure duration meets minimum requirement

        Args:
            total_hours: Total exposure hours

        Returns:
            Tuple of (is_valid, message)
        """
        required_hours = NH3_TEST_PARAMS['total_exposure_hours']

        if total_hours < required_hours:
            return False, f"Total exposure {total_hours} hours is less than required {required_hours} hours"
        else:
            return True, f"Total exposure {total_hours} hours meets requirement of {required_hours} hours"

    @staticmethod
    def validate_test_conditions(cycle_data: Dict) -> Dict[str, Tuple[bool, str]]:
        """
        Validate all test conditions for a cycle

        Args:
            cycle_data: Dictionary containing cycle test conditions

        Returns:
            Dictionary with validation results for each parameter
        """
        validations = {}

        if 'nh3_concentration_ppm' in cycle_data:
            validations['concentration'] = NH3TestValidator.validate_nh3_concentration(
                cycle_data['nh3_concentration_ppm']
            )

        if 'temperature_c' in cycle_data:
            validations['temperature'] = NH3TestValidator.validate_temperature(
                cycle_data['temperature_c']
            )

        if 'relative_humidity_percent' in cycle_data:
            validations['humidity'] = NH3TestValidator.validate_humidity(
                cycle_data['relative_humidity_percent']
            )

        return validations

    @staticmethod
    def check_pass_fail_criteria(result_data: Dict) -> Tuple[str, List[str]]:
        """
        Check if test results meet pass/fail criteria per IEC 62716

        Args:
            result_data: Dictionary containing final test results

        Returns:
            Tuple of (status, failure_reasons)
            status: 'pass', 'fail', or 'conditional'
            failure_reasons: List of reasons for failure
        """
        failure_reasons = []
        criteria = NH3_PASS_FAIL_CRITERIA

        # Check power degradation
        power_deg = result_data.get('power_degradation_percent', 0)
        if power_deg > criteria['max_power_degradation_percent']:
            failure_reasons.append(
                f"Power degradation {power_deg}% exceeds limit {criteria['max_power_degradation_percent']}%"
            )

        # Check Voc degradation
        voc_deg = result_data.get('voc_degradation_percent', 0)
        if voc_deg > criteria['max_voc_degradation_percent']:
            failure_reasons.append(
                f"Voc degradation {voc_deg}% exceeds limit {criteria['max_voc_degradation_percent']}%"
            )

        # Check Isc degradation
        isc_deg = result_data.get('isc_degradation_percent', 0)
        if isc_deg > criteria['max_isc_degradation_percent']:
            failure_reasons.append(
                f"Isc degradation {isc_deg}% exceeds limit {criteria['max_isc_degradation_percent']}%"
            )

        # Check fill factor degradation
        ff_deg = result_data.get('ff_degradation_percent', 0)
        if ff_deg > criteria['max_fill_factor_degradation_percent']:
            failure_reasons.append(
                f"Fill factor degradation {ff_deg}% exceeds limit {criteria['max_fill_factor_degradation_percent']}%"
            )

        # Check visual defects
        visual_inspection = result_data.get('visual_inspection_post', '').lower()
        fail_defects = criteria['visual_defects_fail']
        for defect in fail_defects:
            if defect in visual_inspection:
                failure_reasons.append(f"Critical visual defect detected: {defect}")

        # Determine status
        if len(failure_reasons) == 0:
            status = 'pass'
        else:
            status = 'fail'

        return status, failure_reasons


class NH3DataAnalyzer:
    """Analyzes NH3 test data and generates insights"""

    @staticmethod
    def analyze_degradation_trend(measurements: List[Dict]) -> Dict:
        """
        Analyze degradation trend over time

        Args:
            measurements: List of measurement dictionaries

        Returns:
            Dictionary with trend analysis
        """
        if len(measurements) < 2:
            return {
                'trend': 'insufficient_data',
                'slope': 0,
                'r_squared': 0,
                'projection': None
            }

        # Extract time and degradation data
        times = []
        degradations = []
        for m in measurements:
            if 'measurement_datetime' in m and 'degradation_percent' in m:
                dt = datetime.fromisoformat(str(m['measurement_datetime']))
                deg = m['degradation_percent']
                times.append(dt.timestamp())
                degradations.append(deg)

        if len(times) < 2:
            return {'trend': 'insufficient_data', 'slope': 0, 'r_squared': 0}

        # Normalize times to hours from start
        start_time = min(times)
        times_hours = [(t - start_time) / 3600 for t in times]

        # Linear regression
        coeffs = np.polyfit(times_hours, degradations, 1)
        slope = coeffs[0]  # %/hour
        intercept = coeffs[1]

        # Calculate R-squared
        y_pred = np.polyval(coeffs, times_hours)
        ss_tot = np.sum((np.array(degradations) - np.mean(degradations)) ** 2)
        ss_res = np.sum((np.array(degradations) - y_pred) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

        # Classify trend
        if slope > 0.001:
            trend = 'increasing'
        elif slope < -0.001:
            trend = 'decreasing'
        else:
            trend = 'stable'

        # Project to end of test
        target_hours = NH3_TEST_PARAMS['total_exposure_hours']
        projected_final = intercept + (slope * target_hours)

        return {
            'trend': trend,
            'slope': round(slope, 6),
            'intercept': round(intercept, 2),
            'r_squared': round(r_squared, 4),
            'projected_final_degradation': round(projected_final, 2)
        }

    @staticmethod
    def generate_compliance_report(session_data: Dict, cycles: List[Dict],
                                   samples: List[Dict], results: List[Dict]) -> Dict:
        """
        Generate comprehensive compliance report

        Args:
            session_data: Test session information
            cycles: List of exposure cycles
            samples: List of module samples
            results: List of test results

        Returns:
            Compliance report dictionary
        """
        report = {
            'standard': IEC_62716_STANDARD_VERSION,
            'test_name': session_data.get('test_name'),
            'test_date': session_data.get('test_date'),
            'operator': session_data.get('operator_name'),
            'facility': session_data.get('facility_location'),
            'total_samples': len(samples),
            'total_cycles': len(cycles),
            'compliance_summary': {},
            'pass_fail_summary': {},
            'issues': []
        }

        # Validate exposure duration
        total_hours = sum(c.get('exposure_duration_hours', 0) for c in cycles)
        duration_valid, duration_msg = NH3TestValidator.validate_exposure_duration(total_hours)
        report['compliance_summary']['exposure_duration'] = {
            'valid': duration_valid,
            'message': duration_msg,
            'total_hours': total_hours
        }

        # Validate test conditions for each cycle
        condition_validations = []
        for cycle in cycles:
            validations = NH3TestValidator.validate_test_conditions(cycle)
            all_valid = all(v[0] for v in validations.values())
            if not all_valid:
                condition_validations.append({
                    'cycle': cycle.get('cycle_number'),
                    'issues': [msg for valid, msg in validations.values() if not valid]
                })

        report['compliance_summary']['test_conditions'] = {
            'valid': len(condition_validations) == 0,
            'total_cycles_checked': len(cycles),
            'cycles_with_issues': len(condition_validations),
            'issues': condition_validations
        }

        # Analyze pass/fail results
        pass_count = sum(1 for r in results if r.get('pass_fail_status') == 'pass')
        fail_count = sum(1 for r in results if r.get('pass_fail_status') == 'fail')
        pending_count = len(results) - pass_count - fail_count

        report['pass_fail_summary'] = {
            'total_tested': len(results),
            'passed': pass_count,
            'failed': fail_count,
            'pending': pending_count,
            'pass_rate': round((pass_count / len(results) * 100), 2) if len(results) > 0 else 0
        }

        # Overall compliance determination
        overall_compliant = (
            duration_valid and
            len(condition_validations) == 0 and
            len(results) > 0
        )

        report['overall_compliance'] = 'compliant' if overall_compliant else 'non_compliant'

        return report

    @staticmethod
    def identify_anomalies(measurements: List[Dict], threshold_std_dev: float = 2.0) -> List[Dict]:
        """
        Identify anomalous measurements using statistical methods

        Args:
            measurements: List of measurement dictionaries
            threshold_std_dev: Number of standard deviations for anomaly detection

        Returns:
            List of anomalous measurements
        """
        if len(measurements) < 3:
            return []

        # Extract degradation values
        degradations = [m['degradation_percent'] for m in measurements
                       if 'degradation_percent' in m]

        if len(degradations) < 3:
            return []

        mean_deg = np.mean(degradations)
        std_deg = np.std(degradations)

        anomalies = []
        for m in measurements:
            if 'degradation_percent' in m:
                deg = m['degradation_percent']
                z_score = abs((deg - mean_deg) / std_deg) if std_deg > 0 else 0
                if z_score > threshold_std_dev:
                    anomalies.append({
                        'measurement': m,
                        'z_score': round(z_score, 2),
                        'deviation': round(deg - mean_deg, 2)
                    })

        return anomalies


# Convenience functions for direct use

def calculate_all_degradations(initial: Dict, current: Dict) -> Dict:
    """
    Calculate all degradation parameters

    Args:
        initial: Initial measurements (voc, isc, pmax, ff)
        current: Current measurements

    Returns:
        Dictionary with all degradation percentages
    """
    calc = NH3ExposureCalculator()

    degradations = {}

    if 'voc' in initial and 'voc' in current:
        degradations['voc_degradation'] = calc.calculate_degradation_percent(
            initial['voc'], current['voc']
        )

    if 'isc' in initial and 'isc' in current:
        degradations['isc_degradation'] = calc.calculate_degradation_percent(
            initial['isc'], current['isc']
        )

    if 'pmax' in initial and 'pmax' in current:
        degradations['pmax_degradation'] = calc.calculate_degradation_percent(
            initial['pmax'], current['pmax']
        )

    if 'fill_factor' in initial and 'fill_factor' in current:
        degradations['ff_degradation'] = calc.calculate_degradation_percent(
            initial['fill_factor'], current['fill_factor']
        )

    return degradations


def validate_cycle_conditions(cycle_data: Dict) -> bool:
    """
    Quick validation of cycle conditions

    Args:
        cycle_data: Cycle data dictionary

    Returns:
        True if all conditions are valid
    """
    validator = NH3TestValidator()
    validations = validator.validate_test_conditions(cycle_data)
    return all(v[0] for v in validations.values())
