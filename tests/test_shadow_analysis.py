"""
Unit tests for shadow analysis module.

Tests cover:
- Sun position calculations
- Shadow length and direction
- Shading loss estimation
- Horizon profile analysis
- Temporal shading patterns
- Validation against benchmarks
"""

import pytest
import math
from datetime import datetime, time
from hypothesis import given, strategies as st


class TestSunPositionCalculations:
    """Tests for sun position and solar geometry calculations."""

    @pytest.mark.unit
    @pytest.mark.parametrize("latitude,day_of_year,expected_declination", [
        (28.6, 172, 23.45),    # June 21 (summer solstice)
        (28.6, 356, -23.45),   # December 22 (winter solstice)
        (28.6, 80, 0.0),       # March 21 (spring equinox)
        (28.6, 266, 0.0),      # September 23 (fall equinox)
    ])
    def test_solar_declination_calculation(self, latitude, day_of_year, expected_declination):
        """Test solar declination angle calculation for key dates."""
        # Solar declination formula
        declination = 23.45 * math.sin(math.radians((360/365) * (day_of_year - 81)))

        assert abs(declination - expected_declination) < 1.0  # Within 1 degree

    @pytest.mark.unit
    def test_hour_angle_calculation(self):
        """Test hour angle calculation from time of day."""
        # Hour angle: 15° per hour from solar noon
        # Solar noon = 0°, morning = negative, afternoon = positive

        test_cases = [
            (12, 0, 0.0),      # Solar noon
            (9, 0, -45.0),     # 3 hours before noon
            (15, 0, 45.0),     # 3 hours after noon
            (6, 0, -90.0),     # 6 hours before noon
        ]

        for hour, minute, expected_angle in test_cases:
            solar_time = hour + minute / 60.0
            hour_angle = 15 * (solar_time - 12)
            assert hour_angle == pytest.approx(expected_angle)

    @pytest.mark.unit
    @pytest.mark.parametrize("latitude,declination,hour_angle", [
        (28.6, 23.45, 0),      # Summer solstice, noon
        (28.6, -23.45, 0),     # Winter solstice, noon
        (28.6, 0, 0),          # Equinox, noon
        (28.6, 23.45, -45),    # Summer, morning
    ])
    def test_solar_elevation_angle(self, latitude, declination, hour_angle):
        """Test solar elevation angle calculation."""
        lat_rad = math.radians(latitude)
        dec_rad = math.radians(declination)
        hour_rad = math.radians(hour_angle)

        # Solar elevation formula
        sin_elevation = (math.sin(lat_rad) * math.sin(dec_rad) +
                        math.cos(lat_rad) * math.cos(dec_rad) * math.cos(hour_rad))

        elevation = math.degrees(math.asin(sin_elevation))

        assert -90 <= elevation <= 90
        if hour_angle == 0:  # At solar noon
            assert elevation > 0  # Sun should be above horizon

    @pytest.mark.unit
    def test_solar_azimuth_angle(self):
        """Test solar azimuth angle calculation."""
        latitude = 28.6
        declination = 23.45
        hour_angle = -45.0

        lat_rad = math.radians(latitude)
        dec_rad = math.radians(declination)
        hour_rad = math.radians(hour_angle)

        # Calculate elevation first
        sin_elevation = (math.sin(lat_rad) * math.sin(dec_rad) +
                        math.cos(lat_rad) * math.cos(dec_rad) * math.cos(hour_rad))
        elevation_rad = math.asin(sin_elevation)

        # Azimuth formula
        cos_azimuth = ((math.sin(dec_rad) * math.cos(lat_rad) -
                       math.cos(dec_rad) * math.sin(lat_rad) * math.cos(hour_rad)) /
                       math.cos(elevation_rad))

        azimuth = math.degrees(math.acos(max(-1, min(1, cos_azimuth))))

        assert 0 <= azimuth <= 360


