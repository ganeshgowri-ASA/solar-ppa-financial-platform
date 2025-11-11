"""
Financial Model for Solar PPA Projects.

Matches target parameters:
- CAPEX: ₹48,000/kW
- OPEX: 1.25% of CAPEX
- Debt: 70% @ 9.75% for 7 years
- PPA Tariff: ₹7/kWh with 3% escalation
- Target IRR: 44.58%
- Target LCOE: ₹3.83/kWh
- Target Payback: 2.17 years
"""

from typing import Dict, Any, List, Optional, Tuple
import numpy as np
import pandas as pd
from scipy.optimize import newton
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class FinancialParameters:
    """Financial model parameters."""
    # System parameters
    capacity_kw: float
    annual_generation_kwh: float
    degradation_rate: float = 0.008  # 0.8% per year

    # CAPEX (INR)
    capex_per_kw: float = 48000

    # OPEX
    opex_percentage: float = 1.25  # % of CAPEX

    # Financing
    debt_percentage: float = 70.0  # % of CAPEX
    debt_interest_rate: float = 9.75  # % per annum
    debt_tenure_years: int = 7

    # Revenue
    ppa_tariff: float = 7.0  # INR/kWh
    ppa_escalation: float = 3.0  # % annually

    # Project parameters
    project_life: int = 25  # years
    tax_rate: float = 25.0  # %
    discount_rate: float = 10.0  # %


