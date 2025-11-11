"""
Layout Generator Module for automated PV array layout generation.

This module generates optimized solar panel layouts considering:
- Site boundaries and constraints
- Module orientation (portrait/landscape/tilted)
- Row spacing based on GCR
- Tilt angle implementation
- Obstacle avoidance
- Access requirements
"""

from typing import Dict, List, Optional, Tuple, Any
import numpy as np
from shapely.geometry import (
    Polygon, Point, LineString, MultiPolygon, box
)
from shapely.ops import unary_union
import math


class LayoutGenerator:
    """
    Generator class for creating solar PV array layouts.

    Handles automated placement of modules in rows with proper
    spacing, orientation, and tilt considerations.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Layout Generator with configuration.

        Args:
            config: Configuration dictionary with module and layout parameters
        """
        self.config = config
        self.module_dims = config.get('module_dimensions', {})
        self.tilt_angle = config.get('tilt_angle', 15.0)
        self.gcr = config.get('row_spacing_gcr', 0.4)
        self.orientation = config.get('orientation', 'landscape')
        self.setback = config.get('setback_distances', {})

    def generate(
        self,
        site_boundary: List[Tuple[float, float]],
        obstacles: Optional[List[Dict]] = None,
        target_capacity: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Generate solar array layout for given site.

        Args:
            site_boundary: List of (x, y) coordinates defining site
            obstacles: Optional list of obstacles to avoid
            target_capacity: Optional target system capacity in kW

        Returns:
            Dictionary containing:
                - modules: List of module placements
                - rows: List of row information
                - total_capacity_kw: Total system capacity
                - layout_area_m2: Area used for layout
        """
        # Create site polygon
        site_polygon = Polygon(site_boundary)

        # Apply setbacks
        working_area = self._apply_setbacks(site_polygon)

        # Process obstacles
        obstacle_polygons = self._process_obstacles(obstacles)

        # Subtract obstacles from working area
        if obstacle_polygons:
            working_area = working_area.difference(unary_union(obstacle_polygons))

        # Calculate module dimensions based on orientation
        module_width, module_length = self._get_oriented_dimensions()

        # Calculate row spacing
        row_spacing = self._calculate_row_spacing(module_length)

        # Generate module grid
        modules = self._generate_module_grid(
            working_area,
            module_width,
            module_length,
            row_spacing,
            obstacle_polygons
        )

        # Calculate capacity
        module_power_kw = self.config.get('module_power_kw', 0.4)
        total_capacity = len(modules) * module_power_kw

        # Organize into rows
        rows = self._organize_into_rows(modules, row_spacing)

        return {
            'modules': modules,
            'rows': rows,
            'total_capacity_kw': total_capacity,
            'layout_area_m2': working_area.area,
            'site_boundary': site_boundary,
            'module_count': len(modules),
            'row_count': len(rows)
        }

    def _apply_setbacks(self, site_polygon: Polygon) -> Polygon:
        """Apply perimeter setback to site boundary."""
        setback_distance = self.setback.get('perimeter', 5.0)

        # Buffer inward (negative buffer)
        setback_polygon = site_polygon.buffer(-setback_distance)

        # Ensure result is valid
        if not setback_polygon.is_valid or setback_polygon.is_empty:
            # If setback is too large, use original polygon
            return site_polygon

        return setback_polygon

    def _process_obstacles(
        self, obstacles: Optional[List[Dict]]
    ) -> List[Polygon]:
        """Convert obstacle definitions to Shapely polygons."""
        if not obstacles:
            return []

        obstacle_polygons = []
        for obstacle in obstacles:
            if obstacle.get('type') == 'circle':
                center = obstacle['center']
                radius = obstacle['radius']
                # Create circular buffer
                point = Point(center)
                circle = point.buffer(radius)
                obstacle_polygons.append(circle)
            elif obstacle.get('type') == 'polygon':
                points = obstacle['points']
                polygon = Polygon(points)
                if polygon.is_valid:
                    obstacle_polygons.append(polygon)

        return obstacle_polygons

    def _get_oriented_dimensions(self) -> Tuple[float, float]:
        """
        Get module dimensions based on orientation.

        Returns:
            Tuple of (width, length) in meters
        """
        base_length = self.module_dims.get('length', 2.0)
        base_width = self.module_dims.get('width', 1.0)

        if self.orientation == 'portrait':
            return base_width, base_length
        elif self.orientation == 'landscape':
            return base_length, base_width
        else:  # tilted - use landscape as default
            return base_length, base_width

    def _calculate_row_spacing(self, module_length: float) -> float:
        """
        Calculate row-to-row spacing based on GCR and tilt angle.

        Args:
            module_length: Length of module in the tilt direction

        Returns:
            Row spacing in meters
        """
        # Calculate projected length with tilt
        tilt_rad = math.radians(self.tilt_angle)
        projected_length = module_length * math.cos(tilt_rad)

        # Calculate spacing based on GCR
        # GCR = projected_length / row_spacing
        if self.gcr > 0:
            row_spacing = projected_length / self.gcr
        else:
            row_spacing = projected_length * 3  # Default spacing

        return row_spacing

    def _generate_module_grid(
        self,
        working_area: Polygon,
        module_width: float,
        module_length: float,
        row_spacing: float,
        obstacles: List[Polygon]
    ) -> List[Dict[str, Any]]:
        """
        Generate grid of modules within working area.

        Args:
            working_area: Polygon defining available area
            module_width: Module width in meters
            module_length: Module length in meters
            row_spacing: Spacing between rows in meters
            obstacles: List of obstacle polygons

        Returns:
            List of module dictionaries with position and properties
        """
        modules = []

        # Get bounding box of working area
        minx, miny, maxx, maxy = working_area.bounds

        # Calculate number of rows and modules per row
        spacing_between_modules = 0.05  # 5cm gap between modules

        # Generate rows
        current_y = miny + module_length / 2
        row_id = 0

        while current_y + module_length / 2 <= maxy:
            # Generate modules in current row
            current_x = minx + module_width / 2

            while current_x + module_width / 2 <= maxx:
                # Create module rectangle
                module_box = box(
                    current_x - module_width / 2,
                    current_y - module_length / 2,
                    current_x + module_width / 2,
                    current_y + module_length / 2
                )

                # Check if module is within working area
                if working_area.contains(module_box.centroid):
                    # Check if module intersects with any obstacles
                    intersects_obstacle = False
                    if obstacles:
                        for obstacle in obstacles:
                            if module_box.intersects(obstacle):
                                intersects_obstacle = True
                                break

                    if not intersects_obstacle:
                        # Add module
                        module = {
                            'id': len(modules),
                            'position': (current_x, current_y),
                            'width': module_width,
                            'length': module_length,
                            'rotation': 0.0,
                            'tilt_angle': self.tilt_angle,
                            'row_id': row_id,
                            'orientation': self.orientation,
                            'corners': [
                                (current_x - module_width/2, current_y - module_length/2),
                                (current_x + module_width/2, current_y - module_length/2),
                                (current_x + module_width/2, current_y + module_length/2),
                                (current_x - module_width/2, current_y + module_length/2)
                            ]
                        }
                        modules.append(module)

                current_x += module_width + spacing_between_modules

            current_y += row_spacing
            row_id += 1

        return modules

    def _organize_into_rows(
        self, modules: List[Dict[str, Any]], row_spacing: float
    ) -> List[Dict[str, Any]]:
        """
        Organize modules into row structures.

        Args:
            modules: List of module dictionaries
            row_spacing: Spacing between rows

        Returns:
            List of row dictionaries
        """
        # Group modules by row_id
        rows_dict = {}
        for module in modules:
            row_id = module['row_id']
            if row_id not in rows_dict:
                rows_dict[row_id] = []
            rows_dict[row_id].append(module)

        # Create row structures
        rows = []
        for row_id, row_modules in sorted(rows_dict.items()):
            if not row_modules:
                continue

            # Calculate row center
            avg_y = np.mean([m['position'][1] for m in row_modules])
            min_x = min([m['position'][0] for m in row_modules])
            max_x = max([m['position'][0] for m in row_modules])

            row = {
                'id': row_id,
                'module_count': len(row_modules),
                'module_ids': [m['id'] for m in row_modules],
                'center_y': avg_y,
                'start_x': min_x,
                'end_x': max_x,
                'length': max_x - min_x,
                'spacing_to_next': row_spacing
            }
            rows.append(row)

        return rows

    def visualize_layout(
        self, layout: Dict[str, Any], show_grid: bool = True
    ) -> Dict[str, Any]:
        """
        Generate visualization data for layout.

        Args:
            layout: Layout dictionary from generate()
            show_grid: Whether to show grid lines

        Returns:
            Dictionary with visualization elements
        """
        viz_data = {
            'site_boundary': layout['site_boundary'],
            'modules': [],
            'rows': [],
            'stats': {
                'module_count': layout['module_count'],
                'total_capacity_kw': layout['total_capacity_kw'],
                'row_count': layout['row_count']
            }
        }

        # Format modules for visualization
        for module in layout['modules']:
            viz_data['modules'].append({
                'corners': module['corners'],
                'id': module['id'],
                'row_id': module['row_id']
            })

        # Format rows for visualization
        for row in layout['rows']:
            viz_data['rows'].append({
                'y_position': row['center_y'],
                'start_x': row['start_x'],
                'end_x': row['end_x'],
                'module_count': row['module_count']
            })

        return viz_data

    def calculate_shading_setback(
        self, module_length: float, tilt_angle: float, solar_noon_altitude: float
    ) -> float:
        """
        Calculate minimum row spacing to avoid inter-row shading at solar noon.

        Args:
            module_length: Module length in tilt direction (meters)
            tilt_angle: Module tilt angle (degrees)
            solar_noon_altitude: Sun altitude at solar noon (degrees)

        Returns:
            Minimum spacing in meters
        """
        tilt_rad = math.radians(tilt_angle)
        altitude_rad = math.radians(solar_noon_altitude)

        # Height of module at highest point
        module_height = module_length * math.sin(tilt_rad)

        # Shadow length
        if altitude_rad > 0:
            shadow_length = module_height / math.tan(altitude_rad)
        else:
            shadow_length = float('inf')

        # Add module projected length
        projected_length = module_length * math.cos(tilt_rad)

        return shadow_length + projected_length

    def generate_foundation_points(
        self, layout: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Generate foundation/mounting point locations for modules.

        Args:
            layout: Layout dictionary from generate()

        Returns:
            List of foundation point dictionaries
        """
        foundation_points = []

        for module in layout['modules']:
            # Typically 4 mounting points per module (at corners)
            for i, corner in enumerate(module['corners']):
                foundation = {
                    'id': f"F-{module['id']}-{i}",
                    'module_id': module['id'],
                    'position': corner,
                    'type': 'corner_mount',
                    'depth': 1.5,  # meters
                    'diameter': 0.2  # meters
                }
                foundation_points.append(foundation)

        return foundation_points
