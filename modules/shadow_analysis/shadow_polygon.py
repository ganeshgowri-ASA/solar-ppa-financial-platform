"""
Shadow Polygon Calculator

Calculates shadow polygons from building/obstruction geometries based on sun position.
Handles shadow length, direction, polygon translation, and intersection analysis.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional, Union
from datetime import datetime
from shapely.geometry import Polygon, MultiPolygon, Point, box
from shapely.ops import unary_union
import geopandas as gpd


class ShadowPolygonCalculator:
    """
    Calculate shadow polygons from building/obstruction geometries.

    Uses geometric transformations to project shadows based on sun position
    and building heights.
    """

    def __init__(self, crs: str = 'EPSG:4326'):
        """
        Initialize shadow polygon calculator.

        Args:
            crs: Coordinate reference system (default: 'EPSG:4326')
        """
        self.crs = crs

    def calculate_shadow_length(
        self,
        height: float,
        sun_elevation_deg: float
    ) -> float:
        """
        Calculate shadow length based on obstruction height and sun elevation.

        Formula: shadow_length = height / tan(elevation)

        Args:
            height: Obstruction height in meters
            sun_elevation_deg: Sun elevation angle in degrees

        Returns:
            Shadow length in meters
        """
        if sun_elevation_deg <= 0:
            return float('inf')  # Sun below horizon

        elevation_rad = np.radians(sun_elevation_deg)
        shadow_length = height / np.tan(elevation_rad)

        return shadow_length

    def calculate_shadow_direction(
        self,
        sun_azimuth_deg: float
    ) -> float:
        """
        Calculate shadow direction (opposite of sun azimuth).

        Args:
            sun_azimuth_deg: Sun azimuth angle in degrees (0=North, 90=East)

        Returns:
            Shadow direction in degrees
        """
        shadow_direction = (sun_azimuth_deg + 180) % 360
        return shadow_direction

    def translate_polygon(
        self,
        polygon: Polygon,
        distance: float,
        direction_deg: float
    ) -> Polygon:
        """
        Translate (move) a polygon by distance in a given direction.

        Args:
            polygon: Input polygon (building footprint)
            distance: Distance to translate in meters
            direction_deg: Direction in degrees (0=North, 90=East)

        Returns:
            Translated polygon
        """
        # Convert direction to radians (0 degrees = North = up)
        # Adjust for coordinate system where 0=North, 90=East
        direction_rad = np.radians(90 - direction_deg)

        # Calculate offset
        dx = distance * np.cos(direction_rad)
        dy = distance * np.sin(direction_rad)

        # Translate polygon
        from shapely.affinity import translate
        translated = translate(polygon, xoff=dx, yoff=dy)

        return translated

    def create_shadow_polygon(
        self,
        building_footprint: Polygon,
        building_height: float,
        sun_azimuth_deg: float,
        sun_elevation_deg: float
    ) -> Optional[Polygon]:
        """
        Create shadow polygon for a single building.

        The shadow polygon is created by:
        1. Calculating shadow length and direction
        2. Translating building footprint in shadow direction
        3. Creating polygon connecting original and translated footprints

        Args:
            building_footprint: Building footprint polygon
            building_height: Building height in meters
            sun_azimuth_deg: Sun azimuth in degrees
            sun_elevation_deg: Sun elevation in degrees

        Returns:
            Shadow polygon or None if sun below horizon
        """
        if sun_elevation_deg <= 0:
            return None  # No shadow when sun is below horizon

        # Calculate shadow parameters
        shadow_length = self.calculate_shadow_length(building_height, sun_elevation_deg)
        shadow_direction = self.calculate_shadow_direction(sun_azimuth_deg)

        # Translate building footprint to shadow end position
        shadow_end = self.translate_polygon(
            building_footprint,
            shadow_length,
            shadow_direction
        )

        # Create shadow polygon by combining original and translated footprints
        # This creates a polygon that covers the entire shadow area
        shadow_polygon = unary_union([building_footprint, shadow_end]).convex_hull

        return shadow_polygon

    def create_shadow_polygons_batch(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        sun_azimuth_deg: float,
        sun_elevation_deg: float,
        height_column: str = 'height'
    ) -> gpd.GeoDataFrame:
        """
        Create shadow polygons for multiple buildings.

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            sun_azimuth_deg: Sun azimuth in degrees
            sun_elevation_deg: Sun elevation in degrees
            height_column: Column name containing building heights

        Returns:
            GeoDataFrame with shadow polygons
        """
        if sun_elevation_deg <= 0:
            # Return empty GeoDataFrame
            return gpd.GeoDataFrame(geometry=[], crs=buildings_gdf.crs)

        shadow_polygons = []
        building_ids = []

        for idx, row in buildings_gdf.iterrows():
            building_footprint = row.geometry
            building_height = row[height_column]

            shadow_poly = self.create_shadow_polygon(
                building_footprint,
                building_height,
                sun_azimuth_deg,
                sun_elevation_deg
            )

            if shadow_poly is not None:
                shadow_polygons.append(shadow_poly)
                building_ids.append(idx)

        # Create GeoDataFrame
        shadow_gdf = gpd.GeoDataFrame(
            {'building_id': building_ids},
            geometry=shadow_polygons,
            crs=buildings_gdf.crs
        )

        return shadow_gdf

    def calculate_shadow_intersection(
        self,
        shadow_polygons: gpd.GeoDataFrame,
        pv_area: Union[Polygon, gpd.GeoDataFrame]
    ) -> Dict[str, float]:
        """
        Calculate intersection between shadow polygons and PV area.

        Args:
            shadow_polygons: GeoDataFrame with shadow polygons
            pv_area: PV installation area (Polygon or GeoDataFrame)

        Returns:
            Dictionary with intersection statistics
        """
        # Convert pv_area to Polygon if it's a GeoDataFrame
        if isinstance(pv_area, gpd.GeoDataFrame):
            pv_polygon = pv_area.unary_union
        else:
            pv_polygon = pv_area

        # Calculate total PV area
        total_pv_area = pv_polygon.area

        # Combine all shadow polygons
        if len(shadow_polygons) == 0:
            combined_shadows = Polygon()
        else:
            combined_shadows = shadow_polygons.unary_union

        # Calculate intersection
        intersection = combined_shadows.intersection(pv_polygon)
        shaded_area = intersection.area

        # Calculate percentages
        shaded_percentage = (shaded_area / total_pv_area * 100) if total_pv_area > 0 else 0
        shadow_free_percentage = 100 - shaded_percentage

        return {
            'total_pv_area': total_pv_area,
            'shaded_area': shaded_area,
            'shadow_free_area': total_pv_area - shaded_area,
            'shaded_percentage': shaded_percentage,
            'shadow_free_percentage': shadow_free_percentage,
            'intersection_geometry': intersection
        }

    def analyze_hourly_shadows(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        pv_area: Union[Polygon, gpd.GeoDataFrame],
        sun_path_df: pd.DataFrame,
        height_column: str = 'height'
    ) -> pd.DataFrame:
        """
        Analyze shadows for multiple time points (hourly analysis).

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            pv_area: PV installation area
            sun_path_df: DataFrame with sun path data (from SunPathCalculator)
            height_column: Column name containing building heights

        Returns:
            DataFrame with hourly shadow analysis results
        """
        results = []

        for idx, row in sun_path_df.iterrows():
            timestamp = row['timestamp']
            azimuth = row['azimuth']
            elevation = row['elevation']

            # Create shadow polygons for this time point
            shadow_gdf = self.create_shadow_polygons_batch(
                buildings_gdf,
                azimuth,
                elevation,
                height_column
            )

            # Calculate intersection with PV area
            intersection_stats = self.calculate_shadow_intersection(shadow_gdf, pv_area)

            # Compile results
            result = {
                'timestamp': timestamp,
                'sun_azimuth': azimuth,
                'sun_elevation': elevation,
                'shaded_area': intersection_stats['shaded_area'],
                'shaded_percentage': intersection_stats['shaded_percentage'],
                'shadow_free_percentage': intersection_stats['shadow_free_percentage']
            }
            results.append(result)

        return pd.DataFrame(results)

    def calculate_time_weighted_shadow_percentage(
        self,
        hourly_analysis: pd.DataFrame
    ) -> Dict[str, float]:
        """
        Calculate time-weighted average shadow percentage.

        Args:
            hourly_analysis: DataFrame from analyze_hourly_shadows()

        Returns:
            Dictionary with aggregated shadow statistics
        """
        if len(hourly_analysis) == 0:
            return {
                'avg_shaded_percentage': 0,
                'avg_shadow_free_percentage': 100,
                'max_shaded_percentage': 0,
                'min_shaded_percentage': 0,
                'total_hours_analyzed': 0
            }

        return {
            'avg_shaded_percentage': hourly_analysis['shaded_percentage'].mean(),
            'avg_shadow_free_percentage': hourly_analysis['shadow_free_percentage'].mean(),
            'max_shaded_percentage': hourly_analysis['shaded_percentage'].max(),
            'min_shaded_percentage': hourly_analysis['shaded_percentage'].min(),
            'total_hours_analyzed': len(hourly_analysis)
        }

    def create_shadow_footprint_union(
        self,
        shadow_polygons: gpd.GeoDataFrame
    ) -> Polygon:
        """
        Create unified shadow footprint from multiple shadow polygons.

        Args:
            shadow_polygons: GeoDataFrame with shadow polygons

        Returns:
            Single polygon representing union of all shadows
        """
        if len(shadow_polygons) == 0:
            return Polygon()

        return shadow_polygons.unary_union

    def export_shadow_analysis_geojson(
        self,
        shadow_polygons: gpd.GeoDataFrame,
        output_path: str,
        include_metadata: Optional[Dict] = None
    ):
        """
        Export shadow polygons to GeoJSON format.

        Args:
            shadow_polygons: GeoDataFrame with shadow polygons
            output_path: Path to output GeoJSON file
            include_metadata: Optional metadata to include
        """
        # Add metadata if provided
        if include_metadata:
            for key, value in include_metadata.items():
                shadow_polygons[key] = value

        # Export to GeoJSON
        shadow_polygons.to_file(output_path, driver='GeoJSON')

    def calculate_shadow_gradient(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        pv_area: Union[Polygon, gpd.GeoDataFrame],
        sun_path_df: pd.DataFrame,
        height_column: str = 'height',
        grid_resolution: float = 1.0
    ) -> gpd.GeoDataFrame:
        """
        Calculate shadow frequency gradient across PV area.

        Creates a grid and counts how many times each grid cell is shaded
        throughout the analysis period.

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            pv_area: PV installation area
            sun_path_df: DataFrame with sun path data
            height_column: Column name containing building heights
            grid_resolution: Grid cell size in meters

        Returns:
            GeoDataFrame with grid cells and shadow frequency
        """
        # Convert pv_area to polygon
        if isinstance(pv_area, gpd.GeoDataFrame):
            pv_polygon = pv_area.unary_union
        else:
            pv_polygon = pv_area

        # Create grid over PV area
        bounds = pv_polygon.bounds  # (minx, miny, maxx, maxy)
        x_coords = np.arange(bounds[0], bounds[2], grid_resolution)
        y_coords = np.arange(bounds[1], bounds[3], grid_resolution)

        grid_cells = []
        for x in x_coords:
            for y in y_coords:
                cell = box(x, y, x + grid_resolution, y + grid_resolution)
                if cell.intersects(pv_polygon):
                    grid_cells.append(cell)

        # Initialize shadow count for each cell
        shadow_counts = np.zeros(len(grid_cells))

        # Count shadows for each time point
        for idx, row in sun_path_df.iterrows():
            azimuth = row['azimuth']
            elevation = row['elevation']

            # Create shadow polygons
            shadow_gdf = self.create_shadow_polygons_batch(
                buildings_gdf,
                azimuth,
                elevation,
                height_column
            )

            if len(shadow_gdf) > 0:
                combined_shadow = shadow_gdf.unary_union

                # Check each grid cell
                for i, cell in enumerate(grid_cells):
                    if cell.intersects(combined_shadow):
                        shadow_counts[i] += 1

        # Calculate shadow frequency percentage
        total_time_points = len(sun_path_df)
        shadow_frequency = (shadow_counts / total_time_points * 100) if total_time_points > 0 else shadow_counts

        # Create GeoDataFrame
        grid_gdf = gpd.GeoDataFrame(
            {
                'shadow_count': shadow_counts,
                'shadow_frequency_pct': shadow_frequency
            },
            geometry=grid_cells,
            crs=buildings_gdf.crs
        )

        return grid_gdf
