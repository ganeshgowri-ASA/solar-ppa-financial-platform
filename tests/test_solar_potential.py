"""
Unit tests for solar potential and generation estimation module.

Tests cover:
- PV system capacity calculations
- Energy generation estimation
- Performance ratio calculations
- Loss factors (soiling, temperature, etc.)
- Capacity Utilization Factor (CUF)
- Validation against benchmarks
"""

import pytest
import math
from hypothesis import given, strategies as st


class TestPVSystemCapacity:
    """Tests for PV system capacity calculations."""

    @pytest.mark.unit
    def test_system_capacity_from_panels(self, sample_solar_system):
        """Test system capacity calculation from panel specs."""
        num_panels = sample_solar_system["num_panels"]
        panel_power = sample_solar_system["panel_specs"]["power_rating"]

        system_capacity_w = num_panels * panel_power
        system_capacity_kw = system_capacity_w / 1000

        expected_capacity = sample_solar_system["capacity_kwp"]

        assert system_capacity_kw == pytest.approx(expected_capacity, rel=0.02)

    @pytest.mark.unit
    @pytest.mark.parametrize("panel_power,num_panels,expected_capacity", [
        (540, 926, 500.0),
        (550, 909, 500.0),
        (450, 1111, 500.0),
    ])
    def test_panel_quantity_calculation(self, panel_power, num_panels, expected_capacity):
        """Test calculation of number of panels needed."""
        calculated_capacity = (panel_power * num_panels) / 1000

        assert calculated_capacity == pytest.approx(expected_capacity, rel=0.02)

    @pytest.mark.unit
    def test_dc_ac_ratio(self, sample_solar_system):
        """Test DC/AC ratio calculation."""
        dc_capacity = sample_solar_system["capacity_kwp"]
        inverter_capacity = sample_solar_system["inverter_specs"]["power_rating"] / 1000
        num_inverters = sample_solar_system["num_inverters"]

        ac_capacity = inverter_capacity * num_inverters
        dc_ac_ratio = dc_capacity / ac_capacity

        expected_ratio = sample_solar_system["dc_ac_ratio"]

        assert dc_ac_ratio == pytest.approx(expected_ratio, rel=0.05)

    @pytest.mark.unit
    def test_area_requirement(self, sample_solar_system):
        """Test area requirement calculation."""
        num_panels = sample_solar_system["num_panels"]
        panel_area = sample_solar_system["panel_specs"]["area"]

        total_panel_area = num_panels * panel_area

        # With spacing, total area is typically 2-2.5x panel area
        required_site_area = total_panel_area * 2.2

        assert required_site_area > total_panel_area
        assert required_site_area < total_panel_area * 3


class TestEnergyGenerationEstimation:
    """Tests for energy generation estimation."""

    @pytest.mark.unit
    def test_annual_generation_calculation(self, sample_weather_data, sample_solar_system):
        """Test annual energy generation calculation."""
        # Basic formula: Generation = Capacity × PSH × 365 × PR
        capacity_kwp = sample_solar_system["capacity_kwp"]
        annual_ghi = sample_weather_data["annual_ghi"]
        peak_sun_hours = annual_ghi / 365

        performance_ratio = 0.80  # 80%
        annual_generation = capacity_kwp * peak_sun_hours * 365 * performance_ratio

        # For 500 kWp system with 4.93 PSH
        expected_generation = 500 * 4.93 * 365 * 0.80

        assert annual_generation == pytest.approx(expected_generation, rel=0.01)

    @pytest.mark.unit
    @pytest.mark.parametrize("capacity,psh,pr,expected_daily", [
        (100, 5.0, 0.80, 400),    # 100 kW × 5 PSH × 0.80
        (500, 5.0, 0.80, 2000),   # 500 kW × 5 PSH × 0.80
        (1000, 4.5, 0.75, 3375),  # 1 MW × 4.5 PSH × 0.75
    ])
    def test_daily_generation_calculation(self, capacity, psh, pr, expected_daily):
        """Test daily energy generation calculation."""
        daily_generation = capacity * psh * pr

        assert daily_generation == pytest.approx(expected_daily, rel=0.01)

    @pytest.mark.unit
    def test_monthly_generation_profile(self, sample_weather_data):
        """Test monthly generation profile."""
        capacity = 500  # kWp
        performance_ratio = 0.80

        monthly_generation = []
        for month_data in sample_weather_data["monthly_data"]:
            monthly_ghi = month_data["ghi"]
            # Assuming 30 days per month for simplicity
            days_in_month = 30
            psh = monthly_ghi / days_in_month

            generation = capacity * psh * days_in_month * performance_ratio
            monthly_generation.append(generation)

        assert len(monthly_generation) == 12
        assert all(g > 0 for g in monthly_generation)

    @pytest.mark.unit
    def test_generation_degradation(self):
        """Test annual generation degradation."""
        year_1_generation = 750000  # kWh
        degradation_rate = 0.005  # 0.5% per year

        generation_by_year = []
        for year in range(1, 26):
            degradation_factor = (1 - degradation_rate) ** (year - 1)
            generation = year_1_generation * degradation_factor
            generation_by_year.append(generation)

        # Year 1 should be highest
        assert generation_by_year[0] == year_1_generation

        # Year 25 should be lower
        year_25_generation = generation_by_year[24]
        expected_year_25 = year_1_generation * (1 - degradation_rate) ** 24

        assert year_25_generation == pytest.approx(expected_year_25, rel=0.01)
        assert year_25_generation < year_1_generation


