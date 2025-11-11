"""
Financial Metrics Calculator for Solar PPA Projects

Calculates comprehensive bankability metrics including IRR, NPV, DSCR,
payback period, ROE, ROA, and debt coverage ratios.
"""

from typing import Dict, Optional, List
import pandas as pd
import numpy as np
import numpy_financial as npf


class MetricsCalculator:
    """
    Comprehensive financial metrics calculator

    Calculates project IRR, equity IRR, NPV, DSCR, ROE, ROA, payback period,
    and other bankability metrics for solar PPA projects.
    """

    def __init__(self):
        """Initialize metrics calculator"""
        pass

    def calculate_project_irr(self, fcff_series: pd.Series) -> float:
        """
        Calculate Project IRR (unlevered)

        Args:
            fcff_series: Series of Free Cash Flow to Firm (including year 0)

        Returns:
            Project IRR as percentage
        """
        try:
            irr = npf.irr(fcff_series.values) * 100
            return irr if not np.isnan(irr) else 0.0
        except:
            return 0.0

    def calculate_equity_irr(self, fcfe_series: pd.Series) -> float:
        """
        Calculate Equity IRR (levered)

        Args:
            fcfe_series: Series of Free Cash Flow to Equity (including year 0)

        Returns:
            Equity IRR as percentage
        """
        try:
            irr = npf.irr(fcfe_series.values) * 100
            return irr if not np.isnan(irr) else 0.0
        except:
            return 0.0

    def calculate_npv(
        self,
        cash_flows: pd.Series,
        discount_rate: float
    ) -> float:
        """
        Calculate Net Present Value

        Args:
            cash_flows: Series of cash flows (including year 0)
            discount_rate: Discount rate as decimal (e.g., 0.12)

        Returns:
            NPV
        """
        try:
            npv = npf.npv(discount_rate, cash_flows.values)
            return npv if not np.isnan(npv) else 0.0
        except:
            return 0.0

    def calculate_payback_period(
        self,
        cash_flows: pd.Series,
        include_year_0: bool = True
    ) -> float:
        """
        Calculate simple payback period

        Args:
            cash_flows: Series of cash flows
            include_year_0: Whether year 0 is included in series

        Returns:
            Payback period in years
        """
        # Calculate cumulative cash flows
        cumulative = cash_flows.cumsum()

        # Find when cumulative becomes positive
        positive_years = cumulative[cumulative >= 0]

        if len(positive_years) == 0:
            return float('inf')  # Never pays back

        payback_year_index = positive_years.index[0]

        # Get the year value
        if include_year_0:
            payback_year = payback_year_index
        else:
            payback_year = payback_year_index + 1

        # Interpolate for fractional year
        if payback_year_index > 0:
            prev_cumulative = cumulative.iloc[payback_year_index - 1]
            curr_cumulative = cumulative.iloc[payback_year_index]
            curr_cashflow = cash_flows.iloc[payback_year_index]

            if curr_cashflow != 0:
                fraction = -prev_cumulative / curr_cashflow
                payback_year = payback_year_index - 1 + fraction

        return payback_year

    def calculate_dscr_statistics(
        self,
        dscr_series: pd.Series
    ) -> Dict[str, float]:
        """
        Calculate DSCR statistics

        Args:
            dscr_series: Series of DSCR values

        Returns:
            Dictionary with DSCR statistics
        """
        # Filter out infinite and NaN values
        valid_dscr = dscr_series[np.isfinite(dscr_series)]

        if len(valid_dscr) == 0:
            return {
                'min_dscr': 0.0,
                'max_dscr': 0.0,
                'average_dscr': 0.0,
                'median_dscr': 0.0,
            }

        return {
            'min_dscr': valid_dscr.min(),
            'max_dscr': valid_dscr.max(),
            'average_dscr': valid_dscr.mean(),
            'median_dscr': valid_dscr.median(),
        }

    def calculate_roe(
        self,
        net_income: float,
        equity: float
    ) -> float:
        """
        Calculate Return on Equity

        Args:
            net_income: Net income (PAT) for the period
            equity: Total equity

        Returns:
            ROE as percentage
        """
        if equity == 0:
            return 0.0
        return (net_income / equity) * 100

    def calculate_roa(
        self,
        net_income: float,
        total_assets: float
    ) -> float:
        """
        Calculate Return on Assets

        Args:
            net_income: Net income (PAT) for the period
            total_assets: Total assets (typically = total project cost)

        Returns:
            ROA as percentage
        """
        if total_assets == 0:
            return 0.0
        return (net_income / total_assets) * 100

    def calculate_debt_to_ebitda(
        self,
        debt_schedule: pd.DataFrame,
        ebitda_series: pd.Series
    ) -> pd.DataFrame:
        """
        Calculate Debt/EBITDA ratio over time

        Args:
            debt_schedule: DataFrame with 'year' and 'closing_principal' columns
            ebitda_series: Series of annual EBITDA

        Returns:
            DataFrame with Debt/EBITDA ratios
        """
        ratios = []

        for _, row in debt_schedule.iterrows():
            year = int(row['year'])
            debt = row['closing_principal']

            if year <= len(ebitda_series):
                ebitda = ebitda_series.iloc[year - 1]
                ratio = debt / ebitda if ebitda > 0 else 0
            else:
                ratio = 0

            ratios.append({
                'year': year,
                'debt': debt,
                'ebitda': ebitda if year <= len(ebitda_series) else 0,
                'debt_to_ebitda': ratio,
            })

        return pd.DataFrame(ratios)

    def calculate_comprehensive_metrics(
        self,
        cashflow_statement: pd.DataFrame,
        total_capex: float,
        equity_amount: float,
        discount_rate: float = 0.12
    ) -> Dict[str, float]:
        """
        Calculate comprehensive set of financial metrics

        Args:
            cashflow_statement: Complete cash flow statement
            total_capex: Total project CAPEX
            equity_amount: Total equity investment
            discount_rate: Discount rate for NPV

        Returns:
            Dictionary with all metrics
        """
        # Extract cash flow series
        fcff = cashflow_statement['fcff']
        fcfe = cashflow_statement['fcfe']

        # Calculate IRRs
        project_irr = self.calculate_project_irr(fcff)
        equity_irr = self.calculate_equity_irr(fcfe)

        # Calculate NPVs
        project_npv = self.calculate_npv(fcff, discount_rate)
        equity_npv = self.calculate_npv(fcfe, discount_rate)

        # Calculate payback periods
        project_payback = self.calculate_payback_period(fcff, include_year_0=True)
        equity_payback = self.calculate_payback_period(fcfe, include_year_0=True)

        # Operating metrics
        operating_cf = cashflow_statement[cashflow_statement['year'] > 0]

        total_revenue = operating_cf['revenue'].sum()
        total_ebitda = operating_cf['ebitda'].sum()
        total_pat = operating_cf['pat'].sum()

        # Average annual metrics
        avg_revenue = operating_cf['revenue'].mean()
        avg_ebitda = operating_cf['ebitda'].mean()
        avg_pat = operating_cf['pat'].mean()

        # Profitability ratios
        ebitda_margin = (total_ebitda / total_revenue * 100) if total_revenue > 0 else 0
        pat_margin = (total_pat / total_revenue * 100) if total_revenue > 0 else 0

        # ROE and ROA (using average annual PAT)
        roe = self.calculate_roe(avg_pat, equity_amount)
        roa = self.calculate_roa(avg_pat, total_capex)

        # Debt metrics (from first year with debt)
        debt_row = cashflow_statement[
            (cashflow_statement['year'] > 0) &
            (cashflow_statement['principal_repayment'] != 0)
        ].head(1)

        if not debt_row.empty:
            first_year_debt_service = abs(debt_row['total_debt_service'].iloc[0])
            first_year_operating_cf = debt_row['operating_cash_flow'].iloc[0]
            first_year_dscr = (
                first_year_operating_cf / first_year_debt_service
                if first_year_debt_service > 0 else 0
            )
        else:
            first_year_dscr = 0

        return {
            # IRR metrics
            'project_irr_percent': project_irr,
            'equity_irr_percent': equity_irr,

            # NPV metrics
            'project_npv': project_npv,
            'equity_npv': equity_npv,
            'discount_rate_percent': discount_rate * 100,

            # Payback periods
            'project_payback_years': project_payback,
            'equity_payback_years': equity_payback,

            # Revenue and profitability
            'total_revenue': total_revenue,
            'total_ebitda': total_ebitda,
            'total_pat': total_pat,
            'avg_annual_revenue': avg_revenue,
            'avg_annual_ebitda': avg_ebitda,
            'avg_annual_pat': avg_pat,
            'ebitda_margin_percent': ebitda_margin,
            'pat_margin_percent': pat_margin,

            # Returns
            'roe_percent': roe,
            'roa_percent': roa,

            # Debt coverage
            'first_year_dscr': first_year_dscr,

            # Project size
            'total_capex': total_capex,
            'equity_amount': equity_amount,
            'debt_amount': total_capex - equity_amount,
        }

    def create_metrics_summary_table(
        self,
        metrics: Dict[str, float]
    ) -> pd.DataFrame:
        """
        Create formatted summary table of metrics

        Args:
            metrics: Dictionary of calculated metrics

        Returns:
            DataFrame with formatted metrics
        """
        # Group metrics by category
        categories = {
            'Returns': [
                ('Project IRR', metrics.get('project_irr_percent', 0), '%'),
                ('Equity IRR', metrics.get('equity_irr_percent', 0), '%'),
                ('ROE', metrics.get('roe_percent', 0), '%'),
                ('ROA', metrics.get('roa_percent', 0), '%'),
            ],
            'NPV': [
                ('Project NPV', metrics.get('project_npv', 0), 'INR'),
                ('Equity NPV', metrics.get('equity_npv', 0), 'INR'),
                ('Discount Rate', metrics.get('discount_rate_percent', 0), '%'),
            ],
            'Payback': [
                ('Project Payback', metrics.get('project_payback_years', 0), 'years'),
                ('Equity Payback', metrics.get('equity_payback_years', 0), 'years'),
            ],
            'Profitability': [
                ('EBITDA Margin', metrics.get('ebitda_margin_percent', 0), '%'),
                ('PAT Margin', metrics.get('pat_margin_percent', 0), '%'),
            ],
            'Debt Coverage': [
                ('First Year DSCR', metrics.get('first_year_dscr', 0), 'x'),
            ],
        }

        rows = []
        for category, items in categories.items():
            for metric_name, value, unit in items:
                rows.append({
                    'Category': category,
                    'Metric': metric_name,
                    'Value': value,
                    'Unit': unit,
                })

        return pd.DataFrame(rows)

    def check_bankability(
        self,
        metrics: Dict[str, float],
        thresholds: Optional[Dict[str, float]] = None
    ) -> Dict[str, bool]:
        """
        Check if project meets bankability criteria

        Args:
            metrics: Dictionary of calculated metrics
            thresholds: Optional custom thresholds

        Returns:
            Dictionary with pass/fail for each criterion
        """
        # Default bankability thresholds
        default_thresholds = {
            'min_equity_irr': 14.0,  # Minimum 14% equity IRR
            'min_project_irr': 12.0,  # Minimum 12% project IRR
            'min_dscr': 1.2,  # Minimum DSCR of 1.2x
            'max_payback': 10.0,  # Maximum 10 year payback
            'min_roe': 12.0,  # Minimum 12% ROE
        }

        if thresholds:
            default_thresholds.update(thresholds)

        return {
            'equity_irr_acceptable': metrics.get('equity_irr_percent', 0) >= default_thresholds['min_equity_irr'],
            'project_irr_acceptable': metrics.get('project_irr_percent', 0) >= default_thresholds['min_project_irr'],
            'dscr_acceptable': metrics.get('first_year_dscr', 0) >= default_thresholds['min_dscr'],
            'payback_acceptable': metrics.get('equity_payback_years', float('inf')) <= default_thresholds['max_payback'],
            'roe_acceptable': metrics.get('roe_percent', 0) >= default_thresholds['min_roe'],
        }


