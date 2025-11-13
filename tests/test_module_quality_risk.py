"""
Unit Tests for Module Quality Risk Assessment
Tests integration with NH3 testing system
"""

import unittest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.risk_assessment import assess_module_quality_risk


class TestModuleQualityRisk(unittest.TestCase):
    """Test assess_module_quality_risk function"""

    def test_passed_nh3_test_low_risk(self):
        """Test module that passed NH3 testing"""
        result = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=True,
            power_degradation_percent=2.5,
            visual_defects_detected=False,
            module_certification_level='Premium',
            manufacturer_tier=1,
            module_age_years=0
        )

        self.assertEqual(result['risk_level'], 'Low')
        self.assertLess(result['risk_score'], 0.25)
        self.assertEqual(result['nh3_testing_status'], 'passed')

    def test_failed_nh3_test_high_risk(self):
        """Test module that failed NH3 testing"""
        result = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=False,
            power_degradation_percent=6.5,
            visual_defects_detected=True,
            module_certification_level='Standard',
            manufacturer_tier=2,
            module_age_years=3
        )

        self.assertEqual(result['risk_level'], 'High')
        self.assertGreater(result['risk_score'], 0.50)
        self.assertEqual(result['nh3_testing_status'], 'failed')
        self.assertIn('Failed NH3 corrosion testing', ' '.join(result['risk_factors']))

    def test_no_nh3_testing_moderate_risk(self):
        """Test module without NH3 testing"""
        result = assess_module_quality_risk(
            has_nh3_testing=False,
            nh3_test_passed=None,
            power_degradation_percent=None,
            visual_defects_detected=False,
            module_certification_level='Standard',
            manufacturer_tier=2,
            module_age_years=2
        )

        self.assertGreaterEqual(result['risk_score'], 0.25)
        self.assertEqual(result['nh3_testing_status'], 'not_tested')
        self.assertIn('No NH3 corrosion testing performed',
                     ' '.join(result['risk_factors']))

    def test_high_degradation_risk(self):
        """Test module with high power degradation"""
        result = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=None,  # Test incomplete
            power_degradation_percent=7.0,
            visual_defects_detected=False,
            module_certification_level='Standard',
            manufacturer_tier=2,
            module_age_years=1
        )

        self.assertGreater(result['risk_score'], 0.30)
        self.assertIn('High power degradation', ' '.join(result['risk_factors']))

    def test_visual_defects_increase_risk(self):
        """Test that visual defects increase risk"""
        result_no_defects = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=True,
            power_degradation_percent=2.0,
            visual_defects_detected=False,
            module_certification_level='Standard',
            manufacturer_tier=2,
            module_age_years=2
        )

        result_with_defects = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=True,
            power_degradation_percent=2.0,
            visual_defects_detected=True,
            module_certification_level='Standard',
            manufacturer_tier=2,
            module_age_years=2
        )

        self.assertGreater(
            result_with_defects['risk_score'],
            result_no_defects['risk_score']
        )

    def test_certification_level_impact(self):
        """Test impact of certification level on risk"""
        base_params = {
            'has_nh3_testing': True,
            'nh3_test_passed': True,
            'power_degradation_percent': 2.0,
            'visual_defects_detected': False,
            'manufacturer_tier': 2,
            'module_age_years': 1
        }

        premium = assess_module_quality_risk(
            **base_params,
            module_certification_level='Premium'
        )

        standard = assess_module_quality_risk(
            **base_params,
            module_certification_level='Standard'
        )

        economy = assess_module_quality_risk(
            **base_params,
            module_certification_level='Economy'
        )

        # Premium should have lower risk than standard, and economy highest
        self.assertLess(premium['risk_score'], standard['risk_score'])
        self.assertLess(standard['risk_score'], economy['risk_score'])

    def test_manufacturer_tier_impact(self):
        """Test impact of manufacturer tier on risk"""
        base_params = {
            'has_nh3_testing': True,
            'nh3_test_passed': True,
            'power_degradation_percent': 2.0,
            'visual_defects_detected': False,
            'module_certification_level': 'Standard',
            'module_age_years': 1
        }

        tier1 = assess_module_quality_risk(**base_params, manufacturer_tier=1)
        tier2 = assess_module_quality_risk(**base_params, manufacturer_tier=2)
        tier3 = assess_module_quality_risk(**base_params, manufacturer_tier=3)

        # Tier 1 should have lower risk
        self.assertLess(tier1['risk_score'], tier2['risk_score'])
        self.assertLess(tier2['risk_score'], tier3['risk_score'])

    def test_module_age_impact(self):
        """Test impact of module age on risk"""
        base_params = {
            'has_nh3_testing': True,
            'nh3_test_passed': True,
            'power_degradation_percent': 2.0,
            'visual_defects_detected': False,
            'module_certification_level': 'Standard',
            'manufacturer_tier': 2
        }

        new_module = assess_module_quality_risk(**base_params, module_age_years=0)
        old_module = assess_module_quality_risk(**base_params, module_age_years=10)

        # Older modules should have higher risk
        self.assertGreater(old_module['risk_score'], new_module['risk_score'])

    def test_mitigation_recommendations(self):
        """Test that appropriate mitigation recommendations are provided"""
        # No NH3 testing
        result_no_test = assess_module_quality_risk(
            has_nh3_testing=False,
            nh3_test_passed=None,
            power_degradation_percent=None,
            visual_defects_detected=False,
            module_certification_level='Standard',
            manufacturer_tier=2,
            module_age_years=1
        )

        self.assertTrue(
            any('NH3 corrosion testing' in rec
                for rec in result_no_test['mitigation_recommendations'])
        )

        # Failed test
        result_failed = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=False,
            power_degradation_percent=6.0,
            visual_defects_detected=False,
            module_certification_level='Standard',
            manufacturer_tier=2,
            module_age_years=1
        )

        self.assertTrue(
            any('alternative module' in rec.lower()
                for rec in result_failed['mitigation_recommendations'])
        )

        # Visual defects
        result_defects = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=True,
            power_degradation_percent=2.0,
            visual_defects_detected=True,
            module_certification_level='Standard',
            manufacturer_tier=2,
            module_age_years=1
        )

        self.assertTrue(
            any('inspection' in rec.lower()
                for rec in result_defects['mitigation_recommendations'])
        )

    def test_boundary_conditions(self):
        """Test boundary conditions for risk assessment"""
        # Exactly at 5% degradation threshold
        result_threshold = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=None,
            power_degradation_percent=5.0,
            visual_defects_detected=False,
            module_certification_level='Standard',
            manufacturer_tier=2,
            module_age_years=1
        )

        # Just over threshold
        result_over = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=None,
            power_degradation_percent=5.1,
            visual_defects_detected=False,
            module_certification_level='Standard',
            manufacturer_tier=2,
            module_age_years=1
        )

        # Just over should have higher risk
        self.assertGreater(result_over['risk_score'], result_threshold['risk_score'])

    def test_edge_cases(self):
        """Test edge cases"""
        # Zero degradation
        result_zero = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=True,
            power_degradation_percent=0.0,
            visual_defects_detected=False,
            module_certification_level='Premium',
            manufacturer_tier=1,
            module_age_years=0
        )

        self.assertEqual(result_zero['risk_level'], 'Low')

        # Very high degradation
        result_high = assess_module_quality_risk(
            has_nh3_testing=True,
            nh3_test_passed=False,
            power_degradation_percent=15.0,
            visual_defects_detected=True,
            module_certification_level='Economy',
            manufacturer_tier=3,
            module_age_years=10
        )

        self.assertEqual(result_high['risk_level'], 'High')


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)
