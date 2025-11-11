"""
Elevation Generator Module for technical drawings and diagrams.

This module generates:
- Elevation views (front, side, rear)
- Section views
- Single line electrical diagrams
- Detail drawings
- Foundation details
"""

from typing import Dict, List, Optional, Tuple, Any
import numpy as np
import math


class ElevationGenerator:
    """
    Generator class for elevation views and technical drawings.

    Creates standardized engineering drawings including elevations,
    sections, and electrical single line diagrams.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Elevation Generator with configuration.

        Args:
            config: Configuration dictionary with drawing parameters
        """
        self.config = config
        self.module_dims = config.get('module_dimensions', {})
        self.tilt_angle = config.get('tilt_angle', 15.0)
        self.drawing_scale = config.get('drawing_scale', 100)  # 1:100

    def generate_elevations(self, layout: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate elevation views for the solar array.

        Args:
            layout: Layout dictionary from LayoutGenerator

        Returns:
            Dictionary containing elevation view data:
                - front_elevation: Front view
                - side_elevation: Side view
                - section: Section cut view
        """
        elevations = {}

        # Generate front elevation (looking at row from front)
        elevations['front_elevation'] = self._generate_front_elevation(layout)

        # Generate side elevation (looking along the row)
        elevations['side_elevation'] = self._generate_side_elevation(layout)

        # Generate section view (cut through array)
        elevations['section'] = self._generate_section_view(layout)

        return elevations

    def _generate_front_elevation(
        self, layout: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate front elevation view showing tilted modules.

        Args:
            layout: Layout dictionary

        Returns:
            Front elevation data dictionary
        """
        module_length = self.module_dims.get('length', 2.0)
        module_width = self.module_dims.get('width', 1.0)
        tilt_rad = math.radians(self.tilt_angle)

        # Calculate dimensions
        module_height = module_length * math.sin(tilt_rad)
        module_base = module_length * math.cos(tilt_rad)

        # Get a representative row
        rows = layout.get('rows', [])
        if not rows:
            return {}

        row = rows[0]
        module_count = row.get('module_count', 0)

        # Generate line data for drawing
        lines = []

        # Draw multiple modules in row (front view)
        x_offset = 0
        for i in range(min(module_count, 10)):  # Limit to 10 modules for clarity
            # Module outline
            lines.extend([
                # Bottom edge
                [(x_offset, 0), (x_offset + module_width, 0)],
                # Left edge
                [(x_offset, 0), (x_offset, module_height)],
                # Top edge
                [(x_offset, module_height), (x_offset + module_width, module_height)],
                # Right edge
                [(x_offset + module_width, 0), (x_offset + module_width, module_height)]
            ])

            x_offset += module_width + 0.05  # Small gap

        # Add ground line
        lines.append([(-1, -0.5), (x_offset + 1, -0.5)])

        # Add dimensions
        dimensions = [
            {
                'type': 'vertical',
                'position': (x_offset + 0.5, module_height / 2),
                'value': module_height,
                'label': f'Module Height: {module_height:.2f}m'
            },
            {
                'type': 'horizontal',
                'position': (module_width / 2, module_height + 0.5),
                'value': module_width,
                'label': f'Module Width: {module_width:.2f}m'
            }
        ]

        return {
            'view_type': 'front_elevation',
            'title': 'Front Elevation - Solar Array',
            'scale': f'1:{self.drawing_scale}',
            'lines': lines,
            'dimensions': dimensions,
            'width': x_offset,
            'height': module_height + 2,
            'x_offset': 0,
            'notes': [
                f'Module tilt: {self.tilt_angle}°',
                f'Modules shown: {min(module_count, 10)} of {module_count}'
            ]
        }

    def _generate_side_elevation(
        self, layout: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate side elevation view showing row spacing.

        Args:
            layout: Layout dictionary

        Returns:
            Side elevation data dictionary
        """
        module_length = self.module_dims.get('length', 2.0)
        tilt_rad = math.radians(self.tilt_angle)

        # Calculate dimensions
        module_height = module_length * math.sin(tilt_rad)
        module_base = module_length * math.cos(tilt_rad)

        # Get row spacing
        rows = layout.get('rows', [])
        if len(rows) < 2:
            row_spacing = module_base * 2
        else:
            row_spacing = rows[0].get('spacing_to_next', module_base * 2)

        # Generate line data
        lines = []

        # Draw 3-4 rows in side view
        num_rows_to_show = min(len(rows), 4)
        x_offset = 0

        for i in range(num_rows_to_show):
            # Module profile (tilted rectangle from side)
            lines.extend([
                # Base line
                [(x_offset, 0), (x_offset + module_base, 0)],
                # Vertical rise
                [(x_offset, 0), (x_offset, module_height)],
                # Top line (parallel to base)
                [(x_offset, module_height), (x_offset + module_base, module_height)],
                # Angled face
                [(x_offset + module_base, 0), (x_offset + module_base, module_height)]
            ])

            # Mounting structure (simplified)
            # Front leg
            lines.append([(x_offset, 0), (x_offset, -0.5)])
            # Rear leg
            lines.append([(x_offset + module_base, 0), (x_offset + module_base, -0.5)])

            x_offset += row_spacing

        # Add ground line
        lines.append([(-1, -0.5), (x_offset + 1, -0.5)])

        # Add shadow lines (optional, for visualization)
        shadow_length = module_height / math.tan(math.radians(45))  # 45° sun angle
        for i in range(num_rows_to_show):
            shadow_x = i * row_spacing
            lines.append([
                (shadow_x, 0),
                (shadow_x + module_base + shadow_length, 0)
            ])

        # Add dimensions
        dimensions = [
            {
                'type': 'horizontal',
                'position': (row_spacing / 2, -1.5),
                'value': row_spacing,
                'label': f'Row Spacing: {row_spacing:.2f}m'
            },
            {
                'type': 'horizontal',
                'position': (module_base / 2, module_height + 0.5),
                'value': module_base,
                'label': f'Module Base: {module_base:.2f}m'
            },
            {
                'type': 'vertical',
                'position': (-0.5, module_height / 2),
                'value': module_height,
                'label': f'Height: {module_height:.2f}m'
            }
        ]

        return {
            'view_type': 'side_elevation',
            'title': 'Side Elevation - Solar Array',
            'scale': f'1:{self.drawing_scale}',
            'lines': lines,
            'dimensions': dimensions,
            'width': x_offset,
            'height': module_height + 2,
            'x_offset': 100,  # Offset from front elevation
            'notes': [
                f'Tilt angle: {self.tilt_angle}°',
                f'GCR: {module_base / row_spacing:.2f}',
                f'Rows shown: {num_rows_to_show} of {len(rows)}'
            ]
        }

    def _generate_section_view(
        self, layout: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate section cut view through array.

        Args:
            layout: Layout dictionary

        Returns:
            Section view data dictionary
        """
        module_length = self.module_dims.get('length', 2.0)
        module_thickness = self.module_dims.get('thickness', 0.04)
        tilt_rad = math.radians(self.tilt_angle)

        # Calculate dimensions
        module_height = module_length * math.sin(tilt_rad)
        module_base = module_length * math.cos(tilt_rad)

        lines = []

        # Show single module cross-section
        x_offset = 0
        y_offset = 0

        # Module cross-section (showing thickness)
        # Bottom surface
        bottom_points = [
            (x_offset, y_offset),
            (x_offset + module_base, y_offset)
        ]
        lines.append(bottom_points)

        # Top surface (offset by thickness perpendicular to tilt)
        thickness_x = module_thickness * math.sin(tilt_rad)
        thickness_y = module_thickness * math.cos(tilt_rad)

        top_points = [
            (x_offset - thickness_x, y_offset + thickness_y),
            (x_offset + module_base - thickness_x, y_offset + thickness_y)
        ]
        lines.append(top_points)

        # Connect ends
        lines.append([bottom_points[0], top_points[0]])
        lines.append([bottom_points[1], top_points[1]])

        # Mounting rail (simplified)
        rail_width = 0.1
        rail_height = 0.05
        rails = [
            # Front rail
            (x_offset + 0.2, y_offset - rail_height),
            # Rear rail
            (x_offset + module_base - 0.2, y_offset - rail_height)
        ]

        for rail_x, rail_y in rails:
            lines.extend([
                [(rail_x - rail_width/2, rail_y), (rail_x + rail_width/2, rail_y)],
                [(rail_x - rail_width/2, rail_y), (rail_x - rail_width/2, y_offset)],
                [(rail_x + rail_width/2, rail_y), (rail_x + rail_width/2, y_offset)]
            ])

        # Foundation posts
        post_depth = 1.5
        for rail_x, _ in rails:
            lines.append([
                (rail_x, y_offset - rail_height),
                (rail_x, y_offset - rail_height - post_depth)
            ])

        # Ground line
        lines.append([
            (x_offset - 1, y_offset - rail_height),
            (x_offset + module_base + 1, y_offset - rail_height)
        ])

        # Dimensions
        dimensions = [
            {
                'type': 'angular',
                'position': (module_base / 2, y_offset + 1),
                'value': self.tilt_angle,
                'label': f'Tilt: {self.tilt_angle}°'
            },
            {
                'type': 'vertical',
                'position': (x_offset + module_base + 0.5, y_offset - post_depth / 2),
                'value': post_depth,
                'label': f'Foundation Depth: {post_depth:.2f}m'
            }
        ]

        return {
            'view_type': 'section',
            'title': 'Section A-A - Module Mounting Detail',
            'scale': f'1:20',  # More detailed scale
            'lines': lines,
            'dimensions': dimensions,
            'width': module_base + 2,
            'height': module_height + post_depth + 2,
            'x_offset': 200,  # Offset from other views
            'notes': [
                'Typical mounting detail',
                f'Module thickness: {module_thickness * 1000:.0f}mm',
                'Foundation type: Driven pile'
            ]
        }

    def generate_single_line_diagram(
        self, layout: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate electrical single line diagram.

        Args:
            layout: Layout dictionary with electrical design

        Returns:
            Single line diagram data dictionary
        """
        strings = layout.get('strings', {}).get('strings', [])
        inverters = layout.get('strings', {}).get('inverters', [])
        combiners = layout.get('strings', {}).get('combiners', [])

        # Calculate layout for SLD
        sld_height = 50
        sld_width = 100

        components = []
        connections = []

        # Y positions for different equipment levels
        module_y = 10
        combiner_y = 25
        inverter_y = 40
        grid_y = 50

        # Module/String level
        x_spacing = 10
        current_x = 10

        # Simplified: Show representative strings
        num_strings_to_show = min(len(strings), 8)

        for i in range(num_strings_to_show):
            string = strings[i] if i < len(strings) else strings[0]

            # String symbol
            components.append({
                'type': 'string',
                'id': string.get('id', i),
                'position': (current_x, module_y),
                'label': f"String {i+1}\n{string.get('module_count', 0)} modules\n{string.get('power_kw', 0):.1f}kW",
                'symbol': 'pv_string'
            })

            # Connection to combiner
            combiner_idx = i // 4  # Group strings to combiners
            combiner_x = 20 + combiner_idx * 25

            connections.append({
                'start': (current_x, module_y),
                'end': (combiner_x, combiner_y),
                'type': 'dc'
            })

            current_x += x_spacing

        # Combiner boxes
        num_combiners_to_show = min(len(combiners), 3)
        for i in range(num_combiners_to_show):
            combiner_x = 20 + i * 25

            components.append({
                'type': 'combiner',
                'id': i,
                'position': (combiner_x, combiner_y),
                'label': f'Combiner\n{i+1}',
                'symbol': 'combiner_box'
            })

            # Connection to inverter
            inverter_idx = i // 2  # Group combiners to inverters
            inverter_x = 30 + inverter_idx * 30

            connections.append({
                'start': (combiner_x, combiner_y),
                'end': (inverter_x, inverter_y),
                'type': 'dc_feeder'
            })

        # Inverters
        num_inverters_to_show = min(len(inverters), 2)
        for i in range(num_inverters_to_show):
            inverter_x = 30 + i * 30

            inv_data = inverters[i] if i < len(inverters) else {}

            components.append({
                'type': 'inverter',
                'id': i,
                'position': (inverter_x, inverter_y),
                'label': f"Inverter {i+1}\n{inv_data.get('rated_power_kw', 0):.0f}kW",
                'symbol': 'inverter'
            })

            # Connection to AC combiner/grid
            connections.append({
                'start': (inverter_x, inverter_y),
                'end': (50, grid_y),
                'type': 'ac'
            })

        # Grid connection point
        components.append({
            'type': 'grid_connection',
            'position': (50, grid_y),
            'label': 'Grid\nConnection',
            'symbol': 'grid'
        })

        # Calculate summary
        total_strings = len(strings)
        total_dc_power = sum(s.get('power_kw', 0) for s in strings)
        total_ac_power = sum(inv.get('ac_output_power_kw', 0) for inv in inverters)

        return {
            'title': 'Single Line Diagram - Electrical System',
            'components': components,
            'connections': connections,
            'width': sld_width,
            'height': sld_height,
            'legend': [
                {'symbol': 'pv_string', 'label': 'PV String'},
                {'symbol': 'combiner_box', 'label': 'DC Combiner Box'},
                {'symbol': 'inverter', 'label': 'Inverter'},
                {'symbol': 'grid', 'label': 'Grid Connection'}
            ],
            'summary': {
                'total_strings': total_strings,
                'total_combiners': len(combiners),
                'total_inverters': len(inverters),
                'total_dc_power_kw': total_dc_power,
                'total_ac_power_kw': total_ac_power,
                'strings_shown': num_strings_to_show,
                'note': f'Showing {num_strings_to_show} of {total_strings} strings'
            }
        }

    def generate_detail_drawings(
        self, layout: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate detail drawings for specific components.

        Args:
            layout: Layout dictionary

        Returns:
            Dictionary with detail drawing data
        """
        details = {}

        # Foundation detail
        details['foundation'] = self._generate_foundation_detail()

        # Module mounting detail
        details['mounting'] = self._generate_mounting_detail()

        # Cable tray detail
        details['cable_tray'] = self._generate_cable_detail()

        return details

    def _generate_foundation_detail(self) -> Dict[str, Any]:
        """Generate foundation detail drawing."""
        return {
            'title': 'Foundation Detail',
            'scale': '1:10',
            'type': 'driven_pile',
            'specifications': {
                'pile_diameter': '200mm',
                'pile_depth': '1.5m',
                'material': 'Galvanized steel',
                'concrete_depth': '0.3m'
            }
        }

    def _generate_mounting_detail(self) -> Dict[str, Any]:
        """Generate module mounting detail drawing."""
        return {
            'title': 'Module Mounting Detail',
            'scale': '1:5',
            'type': 'rail_mounting',
            'specifications': {
                'rail_type': 'Aluminum T-rail',
                'clamp_type': 'End/Mid clamps',
                'fasteners': 'Stainless steel',
                'grounding': 'Integrated WEEB clamp'
            }
        }

    def _generate_cable_detail(self) -> Dict[str, Any]:
        """Generate cable routing detail drawing."""
        return {
            'title': 'Cable Management Detail',
            'scale': '1:20',
            'type': 'cable_tray',
            'specifications': {
                'tray_width': '300mm',
                'tray_material': 'Galvanized steel',
                'cable_type': 'PV wire, 10AWG',
                'routing': 'Under module rails'
            }
        }

    def export_drawing_package(
        self, layout: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Export complete drawing package with all views.

        Args:
            layout: Complete layout dictionary

        Returns:
            Drawing package dictionary
        """
        elevations = self.generate_elevations(layout)
        sld = self.generate_single_line_diagram(layout)
        details = self.generate_detail_drawings(layout)

        return {
            'project_title': 'Solar PV Array Layout',
            'drawing_set': {
                'E-001': {
                    'title': 'Site Layout Plan',
                    'description': 'Overall site layout with modules, equipment, and pathways'
                },
                'E-002': {
                    'title': 'Elevations and Sections',
                    'content': elevations,
                    'description': 'Front, side elevations and section views'
                },
                'E-003': {
                    'title': 'Single Line Diagram',
                    'content': sld,
                    'description': 'Electrical single line diagram'
                },
                'E-004': {
                    'title': 'Details',
                    'content': details,
                    'description': 'Foundation, mounting, and cable details'
                }
            },
            'scale': f'1:{self.drawing_scale}',
            'units': 'Metric (meters)',
            'notes': [
                'All dimensions in meters unless noted',
                'Verify all dimensions on site before construction',
                'Comply with local building and electrical codes'
            ]
        }
