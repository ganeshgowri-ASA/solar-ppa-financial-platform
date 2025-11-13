"""
Unit Tests for HF-001 Humidity Freeze Protocol
Tests protocol validation, cycle generation, and pass/fail evaluation
"""

import pytest
import sys
from pathlib import Path
from datetime import datetime
import json

# Add protocols to path
protocols_path = Path(__file__).parent.parent / 'protocols' / 'hf-001'
sys.path.insert(0, str(protocols_path))

from protocol import HF001Protocol


class TestHF001Protocol:
    """Test suite for HF001Protocol class"""

    @pytest.fixture
    def protocol(self):
        """Create protocol instance"""
        return HF001Protocol()

    @pytest.fixture
    def valid_module_info(self):
        """Valid module information"""
        return {
            'serial_number': 'TEST-001',
            'manufacturer': 'TestCorp',
            'model': 'TC-400',
            'rated_power': 400,
            'technology': 'mono-si',
            'dimensions': {
                'length_mm': 1722,
                'width_mm': 1134,
                'thickness_mm': 30
            }
        }

    @pytest.fixture
    def valid_pre_test(self):
        """Valid pre-test inspection data"""
        return {
            'visual_inspection': {
                'passed': True,
                'defects': [],
                'images': []
            },
            'electrical_parameters': {
                'voc': 48.5,
                'isc': 10.5,
                'vmp': 40.2,
                'imp': 9.95,
                'pmax': 400.0,
                'fill_factor': 0.78
            },
            'insulation_resistance': 100e6
        }

    def test_protocol_initialization(self, protocol):
        """Test protocol initializes correctly"""
        assert protocol is not None
        assert protocol.schema is not None
        assert protocol.STANDARD_PARAMS['num_cycles'] == 10
        assert protocol.STANDARD_PARAMS['temp_min'] == -40.0
        assert protocol.STANDARD_PARAMS['temp_max'] == 85.0

    def test_create_test_template(self, protocol, valid_module_info):
        """Test creating a test template"""
        template = protocol.create_test_template(valid_module_info)

        assert template['module_info'] == valid_module_info
        assert template['test_parameters']['num_cycles'] == 10
        assert 'test_id' in template
        assert template['test_id'].startswith('HF001-')
        assert template['version'] == '1.0.0'
        assert template['test_result']['status'] == 'in_progress'
        assert template['test_result']['pass_fail'] == 'pending'

    def test_create_test_template_custom_params(self, protocol, valid_module_info):
        """Test template with custom parameters"""
        custom_params = {
            'num_cycles': 15,
            'temp_min': -45.0
        }

        template = protocol.create_test_template(valid_module_info, custom_params)

        assert template['test_parameters']['num_cycles'] == 15
        assert template['test_parameters']['temp_min'] == -45.0
        # Default values should still be present
        assert template['test_parameters']['temp_max'] == 85.0

    def test_validate_test_data_valid(self, protocol, valid_module_info):
        """Test validation of valid test data"""
        test_data = protocol.create_test_template(valid_module_info)

        is_valid, errors = protocol.validate_test_data(test_data)

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_test_data_missing_required(self, protocol):
        """Test validation fails with missing required fields"""
        invalid_data = {
            'test_id': 'HF001-TEST',
            # Missing module_info, test_parameters, etc.
        }

        is_valid, errors = protocol.validate_test_data(invalid_data)

        assert is_valid is False
        assert len(errors) > 0

    def test_validate_test_data_invalid_test_id_format(self, protocol, valid_module_info):
        """Test validation fails with invalid test_id format"""
        test_data = protocol.create_test_template(valid_module_info)
        test_data['test_id'] = 'INVALID-ID'

        is_valid, errors = protocol.validate_test_data(test_data)

        assert is_valid is False

    def test_generate_cycle_profile_standard(self, protocol):
        """Test generating standard cycle profile"""
        profile = protocol.generate_cycle_profile()

        assert 'cycle_steps' in profile
        assert 'total_cycle_duration_minutes' in profile
        assert len(profile['cycle_steps']) >= 4  # At minimum: ramp up, dwell hot, ramp down, dwell freeze

        # Check step names
        step_names = [step['step_name'] for step in profile['cycle_steps']]
        assert 'ramp_to_humid_hot' in step_names
        assert 'dwell_humid_hot' in step_names
        assert 'ramp_to_freeze' in step_names
        assert 'dwell_freeze' in step_names

        # Check temperature targets
        temps = [step['target_temperature'] for step in profile['cycle_steps']]
        assert 85.0 in temps  # Max temp
        assert -40.0 in temps  # Min temp

        # Check total duration is positive
        assert profile['total_cycle_duration_minutes'] > 0

    def test_generate_cycle_profile_custom(self, protocol):
        """Test cycle profile with custom parameters"""
        custom_params = {
            'temp_min': -30.0,
            'temp_max': 75.0,
            'humidity_max': 80.0,
            'dwell_time_minutes': 30
        }

        profile = protocol.generate_cycle_profile(custom_params)

        # Check custom values applied
        temps = [step['target_temperature'] for step in profile['cycle_steps']]
        assert 75.0 in temps
        assert -30.0 in temps

        # Check dwell times
        dwell_steps = [step for step in profile['cycle_steps'] if 'dwell' in step['step_name']]
        for step in dwell_steps:
            assert step['duration_minutes'] == 30

    def test_simulate_cycle_data(self, protocol):
        """Test simulating cycle data"""
        profile = protocol.generate_cycle_profile()
        cycle_data = protocol.simulate_cycle_data(profile, cycle_number=1)

        assert cycle_data['cycle_number'] == 1
        assert 'start_time' in cycle_data
        assert 'end_time' in cycle_data
        assert 'measurements' in cycle_data
        assert len(cycle_data['measurements']) > 0
        assert cycle_data['status'] == 'completed'

        # Check measurement structure
        first_measurement = cycle_data['measurements'][0]
        assert 'timestamp' in first_measurement
        assert 'temperature' in first_measurement
        assert 'humidity' in first_measurement
        assert 'chamber_pressure' in first_measurement

        # Check data types
        assert isinstance(first_measurement['temperature'], float)
        assert isinstance(first_measurement['humidity'], float)
        assert 0 <= first_measurement['humidity'] <= 100

    def test_simulate_cycle_data_no_noise(self, protocol):
        """Test simulating cycle data without noise"""
        profile = protocol.generate_cycle_profile()
        cycle_data = protocol.simulate_cycle_data(profile, cycle_number=1, add_noise=False)

        # Without noise, measurements should exactly match targets
        # This is hard to test precisely without knowing exact profile, so just check it runs
        assert len(cycle_data['measurements']) > 0

    def test_evaluate_pass_fail_pass(self, protocol, valid_pre_test):
        """Test pass/fail evaluation - PASS case"""
        # Post-test with 3% degradation (should PASS)
        post_test = {
            'visual_inspection': {
                'passed': True,
                'defects': []
            },
            'electrical_parameters': {
                'voc': 48.3,
                'isc': 10.4,
                'vmp': 40.0,
                'imp': 9.88,
                'pmax': 388.0,  # 3% degradation
                'fill_factor': 0.77
            },
            'insulation_resistance': 95e6
        }

        pass_fail, degradation, comments = protocol.evaluate_pass_fail(valid_pre_test, post_test)

        assert pass_fail == 'pass'
        assert degradation == pytest.approx(3.0, rel=0.1)
        assert '5%' in comments

    def test_evaluate_pass_fail_fail(self, protocol, valid_pre_test):
        """Test pass/fail evaluation - FAIL case"""
        # Post-test with 10% degradation (should FAIL)
        post_test = {
            'visual_inspection': {
                'passed': True,
                'defects': []
            },
            'electrical_parameters': {
                'voc': 47.0,
                'isc': 10.0,
                'vmp': 38.0,
                'imp': 9.47,
                'pmax': 360.0,  # 10% degradation
                'fill_factor': 0.76
            },
            'insulation_resistance': 90e6
        }

        pass_fail, degradation, comments = protocol.evaluate_pass_fail(valid_pre_test, post_test)

        assert pass_fail == 'fail'
        assert degradation == pytest.approx(10.0, rel=0.1)

    def test_evaluate_pass_fail_conditional(self, protocol, valid_pre_test):
        """Test pass/fail evaluation - CONDITIONAL case"""
        # Post-test with 7% degradation (conditional)
        post_test = {
            'visual_inspection': {
                'passed': True,
                'defects': []
            },
            'electrical_parameters': {
                'voc': 48.0,
                'isc': 10.2,
                'vmp': 39.5,
                'imp': 9.42,
                'pmax': 372.0,  # 7% degradation
                'fill_factor': 0.77
            },
            'insulation_resistance': 85e6
        }

        pass_fail, degradation, comments = protocol.evaluate_pass_fail(valid_pre_test, post_test)

        assert pass_fail == 'conditional'
        assert degradation == pytest.approx(7.0, rel=0.1)

    def test_evaluate_pass_fail_visual_defects(self, protocol, valid_pre_test):
        """Test fail due to visual defects"""
        # Good power but visual defects
        post_test = {
            'visual_inspection': {
                'passed': False,
                'defects': ['Delamination', 'Broken cell']
            },
            'electrical_parameters': {
                'voc': 48.3,
                'isc': 10.4,
                'vmp': 40.0,
                'imp': 9.88,
                'pmax': 395.0,  # Only 1.25% degradation
                'fill_factor': 0.77
            },
            'insulation_resistance': 95e6
        }

        pass_fail, degradation, comments = protocol.evaluate_pass_fail(valid_pre_test, post_test)

        assert pass_fail == 'fail'
        assert 'defects' in comments.lower()

    def test_evaluate_pass_fail_low_insulation(self, protocol, valid_pre_test):
        """Test fail due to low insulation resistance"""
        post_test = {
            'visual_inspection': {
                'passed': True,
                'defects': []
            },
            'electrical_parameters': {
                'voc': 48.3,
                'isc': 10.4,
                'vmp': 40.0,
                'imp': 9.88,
                'pmax': 395.0,
                'fill_factor': 0.77
            },
            'insulation_resistance': 30e6  # Below 40 MΩ minimum
        }

        pass_fail, degradation, comments = protocol.evaluate_pass_fail(valid_pre_test, post_test)

        assert pass_fail == 'fail'
        assert 'insulation' in comments.lower()

    def test_evaluate_pass_fail_missing_data(self, protocol):
        """Test evaluation with missing power data"""
        pre_test = {'electrical_parameters': {}}
        post_test = {'electrical_parameters': {}}

        pass_fail, degradation, comments = protocol.evaluate_pass_fail(pre_test, post_test)

        assert pass_fail == 'pending'
        assert degradation == 0.0
        assert 'missing' in comments.lower()

    def test_validate_measurement_within_tolerance(self, protocol):
        """Test measurement validation within tolerance"""
        measurement = {
            'temperature': 85.0,
            'humidity': 85.0
        }

        is_valid, warnings = protocol.validate_measurement(measurement, 85.0, 85.0)

        assert is_valid is True
        assert len(warnings) == 0

    def test_validate_measurement_outside_tolerance(self, protocol):
        """Test measurement validation outside tolerance"""
        measurement = {
            'temperature': 90.0,  # 5°C deviation (tolerance is ±2°C)
            'humidity': 85.0
        }

        is_valid, warnings = protocol.validate_measurement(measurement, 85.0, 85.0)

        assert is_valid is False
        assert len(warnings) > 0
        assert 'temperature' in warnings[0].lower()

    def test_validate_measurement_missing_data(self, protocol):
        """Test measurement validation with missing data"""
        measurement = {}

        is_valid, warnings = protocol.validate_measurement(measurement, 85.0, 85.0)

        assert is_valid is False
        assert 'missing' in warnings[0].lower()

    def test_generate_qa_report(self, protocol, valid_module_info):
        """Test QA report generation"""
        test_data = protocol.create_test_template(valid_module_info)

        # Add some cycles
        profile = protocol.generate_cycle_profile()
        test_data['cycles'] = [
            protocol.simulate_cycle_data(profile, i+1) for i in range(3)
        ]

        # Add inspections
        test_data['pre_test_inspection'] = {'visual_inspection': {'passed': True}}
        test_data['post_test_inspection'] = {'visual_inspection': {'passed': True}}

        # Set result
        test_data['test_result']['pass_fail'] = 'pass'

        report = protocol.generate_qa_report(test_data)

        assert 'test_id' in report
        assert 'qa_checks' in report
        assert len(report['qa_checks']) > 0
        assert 'overall_status' in report

        # Check QA check structure
        first_check = report['qa_checks'][0]
        assert 'check' in first_check
        assert 'status' in first_check
        assert 'details' in first_check

    def test_standard_parameters_constants(self, protocol):
        """Test standard parameters are correct per IEC 61215"""
        assert protocol.STANDARD_PARAMS['num_cycles'] == 10
        assert protocol.STANDARD_PARAMS['temp_min'] == -40.0
        assert protocol.STANDARD_PARAMS['temp_max'] == 85.0
        assert protocol.STANDARD_PARAMS['humidity_max'] == 85.0
        assert protocol.STANDARD_PARAMS['max_power_degradation'] == 5.0

    def test_tolerances_constants(self, protocol):
        """Test tolerances are per IEC 61215"""
        assert protocol.TOLERANCES['temperature'] == 2.0
        assert protocol.TOLERANCES['humidity'] == 3.0


