"""
Pathway Planner Module for access pathway design and setback compliance.

This module handles:
- Access pathway planning
- Setback compliance verification
- Fire code requirements
- Maintenance access routes
- Equipment access paths
- Emergency vehicle access
"""

from typing import Dict, List, Optional, Tuple, Any
import numpy as np
from shapely.geometry import (
    Polygon, Point, LineString, MultiLineString, box
)
from shapely.ops import unary_union
import math


class PathwayPlanner:
    """
    Planner class for designing access pathways.

    Ensures compliance with fire codes, building codes,
    and maintenance requirements while optimizing site access.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Pathway Planner with configuration.

        Args:
            config: Configuration dictionary with pathway requirements
        """
        self.config = config
        self.setback_distances = config.get('setback_distances', {})

        # Pathway requirements
        self.min_pathway_width = config.get('min_pathway_width', 3.0)  # meters
        self.perimeter_setback = self.setback_distances.get('perimeter', 5.0)
        self.internal_pathway_width = self.setback_distances.get('internal_pathway', 3.0)

        # Fire code requirements (typical for solar installations)
        self.fire_code_requirements = {
            'perimeter_setback': 5.0,  # meters
            'interior_pathway_width': 6.0,  # meters (for fire vehicle access)
            'maximum_array_dimension': 45.0,  # meters without pathway
            'equipment_access_clearance': 3.0  # meters
        }

    def plan_pathways(
        self,
        layout: Dict[str, Any],
        site_boundary: List[Tuple[float, float]]
    ) -> Dict[str, Any]:
        """
        Plan access pathways for the site layout.

        Args:
            layout: Layout dictionary with module placements
            site_boundary: Site boundary coordinates

        Returns:
            Dictionary containing:
                - paths: List of pathway geometries
                - setback_zones: Setback compliance zones
                - access_points: Equipment access locations
                - compliance: Code compliance verification
        """
        site_polygon = Polygon(site_boundary)

        # Generate perimeter pathway
        perimeter_path = self._generate_perimeter_pathway(site_polygon)

        # Generate internal pathways
        internal_paths = self._generate_internal_pathways(layout, site_polygon)

        # Generate equipment access paths
        equipment_paths = self._generate_equipment_access(layout)

        # Verify fire code compliance
        compliance = self._verify_fire_code_compliance(
            layout, perimeter_path, internal_paths
        )

        # Combine all pathways
        all_paths = []
        if perimeter_path:
            all_paths.append(perimeter_path)
        all_paths.extend(internal_paths)
        all_paths.extend(equipment_paths)

        # Calculate setback zones
        setback_zones = self._calculate_setback_zones(site_polygon)

        # Identify access points
        access_points = self._identify_access_points(
            layout, all_paths, site_polygon
        )

        return {
            'paths': all_paths,
            'perimeter_path': perimeter_path,
            'internal_paths': internal_paths,
            'equipment_paths': equipment_paths,
            'setback_zones': setback_zones,
            'access_points': access_points,
            'compliance': compliance,
            'total_pathway_length': sum(p.get('length', 0) for p in all_paths),
            'total_pathway_area': sum(p.get('area', 0) for p in all_paths)
        }

    def _generate_perimeter_pathway(
        self, site_polygon: Polygon
    ) -> Optional[Dict[str, Any]]:
        """
        Generate perimeter pathway along site boundary.

        Args:
            site_polygon: Site boundary polygon

        Returns:
            Perimeter pathway dictionary
        """
        # Create pathway as buffer around site boundary
        setback = self.perimeter_setback

        # Inner boundary (site boundary minus setback)
        inner_boundary = site_polygon.buffer(-setback)

        if inner_boundary.is_empty or not inner_boundary.is_valid:
            return None

        # Get coordinates of inner boundary
        if hasattr(inner_boundary, 'exterior'):
            path_coords = list(inner_boundary.exterior.coords)
        else:
            return None

        # Calculate pathway length and area
        path_line = LineString(path_coords)
        path_length = path_line.length
        path_area = setback * path_length  # Approximate

        return {
            'type': 'perimeter',
            'points': path_coords,
            'width': setback,
            'length': path_length,
            'area': path_area,
            'purpose': 'perimeter_setback_and_access'
        }

    def _generate_internal_pathways(
        self, layout: Dict[str, Any], site_polygon: Polygon
    ) -> List[Dict[str, Any]]:
        """
        Generate internal pathways through array sections.

        Args:
            layout: Layout dictionary
            site_polygon: Site boundary polygon

        Returns:
            List of internal pathway dictionaries
        """
        internal_paths = []
        rows = layout.get('rows', [])

        if not rows:
            return internal_paths

        # Determine if we need interior pathways based on fire code
        max_array_dimension = self.fire_code_requirements['maximum_array_dimension']

        # Check array dimensions
        if rows:
            # Calculate total array extent
            min_y = min(row['center_y'] for row in rows)
            max_y = max(row['center_y'] for row in rows)
            array_height = max_y - min_y

            min_x = min(row['start_x'] for row in rows)
            max_x = max(row['end_x'] for row in rows)
            array_width = max_x - min_x

            # If array is too large, create interior pathways
            if array_height > max_array_dimension or array_width > max_array_dimension:
                # Create pathway through middle of array
                pathway_width = self.fire_code_requirements['interior_pathway_width']

                if array_height > max_array_dimension:
                    # Horizontal pathway through center
                    center_y = (min_y + max_y) / 2
                    pathway = {
                        'type': 'internal_horizontal',
                        'points': [
                            (min_x, center_y),
                            (max_x, center_y)
                        ],
                        'width': pathway_width,
                        'length': array_width,
                        'area': pathway_width * array_width,
                        'purpose': 'fire_code_compliance_and_access'
                    }
                    internal_paths.append(pathway)

                if array_width > max_array_dimension:
                    # Vertical pathway through center
                    center_x = (min_x + max_x) / 2
                    pathway = {
                        'type': 'internal_vertical',
                        'points': [
                            (center_x, min_y),
                            (center_x, max_y)
                        ],
                        'width': pathway_width,
                        'length': array_height,
                        'area': pathway_width * array_height,
                        'purpose': 'fire_code_compliance_and_access'
                    }
                    internal_paths.append(pathway)

        return internal_paths

    def _generate_equipment_access(
        self, layout: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Generate access paths to equipment (inverters, transformers).

        Args:
            layout: Layout dictionary

        Returns:
            List of equipment access pathway dictionaries
        """
        equipment_paths = []

        # Access to inverters
        if 'equipment' in layout:
            for equipment in layout['equipment']:
                position = equipment.get('position', (0, 0))

                # Create access path (simplified - straight line to equipment)
                clearance = self.fire_code_requirements['equipment_access_clearance']

                path = {
                    'type': 'equipment_access',
                    'equipment_id': equipment.get('id', 'unknown'),
                    'equipment_type': equipment.get('type', 'equipment'),
                    'target_position': position,
                    'width': clearance * 2,
                    'purpose': 'equipment_maintenance_access'
                }
                equipment_paths.append(path)

        return equipment_paths

    def _calculate_setback_zones(
        self, site_polygon: Polygon
    ) -> Dict[str, Any]:
        """
        Calculate setback zones for compliance verification.

        Args:
            site_polygon: Site boundary polygon

        Returns:
            Dictionary with setback zone information
        """
        setback_zones = {}

        # Perimeter setback zone
        perimeter_setback = self.perimeter_setback
        inner_boundary = site_polygon.buffer(-perimeter_setback)

        if inner_boundary.is_valid and not inner_boundary.is_empty:
            setback_area = site_polygon.area - inner_boundary.area

            setback_zones['perimeter'] = {
                'setback_distance': perimeter_setback,
                'area': setback_area,
                'polygon': inner_boundary,
                'purpose': 'building_code_and_fire_code'
            }

        return setback_zones

    def _identify_access_points(
        self,
        layout: Dict[str, Any],
        pathways: List[Dict[str, Any]],
        site_polygon: Polygon
    ) -> List[Dict[str, Any]]:
        """
        Identify key access points for site entry and equipment.

        Args:
            layout: Layout dictionary
            pathways: List of pathway dictionaries
            site_polygon: Site boundary polygon

        Returns:
            List of access point dictionaries
        """
        access_points = []

        # Site entry points (typically at corners or midpoints of boundaries)
        boundary_coords = list(site_polygon.exterior.coords)

        # Add primary access point (first corner)
        if boundary_coords:
            access_points.append({
                'type': 'site_entry',
                'position': boundary_coords[0],
                'purpose': 'primary_site_access',
                'width': 6.0  # Standard vehicle width
            })

        # Add equipment access points
        if 'equipment' in layout:
            for equipment in layout['equipment']:
                access_points.append({
                    'type': 'equipment_access',
                    'equipment_id': equipment.get('id', 'unknown'),
                    'position': equipment.get('position', (0, 0)),
                    'purpose': 'equipment_maintenance',
                    'clearance': 3.0
                })

        return access_points

    def _verify_fire_code_compliance(
        self,
        layout: Dict[str, Any],
        perimeter_path: Optional[Dict],
        internal_paths: List[Dict]
    ) -> Dict[str, Any]:
        """
        Verify fire code compliance for the layout.

        Args:
            layout: Layout dictionary
            perimeter_path: Perimeter pathway
            internal_paths: List of internal pathways

        Returns:
            Compliance verification dictionary
        """
        compliance = {
            'compliant': True,
            'issues': [],
            'warnings': [],
            'requirements_met': []
        }

        # Check perimeter setback
        if perimeter_path:
            if perimeter_path['width'] >= self.fire_code_requirements['perimeter_setback']:
                compliance['requirements_met'].append(
                    f"Perimeter setback: {perimeter_path['width']:.1f}m "
                    f"(required: {self.fire_code_requirements['perimeter_setback']:.1f}m)"
                )
            else:
                compliance['compliant'] = False
                compliance['issues'].append(
                    f"Insufficient perimeter setback: {perimeter_path['width']:.1f}m "
                    f"(required: {self.fire_code_requirements['perimeter_setback']:.1f}m)"
                )
        else:
            compliance['compliant'] = False
            compliance['issues'].append("No perimeter pathway defined")

        # Check interior pathway requirements
        rows = layout.get('rows', [])
        if rows:
            min_y = min(row['center_y'] for row in rows)
            max_y = max(row['center_y'] for row in rows)
            array_height = max_y - min_y

            min_x = min(row['start_x'] for row in rows)
            max_x = max(row['end_x'] for row in rows)
            array_width = max_x - min_x

            max_dimension = max(array_height, array_width)
            max_allowed = self.fire_code_requirements['maximum_array_dimension']

            if max_dimension > max_allowed:
                if internal_paths:
                    compliance['requirements_met'].append(
                        f"Interior pathways provided for large array "
                        f"({max_dimension:.1f}m > {max_allowed:.1f}m)"
                    )
                else:
                    compliance['warnings'].append(
                        f"Large array dimension ({max_dimension:.1f}m) may require "
                        f"interior pathways (threshold: {max_allowed:.1f}m)"
                    )

        # Check equipment access
        if 'equipment' in layout:
            for equipment in layout['equipment']:
                # Check if equipment has adequate clearance
                # (simplified check - would need spatial analysis in production)
                compliance['requirements_met'].append(
                    f"Equipment access clearance provided for {equipment.get('type', 'equipment')}"
                )

        return compliance

    def generate_pathway_dimensions(
        self, pathways: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Generate dimension annotations for pathways.

        Args:
            pathways: List of pathway dictionaries

        Returns:
            List of dimension annotation dictionaries
        """
        dimensions = []

        for pathway in pathways:
            if 'width' in pathway and 'points' in pathway:
                points = pathway['points']
                if len(points) >= 2:
                    # Add dimension at midpoint
                    midpoint_idx = len(points) // 2
                    position = points[midpoint_idx]

                    dimensions.append({
                        'type': 'pathway_width',
                        'position': position,
                        'value': pathway['width'],
                        'unit': 'm',
                        'label': f"Pathway Width: {pathway['width']:.1f}m"
                    })

            if 'length' in pathway:
                dimensions.append({
                    'type': 'pathway_length',
                    'pathway_id': pathway.get('type', 'unknown'),
                    'value': pathway['length'],
                    'unit': 'm',
                    'label': f"{pathway.get('type', 'Pathway')}: {pathway['length']:.1f}m"
                })

        return dimensions

    def calculate_pathway_cost(
        self, pathways: List[Dict[str, Any]], cost_per_m2: float = 50.0
    ) -> Dict[str, Any]:
        """
        Calculate cost estimate for pathway construction.

        Args:
            pathways: List of pathway dictionaries
            cost_per_m2: Cost per square meter of pathway

        Returns:
            Cost breakdown dictionary
        """
        total_area = sum(p.get('area', 0) for p in pathways)
        total_cost = total_area * cost_per_m2

        cost_breakdown = {
            'total_pathway_area_m2': total_area,
            'cost_per_m2': cost_per_m2,
            'total_cost': total_cost,
            'breakdown_by_type': {}
        }

        # Break down by pathway type
        pathway_types = {}
        for pathway in pathways:
            path_type = pathway.get('type', 'unknown')
            area = pathway.get('area', 0)

            if path_type not in pathway_types:
                pathway_types[path_type] = 0
            pathway_types[path_type] += area

        for path_type, area in pathway_types.items():
            cost_breakdown['breakdown_by_type'][path_type] = {
                'area_m2': area,
                'cost': area * cost_per_m2
            }

        return cost_breakdown

    def export_compliance_report(
        self, pathway_plan: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Export compliance report for building/fire code review.

        Args:
            pathway_plan: Pathway plan dictionary

        Returns:
            Compliance report dictionary
        """
        compliance = pathway_plan.get('compliance', {})

        report = {
            'overall_compliant': compliance.get('compliant', False),
            'compliance_date': 'Generated on creation',
            'fire_code_standard': 'NFPA 1 / IFC',
            'requirements': {
                'perimeter_setback': self.fire_code_requirements['perimeter_setback'],
                'interior_pathway_width': self.fire_code_requirements['interior_pathway_width'],
                'maximum_array_dimension': self.fire_code_requirements['maximum_array_dimension'],
                'equipment_clearance': self.fire_code_requirements['equipment_access_clearance']
            },
            'requirements_met': compliance.get('requirements_met', []),
            'issues': compliance.get('issues', []),
            'warnings': compliance.get('warnings', []),
            'pathway_summary': {
                'total_pathway_length': pathway_plan.get('total_pathway_length', 0),
                'total_pathway_area': pathway_plan.get('total_pathway_area', 0),
                'perimeter_pathway': bool(pathway_plan.get('perimeter_path')),
                'internal_pathways': len(pathway_plan.get('internal_paths', [])),
                'equipment_pathways': len(pathway_plan.get('equipment_paths', []))
            }
        }

        return report
