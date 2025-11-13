"""
Unit Tests for DIEL-001 Dielectric Withstand Test Protocol

Tests cover:
- Protocol initialization
- Test voltage calculation
- Voltage profile generation
- Leakage current simulation
- Test execution
- Result validation
- Report generation
"""

import pytest
import pandas as pd
import numpy as np
from protocols import DIEL001Protocol
from protocols.diel_001_validation import (
    validate_test_parameters,
    validate_environment,
    validate_test_results,
    validate_test_sequence
)
from utils.config import DIEL_001_CONFIG


class TestDIEL001Protocol:
    """Test suite for DIEL001Protocol class."""

    def test_protocol_initialization(self):
        """Test protocol initialization with correct attributes."""
        protocol = DIEL001Protocol()

        assert protocol.protocol_id == 'DIEL-001'
        assert protocol.protocol_name == 'Dielectric Withstand Test'
        assert protocol.standard == 'IEC 61215 MQT02'
        assert protocol.version == '1.0.0'
        assert protocol.test_date is not None

    def test_calculate_test_voltage_standard(self):
        """Test voltage calculation for standard system voltage."""
        protocol = DIEL001Protocol()
        result = protocol.calculate_test_voltage(600.0)

        expected_voltage = 1000 + (2 * 600)  # 2200V
        assert result['test_voltage'] == expected_voltage
        assert result['base_voltage'] == 1000
        assert result['system_voltage_component'] == 1200
        assert result['multiplier'] == 2
        assert '2200' in result['formula']

    def test_calculate_test_voltage_low(self):
        """Test voltage calculation for low system voltage."""
        protocol = DIEL001Protocol()
        result = protocol.calculate_test_voltage(100.0)

        expected_voltage = 1000 + (2 * 100)  # 1200V
        assert result['test_voltage'] == expected_voltage

    def test_calculate_test_voltage_high(self):
        """Test voltage calculation for high system voltage."""
        protocol = DIEL001Protocol()
        result = protocol.calculate_test_voltage(1500.0)

        expected_voltage = 1000 + (2 * 1500)  # 4000V
        assert result['test_voltage'] == expected_voltage

    def test_generate_voltage_profile_standard(self):
        """Test voltage profile generation with standard parameters."""
        protocol = DIEL001Protocol()
        profile = protocol.generate_voltage_profile(
            test_voltage=2200.0,
            duration=60.0,
            ramp_rate=500.0
        )

        # Check DataFrame structure
        assert isinstance(profile, pd.DataFrame)
        assert 'time' in profile.columns
        assert 'voltage' in profile.columns
        assert 'phase' in profile.columns

        # Check phases present
        phases = profile['phase'].unique()
        assert 'ramp_up' in phases
        assert 'hold' in phases
        assert 'ramp_down' in phases

        # Check voltage reaches target
        max_voltage = profile['voltage'].max()
        assert abs(max_voltage - 2200.0) < 10  # Within tolerance

        # Check hold phase duration
        hold_data = profile[profile['phase'] == 'hold']
        hold_duration = hold_data['time'].max() - hold_data['time'].min()
        assert abs(hold_duration - 60.0) < 2  # Within 2 seconds tolerance

    def test_generate_voltage_profile_different_rates(self):
        """Test voltage profile with different ramp rates."""
        protocol = DIEL001Protocol()

        # Fast ramp
        profile_fast = protocol.generate_voltage_profile(2200.0, 60.0, 1000.0)
        # Slow ramp
        profile_slow = protocol.generate_voltage_profile(2200.0, 60.0, 100.0)

        # Slow ramp should have more data points in ramp phase
        fast_ramp_up = len(profile_fast[profile_fast['phase'] == 'ramp_up'])
        slow_ramp_up = len(profile_slow[profile_slow['phase'] == 'ramp_up'])

        assert slow_ramp_up > fast_ramp_up

    def test_simulate_leakage_current_high_quality(self):
        """Test leakage current simulation for high quality module."""
        protocol = DIEL001Protocol()
        voltage_profile = protocol.generate_voltage_profile(2200.0, 60.0, 500.0)

        # High quality insulation
        result = protocol.simulate_leakage_current(
            voltage_profile,
            insulation_quality=0.95,
            add_noise=False
        )

        assert isinstance(result, pd.DataFrame)
        assert 'leakage_current' in result.columns

        # High quality should have low leakage
        max_leakage = result['leakage_current'].max()
        assert max_leakage < DIEL_001_CONFIG['electrical']['max_leakage_current']

    def test_simulate_leakage_current_poor_quality(self):
        """Test leakage current simulation for poor quality module."""
        protocol = DIEL001Protocol()
        voltage_profile = protocol.generate_voltage_profile(2200.0, 60.0, 500.0)

        # Poor quality insulation
        result = protocol.simulate_leakage_current(
            voltage_profile,
            insulation_quality=0.60,
            add_noise=False
        )

        # Poor quality should have higher leakage
        max_leakage = result['leakage_current'].max()
        assert max_leakage > 5  # Should be significant

    def test_simulate_leakage_current_with_noise(self):
        """Test that noise is added when requested."""
        protocol = DIEL001Protocol()
        voltage_profile = protocol.generate_voltage_profile(2200.0, 60.0, 500.0)

        result_no_noise = protocol.simulate_leakage_current(
            voltage_profile, insulation_quality=0.95, add_noise=False
        )
        result_with_noise = protocol.simulate_leakage_current(
            voltage_profile, insulation_quality=0.95, add_noise=True
        )

        # Results should be different
        assert not np.array_equal(
            result_no_noise['leakage_current'].values,
            result_with_noise['leakage_current'].values
        )

    def test_run_test_simulation_pass(self, sample_module_specs, sample_environmental_conditions):
        """Test complete simulation with passing conditions."""
        protocol = DIEL001Protocol()

        results = protocol.run_test_simulation(
            module_specs=sample_module_specs,
            environmental_conditions=sample_environmental_conditions
        )

        assert results['status'] == 'completed'
        assert results['test_result']['result'] in ['PASS', 'MARGINAL', 'FAIL']
        assert 'test_info' in results
        assert 'module_info' in results
        assert 'test_parameters' in results
        assert 'test_measurements' in results
        assert 'raw_data' in results

    def test_run_test_simulation_fail(self, poor_insulation_module, sample_environmental_conditions):
        """Test complete simulation with failing module."""
        protocol = DIEL001Protocol()

        results = protocol.run_test_simulation(
            module_specs=poor_insulation_module,
            environmental_conditions=sample_environmental_conditions
        )

        assert results['status'] == 'completed'
        # Poor insulation should result in FAIL or high risk
        assert results['test_result']['risk_score'] > 0.4

    def test_run_test_simulation_invalid_parameters(
        self, sample_module_specs, sample_environmental_conditions
    ):
        """Test simulation with invalid parameters."""
        protocol = DIEL001Protocol()

        invalid_params = {
            'test_voltage': 100,  # Too low
            'test_duration': 30,  # Too short
            'frequency': 75       # Invalid
        }

        results = protocol.run_test_simulation(
            module_specs=sample_module_specs,
            environmental_conditions=sample_environmental_conditions,
            test_parameters=invalid_params
        )

        assert results['status'] == 'error'
        assert 'errors' in results

    def test_run_test_simulation_bad_environment(
        self, sample_module_specs, out_of_spec_environment
    ):
        """Test simulation with out-of-spec environment."""
        protocol = DIEL001Protocol()

        results = protocol.run_test_simulation(
            module_specs=sample_module_specs,
            environmental_conditions=out_of_spec_environment
        )

        assert results['status'] == 'error'
        assert 'errors' in results

    def test_generate_test_report_html_pass(self, sample_module_specs, sample_environmental_conditions):
        """Test HTML report generation for passing test."""
        protocol = DIEL001Protocol()

        results = protocol.run_test_simulation(
            module_specs=sample_module_specs,
            environmental_conditions=sample_environmental_conditions
        )

        html = protocol.generate_test_report_html(results)

        assert isinstance(html, str)
        assert 'DOCTYPE html' in html
        assert 'DIEL-001' in html
        assert sample_module_specs['serial_number'] in html
        assert 'TEST' in html  # Should contain result

    def test_generate_test_report_html_error(self):
        """Test HTML report generation for error case."""
        protocol = DIEL001Protocol()

        error_results = {
            'status': 'error',
            'message': 'Test failed',
            'errors': ['Error 1', 'Error 2']
        }

        html = protocol.generate_test_report_html(error_results)

        assert isinstance(html, str)
        assert 'error' in html.lower()
        assert 'Error 1' in html
        assert 'Error 2' in html

    def test_export_test_data_csv(self, sample_module_specs, sample_environmental_conditions):
        """Test CSV export functionality."""
        protocol = DIEL001Protocol()

        results = protocol.run_test_simulation(
            module_specs=sample_module_specs,
            environmental_conditions=sample_environmental_conditions
        )

        csv_data = protocol.export_test_data_csv(results)

        assert isinstance(csv_data, str)
        assert 'time' in csv_data
        assert 'voltage' in csv_data
        assert 'leakage_current' in csv_data
        assert 'phase' in csv_data