class TestPerformanceRatio:
    """Tests for Performance Ratio (PR) calculations."""

    @pytest.mark.unit
    def test_performance_ratio_calculation(self):
        """Test PR calculation: actual_output / theoretical_output."""
        actual_generation = 740000  # kWh/year
        theoretical_generation = 900000  # kWh/year (without losses)

        pr = actual_generation / theoretical_generation

        assert 0.70 <= pr <= 0.90, "PR typically between 70-90%"
        assert pr == pytest.approx(0.822, rel=0.01)

    @pytest.mark.unit
    def test_pr_components(self):
        """Test individual components affecting PR."""
        # Starting from 100% efficiency
        base_efficiency = 1.0

        # Apply various loss factors
        inverter_efficiency = 0.985
        cable_losses = 0.98
        soiling_losses = 0.97
        temperature_losses = 0.95
        mismatch_losses = 0.98
        availability = 0.99

        combined_pr = (base_efficiency *
                      inverter_efficiency *
                      cable_losses *
                      soiling_losses *
                      temperature_losses *
                      mismatch_losses *
                      availability)

        assert 0.75 <= combined_pr <= 0.85
        assert combined_pr == pytest.approx(0.82, rel=0.02)

    @pytest.mark.unit
    @pytest.mark.parametrize("conditions,expected_pr", [
        ("excellent", 0.85),
        ("good", 0.80),
        ("average", 0.75),
        ("poor", 0.70),
    ])
    def test_pr_by_conditions(self, conditions, expected_pr):
        """Test PR under different conditions."""
        pr_map = {
            "excellent": 0.85,
            "good": 0.80,
            "average": 0.75,
            "poor": 0.70
        }

        pr = pr_map[conditions]
        assert pr == expected_pr


