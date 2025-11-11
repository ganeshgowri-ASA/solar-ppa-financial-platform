"""
CAPEX Calculator for Solar PPA Projects

Calculates all capital expenditure components including modules, inverters,
balance of system, civil works, land costs, EPC margins, and contingency.
"""

from typing import Dict, Optional
from dataclasses import dataclass, field
import pandas as pd
import numpy as np


@dataclass
class CAPEXComponents:
    """Data class for CAPEX component costs"""

    # PV System Components
    pv_modules_inr_per_wp: float = 12.0  # INR/Wp
    inverters_inr_per_wp: float = 1.5  # INR/Wp
    mounting_structures_inr_per_wp: float = 2.5  # INR/Wp
    cables_connectors_inr_per_wp: float = 1.0  # INR/Wp
    dcdb_inr_per_wp: float = 0.5  # INR/Wp
    acdb_inr_per_wp: float = 0.3  # INR/Wp
    transformers_inr_per_wp: float = 0.8  # INR/Wp
    transmission_lines_inr_per_wp: float = 1.2  # INR/Wp

    # Civil and Infrastructure
    civil_foundation_inr_per_wp: float = 2.0  # INR/Wp
    land_cost_inr_per_acre: float = 500000  # INR/acre
    land_acres_per_mw: float = 5.0  # acres/MW

    # Soft Costs
    epc_margin_percent: float = 8.0  # % of hardware cost
    development_cost_inr_per_wp: float = 0.5  # INR/Wp
    contingency_percent: float = 5.0  # % of total cost

    # Currency conversion (if needed)
    exchange_rate_inr_usd: float = 83.0  # INR/USD


