"""
Test suite for Site Survey module.

Tests for location selection, boundary tools, and area calculations.
"""

import pytest
from shapely.geometry import Polygon

from modules.site_survey import AreaCalculator, BoundaryTools, LocationSelector


class TestLocationSelector:
    """Tests for LocationSelector class."""

    def test_initialization_without_api_key(self):
        """Test initialization without API key."""
        selector = LocationSelector(api_key=None)
        assert selector.api_key is None or selector.api_key == "YOUR_GOOGLE_MAPS_API_KEY_HERE"

    def test_coordinate_validation_valid(self):
        """Test validation of valid coordinates."""
        selector = LocationSelector()
        is_valid, error = selector.validate_location(28.6139, 77.2090)  # New Delhi
        assert is_valid is True
        assert error is None

    def test_coordinate_validation_invalid_latitude(self):
        """Test validation of invalid latitude."""
        selector = LocationSelector()
        is_valid, error = selector.validate_location(100.0, 77.2090)
        assert is_valid is False
        assert error is not None

    def test_coordinate_validation_invalid_longitude(self):
        """Test validation of invalid longitude."""
        selector = LocationSelector()
        is_valid, error = selector.validate_location(28.6139, 200.0)
        assert is_valid is False
        assert error is not None

    def test_format_coordinates(self):
        """Test coordinate formatting."""
        formatted = LocationSelector.format_coordinates(28.6139, 77.2090, decimals=4)
        assert formatted == "28.6139, 77.2090"

    def test_parse_coordinates_valid(self):
        """Test parsing valid coordinate string."""
        coords = LocationSelector.parse_coordinates("28.6139, 77.2090")
        assert coords is not None
        assert coords[0] == pytest.approx(28.6139)
        assert coords[1] == pytest.approx(77.2090)

    def test_parse_coordinates_invalid(self):
        """Test parsing invalid coordinate string."""
        coords = LocationSelector.parse_coordinates("invalid")
        assert coords is None