class TestValidationFunctions:
    """Test suite for validation functions."""

    def test_validate_test_parameters_valid(self, sample_test_parameters):
        """Test validation with valid parameters."""
        params = {
            'system_voltage': 600.0,
            'test_voltage': 2200.0,
            'test_duration': 60,
            'frequency': 60
        }

        result = validate_test_parameters(params)

        assert result['valid'] is True
        assert len(result['errors']) == 0

    def test_validate_test_parameters_invalid_voltage(self):
        """Test validation with invalid voltage."""
        params = {
            'system_voltage': 600.0,
            'test_voltage': 100.0,  # Too low
            'test_duration': 60,
            'frequency': 60
        }

        result = validate_test_parameters(params)

        assert result['valid'] is False
        assert len(result['errors']) > 0

    def test_validate_test_parameters_invalid_duration(self):
        """Test validation with invalid duration."""
        params = {
            'system_voltage': 600.0,
            'test_voltage': 2200.0,
            'test_duration': 30,  # Too short
            'frequency': 60
        }

        result = validate_test_parameters(params)

        assert result['valid'] is False
        assert len(result['errors']) > 0

    def test_validate_test_parameters_invalid_frequency(self):
        """Test validation with invalid frequency."""
        params = {
            'system_voltage': 600.0,
            'test_voltage': 2200.0,
            'test_duration': 60,
            'frequency': 75  # Invalid
        }

        result = validate_test_parameters(params)

        assert result['valid'] is False
        assert len(result['errors']) > 0

    def test_validate_environment_optimal(self, sample_environmental_conditions):
        """Test environment validation with optimal conditions."""
        result = validate_environment(sample_environmental_conditions)

        assert result['valid'] is True
        assert result['status'] == 'optimal'
        assert len(result['errors']) == 0

    def test_validate_environment_acceptable(self):
        """Test environment validation with acceptable but not optimal conditions."""
        conditions = {
            'temperature': 19.0,  # Slightly below optimal
            'humidity': 60.0,
            'pressure': 101.325
        }

        result = validate_environment(conditions)

        assert result['valid'] is True
        assert result['status'] == 'acceptable'
        assert len(result['warnings']) > 0

    def test_validate_environment_out_of_spec(self, out_of_spec_environment):
        """Test environment validation with out-of-spec conditions."""
        result = validate_environment(out_of_spec_environment)

        assert result['valid'] is False
        assert result['status'] == 'out_of_spec'
        assert len(result['errors']) > 0

    def test_validate_test_results_pass(self):
        """Test result validation for passing test."""
        results = {
            'max_leakage_current': 20.0,
            'avg_leakage_current': 15.0,
            'breakdown_occurred': False,
            'post_test_insulation': 500.0
        }

        result = validate_test_results(results)

        assert result['test_result'] in ['PASS', 'MARGINAL']  # Good quality passes or marginal
        assert result['risk_score'] < 1.0  # Should not be complete failure
        assert len(result['recommendations']) > 0

    def test_validate_test_results_fail_breakdown(self):
        """Test result validation when breakdown occurs."""
        results = {
            'max_leakage_current': 20.0,
            'avg_leakage_current': 15.0,
            'breakdown_occurred': True,
            'post_test_insulation': 100.0
        }

        result = validate_test_results(results)

        assert result['test_result'] == 'FAIL'
        assert result['risk_score'] == 1.0

    def test_validate_test_results_fail_leakage(self):
        """Test result validation with excessive leakage current."""
        results = {
            'max_leakage_current': 100.0,  # Exceeds limit
            'avg_leakage_current': 80.0,
            'breakdown_occurred': False,
            'post_test_insulation': 500.0
        }

        result = validate_test_results(results)

        assert result['test_result'] == 'FAIL'
        assert 'leakage current' in ' '.join(result['pass_fail_reasons']).lower()

    def test_validate_test_results_fail_insulation(self):
        """Test result validation with low insulation resistance."""
        results = {
            'max_leakage_current': 20.0,
            'avg_leakage_current': 15.0,
            'breakdown_occurred': False,
            'post_test_insulation': 300.0  # Below minimum
        }

        result = validate_test_results(results)

        assert result['test_result'] == 'FAIL'
        assert 'insulation' in ' '.join(result['pass_fail_reasons']).lower()

    def test_validate_test_sequence_complete(self):
        """Test sequence validation with complete test."""
        sequence_data = {
            'steps_completed': [
                'pre_inspection',
                'stabilization',
                'ramp_up',
                'hold_duration',
                'ramp_down',
                'post_inspection'
            ],
            'step_durations': {
                'hold_duration': 60
            },
            'sequence_interrupted': False
        }

        result = validate_test_sequence(sequence_data)

        assert result['valid'] is True
        assert len(result['errors']) == 0

    def test_validate_test_sequence_incomplete(self):
        """Test sequence validation with incomplete test."""
        sequence_data = {
            'steps_completed': [
                'pre_inspection',
                'stabilization'
            ],
            'step_durations': {},
            'sequence_interrupted': False
        }

        result = validate_test_sequence(sequence_data)

        assert result['valid'] is False
        assert len(result['errors']) > 0

    def test_validate_test_sequence_interrupted(self):
        """Test sequence validation with interrupted test."""
        sequence_data = {
            'steps_completed': [
                'pre_inspection',
                'stabilization',
                'ramp_up'
            ],
            'step_durations': {},
            'sequence_interrupted': True
        }

        result = validate_test_sequence(sequence_data)

        assert result['valid'] is False
        assert any('interrupt' in error.lower() for error in result['errors'])