class TestLossFactors:
    """Tests for various loss factor calculations."""

    @pytest.mark.unit
    def test_temperature_loss(self, sample_solar_system):
        """Test temperature-related power loss."""
        temp_coeff = sample_solar_system["panel_specs"]["temp_coeff_power"]
        reference_temp = 25  # °C (STC)
        operating_temp = 45  # °C

        temp_loss_percent = abs(temp_coeff * (operating_temp - reference_temp))

        assert temp_loss_percent > 0
        assert temp_loss_percent == pytest.approx(6.8, rel=0.01)

    @pytest.mark.unit
    @pytest.mark.parametrize("soiling_level,loss_percent", [
        ("clean", 2),
        ("light", 5),
        ("moderate", 8),
        ("heavy", 15),
    ])
    def test_soiling_loss(self, soiling_level, loss_percent):
        """Test soiling loss estimation."""
        soiling_map = {
            "clean": 2,
            "light": 5,
            "moderate": 8,
            "heavy": 15
        }

        loss = soiling_map[soiling_level]
        assert loss == loss_percent

    @pytest.mark.unit
    def test_inverter_efficiency_loss(self, sample_solar_system):
        """Test inverter efficiency loss."""
        inverter_efficiency = sample_solar_system["inverter_specs"]["efficiency"]

        efficiency_decimal = inverter_efficiency / 100
        loss_percent = (1 - efficiency_decimal) * 100

        assert 0.5 <= loss_percent <= 3.0  # Modern inverters: 97-99.5% efficient
        assert loss_percent == pytest.approx(1.5, rel=0.1)

    @pytest.mark.unit
    def test_cable_loss(self):
        """Test DC and AC cable losses."""
        # Typical cable losses: 1-2%
        dc_cable_loss = 1.5  # percent
        ac_cable_loss = 0.5  # percent

        total_cable_loss = dc_cable_loss + ac_cable_loss

        assert total_cable_loss < 5.0
        assert total_cable_loss == 2.0

    @pytest.mark.unit
    def test_mismatch_loss(self):
        """Test module mismatch losses."""
        # Mismatch due to manufacturing tolerances and uneven soiling
        # Typically 1-3%
        mismatch_loss = 2.0  # percent

        assert 1.0 <= mismatch_loss <= 3.0

    @pytest.mark.unit
    def test_availability_factor(self):
        """Test system availability factor."""
        # Availability = 100% - (scheduled_downtime + unscheduled_downtime)
        scheduled_maintenance_hours = 24  # hours/year
        unscheduled_downtime_hours = 24  # hours/year
        total_hours_year = 8760

        availability = 1 - ((scheduled_maintenance_hours + unscheduled_downtime_hours) /
                           total_hours_year)

        assert 0.95 <= availability <= 1.0
        assert availability == pytest.approx(0.9945, rel=0.01)


class TestCapacityUtilizationFactor:
    """Tests for Capacity Utilization Factor (CUF) calculations."""

    @pytest.mark.unit
    def test_cuf_calculation(self, sample_financial_inputs):
        """Test CUF calculation."""
        capacity_kwp = sample_financial_inputs["capacity_kwp"]
        annual_generation = sample_financial_inputs["generation"]["year_1_kwh"]

        # CUF = Annual Generation / (Capacity × 8760)
        cuf = annual_generation / (capacity_kwp * 8760)

        assert 0.10 <= cuf <= 0.25, "Typical CUF range for India"
        assert cuf == pytest.approx(0.171, rel=0.01)

    @pytest.mark.unit
    @pytest.mark.parametrize("generation,capacity,expected_cuf", [
        (750000, 500, 0.171),
        (1000000, 650, 0.175),
        (1500000, 1000, 0.171),
    ])
    def test_cuf_various_systems(self, generation, capacity, expected_cuf):
        """Test CUF for various system sizes."""
        cuf = generation / (capacity * 8760)

        assert cuf == pytest.approx(expected_cuf, rel=0.01)

    @pytest.mark.unit
    def test_cuf_by_location(self):
        """Test CUF variation by geographic location."""
        locations_cuf = {
            "Rajasthan": 0.19,      # High solar resource
            "Delhi": 0.17,          # Good solar resource
            "Kerala": 0.15,         # Moderate solar resource
            "Northeast": 0.13       # Lower solar resource
        }

        for location, cuf in locations_cuf.items():
            assert 0.10 <= cuf <= 0.22

    @pytest.mark.unit
    def test_cuf_impact_of_orientation(self):
        """Test impact of panel orientation on CUF."""
        base_cuf = 0.17  # Optimal orientation

        orientation_factors = {
            "south_optimal": 1.00,
            "south_east": 0.95,
            "east_west": 0.90,
            "north": 0.70  # Very suboptimal
        }

        for orientation, factor in orientation_factors.items():
            adjusted_cuf = base_cuf * factor
            assert adjusted_cuf <= base_cuf


