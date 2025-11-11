"""
Boundary tools for site survey module.

This module provides functionality for:
- Boundary validation
- Geometry operations (simplify, buffer, etc.)
- Setback boundary calculation
- Multi-sector site splitting
- Boundary export to various formats
"""

import json
from typing import Any, Dict, List, Optional, Tuple

import geopandas as gpd
from loguru import logger
from shapely.geometry import (
    LineString,
    MultiPolygon,
    Point,
    Polygon,
    mapping,
    shape,
)
from shapely.ops import unary_union
import simplekml

from core.constants import ErrorMessages, ValidationLimits
from core.utils import convert_area


class BoundaryTools:
    """
    Tools for boundary manipulation and validation.
    
    Provides methods to:
    - Validate boundary geometries
    - Calculate setback boundaries
    - Split sites into multiple sectors
    - Export boundaries to various formats
    - Perform geometric operations
    """

    @staticmethod
    def validate_polygon(
        coordinates: List[List[float]], 
        check_area: bool = True
    ) -> Tuple[bool, Optional[str], Optional[Polygon]]:
        """
        Validate a polygon defined by coordinates.

        Args:
            coordinates: List of [longitude, latitude] coordinate pairs
            check_area: Whether to validate area limits

        Returns:
            Tuple of (is_valid, error_message, polygon)
        """
        try:
            # Check minimum points
            if len(coordinates) < ValidationLimits.MIN_POLYGON_POINTS:
                return (
                    False,
                    f"Polygon must have at least {ValidationLimits.MIN_POLYGON_POINTS} points",
                    None,
                )

            # Check maximum points
            if len(coordinates) > ValidationLimits.MAX_POLYGON_POINTS:
                return (
                    False,
                    f"Polygon cannot have more than {ValidationLimits.MAX_POLYGON_POINTS} points",
                    None,
                )

            # Create polygon
            polygon = Polygon(coordinates)

            # Check if polygon is valid
            if not polygon.is_valid:
                return False, "Invalid polygon geometry", None

            # Check if polygon is empty
            if polygon.is_empty:
                return False, "Polygon is empty", None

            # Calculate area
            if check_area:
                # Convert to appropriate CRS for area calculation
                gdf = gpd.GeoDataFrame([1], geometry=[polygon], crs="EPSG:4326")
                gdf_projected = gdf.to_crs("EPSG:3857")  # Web Mercator
                area_sqm = gdf_projected.geometry[0].area

                if area_sqm < ValidationLimits.MIN_AREA_SQM:
                    return False, ErrorMessages.AREA_TOO_SMALL, polygon

                if area_sqm > ValidationLimits.MAX_AREA_SQM:
                    return False, ErrorMessages.AREA_TOO_LARGE, polygon

            return True, None, polygon

        except Exception as e:
            logger.error(f"Error validating polygon: {e}")
            return False, str(e), None

    @staticmethod
    def calculate_area(geometry: Polygon) -> float:
        """
        Calculate area of a polygon in square meters.

        Args:
            geometry: Shapely Polygon geometry

        Returns:
            Area in square meters
        """
        try:
            # Convert to projected CRS for accurate area calculation
            gdf = gpd.GeoDataFrame([1], geometry=[geometry], crs="EPSG:4326")
            gdf_projected = gdf.to_crs("EPSG:3857")
            return gdf_projected.geometry[0].area
        except Exception as e:
            logger.error(f"Error calculating area: {e}")
            return 0.0

    @staticmethod
    def calculate_perimeter(geometry: Polygon) -> float:
        """
        Calculate perimeter of a polygon in meters.

        Args:
            geometry: Shapely Polygon geometry

        Returns:
            Perimeter in meters
        """
        try:
            # Convert to projected CRS for accurate perimeter calculation
            gdf = gpd.GeoDataFrame([1], geometry=[geometry], crs="EPSG:4326")
            gdf_projected = gdf.to_crs("EPSG:3857")
            return gdf_projected.geometry[0].length
        except Exception as e:
            logger.error(f"Error calculating perimeter: {e}")
            return 0.0

    @staticmethod
    def create_setback_boundary(
        geometry: Polygon, setback_distance_m: float
    ) -> Optional[Polygon]:
        """
        Create a setback boundary by buffering inward.

        Args:
            geometry: Original polygon geometry
            setback_distance_m: Setback distance in meters

        Returns:
            Setback polygon or None if operation fails
        """
        try:
            if setback_distance_m <= 0:
                return geometry

            # Convert to projected CRS for accurate buffering
            gdf = gpd.GeoDataFrame([1], geometry=[geometry], crs="EPSG:4326")
            gdf_projected = gdf.to_crs("EPSG:3857")

            # Buffer inward (negative buffer)
            buffered = gdf_projected.geometry[0].buffer(-setback_distance_m)

            if buffered.is_empty:
                logger.warning("Setback distance too large, resulting in empty polygon")
                return None

            # Convert back to WGS84
            gdf_buffered = gpd.GeoDataFrame([1], geometry=[buffered], crs="EPSG:3857")
            gdf_back = gdf_buffered.to_crs("EPSG:4326")

            setback_polygon = gdf_back.geometry[0]

            if isinstance(setback_polygon, MultiPolygon):
                # Take the largest polygon if result is multipolygon
                setback_polygon = max(setback_polygon.geoms, key=lambda p: p.area)

            return setback_polygon

        except Exception as e:
            logger.error(f"Error creating setback boundary: {e}")
            return None

    @staticmethod
    def simplify_boundary(
        geometry: Polygon, tolerance: float = 0.0001
    ) -> Polygon:
        """
        Simplify a boundary by reducing the number of points.

        Args:
            geometry: Polygon geometry to simplify
            tolerance: Simplification tolerance (in degrees)

        Returns:
            Simplified polygon
        """
        try:
            return geometry.simplify(tolerance, preserve_topology=True)
        except Exception as e:
            logger.error(f"Error simplifying boundary: {e}")
            return geometry

    @staticmethod
    def split_into_sectors(
        geometry: Polygon, num_sectors: int
    ) -> List[Polygon]:
        """
        Split a site polygon into multiple sectors.

        Args:
            geometry: Site polygon to split
            num_sectors: Number of sectors to create

        Returns:
            List of sector polygons
        """
        try:
            if num_sectors <= 1:
                return [geometry]

            # Get bounding box
            minx, miny, maxx, maxy = geometry.bounds

            # Calculate sector width
            width = (maxx - minx) / num_sectors

            sectors = []
            for i in range(num_sectors):
                # Create cutting box for this sector
                sector_minx = minx + (i * width)
                sector_maxx = minx + ((i + 1) * width)

                sector_box = Polygon([
                    (sector_minx, miny),
                    (sector_maxx, miny),
                    (sector_maxx, maxy),
                    (sector_minx, maxy),
                ])

                # Intersect with original geometry
                sector = geometry.intersection(sector_box)

                if not sector.is_empty:
                    if isinstance(sector, MultiPolygon):
                        # Take largest polygon if result is multipolygon
                        sector = max(sector.geoms, key=lambda p: p.area)
                    
                    if isinstance(sector, Polygon):
                        sectors.append(sector)

            return sectors

        except Exception as e:
            logger.error(f"Error splitting into sectors: {e}")
            return [geometry]

    @staticmethod
    def get_centroid(geometry: Polygon) -> Tuple[float, float]:
        """
        Get the centroid of a polygon.

        Args:
            geometry: Polygon geometry

        Returns:
            Tuple of (latitude, longitude)
        """
        centroid = geometry.centroid
        return (centroid.y, centroid.x)

    @staticmethod
    def to_geojson(geometry: Polygon, properties: Optional[Dict] = None) -> Dict:
        """
        Convert geometry to GeoJSON format.

        Args:
            geometry: Shapely geometry
            properties: Optional properties dictionary

        Returns:
            GeoJSON feature dictionary
        """
        feature = {
            "type": "Feature",
            "geometry": mapping(geometry),
            "properties": properties or {},
        }
        return feature

    @staticmethod
    def from_geojson(geojson: Dict) -> Optional[Polygon]:
        """
        Create polygon from GeoJSON.

        Args:
            geojson: GeoJSON feature or geometry dictionary

        Returns:
            Shapely Polygon or None if conversion fails
        """
        try:
            if "geometry" in geojson:
                geometry = shape(geojson["geometry"])
            else:
                geometry = shape(geojson)

            if isinstance(geometry, Polygon):
                return geometry
            else:
                logger.warning(f"Unexpected geometry type: {type(geometry)}")
                return None

        except Exception as e:
            logger.error(f"Error converting from GeoJSON: {e}")
            return None

    @staticmethod
    def to_kml(
        geometry: Polygon,
        name: str = "Site Boundary",
        description: str = "",
        output_file: Optional[str] = None,
    ) -> Optional[str]:
        """
        Export geometry to KML format.

        Args:
            geometry: Polygon geometry
            name: Feature name
            description: Feature description
            output_file: Optional output file path

        Returns:
            KML string or None if export fails
        """
        try:
            kml = simplekml.Kml()
            pol = kml.newpolygon(name=name, description=description)

            # Get exterior coordinates
            coords = list(geometry.exterior.coords)
            pol.outerboundaryis = coords

            if output_file:
                kml.save(output_file)
                logger.info(f"KML saved to: {output_file}")

            return kml.kml()

        except Exception as e:
            logger.error(f"Error exporting to KML: {e}")
            return None

    @staticmethod
    def get_boundary_bbox(geometry: Polygon) -> Dict[str, float]:
        """
        Get bounding box of a boundary.

        Args:
            geometry: Polygon geometry

        Returns:
            Dictionary with bbox coordinates
        """
        minx, miny, maxx, maxy = geometry.bounds
        return {
            "min_longitude": minx,
            "min_latitude": miny,
            "max_longitude": maxx,
            "max_latitude": maxy,
        }

    @staticmethod
    def contains_point(
        geometry: Polygon, latitude: float, longitude: float
    ) -> bool:
        """
        Check if a point is contained within a polygon.

        Args:
            geometry: Polygon geometry
            latitude: Point latitude
            longitude: Point longitude

        Returns:
            True if point is inside polygon
        """
        point = Point(longitude, latitude)
        return geometry.contains(point)

    @staticmethod
    def buffer_geometry(
        geometry: Polygon, distance_m: float
    ) -> Optional[Polygon]:
        """
        Buffer a geometry by a specified distance.

        Args:
            geometry: Polygon to buffer
            distance_m: Buffer distance in meters (positive = outward)

        Returns:
            Buffered polygon or None if operation fails
        """
        try:
            # Convert to projected CRS
            gdf = gpd.GeoDataFrame([1], geometry=[geometry], crs="EPSG:4326")
            gdf_projected = gdf.to_crs("EPSG:3857")

            # Buffer
            buffered = gdf_projected.geometry[0].buffer(distance_m)

            # Convert back
            gdf_buffered = gpd.GeoDataFrame([1], geometry=[buffered], crs="EPSG:3857")
            gdf_back = gdf_buffered.to_crs("EPSG:4326")

            result = gdf_back.geometry[0]

            if isinstance(result, MultiPolygon):
                result = max(result.geoms, key=lambda p: p.area)

            return result

        except Exception as e:
            logger.error(f"Error buffering geometry: {e}")
            return None

    @staticmethod
    def merge_polygons(polygons: List[Polygon]) -> Optional[Polygon]:
        """
        Merge multiple polygons into a single polygon.

        Args:
            polygons: List of polygons to merge

        Returns:
            Merged polygon or None if operation fails
        """
        try:
            if not polygons:
                return None

            merged = unary_union(polygons)

            if isinstance(merged, MultiPolygon):
                # Take largest polygon
                merged = max(merged.geoms, key=lambda p: p.area)

            return merged if isinstance(merged, Polygon) else None

        except Exception as e:
            logger.error(f"Error merging polygons: {e}")
            return None
