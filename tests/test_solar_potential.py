"""
Test Suite for Solar Potential Analysis Module

Tests for:
- Irradiation calculator
- Generation estimator
- Tilt optimizer
- Degradation model
- Integration tests
"""

import unittest
import numpy as np
import pandas as pd
from datetime import datetime
import sys
from pathlib import Path

# Add modules to path
sys.path.append(str(Path(__file__).parent.parent))

from modules.solar_potential import (
    IrradiationCalculator,
    GenerationEstimator,
    TiltOptimizer,
    DegradationModel
)
from modules.solar_potential.generation_estimator import (
    SystemParameters,
    LossParameters
)


class TestIrradiationCalculator(unittest.TestCase):
    """Test cases for IrradiationCalculator"""

    def setUp(self):
        """Set up test fixtures"""
        self.calc = IrradiationCalculator(
            latitude=23.0258,
            longitude=72.5873,
            altitude=0.0
        )

    def test_annual_irradiation_calculation(self):
        """Test annual irradiation from hourly GHI"""
        # Create synthetic hourly GHI data (8760 hours)
        hourly_ghi = np.random.uniform(0, 800, 8760)  # W/m²

        annual = self.calc.calculate_annual_irradiation(hourly_ghi)

        # Check reasonable range for annual irradiation
        self.assertGreater(annual, 0)
        self.assertLess(annual, 3000)  # Max ~3000 kWh/m²/year

    def test_peak_sun_hours_calculation(self):
        """Test PSH calculation"""
        annual_irradiation = 1800  # kWh/m²/year

        psh = self.calc.calculate_peak_sun_hours(annual_irradiation)

        # PSH should be daily average
        self.assertGreater(psh, 0)
        self.assertLess(psh, 12)  # Max ~12 hours/day

        # Check approximate value
        expected_psh = 1800 / 365
        self.assertAlmostEqual(psh, expected_psh, places=2)

    def test_sunshine_days_estimation(self):
        """Test sunshine days estimation"""
        # Create data with clear pattern
        hourly_ghi = np.concatenate([
            np.full(24 * 300, 600),  # 300 sunny days
            np.full(24 * 65, 50)     # 65 cloudy days
        ])

        days = self.calc.estimate_sunshine_days(hourly_ghi, threshold_kwh_m2=3.0)

        # Should detect most sunny days
        self.assertGreater(days, 250)
        self.assertLess(days, 320)

    def test_tilt_factor_calculation(self):
        """Test tilt factor calculation"""
        # Optimal tilt (latitude)
        factor_optimal = self.calc.calculate_tilt_factor(23.0, 23.0)
        self.assertGreater(factor_optimal, 1.0)  # Should gain over horizontal

        # Horizontal
        factor_horizontal = self.calc.calculate_tilt_factor(0, 23.0)
        self.assertAlmostEqual(factor_horizontal, 1.0, delta=0.1)

        # Very steep (poor)
        factor_steep = self.calc.calculate_tilt_factor(80, 23.0)
        self.assertLess(factor_steep, factor_optimal)

    def test_aoi_calculation(self):
        """Test angle of incidence calculation"""
        # South-facing at noon (low AOI)
        aoi = self.calc.calculate_aoi(
            surface_tilt=20,
            surface_azimuth=180,
            solar_zenith=np.array([30]),
            solar_azimuth=np.array([180])
        )

        self.assertGreater(aoi[0], 0)
        self.assertLess(aoi[0], 90)

    def test_bifacial_gain_estimation(self):
        """Test bifacial module gain estimation"""
        poa_front = np.array([800, 600, 400])

        rear_irradiance = self.calc.estimate_bifacial_gain(
            poa_global_front=poa_front,
            albedo=0.3,
            bifaciality=0.7,
            height_meters=1.5
        )

        # Rear should be positive but less than front
        self.assertTrue(np.all(rear_irradiance > 0))
        self.assertTrue(np.all(rear_irradiance < poa_front))