class TestProtocolEdgeCases:
    """Test edge cases and error handling"""

    @pytest.fixture
    def protocol(self):
        return HF001Protocol()

    def test_zero_power_degradation_calculation(self, protocol):
        """Test degradation calculation with zero pre-test power"""
        pre_test = {'electrical_parameters': {'pmax': 0}}
        post_test = {'electrical_parameters': {'pmax': 0}}

        pass_fail, degradation, comments = protocol.evaluate_pass_fail(pre_test, post_test)

        # Should handle gracefully
        assert isinstance(degradation, float)
        assert pass_fail == 'pending'

    def test_negative_degradation(self, protocol):
        """Test when module improves (negative degradation)"""
        pre_test = {'electrical_parameters': {'pmax': 400.0}}
        post_test = {
            'electrical_parameters': {'pmax': 410.0},  # Improved!
            'visual_inspection': {'passed': True},
            'insulation_resistance': 100e6
        }

        pass_fail, degradation, comments = protocol.evaluate_pass_fail(pre_test, post_test)

        # Negative degradation should still pass
        assert degradation < 0
        assert pass_fail == 'pass'

    def test_very_long_cycle_profile(self, protocol):
        """Test with extremely long dwell times"""
        params = {'dwell_time_minutes': 1000}
        profile = protocol.generate_cycle_profile(params)

        assert profile['total_cycle_duration_minutes'] > 1000

    def test_extreme_temperature_range(self, protocol):
        """Test with extreme temperature range"""
        params = {
            'temp_min': -50.0,
            'temp_max': 100.0
        }

        profile = protocol.generate_cycle_profile(params)

        temps = [step['target_temperature'] for step in profile['cycle_steps']]
        assert 100.0 in temps
        assert -50.0 in temps


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
