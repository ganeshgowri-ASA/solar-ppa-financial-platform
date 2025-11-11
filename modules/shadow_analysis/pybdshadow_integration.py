"""
PyBDShadow Integration for 3D Shadow Casting

Integrates with pybdshadow library for advanced 3D shadow analysis
of buildings and obstructions on solar PV installations.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional, Union
from datetime import datetime
import geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon


class PyBDShadowIntegration:
    """
    Integration with pybdshadow for 3D shadow casting.

    Provides advanced shadow analysis capabilities using pybdshadow's
    3D shadow casting algorithms.
    """

    def __init__(
        self,
        latitude: float,
        longitude: float,
        timezone: str = 'UTC'
    ):
        """
        Initialize pybdshadow integration.

        Args:
            latitude: Location latitude in degrees
            longitude: Location longitude in degrees
            timezone: Timezone string (e.g., 'America/New_York')
        """
        self.latitude = latitude
        self.longitude = longitude
        self.timezone = timezone

        # Try to import pybdshadow
        try:
            import pybdshadow
            self.pybdshadow = pybdshadow
            self.pybdshadow_available = True
        except ImportError:
            self.pybdshadow = None
            self.pybdshadow_available = False
            print("Warning: pybdshadow not installed. Using fallback shadow calculation.")

    def prepare_buildings_for_pybdshadow(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        height_column: str = 'height',
        id_column: Optional[str] = None
    ) -> gpd.GeoDataFrame:
        """
        Prepare building data for pybdshadow processing.

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            height_column: Column name containing building heights
            id_column: Optional column name for building IDs

        Returns:
            Prepared GeoDataFrame with required columns
        """
        # Create a copy
        prepared = buildings_gdf.copy()

        # Ensure height column exists
        if height_column not in prepared.columns:
            raise ValueError(f"Height column '{height_column}' not found")

        # Rename to standard column name if needed
        if height_column != 'height':
            prepared['height'] = prepared[height_column]

        # Add building ID if not present
        if id_column is None or id_column not in prepared.columns:
            prepared['building_id'] = range(len(prepared))
        else:
            prepared['building_id'] = prepared[id_column]

        return prepared

    def calculate_3d_shadow(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        timestamp: datetime,
        height_column: str = 'height',
        include_building_footprints: bool = False
    ) -> gpd.GeoDataFrame:
        """
        Calculate 3D shadow using pybdshadow.

        Args:
            buildings_gdf: GeoDataFrame with building footprints and heights
            timestamp: Datetime for shadow calculation
            height_column: Column name containing building heights
            include_building_footprints: Include building footprints in shadow

        Returns:
            GeoDataFrame with shadow polygons
        """
        if not self.pybdshadow_available:
            # Fallback to basic shadow calculation
            return self._fallback_shadow_calculation(
                buildings_gdf,
                timestamp,
                height_column
            )

        try:
            # Prepare buildings data
            prepared_buildings = self.prepare_buildings_for_pybdshadow(
                buildings_gdf,
                height_column
            )

            # Calculate shadows using pybdshadow
            # Note: Actual pybdshadow API may vary
            shadow_gdf = self.pybdshadow.bd_shadow(
                prepared_buildings,
                timestamp,
                lat=self.latitude,
                lon=self.longitude,
                include_building=include_building_footprints
            )

            return shadow_gdf

        except Exception as e:
            print(f"pybdshadow calculation failed: {e}. Using fallback.")
            return self._fallback_shadow_calculation(
                buildings_gdf,
                timestamp,
                height_column
            )

    def _fallback_shadow_calculation(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        timestamp: datetime,
        height_column: str = 'height'
    ) -> gpd.GeoDataFrame:
        """
        Fallback shadow calculation when pybdshadow is not available.

        Uses basic geometric shadow projection.

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            timestamp: Datetime for shadow calculation
            height_column: Column name containing building heights

        Returns:
            GeoDataFrame with shadow polygons
        """
        from .sun_path_calculator import SunPathCalculator
        from .shadow_polygon import ShadowPolygonCalculator

        # Calculate sun position
        sun_calc = SunPathCalculator(self.latitude, self.longitude)
        sun_pos = sun_calc.calculate_sun_position(timestamp)

        # Calculate shadow polygons
        shadow_calc = ShadowPolygonCalculator(crs=buildings_gdf.crs)
        shadow_gdf = shadow_calc.create_shadow_polygons_batch(
            buildings_gdf,
            sun_pos['azimuth'],
            sun_pos['elevation'],
            height_column
        )

        return shadow_gdf

    def calculate_3d_shadow_series(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        timestamps: List[datetime],
        height_column: str = 'height',
        parallel: bool = False
    ) -> Dict[datetime, gpd.GeoDataFrame]:
        """
        Calculate 3D shadows for multiple timestamps.

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            timestamps: List of datetime objects
            height_column: Column name containing building heights
            parallel: Use parallel processing if available

        Returns:
            Dictionary mapping timestamp to shadow GeoDataFrame
        """
        results = {}

        if parallel and len(timestamps) > 1:
            # Parallel processing
            from concurrent.futures import ProcessPoolExecutor, as_completed

            with ProcessPoolExecutor() as executor:
                future_to_timestamp = {
                    executor.submit(
                        self.calculate_3d_shadow,
                        buildings_gdf,
                        ts,
                        height_column
                    ): ts for ts in timestamps
                }

                for future in as_completed(future_to_timestamp):
                    timestamp = future_to_timestamp[future]
                    try:
                        shadow_gdf = future.result()
                        results[timestamp] = shadow_gdf
                    except Exception as e:
                        print(f"Error calculating shadow for {timestamp}: {e}")
                        results[timestamp] = gpd.GeoDataFrame()
        else:
            # Sequential processing
            for timestamp in timestamps:
                shadow_gdf = self.calculate_3d_shadow(
                    buildings_gdf,
                    timestamp,
                    height_column
                )
                results[timestamp] = shadow_gdf

        return results

    def analyze_shadow_height_variation(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        timestamp: datetime,
        height_column: str = 'height'
    ) -> pd.DataFrame:
        """
        Analyze how building height affects shadow area.

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            timestamp: Datetime for analysis
            height_column: Column name containing building heights

        Returns:
            DataFrame with building ID, height, and shadow area
        """
        results = []

        for idx, row in buildings_gdf.iterrows():
            # Create single-building GeoDataFrame
            single_building = gpd.GeoDataFrame(
                [row],
                geometry='geometry',
                crs=buildings_gdf.crs
            )

            # Calculate shadow
            shadow_gdf = self.calculate_3d_shadow(
                single_building,
                timestamp,
                height_column
            )

            # Calculate shadow area
            if len(shadow_gdf) > 0:
                shadow_area = shadow_gdf.unary_union.area
            else:
                shadow_area = 0

            results.append({
                'building_id': idx,
                'height': row[height_column],
                'building_area': row.geometry.area,
                'shadow_area': shadow_area,
                'shadow_to_building_ratio': shadow_area / row.geometry.area if row.geometry.area > 0 else 0
            })

        return pd.DataFrame(results)

    def optimize_pv_layout_for_shadows(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        available_area: Polygon,
        timestamps: List[datetime],
        height_column: str = 'height',
        shadow_threshold: float = 0.1
    ) -> Dict[str, Union[Polygon, float]]:
        """
        Identify optimal PV placement areas with minimal shading.

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            available_area: Total available area for PV installation
            timestamps: List of datetimes for analysis
            height_column: Column name containing building heights
            shadow_threshold: Maximum acceptable shadow fraction (0-1)

        Returns:
            Dictionary with optimal area polygon and statistics
        """
        from shapely.ops import unary_union

        # Calculate shadows for all timestamps
        all_shadows = []
        for timestamp in timestamps:
            shadow_gdf = self.calculate_3d_shadow(
                buildings_gdf,
                timestamp,
                height_column
            )
            if len(shadow_gdf) > 0:
                all_shadows.append(shadow_gdf.unary_union)

        # Combine all shadows
        if len(all_shadows) > 0:
            combined_shadows = unary_union(all_shadows)
        else:
            combined_shadows = Polygon()

        # Calculate shadow-free area
        shadow_free_area = available_area.difference(combined_shadows)

        # Calculate statistics
        total_area = available_area.area
        shadow_free_area_value = shadow_free_area.area
        shadow_fraction = 1 - (shadow_free_area_value / total_area) if total_area > 0 else 1

        return {
            'optimal_area': shadow_free_area,
            'optimal_area_size': shadow_free_area_value,
            'total_available_area': total_area,
            'shadow_fraction': shadow_fraction,
            'meets_threshold': shadow_fraction <= shadow_threshold,
            'combined_shadow_geometry': combined_shadows
        }

    def export_3d_shadow_animation_data(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        timestamps: List[datetime],
        output_path: str,
        height_column: str = 'height'
    ):
        """
        Export shadow data for 3D animation.

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            timestamps: List of datetime objects
            output_path: Path to output file (JSON format)
            height_column: Column name containing building heights
        """
        import json

        animation_data = {
            'location': {
                'latitude': self.latitude,
                'longitude': self.longitude,
                'timezone': self.timezone
            },
            'buildings': [],
            'shadows': []
        }

        # Add building data
        for idx, row in buildings_gdf.iterrows():
            coords = list(row.geometry.exterior.coords)
            animation_data['buildings'].append({
                'id': str(idx),
                'height': float(row[height_column]),
                'footprint': [[float(x), float(y)] for x, y in coords]
            })

        # Add shadow data for each timestamp
        for timestamp in timestamps:
            shadow_gdf = self.calculate_3d_shadow(
                buildings_gdf,
                timestamp,
                height_column
            )

            shadows_at_time = []
            for idx, row in shadow_gdf.iterrows():
                if row.geometry is not None and not row.geometry.is_empty:
                    coords = list(row.geometry.exterior.coords)
                    shadows_at_time.append({
                        'building_id': str(row.get('building_id', idx)),
                        'polygon': [[float(x), float(y)] for x, y in coords]
                    })

            animation_data['shadows'].append({
                'timestamp': timestamp.isoformat(),
                'polygons': shadows_at_time
            })

        # Export to JSON
        with open(output_path, 'w') as f:
            json.dump(animation_data, f, indent=2)

    def get_shadow_casting_buildings(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        pv_area: Polygon,
        timestamp: datetime,
        height_column: str = 'height'
    ) -> gpd.GeoDataFrame:
        """
        Identify which buildings cast shadows on the PV area.

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            pv_area: PV installation area polygon
            timestamp: Datetime for analysis
            height_column: Column name containing building heights

        Returns:
            GeoDataFrame with buildings that cast shadows on PV area
        """
        # Calculate shadows
        shadow_gdf = self.calculate_3d_shadow(
            buildings_gdf,
            timestamp,
            height_column
        )

        # Find buildings whose shadows intersect PV area
        shadow_casting_ids = []
        for idx, row in shadow_gdf.iterrows():
            if row.geometry.intersects(pv_area):
                building_id = row.get('building_id', idx)
                shadow_casting_ids.append(building_id)

        # Filter buildings
        shadow_casting_buildings = buildings_gdf[
            buildings_gdf.index.isin(shadow_casting_ids)
        ].copy()

        return shadow_casting_buildings

    def is_pybdshadow_available(self) -> bool:
        """
        Check if pybdshadow is available.

        Returns:
            True if pybdshadow is installed and available
        """
        return self.pybdshadow_available