class TestGenerationEstimator(unittest.TestCase):
    """Test cases for GenerationEstimator"""

    def setUp(self):
        """Set up test fixtures"""
        self.system_params = SystemParameters(
            dc_capacity_kw=1000.0,
            ac_capacity_kw=950.0,
            module_efficiency=0.20,
            inverter_efficiency=0.98
        )

        self.loss_params = LossParameters(
            soiling_loss=0.02,
            shading_loss=0.03,
            mismatch_loss=0.02,
            dc_wiring_loss=0.02,
            lid_loss=0.02
        )

        self.estimator = GenerationEstimator(
            system_params=self.system_params,
            loss_params=self.loss_params
        )

    def test_dc_generation_calculation(self):
        """Test DC power generation calculation"""
        poa_irradiance = np.array([1000, 800, 600, 400, 200])  # W/m²
        cell_temperature = np.array([25, 30, 35, 40, 45])  # °C

        dc_power = self.estimator.calculate_dc_generation(
            poa_irradiance=poa_irradiance,
            cell_temperature=cell_temperature
        )

        # Check output is reasonable
        self.assertEqual(len(dc_power), len(poa_irradiance))
        self.assertTrue(np.all(dc_power >= 0))
        self.assertTrue(np.all(dc_power <= self.system_params.dc_capacity_kw))

        # Check power scales with irradiance
        self.assertGreater(dc_power[0], dc_power[1])
        self.assertGreater(dc_power[1], dc_power[2])

    def test_inverter_efficiency_model(self):
        """Test load-dependent inverter efficiency"""
        dc_power = np.array([10, 50, 200, 500, 900, 1000])  # kW

        efficiency = self.estimator.calculate_inverter_efficiency(
            dc_power=dc_power,
            ac_capacity_kw=950.0,
            model='weighted'
        )

        # Check efficiency is in valid range
        self.assertTrue(np.all(efficiency > 0.8))
        self.assertTrue(np.all(efficiency <= 1.0))

        # Mid-load should have highest efficiency
        mid_idx = 3
        self.assertGreater(efficiency[mid_idx], efficiency[0])  # Better than low load

    def test_ac_generation_calculation(self):
        """Test AC power generation with clipping"""
        # Create DC power that exceeds AC capacity
        dc_power = np.array([800, 900, 950, 1000, 1050])  # kW

        ac_power, clipping = self.estimator.calculate_ac_generation(dc_power)

        # AC should not exceed capacity
        self.assertTrue(np.all(ac_power <= self.system_params.ac_capacity_kw))

        # Clipping should occur at high DC input
        self.assertGreater(clipping[-1], 0)

    def test_loss_parameters_combination(self):
        """Test DC and AC loss combination"""
        dc_losses = self.loss_params.get_combined_dc_losses()
        ac_losses = self.loss_params.get_combined_ac_losses()

        # Losses should be positive
        self.assertGreater(dc_losses, 0)
        self.assertGreater(ac_losses, 0)

        # Should be less than individual sum (multiplicative)
        individual_sum = (
            self.loss_params.soiling_loss +
            self.loss_params.shading_loss +
            self.loss_params.mismatch_loss +
            self.loss_params.dc_wiring_loss +
            self.loss_params.lid_loss
        )
        self.assertLess(dc_losses, individual_sum)

    def test_performance_ratio_calculation(self):
        """Test PR calculation"""
        actual_energy = 1200000  # kWh
        reference_energy = 1500000  # kWh

        pr = self.estimator.calculate_performance_ratio(actual_energy, reference_energy)

        self.assertAlmostEqual(pr, 80.0, places=1)

        # Edge case: zero reference
        pr_zero = self.estimator.calculate_performance_ratio(1000, 0)
        self.assertEqual(pr_zero, 0.0)

    def test_uncertainty_estimation(self):
        """Test P-value uncertainty ranges"""
        annual_ac = 1500000  # kWh

        uncertainty = self.estimator.estimate_uncertainty_ranges(
            annual_ac_kwh=annual_ac,
            weather_uncertainty=0.05,
            model_uncertainty=0.03,
            degradation_uncertainty=0.02
        )

        # Check P-values are ordered correctly
        self.assertLess(uncertainty['P90'], uncertainty['P50'])
        self.assertLess(uncertainty['P50'], uncertainty['P10'])

        # P90 should be conservative
        self.assertLess(uncertainty['P90'], annual_ac)

        # P10 should be optimistic
        self.assertGreater(uncertainty['P10'], annual_ac)


