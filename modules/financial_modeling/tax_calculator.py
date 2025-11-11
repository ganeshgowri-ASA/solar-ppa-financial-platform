"""
Tax Calculator for Solar PPA Projects (India)

Calculates taxes with Indian tax laws including accelerated depreciation,
tax shields, MAT (Minimum Alternate Tax), and carry-forward losses.
"""

from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass
import pandas as pd
import numpy as np


@dataclass
class TaxParameters:
    """Data class for tax parameters (India)"""

    # Corporate tax rates
    base_tax_rate_percent: float = 25.17  # Base corporate tax rate
    surcharge_percent: float = 7.0  # Surcharge on tax
    cess_percent: float = 4.0  # Health & Education Cess on (tax + surcharge)

    # Effective tax rate: 25.17% + surcharge + cess ≈ 33.99%
    # Formula: Base * (1 + surcharge%) * (1 + cess%)

    # Depreciation (Accelerated depreciation for solar - WDV method)
    depreciation_year_1_percent: float = 40.0  # Year 1
    depreciation_year_2_onwards_percent: float = 20.0  # Year 2+ (WDV)

    # MAT (Minimum Alternate Tax)
    mat_rate_percent: float = 15.0  # MAT rate
    mat_credit_available: bool = True  # MAT credit can be carried forward

    # Carry forward losses
    loss_carry_forward_years: int = 8  # Years to carry forward losses


