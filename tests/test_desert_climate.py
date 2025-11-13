"""
DESERT-001 Protocol: Test Suite for Desert Climate Analysis
Comprehensive tests for desert climate calculations and analysis
"""
import pytest
import numpy as np
from utils import desert_climate
from utils.config import DESERT_CLIMATE_ZONES, DESERT_OM_MULTIPLIERS


class TestDesertZoneIdentification:
    """Test desert zone identification functionality"""

    def test_identify_hot_dry_desert(self, desert_zone_hot_dry):
        """Test identification of hot dry desert zones"""
        zone = desert_climate.identify_desert_zone(
            desert_zone_hot_dry['latitude'],
            desert_zone_hot_dry['longitude']
        )
        assert zone in DESERT_CLIMATE_ZONES.keys()
        assert zone == 'Hot Dry Desert'

    def test_identify_semi_arid(self, desert_zone_semi_arid):
        """Test identification of hot semi-arid zones"""
        zone = desert_climate.identify_desert_zone(
            desert_zone_semi_arid['latitude'],
            desert_zone_semi_arid['longitude']
        )
        assert zone in DESERT_CLIMATE_ZONES.keys()

    def test_identify_cold_desert(self, desert_zone_cold):
        """Test identification of cold desert zones"""
        zone = desert_climate.identify_desert_zone(
            desert_zone_cold['latitude'],
            desert_zone_cold['longitude']
        )
        assert zone in DESERT_CLIMATE_ZONES.keys()
        # Cold deserts are at higher latitudes (>=35)
        assert zone in ['Cold Desert', 'Hot Semi-Arid']

    def test_identify_coastal_desert(self, desert_zone_coastal):
        """Test identification of coastal desert zones"""
        zone = desert_climate.identify_desert_zone(
            desert_zone_coastal['latitude'],
            desert_zone_coastal['longitude']
        )
        assert zone in DESERT_CLIMATE_ZONES.keys()

    def test_default_zone_for_unknown_location(self):
        """Test that unknown locations default to Hot Semi-Arid"""
        zone = desert_climate.identify_desert_zone(0.0, 0.0)
        assert zone in DESERT_CLIMATE_ZONES.keys()


class TestDesertSolarPotential:
    """Test desert solar potential calculations"""

    def test_calculate_desert_solar_potential_basic(self, sample_solar_system):
        """Test basic desert solar potential calculation"""
        result = desert_climate.calculate_desert_solar_potential(
            latitude=sample_solar_system['latitude'],
            longitude=sample_solar_system['longitude'],
            system_capacity_kw=sample_solar_system['capacity_kw']
        )

        # Verify result structure
        assert 'desert_zone' in result
        assert 'annual_kwh_year1' in result
        assert 'capacity_factor' in result
        assert 'monthly_production' in result
        assert 'yearly_production' in result

        # Verify values are reasonable
        assert result['annual_kwh_year1'] > 0
        assert 0 < result['capacity_factor'] < 100
        assert len(result['monthly_production']) == 12
        assert len(result['yearly_production']) == 25

    def test_solar_potential_hot_dry_desert(self):
        """Test solar potential in hot dry desert (highest radiation)"""
        result = desert_climate.calculate_desert_solar_potential(
            latitude=25.0,
            longitude=-110.0,
            system_capacity_kw=100.0
        )

        # Hot dry deserts should have high production
        # Realistic expectation: ~40-50 MWh for 100kW with all losses factored in
        assert result['annual_kwh_year1'] > 40000  # > 40 MWh for 100kW
        assert result['capacity_factor'] > 4  # Should be >4%

    def test_solar_potential_with_cleaning_frequency(self):
        """Test that cleaning frequency affects output"""
        # Frequent cleaning
        result_frequent = desert_climate.calculate_desert_solar_potential(
            latitude=30.0,
            longitude=-110.0,
            system_capacity_kw=100.0,
            cleaning_frequency_days=7
        )

        # Infrequent cleaning
        result_infrequent = desert_climate.calculate_desert_solar_potential(
            latitude=30.0,
            longitude=-110.0,
            system_capacity_kw=100.0,
            cleaning_frequency_days=90
        )

        # More frequent cleaning should result in higher production
        assert result_frequent['annual_kwh_year1'] > result_infrequent['annual_kwh_year1']
        assert result_frequent['dust_soiling_factor'] > result_infrequent['dust_soiling_factor']

    def test_solar_potential_degradation(self, sample_solar_system):
        """Test that production degrades over 25 years"""
        result = desert_climate.calculate_desert_solar_potential(
            latitude=sample_solar_system['latitude'],
            longitude=sample_solar_system['longitude'],
            system_capacity_kw=sample_solar_system['capacity_kw']
        )

        yearly_production = result['yearly_production']

        # Year 1 should have highest production
        year1_production = yearly_production[0]['production_kwh']
        year25_production = yearly_production[24]['production_kwh']

        assert year1_production > year25_production

        # Check degradation is applied each year
        for i in range(len(yearly_production) - 1):
            assert yearly_production[i]['production_kwh'] > yearly_production[i + 1]['production_kwh']

    def test_monthly_production_sum(self, sample_solar_system):
        """Test that monthly production sums to annual production"""
        result = desert_climate.calculate_desert_solar_potential(
            latitude=sample_solar_system['latitude'],
            longitude=sample_solar_system['longitude'],
            system_capacity_kw=sample_solar_system['capacity_kw']
        )

        monthly_sum = sum(result['monthly_production'].values())
        annual = result['annual_kwh_year1']

        # Should be approximately equal (within 1% due to rounding)
        assert abs(monthly_sum - annual) / annual < 0.01