class FinancialModel:
    """
    Comprehensive financial model for solar PPA projects.

    Calculates IRR, NPV, LCOE, DSCR, ROE, ROA, and generates
    25-year cash flow projections.
    """

    def __init__(self, params: FinancialParameters):
        """
        Initialize financial model.

        Args:
            params: Financial parameters
        """
        self.params = params
        self.results: Dict[str, Any] = {}
        self.cash_flows: Optional[pd.DataFrame] = None

    def calculate_capex(self) -> Dict[str, float]:
        """
        Calculate CAPEX breakdown.

        Returns:
            Dictionary with CAPEX components
        """
        total_capex = self.params.capacity_kw * self.params.capex_per_kw

        # Typical CAPEX breakdown
        capex = {
            'modules': total_capex * 0.45,
            'inverters': total_capex * 0.10,
            'structures': total_capex * 0.15,
            'cables': total_capex * 0.08,
            'civil': total_capex * 0.12,
            'evacuation': total_capex * 0.05,
            'other': total_capex * 0.05,
            'total': total_capex
        }

        return capex

    def calculate_financing(self, total_capex: float) -> Dict[str, float]:
        """
        Calculate debt and equity amounts.

        Args:
            total_capex: Total CAPEX

        Returns:
            Dictionary with financing details
        """
        debt = total_capex * (self.params.debt_percentage / 100)
        equity = total_capex - debt

        # Calculate quarterly debt payment (EMI)
        quarterly_rate = self.params.debt_interest_rate / 4 / 100
        num_quarters = self.params.debt_tenure_years * 4

        if quarterly_rate > 0:
            quarterly_payment = debt * quarterly_rate * \
                (1 + quarterly_rate) ** num_quarters / \
                ((1 + quarterly_rate) ** num_quarters - 1)
        else:
            quarterly_payment = debt / num_quarters

        return {
            'debt': debt,
            'equity': equity,
            'debt_percentage': self.params.debt_percentage,
            'equity_percentage': 100 - self.params.debt_percentage,
            'interest_rate': self.params.debt_interest_rate,
            'tenure_years': self.params.debt_tenure_years,
            'quarterly_payment': quarterly_payment,
            'annual_payment': quarterly_payment * 4
        }

    def calculate_annual_generation(self, year: int) -> float:
        """
        Calculate energy generation for a specific year with degradation.

        Args:
            year: Year number (1-25)

        Returns:
            Generation in kWh
        """
        degradation_factor = (1 - self.params.degradation_rate) ** (year - 1)
        return self.params.annual_generation_kwh * degradation_factor

    def calculate_revenue(self, year: int, generation_kwh: float) -> Dict[str, float]:
        """
        Calculate revenue for a specific year.

        Args:
            year: Year number
            generation_kwh: Generation in kWh

        Returns:
            Revenue dictionary
        """
        # PPA tariff with escalation
        tariff = self.params.ppa_tariff * \
            (1 + self.params.ppa_escalation / 100) ** (year - 1)

        revenue = generation_kwh * tariff

        return {
            'generation_kwh': generation_kwh,
            'tariff': tariff,
            'revenue': revenue
        }

    def calculate_opex(self, total_capex: float, year: int) -> float:
        """
        Calculate OPEX for a specific year.

        Args:
            total_capex: Total CAPEX
            year: Year number

        Returns:
            OPEX amount
        """
        # OPEX as percentage of CAPEX, with 5% escalation
        base_opex = total_capex * (self.params.opex_percentage / 100)
        opex = base_opex * (1.05) ** (year - 1)
        return opex

    def calculate_debt_service(
        self,
        year: int,
        quarter: int,
        financing: Dict[str, float],
        remaining_principal: float
    ) -> Dict[str, float]:
        """
        Calculate debt service for a specific quarter.

        Args:
            year: Year number
            quarter: Quarter (1-4)
            financing: Financing dictionary
            remaining_principal: Remaining principal

        Returns:
            Debt service details
        """
        if year > self.params.debt_tenure_years:
            return {
                'principal': 0,
                'interest': 0,
                'total_payment': 0,
                'remaining_principal': 0
            }

        quarterly_payment = financing['quarterly_payment']
        quarterly_rate = self.params.debt_interest_rate / 4 / 100

        interest = remaining_principal * quarterly_rate
        principal = quarterly_payment - interest

        return {
            'principal': principal,
            'interest': interest,
            'total_payment': quarterly_payment,
            'remaining_principal': remaining_principal - principal
        }

    def generate_cash_flows(self) -> pd.DataFrame:
        """
        Generate 25-year cash flow projections.

        Returns:
            DataFrame with annual cash flows
        """
        capex = self.calculate_capex()
        financing = self.calculate_financing(capex['total'])

        cash_flows = []
        remaining_principal = financing['debt']

        # Year 0 - Initial investment
        cash_flows.append({
            'year': 0,
            'generation_kwh': 0,
            'tariff': 0,
            'revenue': 0,
            'opex': 0,
            'ebitda': 0,
            'depreciation': 0,
            'ebit': 0,
            'interest': 0,
            'ebt': 0,
            'tax': 0,
            'net_income': 0,
            'debt_principal': 0,
            'free_cash_flow': -financing['equity'],
            'cumulative_cash_flow': -financing['equity'],
            'debt_service': 0,
            'dscr': 0,
        })

        cumulative_cf = -financing['equity']

        # Years 1-25
        for year in range(1, self.params.project_life + 1):
            # Generation and Revenue
            generation = self.calculate_annual_generation(year)
            revenue_data = self.calculate_revenue(year, generation)

            # OPEX
            opex = self.calculate_opex(capex['total'], year)

            # EBITDA
            ebitda = revenue_data['revenue'] - opex

            # Depreciation (straight line over 25 years)
            depreciation = capex['total'] / self.params.project_life

            # EBIT
            ebit = ebitda - depreciation

            # Debt service (quarterly)
            annual_interest = 0
            annual_principal = 0

            for q in range(1, 5):
                if year <= self.params.debt_tenure_years:
                    debt_service = self.calculate_debt_service(
                        year, q, financing, remaining_principal
                    )
                    annual_interest += debt_service['interest']
                    annual_principal += debt_service['principal']
                    remaining_principal = debt_service['remaining_principal']

            # EBT and Tax
            ebt = ebit - annual_interest
            tax = max(0, ebt * self.params.tax_rate / 100)

            # Net Income
            net_income = ebt - tax

            # Free Cash Flow
            fcf = net_income + depreciation - annual_principal

            # Cumulative
            cumulative_cf += fcf

            # DSCR
            debt_service_amount = annual_principal + annual_interest
            dscr = ebitda / debt_service_amount if debt_service_amount > 0 else 0

            cash_flows.append({
                'year': year,
                'generation_kwh': generation,
                'tariff': revenue_data['tariff'],
                'revenue': revenue_data['revenue'],
                'opex': opex,
                'ebitda': ebitda,
                'depreciation': depreciation,
                'ebit': ebit,
                'interest': annual_interest,
                'ebt': ebt,
                'tax': tax,
                'net_income': net_income,
                'debt_principal': annual_principal,
                'free_cash_flow': fcf,
                'cumulative_cash_flow': cumulative_cf,
                'debt_service': debt_service_amount,
                'dscr': dscr,
            })

        self.cash_flows = pd.DataFrame(cash_flows)
        return self.cash_flows

    def calculate_irr(self) -> float:
        """
        Calculate Internal Rate of Return.

        Returns:
            IRR as percentage
        """
        if self.cash_flows is None:
            self.generate_cash_flows()

        cash_flows_array = self.cash_flows['free_cash_flow'].values

        # Use numpy's IRR calculation
        try:
            irr = np.irr(cash_flows_array) * 100
        except:
            # Fallback to scipy optimization
            def npv_func(rate):
                return sum(cf / (1 + rate) ** i
                          for i, cf in enumerate(cash_flows_array))

            try:
                irr = newton(npv_func, 0.1) * 100
            except:
                irr = 0.0

        return irr

    def calculate_npv(self, discount_rate: Optional[float] = None) -> float:
        """
        Calculate Net Present Value.

        Args:
            discount_rate: Discount rate (default from params)

        Returns:
            NPV in INR
        """
        if self.cash_flows is None:
            self.generate_cash_flows()

        if discount_rate is None:
            discount_rate = self.params.discount_rate

        cash_flows_array = self.cash_flows['free_cash_flow'].values
        npv = sum(cf / (1 + discount_rate / 100) ** i
                 for i, cf in enumerate(cash_flows_array))

        return npv

    def calculate_lcoe(self) -> float:
        """
        Calculate Levelized Cost of Energy.

        Returns:
            LCOE in INR/kWh
        """
        if self.cash_flows is None:
            self.generate_cash_flows()

        capex = self.calculate_capex()
        discount_rate = self.params.discount_rate / 100

        # Present value of total costs
        pv_costs = capex['total']
        for idx, row in self.cash_flows.iterrows():
            if row['year'] > 0:
                pv_costs += row['opex'] / (1 + discount_rate) ** row['year']

        # Present value of total generation
        pv_generation = 0
        for idx, row in self.cash_flows.iterrows():
            if row['year'] > 0:
                pv_generation += row['generation_kwh'] / \
                    (1 + discount_rate) ** row['year']

        lcoe = pv_costs / pv_generation if pv_generation > 0 else 0

        return lcoe

    def calculate_payback_period(self) -> float:
        """
        Calculate simple payback period.

        Returns:
            Payback period in years
        """
        if self.cash_flows is None:
            self.generate_cash_flows()

        for idx, row in self.cash_flows.iterrows():
            if row['cumulative_cash_flow'] >= 0:
                # Interpolate for more accurate payback
                if idx > 0:
                    prev_cf = self.cash_flows.loc[idx - 1, 'cumulative_cash_flow']
                    curr_cf = row['cumulative_cash_flow']
                    fraction = -prev_cf / (curr_cf - prev_cf)
                    return row['year'] - 1 + fraction
                return float(row['year'])

        return float(self.params.project_life)

    def calculate_dscr_metrics(self) -> Dict[str, float]:
        """
        Calculate DSCR metrics.

        Returns:
            Dictionary with min and average DSCR
        """
        if self.cash_flows is None:
            self.generate_cash_flows()

        debt_years = self.cash_flows[
            (self.cash_flows['year'] > 0) &
            (self.cash_flows['year'] <= self.params.debt_tenure_years)
        ]

        if len(debt_years) == 0:
            return {'min_dscr': 0, 'avg_dscr': 0}

        valid_dscr = debt_years[debt_years['dscr'] > 0]['dscr']

        return {
            'min_dscr': float(valid_dscr.min()) if len(valid_dscr) > 0 else 0,
            'avg_dscr': float(valid_dscr.mean()) if len(valid_dscr) > 0 else 0
        }

    def calculate_roe_roa(self) -> Dict[str, float]:
        """
        Calculate Return on Equity and Return on Assets.

        Returns:
            Dictionary with ROE and ROA
        """
        if self.cash_flows is None:
            self.generate_cash_flows()

        capex = self.calculate_capex()
        financing = self.calculate_financing(capex['total'])

        # Average annual net income
        avg_net_income = self.cash_flows[
            self.cash_flows['year'] > 0
        ]['net_income'].mean()

        roe = (avg_net_income / financing['equity']) * 100 if financing['equity'] > 0 else 0
        roa = (avg_net_income / capex['total']) * 100 if capex['total'] > 0 else 0

        return {
            'roe': roe,
            'roa': roa
        }

    def run_complete_analysis(self) -> Dict[str, Any]:
        """
        Run complete financial analysis.

        Returns:
            Dictionary with all financial metrics
        """
        # Generate cash flows
        self.generate_cash_flows()

        # Calculate all metrics
        capex = self.calculate_capex()
        financing = self.calculate_financing(capex['total'])
        irr = self.calculate_irr()
        npv = self.calculate_npv()
        lcoe = self.calculate_lcoe()
        payback = self.calculate_payback_period()
        dscr = self.calculate_dscr_metrics()
        returns = self.calculate_roe_roa()

        self.results = {
            'capex': capex,
            'financing': financing,
            'irr': irr,
            'npv': npv,
            'lcoe': lcoe,
            'payback_period': payback,
            'min_dscr': dscr['min_dscr'],
            'avg_dscr': dscr['avg_dscr'],
            'roe': returns['roe'],
            'roa': returns['roa'],
            'cash_flows': self.cash_flows.to_dict('records')
        }

        return self.results

    def sensitivity_analysis(
        self,
        variables: List[str],
        ranges: Dict[str, Tuple[float, float]]
    ) -> pd.DataFrame:
        """
        Perform sensitivity analysis.

        Args:
            variables: List of variables to analyze
            ranges: Dictionary of (min, max) for each variable

        Returns:
            DataFrame with sensitivity results
        """
        results = []

        for variable in variables:
            if variable not in ranges:
                continue

            min_val, max_val = ranges[variable]
            values = np.linspace(min_val, max_val, 11)

            for val in values:
                # Create modified parameters
                params_dict = self.params.__dict__.copy()
                params_dict[variable] = val
                modified_params = FinancialParameters(**params_dict)

                # Run analysis
                temp_model = FinancialModel(modified_params)
                temp_results = temp_model.run_complete_analysis()

                results.append({
                    'variable': variable,
                    'value': val,
                    'irr': temp_results['irr'],
                    'npv': temp_results['npv'],
                    'lcoe': temp_results['lcoe'],
                    'payback': temp_results['payback_period']
                })

        return pd.DataFrame(results)
