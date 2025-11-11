"""Cash flow calculation utilities."""

import pandas as pd
import numpy as np
from typing import Dict, Any


class CashFlowCalculator:
    """Calculate cash flows for solar projects."""

    @staticmethod
    def calculate_quarterly_cashflow(annual_cf: pd.DataFrame) -> pd.DataFrame:
        """Convert annual cash flows to quarterly."""
        quarterly = []
        for _, row in annual_cf.iterrows():
            for q in range(1, 5):
                quarterly.append({
                    'year': row['year'],
                    'quarter': q,
                    'revenue': row['revenue'] / 4,
                    'opex': row['opex'] / 4,
                    'ebitda': row['ebitda'] / 4
                })
        return pd.DataFrame(quarterly)

    @staticmethod
    def calculate_cumulative(cash_flows: pd.DataFrame) -> pd.DataFrame:
        """Add cumulative cash flow column."""
        cash_flows['cumulative'] = cash_flows['free_cash_flow'].cumsum()
        return cash_flows