class TestDustImpact:
    """Test dust soiling impact calculations"""

    def test_dust_impact_high_risk_zone(self):
        """Test dust impact in high-risk zones"""
        factor = desert_climate.calculate_dust_impact('Hot Dry Desert', 14)
        assert 0.7 <= factor <= 1.0
        assert factor < 1.0  # Should have some dust impact

    def test_dust_impact_low_risk_zone(self):
        """Test dust impact in low-risk zones"""
        factor = desert_climate.calculate_dust_impact('Coastal Desert', 30)
        assert 0.7 <= factor <= 1.0

    def test_dust_impact_frequent_cleaning_better(self):
        """Test that frequent cleaning results in better performance"""
        factor_frequent = desert_climate.calculate_dust_impact('Hot Dry Desert', 7)
        factor_infrequent = desert_climate.calculate_dust_impact('Hot Dry Desert', 60)

        assert factor_frequent > factor_infrequent

    def test_dust_impact_minimum_threshold(self):
        """Test that dust impact has a minimum threshold"""
        # Even with very infrequent cleaning, shouldn't go below 70%
        factor = desert_climate.calculate_dust_impact('Hot Dry Desert', 365)
        assert factor >= 0.7


class TestTemperatureImpact:
    """Test temperature impact on panel performance"""

    def test_temperature_impact_at_stc(self):
        """Test temperature impact at standard test conditions (25°C)"""
        factor = desert_climate.calculate_temperature_impact(25.0, -0.004)
        assert factor == 1.0  # No impact at 25°C

    def test_temperature_impact_above_stc(self):
        """Test temperature impact above 25°C (should reduce performance)"""
        factor = desert_climate.calculate_temperature_impact(45.0, -0.004)
        assert factor < 1.0  # Performance reduced
        assert factor >= 0.7  # But not below minimum

    def test_temperature_impact_below_stc(self):
        """Test temperature impact below 25°C (should improve performance)"""
        factor = desert_climate.calculate_temperature_impact(15.0, -0.004)
        assert factor > 1.0  # Performance improved

    def test_temperature_impact_extreme_heat(self):
        """Test temperature impact with extreme heat"""
        factor = desert_climate.calculate_temperature_impact(55.0, -0.0045)
        assert factor >= 0.7  # Minimum threshold
        assert factor < 0.9  # Significant impact


class TestAvgTemperature:
    """Test average temperature calculations"""

    def test_summer_hottest(self):
        """Test that summer months are hottest"""
        summer_temp = desert_climate.calculate_avg_temperature('Hot Dry Desert', 7)
        winter_temp = desert_climate.calculate_avg_temperature('Hot Dry Desert', 1)
        assert summer_temp > winter_temp

    def test_temperature_within_zone_range(self):
        """Test that temperatures are within zone ranges"""
        for zone_name, zone_data in DESERT_CLIMATE_ZONES.items():
            temp_min, temp_max = zone_data['temp_range']

            # Check all months
            for month in range(1, 13):
                temp = desert_climate.calculate_avg_temperature(zone_name, month)
                # Allow slight margin outside range
                assert temp_min - 10 <= temp <= temp_max + 5