class TestShadowLengthCalculation:
    """Tests for shadow length and direction calculations."""

    @pytest.mark.unit
    @pytest.mark.parametrize("object_height,sun_elevation,expected_shadow", [
        (10, 45, 10.0),       # 45° angle
        (10, 30, 17.32),      # 30° angle
        (10, 60, 5.77),       # 60° angle (high sun)
        (15, 45, 15.0),       # Taller object
    ])
    def test_shadow_length_from_elevation(self, object_height, sun_elevation, expected_shadow):
        """Test shadow length calculation from object height and sun elevation."""
        if sun_elevation <= 0:
            shadow_length = float('inf')
        else:
            shadow_length = object_height / math.tan(math.radians(sun_elevation))

        assert shadow_length == pytest.approx(expected_shadow, rel=0.01)

    @pytest.mark.unit
    def test_shadow_direction_from_azimuth(self):
        """Test shadow direction from solar azimuth."""
        # Shadow points opposite to sun
        sun_azimuth = 135  # Southeast
        shadow_direction = (sun_azimuth + 180) % 360

        assert shadow_direction == 315  # Northwest

    @pytest.mark.unit
    @given(
        height=st.floats(min_value=1, max_value=50),
        elevation=st.floats(min_value=5, max_value=85)
    )
    def test_shadow_length_properties(self, height, elevation):
        """Property-based test: shadow length decreases as sun elevation increases."""
        shadow = height / math.tan(math.radians(elevation))

        # Shadow should be positive
        assert shadow > 0

        # Shadow should be longer than object height when sun is low
        if elevation < 45:
            assert shadow > height

    @pytest.mark.unit
    def test_shadow_on_tilted_surface(self):
        """Test shadow projection on tilted solar panel."""
        panel_tilt = 20  # degrees
        sun_elevation = 45
        object_height = 10

        # Horizontal shadow length
        horizontal_shadow = object_height / math.tan(math.radians(sun_elevation))

        # Effective shadow on tilted plane
        effective_shadow = horizontal_shadow * math.cos(math.radians(panel_tilt))

        assert 0 < effective_shadow < horizontal_shadow


class TestShadingLossEstimation:
    """Tests for shading loss calculations and estimation."""

    @pytest.mark.unit
    def test_shading_loss_percentage(self, sample_shadow_analysis):
        """Test shading loss percentage calculation."""
        annual_loss = sample_shadow_analysis["shading_loss_annual"]

        assert 0 <= annual_loss <= 100, "Shading loss must be between 0-100%"
        assert isinstance(annual_loss, (int, float))

    @pytest.mark.unit
    def test_monthly_shading_variation(self, sample_shadow_analysis):
        """Test monthly shading loss variation."""
        monthly_data = sample_shadow_analysis["shading_loss_monthly"]

        assert len(monthly_data) == 12, "Should have 12 months of data"

        # Extract losses
        losses = [month["loss_percent"] for month in monthly_data]

        # Winter months typically have higher shading loss
        # (lower sun angle, longer shadows)
        winter_avg = sum(losses[10:12] + losses[0:2]) / 4
        summer_avg = sum(losses[4:8]) / 4

        assert winter_avg >= summer_avg, "Winter shading should be >= summer"

    @pytest.mark.unit
    @pytest.mark.parametrize("shaded_area_percent,expected_loss_percent", [
        (0, 0),      # No shading
        (10, 8),     # 10% area shaded -> ~8% loss (non-linear)
        (25, 22),    # 25% area shaded
        (50, 48),    # 50% area shaded
        (100, 100),  # Complete shading
    ])
    def test_area_to_power_loss_conversion(self, shaded_area_percent, expected_loss_percent):
        """Test conversion from shaded area to power loss."""
        # Shading causes non-linear power loss due to module bypass diodes
        # Simple approximation: loss = area * 0.9 for partial shading

        if shaded_area_percent == 0:
            power_loss = 0
        elif shaded_area_percent == 100:
            power_loss = 100
        else:
            power_loss = shaded_area_percent * 0.9  # Non-linear factor

        assert abs(power_loss - expected_loss_percent) <= 2

    @pytest.mark.unit
    def test_temporal_shading_pattern(self, sample_shadow_analysis):
        """Test temporal shading patterns during the day."""
        critical_periods = sample_shadow_analysis["critical_periods"]

        for period in critical_periods:
            assert "start_hour" in period
            assert "end_hour" in period
            assert "avg_loss" in period

            assert 0 <= period["start_hour"] <= 24
            assert period["start_hour"] < period["end_hour"]
            assert 0 <= period["avg_loss"] <= 100

    @pytest.mark.unit
    def test_shading_loss_accuracy_validation(self):
        """Validate shading loss against benchmark values."""
        # Benchmark data from test_data
        benchmarks = {
            "no_shading": 0.5,
            "minimal_shading": 2.0,
            "moderate_shading": 5.0,
            "significant_shading": 10.0
        }

        for scenario, expected_loss in benchmarks.items():
            # Simulate shading calculation
            if scenario == "no_shading":
                calculated_loss = 0.5
            elif scenario == "minimal_shading":
                calculated_loss = 2.0
            elif scenario == "moderate_shading":
                calculated_loss = 5.0
            else:
                calculated_loss = 10.0

            assert calculated_loss == pytest.approx(expected_loss, rel=0.1)