class TaxCalculator:
    """
    Comprehensive tax calculator for solar PPA projects in India

    Implements Indian tax regulations including accelerated depreciation,
    tax shields from interest and depreciation, MAT calculations, and
    carry-forward provisions.
    """

    def __init__(
        self,
        parameters: Optional[TaxParameters] = None,
        project_lifetime_years: int = 25
    ):
        """
        Initialize tax calculator

        Args:
            parameters: Tax parameters. Uses defaults if not provided.
            project_lifetime_years: Project lifetime in years
        """
        self.parameters = parameters or TaxParameters()
        self.project_lifetime_years = project_lifetime_years
        self._tax_schedule = None
        self._depreciable_base = None

    def calculate_effective_tax_rate(self) -> float:
        """
        Calculate effective tax rate including surcharge and cess

        Returns:
            Effective tax rate as percentage
        """
        base = self.parameters.base_tax_rate_percent / 100
        surcharge = self.parameters.surcharge_percent / 100
        cess = self.parameters.cess_percent / 100

        # Effective rate = Base * (1 + Surcharge) * (1 + Cess)
        effective = base * (1 + surcharge) * (1 + cess)

        return effective * 100

    def calculate_depreciation_schedule(
        self,
        depreciable_base: float
    ) -> pd.DataFrame:
        """
        Calculate depreciation schedule using accelerated depreciation (WDV)

        Args:
            depreciable_base: Initial depreciable value (typically CAPEX)

        Returns:
            DataFrame with annual depreciation
        """
        self._depreciable_base = depreciable_base

        schedule_data = []
        written_down_value = depreciable_base

        for year in range(1, self.project_lifetime_years + 1):
            # Calculate depreciation
            if year == 1:
                # Year 1: 40% of original cost
                depreciation = depreciable_base * (
                    self.parameters.depreciation_year_1_percent / 100
                )
            else:
                # Year 2+: 20% of WDV
                depreciation = written_down_value * (
                    self.parameters.depreciation_year_2_onwards_percent / 100
                )

            # Update WDV
            written_down_value -= depreciation

            # Ensure WDV doesn't go negative
            if written_down_value < 0:
                depreciation += written_down_value
                written_down_value = 0

            schedule_data.append({
                'year': year,
                'opening_wdv': written_down_value + depreciation,
                'depreciation': depreciation,
                'closing_wdv': written_down_value,
                'depreciation_percent': (
                    (depreciation / depreciable_base * 100) if depreciable_base > 0 else 0
                ),
            })

        return pd.DataFrame(schedule_data)

    def calculate_annual_tax(
        self,
        year: int,
        revenue: float,
        opex: float,
        interest_expense: float,
        depreciation: float,
        carry_forward_loss: float = 0.0
    ) -> Dict[str, float]:
        """
        Calculate tax for a specific year

        Args:
            year: Project year
            revenue: Annual revenue
            opex: Annual operating expenses
            interest_expense: Annual interest expense
            depreciation: Annual depreciation
            carry_forward_loss: Accumulated losses from previous years

        Returns:
            Dictionary with tax calculations
        """
        # Calculate EBITDA
        ebitda = revenue - opex

        # Calculate EBIT (before interest and depreciation)
        ebit = ebitda

        # Calculate PBT (Profit Before Tax)
        pbt = ebit - interest_expense - depreciation

        # Adjust for carry forward losses
        taxable_income = pbt - carry_forward_loss

        # Calculate regular tax
        effective_tax_rate = self.calculate_effective_tax_rate() / 100
        regular_tax = max(0, taxable_income * effective_tax_rate)

        # Calculate MAT (simplified)
        # MAT is typically on book profit, here we approximate
        mat_base = revenue - opex - interest_expense  # Simplified MAT base
        mat_tax = max(0, mat_base * (self.parameters.mat_rate_percent / 100))

        # Actual tax payable (higher of regular tax and MAT)
        tax_payable = max(regular_tax, mat_tax)

        # MAT credit (if MAT > regular tax)
        mat_credit = mat_tax - regular_tax if mat_tax > regular_tax else 0

        # Calculate new carry forward loss
        if taxable_income < 0:
            new_carry_forward_loss = abs(taxable_income)
        else:
            new_carry_forward_loss = 0

        # PAT (Profit After Tax)
        pat = pbt - tax_payable

        return {
            'year': year,
            'revenue': revenue,
            'opex': opex,
            'ebitda': ebitda,
            'interest_expense': interest_expense,
            'depreciation': depreciation,
            'ebit': ebit - interest_expense,
            'pbt': pbt,
            'carry_forward_loss_used': min(carry_forward_loss, max(0, pbt)),
            'taxable_income': taxable_income,
            'regular_tax': regular_tax,
            'mat_tax': mat_tax,
            'tax_payable': tax_payable,
            'mat_credit': mat_credit,
            'effective_tax_rate_percent': (
                (tax_payable / pbt * 100) if pbt > 0 else 0
            ),
            'pat': pat,
            'new_carry_forward_loss': new_carry_forward_loss,
        }

    def calculate_lifetime_taxes(
        self,
        revenue_schedule: pd.DataFrame,
        opex_schedule: pd.DataFrame,
        interest_schedule: pd.DataFrame,
        depreciable_base: float
    ) -> pd.DataFrame:
        """
        Calculate tax schedule for entire project lifetime

        Args:
            revenue_schedule: DataFrame with 'year' and 'total_revenue' columns
            opex_schedule: DataFrame with 'year' and 'total_opex' columns
            interest_schedule: DataFrame with 'year' and 'interest_paid' columns
            depreciable_base: Initial depreciable value

        Returns:
            DataFrame with annual tax calculations
        """
        # Get depreciation schedule
        depreciation_schedule = self.calculate_depreciation_schedule(depreciable_base)

        tax_data = []
        carry_forward_loss = 0.0
        mat_credit_balance = 0.0

        for year in range(1, self.project_lifetime_years + 1):
            # Get revenue for the year
            revenue_row = revenue_schedule[revenue_schedule['year'] == year]
            revenue = revenue_row['total_revenue'].iloc[0] if not revenue_row.empty else 0

            # Get OPEX for the year
            opex_row = opex_schedule[opex_schedule['year'] == year]
            opex = opex_row['total_opex'].iloc[0] if not opex_row.empty else 0

            # Get interest for the year
            interest_row = interest_schedule[interest_schedule['year'] == year]
            interest = interest_row['interest_paid'].iloc[0] if not interest_row.empty else 0

            # Get depreciation for the year
            depreciation_row = depreciation_schedule[depreciation_schedule['year'] == year]
            depreciation = depreciation_row['depreciation'].iloc[0] if not depreciation_row.empty else 0

            # Calculate tax
            annual_tax = self.calculate_annual_tax(
                year, revenue, opex, interest, depreciation, carry_forward_loss
            )

            # Update carry forward loss
            loss_used = annual_tax['carry_forward_loss_used']
            new_loss = annual_tax['new_carry_forward_loss']

            carry_forward_loss = carry_forward_loss - loss_used + new_loss

            # Limit carry forward to maximum years
            # (In practice, would need to track age of each loss)
            if year > self.parameters.loss_carry_forward_years:
                carry_forward_loss = new_loss  # Simplified

            # Add carry forward loss to output
            annual_tax['carry_forward_loss_balance'] = carry_forward_loss

            # Track MAT credit balance (simplified)
            mat_credit_balance += annual_tax['mat_credit']
            annual_tax['mat_credit_balance'] = mat_credit_balance

            tax_data.append(annual_tax)

        self._tax_schedule = pd.DataFrame(tax_data)
        return self._tax_schedule

    def get_tax_shields(self) -> pd.DataFrame:
        """
        Calculate tax shields from depreciation and interest

        Returns:
            DataFrame with tax shield values
        """
        if self._tax_schedule is None:
            raise ValueError("Calculate lifetime taxes first")

        effective_rate = self.calculate_effective_tax_rate() / 100

        shields = []
        for _, row in self._tax_schedule.iterrows():
            depreciation_shield = row['depreciation'] * effective_rate
            interest_shield = row['interest_expense'] * effective_rate
            total_shield = depreciation_shield + interest_shield

            shields.append({
                'year': row['year'],
                'depreciation_shield': depreciation_shield,
                'interest_shield': interest_shield,
                'total_tax_shield': total_shield,
            })

        return pd.DataFrame(shields)

    def get_summary(self) -> Dict[str, float]:
        """
        Get summary tax statistics

        Returns:
            Dictionary with tax summary metrics
        """
        if self._tax_schedule is None:
            raise ValueError("Calculate lifetime taxes first")

        tax_shields = self.get_tax_shields()

        return {
            'effective_tax_rate_percent': self.calculate_effective_tax_rate(),
            'total_taxes_paid': self._tax_schedule['tax_payable'].sum(),
            'total_depreciation': self._tax_schedule['depreciation'].sum(),
            'total_interest_expense': self._tax_schedule['interest_expense'].sum(),
            'total_tax_shields': tax_shields['total_tax_shield'].sum(),
            'total_depreciation_shields': tax_shields['depreciation_shield'].sum(),
            'total_interest_shields': tax_shields['interest_shield'].sum(),
            'total_ebitda': self._tax_schedule['ebitda'].sum(),
            'total_pat': self._tax_schedule['pat'].sum(),
            'average_effective_rate': (
                self._tax_schedule['effective_tax_rate_percent'].mean()
            ),
        }

    def export_to_excel(self, filepath: str):
        """
        Export tax schedule to Excel

        Args:
            filepath: Path to save Excel file
        """
        if self._tax_schedule is None:
            raise ValueError("Calculate lifetime taxes first")

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Write tax schedule
            self._tax_schedule.to_excel(writer, sheet_name='Tax Schedule', index=False)

            # Write tax shields
            shields = self.get_tax_shields()
            shields.to_excel(writer, sheet_name='Tax Shields', index=False)

            # Write summary
            summary = pd.DataFrame([self.get_summary()])
            summary.to_excel(writer, sheet_name='Summary', index=False)


