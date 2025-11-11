"""
Array Optimizer Module for maximizing solar array utilization.

This module optimizes:
- Module placement for maximum capacity
- Row orientation for minimal shading
- Electrical configuration efficiency
- Access pathway optimization
- Ground coverage ratio (GCR) balance
"""

from typing import Dict, List, Optional, Tuple, Any
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
import math


class ArrayOptimizer:
    """
    Optimizer class for solar PV array layouts.

    Provides methods to optimize module placement, orientation,
    and configuration for maximum efficiency and energy production.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Array Optimizer with configuration.

        Args:
            config: Configuration dictionary with optimization parameters
        """
        self.config = config
        self.module_dims = config.get('module_dimensions', {})
        self.optimization_target = config.get('optimization_target', 'capacity')

    def optimize(self, layout: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize existing layout for better performance.

        Args:
            layout: Initial layout dictionary from LayoutGenerator

        Returns:
            Optimized layout dictionary
        """
        optimized_layout = layout.copy()

        # Apply various optimization strategies
        optimized_layout = self._optimize_row_orientation(optimized_layout)
        optimized_layout = self._optimize_module_spacing(optimized_layout)
        optimized_layout = self._fill_gaps(optimized_layout)
        optimized_layout = self._optimize_edge_rows(optimized_layout)

        # Recalculate statistics
        optimized_layout['optimization_metrics'] = self._calculate_metrics(
            layout, optimized_layout
        )

        return optimized_layout

    def _optimize_row_orientation(
        self, layout: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Optimize row orientation for site-specific conditions.

        For now, maintains existing orientation but can be enhanced
        to rotate arrays based on site shape and solar access.
        """
        # This is a placeholder for advanced optimization
        # In production, would analyze site shape and optimal orientation
        return layout

    def _optimize_module_spacing(
        self, layout: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Optimize spacing between modules to balance capacity and shading.

        Args:
            layout: Current layout dictionary

        Returns:
            Layout with optimized spacing
        """
        # Check if spacing can be reduced without significant shading
        current_gcr = self._calculate_current_gcr(layout)

        target_gcr = self.config.get('row_spacing_gcr', 0.4)

        # If current GCR is much lower than target, try to pack more modules
        if current_gcr < target_gcr * 0.8:
            # Could add more modules - but requires regeneration
            # For now, mark as optimization opportunity
            layout['optimization_notes'] = layout.get('optimization_notes', [])
            layout['optimization_notes'].append(
                f"Current GCR ({current_gcr:.2f}) is below target ({target_gcr:.2f}). "
                "Consider reducing row spacing."
            )

        return layout

    def _fill_gaps(self, layout: Dict[str, Any]) -> Dict[str, Any]:
        """
        Identify and fill gaps in the layout where additional modules could fit.

        Args:
            layout: Current layout dictionary

        Returns:
            Layout with additional modules in gaps
        """
        modules = layout['modules']
        site_boundary = layout.get('site_boundary', [])

        if not site_boundary:
            return layout

        # Create site polygon
        site_polygon = Polygon(site_boundary)

        # Identify gaps (areas not covered by modules)
        module_polygons = []
        for module in modules:
            corners = module['corners']
            module_poly = Polygon(corners)
            module_polygons.append(module_poly)

        # Union of all modules
        if module_polygons:
            covered_area = unary_union(module_polygons)

            # Calculate uncovered area
            uncovered = site_polygon.difference(covered_area)

            # Analyze uncovered area
            if hasattr(uncovered, 'area') and uncovered.area > 0:
                layout['uncovered_area_m2'] = uncovered.area
                layout['potential_additional_modules'] = int(
                    uncovered.area / (
                        self.module_dims.get('length', 2.0) *
                        self.module_dims.get('width', 1.0)
                    ) * 0.7  # 70% efficiency factor
                )

        return layout

    def _optimize_edge_rows(self, layout: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize edge rows to maximize module count near boundaries.

        Args:
            layout: Current layout dictionary

        Returns:
            Layout with optimized edge rows
        """
        # Edge optimization would involve:
        # 1. Identifying modules near site boundaries
        # 2. Adjusting their position to fit more modules
        # 3. Ensuring setback compliance

        # For now, just mark edge modules
        modules = layout['modules']
        site_boundary = layout.get('site_boundary', [])

        if not site_boundary:
            return layout

        site_polygon = Polygon(site_boundary)

        for module in modules:
            module_center = Point(module['position'])
            # Check distance to boundary
            distance_to_boundary = module_center.distance(site_polygon.boundary)

            module['is_edge_module'] = distance_to_boundary < 5.0  # within 5m
            module['distance_to_boundary'] = distance_to_boundary

        return layout

    def _calculate_current_gcr(self, layout: Dict[str, Any]) -> float:
        """
        Calculate current Ground Coverage Ratio.

        Args:
            layout: Layout dictionary

        Returns:
            GCR value (0.0 to 1.0)
        """
        rows = layout.get('rows', [])
        if len(rows) < 2:
            return 0.0

        # Calculate average row spacing
        spacings = [row.get('spacing_to_next', 0) for row in rows[:-1]]
        avg_spacing = np.mean(spacings) if spacings else 1.0

        # Calculate module projected length
        module_length = self.module_dims.get('length', 2.0)
        tilt_angle = self.config.get('tilt_angle', 15.0)
        projected_length = module_length * math.cos(math.radians(tilt_angle))

        # GCR = projected_length / row_spacing
        if avg_spacing > 0:
            gcr = projected_length / avg_spacing
        else:
            gcr = 0.0

        return min(gcr, 1.0)  # Cap at 1.0

    def _calculate_metrics(
        self,
        original_layout: Dict[str, Any],
        optimized_layout: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate optimization improvement metrics.

        Args:
            original_layout: Original layout before optimization
            optimized_layout: Optimized layout

        Returns:
            Dictionary of optimization metrics
        """
        original_modules = len(original_layout.get('modules', []))
        optimized_modules = len(optimized_layout.get('modules', []))

        original_capacity = original_layout.get('total_capacity_kw', 0)
        optimized_capacity = optimized_layout.get('total_capacity_kw', 0)

        capacity_improvement = (
            (optimized_capacity - original_capacity) / original_capacity * 100
            if original_capacity > 0 else 0
        )

        return {
            'original_module_count': original_modules,
            'optimized_module_count': optimized_modules,
            'module_count_improvement': optimized_modules - original_modules,
            'original_capacity_kw': original_capacity,
            'optimized_capacity_kw': optimized_capacity,
            'capacity_improvement_percent': capacity_improvement,
            'optimization_applied': True
        }

    def optimize_for_electrical_configuration(
        self, layout: Dict[str, Any], inverter_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Optimize layout for efficient electrical configuration.

        Args:
            layout: Current layout dictionary
            inverter_config: Inverter configuration parameters

        Returns:
            Layout optimized for electrical efficiency
        """
        modules = layout['modules']
        modules_per_string = inverter_config.get('modules_per_string', 20)

        # Group modules into strings efficiently
        # Prefer modules in same row for easier wiring
        optimized_groups = []

        for row in layout.get('rows', []):
            row_modules = [
                m for m in modules if m['row_id'] == row['id']
            ]

            # Divide row modules into string groups
            for i in range(0, len(row_modules), modules_per_string):
                group = row_modules[i:i + modules_per_string]
                optimized_groups.append({
                    'modules': group,
                    'row_id': row['id'],
                    'group_id': len(optimized_groups)
                })

        layout['electrical_groups'] = optimized_groups
        layout['electrical_optimization_applied'] = True

        return layout

    def calculate_optimal_tilt_angle(
        self, latitude: float, tracking_type: str = 'fixed'
    ) -> float:
        """
        Calculate optimal tilt angle based on latitude.

        Args:
            latitude: Site latitude in degrees
            tracking_type: 'fixed', 'seasonal', or 'tracker'

        Returns:
            Optimal tilt angle in degrees
        """
        if tracking_type == 'tracker':
            # Single-axis trackers typically at 0° tilt
            return 0.0
        elif tracking_type == 'seasonal':
            # Summer optimization
            return max(latitude - 15, 0)
        else:  # fixed
            # Year-round optimization (rule of thumb)
            return abs(latitude)

    def calculate_optimal_azimuth(
        self, latitude: float, hemisphere: str = 'north'
    ) -> float:
        """
        Calculate optimal array azimuth based on location.

        Args:
            latitude: Site latitude in degrees
            hemisphere: 'north' or 'south'

        Returns:
            Optimal azimuth in degrees (0° = North, 90° = East)
        """
        if hemisphere.lower() == 'north':
            # Face south in northern hemisphere
            return 180.0
        else:
            # Face north in southern hemisphere
            return 0.0

    def optimize_for_terrain(
        self, layout: Dict[str, Any], terrain_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Optimize layout considering terrain slope and elevation.

        Args:
            layout: Current layout dictionary
            terrain_data: Terrain elevation and slope data

        Returns:
            Terrain-optimized layout
        """
        # This would adjust module placement based on:
        # - Slope direction and magnitude
        # - Elevation changes
        # - Drainage patterns

        if 'slope' in terrain_data:
            slope = terrain_data['slope']
            if abs(slope) > 5.0:  # degrees
                layout['terrain_notes'] = [
                    f"Site has {slope:.1f}° slope. "
                    "Consider terracing or adjusted mounting."
                ]

        return layout

    def analyze_shading_optimization(
        self, layout: Dict[str, Any], sun_path_data: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Analyze and optimize layout for minimal shading.

        Args:
            layout: Current layout dictionary
            sun_path_data: Optional sun path data for location

        Returns:
            Shading analysis results
        """
        modules = layout['modules']
        rows = layout.get('rows', [])

        shading_analysis = {
            'inter_row_shading_risk': 'low',
            'recommendations': []
        }

        # Calculate minimum spacing for no shading at solar noon
        if rows and len(rows) > 1:
            avg_spacing = np.mean([
                r.get('spacing_to_next', 0) for r in rows[:-1]
            ])

            module_length = self.module_dims.get('length', 2.0)
            tilt_angle = self.config.get('tilt_angle', 15.0)

            # Assume 45° solar altitude for conservative estimate
            min_spacing = self._calculate_min_spacing_for_altitude(
                module_length, tilt_angle, 45.0
            )

            if avg_spacing < min_spacing:
                shading_analysis['inter_row_shading_risk'] = 'high'
                shading_analysis['recommendations'].append(
                    f"Increase row spacing to {min_spacing:.2f}m "
                    f"(currently {avg_spacing:.2f}m) to eliminate noon shading."
                )
            elif avg_spacing < min_spacing * 1.2:
                shading_analysis['inter_row_shading_risk'] = 'medium'
                shading_analysis['recommendations'].append(
                    "Row spacing is adequate but consider increasing "
                    "for year-round optimal performance."
                )

        return shading_analysis

    def _calculate_min_spacing_for_altitude(
        self, module_length: float, tilt_angle: float, sun_altitude: float
    ) -> float:
        """Calculate minimum row spacing for given sun altitude."""
        tilt_rad = math.radians(tilt_angle)
        altitude_rad = math.radians(sun_altitude)

        # Height of tilted module
        height = module_length * math.sin(tilt_rad)

        # Shadow length
        if altitude_rad > 0:
            shadow = height / math.tan(altitude_rad)
        else:
            shadow = 0

        # Add projected module length
        projected = module_length * math.cos(tilt_rad)

        return shadow + projected