class TestTiltOptimizer(unittest.TestCase):
    """Test cases for TiltOptimizer"""

    def setUp(self):
        """Set up test fixtures"""
        self.optimizer = TiltOptimizer(
            latitude=23.0258,
            longitude=72.5873
        )

    def test_optimal_tilt_simple(self):
        """Test simple tilt optimization"""
        # Annual optimization
        annual_tilt = self.optimizer.calculate_optimal_tilt_simple('annual')
        self.assertAlmostEqual(annual_tilt, abs(self.optimizer.latitude), delta=2)

        # Summer optimization (should be less)
        summer_tilt = self.optimizer.calculate_optimal_tilt_simple('summer')
        self.assertLess(summer_tilt, annual_tilt)

        # Winter optimization (should be more)
        winter_tilt = self.optimizer.calculate_optimal_tilt_simple('winter')
        self.assertGreater(winter_tilt, annual_tilt)

    def test_optimal_azimuth(self):
        """Test optimal azimuth calculation"""
        # Northern hemisphere
        azimuth = self.optimizer.calculate_optimal_azimuth()
        self.assertEqual(azimuth, 180)  # South

        # Southern hemisphere
        optimizer_south = TiltOptimizer(latitude=-23.0, longitude=72.0)
        azimuth_south = optimizer_south.calculate_optimal_azimuth()
        self.assertEqual(azimuth_south, 0)  # North

    def test_tilt_recommendation_with_constraints(self):
        """Test tilt recommendation with constraints"""
        # No constraints
        rec = self.optimizer.recommend_tilt_for_constraints(
            min_tilt=0,
            max_tilt=90,
            optimization_goal='annual'
        )

        self.assertGreater(rec['recommended_tilt'], 0)
        self.assertLess(rec['recommended_tilt'], 90)

        # With roof pitch
        rec_roof = self.optimizer.recommend_tilt_for_constraints(
            roof_pitch=15.0,
            optimization_goal='annual'
        )

        self.assertEqual(rec_roof['recommended_tilt'], 15.0)

    def test_tracker_benefit_calculation(self):
        """Test tracking system benefit estimation"""
        fixed_gen = 1500000  # kWh

        # Single-axis
        single_axis = self.optimizer.calculate_tracker_benefit(
            fixed_generation_kwh=fixed_gen,
            latitude=self.optimizer.latitude,
            tracker_type='single_axis'
        )

        self.assertGreater(single_axis['gain_percentage'], 0)
        self.assertGreater(single_axis['tracked_generation_kwh'], fixed_gen)

        # Dual-axis should be better
        dual_axis = self.optimizer.calculate_tracker_benefit(
            fixed_generation_kwh=fixed_gen,
            latitude=self.optimizer.latitude,
            tracker_type='dual_axis'
        )

        self.assertGreater(
            dual_axis['gain_percentage'],
            single_axis['gain_percentage']
        )

    def test_generation_loss_from_deviation(self):
        """Test generation loss estimation from tilt deviation"""
        optimal_tilt = 23.0

        # No deviation
        loss_0 = self.optimizer._estimate_generation_loss_from_tilt_deviation(
            optimal_tilt, optimal_tilt
        )
        self.assertEqual(loss_0, 0.0)

        # Small deviation
        loss_10 = self.optimizer._estimate_generation_loss_from_tilt_deviation(
            optimal_tilt, optimal_tilt + 10
        )
        self.assertGreater(loss_10, 0)
        self.assertLess(loss_10, 5)  # <5% for 10° deviation

        # Large deviation
        loss_30 = self.optimizer._estimate_generation_loss_from_tilt_deviation(
            optimal_tilt, optimal_tilt + 30
        )
        self.assertGreater(loss_30, loss_10)