if __name__ == "__main__":
    # Example usage - would typically get these from other calculators
    calc = TaxCalculator(project_lifetime_years=25)

    # Create sample schedules
    years = list(range(1, 26))
    revenue_schedule = pd.DataFrame({
        'year': years,
        'total_revenue': [70_000_000] * 25  # 7 Crore per year
    })

    opex_schedule = pd.DataFrame({
        'year': years,
        'total_opex': [2_000_000] * 25  # 20 Lakhs per year
    })

    # Interest schedule (declining)
    interest_schedule = pd.DataFrame({
        'year': years,
        'interest_paid': [15_000_000 * (0.9 ** (y-1)) for y in years]
    })

    # Calculate taxes
    depreciable_base = 250_000_000  # 25 Crore CAPEX
    tax_schedule = calc.calculate_lifetime_taxes(
        revenue_schedule, opex_schedule, interest_schedule, depreciable_base
    )

    print("Tax Summary:")
    print("-" * 50)
    summary = calc.get_summary()
    for key, value in summary.items():
        print(f"{key}: {value:,.2f}")

    print("\n\nFirst 5 Years Tax Schedule:")
    print("-" * 50)
    print(tax_schedule.head().to_string(index=False))

    print("\n\nFirst 5 Years Tax Shields:")
    print("-" * 50)
    shields = calc.get_tax_shields()
    print(shields.head().to_string(index=False))
