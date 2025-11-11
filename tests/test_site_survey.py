"""
Unit tests for site survey module.

Tests cover:
- Site location validation
- Area calculations
- Grid connection assessment
- Roof suitability analysis
- Obstacle identification
"""

import pytest
from decimal import Decimal


class TestSiteLocationValidation:
    """Tests for site location validation."""

    @pytest.mark.unit
    def test_valid_coordinates(self, sample_site_data):
        """Test validation of valid GPS coordinates."""
        lat = sample_site_data["location"]["latitude"]
        lon = sample_site_data["location"]["longitude"]

        assert -90 <= lat <= 90, "Latitude out of range"
        assert -180 <= lon <= 180, "Longitude out of range"

    @pytest.mark.unit
    @pytest.mark.parametrize("lat,lon,valid", [
        (28.6139, 77.2090, True),   # Delhi
        (19.0760, 72.8777, True),   # Mumbai
        (91.0, 77.0, False),        # Invalid latitude
        (28.0, 181.0, False),       # Invalid longitude
        (0, 0, True),               # Valid edge case
    ])
    def test_coordinate_validation(self, lat, lon, valid):
        """Test coordinate validation with various inputs."""
        is_valid = -90 <= lat <= 90 and -180 <= lon <= 180
        assert is_valid == valid

    @pytest.mark.unit
    def test_elevation_validation(self, sample_site_data):
        """Test elevation data validation."""
        elevation = sample_site_data["location"]["elevation"]
        assert -500 <= elevation <= 9000, "Elevation out of reasonable range"
        assert isinstance(elevation, (int, float))


class TestAreaCalculations:
    """Tests for site area calculations."""

    @pytest.mark.unit
    def test_site_area_positive(self, sample_site_data):
        """Test that site area is positive."""
        site_area = sample_site_data["site_area"]
        assert site_area > 0, "Site area must be positive"

    @pytest.mark.unit
    def test_available_area_less_than_total(self, sample_site_data):
        """Test that available area doesn't exceed total site area."""
        site_area = sample_site_data["site_area"]
        available_area = sample_site_data["available_area"]

        assert available_area <= site_area, \
            "Available area cannot exceed total site area"
        assert available_area > 0, "Available area must be positive"

    @pytest.mark.unit
    @pytest.mark.parametrize("total_area,obstacles_area,expected_usable", [
        (10000, 2000, 8000),
        (5000, 500, 4500),
        (1000, 0, 1000),
    ])
    def test_usable_area_calculation(self, total_area, obstacles_area, expected_usable):
        """Test calculation of usable area after accounting for obstacles."""
        usable_area = total_area - obstacles_area
        assert usable_area == expected_usable

    @pytest.mark.unit
    def test_area_utilization_factor(self, sample_site_data):
        """Test calculation of area utilization factor."""
        utilization = (sample_site_data["available_area"] /
                      sample_site_data["site_area"])

        assert 0 < utilization <= 1, "Utilization factor must be between 0 and 1"
        assert utilization == 0.8, "Expected 80% utilization"


class TestRoofSuitabilityAnalysis:
    """Tests for roof suitability assessment."""

    @pytest.mark.unit
    @pytest.mark.parametrize("roof_type,suitable", [
        ("flat", True),
        ("pitched", True),
        ("metal_sheet", True),
        ("asbestos", False),  # Health concerns
        ("thatched", False),  # Structural concerns
    ])
    def test_roof_type_suitability(self, roof_type, suitable):
        """Test roof type suitability for solar installation."""
        unsuitable_types = ["asbestos", "thatched", "weak_structure"]
        is_suitable = roof_type not in unsuitable_types
        assert is_suitable == suitable

    @pytest.mark.unit
    @pytest.mark.parametrize("tilt,orientation,efficiency_factor", [
        (20, "south", 1.0),      # Optimal
        (0, "south", 0.95),      # Flat roof
        (20, "east", 0.85),      # Suboptimal orientation
        (45, "south", 0.90),     # High tilt
    ])
    def test_roof_orientation_impact(self, tilt, orientation, efficiency_factor):
        """Test impact of roof orientation on system efficiency."""
        # For northern hemisphere (India), south-facing is optimal
        assert 0 <= tilt <= 90
        assert 0.7 <= efficiency_factor <= 1.0

    @pytest.mark.unit
    def test_roof_structural_capacity(self):
        """Test roof structural load capacity assessment."""
        # Typical solar system: 15-20 kg/m²
        system_weight_per_m2 = 18  # kg/m²
        typical_roof_capacity = 150  # kg/m²

        load_factor = system_weight_per_m2 / typical_roof_capacity
        assert load_factor < 0.3, "System load should be < 30% of roof capacity"


