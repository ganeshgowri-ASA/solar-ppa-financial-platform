"""
HF-001 Humidity Freeze Protocol Implementation
IEC 61215 MQT12 - Humidity-Freeze Test for PV Modules

This module implements the test protocol, validation, and execution logic.
"""

import json
import jsonschema
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HF001Protocol:
    """
    HF-001 Humidity Freeze Test Protocol

    IEC 61215 MQT12 Requirements:
    - 10 cycles minimum
    - Temperature range: -40°C to +85°C
    - Humidity: 85% RH at high temperature
    - Maximum 5% power degradation for PASS
    """

    # IEC 61215 MQT12 Standard Parameters
    STANDARD_PARAMS = {
        'num_cycles': 10,
        'temp_min': -40.0,  # °C
        'temp_max': 85.0,   # °C
        'humidity_max': 85.0,  # % RH
        'dwell_time_minutes': 60,  # Time at each temperature step
        'ramp_rate_c_per_min': 10.0,  # Temperature change rate
        'max_power_degradation': 5.0  # % for PASS criteria
    }

    # Tolerances per IEC 61215
    TOLERANCES = {
        'temperature': 2.0,  # ±2°C
        'humidity': 3.0,     # ±3% RH
        'time': 5.0          # ±5 minutes
    }

    def __init__(self, schema_path: str = None):
        """
        Initialize protocol with JSON schema validation

        Args:
            schema_path: Path to test schema JSON file
        """
        if schema_path is None:
            schema_path = Path(__file__).parent / 'schemas' / 'test_schema.json'

        self.schema_path = Path(schema_path)
        self.schema = self._load_schema()

    def _load_schema(self) -> Dict:
        """Load and parse JSON schema"""
        try:
            with open(self.schema_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading schema: {e}")
            raise

    def validate_test_data(self, test_data: Dict) -> Tuple[bool, List[str]]:
        """
        Validate test data against JSON schema

        Args:
            test_data: Test data dictionary

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        try:
            jsonschema.validate(instance=test_data, schema=self.schema)
            logger.info("Test data validation passed")
            return True, []
        except jsonschema.ValidationError as e:
            errors.append(f"Schema validation error: {e.message}")
            logger.error(f"Validation error: {e.message}")
            return False, errors
        except Exception as e:
            errors.append(f"Unexpected validation error: {str(e)}")
            logger.error(f"Validation exception: {e}")
            return False, errors

    def generate_cycle_profile(self, params: Dict = None) -> Dict:
        """
        Generate standard HF-001 cycle profile per IEC 61215

        Args:
            params: Optional custom parameters (defaults to IEC 61215 standard)

        Returns:
            Cycle profile dictionary with steps
        """
        if params is None:
            params = self.STANDARD_PARAMS.copy()
        else:
            # Merge with defaults
            params = {**self.STANDARD_PARAMS, **params}

        temp_min = params['temp_min']
        temp_max = params['temp_max']
        humidity_max = params['humidity_max']
        dwell = params['dwell_time_minutes']
        ramp_rate = params['ramp_rate_c_per_min']

        # Calculate ramp times
        ramp_up_time = int((temp_max - 25) / ramp_rate)  # From ambient (25°C) to +85°C
        ramp_down_time = int((temp_max - temp_min) / ramp_rate)  # From +85°C to -40°C
        ramp_to_ambient_time = int((25 - temp_min) / ramp_rate)  # From -40°C to ambient

        cycle_steps = [
            {
                'step_name': 'ramp_to_humid_hot',
                'target_temperature': temp_max,
                'target_humidity': humidity_max,
                'duration_minutes': ramp_up_time,
                'tolerance': {
                    'temperature_tolerance': self.TOLERANCES['temperature'],
                    'humidity_tolerance': self.TOLERANCES['humidity']
                }
            },
            {
                'step_name': 'dwell_humid_hot',
                'target_temperature': temp_max,
                'target_humidity': humidity_max,
                'duration_minutes': dwell,
                'tolerance': {
                    'temperature_tolerance': self.TOLERANCES['temperature'],
                    'humidity_tolerance': self.TOLERANCES['humidity']
                }
            },
            {
                'step_name': 'ramp_to_freeze',
                'target_temperature': temp_min,
                'target_humidity': 0,  # Humidity not controlled during freeze
                'duration_minutes': ramp_down_time,
                'tolerance': {
                    'temperature_tolerance': self.TOLERANCES['temperature'],
                    'humidity_tolerance': 10.0  # Relaxed during transition
                }
            },
            {
                'step_name': 'dwell_freeze',
                'target_temperature': temp_min,
                'target_humidity': 0,
                'duration_minutes': dwell,
                'tolerance': {
                    'temperature_tolerance': self.TOLERANCES['temperature'],
                    'humidity_tolerance': 10.0
                }
            },
            {
                'step_name': 'ramp_to_ambient',
                'target_temperature': 25,
                'target_humidity': 50,
                'duration_minutes': ramp_to_ambient_time,
                'tolerance': {
                    'temperature_tolerance': self.TOLERANCES['temperature'],
                    'humidity_tolerance': self.TOLERANCES['humidity']
                }
            }
        ]

        total_duration = sum(step['duration_minutes'] for step in cycle_steps)

        return {
            'cycle_steps': cycle_steps,
            'total_cycle_duration_minutes': total_duration
        }

    def simulate_cycle_data(self, cycle_profile: Dict, cycle_number: int,
                           start_time: datetime = None, add_noise: bool = True) -> Dict:
        """
        Simulate measurement data for a test cycle

        Args:
            cycle_profile: Cycle profile from generate_cycle_profile()
            cycle_number: Cycle number (1-indexed)
            start_time: Cycle start time (defaults to now)
            add_noise: Add realistic measurement noise

        Returns:
            Cycle data dictionary with measurements
        """
        if start_time is None:
            start_time = datetime.now()

        measurements = []
        current_time = start_time

        for step in cycle_profile['cycle_steps']:
            target_temp = step['target_temperature']
            target_humid = step['target_humidity']
            duration = step['duration_minutes']
            temp_tol = step['tolerance']['temperature_tolerance']
            humid_tol = step['tolerance']['humidity_tolerance']

            # Generate measurements every minute
            for minute in range(duration):
                if add_noise:
                    # Add realistic measurement noise within tolerance
                    temp = target_temp + np.random.uniform(-temp_tol/2, temp_tol/2)
                    humid = max(0, min(100, target_humid + np.random.uniform(-humid_tol/2, humid_tol/2)))
                else:
                    temp = target_temp
                    humid = target_humid

                measurements.append({
                    'timestamp': (current_time + timedelta(minutes=minute)).isoformat(),
                    'temperature': round(temp, 2),
                    'humidity': round(humid, 2),
                    'chamber_pressure': 101325  # Standard atmospheric pressure in Pa
                })

            current_time += timedelta(minutes=duration)

        return {
            'cycle_number': cycle_number,
            'start_time': start_time.isoformat(),
            'end_time': current_time.isoformat(),
            'status': 'completed',
            'measurements': measurements
        }

    def evaluate_pass_fail(self, pre_test: Dict, post_test: Dict) -> Tuple[str, float, str]:
        """
        Evaluate test result per IEC 61215 criteria

        Args:
            pre_test: Pre-test inspection data
            post_test: Post-test inspection data

        Returns:
            Tuple of (pass_fail, degradation_percent, comments)
        """
        pre_params = pre_test.get('electrical_parameters', {})
        post_params = post_test.get('electrical_parameters', {})

        pre_pmax = pre_params.get('pmax')
        post_pmax = post_params.get('pmax')

        if pre_pmax is None or post_pmax is None:
            return 'pending', 0.0, 'Missing power measurements'

        # Calculate power degradation
        degradation = ((pre_pmax - post_pmax) / pre_pmax) * 100

        # IEC 61215 criteria: Max 5% degradation
        if degradation <= self.STANDARD_PARAMS['max_power_degradation']:
            pass_fail = 'pass'
            comments = f'Power degradation {degradation:.2f}% within IEC 61215 limits (≤5%)'
        elif degradation <= 8.0:  # Conditional pass range
            pass_fail = 'conditional'
            comments = f'Power degradation {degradation:.2f}% exceeds standard but acceptable with review'
        else:
            pass_fail = 'fail'
            comments = f'Power degradation {degradation:.2f}% exceeds IEC 61215 maximum (5%)'

        # Check for visual defects
        post_visual = post_test.get('visual_inspection', {})
        if not post_visual.get('passed', True):
            defects = post_visual.get('defects', [])
            if defects:
                pass_fail = 'fail'
                comments += f' | Visual defects detected: {", ".join(defects)}'

        # Check insulation resistance
        post_insulation = post_test.get('insulation_resistance')
        if post_insulation and post_insulation < 40e6:  # 40 MΩ minimum per IEC 61215
            pass_fail = 'fail'
            comments += f' | Insulation resistance {post_insulation/1e6:.1f} MΩ below minimum (40 MΩ)'

        logger.info(f"Test evaluation: {pass_fail} (degradation: {degradation:.2f}%)")
        return pass_fail, degradation, comments

    def create_test_template(self, module_info: Dict, custom_params: Dict = None) -> Dict:
        """
        Create a complete test data template

        Args:
            module_info: Module information dictionary
            custom_params: Optional custom test parameters

        Returns:
            Complete test data template
        """
        test_id = f"HF001-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        params = {**self.STANDARD_PARAMS, **(custom_params or {})}

        template = {
            'test_id': test_id,
            'module_info': module_info,
            'test_parameters': params,
            'cycles': [],
            'pre_test_inspection': {},
            'post_test_inspection': {},
            'test_result': {
                'status': 'in_progress',
                'pass_fail': 'pending',
                'operator': 'Unknown',
                'comments': ''
            },
            'timestamp': datetime.now().isoformat(),
            'version': '1.0.0'
        }

        return template

    def validate_measurement(self, measurement: Dict, target_temp: float,
                           target_humid: float) -> Tuple[bool, List[str]]:
        """
        Validate a single measurement against target values and tolerances

        Args:
            measurement: Measurement dictionary
            target_temp: Target temperature
            target_humid: Target humidity

        Returns:
            Tuple of (is_valid, warnings)
        """
        warnings = []
        is_valid = True

        temp = measurement.get('temperature')
        humid = measurement.get('humidity')

        if temp is None or humid is None:
            return False, ['Missing temperature or humidity data']

        # Check temperature tolerance
        temp_dev = abs(temp - target_temp)
        if temp_dev > self.TOLERANCES['temperature']:
            warnings.append(f'Temperature deviation {temp_dev:.2f}°C exceeds tolerance (±{self.TOLERANCES["temperature"]}°C)')
            is_valid = False

        # Check humidity tolerance
        humid_dev = abs(humid - target_humid)
        if target_humid > 0 and humid_dev > self.TOLERANCES['humidity']:
            warnings.append(f'Humidity deviation {humid_dev:.2f}% exceeds tolerance (±{self.TOLERANCES["humidity"]}%)')
            is_valid = False

        return is_valid, warnings

    def generate_qa_report(self, test_data: Dict) -> Dict:
        """
        Generate Quality Assurance report for a completed test

        Args:
            test_data: Complete test data

        Returns:
            QA report dictionary
        """
        report = {
            'test_id': test_data.get('test_id'),
            'module_serial': test_data.get('module_info', {}).get('serial_number'),
            'qa_checks': [],
            'overall_status': 'pass',
            'generated_at': datetime.now().isoformat()
        }

        # Check 1: All cycles completed
        cycles = test_data.get('cycles', [])
        expected_cycles = test_data.get('test_parameters', {}).get('num_cycles', 10)
        completed_cycles = sum(1 for c in cycles if c.get('status') == 'completed')

        report['qa_checks'].append({
            'check': 'All cycles completed',
            'status': 'pass' if completed_cycles == expected_cycles else 'fail',
            'details': f'{completed_cycles}/{expected_cycles} cycles completed'
        })

        # Check 2: Measurement data completeness
        total_measurements = sum(len(c.get('measurements', [])) for c in cycles)
        report['qa_checks'].append({
            'check': 'Measurement data completeness',
            'status': 'pass' if total_measurements > 0 else 'fail',
            'details': f'{total_measurements} total measurements recorded'
        })

        # Check 3: Pre/Post test inspections
        has_pre = bool(test_data.get('pre_test_inspection'))
        has_post = bool(test_data.get('post_test_inspection'))
        report['qa_checks'].append({
            'check': 'Inspection data complete',
            'status': 'pass' if has_pre and has_post else 'fail',
            'details': f'Pre-test: {has_pre}, Post-test: {has_post}'
        })

        # Check 4: Final result determination
        result = test_data.get('test_result', {})
        has_result = result.get('pass_fail') in ['pass', 'fail', 'conditional']
        report['qa_checks'].append({
            'check': 'Test result determined',
            'status': 'pass' if has_result else 'fail',
            'details': f'Result: {result.get("pass_fail", "pending")}'
        })

        # Overall status
        if any(check['status'] == 'fail' for check in report['qa_checks']):
            report['overall_status'] = 'fail'

        return report


def main():
    """Example usage of HF001Protocol"""

    # Initialize protocol
    protocol = HF001Protocol()

    # Create test template
    module_info = {
        'serial_number': 'TEST-MODULE-001',
        'manufacturer': 'SolarTech Inc.',
        'model': 'ST-400W-MONO',
        'rated_power': 400,
        'technology': 'mono-si',
        'dimensions': {
            'length_mm': 1722,
            'width_mm': 1134,
            'thickness_mm': 30
        }
    }

    test_data = protocol.create_test_template(module_info)

    # Validate
    is_valid, errors = protocol.validate_test_data(test_data)
    print(f"Test data valid: {is_valid}")

    # Generate cycle profile
    profile = protocol.generate_cycle_profile()
    print(f"Cycle duration: {profile['total_cycle_duration_minutes']} minutes")
    print(f"Cycle steps: {len(profile['cycle_steps'])}")

    # Simulate cycle data
    cycle_data = protocol.simulate_cycle_data(profile, cycle_number=1)
    print(f"Generated {len(cycle_data['measurements'])} measurements for cycle 1")


if __name__ == '__main__':
    main()
