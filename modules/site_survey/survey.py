"""Site Survey functionality for solar project analysis."""

from typing import List, Tuple, Dict, Any, Optional
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import transform
import pyproj
from geopy.distance import geodesic
from datetime import datetime


class SiteSurvey:
    """
    Site Survey class for managing solar project site data.

    Handles polygon drawing, area calculations, elevation data,
    and site characteristics.
    """

    def __init__(self):
        """Initialize Site Survey."""
        self.coordinates: List[Tuple[float, float]] = []
        self.polygon: Optional[Polygon] = None
        self.area_sqm: float = 0.0
        self.perimeter_m: float = 0.0
        self.elevation_m: float = 0.0
        self.slope_degree: float = 0.0
        self.aspect_degree: float = 0.0

    def set_coordinates(
        self,
        coordinates: List[Tuple[float, float]]
    ) -> None:
        """
        Set site boundary coordinates.

        Args:
            coordinates: List of (latitude, longitude) tuples
        """
        if len(coordinates) < 3:
            raise ValueError("At least 3 coordinates required for polygon")

        self.coordinates = coordinates
        self.polygon = Polygon([(lon, lat) for lat, lon in coordinates])
        self._calculate_metrics()

    def add_point(self, latitude: float, longitude: float) -> None:
        """
        Add a point to the site boundary.

        Args:
            latitude: Point latitude
            longitude: Point longitude
        """
        self.coordinates.append((latitude, longitude))
        if len(self.coordinates) >= 3:
            self.polygon = Polygon(
                [(lon, lat) for lat, lon in self.coordinates]
            )
            self._calculate_metrics()

    def _calculate_metrics(self) -> None:
        """Calculate area and perimeter metrics."""
        if self.polygon is None or len(self.coordinates) < 3:
            return

        # Calculate area using geodesic projection
        self.area_sqm = self._calculate_geodesic_area()
        self.perimeter_m = self._calculate_perimeter()

    def _calculate_geodesic_area(self) -> float:
        """
        Calculate geodesic area of polygon.

        Returns:
            Area in square meters
        """
        if self.polygon is None:
            return 0.0

        # Get centroid for projection
        centroid = self.polygon.centroid
        lat, lon = centroid.y, centroid.x

        # Create projection centered on polygon
        proj_wgs84 = pyproj.Proj(init='epsg:4326')
        proj_meters = pyproj.Proj(
            proj='aeqd',
            lat_0=lat,
            lon_0=lon,
            datum='WGS84',
            units='m'
        )

        # Transform polygon to projected coordinates
        project = pyproj.Transformer.from_proj(
            proj_wgs84,
            proj_meters,
            always_xy=True
        ).transform

        polygon_projected = transform(project, self.polygon)

        return polygon_projected.area

    def _calculate_perimeter(self) -> float:
        """
        Calculate perimeter of polygon.

        Returns:
            Perimeter in meters
        """
        if len(self.coordinates) < 2:
            return 0.0

        perimeter = 0.0
        for i in range(len(self.coordinates)):
            p1 = self.coordinates[i]
            p2 = self.coordinates[(i + 1) % len(self.coordinates)]
            perimeter += geodesic(p1, p2).meters

        return perimeter

    def get_area(self, unit: str = "sqm") -> float:
        """
        Get area in specified unit.

        Args:
            unit: Unit of measurement (sqm, acres, hectares)

        Returns:
            Area in specified unit
        """
        if unit == "sqm":
            return self.area_sqm
        elif unit == "acres":
            return self.area_sqm * 0.000247105
        elif unit == "hectares":
            return self.area_sqm * 0.0001
        else:
            raise ValueError(f"Unknown unit: {unit}")

    def create_rectangle(
        self,
        center_lat: float,
        center_lon: float,
        width_m: float,
        height_m: float
    ) -> None:
        """
        Create rectangular site boundary.

        Args:
            center_lat: Center latitude
            center_lon: Center longitude
            width_m: Width in meters
            height_m: Height in meters
        """
        # Approximate meters to degrees
        lat_offset = (height_m / 2) / 111000
        lon_offset = (width_m / 2) / (111000 * np.cos(np.radians(center_lat)))

        coordinates = [
            (center_lat + lat_offset, center_lon - lon_offset),  # NW
            (center_lat + lat_offset, center_lon + lon_offset),  # NE
            (center_lat - lat_offset, center_lon + lon_offset),  # SE
            (center_lat - lat_offset, center_lon - lon_offset),  # SW
        ]

        self.set_coordinates(coordinates)

    def point_in_polygon(self, latitude: float, longitude: float) -> bool:
        """
        Check if point is inside polygon.

        Args:
            latitude: Point latitude
            longitude: Point longitude

        Returns:
            True if point is inside polygon
        """
        if self.polygon is None:
            return False

        point = Point(longitude, latitude)
        return self.polygon.contains(point)

    def get_centroid(self) -> Tuple[float, float]:
        """
        Get polygon centroid.

        Returns:
            Tuple of (latitude, longitude)
        """
        if self.polygon is None:
            return (0.0, 0.0)

        centroid = self.polygon.centroid
        return (centroid.y, centroid.x)

    def set_elevation(self, elevation_m: float) -> None:
        """
        Set site elevation.

        Args:
            elevation_m: Elevation in meters above sea level
        """
        self.elevation_m = elevation_m

    def set_terrain(self, slope_degree: float, aspect_degree: float) -> None:
        """
        Set terrain characteristics.

        Args:
            slope_degree: Terrain slope in degrees
            aspect_degree: Terrain aspect (direction facing) in degrees
        """
        self.slope_degree = slope_degree
        self.aspect_degree = aspect_degree

    def estimate_usable_area(
        self,
        gcr: float = 0.4,
        buffer_m: float = 5.0
    ) -> float:
        """
        Estimate usable area for solar installation.

        Args:
            gcr: Ground Coverage Ratio (0-1)
            buffer_m: Buffer distance from boundary (meters)

        Returns:
            Usable area in square meters
        """
        if self.polygon is None:
            return 0.0

        # Apply buffer
        buffered_area = self.area_sqm - (self.perimeter_m * buffer_m)
        buffered_area = max(0, buffered_area)

        # Apply GCR
        usable_area = buffered_area * gcr

        return usable_area

    def estimate_capacity(
        self,
        module_area_sqm: float = 2.0,
        module_power_wp: float = 540,
        gcr: float = 0.4
    ) -> float:
        """
        Estimate solar capacity for site.

        Args:
            module_area_sqm: Single module area (m²)
            module_power_wp: Single module power (Wp)
            gcr: Ground Coverage Ratio (0-1)

        Returns:
            Estimated capacity in kW
        """
        usable_area = self.estimate_usable_area(gcr=gcr)

        # Calculate number of modules
        num_modules = int(usable_area / module_area_sqm)

        # Calculate total capacity
        capacity_kw = (num_modules * module_power_wp) / 1000

        return capacity_kw

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert site survey data to dictionary.

        Returns:
            Dictionary containing site survey data
        """
        return {
            "coordinates": self.coordinates,
            "area_sqm": self.area_sqm,
            "area_acres": self.get_area("acres"),
            "area_hectares": self.get_area("hectares"),
            "perimeter_m": self.perimeter_m,
            "elevation_m": self.elevation_m,
            "slope_degree": self.slope_degree,
            "aspect_degree": self.aspect_degree,
            "centroid": self.get_centroid(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SiteSurvey":
        """
        Create SiteSurvey from dictionary.

        Args:
            data: Dictionary containing site survey data

        Returns:
            SiteSurvey instance
        """
        survey = cls()
        if "coordinates" in data:
            survey.set_coordinates(data["coordinates"])
        if "elevation_m" in data:
            survey.set_elevation(data["elevation_m"])
        if "slope_degree" in data and "aspect_degree" in data:
            survey.set_terrain(data["slope_degree"], data["aspect_degree"])
        return survey