class CAPEXCalculator:
    """
    Comprehensive CAPEX calculator for solar PPA projects

    Calculates total capital expenditure including all system components,
    civil works, land costs, EPC margins, and contingency.
    """

    def __init__(self, components: Optional[CAPEXComponents] = None):
        """
        Initialize CAPEX calculator

        Args:
            components: CAPEX component costs. Uses defaults if not provided.
        """
        self.components = components or CAPEXComponents()
        self._capex_breakdown = {}

    def calculate(self, capacity_mw: float) -> Dict[str, float]:
        """
        Calculate total CAPEX and breakdown

        Args:
            capacity_mw: Project capacity in MW

        Returns:
            Dictionary with CAPEX breakdown and totals
        """
        capacity_wp = capacity_mw * 1_000_000  # Convert MW to Wp

        # Hardware costs
        pv_modules = capacity_wp * self.components.pv_modules_inr_per_wp
        inverters = capacity_wp * self.components.inverters_inr_per_wp
        mounting = capacity_wp * self.components.mounting_structures_inr_per_wp
        cables = capacity_wp * self.components.cables_connectors_inr_per_wp
        dcdb = capacity_wp * self.components.dcdb_inr_per_wp
        acdb = capacity_wp * self.components.acdb_inr_per_wp
        transformers = capacity_wp * self.components.transformers_inr_per_wp
        transmission = capacity_wp * self.components.transmission_lines_inr_per_wp

        hardware_subtotal = (
            pv_modules + inverters + mounting + cables +
            dcdb + acdb + transformers + transmission
        )

        # Civil and infrastructure
        civil_foundation = capacity_wp * self.components.civil_foundation_inr_per_wp
        land_area_acres = capacity_mw * self.components.land_acres_per_mw
        land_cost = land_area_acres * self.components.land_cost_inr_per_acre

        civil_subtotal = civil_foundation + land_cost

        # Soft costs
        epc_margin = hardware_subtotal * (self.components.epc_margin_percent / 100)
        development_cost = capacity_wp * self.components.development_cost_inr_per_wp

        # Subtotal before contingency
        subtotal_before_contingency = (
            hardware_subtotal + civil_subtotal + epc_margin + development_cost
        )

        # Contingency
        contingency = subtotal_before_contingency * (
            self.components.contingency_percent / 100
        )

        # Total CAPEX
        total_capex = subtotal_before_contingency + contingency

        # Calculate per unit costs
        capex_per_mw = total_capex / capacity_mw
        capex_per_wp = total_capex / capacity_wp

        # Store breakdown
        self._capex_breakdown = {
            # Hardware components
            'pv_modules': pv_modules,
            'inverters': inverters,
            'mounting_structures': mounting,
            'cables_connectors': cables,
            'dcdb': dcdb,
            'acdb': acdb,
            'transformers': transformers,
            'transmission_lines': transmission,
            'hardware_subtotal': hardware_subtotal,

            # Civil and infrastructure
            'civil_foundation': civil_foundation,
            'land_cost': land_cost,
            'land_area_acres': land_area_acres,
            'civil_subtotal': civil_subtotal,

            # Soft costs
            'epc_margin': epc_margin,
            'development_cost': development_cost,

            # Totals
            'subtotal_before_contingency': subtotal_before_contingency,
            'contingency': contingency,
            'total_capex': total_capex,
            'capex_per_mw': capex_per_mw,
            'capex_per_wp': capex_per_wp,

            # Project details
            'capacity_mw': capacity_mw,
            'capacity_wp': capacity_wp,
        }

        return self._capex_breakdown

    def get_breakdown_dataframe(self) -> pd.DataFrame:
        """
        Get CAPEX breakdown as a formatted DataFrame

        Returns:
            DataFrame with component costs and percentages
        """
        if not self._capex_breakdown:
            raise ValueError("Calculate CAPEX first using calculate() method")

        total = self._capex_breakdown['total_capex']

        data = {
            'Component': [
                'PV Modules',
                'Inverters',
                'Mounting Structures',
                'Cables & Connectors',
                'DCDB',
                'ACDB',
                'Transformers',
                'Transmission Lines',
                'Hardware Subtotal',
                '',
                'Civil & Foundation',
                'Land Cost',
                'Civil Subtotal',
                '',
                'EPC Margin',
                'Development Cost',
                '',
                'Subtotal',
                'Contingency',
                '',
                'TOTAL CAPEX',
            ],
            'Cost (INR)': [
                self._capex_breakdown['pv_modules'],
                self._capex_breakdown['inverters'],
                self._capex_breakdown['mounting_structures'],
                self._capex_breakdown['cables_connectors'],
                self._capex_breakdown['dcdb'],
                self._capex_breakdown['acdb'],
                self._capex_breakdown['transformers'],
                self._capex_breakdown['transmission_lines'],
                self._capex_breakdown['hardware_subtotal'],
                0,
                self._capex_breakdown['civil_foundation'],
                self._capex_breakdown['land_cost'],
                self._capex_breakdown['civil_subtotal'],
                0,
                self._capex_breakdown['epc_margin'],
                self._capex_breakdown['development_cost'],
                0,
                self._capex_breakdown['subtotal_before_contingency'],
                self._capex_breakdown['contingency'],
                0,
                total,
            ],
            'Percentage (%)': [
                (self._capex_breakdown['pv_modules'] / total) * 100,
                (self._capex_breakdown['inverters'] / total) * 100,
                (self._capex_breakdown['mounting_structures'] / total) * 100,
                (self._capex_breakdown['cables_connectors'] / total) * 100,
                (self._capex_breakdown['dcdb'] / total) * 100,
                (self._capex_breakdown['acdb'] / total) * 100,
                (self._capex_breakdown['transformers'] / total) * 100,
                (self._capex_breakdown['transmission_lines'] / total) * 100,
                (self._capex_breakdown['hardware_subtotal'] / total) * 100,
                0,
                (self._capex_breakdown['civil_foundation'] / total) * 100,
                (self._capex_breakdown['land_cost'] / total) * 100,
                (self._capex_breakdown['civil_subtotal'] / total) * 100,
                0,
                (self._capex_breakdown['epc_margin'] / total) * 100,
                (self._capex_breakdown['development_cost'] / total) * 100,
                0,
                (self._capex_breakdown['subtotal_before_contingency'] / total) * 100,
                (self._capex_breakdown['contingency'] / total) * 100,
                0,
                100.0,
            ]
        }

        df = pd.DataFrame(data)
        return df

    def get_summary(self) -> Dict[str, float]:
        """
        Get summary metrics

        Returns:
            Dictionary with key CAPEX metrics
        """
        if not self._capex_breakdown:
            raise ValueError("Calculate CAPEX first using calculate() method")

        return {
            'total_capex_inr': self._capex_breakdown['total_capex'],
            'total_capex_crore': self._capex_breakdown['total_capex'] / 10_000_000,
            'capex_per_mw_inr': self._capex_breakdown['capex_per_mw'],
            'capex_per_mw_crore': self._capex_breakdown['capex_per_mw'] / 10_000_000,
            'capex_per_wp_inr': self._capex_breakdown['capex_per_wp'],
            'capacity_mw': self._capex_breakdown['capacity_mw'],
            'land_area_acres': self._capex_breakdown['land_area_acres'],
        }

    def apply_variation(self, variation_percent: float) -> Dict[str, float]:
        """
        Apply a percentage variation to CAPEX (for sensitivity analysis)

        Args:
            variation_percent: Percentage variation (e.g., 10 for +10%, -10 for -10%)

        Returns:
            Updated CAPEX breakdown with variation applied
        """
        if not self._capex_breakdown:
            raise ValueError("Calculate CAPEX first using calculate() method")

        factor = 1 + (variation_percent / 100)
        capacity_mw = self._capex_breakdown['capacity_mw']

        # Create modified components
        modified_components = CAPEXComponents(
            pv_modules_inr_per_wp=self.components.pv_modules_inr_per_wp * factor,
            inverters_inr_per_wp=self.components.inverters_inr_per_wp * factor,
            mounting_structures_inr_per_wp=self.components.mounting_structures_inr_per_wp * factor,
            cables_connectors_inr_per_wp=self.components.cables_connectors_inr_per_wp * factor,
            dcdb_inr_per_wp=self.components.dcdb_inr_per_wp * factor,
            acdb_inr_per_wp=self.components.acdb_inr_per_wp * factor,
            transformers_inr_per_wp=self.components.transformers_inr_per_wp * factor,
            transmission_lines_inr_per_wp=self.components.transmission_lines_inr_per_wp * factor,
            civil_foundation_inr_per_wp=self.components.civil_foundation_inr_per_wp * factor,
            land_cost_inr_per_acre=self.components.land_cost_inr_per_acre * factor,
            land_acres_per_mw=self.components.land_acres_per_mw,
            epc_margin_percent=self.components.epc_margin_percent,
            development_cost_inr_per_wp=self.components.development_cost_inr_per_wp * factor,
            contingency_percent=self.components.contingency_percent,
        )

        # Calculate with modified components
        temp_calc = CAPEXCalculator(modified_components)
        return temp_calc.calculate(capacity_mw)

    def convert_to_currency(self, currency: str = 'USD') -> Dict[str, float]:
        """
        Convert CAPEX to different currency

        Args:
            currency: Target currency ('USD', 'EUR', etc.)

        Returns:
            CAPEX breakdown in target currency
        """
        if not self._capex_breakdown:
            raise ValueError("Calculate CAPEX first using calculate() method")

        if currency == 'USD':
            rate = self.components.exchange_rate_inr_usd
        else:
            raise ValueError(f"Currency {currency} not supported")

        converted = {}
        for key, value in self._capex_breakdown.items():
            if isinstance(value, (int, float)) and 'inr' in key.lower():
                converted[key.replace('inr', currency.lower())] = value / rate
            elif isinstance(value, (int, float)) and key not in ['capacity_mw', 'capacity_wp', 'land_area_acres']:
                converted[key] = value / rate
            else:
                converted[key] = value

        return converted


if __name__ == "__main__":
    # Example usage
    calc = CAPEXCalculator()
    result = calc.calculate(capacity_mw=10.0)

    print("CAPEX Summary:")
    print("-" * 50)
    summary = calc.get_summary()
    for key, value in summary.items():
        print(f"{key}: {value:,.2f}")

    print("\n\nDetailed Breakdown:")
    print("-" * 50)
    df = calc.get_breakdown_dataframe()
    print(df.to_string(index=False))
