"""Financial metrics calculations."""

import numpy as np
from typing import List


class FinancialMetrics:
    """Calculate various financial metrics."""

    @staticmethod
    def calculate_irr(cash_flows: List[float]) -> float:
        """Calculate IRR from cash flows."""
        try:
            return np.irr(cash_flows) * 100
        except:
            return 0.0

    @staticmethod
    def calculate_npv(cash_flows: List[float], discount_rate: float) -> float:
        """Calculate NPV."""
        return sum(cf / (1 + discount_rate) ** i for i, cf in enumerate(cash_flows))

    @staticmethod
    def calculate_roi(gain: float, cost: float) -> float:
        """Calculate ROI."""
        return ((gain - cost) / cost) * 100 if cost > 0 else 0
