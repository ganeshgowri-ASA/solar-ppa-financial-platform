"""
AutoCAD Layout Designer Module for Solar PPA Financial Platform

This module provides comprehensive CAD integration capabilities for designing
and optimizing solar PV array layouts with DXF export functionality.

Components:
    - DXF Handler: Import/export DXF files compatible with AutoCAD
    - Layout Generator: Automated PV array layout generation
    - Array Optimizer: Module placement and spacing optimization
    - String Designer: Electrical grouping and string configuration
    - Pathway Planner: Access pathway and setback compliance
    - Elevation Generator: Technical drawings and diagrams

Author: Claude Code
Version: 1.0.0
"""

from typing import Dict, List, Optional, Tuple, Any

# Version information
__version__ = "1.0.0"
__author__ = "Claude Code"

# Module imports
try:
    from .dxf_handler import DXFHandler
    from .layout_generator import LayoutGenerator
    from .array_optimizer import ArrayOptimizer
    from .string_designer import StringDesigner
    from .pathway_planner import PathwayPlanner
    from .elevation_generator import ElevationGenerator
except ImportError:
    # Allow module to be imported even if dependencies are not installed
    pass

# Public API
__all__ = [
    'DXFHandler',
    'LayoutGenerator',
    'ArrayOptimizer',
    'StringDesigner',
    'PathwayPlanner',
    'ElevationGenerator',
    'CADIntegration'
]


class CADIntegration:
    """
    Main CAD Integration class that coordinates all CAD operations.

    This class provides a unified interface for:
    - Creating and optimizing solar array layouts
    - Generating technical drawings
    - Exporting to DXF format
    - Managing design parameters
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize CAD Integration with optional configuration.

        Args:
            config: Optional configuration dictionary containing:
                - module_dimensions: Dict with length, width, thickness
                - tilt_angle: Float (0-30 degrees)
                - row_spacing_gcr: Float (0.3-0.5)
                - string_configuration: Dict with series/parallel config
                - setback_distances: Dict with required setbacks
        """
        self.config = config or self._default_config()
        self.dxf_handler = DXFHandler()
        self.layout_generator = LayoutGenerator(self.config)
        self.array_optimizer = ArrayOptimizer(self.config)
        self.string_designer = StringDesigner(self.config)
        self.pathway_planner = PathwayPlanner(self.config)
        self.elevation_generator = ElevationGenerator(self.config)

    @staticmethod
    def _default_config() -> Dict[str, Any]:
        """Return default configuration parameters."""
        return {
            'module_dimensions': {
                'length': 2.0,  # meters
                'width': 1.0,   # meters
                'thickness': 0.04  # meters
            },
            'tilt_angle': 15.0,  # degrees
            'row_spacing_gcr': 0.4,  # Ground Coverage Ratio
            'string_configuration': {
                'modules_per_string': 20,
                'strings_per_inverter': 10
            },
            'setback_distances': {
                'perimeter': 5.0,  # meters
                'internal_pathway': 3.0  # meters
            },
            'orientation': 'landscape',  # 'portrait', 'landscape', 'tilted'
            'array_type': 'fixed_tilt',  # 'fixed_tilt', 'tracker'
        }

    def generate_layout(
        self,
        site_boundary: List[Tuple[float, float]],
        obstacles: Optional[List[Dict]] = None,
        target_capacity: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Generate optimized solar array layout for a given site.

        Args:
            site_boundary: List of (x, y) coordinates defining site boundary
            obstacles: Optional list of obstacle dictionaries
            target_capacity: Optional target system capacity in kW

        Returns:
            Dictionary containing layout information:
                - modules: List of module positions and orientations
                - strings: Electrical string configuration
                - pathways: Access pathway layout
                - statistics: Layout statistics and metrics
        """
        # Generate initial layout
        initial_layout = self.layout_generator.generate(
            site_boundary, obstacles, target_capacity
        )

        # Optimize array placement
        optimized_layout = self.array_optimizer.optimize(initial_layout)

        # Design electrical strings
        string_design = self.string_designer.design_strings(optimized_layout)

        # Plan pathways
        pathways = self.pathway_planner.plan_pathways(
            optimized_layout, site_boundary
        )

        return {
            'modules': optimized_layout['modules'],
            'strings': string_design,
            'pathways': pathways,
            'statistics': self._calculate_statistics(
                optimized_layout, string_design, site_boundary
            )
        }

    def export_to_dxf(
        self,
        layout: Dict[str, Any],
        filepath: str,
        include_elevations: bool = True,
        include_sld: bool = True
    ) -> str:
        """
        Export layout to DXF file format.

        Args:
            layout: Layout dictionary from generate_layout()
            filepath: Output DXF file path
            include_elevations: Include elevation drawings
            include_sld: Include single line diagram

        Returns:
            Path to generated DXF file
        """
        # Create DXF document
        dxf_doc = self.dxf_handler.create_document()

        # Add layout plan view
        self.dxf_handler.add_layout_plan(dxf_doc, layout)

        # Add elevation views if requested
        if include_elevations:
            elevations = self.elevation_generator.generate_elevations(layout)
            self.dxf_handler.add_elevations(dxf_doc, elevations)

        # Add single line diagram if requested
        if include_sld:
            sld = self.elevation_generator.generate_single_line_diagram(layout)
            self.dxf_handler.add_single_line_diagram(dxf_doc, sld)

        # Save DXF file
        return self.dxf_handler.save_document(dxf_doc, filepath)

    def import_from_dxf(self, filepath: str) -> Dict[str, Any]:
        """
        Import site boundary and obstacles from DXF file.

        Args:
            filepath: Path to DXF file

        Returns:
            Dictionary containing imported data:
                - site_boundary: Site boundary coordinates
                - obstacles: List of obstacle geometries
                - layers: Available DXF layers
        """
        return self.dxf_handler.import_document(filepath)

    def _calculate_statistics(
        self,
        layout: Dict[str, Any],
        string_design: Dict[str, Any],
        site_boundary: List[Tuple[float, float]]
    ) -> Dict[str, Any]:
        """Calculate layout statistics and metrics."""
        from shapely.geometry import Polygon

        site_polygon = Polygon(site_boundary)
        site_area = site_polygon.area

        module_count = len(layout['modules'])
        module_area = (
            self.config['module_dimensions']['length'] *
            self.config['module_dimensions']['width'] *
            module_count
        )

        return {
            'module_count': module_count,
            'string_count': len(string_design.get('strings', [])),
            'site_area_m2': site_area,
            'module_area_m2': module_area,
            'ground_coverage_ratio': module_area / site_area if site_area > 0 else 0,
            'total_dc_capacity_kw': layout.get('total_capacity_kw', 0),
            'cable_length_estimate_m': string_design.get('total_cable_length_m', 0)
        }