class TestBoundaryTools:
    """Tests for BoundaryTools class."""

    @pytest.fixture
    def simple_polygon_coords(self):
        """Fixture for simple polygon coordinates."""
        return [
            [77.0, 28.0],
            [77.01, 28.0],
            [77.01, 28.01],
            [77.0, 28.01],
            [77.0, 28.0],
        ]

    @pytest.fixture
    def simple_polygon(self, simple_polygon_coords):
        """Fixture for simple Shapely polygon."""
        return Polygon(simple_polygon_coords)

    def test_validate_polygon_valid(self, simple_polygon_coords):
        """Test validation of valid polygon."""
        is_valid, error, polygon = BoundaryTools.validate_polygon(
            simple_polygon_coords, check_area=False
        )
        assert is_valid is True
        assert error is None
        assert polygon is not None

    def test_validate_polygon_too_few_points(self):
        """Test validation of polygon with too few points."""
        coords = [[77.0, 28.0], [77.01, 28.0]]
        is_valid, error, polygon = BoundaryTools.validate_polygon(coords)
        assert is_valid is False
        assert "at least" in error.lower()

    def test_calculate_area(self, simple_polygon):
        """Test area calculation."""
        area = BoundaryTools.calculate_area(simple_polygon)
        assert area > 0
        assert isinstance(area, float)

    def test_calculate_perimeter(self, simple_polygon):
        """Test perimeter calculation."""
        perimeter = BoundaryTools.calculate_perimeter(simple_polygon)
        assert perimeter > 0
        assert isinstance(perimeter, float)

    def test_get_centroid(self, simple_polygon):
        """Test centroid calculation."""
        centroid = BoundaryTools.get_centroid(simple_polygon)
        assert len(centroid) == 2
        assert isinstance(centroid[0], float)
        assert isinstance(centroid[1], float)

    def test_simplify_boundary(self, simple_polygon):
        """Test boundary simplification."""
        simplified = BoundaryTools.simplify_boundary(simple_polygon, tolerance=0.001)
        assert simplified is not None
        assert isinstance(simplified, Polygon)

    def test_to_geojson(self, simple_polygon):
        """Test conversion to GeoJSON."""
        geojson = BoundaryTools.to_geojson(
            simple_polygon,
            properties={"name": "Test Site"}
        )
        assert geojson["type"] == "Feature"
        assert "geometry" in geojson
        assert "properties" in geojson
        assert geojson["properties"]["name"] == "Test Site"

    def test_from_geojson(self, simple_polygon):
        """Test conversion from GeoJSON."""
        geojson = BoundaryTools.to_geojson(simple_polygon)
        polygon = BoundaryTools.from_geojson(geojson)
        assert polygon is not None
        assert isinstance(polygon, Polygon)

    def test_contains_point_inside(self, simple_polygon):
        """Test point containment - point inside."""
        # Point inside the polygon
        is_inside = BoundaryTools.contains_point(simple_polygon, 28.005, 77.005)
        assert is_inside is True

    def test_contains_point_outside(self, simple_polygon):
        """Test point containment - point outside."""
        # Point outside the polygon
        is_inside = BoundaryTools.contains_point(simple_polygon, 30.0, 80.0)
        assert is_inside is False

    def test_get_boundary_bbox(self, simple_polygon):
        """Test bounding box calculation."""
        bbox = BoundaryTools.get_boundary_bbox(simple_polygon)
        assert "min_longitude" in bbox
        assert "min_latitude" in bbox
        assert "max_longitude" in bbox
        assert "max_latitude" in bbox
        assert bbox["min_longitude"] <= bbox["max_longitude"]
        assert bbox["min_latitude"] <= bbox["max_latitude"]

    def test_split_into_sectors(self, simple_polygon):
        """Test sector splitting."""
        sectors = BoundaryTools.split_into_sectors(simple_polygon, num_sectors=3)
        assert len(sectors) > 0
        assert all(isinstance(s, Polygon) for s in sectors)

    def test_create_setback_boundary(self, simple_polygon):
        """Test setback boundary creation."""
        setback = BoundaryTools.create_setback_boundary(simple_polygon, 5.0)
        # Setback might be None if distance too large for small polygon
        if setback is not None:
            assert isinstance(setback, Polygon)
            # Setback area should be smaller than original
            original_area = BoundaryTools.calculate_area(simple_polygon)
            setback_area = BoundaryTools.calculate_area(setback)
            assert setback_area <= original_area


