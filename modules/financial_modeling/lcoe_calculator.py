"""
LCOE (Levelized Cost of Energy) Calculator for Solar PPA Projects

Calculates the levelized cost of energy over project lifetime,
accounting for all costs and generation with time value of money.
"""

from typing import Dict, Optional
import pandas as pd
import numpy as np


class LCOECalculator:
    """
    LCOE calculator for solar projects

    LCOE = NPV of lifetime costs / NPV of lifetime generation

    Includes CAPEX, OPEX, financing costs, and accounts for degradation.
    """

    def __init__(self, discount_rate: float = 0.12):
        """
        Initialize LCOE calculator

        Args:
            discount_rate: Discount rate for NPV calculations (e.g., 0.12 for 12%)
        """
        self.discount_rate = discount_rate

    def calculate_lcoe(
        self,
        capex: float,
        annual_generation_schedule: pd.Series,
        annual_opex_schedule: pd.Series,
        financing_costs: Optional[pd.Series] = None,
        salvage_value: float = 0.0
    ) -> Dict[str, float]:
        """
        Calculate LCOE

        Args:
            capex: Initial capital expenditure
            annual_generation_schedule: Series of annual generation (kWh) by year
            annual_opex_schedule: Series of annual OPEX by year
            financing_costs: Optional series of annual financing costs (interest)
            salvage_value: Terminal value of assets at end of life

        Returns:
            Dictionary with LCOE and components
        """
        # Number of years
        n_years = len(annual_generation_schedule)

        # Calculate NPV of costs
        # Year 0 cost (CAPEX)
        npv_capex = capex

        # NPV of OPEX
        npv_opex = 0.0
        for year in range(1, n_years + 1):
            opex = annual_opex_schedule.iloc[year - 1]
            npv_opex += opex / ((1 + self.discount_rate) ** year)

        # NPV of financing costs (if provided)
        npv_financing = 0.0
        if financing_costs is not None:
            for year in range(1, min(n_years + 1, len(financing_costs) + 1)):
                cost = financing_costs.iloc[year - 1] if year <= len(financing_costs) else 0
                npv_financing += cost / ((1 + self.discount_rate) ** year)

        # NPV of salvage value (negative cost)
        npv_salvage = salvage_value / ((1 + self.discount_rate) ** n_years)

        # Total NPV of costs
        total_npv_costs = npv_capex + npv_opex + npv_financing - npv_salvage

        # Calculate NPV of generation
        npv_generation = 0.0
        for year in range(1, n_years + 1):
            generation = annual_generation_schedule.iloc[year - 1]
            npv_generation += generation / ((1 + self.discount_rate) ** year)

        # Calculate LCOE (INR/kWh)
        lcoe = total_npv_costs / npv_generation if npv_generation > 0 else 0

        # Calculate simple LCOE (without discounting)
        total_costs_nominal = capex + annual_opex_schedule.sum()
        if financing_costs is not None:
            total_costs_nominal += financing_costs.sum()
        total_generation_nominal = annual_generation_schedule.sum()

        simple_lcoe = total_costs_nominal / total_generation_nominal if total_generation_nominal > 0 else 0

        return {
            'lcoe_inr_per_kwh': lcoe,
            'lcoe_inr_per_mwh': lcoe * 1000,
            'simple_lcoe_inr_per_kwh': simple_lcoe,
            'npv_total_costs': total_npv_costs,
            'npv_capex': npv_capex,
            'npv_opex': npv_opex,
            'npv_financing': npv_financing,
            'npv_salvage': npv_salvage,
            'npv_generation_kwh': npv_generation,
            'total_generation_kwh': total_generation_nominal,
            'discount_rate': self.discount_rate,
            'project_years': n_years,
        }

    def calculate_lcoe_from_cashflow(
        self,
        cashflow_statement: pd.DataFrame,
        generation_schedule: pd.DataFrame
    ) -> Dict[str, float]:
        """
        Calculate LCOE from cash flow statement

        Args:
            cashflow_statement: DataFrame with cash flow statement
            generation_schedule: DataFrame with generation schedule

        Returns:
            Dictionary with LCOE calculations
        """
        # Extract CAPEX (year 0)
        capex = abs(cashflow_statement[cashflow_statement['year'] == 0]['capex'].iloc[0])

        # Extract operating years
        operating_cf = cashflow_statement[cashflow_statement['year'] > 0]

        # Get OPEX schedule
        opex_schedule = operating_cf['opex']

        # Get generation schedule
        generation = generation_schedule['generation_kwh']

        # Get financing costs (interest)
        financing_costs = operating_cf['interest_expense']

        return self.calculate_lcoe(
            capex=capex,
            annual_generation_schedule=generation,
            annual_opex_schedule=opex_schedule,
            financing_costs=financing_costs,
        )

    def calculate_lcoe_breakdown(
        self,
        capex: float,
        annual_generation_schedule: pd.Series,
        annual_opex_schedule: pd.Series,
        financing_costs: Optional[pd.Series] = None,
    ) -> pd.DataFrame:
        """
        Calculate LCOE breakdown by component

        Args:
            capex: Initial capital expenditure
            annual_generation_schedule: Series of annual generation
            annual_opex_schedule: Series of annual OPEX
            financing_costs: Optional series of financing costs

        Returns:
            DataFrame with LCOE breakdown by component
        """
        n_years = len(annual_generation_schedule)

        # Calculate NPV of generation
        npv_generation = 0.0
        for year in range(1, n_years + 1):
            generation = annual_generation_schedule.iloc[year - 1]
            npv_generation += generation / ((1 + self.discount_rate) ** year)

        # CAPEX contribution to LCOE
        lcoe_capex = capex / npv_generation if npv_generation > 0 else 0

        # OPEX contribution to LCOE
        npv_opex = 0.0
        for year in range(1, n_years + 1):
            opex = annual_opex_schedule.iloc[year - 1]
            npv_opex += opex / ((1 + self.discount_rate) ** year)
        lcoe_opex = npv_opex / npv_generation if npv_generation > 0 else 0

        # Financing contribution to LCOE
        lcoe_financing = 0.0
        if financing_costs is not None:
            npv_financing = 0.0
            for year in range(1, min(n_years + 1, len(financing_costs) + 1)):
                cost = financing_costs.iloc[year - 1] if year <= len(financing_costs) else 0
                npv_financing += cost / ((1 + self.discount_rate) ** year)
            lcoe_financing = npv_financing / npv_generation if npv_generation > 0 else 0

        # Total LCOE
        total_lcoe = lcoe_capex + lcoe_opex + lcoe_financing

        breakdown = pd.DataFrame({
            'Component': ['CAPEX', 'OPEX', 'Financing', 'Total'],
            'LCOE (INR/kWh)': [lcoe_capex, lcoe_opex, lcoe_financing, total_lcoe],
            'Percentage': [
                (lcoe_capex / total_lcoe * 100) if total_lcoe > 0 else 0,
                (lcoe_opex / total_lcoe * 100) if total_lcoe > 0 else 0,
                (lcoe_financing / total_lcoe * 100) if total_lcoe > 0 else 0,
                100.0,
            ]
        })

        return breakdown

    def compare_with_tariff(
        self,
        lcoe: float,
        ppa_tariff: float,
        tariff_escalation: float = 0.03
    ) -> Dict[str, float]:
        """
        Compare LCOE with PPA tariff

        Args:
            lcoe: Calculated LCOE (INR/kWh)
            ppa_tariff: PPA tariff (INR/kWh)
            tariff_escalation: Annual tariff escalation rate

        Returns:
            Dictionary with comparison metrics
        """
        # Margin
        margin_inr = ppa_tariff - lcoe
        margin_percent = (margin_inr / lcoe * 100) if lcoe > 0 else 0

        # Break-even tariff
        breakeven_tariff = lcoe

        # Years to breakeven (simplified)
        # Assuming tariff escalates and LCOE is fixed
        years_to_breakeven = 0
        if tariff_escalation > 0 and ppa_tariff < lcoe:
            # Calculate when escalated tariff reaches LCOE
            years_to_breakeven = np.log(lcoe / ppa_tariff) / np.log(1 + tariff_escalation)

        return {
            'lcoe': lcoe,
            'ppa_tariff': ppa_tariff,
            'margin_inr_per_kwh': margin_inr,
            'margin_percent': margin_percent,
            'breakeven_tariff': breakeven_tariff,
            'is_viable': ppa_tariff >= lcoe,
            'years_to_breakeven': years_to_breakeven if years_to_breakeven > 0 else 0,
        }

    def sensitivity_analysis(
        self,
        capex: float,
        annual_generation_schedule: pd.Series,
        annual_opex_schedule: pd.Series,
        parameter: str,
        variation_range: list = [-20, -10, 0, 10, 20]
    ) -> pd.DataFrame:
        """
        Perform sensitivity analysis on LCOE

        Args:
            capex: Base CAPEX
            annual_generation_schedule: Base generation schedule
            annual_opex_schedule: Base OPEX schedule
            parameter: Parameter to vary ('capex', 'opex', 'generation', 'discount_rate')
            variation_range: List of percentage variations

        Returns:
            DataFrame with sensitivity results
        """
        results = []

        for variation in variation_range:
            factor = 1 + (variation / 100)

            # Apply variation based on parameter
            if parameter == 'capex':
                varied_capex = capex * factor
                varied_generation = annual_generation_schedule
                varied_opex = annual_opex_schedule
                varied_discount = self.discount_rate
            elif parameter == 'opex':
                varied_capex = capex
                varied_generation = annual_generation_schedule
                varied_opex = annual_opex_schedule * factor
                varied_discount = self.discount_rate
            elif parameter == 'generation':
                varied_capex = capex
                varied_generation = annual_generation_schedule * factor
                varied_opex = annual_opex_schedule
                varied_discount = self.discount_rate
            elif parameter == 'discount_rate':
                varied_capex = capex
                varied_generation = annual_generation_schedule
                varied_opex = annual_opex_schedule
                varied_discount = self.discount_rate * factor
            else:
                raise ValueError(f"Unknown parameter: {parameter}")

            # Calculate LCOE with variation
            temp_calc = LCOECalculator(discount_rate=varied_discount)
            lcoe_result = temp_calc.calculate_lcoe(
                varied_capex, varied_generation, varied_opex
            )

            results.append({
                'variation_percent': variation,
                parameter: varied_capex if parameter == 'capex' else (
                    varied_discount if parameter == 'discount_rate' else factor
                ),
                'lcoe': lcoe_result['lcoe_inr_per_kwh'],
                'lcoe_change_percent': (
                    (lcoe_result['lcoe_inr_per_kwh'] / results[len(variation_range)//2]['lcoe'] - 1) * 100
                    if len(results) == len(variation_range)//2 + 1 else 0
                ),
            })

        return pd.DataFrame(results)


if __name__ == "__main__":
    # Example usage
    calc = LCOECalculator(discount_rate=0.12)

    # Sample data for 10 MW, 25 years
    capex = 250_000_000  # 25 Crore

    # Generation with degradation
    base_generation = 15_000_000  # 15 million kWh/year
    generation = pd.Series([
        base_generation * (0.995 ** (year - 1))
        for year in range(1, 26)
    ])

    # OPEX with escalation
    base_opex = 1_500_000  # 15 Lakhs/year
    opex = pd.Series([
        base_opex * (1.03 ** (year - 1))
        for year in range(1, 26)
    ])

    # Calculate LCOE
    result = calc.calculate_lcoe(capex, generation, opex)

    print("LCOE Calculation Results:")
    print("-" * 50)
    for key, value in result.items():
        if 'kwh' in key or 'mwh' in key:
            print(f"{key}: ₹{value:.4f}")
        elif 'npv' in key or 'generation' in key:
            print(f"{key}: {value:,.0f}")
        else:
            print(f"{key}: {value:.4f}")

    print("\n\nLCOE Breakdown:")
    print("-" * 50)
    breakdown = calc.calculate_lcoe_breakdown(capex, generation, opex)
    print(breakdown.to_string(index=False))

    print("\n\nComparison with PPA Tariff:")
    print("-" * 50)
    comparison = calc.compare_with_tariff(
        lcoe=result['lcoe_inr_per_kwh'],
        ppa_tariff=4.5,
        tariff_escalation=0.03
    )
    for key, value in comparison.items():
        if isinstance(value, bool):
            print(f"{key}: {value}")
        else:
            print(f"{key}: {value:.4f}")
