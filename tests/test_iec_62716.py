"""
Unit Tests for IEC 62716 NH3 Exposure Testing Module
Tests calculation functions, validation, and compliance checking
"""

import unittest
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.iec_62716_testing import (
    NH3ExposureCalculator,
    NH3TestValidator,
    NH3DataAnalyzer,
    calculate_all_degradations,
    validate_cycle_conditions
)
from utils.config import NH3_TEST_PARAMS, NH3_PASS_FAIL_CRITERIA


class TestNH3ExposureCalculator(unittest.TestCase):
    """Test NH3ExposureCalculator class"""

    def setUp(self):
        self.calc = NH3ExposureCalculator()

    def test_calculate_degradation_percent(self):
        """Test degradation percentage calculation"""
        # Normal degradation
        result = self.calc.calculate_degradation_percent(100.0, 95.0)
        self.assertEqual(result, 5.0)

        # No degradation
        result = self.calc.calculate_degradation_percent(100.0, 100.0)
        self.assertEqual(result, 0.0)

        # Improvement (negative degradation)
        result = self.calc.calculate_degradation_percent(100.0, 105.0)
        self.assertEqual(result, -5.0)

        # Zero initial value edge case
        result = self.calc.calculate_degradation_percent(0.0, 50.0)
        self.assertEqual(result, 0.0)

    def test_calculate_fill_factor(self):
        """Test fill factor calculation"""
        # Typical module parameters
        voc = 40.0  # V
        isc = 10.0  # A
        pmax = 350.0  # W
        ff = self.calc.calculate_fill_factor(voc, isc, pmax)

        expected_ff = 350.0 / (40.0 * 10.0)
        self.assertAlmostEqual(ff, expected_ff, places=4)

        # Edge case: zero values
        ff_zero = self.calc.calculate_fill_factor(0.0, 10.0, 100.0)
        self.assertEqual(ff_zero, 0.0)

    def test_calculate_total_exposure_hours(self):
        """Test total exposure hours calculation"""
        cycles = [
            {'exposure_duration_hours': 24.0},
            {'exposure_duration_hours': 24.0},
            {'exposure_duration_hours': 23.5}
        ]

        total = self.calc.calculate_total_exposure_hours(cycles)
        self.assertEqual(total, 71.5)

        # Empty cycles
        self.assertEqual(self.calc.calculate_total_exposure_hours([]), 0.0)

    def test_calculate_exposure_dose(self):
        """Test exposure dose calculation"""
        dose = self.calc.calculate_exposure_dose(500.0, 24.0)
        self.assertEqual(dose, 12000.0)  # 500 ppm * 24 hours

    def test_estimate_remaining_cycles(self):
        """Test remaining cycle estimation"""
        target_hours = NH3_TEST_PARAMS['total_exposure_hours']  # 768 hours
        cycle_duration = NH3_TEST_PARAMS['cycle_duration_hours']  # 24 hours

        # At start
        remaining = self.calc.estimate_remaining_cycles(0, 0.0)
        expected = int((target_hours - 0) / cycle_duration)
        self.assertEqual(remaining, expected)

        # Halfway through
        remaining = self.calc.estimate_remaining_cycles(16, 384.0)
        expected = int((target_hours - 384) / cycle_duration)
        self.assertEqual(remaining, expected)

        # Completed
        remaining = self.calc.estimate_remaining_cycles(32, 768.0)
        self.assertEqual(remaining, 0)

    def test_project_final_degradation(self):
        """Test final degradation projection"""
        # Linear projection
        current_deg = 2.0  # 2% degradation
        current_hours = 400.0
        target_hours = 800.0

        projected = self.calc.project_final_degradation(
            current_deg, current_hours, target_hours
        )

        expected = (2.0 / 400.0) * 800.0
        self.assertEqual(projected, expected)