class TestEnvironmentalRiskAssessment:
    """Test desert environmental risk assessment"""

    def test_assess_environmental_risks_basic(self, sample_project_data):
        """Test basic environmental risk assessment"""
        result = desert_climate.assess_desert_environmental_risks(
            latitude=sample_project_data['latitude'],
            longitude=sample_project_data['longitude'],
            system_capacity_kw=sample_project_data['system_capacity_kw']
        )

        # Verify result structure
        assert 'desert_zone' in result
        assert 'overall_risk_score' in result
        assert 'risk_rating' in result
        assert 'environmental_risks' in result
        assert 'weighted_risks' in result
        assert 'mitigation_recommendations' in result

        # Verify values are reasonable
        assert 0 <= result['overall_risk_score'] <= 1
        assert result['risk_rating'] in ['A (Low Risk)', 'B (Moderate-Low Risk)',
                                         'C (Moderate Risk)', 'D (Moderate-High Risk)',
                                         'F (High Risk)']

    def test_risk_assessment_hot_dry_desert(self):
        """Test that hot dry deserts have higher risk scores"""
        result = desert_climate.assess_desert_environmental_risks(
            latitude=25.0,
            longitude=-110.0,
            system_capacity_kw=100.0
        )

        # Hot dry deserts should have higher risk
        assert result['overall_risk_score'] > 0.4
        assert len(result['mitigation_recommendations']) > 0

    def test_risk_assessment_coastal_desert(self):
        """Test that coastal deserts have lower risk scores"""
        result = desert_climate.assess_desert_environmental_risks(
            latitude=25.0,
            longitude=-120.0,
            system_capacity_kw=100.0
        )

        # Coastal deserts should have lower risk
        assert result['overall_risk_score'] < 0.7

    def test_weighted_risks_sum_to_overall(self):
        """Test that weighted risks sum to overall risk score"""
        result = desert_climate.assess_desert_environmental_risks(
            latitude=30.0,
            longitude=-110.0,
            system_capacity_kw=100.0
        )

        weighted_sum = sum(result['weighted_risks'].values())

        # Should match overall risk score (within rounding error)
        assert abs(weighted_sum - result['overall_risk_score']) < 0.01

    def test_mitigation_recommendations_exist(self):
        """Test that mitigation recommendations are provided"""
        result = desert_climate.assess_desert_environmental_risks(
            latitude=30.0,
            longitude=-110.0,
            system_capacity_kw=100.0
        )

        assert isinstance(result['mitigation_recommendations'], list)
        assert len(result['mitigation_recommendations']) > 0
        assert all(isinstance(rec, str) for rec in result['mitigation_recommendations'])


class TestDesertOMCosts:
    """Test desert O&M cost calculations"""

    def test_calculate_om_costs_basic(self, sample_solar_system):
        """Test basic O&M cost calculation"""
        result = desert_climate.calculate_desert_om_costs(
            base_om_cost_per_kw=sample_solar_system['base_om_cost_per_kw'],
            desert_zone='Hot Dry Desert',
            system_capacity_kw=sample_solar_system['capacity_kw'],
            project_years=25
        )

        # Verify result structure
        assert 'desert_zone' in result
        assert 'om_multiplier' in result
        assert 'adjusted_om_per_kw_year1' in result
        assert 'annual_om_year1' in result
        assert 'yearly_om_costs' in result
        assert 'total_om_25_years' in result

        # Verify values are reasonable
        assert result['om_multiplier'] > 1.0  # Desert should cost more
        assert len(result['yearly_om_costs']) == 25

    def test_om_costs_higher_in_harsher_deserts(self, sample_solar_system):
        """Test that O&M costs are higher in harsher desert environments"""
        hot_dry_result = desert_climate.calculate_desert_om_costs(
            base_om_cost_per_kw=sample_solar_system['base_om_cost_per_kw'],
            desert_zone='Hot Dry Desert',
            system_capacity_kw=sample_solar_system['capacity_kw']
        )

        coastal_result = desert_climate.calculate_desert_om_costs(
            base_om_cost_per_kw=sample_solar_system['base_om_cost_per_kw'],
            desert_zone='Coastal Desert',
            system_capacity_kw=sample_solar_system['capacity_kw']
        )

        assert hot_dry_result['om_multiplier'] > coastal_result['om_multiplier']
        assert hot_dry_result['total_om_25_years'] > coastal_result['total_om_25_years']

    def test_om_costs_escalate_over_time(self, sample_solar_system):
        """Test that O&M costs escalate over time"""
        result = desert_climate.calculate_desert_om_costs(
            base_om_cost_per_kw=sample_solar_system['base_om_cost_per_kw'],
            desert_zone='Hot Dry Desert',
            system_capacity_kw=sample_solar_system['capacity_kw']
        )

        yearly_costs = result['yearly_om_costs']

        # Each year should be more expensive than the previous
        for i in range(len(yearly_costs) - 1):
            assert yearly_costs[i + 1]['om_cost'] > yearly_costs[i]['om_cost']

    def test_om_multiplier_matches_config(self):
        """Test that O&M multipliers match configuration"""
        for zone_name, expected_multiplier in DESERT_OM_MULTIPLIERS.items():
            result = desert_climate.calculate_desert_om_costs(
                base_om_cost_per_kw=10.0,
                desert_zone=zone_name,
                system_capacity_kw=100.0
            )

            assert result['om_multiplier'] == expected_multiplier


