"""
Cash Flow Engine for Solar PPA Projects

Integrates all financial components to generate comprehensive cash flow statements
including operating cash flow, debt service, taxes, and free cash flows.
"""

from typing import Dict, Optional
import pandas as pd
import numpy as np

from .capex_calculator import CAPEXCalculator, CAPEXComponents
from .opex_calculator import OPEXCalculator, OPEXComponents
from .ppa_calculator import PPACalculator, PPAParameters
from .debt_equity_model import DebtEquityModel, DebtParameters
from .tax_calculator import TaxCalculator, TaxParameters


class CashFlowEngine:
    """
    Comprehensive cash flow engine for solar PPA projects

    Integrates CAPEX, OPEX, revenue, debt, and tax calculations to generate
    complete cash flow statements with FCFF, FCFE, and dividend distributions.
    """

    def __init__(
        self,
        capacity_mw: float,
        project_lifetime_years: int = 25,
        capex_components: Optional[CAPEXComponents] = None,
        opex_components: Optional[OPEXComponents] = None,
        ppa_parameters: Optional[PPAParameters] = None,
        debt_parameters: Optional[DebtParameters] = None,
        tax_parameters: Optional[TaxParameters] = None,
    ):
        """
        Initialize cash flow engine

        Args:
            capacity_mw: Project capacity in MW
            project_lifetime_years: Project lifetime in years
            capex_components: CAPEX parameters
            opex_components: OPEX parameters
            ppa_parameters: PPA/Revenue parameters
            debt_parameters: Debt parameters
            tax_parameters: Tax parameters
        """
        self.capacity_mw = capacity_mw
        self.project_lifetime_years = project_lifetime_years

        # Initialize calculators
        self.capex_calc = CAPEXCalculator(capex_components)
        self.opex_calc = OPEXCalculator(opex_components, project_lifetime_years)
        self.ppa_calc = PPACalculator(ppa_parameters, project_lifetime_years)
        self.debt_model = DebtEquityModel(debt_parameters, project_lifetime_years)
        self.tax_calc = TaxCalculator(tax_parameters, project_lifetime_years)

        # Storage for calculated schedules
        self._capex_result = None
        self._revenue_schedule = None
        self._opex_schedule = None
        self._debt_schedule = None
        self._tax_schedule = None
        self._cashflow_statement = None

    def calculate_all_schedules(self) -> Dict[str, pd.DataFrame]:
        """
        Calculate all financial schedules

        Returns:
            Dictionary with all calculated schedules
        """
        # 1. Calculate CAPEX
        self._capex_result = self.capex_calc.calculate(self.capacity_mw)
        total_capex = self._capex_result['total_capex']

        # 2. Calculate Revenue Schedule
        self._revenue_schedule = self.ppa_calc.calculate_lifetime_revenue()

        # 3. Calculate OPEX Schedule
        self._opex_schedule = self.opex_calc.calculate_lifetime_opex(
            self.capacity_mw, total_capex
        )

        # 4. Calculate Debt-Equity and Repayment Schedule
        self.debt_model.calculate_debt_equity(total_capex)
        self.debt_model.calculate_repayment_schedule()
        self._debt_schedule = self.debt_model.get_annual_debt_service()

        # 5. Calculate Tax Schedule
        self._tax_schedule = self.tax_calc.calculate_lifetime_taxes(
            self._revenue_schedule,
            self._opex_schedule,
            self._debt_schedule,
            total_capex
        )

        return {
            'capex': self._capex_result,
            'revenue': self._revenue_schedule,
            'opex': self._opex_schedule,
            'debt': self._debt_schedule,
            'tax': self._tax_schedule,
        }

    def generate_cashflow_statement(self) -> pd.DataFrame:
        """
        Generate comprehensive cash flow statement

        Returns:
            DataFrame with complete cash flow statement
        """
        if self._revenue_schedule is None:
            self.calculate_all_schedules()

        cashflow_data = []
        total_capex = self._capex_result['total_capex']
        equity_amount = self.debt_model._equity_amount

        for year in range(0, self.project_lifetime_years + 1):
            if year == 0:
                # Year 0: Initial investment
                cashflow_data.append({
                    'year': 0,
                    'revenue': 0,
                    'opex': 0,
                    'ebitda': 0,
                    'depreciation': 0,
                    'interest_expense': 0,
                    'ebt': 0,
                    'taxes': 0,
                    'pat': 0,
                    'add_back_depreciation': 0,
                    'operating_cash_flow': 0,
                    'capex': -total_capex,
                    'debt_drawdown': self.debt_model._debt_amount,
                    'equity_investment': -equity_amount,
                    'principal_repayment': 0,
                    'interest_payment': 0,
                    'total_debt_service': 0,
                    'fcff': -total_capex,
                    'fcfe': -equity_amount,
                    'cumulative_fcfe': -equity_amount,
                })
            else:
                # Operating years
                rev_row = self._revenue_schedule[self._revenue_schedule['year'] == year].iloc[0]
                opex_row = self._opex_schedule[self._opex_schedule['year'] == year].iloc[0]
                tax_row = self._tax_schedule[self._tax_schedule['year'] == year].iloc[0]

                # Get debt service if within loan tenor
                if year <= len(self._debt_schedule):
                    debt_row = self._debt_schedule[self._debt_schedule['year'] == year].iloc[0]
                    interest_payment = debt_row['interest_paid']
                    principal_repayment = debt_row['principal_paid']
                    total_debt_service = debt_row['total_debt_service']
                else:
                    interest_payment = 0
                    principal_repayment = 0
                    total_debt_service = 0

                # Calculate cash flows
                revenue = rev_row['total_revenue']
                opex = opex_row['total_opex']
                ebitda = tax_row['ebitda']
                depreciation = tax_row['depreciation']
                interest_expense = tax_row['interest_expense']
                ebt = tax_row['pbt']
                taxes = tax_row['tax_payable']
                pat = tax_row['pat']

                # Operating cash flow = PAT + Depreciation
                operating_cash_flow = pat + depreciation

                # Free Cash Flow to Firm (FCFF)
                # FCFF = Operating Cash Flow - CAPEX + Interest*(1-tax)
                # For ongoing operations (no new CAPEX)
                fcff = operating_cash_flow + interest_expense * (1 - 0.34)

                # Free Cash Flow to Equity (FCFE)
                # FCFE = Operating Cash Flow - Debt Service
                fcfe = operating_cash_flow - total_debt_service

                # Cumulative FCFE
                if year == 1:
                    cumulative_fcfe = -equity_amount + fcfe
                else:
                    prev_cumulative = cashflow_data[-1]['cumulative_fcfe']
                    cumulative_fcfe = prev_cumulative + fcfe

                cashflow_data.append({
                    'year': year,
                    'revenue': revenue,
                    'opex': opex,
                    'ebitda': ebitda,
                    'depreciation': depreciation,
                    'interest_expense': interest_expense,
                    'ebt': ebt,
                    'taxes': taxes,
                    'pat': pat,
                    'add_back_depreciation': depreciation,
                    'operating_cash_flow': operating_cash_flow,
                    'capex': 0,  # No additional CAPEX in operating years
                    'debt_drawdown': 0,
                    'equity_investment': 0,
                    'principal_repayment': -principal_repayment,
                    'interest_payment': -interest_payment,
                    'total_debt_service': -total_debt_service,
                    'fcff': fcff,
                    'fcfe': fcfe,
                    'cumulative_fcfe': cumulative_fcfe,
                })

        self._cashflow_statement = pd.DataFrame(cashflow_data)
        return self._cashflow_statement

    def calculate_dividend_capacity(
        self,
        minimum_cash_reserve: float = 5_000_000
    ) -> pd.DataFrame:
        """
        Calculate dividend distribution capacity

        Args:
            minimum_cash_reserve: Minimum cash to maintain

        Returns:
            DataFrame with dividend capacity
        """
        if self._cashflow_statement is None:
            self.generate_cashflow_statement()

        dividend_data = []
        cash_balance = 0

        for _, row in self._cashflow_statement.iterrows():
            year = int(row['year'])

            if year == 0:
                cash_balance = row['debt_drawdown'] - abs(row['capex'])
                dividend_distributable = 0
                dividend_paid = 0
            else:
                # Add operating cash flow
                cash_balance += row['operating_cash_flow']

                # Subtract debt service
                cash_balance += row['total_debt_service']  # Already negative

                # Calculate distributable amount
                dividend_distributable = max(0, cash_balance - minimum_cash_reserve)

                # Assume 80% payout ratio of distributable amount
                dividend_paid = dividend_distributable * 0.8

                # Update cash balance
                cash_balance -= dividend_paid

            dividend_data.append({
                'year': year,
                'opening_cash': cash_balance - row.get('operating_cash_flow', 0) + row.get('total_debt_service', 0) if year > 0 else 0,
                'operating_cash_flow': row.get('operating_cash_flow', 0),
                'debt_service': row.get('total_debt_service', 0),
                'cash_available': cash_balance + dividend_paid,
                'minimum_reserve': minimum_cash_reserve,
                'dividend_distributable': dividend_distributable,
                'dividend_paid': dividend_paid,
                'closing_cash': cash_balance,
            })

        return pd.DataFrame(dividend_data)

    def get_summary_metrics(self) -> Dict[str, float]:
        """
        Get summary financial metrics

        Returns:
            Dictionary with key metrics
        """
        if self._cashflow_statement is None:
            self.generate_cashflow_statement()

        # Filter operating years (year > 0)
        operating_cf = self._cashflow_statement[self._cashflow_statement['year'] > 0]

        return {
            'total_capex': self._capex_result['total_capex'],
            'total_equity': self.debt_model._equity_amount,
            'total_debt': self.debt_model._debt_amount,
            'total_revenue': operating_cf['revenue'].sum(),
            'total_opex': operating_cf['opex'].sum(),
            'total_ebitda': operating_cf['ebitda'].sum(),
            'total_interest': abs(operating_cf['interest_expense'].sum()),
            'total_depreciation': operating_cf['depreciation'].sum(),
            'total_taxes': operating_cf['taxes'].sum(),
            'total_pat': operating_cf['pat'].sum(),
            'total_operating_cf': operating_cf['operating_cash_flow'].sum(),
            'total_fcff': operating_cf['fcff'].sum(),
            'total_fcfe': operating_cf['fcfe'].sum(),
            'final_cumulative_fcfe': self._cashflow_statement.iloc[-1]['cumulative_fcfe'],
        }

    def export_to_excel(self, filepath: str):
        """
        Export complete financial model to Excel

        Args:
            filepath: Path to save Excel file
        """
        if self._cashflow_statement is None:
            self.generate_cashflow_statement()

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Cash flow statement
            self._cashflow_statement.to_excel(
                writer, sheet_name='Cash Flow Statement', index=False
            )

            # Revenue schedule
            self._revenue_schedule.to_excel(
                writer, sheet_name='Revenue', index=False
            )

            # OPEX schedule
            self._opex_schedule.to_excel(
                writer, sheet_name='OPEX', index=False
            )

            # Debt schedule
            self._debt_schedule.to_excel(
                writer, sheet_name='Debt Service', index=False
            )

            # Tax schedule
            self._tax_schedule.to_excel(
                writer, sheet_name='Tax', index=False
            )

            # CAPEX breakdown
            capex_df = self.capex_calc.get_breakdown_dataframe()
            capex_df.to_excel(writer, sheet_name='CAPEX', index=False)

            # Dividend capacity
            dividend_df = self.calculate_dividend_capacity()
            dividend_df.to_excel(writer, sheet_name='Dividends', index=False)

            # Summary
            summary = pd.DataFrame([self.get_summary_metrics()])
            summary.to_excel(writer, sheet_name='Summary', index=False)