class TestNH3TestValidator(unittest.TestCase):
    """Test NH3TestValidator class"""

    def setUp(self):
        self.validator = NH3TestValidator()

    def test_validate_nh3_concentration(self):
        """Test NH3 concentration validation"""
        # Valid concentration
        valid, msg = self.validator.validate_nh3_concentration(500.0)
        self.assertTrue(valid)

        # Within tolerance
        valid, msg = self.validator.validate_nh3_concentration(480.0)
        self.assertTrue(valid)

        # Too low
        valid, msg = self.validator.validate_nh3_concentration(400.0)
        self.assertFalse(valid)
        self.assertIn("below minimum", msg)

        # Too high
        valid, msg = self.validator.validate_nh3_concentration(600.0)
        self.assertFalse(valid)
        self.assertIn("exceeds maximum", msg)

    def test_validate_temperature(self):
        """Test temperature validation"""
        # Valid temperature
        valid, msg = self.validator.validate_temperature(50.0)
        self.assertTrue(valid)

        # Within tolerance
        valid, msg = self.validator.validate_temperature(51.5)
        self.assertTrue(valid)

        # Too low
        valid, msg = self.validator.validate_temperature(45.0)
        self.assertFalse(valid)

        # Too high
        valid, msg = self.validator.validate_temperature(55.0)
        self.assertFalse(valid)

    def test_validate_humidity(self):
        """Test humidity validation"""
        # Valid humidity
        valid, msg = self.validator.validate_humidity(85.0)
        self.assertTrue(valid)

        # Within tolerance
        valid, msg = self.validator.validate_humidity(83.0)
        self.assertTrue(valid)

        # Too low
        valid, msg = self.validator.validate_humidity(70.0)
        self.assertFalse(valid)

        # Too high
        valid, msg = self.validator.validate_humidity(95.0)
        self.assertFalse(valid)

    def test_validate_exposure_duration(self):
        """Test exposure duration validation"""
        # Sufficient duration
        valid, msg = self.validator.validate_exposure_duration(768.0)
        self.assertTrue(valid)

        # More than required
        valid, msg = self.validator.validate_exposure_duration(800.0)
        self.assertTrue(valid)

        # Insufficient duration
        valid, msg = self.validator.validate_exposure_duration(700.0)
        self.assertFalse(valid)

    def test_validate_test_conditions(self):
        """Test complete test conditions validation"""
        # All valid conditions
        cycle_data = {
            'nh3_concentration_ppm': 500.0,
            'temperature_c': 50.0,
            'relative_humidity_percent': 85.0
        }

        validations = self.validator.validate_test_conditions(cycle_data)

        self.assertTrue(validations['concentration'][0])
        self.assertTrue(validations['temperature'][0])
        self.assertTrue(validations['humidity'][0])

        # Some invalid conditions
        cycle_data_invalid = {
            'nh3_concentration_ppm': 600.0,  # Too high
            'temperature_c': 50.0,
            'relative_humidity_percent': 70.0  # Too low
        }

        validations = self.validator.validate_test_conditions(cycle_data_invalid)

        self.assertFalse(validations['concentration'][0])
        self.assertTrue(validations['temperature'][0])
        self.assertFalse(validations['humidity'][0])

    def test_check_pass_fail_criteria(self):
        """Test pass/fail criteria checking"""
        # Passing result
        result_pass = {
            'power_degradation_percent': 3.0,
            'voc_degradation_percent': 2.0,
            'isc_degradation_percent': 2.5,
            'ff_degradation_percent': 1.5,
            'visual_inspection_post': 'no defects observed'
        }

        status, reasons = self.validator.check_pass_fail_criteria(result_pass)
        self.assertEqual(status, 'pass')
        self.assertEqual(len(reasons), 0)

        # Failing result - power degradation
        result_fail = {
            'power_degradation_percent': 6.0,  # Over 5% limit
            'voc_degradation_percent': 2.0,
            'isc_degradation_percent': 2.5,
            'ff_degradation_percent': 1.5,
            'visual_inspection_post': 'minor soiling only'
        }

        status, reasons = self.validator.check_pass_fail_criteria(result_fail)
        self.assertEqual(status, 'fail')
        self.assertGreater(len(reasons), 0)
        self.assertTrue(any('Power degradation' in r for r in reasons))

        # Failing result - visual defects
        result_fail_visual = {
            'power_degradation_percent': 3.0,
            'voc_degradation_percent': 2.0,
            'isc_degradation_percent': 2.5,
            'ff_degradation_percent': 1.5,
            'visual_inspection_post': 'corrosion detected on cell metallization'
        }

        status, reasons = self.validator.check_pass_fail_criteria(result_fail_visual)
        self.assertEqual(status, 'fail')
        self.assertTrue(any('corrosion' in r for r in reasons))