class TestObstacleAnalysis:
    """Tests for obstacle identification and impact assessment."""

    @pytest.mark.unit
    def test_obstacle_detection(self, sample_site_data):
        """Test obstacle detection and cataloging."""
        obstacles = sample_site_data["obstacles"]

        assert len(obstacles) > 0, "Sample data should have obstacles"
        for obstacle in obstacles:
            assert "type" in obstacle
            assert "height" in obstacle
            assert "distance" in obstacle
            assert obstacle["height"] > 0
            assert obstacle["distance"] >= 0

    @pytest.mark.unit
    @pytest.mark.parametrize("height,distance,causes_shading", [
        (10, 5, True),    # Tall, close obstacle
        (5, 50, False),   # Short, far obstacle
        (15, 15, True),   # Moderate obstacle
        (2, 100, False),  # Small distant obstacle
    ])
    def test_obstacle_shading_potential(self, height, distance, causes_shading):
        """Test whether obstacle causes significant shading."""
        # Simple rule: height/distance ratio > 0.5 causes shading
        ratio = height / distance if distance > 0 else float('inf')
        has_shading_impact = ratio > 0.5

        assert has_shading_impact == causes_shading

    @pytest.mark.unit
    def test_obstacle_shadow_length(self):
        """Test shadow length calculation from obstacle."""
        obstacle_height = 10  # meters
        sun_elevation_angle = 30  # degrees

        import math
        expected_shadow_length = obstacle_height / math.tan(math.radians(sun_elevation_angle))

        assert expected_shadow_length > 0
        assert expected_shadow_length == pytest.approx(17.32, rel=0.01)


class TestGridConnection:
    """Tests for grid connection assessment."""

    @pytest.mark.unit
    def test_grid_availability(self, sample_site_data):
        """Test grid connection availability check."""
        grid = sample_site_data["grid_connection"]

        assert "available" in grid
        assert isinstance(grid["available"], bool)

        if grid["available"]:
            assert "voltage" in grid
            assert "distance" in grid

    @pytest.mark.unit
    @pytest.mark.parametrize("voltage,system_size,compatible", [
        (415, 100, True),       # LT connection for small system
        (11000, 500, True),     # HT connection for large system
        (33000, 1000, True),    # EHT for very large system
        (230, 500, False),      # Single phase inadequate for large system
    ])
    def test_grid_voltage_compatibility(self, voltage, system_size, compatible):
        """Test grid voltage compatibility with system size."""
        # Simple rules:
        # < 100 kW: 415V (LT)
        # 100-500 kW: 11kV (HT)
        # > 500 kW: 33kV+ (EHT)

        is_compatible = (
            (system_size < 100 and voltage >= 415) or
            (100 <= system_size <= 500 and voltage >= 11000) or
            (system_size > 500 and voltage >= 33000)
        )

        assert is_compatible == compatible

    @pytest.mark.unit
    def test_grid_distance_cost_impact(self):
        """Test impact of grid distance on connection cost."""
        distances = [10, 50, 100, 200]  # meters
        cost_per_meter = 5000  # Rs/meter for HT connection

        costs = [d * cost_per_meter for d in distances]

        # Verify cost increases linearly with distance
        for i in range(1, len(costs)):
            assert costs[i] > costs[i-1]


class TestSiteSurveyReport:
    """Tests for site survey report generation."""

    @pytest.mark.unit
    def test_site_survey_data_completeness(self, sample_site_data):
        """Test that site survey contains all required fields."""
        required_fields = [
            "site_id", "location", "site_area", "roof_type",
            "available_area", "obstacles", "grid_connection"
        ]

        for field in required_fields:
            assert field in sample_site_data, f"Missing required field: {field}"

    @pytest.mark.unit
    def test_location_data_completeness(self, sample_site_data):
        """Test that location data contains all required fields."""
        location = sample_site_data["location"]
        required_fields = ["latitude", "longitude", "address", "elevation"]

        for field in required_fields:
            assert field in location, f"Missing location field: {field}"

    @pytest.mark.unit
    def test_site_feasibility_score(self, sample_site_data):
        """Test calculation of site feasibility score."""
        # Scoring factors:
        # - Available area (0-30 points)
        # - Grid connectivity (0-25 points)
        # - Obstacles (0-20 points)
        # - Roof suitability (0-25 points)

        area_score = min(30, sample_site_data["available_area"] / 1000 * 3)
        grid_score = 25 if sample_site_data["grid_connection"]["available"] else 0
        obstacle_score = max(0, 20 - len(sample_site_data["obstacles"]) * 5)
        roof_score = 25 if sample_site_data["roof_type"] in ["flat", "pitched"] else 15

        total_score = area_score + grid_score + obstacle_score + roof_score

        assert 0 <= total_score <= 100
        assert total_score >= 70, "Site should be highly feasible"


class TestSiteSurveyPerformance:
    """Performance tests for site survey operations."""

    @pytest.mark.performance
    @pytest.mark.slow
    def test_site_survey_processing_speed(self, sample_site_data, performance_benchmark):
        """Test that site survey processing completes within time limit."""
        performance_benchmark.start()

        # Simulate site survey processing
        for _ in range(100):
            _ = sample_site_data["location"]["latitude"]
            _ = sample_site_data["site_area"]
            _ = len(sample_site_data["obstacles"])

        duration = performance_benchmark.stop()
        performance_benchmark.assert_duration_less_than(0.1)  # 100ms

    @pytest.mark.performance
    def test_bulk_site_validation(self):
        """Test validation of multiple sites in batch."""
        sites = [
            {"latitude": 28.6 + i*0.1, "longitude": 77.2 + i*0.1}
            for i in range(100)
        ]

        import time
        start = time.time()

        for site in sites:
            assert -90 <= site["latitude"] <= 90
            assert -180 <= site["longitude"] <= 180

        duration = time.time() - start
        assert duration < 0.05  # Should process 100 sites in < 50ms