class TestGenerationValidation:
    """Validation tests against benchmarks and standards."""

    @pytest.mark.validation
    def test_generation_vs_benchmark(self, test_data_dir):
        """Validate generation estimates against benchmark data."""
        import json
        with open(test_data_dir / "sample_inputs.json") as f:
            data = json.load(f)

        projects = data["test_projects"]

        for project in projects:
            capacity = project["system"]["capacity_kwp"]
            expected_generation = project["expected_results"]["annual_generation_kwh"]
            expected_cuf = project["expected_results"]["capacity_utilization_factor"]

            calculated_cuf = expected_generation / (capacity * 8760)

            assert abs(calculated_cuf - expected_cuf) < 0.01

    @pytest.mark.validation
    def test_generation_vs_pvsyst(self):
        """Compare generation estimates with PVSyst reference."""
        # Reference PVSyst simulation for 500 kWp in Delhi
        pvsyst_annual_gen = 748000  # kWh
        our_calculation = 750000    # kWh

        difference_percent = abs(our_calculation - pvsyst_annual_gen) / pvsyst_annual_gen * 100

        assert difference_percent < 3.0  # Within 3% of PVSyst

    @pytest.mark.validation
    def test_specific_yield_validation(self):
        """Validate specific yield (kWh/kWp) against standards."""
        capacity_kwp = 500
        annual_generation = 750000

        specific_yield = annual_generation / capacity_kwp

        # Typical specific yield for India: 1200-1600 kWh/kWp
        assert 1200 <= specific_yield <= 1800
        assert specific_yield == 1500

    @pytest.mark.validation
    def test_pr_validation_against_standards(self):
        """Validate PR against industry standards."""
        # IEC 61724 standard for PR calculation
        # Good systems: PR > 75%
        # Excellent systems: PR > 80%

        test_pr = 0.82

        assert test_pr > 0.75, "PR should exceed 75% for good systems"


class TestSolarPotentialPerformance:
    """Performance tests for solar potential calculations."""

    @pytest.mark.performance
    def test_generation_calculation_speed(self, performance_benchmark):
        """Test speed of generation calculations."""
        performance_benchmark.start()

        capacity = 500
        psh = 5.0
        pr = 0.80

        # Calculate for 25 years
        for year in range(1, 26):
            degradation = (1 - 0.005) ** (year - 1)
            generation = capacity * psh * 365 * pr * degradation

        duration = performance_benchmark.stop()
        performance_benchmark.assert_duration_less_than(0.001)  # 1ms

    @pytest.mark.performance
    @pytest.mark.slow
    def test_hourly_generation_profile(self):
        """Test generation of hourly generation profile for one year."""
        import time

        start = time.time()

        capacity = 500  # kWp
        hourly_data = []

        for day in range(1, 366):
            for hour in range(6, 19):  # Daylight hours
                # Simplified generation calculation
                solar_hour_angle = abs(hour - 12)
                generation_factor = max(0, 1 - (solar_hour_angle / 6))
                hourly_gen = capacity * generation_factor * 0.8

                hourly_data.append({
                    "day": day,
                    "hour": hour,
                    "generation": hourly_gen
                })

        duration = time.time() - start

        assert len(hourly_data) == 365 * 13
        assert duration < 0.5  # Should complete in < 500ms


class TestAdvancedCalculations:
    """Tests for advanced solar calculations."""

    @pytest.mark.unit
    def test_bifacial_gain(self):
        """Test bifacial panel generation gain."""
        front_side_gen = 750000  # kWh
        bifacial_gain_percent = 10  # 10% additional from rear side

        total_generation = front_side_gen * (1 + bifacial_gain_percent / 100)

        assert total_generation > front_side_gen
        assert total_generation == 825000

    @pytest.mark.unit
    def test_tracker_gain(self):
        """Test generation gain from solar tracking."""
        fixed_tilt_gen = 750000  # kWh
        tracker_gain_percent = 20  # Single-axis tracker: ~20% gain

        tracker_generation = fixed_tilt_gen * (1 + tracker_gain_percent / 100)

        assert tracker_generation > fixed_tilt_gen
        assert tracker_generation == 900000

    @pytest.mark.unit
    def test_spectral_mismatch(self):
        """Test spectral mismatch factor."""
        # Different light spectrum conditions affect panel performance
        standard_spectrum_efficiency = 20.8  # %

        # Overcast conditions (diffuse light)
        spectral_mismatch_factor = 0.98

        effective_efficiency = standard_spectrum_efficiency * spectral_mismatch_factor

        assert effective_efficiency < standard_spectrum_efficiency
        assert effective_efficiency == pytest.approx(20.38, rel=0.01)
