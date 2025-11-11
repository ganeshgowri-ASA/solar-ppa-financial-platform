"""
Bill of Materials (BOM) Generator

Generates comprehensive BOM for solar PV systems including:
- Module quantities and costs
- Inverters
- Cables (DC and AC)
- BOS components (DCDB, ACDB, mounting, etc.)
- Export to Excel/CSV
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime


class BOMGenerator:
    """
    Generate Bill of Materials for solar PV systems
    """

    def __init__(self, bos_components_db_path: Optional[Path] = None):
        """
        Initialize BOM generator

        Args:
            bos_components_db_path: Path to BOS components CSV database
        """
        if bos_components_db_path is None:
            bos_components_db_path = (
                Path(__file__).parent.parent.parent /
                "data" / "databases" / "bos_components.csv"
            )

        self.bos_components_db = pd.read_csv(bos_components_db_path)
        self.bom_items = []

    def add_modules(
        self,
        module_data: pd.Series,
        quantity: int,
        unit_cost: Optional[float] = None
    ) -> None:
        """
        Add PV modules to BOM

        Args:
            module_data: Module data from database
            quantity: Number of modules
            unit_cost: Cost per Wp (if None, uses module data)
        """
        if unit_cost is None:
            unit_cost = module_data['cost_inr_per_wp']

        total_cost = quantity * module_data['wattage_w'] * unit_cost

        self.bom_items.append({
            'category': 'PV Modules',
            'item': f"{module_data['manufacturer']} {module_data['model']}",
            'specification': f"{module_data['wattage_w']}W {module_data['technology']}",
            'unit': 'Nos',
            'quantity': quantity,
            'unit_cost_inr': module_data['wattage_w'] * unit_cost,
            'total_cost_inr': total_cost,
            'manufacturer': module_data['manufacturer'],
            'warranty': f"{module_data['warranty_years']} years",
        })

    def add_inverters(
        self,
        inverter_data: pd.Series,
        quantity: int,
        unit_cost: Optional[float] = None
    ) -> None:
        """
        Add inverters to BOM

        Args:
            inverter_data: Inverter data from database
            quantity: Number of inverters
            unit_cost: Cost per kW (if None, uses inverter data)
        """
        if unit_cost is None:
            unit_cost = inverter_data['cost_inr_per_kw']

        total_cost = quantity * inverter_data['capacity_kw'] * unit_cost

        self.bom_items.append({
            'category': 'Inverters',
            'item': f"{inverter_data['manufacturer']} {inverter_data['model']}",
            'specification': (
                f"{inverter_data['capacity_kw']}kW {inverter_data['type']}, "
                f"{inverter_data['efficiency_pct']}% efficiency"
            ),
            'unit': 'Nos',
            'quantity': quantity,
            'unit_cost_inr': inverter_data['capacity_kw'] * unit_cost,
            'total_cost_inr': total_cost,
            'manufacturer': inverter_data['manufacturer'],
            'warranty': '5 years',
        })

    def add_cable(
        self,
        cable_data: pd.Series,
        length_m: float,
        quantity_runs: int = 1
    ) -> None:
        """
        Add cables to BOM

        Args:
            cable_data: Cable data from database
            length_m: Length per run in meters
            quantity_runs: Number of cable runs
        """
        total_length = length_m * quantity_runs
        total_cost = total_length * cable_data['cost_inr_per_meter']

        self.bom_items.append({
            'category': f"Cables - {cable_data['cable_type']}",
            'item': (
                f"{cable_data['cable_type']} "
                f"{cable_data['size_sq_mm']}sq.mm {cable_data['conductor_material']}"
            ),
            'specification': (
                f"{cable_data['current_capacity_a']}A, "
                f"{cable_data['voltage_rating_v']}V, "
                f"{cable_data['insulation_type']}"
            ),
            'unit': 'Meter',
            'quantity': total_length,
            'unit_cost_inr': cable_data['cost_inr_per_meter'],
            'total_cost_inr': total_cost,
            'manufacturer': 'Standard',
            'warranty': '10 years',
        })

    def add_bos_component(
        self,
        component_name: str,
        quantity: float,
        category_filter: Optional[str] = None,
        model_filter: Optional[str] = None
    ) -> None:
        """
        Add BOS component from database

        Args:
            component_name: Component category or name
            quantity: Quantity needed
            category_filter: Filter by category
            model_filter: Filter by specific model
        """
        # Search for component in database
        components = self.bos_components_db.copy()

        if category_filter:
            components = components[components['category'] == category_filter]

        if model_filter:
            components = components[components['model'] == model_filter]

        # Search by description or model
        if len(components) == 0:
            components = self.bos_components_db[
                self.bos_components_db['category'].str.contains(component_name, case=False, na=False) |
                self.bos_components_db['model'].str.contains(component_name, case=False, na=False)
            ]

        if len(components) == 0:
            # Add as custom item
            self.add_custom_item(
                category='BOS Components',
                item=component_name,
                specification='As per requirement',
                unit='Nos',
                quantity=quantity,
                unit_cost=0,
            )
            return

        # Use first matching component
        comp = components.iloc[0]

        # Calculate total cost based on unit
        if comp['unit'] == 'Box' or comp['unit'] == 'Device' or comp['unit'] == 'Piece':
            total_cost = quantity * comp['cost_inr']
        elif comp['unit'] == 'kW':
            # Quantity is in kW
            total_cost = quantity * comp['cost_inr']
        elif comp['unit'] == 'Meter':
            total_cost = quantity * comp['cost_inr']
        else:
            total_cost = quantity * comp['cost_inr']

        self.bom_items.append({
            'category': f"BOS - {comp['category']}",
            'item': f"{comp['manufacturer']} {comp['model']}",
            'specification': comp['specification'],
            'unit': comp['unit'],
            'quantity': quantity,
            'unit_cost_inr': comp['cost_inr'],
            'total_cost_inr': total_cost,
            'manufacturer': comp['manufacturer'],
            'warranty': 'As per manufacturer',
        })

    def add_custom_item(
        self,
        category: str,
        item: str,
        specification: str,
        unit: str,
        quantity: float,
        unit_cost: float,
        manufacturer: str = "To be determined",
        warranty: str = "As per manufacturer"
    ) -> None:
        """
        Add custom item to BOM

        Args:
            category: Item category
            item: Item name
            specification: Item specification
            unit: Unit of measurement
            quantity: Quantity
            unit_cost: Cost per unit
            manufacturer: Manufacturer name
            warranty: Warranty information
        """
        total_cost = quantity * unit_cost

        self.bom_items.append({
            'category': category,
            'item': item,
            'specification': specification,
            'unit': unit,
            'quantity': quantity,
            'unit_cost_inr': unit_cost,
            'total_cost_inr': total_cost,
            'manufacturer': manufacturer,
            'warranty': warranty,
        })

    def add_mounting_structure(
        self,
        system_capacity_kw: float,
        structure_type: str = "Fixed Tilt-Ground",
        cost_per_kw: Optional[float] = None
    ) -> None:
        """
        Add mounting structure to BOM

        Args:
            system_capacity_kw: System capacity in kW
            structure_type: Type of mounting structure
            cost_per_kw: Cost per kW (if None, uses database)
        """
        # Find in database
        structures = self.bos_components_db[
            (self.bos_components_db['category'].str.contains('Mounting', case=False)) &
            (self.bos_components_db['model'].str.contains(structure_type, case=False))
        ]

        if len(structures) > 0 and cost_per_kw is None:
            cost_per_kw = structures.iloc[0]['cost_inr']
            manufacturer = structures.iloc[0]['manufacturer']
        else:
            cost_per_kw = cost_per_kw or 4500  # Default
            manufacturer = "Standard"

        total_cost = system_capacity_kw * cost_per_kw

        self.bom_items.append({
            'category': 'Mounting Structure',
            'item': structure_type,
            'specification': 'Hot Dip Galvanized Steel Structure',
            'unit': 'kW',
            'quantity': system_capacity_kw,
            'unit_cost_inr': cost_per_kw,
            'total_cost_inr': total_cost,
            'manufacturer': manufacturer,
            'warranty': '25 years',
        })

    def generate_standard_bom(
        self,
        system_design: Dict,
        module_data: pd.Series,
        inverter_data: pd.Series,
        cable_sizing: Dict,
        mounting_type: str = "Fixed Tilt-Ground"
    ) -> pd.DataFrame:
        """
        Generate standard BOM for a complete system

        Args:
            system_design: Complete system design from ElectricalDesigner
            module_data: Selected module data
            inverter_data: Selected inverter data
            cable_sizing: Cable sizing details
            mounting_type: Type of mounting structure

        Returns:
            DataFrame with complete BOM
        """
        # Clear existing items
        self.bom_items = []

        summary = system_design['summary']
        array_config = system_design['array_configuration']
        electrical = system_design['electrical_parameters']

        # Add modules
        self.add_modules(module_data, summary['total_modules'])

        # Add inverters
        self.add_inverters(inverter_data, summary['num_inverters'])

        # Add mounting structure
        self.add_mounting_structure(
            summary['system_dc_capacity_kw'],
            mounting_type
        )

        # Add cables (simplified - in practice would be more detailed)
        # DC String cables
        string_cable_length = cable_sizing.get('dc_string_cable_length_m', 50)
        self.add_custom_item(
            category='Cables - DC',
            item='DC Solar Cable 4 sq.mm',
            specification='1000V, 32A, UV Resistant',
            unit='Meter',
            quantity=summary['total_strings'] * string_cable_length,
            unit_cost=95,
        )

        # DC Array cables
        self.add_custom_item(
            category='Cables - DC',
            item='DC Solar Cable 25 sq.mm',
            specification='1000V, 101A, UV Resistant',
            unit='Meter',
            quantity=summary['num_inverters'] * 100,
            unit_cost=485,
        )

        # AC cables
        self.add_custom_item(
            category='Cables - AC',
            item='AC Power Cable 95 sq.mm Copper',
            specification='1100V, 3.5 Core, XLPE',
            unit='Meter',
            quantity=summary['num_inverters'] * 150,
            unit_cost=2220,
        )

        # Add DCDB
        dcdb_qty = int(np.ceil(summary['total_strings'] / 12))
        self.add_bos_component('DCDB-12S', dcdb_qty, category_filter='DCDB')

        # Add ACDB
        acdb_qty = summary['num_inverters']
        self.add_bos_component('ACDB', acdb_qty, category_filter='ACDB')

        # Add SPDs
        self.add_bos_component('SPD DC', summary['num_inverters'] * 2, category_filter='SPD DC')
        self.add_bos_component('SPD AC', summary['num_inverters'], category_filter='SPD AC')

        # Add monitoring system
        self.add_bos_component('Plant Monitoring', 1, category_filter='Monitoring-Plant')

        # Add weather station
        self.add_bos_component('Weather Station', 1, category_filter='Weather Station')

        # Add earthing
        earthing_rods = int(summary['total_modules'] / 10)
        self.add_bos_component('Earthing Rod', earthing_rods, category_filter='Earthing Rod')

        # Add lightning protection
        lightning_arrestors = max(4, int(summary['system_dc_capacity_kw'] / 500))
        self.add_bos_component('Lightning Arrestor', lightning_arrestors, category_filter='Lightning Arrestor')

        # Add miscellaneous items
        self.add_custom_item(
            category='Installation',
            item='Civil Works',
            specification='Foundation, cable trenching, fencing',
            unit='LS',
            quantity=1,
            unit_cost=summary['system_dc_capacity_kw'] * 5000,
        )

        self.add_custom_item(
            category='Installation',
            item='Installation & Commissioning',
            specification='Complete EPC services',
            unit='LS',
            quantity=1,
            unit_cost=summary['system_dc_capacity_kw'] * 3000,
        )

        return self.get_bom_dataframe()

    def get_bom_dataframe(self) -> pd.DataFrame:
        """
        Get BOM as pandas DataFrame

        Returns:
            DataFrame with BOM items
        """
        if not self.bom_items:
            return pd.DataFrame()

        df = pd.DataFrame(self.bom_items)

        # Add item number
        df.insert(0, 'item_no', range(1, len(df) + 1))

        return df

    def get_cost_summary(self) -> Dict:
        """
        Get cost summary by category

        Returns:
            Dictionary with cost breakdown
        """
        if not self.bom_items:
            return {}

        df = self.get_bom_dataframe()

        # Group by category
        category_costs = df.groupby('category')['total_cost_inr'].sum().to_dict()

        total_cost = df['total_cost_inr'].sum()

        # Calculate percentages
        category_percentages = {
            cat: (cost / total_cost * 100) for cat, cost in category_costs.items()
        }

        return {
            'total_cost_inr': total_cost,
            'category_costs': category_costs,
            'category_percentages': category_percentages,
            'total_items': len(df),
        }

    def export_to_excel(
        self,
        file_path: str,
        project_name: str = "Solar PV System",
        include_summary: bool = True
    ) -> None:
        """
        Export BOM to Excel file

        Args:
            file_path: Output file path
            project_name: Project name for header
            include_summary: Include cost summary sheet
        """
        df = self.get_bom_dataframe()

        if df.empty:
            raise ValueError("BOM is empty, nothing to export")

        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            # Write main BOM
            df.to_excel(writer, sheet_name='BOM', index=False)

            # Format columns
            worksheet = writer.sheets['BOM']

            # Set column widths
            column_widths = {
                'A': 8,   # item_no
                'B': 25,  # category
                'C': 35,  # item
                'D': 40,  # specification
                'E': 10,  # unit
                'F': 12,  # quantity
                'G': 15,  # unit_cost_inr
                'H': 15,  # total_cost_inr
                'I': 20,  # manufacturer
                'J': 20,  # warranty
            }

            for col, width in column_widths.items():
                worksheet.column_dimensions[col].width = width

            # Add summary sheet if requested
            if include_summary:
                summary = self.get_cost_summary()

                summary_data = []
                summary_data.append(['PROJECT', project_name])
                summary_data.append(['DATE', datetime.now().strftime('%Y-%m-%d')])
                summary_data.append([''])
                summary_data.append(['COST SUMMARY'])
                summary_data.append(['Category', 'Cost (INR)', 'Percentage (%)'])

                for cat in sorted(summary['category_costs'].keys()):
                    cost = summary['category_costs'][cat]
                    pct = summary['category_percentages'][cat]
                    summary_data.append([cat, cost, pct])

                summary_data.append([''])
                summary_data.append(['TOTAL', summary['total_cost_inr'], 100.0])
                summary_data.append([''])
                summary_data.append(['Total Items', summary['total_items'], ''])

                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False, header=False)

    def export_to_csv(self, file_path: str) -> None:
        """
        Export BOM to CSV file

        Args:
            file_path: Output file path
        """
        df = self.get_bom_dataframe()

        if df.empty:
            raise ValueError("BOM is empty, nothing to export")

        df.to_csv(file_path, index=False)

    def clear_bom(self) -> None:
        """Clear all BOM items"""
        self.bom_items = []


def calculate_system_costs(
    bom_summary: Dict,
    capacity_kw: float
) -> Dict:
    """
    Calculate system cost metrics

    Args:
        bom_summary: BOM cost summary
        capacity_kw: System capacity in kW

    Returns:
        Dictionary with cost metrics
    """
    total_cost = bom_summary['total_cost_inr']

    cost_per_kw = total_cost / capacity_kw
    cost_per_wp = cost_per_kw / 1000

    # Typical O&M costs (INR/kW/year)
    annual_om_cost = capacity_kw * 8000  # 8000 INR/kW/year

    return {
        'total_capex_inr': total_cost,
        'cost_per_kw_inr': cost_per_kw,
        'cost_per_wp_inr': cost_per_wp,
        'annual_om_cost_inr': annual_om_cost,
        'om_cost_per_kw_year': 8000,
    }