if __name__ == "__main__":
    # Example usage with sample cash flows
    print("Financial Metrics Calculator Demo")
    print("=" * 60)

    # Create sample cash flow statement
    years = list(range(0, 26))
    fcff = [-250_000_000] + [30_000_000 * (0.98 ** (y-1)) for y in range(1, 26)]
    fcfe = [-75_000_000] + [20_000_000 * (0.98 ** (y-1)) for y in range(1, 26)]

    cashflow_df = pd.DataFrame({
        'year': years,
        'fcff': fcff,
        'fcfe': fcfe,
        'revenue': [0] + [70_000_000] * 25,
        'ebitda': [0] + [50_000_000] * 25,
        'pat': [0] + [25_000_000] * 25,
        'operating_cash_flow': [0] + [40_000_000] * 25,
        'principal_repayment': [0] * 26,
        'total_debt_service': [0] + [-15_000_000] * 7 + [0] * 18,
    })

    calc = MetricsCalculator()

    # Calculate comprehensive metrics
    metrics = calc.calculate_comprehensive_metrics(
        cashflow_df,
        total_capex=250_000_000,
        equity_amount=75_000_000,
        discount_rate=0.12
    )

    print("\nKey Financial Metrics:")
    print("-" * 60)
    for key, value in metrics.items():
        if 'irr' in key or 'percent' in key or 'margin' in key or 'roe' in key or 'roa' in key:
            print(f"{key}: {value:.2f}%")
        elif 'npv' in key or 'revenue' in key or 'ebitda' in key or 'pat' in key or 'capex' in key or 'equity' in key or 'debt' in key:
            print(f"{key}: ₹{value:,.0f}")
        elif 'years' in key or 'dscr' in key:
            print(f"{key}: {value:.2f}")
        else:
            print(f"{key}: {value:,.0f}")

    print("\n\nBankability Check:")
    print("-" * 60)
    bankability = calc.check_bankability(metrics)
    for criterion, passed in bankability.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{criterion}: {status}")

    print("\n\nMetrics Summary Table:")
    print("-" * 60)
    summary_table = calc.create_metrics_summary_table(metrics)
    print(summary_table.to_string(index=False))
