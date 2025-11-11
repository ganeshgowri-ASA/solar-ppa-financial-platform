"""
DXF Handler Module for AutoCAD-compatible file import/export.

This module provides functionality to:
- Read and write DXF files using ezdxf
- Create structured layouts with proper layers
- Handle various CAD entities (lines, polylines, blocks, text)
- Support multiple coordinate systems
- Maintain AutoCAD compatibility standards
"""

import os
from typing import Dict, List, Optional, Tuple, Any, Union
import numpy as np

try:
    import ezdxf
    from ezdxf import units
    from ezdxf.document import Drawing
    from ezdxf.layouts import Layout
    EZDXF_AVAILABLE = True
except ImportError:
    EZDXF_AVAILABLE = False
    print("Warning: ezdxf not installed. DXF functionality will be limited.")


class DXFHandler:
    """
    Handler class for DXF file operations.

    Provides methods for creating, reading, and writing DXF files
    compatible with AutoCAD and other CAD software.
    """

    # Standard layer definitions
    LAYERS = {
        'SITE_BOUNDARY': {'color': 1, 'linetype': 'CONTINUOUS'},
        'MODULES': {'color': 3, 'linetype': 'CONTINUOUS'},
        'STRINGS': {'color': 4, 'linetype': 'DASHED'},
        'PATHWAYS': {'color': 5, 'linetype': 'CENTER'},
        'FOUNDATIONS': {'color': 6, 'linetype': 'CONTINUOUS'},
        'CABLES': {'color': 2, 'linetype': 'DASHED'},
        'EQUIPMENT': {'color': 7, 'linetype': 'CONTINUOUS'},
        'DIMENSIONS': {'color': 8, 'linetype': 'CONTINUOUS'},
        'TEXT': {'color': 7, 'linetype': 'CONTINUOUS'},
        'ELEVATIONS': {'color': 1, 'linetype': 'CONTINUOUS'},
        'SECTIONS': {'color': 2, 'linetype': 'CONTINUOUS'},
    }

    def __init__(self):
        """Initialize DXF Handler."""
        if not EZDXF_AVAILABLE:
            raise ImportError(
                "ezdxf is required for DXF operations. "
                "Install it with: pip install ezdxf>=1.1.0"
            )
        self.current_doc = None

    def create_document(self, dxf_version: str = 'R2018') -> Drawing:
        """
        Create a new DXF document with standard layers.

        Args:
            dxf_version: DXF version specification (default: R2018)

        Returns:
            ezdxf Drawing object
        """
        doc = ezdxf.new(dxf_version)
        doc.units = units.M  # Set units to meters

        # Create standard layers
        for layer_name, properties in self.LAYERS.items():
            doc.layers.add(
                layer_name,
                color=properties['color'],
                linetype=properties['linetype']
            )

        self.current_doc = doc
        return doc

    def import_document(self, filepath: str) -> Dict[str, Any]:
        """
        Import and parse a DXF file.

        Args:
            filepath: Path to DXF file

        Returns:
            Dictionary containing:
                - site_boundary: List of boundary coordinates
                - obstacles: List of obstacle geometries
                - layers: Available layers in the document
                - metadata: Document metadata
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"DXF file not found: {filepath}")

        doc = ezdxf.readfile(filepath)
        self.current_doc = doc

        # Extract site boundary
        site_boundary = self._extract_boundary(doc)

        # Extract obstacles
        obstacles = self._extract_obstacles(doc)

        # Get layer information
        layers = [layer.dxf.name for layer in doc.layers]

        # Extract metadata
        metadata = {
            'dxf_version': doc.dxfversion,
            'units': doc.units,
            'layer_count': len(layers),
            'entity_count': sum(1 for _ in doc.modelspace())
        }

        return {
            'site_boundary': site_boundary,
            'obstacles': obstacles,
            'layers': layers,
            'metadata': metadata
        }

    def save_document(self, doc: Drawing, filepath: str) -> str:
        """
        Save DXF document to file.

        Args:
            doc: ezdxf Drawing object
            filepath: Output file path

        Returns:
            Path to saved file
        """
        # Ensure directory exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        # Save document
        doc.saveas(filepath)
        return filepath

    def add_layout_plan(self, doc: Drawing, layout: Dict[str, Any]) -> None:
        """
        Add solar array layout plan view to DXF document.

        Args:
            doc: ezdxf Drawing object
            layout: Layout dictionary with modules, strings, pathways
        """
        msp = doc.modelspace()

        # Add site boundary
        if 'site_boundary' in layout:
            self._add_polyline(
                msp, layout['site_boundary'],
                layer='SITE_BOUNDARY', closed=True
            )

        # Add modules
        if 'modules' in layout:
            for module in layout['modules']:
                self._add_module(msp, module)

        # Add strings (electrical connections)
        if 'strings' in layout:
            for string in layout.get('strings', {}).get('strings', []):
                self._add_string_connection(msp, string)

        # Add pathways
        if 'pathways' in layout:
            for pathway in layout['pathways'].get('paths', []):
                self._add_pathway(msp, pathway)

        # Add equipment locations
        if 'equipment' in layout:
            for equipment in layout['equipment']:
                self._add_equipment(msp, equipment)

    def add_elevations(self, doc: Drawing, elevations: Dict[str, Any]) -> None:
        """
        Add elevation views to DXF document.

        Args:
            doc: ezdxf Drawing object
            elevations: Dictionary containing elevation view data
        """
        msp = doc.modelspace()

        # Position offset for different views
        y_offset = 0

        for view_name, view_data in elevations.items():
            if view_data:
                self._add_elevation_view(
                    msp, view_data, y_offset, view_name
                )
                y_offset -= view_data.get('height', 10) - 5  # Spacing between views

    def add_single_line_diagram(
        self, doc: Drawing, sld: Dict[str, Any]
    ) -> None:
        """
        Add single line electrical diagram to DXF document.

        Args:
            doc: ezdxf Drawing object
            sld: Single line diagram data
        """
        msp = doc.modelspace()

        # Add components
        for component in sld.get('components', []):
            self._add_sld_component(msp, component)

        # Add connections
        for connection in sld.get('connections', []):
            self._add_sld_connection(msp, connection)

    def _extract_boundary(self, doc: Drawing) -> List[Tuple[float, float]]:
        """Extract site boundary from DXF document."""
        boundary = []
        msp = doc.modelspace()

        # Look for polylines or lines on boundary layers
        for entity in msp.query('LWPOLYLINE POLYLINE'):
            if 'BOUNDARY' in entity.dxf.layer.upper() or \
               'SITE' in entity.dxf.layer.upper():
                points = list(entity.get_points())
                boundary = [(p[0], p[1]) for p in points]
                break

        return boundary

    def _extract_obstacles(self, doc: Drawing) -> List[Dict[str, Any]]:
        """Extract obstacles from DXF document."""
        obstacles = []
        msp = doc.modelspace()

        # Look for entities on obstacle layers
        for entity in msp.query('LWPOLYLINE POLYLINE CIRCLE'):
            if 'OBSTACLE' in entity.dxf.layer.upper():
                if entity.dxftype() == 'CIRCLE':
                    obstacles.append({
                        'type': 'circle',
                        'center': (entity.dxf.center.x, entity.dxf.center.y),
                        'radius': entity.dxf.radius
                    })
                else:
                    points = list(entity.get_points())
                    obstacles.append({
                        'type': 'polygon',
                        'points': [(p[0], p[1]) for p in points]
                    })

        return obstacles

    def _add_polyline(
        self,
        msp: Layout,
        points: List[Tuple[float, float]],
        layer: str,
        closed: bool = False
    ) -> None:
        """Add polyline to modelspace."""
        msp.add_lwpolyline(points, close=closed, dxfattribs={'layer': layer})

    def _add_module(self, msp: Layout, module: Dict[str, Any]) -> None:
        """Add PV module rectangle to modelspace."""
        position = module.get('position', (0, 0))
        width = module.get('width', 1.0)
        length = module.get('length', 2.0)
        rotation = module.get('rotation', 0.0)

        # Create module rectangle
        corners = [
            (0, 0),
            (width, 0),
            (width, length),
            (0, length)
        ]

        # Apply rotation
        angle_rad = np.radians(rotation)
        cos_angle = np.cos(angle_rad)
        sin_angle = np.sin(angle_rad)

        rotated_corners = []
        for x, y in corners:
            x_rot = x * cos_angle - y * sin_angle + position[0]
            y_rot = x * sin_angle + y * cos_angle + position[1]
            rotated_corners.append((x_rot, y_rot))

        self._add_polyline(msp, rotated_corners, 'MODULES', closed=True)

        # Add foundation points
        if module.get('show_foundations', True):
            for corner in rotated_corners:
                msp.add_circle(
                    center=corner,
                    radius=0.1,
                    dxfattribs={'layer': 'FOUNDATIONS'}
                )

    def _add_string_connection(
        self, msp: Layout, string: Dict[str, Any]
    ) -> None:
        """Add electrical string connection lines."""
        if 'module_positions' in string:
            centers = []
            for pos in string['module_positions']:
                centers.append(pos)

            self._add_polyline(msp, centers, 'STRINGS', closed=False)

    def _add_pathway(self, msp: Layout, pathway: Dict[str, Any]) -> None:
        """Add access pathway to modelspace."""
        if 'points' in pathway:
            width = pathway.get('width', 3.0)
            points = pathway['points']

            # Draw pathway centerline
            self._add_polyline(msp, points, 'PATHWAYS', closed=False)

            # Draw pathway boundaries (offset lines)
            # Simplified - in production would calculate proper offsets

    def _add_equipment(self, msp: Layout, equipment: Dict[str, Any]) -> None:
        """Add equipment block (inverter, transformer, etc.)."""
        position = equipment.get('position', (0, 0))
        eq_type = equipment.get('type', 'equipment')
        size = equipment.get('size', 2.0)

        # Add equipment rectangle
        corners = [
            (position[0] - size/2, position[1] - size/2),
            (position[0] + size/2, position[1] - size/2),
            (position[0] + size/2, position[1] + size/2),
            (position[0] - size/2, position[1] + size/2)
        ]
        self._add_polyline(msp, corners, 'EQUIPMENT', closed=True)

        # Add text label
        msp.add_text(
            eq_type,
            dxfattribs={
                'layer': 'TEXT',
                'height': 0.5
            }
        ).set_placement(position)

    def _add_elevation_view(
        self,
        msp: Layout,
        view_data: Dict[str, Any],
        y_offset: float,
        view_name: str
    ) -> None:
        """Add elevation view drawing."""
        x_offset = view_data.get('x_offset', 100)

        # Add view title
        msp.add_text(
            view_name,
            dxfattribs={'layer': 'TEXT', 'height': 1.0}
        ).set_placement((x_offset, y_offset + 2))

        # Add elevation lines
        for line in view_data.get('lines', []):
            start = (line[0][0] + x_offset, line[0][1] + y_offset)
            end = (line[1][0] + x_offset, line[1][1] + y_offset)
            msp.add_line(start, end, dxfattribs={'layer': 'ELEVATIONS'})

    def _add_sld_component(
        self, msp: Layout, component: Dict[str, Any]
    ) -> None:
        """Add single line diagram component."""
        position = component.get('position', (0, 0))
        comp_type = component.get('type', 'component')
        symbol_size = 2.0

        # Simple rectangle symbol
        corners = [
            (position[0] - symbol_size/2, position[1] - symbol_size/2),
            (position[0] + symbol_size/2, position[1] - symbol_size/2),
            (position[0] + symbol_size/2, position[1] + symbol_size/2),
            (position[0] - symbol_size/2, position[1] + symbol_size/2)
        ]
        self._add_polyline(msp, corners, 'EQUIPMENT', closed=True)

        # Add label
        msp.add_text(
            comp_type,
            dxfattribs={'layer': 'TEXT', 'height': 0.4}
        ).set_placement((position[0], position[1] - symbol_size/2 - 1))

    def _add_sld_connection(
        self, msp: Layout, connection: Dict[str, Any]
    ) -> None:
        """Add single line diagram connection."""
        start = connection.get('start', (0, 0))
        end = connection.get('end', (0, 0))
        msp.add_line(start, end, dxfattribs={'layer': 'STRINGS'})

    def create_template(self, filepath: str) -> str:
        """
        Create a template DXF file with standard layers and setup.

        Args:
            filepath: Output template file path

        Returns:
            Path to created template
        """
        doc = self.create_document()

        # Add title block
        msp = doc.modelspace()
        msp.add_text(
            "Solar PV Array Layout Template",
            dxfattribs={'layer': 'TEXT', 'height': 2.0}
        ).set_placement((0, 0))

        # Add layer legend
        y_pos = -5
        msp.add_text(
            "Layer Legend:",
            dxfattribs={'layer': 'TEXT', 'height': 1.0}
        ).set_placement((0, y_pos))

        y_pos -= 2
        for layer_name in self.LAYERS.keys():
            msp.add_text(
                f"- {layer_name}",
                dxfattribs={'layer': 'TEXT', 'height': 0.7}
            ).set_placement((2, y_pos))
            y_pos -= 1.5

        return self.save_document(doc, filepath)