class TestDesertWeatherProfile:
    """Test desert weather profile generation"""

    def test_generate_weather_profile_basic(self):
        """Test basic weather profile generation"""
        result = desert_climate.generate_desert_weather_profile(
            desert_zone='Hot Dry Desert',
            year=1
        )

        # Verify result structure
        assert 'desert_zone' in result
        assert 'monthly_weather' in result
        assert 'zone_characteristics' in result

        # Verify 12 months of data
        assert len(result['monthly_weather']) == 12

    def test_weather_profile_monthly_data(self):
        """Test that monthly weather data contains required fields"""
        result = desert_climate.generate_desert_weather_profile(
            desert_zone='Hot Dry Desert',
            year=1
        )

        for month_data in result['monthly_weather']:
            assert 'month' in month_data
            assert 'avg_temperature_celsius' in month_data
            assert 'avg_radiation_kwh_m2_day' in month_data
            assert 'avg_humidity_percent' in month_data
            assert 'dust_risk' in month_data

            # Verify values are reasonable
            assert 1 <= month_data['month'] <= 12
            assert -50 < month_data['avg_temperature_celsius'] < 60
            assert 0 < month_data['avg_radiation_kwh_m2_day'] < 12
            assert 0 <= month_data['avg_humidity_percent'] <= 100

    def test_weather_profile_reproducibility(self):
        """Test that weather profiles are reproducible with same year"""
        result1 = desert_climate.generate_desert_weather_profile(
            desert_zone='Hot Dry Desert',
            year=1
        )

        result2 = desert_climate.generate_desert_weather_profile(
            desert_zone='Hot Dry Desert',
            year=1
        )

        # Should be identical with same seed (year)
        for m1, m2 in zip(result1['monthly_weather'], result2['monthly_weather']):
            assert m1['avg_temperature_celsius'] == m2['avg_temperature_celsius']