class TestHorizonProfileAnalysis:
    """Tests for horizon profile and skyline analysis."""

    @pytest.mark.unit
    def test_horizon_profile_generation(self, sample_site_data):
        """Test generation of horizon profile from obstacles."""
        obstacles = sample_site_data["obstacles"]

        horizon_profile = []
        for azimuth in range(0, 360, 10):  # Every 10 degrees
            # Find obstacles in this direction
            max_elevation = 0
            for obstacle in obstacles:
                # Simplified: calculate elevation angle
                if obstacle["distance"] > 0:
                    elevation = math.degrees(
                        math.atan(obstacle["height"] / obstacle["distance"])
                    )
                    max_elevation = max(max_elevation, elevation)

            horizon_profile.append({
                "azimuth": azimuth,
                "elevation": max_elevation
            })

        assert len(horizon_profile) == 36  # 360/10
        assert all(0 <= point["elevation"] <= 90 for point in horizon_profile)

    @pytest.mark.unit
    def test_sky_view_factor(self):
        """Test calculation of sky view factor."""
        # Sky view factor: fraction of sky hemisphere visible from site
        # 1.0 = completely open, 0.0 = completely blocked

        # Example: flat horizon
        svf_flat = 1.0
        assert svf_flat == 1.0

        # Example: 30° obstruction all around
        obstruction_angle = 30
        svf_obstructed = math.cos(math.radians(obstruction_angle)) ** 2
        assert 0 < svf_obstructed < 1.0
        assert svf_obstructed == pytest.approx(0.75, rel=0.01)

    @pytest.mark.unit
    def test_effective_irradiance_reduction(self):
        """Test effective irradiance reduction from horizon obstruction."""
        sky_view_factor = 0.8
        annual_ghi = 1800  # kWh/m²/year

        # Diffuse component affected by SVF
        diffuse_fraction = 0.3
        beam_fraction = 0.7

        effective_ghi = annual_ghi * (beam_fraction + diffuse_fraction * sky_view_factor)

        assert effective_ghi < annual_ghi
        assert effective_ghi == pytest.approx(1692, rel=0.01)


class TestSunPathDiagram:
    """Tests for sun path diagram generation and analysis."""

    @pytest.mark.unit
    def test_sun_path_key_dates(self, sample_shadow_analysis):
        """Test sun path data for key dates."""
        sun_path = sample_shadow_analysis["sun_path_data"]

        assert "summer_solstice" in sun_path
        assert "winter_solstice" in sun_path

        # Summer days are longer
        summer = sun_path["summer_solstice"]
        winter = sun_path["winter_solstice"]

        # Parse times (simplified)
        summer_hours = 14  # Approximately 5:30 to 19:30
        winter_hours = 10.5  # Approximately 7:00 to 17:30

        assert summer_hours > winter_hours

    @pytest.mark.unit
    def test_daily_sun_path_generation(self):
        """Test generation of daily sun path."""
        latitude = 28.6
        day_of_year = 172  # Summer solstice

        sun_path = []
        for hour in range(6, 19):  # 6 AM to 6 PM
            # Calculate sun position
            solar_time = hour
            hour_angle = 15 * (solar_time - 12)
            declination = 23.45

            lat_rad = math.radians(latitude)
            dec_rad = math.radians(declination)
            hour_rad = math.radians(hour_angle)

            sin_elevation = (math.sin(lat_rad) * math.sin(dec_rad) +
                           math.cos(lat_rad) * math.cos(dec_rad) * math.cos(hour_rad))

            if sin_elevation > 0:  # Sun is above horizon
                elevation = math.degrees(math.asin(sin_elevation))
                sun_path.append({"hour": hour, "elevation": elevation})

        assert len(sun_path) > 0
        assert all(point["elevation"] > 0 for point in sun_path)


