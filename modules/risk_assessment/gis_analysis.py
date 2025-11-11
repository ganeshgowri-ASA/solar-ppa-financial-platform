"""
GIS Analysis Module

Provides geographic information system capabilities for risk assessment:
- Coordinate transformations
- Distance calculations
- Elevation queries
- Spatial data processing
- GeoJSON handling
- Proximity analysis
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import json
import math


@dataclass
class Coordinate:
    """Geographic coordinate"""
    latitude: float
    longitude: float
    elevation: Optional[float] = None

    def to_dict(self) -> Dict:
        return {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "elevation": self.elevation
        }


@dataclass
class BoundingBox:
    """Geographic bounding box"""
    min_lat: float
    max_lat: float
    min_lon: float
    max_lon: float

    def contains(self, lat: float, lon: float) -> bool:
        """Check if coordinate is within bounding box"""
        return (self.min_lat <= lat <= self.max_lat and
                self.min_lon <= lon <= self.max_lon)

    def area_km2(self) -> float:
        """Calculate approximate area in square kilometers"""
        lat_km = (self.max_lat - self.min_lat) * 111
        lon_km = (self.max_lon - self.min_lon) * 111 * math.cos(
            math.radians((self.max_lat + self.min_lat) / 2)
        )
        return lat_km * lon_km


class GISAnalyzer:
    """
    GIS analysis tools for spatial risk assessment

    Provides utilities for:
    - Distance calculations (Haversine formula)
    - Bearing and azimuth calculations
    - Point-in-polygon tests
    - Elevation data handling
    - Spatial queries
    """

    EARTH_RADIUS_KM = 6371.0  # Mean Earth radius

    def __init__(self):
        """Initialize GIS Analyzer"""
        self._elevation_cache = {}
        self._geojson_cache = {}

    def haversine_distance(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float
    ) -> float:
        """
        Calculate great circle distance between two points using Haversine formula

        Args:
            lat1: Latitude of point 1 (degrees)
            lon1: Longitude of point 1 (degrees)
            lat2: Latitude of point 2 (degrees)
            lon2: Longitude of point 2 (degrees)

        Returns:
            Distance in kilometers
        """
        # Convert to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)

        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad

        a = (math.sin(dlat / 2) ** 2 +
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2)
        c = 2 * math.asin(math.sqrt(a))

        return self.EARTH_RADIUS_KM * c

    def calculate_bearing(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float
    ) -> float:
        """
        Calculate initial bearing from point 1 to point 2

        Args:
            lat1, lon1: Starting point coordinates
            lat2, lon2: Ending point coordinates

        Returns:
            Bearing in degrees (0-360, where 0/360 is North)
        """
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)

        dlon = lon2_rad - lon1_rad

        x = math.sin(dlon) * math.cos(lat2_rad)
        y = (math.cos(lat1_rad) * math.sin(lat2_rad) -
             math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(dlon))

        bearing = math.degrees(math.atan2(x, y))
        return (bearing + 360) % 360

    def destination_point(
        self,
        lat: float,
        lon: float,
        distance_km: float,
        bearing: float
    ) -> Tuple[float, float]:
        """
        Calculate destination point given start point, distance, and bearing

        Args:
            lat: Starting latitude
            lon: Starting longitude
            distance_km: Distance to travel (km)
            bearing: Direction of travel (degrees)

        Returns:
            Tuple of (destination_lat, destination_lon)
        """
        lat_rad = math.radians(lat)
        lon_rad = math.radians(lon)
        bearing_rad = math.radians(bearing)

        angular_distance = distance_km / self.EARTH_RADIUS_KM

        dest_lat_rad = math.asin(
            math.sin(lat_rad) * math.cos(angular_distance) +
            math.cos(lat_rad) * math.sin(angular_distance) * math.cos(bearing_rad)
        )

        dest_lon_rad = lon_rad + math.atan2(
            math.sin(bearing_rad) * math.sin(angular_distance) * math.cos(lat_rad),
            math.cos(angular_distance) - math.sin(lat_rad) * math.sin(dest_lat_rad)
        )

        return math.degrees(dest_lat_rad), math.degrees(dest_lon_rad)

    def point_in_polygon(
        self,
        lat: float,
        lon: float,
        polygon: List[Tuple[float, float]]
    ) -> bool:
        """
        Check if point is inside polygon using ray casting algorithm

        Args:
            lat: Point latitude
            lon: Point longitude
            polygon: List of (lat, lon) tuples defining polygon vertices

        Returns:
            True if point is inside polygon
        """
        n = len(polygon)
        inside = False

        p1_lat, p1_lon = polygon[0]
        for i in range(1, n + 1):
            p2_lat, p2_lon = polygon[i % n]

            if lon > min(p1_lon, p2_lon):
                if lon <= max(p1_lon, p2_lon):
                    if lat <= max(p1_lat, p2_lat):
                        if p1_lon != p2_lon:
                            xinters = (lon - p1_lon) * (p2_lat - p1_lat) / (p2_lon - p1_lon) + p1_lat
                        if p1_lat == p2_lat or lat <= xinters:
                            inside = not inside

            p1_lat, p1_lon = p2_lat, p2_lon

        return inside

    def get_bounding_box(
        self,
        lat: float,
        lon: float,
        radius_km: float
    ) -> BoundingBox:
        """
        Calculate bounding box around a point

        Args:
            lat: Center latitude
            lon: Center longitude
            radius_km: Radius in kilometers

        Returns:
            BoundingBox object
        """
        # Approximate degrees per km
        lat_deg_per_km = 1.0 / 111.0
        lon_deg_per_km = 1.0 / (111.0 * math.cos(math.radians(lat)))

        lat_offset = radius_km * lat_deg_per_km
        lon_offset = radius_km * lon_deg_per_km

        return BoundingBox(
            min_lat=lat - lat_offset,
            max_lat=lat + lat_offset,
            min_lon=lon - lon_offset,
            max_lon=lon + lon_offset
        )

    def find_nearest_point(
        self,
        origin_lat: float,
        origin_lon: float,
        points: List[Tuple[float, float]]
    ) -> Tuple[int, float, Tuple[float, float]]:
        """
        Find nearest point from a list of points

        Args:
            origin_lat: Origin latitude
            origin_lon: Origin longitude
            points: List of (lat, lon) tuples

        Returns:
            Tuple of (index, distance_km, (lat, lon))
        """
        if not points:
            return -1, float('inf'), (0.0, 0.0)

        nearest_idx = 0
        nearest_dist = float('inf')
        nearest_point = points[0]

        for i, (lat, lon) in enumerate(points):
            dist = self.haversine_distance(origin_lat, origin_lon, lat, lon)
            if dist < nearest_dist:
                nearest_dist = dist
                nearest_idx = i
                nearest_point = (lat, lon)

        return nearest_idx, nearest_dist, nearest_point

    def calculate_area_polygon(self, polygon: List[Tuple[float, float]]) -> float:
        """
        Calculate area of polygon in square kilometers (approximate)

        Args:
            polygon: List of (lat, lon) tuples

        Returns:
            Area in square kilometers
        """
        if len(polygon) < 3:
            return 0.0

        area = 0.0
        n = len(polygon)

        for i in range(n):
            j = (i + 1) % n
            lat1, lon1 = polygon[i]
            lat2, lon2 = polygon[j]

            # Convert to radians
            lat1_rad = math.radians(lat1)
            lat2_rad = math.radians(lat2)
            lon1_rad = math.radians(lon1)
            lon2_rad = math.radians(lon2)

            # Spherical excess formula
            area += (lon2_rad - lon1_rad) * (2 + math.sin(lat1_rad) + math.sin(lat2_rad))

        area = abs(area * self.EARTH_RADIUS_KM ** 2 / 2.0)
        return area

    def load_geojson(self, file_path: str) -> Dict:
        """
        Load GeoJSON file

        Args:
            file_path: Path to GeoJSON file

        Returns:
            Parsed GeoJSON dictionary
        """
        if file_path in self._geojson_cache:
            return self._geojson_cache[file_path]

        try:
            with open(file_path, 'r') as f:
                geojson = json.load(f)
                self._geojson_cache[file_path] = geojson
                return geojson
        except FileNotFoundError:
            return {"type": "FeatureCollection", "features": []}
        except json.JSONDecodeError:
            return {"type": "FeatureCollection", "features": []}

    def query_geojson_features(
        self,
        geojson: Dict,
        lat: float,
        lon: float,
        property_name: Optional[str] = None
    ) -> List[Dict]:
        """
        Query GeoJSON features containing a point

        Args:
            geojson: GeoJSON dictionary
            lat: Query latitude
            lon: Query longitude
            property_name: Optional property to extract

        Returns:
            List of matching features or property values
        """
        results = []

        if geojson.get("type") != "FeatureCollection":
            return results

        for feature in geojson.get("features", []):
            geometry = feature.get("geometry", {})
            geometry_type = geometry.get("type")

            if geometry_type == "Polygon":
                coordinates = geometry.get("coordinates", [[]])
                polygon = [(coord[1], coord[0]) for coord in coordinates[0]]

                if self.point_in_polygon(lat, lon, polygon):
                    if property_name:
                        results.append(feature.get("properties", {}).get(property_name))
                    else:
                        results.append(feature)

            elif geometry_type == "Point":
                coordinates = geometry.get("coordinates", [])
                if len(coordinates) >= 2:
                    point_lon, point_lat = coordinates[0], coordinates[1]
                    dist = self.haversine_distance(lat, lon, point_lat, point_lon)

                    # Consider points within 1km as matches
                    if dist < 1.0:
                        if property_name:
                            results.append(feature.get("properties", {}).get(property_name))
                        else:
                            results.append(feature)

        return results

    def create_grid(
        self,
        bbox: BoundingBox,
        grid_size_km: float
    ) -> List[Coordinate]:
        """
        Create regular grid of points within bounding box

        Args:
            bbox: Bounding box
            grid_size_km: Grid spacing in kilometers

        Returns:
            List of grid point coordinates
        """
        grid_points = []

        # Calculate number of grid cells
        lat_span = bbox.max_lat - bbox.min_lat
        lon_span = bbox.max_lon - bbox.min_lon

        lat_step = grid_size_km / 111.0  # Approximate
        lon_step = grid_size_km / (111.0 * math.cos(
            math.radians((bbox.max_lat + bbox.min_lat) / 2)
        ))

        current_lat = bbox.min_lat
        while current_lat <= bbox.max_lat:
            current_lon = bbox.min_lon
            while current_lon <= bbox.max_lon:
                grid_points.append(Coordinate(
                    latitude=current_lat,
                    longitude=current_lon
                ))
                current_lon += lon_step
            current_lat += lat_step

        return grid_points

    def calculate_slope(
        self,
        elevations: List[float],
        distances: List[float]
    ) -> float:
        """
        Calculate average slope from elevation profile

        Args:
            elevations: List of elevation points (meters)
            distances: List of distances (kilometers)

        Returns:
            Average slope (percentage)
        """
        if len(elevations) < 2 or len(distances) < 2:
            return 0.0

        total_rise = abs(elevations[-1] - elevations[0])
        total_run = sum(distances) * 1000  # Convert to meters

        if total_run == 0:
            return 0.0

        slope = (total_rise / total_run) * 100
        return round(slope, 2)

    def interpolate_elevation(
        self,
        lat: float,
        lon: float,
        known_points: List[Tuple[float, float, float]]
    ) -> float:
        """
        Interpolate elevation using inverse distance weighting

        Args:
            lat: Query latitude
            lon: Query longitude
            known_points: List of (lat, lon, elevation) tuples

        Returns:
            Interpolated elevation
        """
        if not known_points:
            return 0.0

        # Find distances to all known points
        weights = []
        elevations = []

        for point_lat, point_lon, elevation in known_points:
            dist = self.haversine_distance(lat, lon, point_lat, point_lon)

            if dist < 0.001:  # Very close point
                return elevation

            weight = 1.0 / (dist ** 2)  # Inverse distance squared
            weights.append(weight)
            elevations.append(elevation)

        # Weighted average
        total_weight = sum(weights)
        if total_weight == 0:
            return 0.0

        weighted_elevation = sum(w * e for w, e in zip(weights, elevations))
        return round(weighted_elevation / total_weight, 1)

    def get_cardinal_direction(self, bearing: float) -> str:
        """
        Convert bearing to cardinal direction

        Args:
            bearing: Bearing in degrees (0-360)

        Returns:
            Cardinal direction string
        """
        directions = [
            "N", "NNE", "NE", "ENE",
            "E", "ESE", "SE", "SSE",
            "S", "SSW", "SW", "WSW",
            "W", "WNW", "NW", "NNW"
        ]

        index = int((bearing + 11.25) / 22.5) % 16
        return directions[index]

    def calculate_aspect(self, polygon: List[Tuple[float, float]]) -> float:
        """
        Calculate predominant aspect (slope direction) of a polygon

        Args:
            polygon: List of (lat, lon) tuples

        Returns:
            Aspect in degrees (0-360)
        """
        if len(polygon) < 2:
            return 0.0

        # Calculate centroid
        sum_lat = sum(p[0] for p in polygon)
        sum_lon = sum(p[1] for p in polygon)
        n = len(polygon)
        centroid_lat = sum_lat / n
        centroid_lon = sum_lon / n

        # Find highest point
        max_lat = max(polygon, key=lambda p: p[0])

        # Calculate bearing from centroid to highest point (approximate aspect)
        aspect = self.calculate_bearing(centroid_lat, centroid_lon, max_lat[0], max_lat[1])

        return aspect
