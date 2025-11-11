"""
Debt-Equity Model for Solar PPA Projects

Calculates debt-equity structure, loan repayment schedule, interest calculations,
and debt service coverage ratios for project financing.
"""

from typing import Dict, Optional, Tuple
from dataclasses import dataclass
import pandas as pd
import numpy as np


@dataclass
class DebtParameters:
    """Data class for debt parameters"""

    # Debt-Equity structure
    debt_percent: float = 70.0  # % of total project cost
    equity_percent: float = 30.0  # % of total project cost

    # Loan terms
    interest_rate_percent: float = 9.75  # % per annum
    loan_tenor_years: float = 7.0  # years
    moratorium_period_years: float = 0.5  # years (grace period)

    # Repayment schedule
    repayment_frequency: str = 'quarterly'  # 'monthly', 'quarterly', 'annual'
    repayment_type: str = 'reducing'  # 'reducing' or 'bullet'

    # Fees
    upfront_fee_percent: float = 1.0  # % of loan amount


class DebtEquityModel:
    """
    Comprehensive Debt-Equity model for project financing

    Calculates loan schedules, debt service, interest, principal repayment,
    and debt service coverage ratios.
    """

    def __init__(
        self,
        parameters: Optional[DebtParameters] = None,
        project_lifetime_years: int = 25
    ):
        """
        Initialize Debt-Equity model

        Args:
            parameters: Debt parameters. Uses defaults if not provided.
            project_lifetime_years: Project lifetime in years
        """
        self.parameters = parameters or DebtParameters()
        self.project_lifetime_years = project_lifetime_years
        self._repayment_schedule = None
        self._total_project_cost = None
        self._debt_amount = None
        self._equity_amount = None

    def _get_periods_per_year(self) -> int:
        """Get number of periods per year based on repayment frequency"""
        frequency_map = {
            'monthly': 12,
            'quarterly': 4,
            'annual': 1,
        }
        return frequency_map.get(self.parameters.repayment_frequency, 4)

    def calculate_debt_equity(self, total_project_cost: float) -> Dict[str, float]:
        """
        Calculate debt and equity amounts

        Args:
            total_project_cost: Total project cost (CAPEX)

        Returns:
            Dictionary with debt-equity breakdown
        """
        self._total_project_cost = total_project_cost

        # Calculate debt and equity
        self._debt_amount = total_project_cost * (self.parameters.debt_percent / 100)
        self._equity_amount = total_project_cost * (self.parameters.equity_percent / 100)

        # Calculate upfront fee
        upfront_fee = self._debt_amount * (self.parameters.upfront_fee_percent / 100)

        return {
            'total_project_cost': total_project_cost,
            'debt_amount': self._debt_amount,
            'equity_amount': self._equity_amount,
            'debt_percent': self.parameters.debt_percent,
            'equity_percent': self.parameters.equity_percent,
            'upfront_fee': upfront_fee,
            'net_debt_drawdown': self._debt_amount - upfront_fee,
        }

    def calculate_repayment_schedule(self) -> pd.DataFrame:
        """
        Calculate detailed loan repayment schedule

        Returns:
            DataFrame with period-by-period repayment schedule
        """
        if self._debt_amount is None:
            raise ValueError("Calculate debt-equity first using calculate_debt_equity()")

        periods_per_year = self._get_periods_per_year()
        interest_rate_per_period = self.parameters.interest_rate_percent / 100 / periods_per_year

        # Total number of periods
        total_periods = int(self.parameters.loan_tenor_years * periods_per_year)
        moratorium_periods = int(self.parameters.moratorium_period_years * periods_per_year)
        repayment_periods = total_periods - moratorium_periods

        schedule_data = []
        outstanding_principal = self._debt_amount

        # Calculate EMI for reducing balance method
        if self.parameters.repayment_type == 'reducing' and repayment_periods > 0:
            # EMI formula: P * r * (1+r)^n / ((1+r)^n - 1)
            if interest_rate_per_period > 0:
                emi = (
                    self._debt_amount * interest_rate_per_period *
                    (1 + interest_rate_per_period) ** repayment_periods
                ) / (
                    (1 + interest_rate_per_period) ** repayment_periods - 1
                )
            else:
                emi = self._debt_amount / repayment_periods
        else:
            emi = 0.0

        # Generate schedule
        for period in range(1, total_periods + 1):
            # Calculate year (for reference)
            year = int(np.ceil(period / periods_per_year))

            # Interest for this period
            interest = outstanding_principal * interest_rate_per_period

            # Principal repayment
            if period <= moratorium_periods:
                # During moratorium, only interest is paid
                principal_repayment = 0.0
                total_payment = interest
            elif self.parameters.repayment_type == 'reducing':
                # Reducing balance
                principal_repayment = emi - interest
                total_payment = emi
            else:
                # Bullet payment
                if period == total_periods:
                    principal_repayment = outstanding_principal
                    total_payment = principal_repayment + interest
                else:
                    principal_repayment = 0.0
                    total_payment = interest

            # Update outstanding principal
            outstanding_principal -= principal_repayment

            # Ensure no negative outstanding principal
            if outstanding_principal < 0:
                principal_repayment += outstanding_principal
                outstanding_principal = 0

            schedule_data.append({
                'period': period,
                'year': year,
                'opening_principal': outstanding_principal + principal_repayment,
                'interest': interest,
                'principal': principal_repayment,
                'total_payment': total_payment,
                'closing_principal': outstanding_principal,
            })

        self._repayment_schedule = pd.DataFrame(schedule_data)
        return self._repayment_schedule

    def get_annual_debt_service(self) -> pd.DataFrame:
        """
        Get annual debt service schedule

        Returns:
            DataFrame with annual debt service aggregated from period schedule
        """
        if self._repayment_schedule is None:
            raise ValueError("Calculate repayment schedule first")

        # Aggregate by year
        annual_schedule = self._repayment_schedule.groupby('year').agg({
            'interest': 'sum',
            'principal': 'sum',
            'total_payment': 'sum',
            'closing_principal': 'last',
        }).reset_index()

        annual_schedule.columns = [
            'year', 'interest_paid', 'principal_paid',
            'total_debt_service', 'closing_principal'
        ]

        return annual_schedule

    def calculate_dscr(
        self,
        operating_cash_flows: pd.Series,
        frequency: str = 'annual'
    ) -> pd.DataFrame:
        """
        Calculate Debt Service Coverage Ratio

        Args:
            operating_cash_flows: Series of operating cash flows by period
            frequency: 'period' or 'annual'

        Returns:
            DataFrame with DSCR calculations
        """
        if self._repayment_schedule is None:
            raise ValueError("Calculate repayment schedule first")

        if frequency == 'annual':
            # Get annual debt service
            annual_ds = self.get_annual_debt_service()

            # Calculate DSCR
            dscr_data = []
            for idx, row in annual_ds.iterrows():
                year = int(row['year'])
                if year <= len(operating_cash_flows):
                    cf = operating_cash_flows.iloc[year - 1]
                    ds = row['total_debt_service']
                    dscr = cf / ds if ds > 0 else 0
                    dscr_data.append({
                        'year': year,
                        'operating_cash_flow': cf,
                        'debt_service': ds,
                        'dscr': dscr,
                    })

            return pd.DataFrame(dscr_data)
        else:
            # Period-wise DSCR (would need period-wise cash flows)
            raise NotImplementedError("Period-wise DSCR not yet implemented")

    def get_debt_metrics(self, ebitda_series: Optional[pd.Series] = None) -> Dict[str, float]:
        """
        Get debt-related metrics

        Args:
            ebitda_series: Optional series of annual EBITDA for debt/EBITDA ratio

        Returns:
            Dictionary with debt metrics
        """
        if self._repayment_schedule is None:
            raise ValueError("Calculate repayment schedule first")

        annual_schedule = self.get_annual_debt_service()

        metrics = {
            'total_debt': self._debt_amount,
            'total_equity': self._equity_amount,
            'debt_equity_ratio': self._debt_amount / self._equity_amount if self._equity_amount > 0 else 0,
            'total_interest': annual_schedule['interest_paid'].sum(),
            'total_principal': annual_schedule['principal_paid'].sum(),
            'total_debt_service': annual_schedule['total_debt_service'].sum(),
            'average_interest_rate': self.parameters.interest_rate_percent,
            'loan_tenor_years': self.parameters.loan_tenor_years,
        }

        # Calculate debt/EBITDA ratio if EBITDA provided
        if ebitda_series is not None and len(ebitda_series) > 0:
            # First year EBITDA
            first_year_ebitda = ebitda_series.iloc[0]
            metrics['debt_to_ebitda_year1'] = (
                self._debt_amount / first_year_ebitda if first_year_ebitda > 0 else 0
            )

        return metrics

    def get_summary(self) -> Dict[str, float]:
        """
        Get summary of debt-equity structure

        Returns:
            Dictionary with summary metrics
        """
        if self._debt_amount is None:
            raise ValueError("Calculate debt-equity first")

        if self._repayment_schedule is not None:
            annual_schedule = self.get_annual_debt_service()
            year_1_debt_service = annual_schedule.iloc[0]['total_debt_service']
            avg_annual_debt_service = annual_schedule['total_debt_service'].mean()
        else:
            year_1_debt_service = 0
            avg_annual_debt_service = 0

        return {
            'total_project_cost': self._total_project_cost,
            'debt_amount': self._debt_amount,
            'equity_amount': self._equity_amount,
            'debt_percent': self.parameters.debt_percent,
            'equity_percent': self.parameters.equity_percent,
            'interest_rate_percent': self.parameters.interest_rate_percent,
            'loan_tenor_years': self.parameters.loan_tenor_years,
            'year_1_debt_service': year_1_debt_service,
            'average_annual_debt_service': avg_annual_debt_service,
        }

    def export_to_excel(self, filepath: str):
        """
        Export debt schedule to Excel

        Args:
            filepath: Path to save Excel file
        """
        if self._repayment_schedule is None:
            raise ValueError("Calculate repayment schedule first")

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Write period schedule
            self._repayment_schedule.to_excel(
                writer, sheet_name='Repayment Schedule', index=False
            )

            # Write annual schedule
            annual_schedule = self.get_annual_debt_service()
            annual_schedule.to_excel(writer, sheet_name='Annual Debt Service', index=False)

            # Write summary
            summary = pd.DataFrame([self.get_summary()])
            summary.to_excel(writer, sheet_name='Summary', index=False)


if __name__ == "__main__":
    # Example usage
    params = DebtParameters(
        debt_percent=70.0,
        equity_percent=30.0,
        interest_rate_percent=9.75,
        loan_tenor_years=7.0,
        moratorium_period_years=0.5,
        repayment_frequency='quarterly',
    )

    model = DebtEquityModel(parameters=params)

    # Calculate for 250 Crore project
    total_capex = 250_000_000
    debt_equity = model.calculate_debt_equity(total_capex)

    print("Debt-Equity Structure:")
    print("-" * 50)
    for key, value in debt_equity.items():
        print(f"{key}: {value:,.2f}")

    # Calculate repayment schedule
    schedule = model.calculate_repayment_schedule()

    print("\n\nLoan Repayment Summary:")
    print("-" * 50)
    summary = model.get_summary()
    for key, value in summary.items():
        print(f"{key}: {value:,.2f}")

    print("\n\nFirst 8 Periods (2 years) of Repayment:")
    print("-" * 50)
    print(schedule.head(8).to_string(index=False))

    print("\n\nAnnual Debt Service (First 5 Years):")
    print("-" * 50)
    annual = model.get_annual_debt_service()
    print(annual.head().to_string(index=False))
