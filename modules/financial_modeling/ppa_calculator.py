"""
PPA and Revenue Calculator for Solar PPA Projects

Calculates revenue from energy generation, PPA tariffs, tariff escalation,
capacity utilization, RECs, and carbon credits over project lifetime.
"""

from typing import Dict, Optional, List
from dataclasses import dataclass
import pandas as pd
import numpy as np


@dataclass
class PPAParameters:
    """Data class for PPA parameters"""

    # Generation parameters
    annual_generation_kwh: float = 15_000_000  # kWh/year (for reference capacity)
    capacity_mw: float = 10.0  # MW
    capacity_utilization_factor: float = 19.5  # % (CUF)
    degradation_rate_percent: float = 0.5  # % per year

    # PPA tariff
    ppa_tariff_inr_per_kwh: float = 4.5  # INR/kWh
    tariff_escalation_percent: float = 3.0  # % annual

    # Optional revenue streams
    include_recs: bool = False
    rec_price_inr_per_kwh: float = 1.0  # INR/kWh
    rec_escalation_percent: float = 2.0  # % annual

    include_carbon_credits: bool = False
    carbon_credit_inr_per_kwh: float = 0.5  # INR/kWh
    carbon_escalation_percent: float = 2.0  # % annual


class PPACalculator:
    """
    Comprehensive PPA and Revenue calculator for solar projects

    Calculates revenue streams including energy sales, RECs, and carbon credits
    with escalation and degradation over project lifetime.
    """

    def __init__(
        self,
        parameters: Optional[PPAParameters] = None,
        project_lifetime_years: int = 25
    ):
        """
        Initialize PPA calculator

        Args:
            parameters: PPA parameters. Uses defaults if not provided.
            project_lifetime_years: Project lifetime in years
        """
        self.parameters = parameters or PPAParameters()
        self.project_lifetime_years = project_lifetime_years
        self._revenue_schedule = None

    def calculate_annual_generation(self, year: int) -> float:
        """
        Calculate annual generation for a specific year (accounting for degradation)

        Args:
            year: Project year (1-based)

        Returns:
            Annual generation in kWh
        """
        # Apply degradation
        years_elapsed = year - 1
        degradation_factor = (1 - self.parameters.degradation_rate_percent / 100) ** years_elapsed

        # Base generation
        base_generation = self.parameters.annual_generation_kwh

        return base_generation * degradation_factor

    def calculate_annual_revenue(self, year: int) -> Dict[str, float]:
        """
        Calculate revenue for a specific year

        Args:
            year: Project year (1-based)

        Returns:
            Dictionary with revenue breakdown for the year
        """
        # Calculate generation with degradation
        annual_generation = self.calculate_annual_generation(year)

        # Calculate escalated tariff
        years_elapsed = year - 1
        escalated_tariff = self.parameters.ppa_tariff_inr_per_kwh * (
            1 + self.parameters.tariff_escalation_percent / 100
        ) ** years_elapsed

        # Energy revenue
        energy_revenue = annual_generation * escalated_tariff

        # RECs revenue (if included)
        rec_revenue = 0.0
        if self.parameters.include_recs:
            rec_price = self.parameters.rec_price_inr_per_kwh * (
                1 + self.parameters.rec_escalation_percent / 100
            ) ** years_elapsed
            rec_revenue = annual_generation * rec_price

        # Carbon credits revenue (if included)
        carbon_revenue = 0.0
        if self.parameters.include_carbon_credits:
            carbon_price = self.parameters.carbon_credit_inr_per_kwh * (
                1 + self.parameters.carbon_escalation_percent / 100
            ) ** years_elapsed
            carbon_revenue = annual_generation * carbon_price

        # Total revenue
        total_revenue = energy_revenue + rec_revenue + carbon_revenue

        return {
            'year': year,
            'generation_kwh': annual_generation,
            'ppa_tariff': escalated_tariff,
            'energy_revenue': energy_revenue,
            'rec_revenue': rec_revenue,
            'carbon_revenue': carbon_revenue,
            'total_revenue': total_revenue,
            'revenue_per_kwh': total_revenue / annual_generation if annual_generation > 0 else 0,
        }

    def calculate_lifetime_revenue(self) -> pd.DataFrame:
        """
        Calculate revenue schedule for entire project lifetime

        Returns:
            DataFrame with annual revenue breakdown
        """
        revenue_data = []

        for year in range(1, self.project_lifetime_years + 1):
            annual_revenue = self.calculate_annual_revenue(year)
            revenue_data.append(annual_revenue)

        self._revenue_schedule = pd.DataFrame(revenue_data)
        return self._revenue_schedule

    def get_total_lifetime_revenue(self) -> float:
        """
        Get total revenue over project lifetime (nominal)

        Returns:
            Total lifetime revenue
        """
        if self._revenue_schedule is None:
            raise ValueError("Calculate lifetime revenue first")

        return self._revenue_schedule['total_revenue'].sum()

    def get_total_lifetime_generation(self) -> float:
        """
        Get total generation over project lifetime

        Returns:
            Total lifetime generation in kWh
        """
        if self._revenue_schedule is None:
            raise ValueError("Calculate lifetime revenue first")

        return self._revenue_schedule['generation_kwh'].sum()

    def get_npv_revenue(self, discount_rate: float) -> float:
        """
        Get NPV of revenue

        Args:
            discount_rate: Discount rate as decimal (e.g., 0.12 for 12%)

        Returns:
            NPV of revenues
        """
        if self._revenue_schedule is None:
            raise ValueError("Calculate lifetime revenue first")

        npv = 0.0
        for _, row in self._revenue_schedule.iterrows():
            year = int(row['year'])
            revenue = row['total_revenue']
            npv += revenue / ((1 + discount_rate) ** year)

        return npv

    def get_summary(self) -> Dict[str, float]:
        """
        Get summary statistics for revenue

        Returns:
            Dictionary with revenue summary metrics
        """
        if self._revenue_schedule is None:
            raise ValueError("Calculate lifetime revenue first")

        return {
            'year_1_revenue': self._revenue_schedule.iloc[0]['total_revenue'],
            'year_1_generation_kwh': self._revenue_schedule.iloc[0]['generation_kwh'],
            'year_1_avg_tariff': self._revenue_schedule.iloc[0]['revenue_per_kwh'],
            'total_lifetime_revenue': self.get_total_lifetime_revenue(),
            'total_lifetime_generation_kwh': self.get_total_lifetime_generation(),
            'total_lifetime_generation_mwh': self.get_total_lifetime_generation() / 1000,
            'average_annual_revenue': self._revenue_schedule['total_revenue'].mean(),
            'total_energy_revenue': self._revenue_schedule['energy_revenue'].sum(),
            'total_rec_revenue': self._revenue_schedule['rec_revenue'].sum(),
            'total_carbon_revenue': self._revenue_schedule['carbon_revenue'].sum(),
            'capacity_mw': self.parameters.capacity_mw,
        }

    def get_breakdown_by_source(self) -> pd.DataFrame:
        """
        Get revenue breakdown by source

        Returns:
            DataFrame with revenue source breakdown
        """
        if self._revenue_schedule is None:
            raise ValueError("Calculate lifetime revenue first")

        total_revenue = self._revenue_schedule['total_revenue'].sum()

        sources = {
            'Revenue Source': ['Energy Sales', 'RECs', 'Carbon Credits'],
            'Total (INR)': [
                self._revenue_schedule['energy_revenue'].sum(),
                self._revenue_schedule['rec_revenue'].sum(),
                self._revenue_schedule['carbon_revenue'].sum(),
            ],
        }

        df = pd.DataFrame(sources)
        df['Percentage'] = (df['Total (INR)'] / total_revenue * 100) if total_revenue > 0 else 0

        return df

    def calculate_capacity_factor(self) -> Dict[str, float]:
        """
        Calculate capacity factors

        Returns:
            Dictionary with capacity factor metrics
        """
        if self._revenue_schedule is None:
            raise ValueError("Calculate lifetime revenue first")

        # Year 1 capacity factor
        year_1_gen = self._revenue_schedule.iloc[0]['generation_kwh']
        capacity_kw = self.parameters.capacity_mw * 1000
        hours_in_year = 8760

        year_1_cf = (year_1_gen / (capacity_kw * hours_in_year)) * 100

        # Lifetime average capacity factor
        avg_annual_gen = self._revenue_schedule['generation_kwh'].mean()
        avg_cf = (avg_annual_gen / (capacity_kw * hours_in_year)) * 100

        return {
            'year_1_capacity_factor_percent': year_1_cf,
            'lifetime_avg_capacity_factor_percent': avg_cf,
            'hours_per_year': hours_in_year,
            'capacity_kw': capacity_kw,
        }

    def apply_variation(
        self,
        variation_type: str,
        variation_percent: float
    ) -> pd.DataFrame:
        """
        Apply percentage variation for sensitivity analysis

        Args:
            variation_type: Type of variation ('tariff', 'generation', 'both')
            variation_percent: Percentage variation (e.g., 5 for +5%)

        Returns:
            DataFrame with varied revenue schedule
        """
        factor = 1 + (variation_percent / 100)

        # Create modified parameters
        modified_params = PPAParameters(
            annual_generation_kwh=self.parameters.annual_generation_kwh * (
                factor if variation_type in ['generation', 'both'] else 1.0
            ),
            capacity_mw=self.parameters.capacity_mw,
            capacity_utilization_factor=self.parameters.capacity_utilization_factor,
            degradation_rate_percent=self.parameters.degradation_rate_percent,
            ppa_tariff_inr_per_kwh=self.parameters.ppa_tariff_inr_per_kwh * (
                factor if variation_type in ['tariff', 'both'] else 1.0
            ),
            tariff_escalation_percent=self.parameters.tariff_escalation_percent,
            include_recs=self.parameters.include_recs,
            rec_price_inr_per_kwh=self.parameters.rec_price_inr_per_kwh,
            rec_escalation_percent=self.parameters.rec_escalation_percent,
            include_carbon_credits=self.parameters.include_carbon_credits,
            carbon_credit_inr_per_kwh=self.parameters.carbon_credit_inr_per_kwh,
            carbon_escalation_percent=self.parameters.carbon_escalation_percent,
        )

        # Calculate with modified parameters
        temp_calc = PPACalculator(modified_params, self.project_lifetime_years)
        return temp_calc.calculate_lifetime_revenue()

    def export_to_excel(self, filepath: str):
        """
        Export revenue schedule to Excel

        Args:
            filepath: Path to save Excel file
        """
        if self._revenue_schedule is None:
            raise ValueError("Calculate lifetime revenue first")

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Write schedule
            self._revenue_schedule.to_excel(writer, sheet_name='Revenue Schedule', index=False)

            # Write summary
            summary = pd.DataFrame([self.get_summary()])
            summary.to_excel(writer, sheet_name='Summary', index=False)

            # Write breakdown
            breakdown = self.get_breakdown_by_source()
            breakdown.to_excel(writer, sheet_name='Revenue Sources', index=False)

            # Write capacity factors
            cf = pd.DataFrame([self.calculate_capacity_factor()])
            cf.to_excel(writer, sheet_name='Capacity Factors', index=False)


if __name__ == "__main__":
    # Example usage
    params = PPAParameters(
        annual_generation_kwh=15_000_000,
        capacity_mw=10.0,
        ppa_tariff_inr_per_kwh=4.5,
        tariff_escalation_percent=3.0,
        include_recs=True,
        rec_price_inr_per_kwh=1.0,
    )

    calc = PPACalculator(parameters=params, project_lifetime_years=25)
    revenue_schedule = calc.calculate_lifetime_revenue()

    print("Revenue Summary:")
    print("-" * 50)
    summary = calc.get_summary()
    for key, value in summary.items():
        if 'kwh' in key or 'mwh' in key:
            print(f"{key}: {value:,.0f}")
        else:
            print(f"{key}: {value:,.2f}")

    print("\n\nFirst 5 Years Revenue:")
    print("-" * 50)
    print(revenue_schedule.head().to_string(index=False))

    print("\n\nRevenue Sources:")
    print("-" * 50)
    breakdown = calc.get_breakdown_by_source()
    print(breakdown.to_string(index=False))

    print("\n\nCapacity Factors:")
    print("-" * 50)
    cf = calc.calculate_capacity_factor()
    for key, value in cf.items():
        print(f"{key}: {value:.2f}")