class TestNH3DataAnalyzer(unittest.TestCase):
    """Test NH3DataAnalyzer class"""

    def setUp(self):
        self.analyzer = NH3DataAnalyzer()

    def test_analyze_degradation_trend(self):
        """Test degradation trend analysis"""
        # Create sample measurements with increasing degradation
        base_time = datetime.now()
        measurements = [
            {
                'measurement_datetime': (base_time + timedelta(hours=i*24)).isoformat(),
                'degradation_percent': 0.5 + (i * 0.5)  # Linear increase
            }
            for i in range(10)
        ]

        trend = self.analyzer.analyze_degradation_trend(measurements)

        self.assertEqual(trend['trend'], 'increasing')
        self.assertGreater(trend['slope'], 0)
        self.assertGreater(trend['r_squared'], 0.9)  # Should be highly linear

        # Insufficient data
        trend_insufficient = self.analyzer.analyze_degradation_trend([measurements[0]])
        self.assertEqual(trend_insufficient['trend'], 'insufficient_data')

    def test_identify_anomalies(self):
        """Test anomaly detection"""
        # Normal measurements
        measurements = [
            {'degradation_percent': 2.0},
            {'degradation_percent': 2.1},
            {'degradation_percent': 2.2},
            {'degradation_percent': 2.1},
            {'degradation_percent': 2.3},
        ]

        anomalies = self.analyzer.identify_anomalies(measurements, threshold_std_dev=2.0)
        self.assertEqual(len(anomalies), 0)  # No anomalies

        # Add an outlier
        measurements.append({'degradation_percent': 8.0})  # Outlier

        anomalies = self.analyzer.identify_anomalies(measurements, threshold_std_dev=2.0)
        self.assertGreater(len(anomalies), 0)  # Outlier detected
        self.assertEqual(anomalies[0]['measurement']['degradation_percent'], 8.0)

    def test_generate_compliance_report(self):
        """Test compliance report generation"""
        session_data = {
            'test_name': 'Test Session 1',
            'test_date': '2024-01-01',
            'operator_name': 'John Doe',
            'facility_location': 'Lab A'
        }

        cycles = [
            {
                'cycle_number': i,
                'nh3_concentration_ppm': 500.0,
                'temperature_c': 50.0,
                'relative_humidity_percent': 85.0,
                'exposure_duration_hours': 24.0
            }
            for i in range(1, 33)  # 32 cycles = 768 hours
        ]

        samples = [
            {'sample_id': 1, 'module_serial_number': 'MOD001'}
        ]

        results = [
            {
                'sample_id': 1,
                'power_degradation_percent': 3.0,
                'pass_fail_status': 'pass'
            }
        ]

        report = self.analyzer.generate_compliance_report(
            session_data, cycles, samples, results
        )

        self.assertEqual(report['standard'], 'IEC 62716:2013')
        self.assertEqual(report['total_samples'], 1)
        self.assertEqual(report['total_cycles'], 32)
        self.assertEqual(report['overall_compliance'], 'compliant')
        self.assertTrue(report['compliance_summary']['exposure_duration']['valid'])


class TestConvenienceFunctions(unittest.TestCase):
    """Test convenience functions"""

    def test_calculate_all_degradations(self):
        """Test calculate_all_degradations function"""
        initial = {
            'voc': 40.0,
            'isc': 10.0,
            'pmax': 350.0,
            'fill_factor': 0.875
        }

        current = {
            'voc': 38.0,
            'isc': 9.5,
            'pmax': 330.0,
            'fill_factor': 0.850
        }

        degradations = calculate_all_degradations(initial, current)

        self.assertIn('voc_degradation', degradations)
        self.assertIn('isc_degradation', degradations)
        self.assertIn('pmax_degradation', degradations)
        self.assertIn('ff_degradation', degradations)

        # Check values are reasonable
        self.assertAlmostEqual(degradations['voc_degradation'], 5.0, places=1)
        self.assertAlmostEqual(degradations['isc_degradation'], 5.0, places=1)

    def test_validate_cycle_conditions(self):
        """Test validate_cycle_conditions function"""
        # Valid conditions
        cycle_valid = {
            'nh3_concentration_ppm': 500.0,
            'temperature_c': 50.0,
            'relative_humidity_percent': 85.0
        }

        self.assertTrue(validate_cycle_conditions(cycle_valid))

        # Invalid conditions
        cycle_invalid = {
            'nh3_concentration_ppm': 600.0,  # Too high
            'temperature_c': 50.0,
            'relative_humidity_percent': 85.0
        }

        self.assertFalse(validate_cycle_conditions(cycle_invalid))


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions"""

    def test_zero_values(self):
        """Test handling of zero values"""
        calc = NH3ExposureCalculator()

        # Zero initial value
        deg = calc.calculate_degradation_percent(0.0, 100.0)
        self.assertEqual(deg, 0.0)

        # Zero fill factor inputs
        ff = calc.calculate_fill_factor(0.0, 0.0, 0.0)
        self.assertEqual(ff, 0.0)

    def test_negative_values(self):
        """Test handling of negative values (improvement)"""
        calc = NH3ExposureCalculator()

        # Negative degradation (improvement)
        deg = calc.calculate_degradation_percent(100.0, 105.0)
        self.assertEqual(deg, -5.0)

    def test_large_values(self):
        """Test handling of large values"""
        calc = NH3ExposureCalculator()

        # Large exposure dose
        dose = calc.calculate_exposure_dose(10000.0, 1000.0)
        self.assertEqual(dose, 10000000.0)

    def test_empty_collections(self):
        """Test handling of empty collections"""
        calc = NH3ExposureCalculator()
        analyzer = NH3DataAnalyzer()

        # Empty cycles list
        total = calc.calculate_total_exposure_hours([])
        self.assertEqual(total, 0.0)

        # Empty measurements
        trend = analyzer.analyze_degradation_trend([])
        self.assertEqual(trend['trend'], 'insufficient_data')

        anomalies = analyzer.identify_anomalies([])
        self.assertEqual(len(anomalies), 0)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)