class TestDegradationModel(unittest.TestCase):
    """Test cases for DegradationModel"""

    def setUp(self):
        """Set up test fixtures"""
        self.model = DegradationModel(
            annual_degradation_rate=0.005,
            module_type='mono_si'
        )

    def test_linear_degradation(self):
        """Test linear degradation calculation"""
        years = 25
        capacity = self.model.calculate_linear_degradation(years)

        # Check array length
        self.assertEqual(len(capacity), years + 1)

        # Year 0 should be 100%
        self.assertEqual(capacity[0], 100.0)

        # Capacity should decrease
        self.assertGreater(capacity[0], capacity[-1])

        # Year 25 should be ~87.5% (0.5% * 25 years)
        expected_final = 100 - (0.5 * 25)
        self.assertAlmostEqual(capacity[-1], expected_final, places=1)

    def test_exponential_degradation(self):
        """Test exponential degradation calculation"""
        years = 25
        capacity = self.model.calculate_exponential_degradation(years)

        # Exponential should be slightly different from linear
        capacity_linear = self.model.calculate_linear_degradation(years)

        # Should be lower than linear (compound effect)
        self.assertLess(capacity[-1], capacity_linear[-1])

    def test_first_year_lid(self):
        """Test light-induced degradation in first year"""
        years = 25
        lid = 0.02  # 2%

        capacity = self.model.calculate_linear_degradation(
            years=years,
            first_year_lid=lid
        )

        # Should have additional drop in year 1
        year1_capacity = capacity[1]
        self.assertLess(year1_capacity, 100 - 0.5)  # More than just annual degradation

    def test_energy_projection(self):
        """Test energy projection with degradation"""
        first_year = 1500000  # kWh
        years = 25

        projection = self.model.project_energy_with_degradation(
            first_year_energy_kwh=first_year,
            years=years,
            model_type='linear'
        )

        # Check DataFrame structure
        self.assertEqual(len(projection), years + 1)
        self.assertIn('year', projection.columns)
        self.assertIn('annual_energy_kwh', projection.columns)
        self.assertIn('capacity_pct', projection.columns)

        # Energy should decrease over time
        self.assertGreater(
            projection['annual_energy_kwh'].iloc[0],
            projection['annual_energy_kwh'].iloc[-1]
        )

    def test_lifetime_energy_calculation(self):
        """Test total lifetime energy calculation"""
        first_year = 1500000  # kWh
        years = 25

        lifetime_stats = self.model.calculate_lifetime_energy(
            first_year_energy_kwh=first_year,
            years=years
        )

        # Check stats
        self.assertIn('lifetime_energy_kwh', lifetime_stats)
        self.assertIn('average_annual_energy_kwh', lifetime_stats)
        self.assertIn('final_capacity_pct', lifetime_stats)

        # Lifetime should be positive
        self.assertGreater(lifetime_stats['lifetime_energy_kwh'], 0)

        # Average should be less than first year
        self.assertLess(
            lifetime_stats['average_annual_energy_kwh'],
            first_year
        )

    def test_warranty_compliance(self):
        """Test warranty compliance verification"""
        capacity_at_years = {
            10: 90.5,
            25: 81.0
        }

        warranty_periods = [
            (10, 90.0),
            (25, 80.0)
        ]

        model = DegradationModel(warranty_type='standard')
        compliance = model.verify_warranty_compliance(
            capacity_at_years=capacity_at_years,
            warranty_periods=warranty_periods
        )

        # Both should meet warranty
        self.assertTrue(compliance[10])
        self.assertTrue(compliance[25])

    def test_lid_impact_estimation(self):
        """Test LID impact estimation"""
        lid_impact = self.model.estimate_lid_impact(
            module_type='mono_si',
            initial_capacity=100.0
        )

        # Check structure
        self.assertIn('lid_percentage', lid_impact)
        self.assertIn('capacity_after_lid', lid_impact)

        # LID should be positive
        self.assertGreater(lid_impact['lid_percentage'], 0)

        # Capacity after should be less than initial
        self.assertLess(lid_impact['capacity_after_lid'], 100.0)

    def test_scenario_comparison(self):
        """Test degradation scenario comparison"""
        first_year = 1500000

        scenarios = self.model.compare_degradation_scenarios(
            first_year_energy_kwh=first_year,
            years=25
        )

        # Should have multiple scenarios
        self.assertGreater(len(scenarios), 1)

        # Optimistic should be better than conservative
        optimistic = scenarios[scenarios['scenario'].str.contains('Optimistic')]
        conservative = scenarios[scenarios['scenario'].str.contains('Conservative')]

        self.assertGreater(
            optimistic['lifetime_energy_kwh'].values[0],
            conservative['lifetime_energy_kwh'].values[0]
        )


class TestIntegration(unittest.TestCase):
    """Integration tests for complete workflow"""

    def test_end_to_end_simple_calculation(self):
        """Test complete generation estimation workflow"""
        # 1. Setup location
        latitude = 23.0258
        irrad_calc = IrradiationCalculator(latitude=latitude, longitude=72.5873)

        # 2. Optimize tilt
        tilt_opt = TiltOptimizer(latitude=latitude, longitude=72.5873)
        optimal_tilt = tilt_opt.calculate_optimal_tilt_simple('annual')

        # 3. Calculate irradiation
        annual_ghi = 1800  # kWh/m²/year
        tilt_factor = irrad_calc.calculate_tilt_factor(optimal_tilt, latitude)
        annual_poa = annual_ghi * tilt_factor

        # 4. Estimate generation
        system_params = SystemParameters(
            dc_capacity_kw=1000.0,
            ac_capacity_kw=950.0
        )
        estimator = GenerationEstimator(
            system_params=system_params,
            loss_params=LossParameters()
        )

        # Simple generation estimate
        theoretical_dc = annual_poa * system_params.dc_capacity_kw
        self.assertGreater(theoretical_dc, 0)

        # 5. Project degradation
        first_year_ac = theoretical_dc * 0.75  # 75% PR
        deg_model = DegradationModel(annual_degradation_rate=0.005)

        projection = deg_model.project_energy_with_degradation(
            first_year_energy_kwh=first_year_ac,
            years=25
        )

        # Verify complete workflow
        self.assertGreater(projection['cumulative_energy_kwh'].iloc[-1], 0)
        self.assertEqual(len(projection), 26)  # Years 0-25


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestIrradiationCalculator))
    suite.addTests(loader.loadTestsFromTestCase(TestGenerationEstimator))
    suite.addTests(loader.loadTestsFromTestCase(TestTiltOptimizer))
    suite.addTests(loader.loadTestsFromTestCase(TestDegradationModel))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
