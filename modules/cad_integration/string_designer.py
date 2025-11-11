"""
String Designer Module for electrical grouping and configuration.

This module handles:
- String design and module grouping
- Series/parallel configuration
- Inverter matching
- Cable routing optimization
- Combiner box placement
- Voltage and current calculations
"""

from typing import Dict, List, Optional, Tuple, Any
import numpy as np
from shapely.geometry import Point, LineString
import math


class StringDesigner:
    """
    Designer class for electrical string configuration.

    Handles grouping modules into strings, calculating electrical
    parameters, and optimizing cable routing.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize String Designer with configuration.

        Args:
            config: Configuration dictionary with electrical parameters
        """
        self.config = config
        self.string_config = config.get('string_configuration', {})
        self.modules_per_string = self.string_config.get('modules_per_string', 20)
        self.strings_per_inverter = self.string_config.get('strings_per_inverter', 10)

        # Electrical parameters
        self.module_voltage = config.get('module_voltage_voc', 48.0)  # Voc
        self.module_current = config.get('module_current_isc', 10.0)  # Isc
        self.module_power = config.get('module_power_kw', 0.4)

    def design_strings(self, layout: Dict[str, Any]) -> Dict[str, Any]:
        """
        Design electrical string configuration for layout.

        Args:
            layout: Layout dictionary with module placements

        Returns:
            Dictionary containing:
                - strings: List of string configurations
                - inverters: Inverter placement and connections
                - combiners: Combiner box locations
                - cables: Cable routing information
                - electrical_params: Voltage, current, power calculations
        """
        modules = layout['modules']
        rows = layout.get('rows', [])

        # Create strings from modules
        strings = self._create_strings(modules, rows)

        # Group strings to inverters
        inverter_groups = self._assign_strings_to_inverters(strings)

        # Place inverters optimally
        inverters = self._place_inverters(inverter_groups, layout)

        # Place combiner boxes
        combiners = self._place_combiners(strings, inverters)

        # Calculate cable routing
        cable_routing = self._calculate_cable_routing(
            strings, combiners, inverters
        )

        # Calculate electrical parameters
        electrical_params = self._calculate_electrical_parameters(
            strings, inverters
        )

        return {
            'strings': strings,
            'inverters': inverters,
            'combiners': combiners,
            'cables': cable_routing,
            'electrical_params': electrical_params,
            'total_cable_length_m': cable_routing['total_length']
        }

    def _create_strings(
        self, modules: List[Dict], rows: List[Dict]
    ) -> List[Dict[str, Any]]:
        """
        Create electrical strings from modules.

        Args:
            modules: List of module dictionaries
            rows: List of row dictionaries

        Returns:
            List of string dictionaries
        """
        strings = []
        string_id = 0

        # Group modules by row for efficient string creation
        for row in rows:
            row_modules = [m for m in modules if m['row_id'] == row['id']]

            # Sort modules by x position (left to right)
            row_modules.sort(key=lambda m: m['position'][0])

            # Create strings from row modules
            for i in range(0, len(row_modules), self.modules_per_string):
                string_modules = row_modules[i:i + self.modules_per_string]

                if not string_modules:
                    continue

                # Calculate string center point
                avg_x = np.mean([m['position'][0] for m in string_modules])
                avg_y = np.mean([m['position'][1] for m in string_modules])

                # Calculate electrical parameters
                num_modules = len(string_modules)
                string_voltage = num_modules * self.module_voltage
                string_current = self.module_current
                string_power = num_modules * self.module_power

                string = {
                    'id': string_id,
                    'module_ids': [m['id'] for m in string_modules],
                    'module_count': num_modules,
                    'module_positions': [m['position'] for m in string_modules],
                    'row_id': row['id'],
                    'center_position': (avg_x, avg_y),
                    'start_position': string_modules[0]['position'],
                    'end_position': string_modules[-1]['position'],
                    'voltage_voc': string_voltage,
                    'current_isc': string_current,
                    'power_kw': string_power,
                    'complete': num_modules == self.modules_per_string
                }
                strings.append(string)
                string_id += 1

        return strings

    def _assign_strings_to_inverters(
        self, strings: List[Dict]
    ) -> List[Dict[str, Any]]:
        """
        Group strings into inverter configurations.

        Args:
            strings: List of string dictionaries

        Returns:
            List of inverter group dictionaries
        """
        inverter_groups = []
        inverter_id = 0

        # Group strings into inverter-sized groups
        for i in range(0, len(strings), self.strings_per_inverter):
            group_strings = strings[i:i + self.strings_per_inverter]

            if not group_strings:
                continue

            # Calculate center position for inverter placement
            avg_x = np.mean([s['center_position'][0] for s in group_strings])
            avg_y = np.mean([s['center_position'][1] for s in group_strings])

            # Calculate total power
            total_power = sum(s['power_kw'] for s in group_strings)

            inverter_group = {
                'id': inverter_id,
                'string_ids': [s['id'] for s in group_strings],
                'string_count': len(group_strings),
                'center_position': (avg_x, avg_y),
                'total_power_kw': total_power,
                'inverter_type': self._select_inverter_type(total_power)
            }
            inverter_groups.append(inverter_group)
            inverter_id += 1

        return inverter_groups

    def _select_inverter_type(self, total_power_kw: float) -> str:
        """Select appropriate inverter type based on power."""
        if total_power_kw <= 50:
            return 'string_inverter_50kw'
        elif total_power_kw <= 100:
            return 'string_inverter_100kw'
        elif total_power_kw <= 250:
            return 'central_inverter_250kw'
        else:
            return 'central_inverter_500kw'

    def _place_inverters(
        self, inverter_groups: List[Dict], layout: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Place inverters at optimal locations.

        Args:
            inverter_groups: List of inverter group configurations
            layout: Layout dictionary

        Returns:
            List of inverter placement dictionaries
        """
        inverters = []

        for group in inverter_groups:
            # Place inverter at center of its string group
            position = group['center_position']

            # Adjust position to avoid module placement
            # Move to nearest pathway or edge
            adjusted_position = self._adjust_equipment_position(
                position, layout
            )

            inverter = {
                'id': group['id'],
                'type': group['inverter_type'],
                'position': adjusted_position,
                'string_ids': group['string_ids'],
                'string_count': group['string_count'],
                'rated_power_kw': self._get_inverter_rating(group['inverter_type']),
                'dc_input_power_kw': group['total_power_kw'],
                'efficiency': 0.98,
                'ac_output_power_kw': group['total_power_kw'] * 0.98
            }
            inverters.append(inverter)

        return inverters

    def _get_inverter_rating(self, inverter_type: str) -> float:
        """Get rated power for inverter type."""
        ratings = {
            'string_inverter_50kw': 50.0,
            'string_inverter_100kw': 100.0,
            'central_inverter_250kw': 250.0,
            'central_inverter_500kw': 500.0
        }
        return ratings.get(inverter_type, 100.0)

    def _place_combiners(
        self, strings: List[Dict], inverters: List[Dict]
    ) -> List[Dict[str, Any]]:
        """
        Place combiner boxes between strings and inverters.

        Args:
            strings: List of string configurations
            inverters: List of inverter placements

        Returns:
            List of combiner box placements
        """
        combiners = []
        combiner_id = 0

        # Place one combiner per inverter (or per 4-6 strings)
        strings_per_combiner = 6

        for i in range(0, len(strings), strings_per_combiner):
            combiner_strings = strings[i:i + strings_per_combiner]

            if not combiner_strings:
                continue

            # Calculate center position
            avg_x = np.mean([s['center_position'][0] for s in combiner_strings])
            avg_y = np.mean([s['center_position'][1] for s in combiner_strings])

            combiner = {
                'id': combiner_id,
                'position': (avg_x, avg_y),
                'string_ids': [s['id'] for s in combiner_strings],
                'string_count': len(combiner_strings),
                'type': 'dc_combiner_box',
                'capacity_strings': strings_per_combiner
            }
            combiners.append(combiner)
            combiner_id += 1

        return combiners

    def _calculate_cable_routing(
        self,
        strings: List[Dict],
        combiners: List[Dict],
        inverters: List[Dict]
    ) -> Dict[str, Any]:
        """
        Calculate cable routing from modules to inverters.

        Args:
            strings: List of string configurations
            combiners: List of combiner box placements
            inverters: List of inverter placements

        Returns:
            Dictionary with cable routing information
        """
        cable_segments = []
        total_length = 0.0

        # DC cables from strings to combiners
        for combiner in combiners:
            for string_id in combiner['string_ids']:
                string = next((s for s in strings if s['id'] == string_id), None)
                if string:
                    # Cable from string end to combiner
                    start = string['end_position']
                    end = combiner['position']
                    length = self._calculate_distance(start, end)

                    cable_segments.append({
                        'type': 'dc_string',
                        'from': f"string_{string_id}",
                        'to': f"combiner_{combiner['id']}",
                        'start_position': start,
                        'end_position': end,
                        'length': length,
                        'voltage': string['voltage_voc'],
                        'current': string['current_isc']
                    })
                    total_length += length

        # DC cables from combiners to inverters
        for inverter in inverters:
            # Find combiners connected to this inverter
            for string_id in inverter['string_ids']:
                combiner = next(
                    (c for c in combiners if string_id in c['string_ids']),
                    None
                )
                if combiner:
                    start = combiner['position']
                    end = inverter['position']
                    length = self._calculate_distance(start, end)

                    # Avoid duplicate cables
                    segment_key = f"combiner_{combiner['id']}_to_inv_{inverter['id']}"
                    if not any(s.get('key') == segment_key for s in cable_segments):
                        cable_segments.append({
                            'type': 'dc_feeder',
                            'key': segment_key,
                            'from': f"combiner_{combiner['id']}",
                            'to': f"inverter_{inverter['id']}",
                            'start_position': start,
                            'end_position': end,
                            'length': length
                        })
                        total_length += length

        # AC cables from inverters (simplified - to site boundary)
        for inverter in inverters:
            # Assume AC run to edge of site
            ac_length = 50.0  # Simplified estimate
            cable_segments.append({
                'type': 'ac_output',
                'from': f"inverter_{inverter['id']}",
                'to': 'grid_connection',
                'length': ac_length
            })
            total_length += ac_length

        return {
            'segments': cable_segments,
            'total_length': total_length,
            'dc_cable_length': sum(
                s['length'] for s in cable_segments
                if s['type'] in ['dc_string', 'dc_feeder']
            ),
            'ac_cable_length': sum(
                s['length'] for s in cable_segments if s['type'] == 'ac_output'
            )
        }

    def _calculate_distance(
        self, point1: Tuple[float, float], point2: Tuple[float, float]
    ) -> float:
        """Calculate Euclidean distance between two points."""
        return math.sqrt(
            (point2[0] - point1[0])**2 + (point2[1] - point1[1])**2
        )

    def _adjust_equipment_position(
        self, position: Tuple[float, float], layout: Dict[str, Any]
    ) -> Tuple[float, float]:
        """
        Adjust equipment position to avoid module conflicts.

        Args:
            position: Desired position
            layout: Layout dictionary

        Returns:
            Adjusted position
        """
        # Simplified: return original position
        # In production, would check for conflicts and adjust
        return position

    def _calculate_electrical_parameters(
        self, strings: List[Dict], inverters: List[Dict]
    ) -> Dict[str, Any]:
        """
        Calculate overall electrical system parameters.

        Args:
            strings: List of string configurations
            inverters: List of inverter placements

        Returns:
            Dictionary of electrical parameters
        """
        total_modules = sum(s['module_count'] for s in strings)
        total_dc_power = sum(s['power_kw'] for s in strings)
        total_ac_power = sum(inv['ac_output_power_kw'] for inv in inverters)

        # Calculate voltage ranges
        string_voltages = [s['voltage_voc'] for s in strings if s['complete']]
        if string_voltages:
            max_voltage = max(string_voltages)
            min_voltage = min(string_voltages)
            avg_voltage = np.mean(string_voltages)
        else:
            max_voltage = min_voltage = avg_voltage = 0.0

        return {
            'total_modules': total_modules,
            'total_strings': len(strings),
            'complete_strings': sum(1 for s in strings if s['complete']),
            'total_inverters': len(inverters),
            'total_dc_power_kw': total_dc_power,
            'total_ac_power_kw': total_ac_power,
            'system_efficiency': (
                total_ac_power / total_dc_power if total_dc_power > 0 else 0
            ),
            'max_string_voltage_voc': max_voltage,
            'min_string_voltage_voc': min_voltage,
            'avg_string_voltage_voc': avg_voltage,
            'dc_to_ac_ratio': (
                total_dc_power / total_ac_power if total_ac_power > 0 else 1.0
            )
        }

    def generate_bill_of_materials(
        self, string_design: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate Bill of Materials for electrical components.

        Args:
            string_design: String design dictionary

        Returns:
            BOM dictionary
        """
        cables = string_design.get('cables', {})
        dc_cable_length = cables.get('dc_cable_length', 0)
        ac_cable_length = cables.get('ac_cable_length', 0)

        bom = {
            'modules': {
                'quantity': string_design['electrical_params']['total_modules'],
                'unit': 'pcs',
                'description': f"{self.module_power}kW PV Module"
            },
            'inverters': {
                'quantity': len(string_design.get('inverters', [])),
                'unit': 'pcs',
                'description': 'String/Central Inverters',
                'breakdown': {}
            },
            'combiner_boxes': {
                'quantity': len(string_design.get('combiners', [])),
                'unit': 'pcs',
                'description': 'DC Combiner Boxes'
            },
            'dc_cables': {
                'quantity': math.ceil(dc_cable_length),
                'unit': 'm',
                'description': 'DC cables (various gauges)'
            },
            'ac_cables': {
                'quantity': math.ceil(ac_cable_length),
                'unit': 'm',
                'description': 'AC cables (various gauges)'
            },
            'connectors': {
                'quantity': string_design['electrical_params']['total_strings'] * 2,
                'unit': 'pcs',
                'description': 'MC4 connectors'
            }
        }

        # Break down inverters by type
        for inverter in string_design.get('inverters', []):
            inv_type = inverter['type']
            if inv_type not in bom['inverters']['breakdown']:
                bom['inverters']['breakdown'][inv_type] = 0
            bom['inverters']['breakdown'][inv_type] += 1

        return bom