if __name__ == "__main__":
    # Example usage
    print("Initializing Cash Flow Engine...")

    # Create engine for 10 MW project
    engine = CashFlowEngine(
        capacity_mw=10.0,
        project_lifetime_years=25,
    )

    # Calculate all schedules
    print("Calculating financial schedules...")
    schedules = engine.calculate_all_schedules()

    # Generate cash flow statement
    print("Generating cash flow statement...")
    cashflow = engine.generate_cashflow_statement()

    # Get summary
    print("\n" + "="*60)
    print("FINANCIAL MODEL SUMMARY")
    print("="*60)
    summary = engine.get_summary_metrics()
    for key, value in summary.items():
        if 'total' in key or 'final' in key:
            print(f"{key}: ₹{value:,.0f} ({value/10_000_000:.2f} Cr)")
        else:
            print(f"{key}: ₹{value:,.0f}")

    # Show first few years
    print("\n" + "="*60)
    print("CASH FLOW STATEMENT (First 5 Years)")
    print("="*60)
    display_cols = ['year', 'revenue', 'opex', 'ebitda', 'taxes', 'pat',
                   'operating_cash_flow', 'total_debt_service', 'fcfe']
    print(cashflow[display_cols].head(6).to_string(index=False))

    print("\n✓ Cash Flow Engine demonstration complete!")
