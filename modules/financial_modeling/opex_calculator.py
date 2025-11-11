"""
OPEX Calculator for Solar PPA Projects

Calculates operational expenditure including O&M, insurance, land lease,
administration, asset management, and escalation over project lifetime.
"""

from typing import Dict, Optional, List
from dataclasses import dataclass
import pandas as pd
import numpy as np


@dataclass
class OPEXComponents:
    """Data class for OPEX component costs"""

    # Annual costs (Year 1)
    om_cost_inr_per_kw_year: float = 150.0  # INR/kW/year
    insurance_percent_capex: float = 0.5  # % of CAPEX
    land_lease_annual_inr: float = 50000.0  # INR/year (if applicable)
    administration_inr_year: float = 500000.0  # INR/year
    asset_management_inr_year: float = 300000.0  # INR/year

    # Escalation rates
    om_escalation_percent: float = 3.0  # % annual
    insurance_escalation_percent: float = 2.0  # % annual
    land_lease_escalation_percent: float = 3.0  # % annual
    admin_escalation_percent: float = 2.5  # % annual

    # Major maintenance (one-time events)
    inverter_replacement_year: int = 12  # Year to replace inverters
    inverter_replacement_cost_percent_capex: float = 5.0  # % of CAPEX


class OPEXCalculator:
    """
    Comprehensive OPEX calculator for solar PPA projects

    Calculates operational expenditure with escalation over project lifetime,
    including recurring costs and major maintenance events.
    """

    def __init__(
        self,
        components: Optional[OPEXComponents] = None,
        project_lifetime_years: int = 25
    ):
        """
        Initialize OPEX calculator

        Args:
            components: OPEX component costs. Uses defaults if not provided.
            project_lifetime_years: Project lifetime in years
        """
        self.components = components or OPEXComponents()
        self.project_lifetime_years = project_lifetime_years
        self._opex_schedule = None

    def calculate_annual_opex(
        self,
        capacity_mw: float,
        total_capex: float,
        year: int = 1
    ) -> Dict[str, float]:
        """
        Calculate OPEX for a specific year

        Args:
            capacity_mw: Project capacity in MW
            total_capex: Total CAPEX (for insurance calculation)
            year: Project year (1-based)

        Returns:
            Dictionary with OPEX breakdown for the year
        """
        capacity_kw = capacity_mw * 1000

        # Calculate base costs (Year 1)
        om_base = capacity_kw * self.components.om_cost_inr_per_kw_year
        insurance_base = total_capex * (self.components.insurance_percent_capex / 100)
        land_lease_base = self.components.land_lease_annual_inr
        admin_base = self.components.administration_inr_year
        asset_mgmt_base = self.components.asset_management_inr_year

        # Apply escalation
        years_elapsed = year - 1
        om_cost = om_base * (1 + self.components.om_escalation_percent / 100) ** years_elapsed
        insurance_cost = insurance_base * (1 + self.components.insurance_escalation_percent / 100) ** years_elapsed
        land_lease = land_lease_base * (1 + self.components.land_lease_escalation_percent / 100) ** years_elapsed
        admin = admin_base * (1 + self.components.admin_escalation_percent / 100) ** years_elapsed
        asset_mgmt = asset_mgmt_base * (1 + self.components.admin_escalation_percent / 100) ** years_elapsed

        # Check for major maintenance
        major_maintenance = 0.0
        if year == self.components.inverter_replacement_year:
            major_maintenance = total_capex * (
                self.components.inverter_replacement_cost_percent_capex / 100
            )

        # Total annual OPEX
        total_annual_opex = (
            om_cost + insurance_cost + land_lease + admin + asset_mgmt + major_maintenance
        )

        return {
            'year': year,
            'om_cost': om_cost,
            'insurance': insurance_cost,
            'land_lease': land_lease,
            'administration': admin,
            'asset_management': asset_mgmt,
            'major_maintenance': major_maintenance,
            'total_opex': total_annual_opex,
            'opex_per_kw': total_annual_opex / capacity_kw,
        }

    def calculate_lifetime_opex(
        self,
        capacity_mw: float,
        total_capex: float
    ) -> pd.DataFrame:
        """
        Calculate OPEX schedule for entire project lifetime

        Args:
            capacity_mw: Project capacity in MW
            total_capex: Total CAPEX

        Returns:
            DataFrame with annual OPEX breakdown
        """
        opex_data = []

        for year in range(1, self.project_lifetime_years + 1):
            annual_opex = self.calculate_annual_opex(capacity_mw, total_capex, year)
            opex_data.append(annual_opex)

        self._opex_schedule = pd.DataFrame(opex_data)
        return self._opex_schedule

    def get_total_lifetime_opex(self) -> float:
        """
        Get total OPEX over project lifetime (nominal)

        Returns:
            Total lifetime OPEX
        """
        if self._opex_schedule is None:
            raise ValueError("Calculate lifetime OPEX first")

        return self._opex_schedule['total_opex'].sum()

    def get_npv_opex(self, discount_rate: float) -> float:
        """
        Get NPV of OPEX

        Args:
            discount_rate: Discount rate as decimal (e.g., 0.12 for 12%)

        Returns:
            NPV of OPEX costs
        """
        if self._opex_schedule is None:
            raise ValueError("Calculate lifetime OPEX first")

        npv = 0.0
        for _, row in self._opex_schedule.iterrows():
            year = int(row['year'])
            opex = row['total_opex']
            npv += opex / ((1 + discount_rate) ** year)

        return npv

    def get_summary(self) -> Dict[str, float]:
        """
        Get summary statistics for OPEX

        Returns:
            Dictionary with OPEX summary metrics
        """
        if self._opex_schedule is None:
            raise ValueError("Calculate lifetime OPEX first")

        return {
            'year_1_opex': self._opex_schedule.iloc[0]['total_opex'],
            'year_1_opex_per_kw': self._opex_schedule.iloc[0]['opex_per_kw'],
            'total_lifetime_opex': self.get_total_lifetime_opex(),
            'average_annual_opex': self._opex_schedule['total_opex'].mean(),
            'max_annual_opex': self._opex_schedule['total_opex'].max(),
            'min_annual_opex': self._opex_schedule['total_opex'].min(),
            'total_om_costs': self._opex_schedule['om_cost'].sum(),
            'total_insurance': self._opex_schedule['insurance'].sum(),
            'total_major_maintenance': self._opex_schedule['major_maintenance'].sum(),
        }

    def get_breakdown_by_category(self) -> pd.DataFrame:
        """
        Get OPEX breakdown by category over time

        Returns:
            DataFrame with category breakdown
        """
        if self._opex_schedule is None:
            raise ValueError("Calculate lifetime OPEX first")

        categories = ['om_cost', 'insurance', 'land_lease', 'administration',
                     'asset_management', 'major_maintenance']

        breakdown = {
            'Category': categories,
            'Total (INR)': [self._opex_schedule[cat].sum() for cat in categories],
            'Percentage': [
                (self._opex_schedule[cat].sum() / self._opex_schedule['total_opex'].sum()) * 100
                for cat in categories
            ]
        }

        return pd.DataFrame(breakdown)

    def apply_variation(
        self,
        capacity_mw: float,
        total_capex: float,
        variation_percent: float
    ) -> pd.DataFrame:
        """
        Apply percentage variation to OPEX (for sensitivity analysis)

        Args:
            capacity_mw: Project capacity in MW
            total_capex: Total CAPEX
            variation_percent: Percentage variation (e.g., 10 for +10%)

        Returns:
            DataFrame with varied OPEX schedule
        """
        factor = 1 + (variation_percent / 100)

        # Create modified components
        modified_components = OPEXComponents(
            om_cost_inr_per_kw_year=self.components.om_cost_inr_per_kw_year * factor,
            insurance_percent_capex=self.components.insurance_percent_capex,
            land_lease_annual_inr=self.components.land_lease_annual_inr * factor,
            administration_inr_year=self.components.administration_inr_year * factor,
            asset_management_inr_year=self.components.asset_management_inr_year * factor,
            om_escalation_percent=self.components.om_escalation_percent,
            insurance_escalation_percent=self.components.insurance_escalation_percent,
            land_lease_escalation_percent=self.components.land_lease_escalation_percent,
            admin_escalation_percent=self.components.admin_escalation_percent,
            inverter_replacement_year=self.components.inverter_replacement_year,
            inverter_replacement_cost_percent_capex=self.components.inverter_replacement_cost_percent_capex * factor,
        )

        # Calculate with modified components
        temp_calc = OPEXCalculator(modified_components, self.project_lifetime_years)
        return temp_calc.calculate_lifetime_opex(capacity_mw, total_capex)

    def export_to_excel(self, filepath: str):
        """
        Export OPEX schedule to Excel

        Args:
            filepath: Path to save Excel file
        """
        if self._opex_schedule is None:
            raise ValueError("Calculate lifetime OPEX first")

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Write schedule
            self._opex_schedule.to_excel(writer, sheet_name='OPEX Schedule', index=False)

            # Write summary
            summary = pd.DataFrame([self.get_summary()])
            summary.to_excel(writer, sheet_name='Summary', index=False)

            # Write breakdown
            breakdown = self.get_breakdown_by_category()
            breakdown.to_excel(writer, sheet_name='Category Breakdown', index=False)


if __name__ == "__main__":
    # Example usage
    calc = OPEXCalculator(project_lifetime_years=25)

    # Calculate for 10 MW project with 250 Crore CAPEX
    capacity_mw = 10.0
    total_capex = 250_000_000  # 25 Crore

    opex_schedule = calc.calculate_lifetime_opex(capacity_mw, total_capex)

    print("OPEX Summary:")
    print("-" * 50)
    summary = calc.get_summary()
    for key, value in summary.items():
        print(f"{key}: {value:,.2f}")

    print("\n\nFirst 5 Years OPEX:")
    print("-" * 50)
    print(opex_schedule.head().to_string(index=False))

    print("\n\nCategory Breakdown:")
    print("-" * 50)
    breakdown = calc.get_breakdown_by_category()
    print(breakdown.to_string(index=False))