class TestAreaCalculator:
    """Tests for AreaCalculator class."""

    @pytest.fixture
    def calculator(self):
        """Fixture for AreaCalculator instance."""
        return AreaCalculator(default_unit="sqm")

    @pytest.fixture
    def simple_polygon(self):
        """Fixture for simple polygon."""
        return Polygon([
            [77.0, 28.0],
            [77.01, 28.0],
            [77.01, 28.01],
            [77.0, 28.01],
            [77.0, 28.0],
        ])

    def test_initialization(self, calculator):
        """Test calculator initialization."""
        assert calculator.default_unit == "sqm"

    def test_initialization_invalid_unit(self):
        """Test initialization with invalid unit."""
        with pytest.raises(ValueError):
            AreaCalculator(default_unit="invalid")

    def test_calculate_polygon_area(self, calculator, simple_polygon):
        """Test polygon area calculation."""
        measurement = calculator.calculate_polygon_area(simple_polygon)
        assert measurement is not None
        assert measurement.area_sqm > 0
        assert measurement.unit == "sqm"

    def test_calculate_from_coordinates(self, calculator):
        """Test area calculation from coordinates."""
        coords = [
            [77.0, 28.0],
            [77.01, 28.0],
            [77.01, 28.01],
            [77.0, 28.01],
            [77.0, 28.0],
        ]
        measurement = calculator.calculate_from_coordinates(coords)
        assert measurement is not None
        assert measurement.area_sqm > 0

    def test_convert_unit(self, calculator):
        """Test unit conversion."""
        # 1 square meter = 10.764 square feet
        sqft = calculator.convert_unit(1.0, "sqm", "sqft")
        assert sqft == pytest.approx(10.764, rel=0.01)

    def test_format_measurement(self, calculator):
        """Test measurement formatting."""
        formatted = calculator.format_measurement(1000.0, unit="sqm", decimals=2)
        assert "1,000" in formatted or "1000" in formatted
        assert "m²" in formatted or "sqm" in formatted.lower()

    def test_calculate_all_units(self, calculator):
        """Test calculation in all units."""
        results = calculator.calculate_all_units(1000.0)
        assert "sqm" in results
        assert "sqft" in results
        assert "acres" in results
        assert "hectares" in results
        assert all("value" in data for data in results.values())
        assert all("formatted" in data for data in results.values())

    def test_get_supported_units(self):
        """Test getting supported units."""
        units = AreaCalculator.get_supported_units()
        assert "sqm" in units
        assert "sqft" in units
        assert "acres" in units
        assert "hectares" in units

    def test_get_unit_display_name(self):
        """Test getting unit display name."""
        name = AreaCalculator.get_unit_display_name("sqm")
        assert name is not None
        assert len(name) > 0

    def test_get_conversion_factor(self):
        """Test getting conversion factor."""
        factor = AreaCalculator.get_conversion_factor("sqm")
        assert factor == 1.0

    def test_calculate_total_area(self, calculator, simple_polygon):
        """Test total area calculation for multiple polygons."""
        polygons = [simple_polygon, simple_polygon]
        total = calculator.calculate_total_area(polygons)
        single_area = BoundaryTools.calculate_area(simple_polygon)
        assert total.area_sqm == pytest.approx(2 * single_area, rel=0.01)

    def test_calculate_area_statistics(self, calculator, simple_polygon):
        """Test area statistics calculation."""
        polygons = [simple_polygon, simple_polygon, simple_polygon]
        stats = calculator.calculate_area_statistics(polygons)
        assert "total" in stats
        assert "mean" in stats
        assert "min" in stats
        assert "max" in stats
        assert "count" in stats
        assert stats["count"] == 3

    def test_compare_areas(self, calculator):
        """Test area comparison."""
        comparison = calculator.compare_areas(1000.0, 500.0)
        assert "area1" in comparison
        assert "area2" in comparison
        assert "difference" in comparison
        assert "ratio" in comparison
        assert comparison["larger"] == "area1"


class TestIntegration:
    """Integration tests for site survey workflow."""

    def test_complete_workflow(self):
        """Test complete site survey workflow."""
        # 1. Create location selector
        selector = LocationSelector()
        
        # 2. Validate coordinates
        is_valid, _ = selector.validate_location(28.6139, 77.2090)
        assert is_valid

        # 3. Create boundary
        coords = [
            [77.0, 28.0],
            [77.01, 28.0],
            [77.01, 28.01],
            [77.0, 28.01],
            [77.0, 28.0],
        ]
        is_valid, _, polygon = BoundaryTools.validate_polygon(coords, check_area=False)
        assert is_valid
        assert polygon is not None

        # 4. Calculate area
        calculator = AreaCalculator()
        measurement = calculator.calculate_polygon_area(polygon)
        assert measurement.area_sqm > 0

        # 5. Create setback
        setback = BoundaryTools.create_setback_boundary(polygon, 5.0)
        # Setback might be None for small polygons
        
        # 6. Export to GeoJSON
        geojson = BoundaryTools.to_geojson(polygon)
        assert geojson["type"] == "Feature"

        # 7. Calculate in multiple units
        all_units = calculator.calculate_all_units(measurement.area_sqm)
        assert len(all_units) == 4


# Run tests with: pytest tests/test_site_survey.py -v