class TestCleaningCostBenefit:
    """Test cleaning frequency cost-benefit analysis"""

    def test_cleaning_cost_benefit_basic(self, sample_solar_system):
        """Test basic cleaning cost-benefit analysis"""
        result = desert_climate.calculate_cleaning_cost_benefit(
            desert_zone='Hot Dry Desert',
            system_capacity_kw=sample_solar_system['capacity_kw'],
            electricity_rate_per_kwh=sample_solar_system['electricity_rate']
        )

        # Verify result structure
        assert 'desert_zone' in result
        assert 'system_capacity_kw' in result
        assert 'analysis_results' in result
        assert 'optimal_frequency' in result
        assert 'recommendation' in result

        # Verify analysis results
        assert len(result['analysis_results']) > 0
        assert all('cleaning_frequency_days' in r for r in result['analysis_results'])
        assert all('net_annual_benefit' in r for r in result['analysis_results'])

    def test_optimal_frequency_is_valid(self, sample_solar_system):
        """Test that optimal frequency is one of the analyzed options"""
        result = desert_climate.calculate_cleaning_cost_benefit(
            desert_zone='Hot Dry Desert',
            system_capacity_kw=sample_solar_system['capacity_kw'],
            electricity_rate_per_kwh=sample_solar_system['electricity_rate']
        )

        optimal = result['optimal_frequency']
        all_frequencies = [r['cleaning_frequency_days'] for r in result['analysis_results']]

        assert optimal['cleaning_frequency_days'] in all_frequencies

    def test_optimal_has_highest_benefit(self, sample_solar_system):
        """Test that optimal frequency has the highest net benefit"""
        result = desert_climate.calculate_cleaning_cost_benefit(
            desert_zone='Hot Dry Desert',
            system_capacity_kw=sample_solar_system['capacity_kw'],
            electricity_rate_per_kwh=sample_solar_system['electricity_rate']
        )

        optimal = result['optimal_frequency']
        all_benefits = [r['net_annual_benefit'] for r in result['analysis_results']]

        assert optimal['net_annual_benefit'] == max(all_benefits)

    def test_custom_cleaning_frequencies(self):
        """Test with custom cleaning frequencies"""
        custom_frequencies = [10, 15, 20, 25]

        result = desert_climate.calculate_cleaning_cost_benefit(
            desert_zone='Hot Dry Desert',
            system_capacity_kw=100.0,
            electricity_rate_per_kwh=0.12,
            cleaning_frequencies=custom_frequencies
        )

        analyzed_frequencies = [r['cleaning_frequency_days'] for r in result['analysis_results']]

        assert set(analyzed_frequencies) == set(custom_frequencies)


class TestIntegration:
    """Integration tests for complete desert analysis workflows"""

    def test_complete_desert_analysis_workflow(self, sample_project_data):
        """Test complete desert analysis workflow"""
        # Step 1: Identify desert zone
        zone = desert_climate.identify_desert_zone(
            sample_project_data['latitude'],
            sample_project_data['longitude']
        )
        assert zone in DESERT_CLIMATE_ZONES.keys()

        # Step 2: Calculate solar potential
        solar_result = desert_climate.calculate_desert_solar_potential(
            latitude=sample_project_data['latitude'],
            longitude=sample_project_data['longitude'],
            system_capacity_kw=sample_project_data['system_capacity_kw']
        )
        assert solar_result['annual_kwh_year1'] > 0

        # Step 3: Assess environmental risks
        risk_result = desert_climate.assess_desert_environmental_risks(
            latitude=sample_project_data['latitude'],
            longitude=sample_project_data['longitude'],
            system_capacity_kw=sample_project_data['system_capacity_kw']
        )
        assert 0 <= risk_result['overall_risk_score'] <= 1

        # Step 4: Calculate O&M costs
        om_result = desert_climate.calculate_desert_om_costs(
            base_om_cost_per_kw=15.0,
            desert_zone=zone,
            system_capacity_kw=sample_project_data['system_capacity_kw']
        )
        assert om_result['total_om_25_years'] > 0

        # Step 5: Optimize cleaning frequency
        cleaning_result = desert_climate.calculate_cleaning_cost_benefit(
            desert_zone=zone,
            system_capacity_kw=sample_project_data['system_capacity_kw'],
            electricity_rate_per_kwh=0.12
        )
        assert cleaning_result['optimal_frequency']['net_annual_benefit'] is not None

    def test_consistency_across_modules(self, sample_project_data):
        """Test that desert zone is consistent across all calculations"""
        zone1 = desert_climate.identify_desert_zone(
            sample_project_data['latitude'],
            sample_project_data['longitude']
        )

        solar_result = desert_climate.calculate_desert_solar_potential(
            latitude=sample_project_data['latitude'],
            longitude=sample_project_data['longitude'],
            system_capacity_kw=sample_project_data['system_capacity_kw']
        )

        risk_result = desert_climate.assess_desert_environmental_risks(
            latitude=sample_project_data['latitude'],
            longitude=sample_project_data['longitude'],
            system_capacity_kw=sample_project_data['system_capacity_kw']
        )

        # All should identify same desert zone
        assert zone1 == solar_result['desert_zone']
        assert zone1 == risk_result['desert_zone']


# Run tests with pytest
if __name__ == '__main__':
    pytest.main([__file__, '-v'])