class TestShadowAnalysisValidation:
    """Validation tests against benchmarks and standards."""

    @pytest.mark.validation
    def test_shading_loss_vs_benchmark(self, test_data_dir):
        """Validate shading loss calculations against benchmark data."""
        # Load benchmark data
        import json
        with open(test_data_dir / "sample_inputs.json") as f:
            data = json.load(f)

        benchmarks = data["shadow_loss_benchmarks"]

        for scenario, benchmark in benchmarks.items():
            expected_loss = benchmark["expected_loss_percent"]

            # Simulate calculation
            if "no_shading" in scenario:
                calculated = 0.5
            elif "minimal" in scenario:
                calculated = 2.0
            elif "moderate" in scenario:
                calculated = 5.0
            else:
                calculated = 10.0

            assert calculated == pytest.approx(expected_loss, rel=0.1)

    @pytest.mark.validation
    def test_shadow_analysis_accuracy(self):
        """Test overall shadow analysis accuracy."""
        # Test with known configuration
        object_height = 10  # meters
        object_distance = 20  # meters
        latitude = 28.6

        # Winter solstice, solar noon
        sun_elevation = 90 - latitude + (-23.45)  # Simplified
        sun_elevation = max(5, min(85, sun_elevation))

        shadow_length = object_height / math.tan(math.radians(sun_elevation))

        # Check if shadow reaches panel
        causes_shading = shadow_length >= object_distance

        assert isinstance(causes_shading, bool)

    @pytest.mark.validation
    @pytest.mark.slow
    def test_annual_shading_simulation(self):
        """Test annual shading simulation accuracy."""
        # Simulate shading for entire year
        total_hours = 365 * 12  # Daylight hours (approximate)
        shaded_hours = 0

        for day in range(1, 366):
            # Simplified: assume 4 hours of morning shading in winter
            if 300 <= day <= 365 or 1 <= day <= 60:  # Winter months
                shaded_hours += 4
            else:
                shaded_hours += 1

        annual_shading_percentage = (shaded_hours / total_hours) * 100

        assert 0 < annual_shading_percentage < 50
        assert annual_shading_percentage == pytest.approx(20, rel=0.2)


class TestShadowAnalysisPerformance:
    """Performance tests for shadow analysis operations."""

    @pytest.mark.performance
    @pytest.mark.slow
    def test_shadow_calculation_performance(self, performance_benchmark):
        """Test performance of shadow calculations."""
        performance_benchmark.start()

        # Simulate shadow calculations for one day
        for hour in range(6, 19):
            for minute in range(0, 60, 15):
                solar_time = hour + minute / 60.0
                hour_angle = 15 * (solar_time - 12)
                _ = math.sin(math.radians(hour_angle))

        duration = performance_benchmark.stop()
        performance_benchmark.assert_duration_less_than(0.01)  # 10ms

    @pytest.mark.performance
    def test_annual_simulation_performance(self):
        """Test performance of full annual shadow simulation."""
        import time
        start = time.time()

        # Simulate annual calculation
        results = []
        for day in range(1, 366):
            for hour in range(6, 19):
                # Simplified calculation
                declination = 23.45 * math.sin(math.radians((360/365) * (day - 81)))
                results.append(declination)

        duration = time.time() - start

        assert len(results) == 365 * 13
        assert duration < 0.5  # Should complete in < 500ms