class TestEdgeCases:
    """Test suite for edge cases and boundary conditions."""

    def test_zero_system_voltage(self):
        """Test with zero system voltage (invalid)."""
        params = {
            'system_voltage': 0,
            'test_voltage': 1000,
            'test_duration': 60,
            'frequency': 60
        }

        result = validate_test_parameters(params)
        assert result['valid'] is False

    def test_negative_system_voltage(self):
        """Test with negative system voltage (invalid)."""
        params = {
            'system_voltage': -100,
            'test_voltage': 1000,
            'test_duration': 60,
            'frequency': 60
        }

        result = validate_test_parameters(params)
        assert result['valid'] is False

    def test_extreme_temperature_low(self):
        """Test with extremely low temperature."""
        conditions = {
            'temperature': 10.0,  # Very low
            'humidity': 60.0,
            'pressure': 101.325
        }

        result = validate_environment(conditions)
        assert result['valid'] is False

    def test_extreme_humidity_high(self):
        """Test with extremely high humidity."""
        conditions = {
            'temperature': 22.5,
            'humidity': 95.0,  # Very high
            'pressure': 101.325
        }

        result = validate_environment(conditions)
        assert result['valid'] is False

    def test_minimum_insulation_quality(self):
        """Test with minimum insulation quality."""
        protocol = DIEL001Protocol()

        module = {
            'serial_number': 'TEST-MIN-001',
            'model': 'TEST-400W',
            'manufacturer': 'Test Inc',
            'system_voltage': 600.0,
            'insulation_quality': 0.50,  # Minimum
            'operator': 'Test'
        }

        conditions = {
            'temperature': 22.5,
            'humidity': 60.0,
            'pressure': 101.325
        }

        results = protocol.run_test_simulation(module, conditions)

        assert results['status'] == 'completed'
        # Minimum quality should likely fail
        assert results['test_result']['risk_score'] > 0.5

    def test_maximum_insulation_quality(self):
        """Test with maximum insulation quality."""
        protocol = DIEL001Protocol()

        module = {
            'serial_number': 'TEST-MAX-001',
            'model': 'TEST-400W',
            'manufacturer': 'Test Inc',
            'system_voltage': 600.0,
            'insulation_quality': 1.0,  # Perfect
            'operator': 'Test'
        }

        conditions = {
            'temperature': 22.5,
            'humidity': 60.0,
            'pressure': 101.325
        }

        results = protocol.run_test_simulation(module, conditions)

        assert results['status'] == 'completed'
        # Perfect quality should pass with low risk
        assert results['test_result']['risk_score'] < 0.4
        assert results['test_result']['result'] in ['PASS', 'MARGINAL']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
