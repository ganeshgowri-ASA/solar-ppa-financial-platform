"""
Comprehensive Tests for Shadow Analysis System

Tests all components of the shadow analysis system including:
- Sun path calculations
- Shadow polygon generation
- Shading coefficient calculations
- PyBDShadow integration
- Visualization components
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import geopandas as gpd
from shapely.geometry import Polygon, box
import sys
from pathlib import Path

# Add modules to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.shadow_analysis import (
    SunPathCalculator,
    ShadowPolygonCalculator,
    ShadingCoefficientCalculator,
    PyBDShadowIntegration,
    ShadowVisualization
)


class TestSunPathCalculator:
    """Tests for SunPathCalculator class."""

    def setup_method(self):
        """Setup test fixtures."""
        # New Delhi, India coordinates
        self.latitude = 28.6139
        self.longitude = 77.2090
        self.altitude = 216
        self.calculator = SunPathCalculator(self.latitude, self.longitude, self.altitude)

    def test_initialization(self):
        """Test calculator initialization."""
        assert self.calculator.latitude == self.latitude
        assert self.calculator.longitude == self.longitude
        assert self.calculator.altitude == self.altitude

    def test_calculate_sun_position(self):
        """Test sun position calculation for a specific time."""
        timestamp = datetime(2024, 6, 21, 12, 0)  # Summer solstice noon
        position = self.calculator.calculate_sun_position(timestamp)

        assert 'azimuth' in position
        assert 'elevation' in position
        assert 'zenith' in position
        assert 0 <= position['azimuth'] <= 360
        assert -90 <= position['elevation'] <= 90
        assert 0 <= position['zenith'] <= 180

    def test_calculate_sun_position_cache(self):
        """Test that caching works correctly."""
        timestamp = datetime(2024, 6, 21, 12, 0)

        # First call
        position1 = self.calculator.calculate_sun_position(timestamp)

        # Second call (should be cached)
        position2 = self.calculator.calculate_sun_position(timestamp)

        assert position1 == position2
        assert len(self.calculator._cache) > 0

    def test_calculate_sun_path_daily(self):
        """Test daily sun path calculation."""
        date = datetime(2024, 6, 21)
        sun_path = self.calculator.calculate_sun_path_daily(date, freq='1H')

        assert isinstance(sun_path, pd.DataFrame)
        assert 'timestamp' in sun_path.columns
        assert 'azimuth' in sun_path.columns
        assert 'elevation' in sun_path.columns
        assert len(sun_path) > 0
        assert all(sun_path['elevation'] > 0)  # Only daylight hours

    def test_calculate_sun_path_seasonal(self):
        """Test seasonal sun path calculation."""
        year = 2024
        months = [3, 6, 9, 12]  # Quarterly
        sun_paths = self.calculator.calculate_sun_path_seasonal(year, months=months)

        assert isinstance(sun_paths, dict)
        assert len(sun_paths) == 4
        for month_name, df in sun_paths.items():
            assert isinstance(df, pd.DataFrame)
            assert len(df) > 0

    def test_find_sunrise_sunset(self):
        """Test sunrise and sunset calculation."""
        date = datetime(2024, 6, 21)
        sunrise_sunset = self.calculator.find_sunrise_sunset(date)

        assert 'sunrise' in sunrise_sunset
        assert 'sunset' in sunrise_sunset
        assert sunrise_sunset['sunrise'] is not None
        assert sunrise_sunset['sunset'] is not None
        assert sunrise_sunset['sunrise'] < sunrise_sunset['sunset']

    def test_find_worst_case_shadow_hours(self):
        """Test worst-case shadow hour identification."""
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2024, 1, 7)
        worst_cases = self.calculator.find_worst_case_shadow_hours(
            (start_date, end_date),
            top_n=5
        )

        assert isinstance(worst_cases, list)
        assert len(worst_cases) == 5
        for case in worst_cases:
            assert 'timestamp' in case
            assert 'elevation' in case
            assert 'azimuth' in case

    def test_clear_cache(self):
        """Test cache clearing."""
        timestamp = datetime(2024, 6, 21, 12, 0)
        self.calculator.calculate_sun_position(timestamp)
        assert len(self.calculator._cache) > 0

        self.calculator.clear_cache()
        assert len(self.calculator._cache) == 0


class TestShadowPolygonCalculator:
    """Tests for ShadowPolygonCalculator class."""

    def setup_method(self):
        """Setup test fixtures."""
        self.calculator = ShadowPolygonCalculator(crs='EPSG:4326')

        # Create sample building
        self.building = box(0, 0, 10, 10)
        self.building_height = 15.0

        # Create sample buildings GeoDataFrame
        self.buildings_gdf = gpd.GeoDataFrame(
            {'height': [15.0, 20.0, 10.0]},
            geometry=[
                box(0, 0, 10, 10),
                box(20, 0, 30, 10),
                box(40, 0, 50, 10)
            ],
            crs='EPSG:4326'
        )

        # Create PV area
        self.pv_area = box(50, -10, 90, 20)

    def test_calculate_shadow_length(self):
        """Test shadow length calculation."""
        height = 15.0
        elevation = 45.0  # 45 degrees

        shadow_length = self.calculator.calculate_shadow_length(height, elevation)

        expected_length = height / np.tan(np.radians(elevation))
        assert np.isclose(shadow_length, expected_length)

    def test_calculate_shadow_length_low_sun(self):
        """Test shadow length with low sun elevation."""
        height = 15.0
        elevation = 5.0  # Low sun

        shadow_length = self.calculator.calculate_shadow_length(height, elevation)

        assert shadow_length > height  # Shadow should be longer than building

    def test_calculate_shadow_direction(self):
        """Test shadow direction calculation."""
        sun_azimuth = 90.0  # East
        shadow_direction = self.calculator.calculate_shadow_direction(sun_azimuth)

        assert shadow_direction == 270.0  # West (opposite)

    def test_translate_polygon(self):
        """Test polygon translation."""
        polygon = box(0, 0, 10, 10)
        distance = 20.0
        direction = 90.0  # East

        translated = self.calculator.translate_polygon(polygon, distance, direction)

        assert translated.bounds[0] > polygon.bounds[0]  # Moved east

    def test_create_shadow_polygon(self):
        """Test shadow polygon creation."""
        shadow_poly = self.calculator.create_shadow_polygon(
            self.building,
            self.building_height,
            sun_azimuth_deg=180.0,  # South
            sun_elevation_deg=45.0
        )

        assert shadow_poly is not None
        assert isinstance(shadow_poly, Polygon)
        assert shadow_poly.area > self.building.area

    def test_create_shadow_polygon_sun_below_horizon(self):
        """Test shadow polygon when sun is below horizon."""
        shadow_poly = self.calculator.create_shadow_polygon(
            self.building,
            self.building_height,
            sun_azimuth_deg=180.0,
            sun_elevation_deg=-10.0  # Below horizon
        )

        assert shadow_poly is None

    def test_create_shadow_polygons_batch(self):
        """Test batch shadow polygon creation."""
        shadow_gdf = self.calculator.create_shadow_polygons_batch(
            self.buildings_gdf,
            sun_azimuth_deg=180.0,
            sun_elevation_deg=45.0
        )

        assert isinstance(shadow_gdf, gpd.GeoDataFrame)
        assert len(shadow_gdf) == len(self.buildings_gdf)

    def test_calculate_shadow_intersection(self):
        """Test shadow intersection calculation."""
        # Create shadows
        shadow_gdf = self.calculator.create_shadow_polygons_batch(
            self.buildings_gdf,
            sun_azimuth_deg=270.0,  # West (shadows to east)
            sun_elevation_deg=30.0
        )

        # Calculate intersection
        intersection = self.calculator.calculate_shadow_intersection(
            shadow_gdf,
            self.pv_area
        )

        assert 'total_pv_area' in intersection
        assert 'shaded_area' in intersection
        assert 'shaded_percentage' in intersection
        assert 'shadow_free_percentage' in intersection
        assert 0 <= intersection['shaded_percentage'] <= 100

    def test_analyze_hourly_shadows(self):
        """Test hourly shadow analysis."""
        # Create sample sun path data
        timestamps = [datetime(2024, 6, 21, h, 0) for h in range(6, 18)]
        sun_path_df = pd.DataFrame({
            'timestamp': timestamps,
            'azimuth': [90 + h * 15 for h in range(len(timestamps))],
            'elevation': [10 + h * 5 for h in range(len(timestamps))]
        })

        hourly_results = self.calculator.analyze_hourly_shadows(
            self.buildings_gdf,
            self.pv_area,
            sun_path_df
        )

        assert isinstance(hourly_results, pd.DataFrame)
        assert len(hourly_results) == len(sun_path_df)
        assert 'shaded_percentage' in hourly_results.columns

    def test_calculate_time_weighted_shadow_percentage(self):
        """Test time-weighted shadow percentage calculation."""
        # Create sample hourly analysis
        hourly_analysis = pd.DataFrame({
            'timestamp': pd.date_range('2024-01-01 06:00', periods=12, freq='1H'),
            'shaded_percentage': np.random.uniform(0, 30, 12),
            'shadow_free_percentage': 100 - np.random.uniform(0, 30, 12)
        })

        stats = self.calculator.calculate_time_weighted_shadow_percentage(hourly_analysis)

        assert 'avg_shaded_percentage' in stats
        assert 'max_shaded_percentage' in stats
        assert 'min_shaded_percentage' in stats
        assert 0 <= stats['avg_shaded_percentage'] <= 100


class TestShadingCoefficientCalculator:
    """Tests for ShadingCoefficientCalculator class."""

    def setup_method(self):
        """Setup test fixtures."""
        self.calculator = ShadingCoefficientCalculator()

    def test_calculate_shading_factor(self):
        """Test shading factor calculation."""
        shaded_pct = 20.0
        factor = self.calculator.calculate_shading_factor(shaded_pct)

        assert factor == 0.8  # 1 - 0.2
        assert 0 <= factor <= 1

    def test_calculate_shading_factor_fully_shaded(self):
        """Test shading factor when fully shaded."""
        factor = self.calculator.calculate_shading_factor(100.0)
        assert factor == 0.0

    def test_calculate_shading_factor_no_shade(self):
        """Test shading factor with no shading."""
        factor = self.calculator.calculate_shading_factor(0.0)
        assert factor == 1.0

    def test_calculate_shading_loss_percentage(self):
        """Test shading loss percentage calculation."""
        shaded_pct = 25.0
        loss = self.calculator.calculate_shading_loss_percentage(shaded_pct)

        assert loss == 25.0

    def test_calculate_time_weighted_shading_coefficient(self):
        """Test time-weighted shading coefficient calculation."""
        # Create sample data
        hourly_df = pd.DataFrame({
            'timestamp': pd.date_range('2024-01-01 06:00', periods=12, freq='1H'),
            'shaded_percentage': [10, 15, 20, 25, 20, 15, 10, 12, 18, 22, 16, 14]
        })

        result = self.calculator.calculate_time_weighted_shading_coefficient(hourly_df)

        assert 'weighted_shading_coefficient' in result
        assert 'unweighted_shading_coefficient' in result
        assert 0 <= result['weighted_shading_coefficient'] <= 1

    def test_calculate_time_weighted_with_irradiance(self):
        """Test time-weighted coefficient with irradiance weighting."""
        hourly_df = pd.DataFrame({
            'timestamp': pd.date_range('2024-01-01 06:00', periods=12, freq='1H'),
            'shaded_percentage': [10, 15, 20, 25, 20, 15, 10, 12, 18, 22, 16, 14]
        })

        irradiance = pd.Series([100, 300, 500, 700, 800, 850, 800, 700, 500, 300, 200, 100])

        result = self.calculator.calculate_time_weighted_shading_coefficient(
            hourly_df,
            irradiance
        )

        assert result['weighted_shading_coefficient'] != result['unweighted_shading_coefficient']

    def test_calculate_generation_loss_from_shading(self):
        """Test generation loss calculation."""
        expected_gen = 100000.0  # kWh
        shading_coeff = 0.85  # 15% shading loss

        result = self.calculator.calculate_generation_loss_from_shading(
            expected_gen,
            shading_coeff
        )

        assert 'generation_after_shading_kwh' in result
        assert result['generation_after_shading_kwh'] == expected_gen * shading_coeff
        assert result['shading_loss_percentage'] == 15.0

    def test_generate_shading_report_iec61724(self):
        """Test IEC 61724 report generation."""
        hourly_df = pd.DataFrame({
            'timestamp': pd.date_range('2024-01-01 06:00', periods=12, freq='1H'),
            'shaded_percentage': [10, 15, 20, 25, 20, 15, 10, 12, 18, 22, 16, 14]
        })

        report = self.calculator.generate_shading_report_iec61724(
            hourly_df,
            system_capacity_kw=100.0,
            expected_generation_kwh=150000.0
        )

        assert report['standard'] == 'IEC 61724'
        assert 'shading_coefficients' in report
        assert 'generation_impact' in report
        assert 'statistics' in report


class TestPyBDShadowIntegration:
    """Tests for PyBDShadowIntegration class."""

    def setup_method(self):
        """Setup test fixtures."""
        self.integration = PyBDShadowIntegration(
            latitude=28.6139,
            longitude=77.2090,
            timezone='Asia/Kolkata'
        )

        self.buildings_gdf = gpd.GeoDataFrame(
            {'height': [15.0, 20.0]},
            geometry=[box(0, 0, 10, 10), box(20, 0, 30, 10)],
            crs='EPSG:4326'
        )

    def test_initialization(self):
        """Test integration initialization."""
        assert self.integration.latitude == 28.6139
        assert self.integration.longitude == 77.2090

    def test_prepare_buildings_for_pybdshadow(self):
        """Test building data preparation."""
        prepared = self.integration.prepare_buildings_for_pybdshadow(
            self.buildings_gdf
        )

        assert 'height' in prepared.columns
        assert 'building_id' in prepared.columns
        assert len(prepared) == len(self.buildings_gdf)

    def test_calculate_3d_shadow_fallback(self):
        """Test 3D shadow calculation (fallback mode)."""
        timestamp = datetime(2024, 6, 21, 12, 0)

        shadow_gdf = self.integration.calculate_3d_shadow(
            self.buildings_gdf,
            timestamp
        )

        assert isinstance(shadow_gdf, gpd.GeoDataFrame)

    def test_is_pybdshadow_available(self):
        """Test pybdshadow availability check."""
        available = self.integration.is_pybdshadow_available()
        assert isinstance(available, bool)


class TestShadowVisualization:
    """Tests for ShadowVisualization class."""

    def setup_method(self):
        """Setup test fixtures."""
        self.viz = ShadowVisualization()

        self.buildings_gdf = gpd.GeoDataFrame(
            {'height': [15.0]},
            geometry=[box(0, 0, 10, 10)],
            crs='EPSG:4326'
        )

        self.sun_path_df = pd.DataFrame({
            'timestamp': pd.date_range('2024-06-21 06:00', periods=12, freq='1H'),
            'azimuth': np.linspace(60, 300, 12),
            'elevation': np.linspace(10, 60, 12)
        })

    def test_initialization(self):
        """Test visualization initialization."""
        assert self.viz.theme == 'plotly_white'

    def test_plot_sun_path_3d(self):
        """Test 3D sun path plotting."""
        fig = self.viz.plot_sun_path_3d(self.sun_path_df)

        assert fig is not None
        assert len(fig.data) > 0

    def test_plot_sun_path_polar(self):
        """Test polar sun path plotting."""
        seasonal_data = {'Summer': self.sun_path_df}
        fig = self.viz.plot_sun_path_polar(seasonal_data)

        assert fig is not None
        assert len(fig.data) > 0

    def test_plot_hourly_shadow_analysis(self):
        """Test hourly shadow analysis plotting."""
        hourly_df = pd.DataFrame({
            'timestamp': pd.date_range('2024-06-21 06:00', periods=12, freq='1H'),
            'shaded_percentage': np.random.uniform(0, 30, 12),
            'shadow_free_percentage': 100 - np.random.uniform(0, 30, 12)
        })

        fig = self.viz.plot_hourly_shadow_analysis(hourly_df)

        assert fig is not None
        assert len(fig.data) >= 2  # At least two traces

    def test_plot_generation_impact(self):
        """Test generation impact plotting."""
        generation_data = {
            'expected_generation_kwh': 100000,
            'generation_after_shading_kwh': 85000,
            'generation_after_all_losses_kwh': 80000
        }

        fig = self.viz.plot_generation_impact(generation_data)

        assert fig is not None
        assert len(fig.data) > 0


class TestIntegration:
    """Integration tests for complete workflow."""

    def test_complete_shadow_analysis_workflow(self):
        """Test complete shadow analysis workflow."""
        # Setup
        latitude = 28.6139
        longitude = 77.2090

        buildings_gdf = gpd.GeoDataFrame(
            {'height': [15.0, 20.0]},
            geometry=[box(0, 0, 10, 10), box(20, 0, 30, 10)],
            crs='EPSG:4326'
        )

        pv_area = box(50, -10, 90, 20)

        # Step 1: Calculate sun path
        sun_calc = SunPathCalculator(latitude, longitude)
        date = datetime(2024, 6, 21)
        sun_path_df = sun_calc.calculate_sun_path_daily(date, freq='1H')

        assert len(sun_path_df) > 0

        # Step 2: Calculate shadows
        shadow_calc = ShadowPolygonCalculator()
        hourly_results = shadow_calc.analyze_hourly_shadows(
            buildings_gdf,
            pv_area,
            sun_path_df
        )

        assert len(hourly_results) > 0

        # Step 3: Calculate shading coefficient
        shading_calc = ShadingCoefficientCalculator()
        metrics = shading_calc.calculate_time_weighted_shading_coefficient(hourly_results)

        assert 'weighted_shading_coefficient' in metrics

        # Step 4: Calculate generation impact
        gen_impact = shading_calc.calculate_generation_loss_from_shading(
            expected_generation_kwh=100000.0,
            shading_coefficient=metrics['weighted_shading_coefficient']
        )

        assert 'shading_loss_kwh' in gen_impact

        # Step 5: Generate report
        report = shading_calc.generate_shading_report_iec61724(
            hourly_results,
            system_capacity_kw=100.0,
            expected_generation_kwh=100000.0
        )

        assert report['standard'] == 'IEC 61724'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
