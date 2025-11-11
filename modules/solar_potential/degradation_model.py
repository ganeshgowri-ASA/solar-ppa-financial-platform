"""
Degradation Model Module

Models PV module degradation over system lifetime.
Includes linear and non-linear degradation models.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class DegradationParameters:
    """Parameters for degradation modeling"""
    annual_degradation_rate: float = 0.005  # 0.5% per year (typical)
    model_type: str = 'linear'  # 'linear', 'exponential', or 'stepped'
    first_year_degradation: Optional[float] = None  # Light-induced degradation (LID)
    warranty_periods: Optional[List[Tuple[int, float]]] = None  # [(year, min_capacity_pct)]


class DegradationModel:
    """
    PV module degradation modeling.

    Provides methods to:
    - Calculate degradation over system lifetime
    - Model different degradation patterns
    - Account for warranty guarantees
    - Generate degraded energy projections
    """

    # Typical degradation rates by module type
    DEGRADATION_RATES = {
        'mono_si': 0.005,      # 0.5% per year - Monocrystalline silicon
        'poly_si': 0.007,      # 0.7% per year - Polycrystalline silicon
        'cdte': 0.005,         # 0.5% per year - Cadmium telluride
        'cigs': 0.008,         # 0.8% per year - CIGS
        'perc': 0.004,         # 0.4% per year - PERC (newer tech)
        'bifacial': 0.004,     # 0.4% per year - Bifacial
        'thin_film': 0.010,    # 1.0% per year - Generic thin film
    }

    # Typical warranty structures
    TYPICAL_WARRANTIES = {
        'standard': [
            (10, 90.0),  # 90% capacity at 10 years
            (25, 80.0),  # 80% capacity at 25 years
        ],
        'premium': [
            (10, 92.0),  # 92% capacity at 10 years
            (25, 84.5),  # 84.5% capacity at 25 years
        ],
        'tier1': [
            (12, 90.0),  # 90% capacity at 12 years
            (25, 82.5),  # 82.5% capacity at 25 years
        ]
    }

    def __init__(
        self,
        annual_degradation_rate: float = 0.005,
        module_type: Optional[str] = None,
        warranty_type: Optional[str] = None
    ):
        """
        Initialize degradation model.

        Args:
            annual_degradation_rate: Annual degradation rate (e.g., 0.005 = 0.5%)
            module_type: Module technology type (uses typical rate if specified)
            warranty_type: Warranty type ('standard', 'premium', 'tier1')
        """
        # Set degradation rate
        if module_type and module_type in self.DEGRADATION_RATES:
            self.annual_degradation_rate = self.DEGRADATION_RATES[module_type]
            logger.info(f"Using typical degradation rate for {module_type}: "
                       f"{self.annual_degradation_rate * 100}%/year")
        else:
            self.annual_degradation_rate = annual_degradation_rate

        # Set warranty
        if warranty_type and warranty_type in self.TYPICAL_WARRANTIES:
            self.warranty_periods = self.TYPICAL_WARRANTIES[warranty_type]
        else:
            self.warranty_periods = None

        self.module_type = module_type or 'mono_si'

    def calculate_linear_degradation(
        self,
        years: int,
        initial_capacity_pct: float = 100.0,
        first_year_lid: Optional[float] = None
    ) -> np.ndarray:
        """
        Calculate linear degradation over years.

        Args:
            years: Number of years to project
            initial_capacity_pct: Initial capacity percentage
            first_year_lid: First-year light-induced degradation (%)

        Returns:
            Array of capacity percentages for each year
        """
        # Create year array (0 to years)
        year_array = np.arange(years + 1)

        # Calculate linear degradation
        capacity = initial_capacity_pct * (
            1 - self.annual_degradation_rate * year_array
        )

        # Apply first-year LID if specified
        if first_year_lid is not None and first_year_lid > 0:
            # LID occurs in first year
            capacity[1:] = capacity[1:] * (1 - first_year_lid)

        return capacity

    def calculate_exponential_degradation(
        self,
        years: int,
        initial_capacity_pct: float = 100.0,
        first_year_lid: Optional[float] = None
    ) -> np.ndarray:
        """
        Calculate exponential degradation (compound degradation).

        More realistic than linear for long periods.

        Args:
            years: Number of years to project
            initial_capacity_pct: Initial capacity percentage
            first_year_lid: First-year light-induced degradation (%)

        Returns:
            Array of capacity percentages for each year
        """
        # Create year array (0 to years)
        year_array = np.arange(years + 1)

        # Calculate exponential degradation
        capacity = initial_capacity_pct * (
            (1 - self.annual_degradation_rate) ** year_array
        )

        # Apply first-year LID if specified
        if first_year_lid is not None and first_year_lid > 0:
            capacity[1:] = capacity[1:] * (1 - first_year_lid)

        return capacity

    def calculate_stepped_degradation(
        self,
        years: int,
        warranty_periods: Optional[List[Tuple[int, float]]] = None,
        initial_capacity_pct: float = 100.0
    ) -> np.ndarray:
        """
        Calculate stepped degradation based on warranty guarantees.

        Assumes linear degradation between warranty points.

        Args:
            years: Number of years to project
            warranty_periods: List of (year, min_capacity_pct) tuples
            initial_capacity_pct: Initial capacity percentage

        Returns:
            Array of capacity percentages for each year
        """
        if warranty_periods is None:
            warranty_periods = self.warranty_periods or self.TYPICAL_WARRANTIES['standard']

        # Add initial point
        periods = [(0, initial_capacity_pct)] + warranty_periods

        # Sort by year
        periods = sorted(periods, key=lambda x: x[0])

        # Interpolate between warranty points
        years_array = np.arange(years + 1)
        capacity = np.zeros(years + 1)

        for i in range(len(periods) - 1):
            year_start, capacity_start = periods[i]
            year_end, capacity_end = periods[i + 1]

            # Find indices in this range
            mask = (years_array >= year_start) & (years_array <= year_end)

            # Linear interpolation
            years_in_range = years_array[mask]
            capacity[mask] = np.interp(
                years_in_range,
                [year_start, year_end],
                [capacity_start, capacity_end]
            )

        # Extend last period if needed
        if years > periods[-1][0]:
            last_year, last_capacity = periods[-1]
            # Use annual degradation rate for extrapolation
            remaining_years = years - last_year
            capacity[last_year + 1:] = last_capacity * (
                1 - self.annual_degradation_rate * np.arange(1, remaining_years + 1)
            )

        return capacity

    def project_energy_with_degradation(
        self,
        first_year_energy_kwh: float,
        years: int = 25,
        model_type: str = 'linear',
        first_year_lid: Optional[float] = None,
        warranty_periods: Optional[List[Tuple[int, float]]] = None
    ) -> pd.DataFrame:
        """
        Project annual energy generation with degradation.

        Args:
            first_year_energy_kwh: First year energy generation (kWh)
            years: Number of years to project
            model_type: 'linear', 'exponential', or 'stepped'
            first_year_lid: First-year light-induced degradation (%)
            warranty_periods: Warranty guarantee points

        Returns:
            DataFrame with yearly energy projections
        """
        # Calculate capacity degradation
        if model_type == 'linear':
            capacity = self.calculate_linear_degradation(
                years=years,
                first_year_lid=first_year_lid
            )
        elif model_type == 'exponential':
            capacity = self.calculate_exponential_degradation(
                years=years,
                first_year_lid=first_year_lid
            )
        elif model_type == 'stepped':
            capacity = self.calculate_stepped_degradation(
                years=years,
                warranty_periods=warranty_periods
            )
        else:
            logger.warning(f"Unknown model type: {model_type}, using linear")
            capacity = self.calculate_linear_degradation(years=years)

        # Calculate energy for each year
        energy = first_year_energy_kwh * (capacity / 100.0)

        # Create DataFrame
        result = pd.DataFrame({
            'year': np.arange(years + 1),
            'capacity_pct': capacity,
            'degradation_pct': 100 - capacity,
            'annual_energy_kwh': energy,
            'cumulative_energy_kwh': energy.cumsum()
        })

        return result

    def calculate_lifetime_energy(
        self,
        first_year_energy_kwh: float,
        years: int = 25,
        model_type: str = 'linear',
        first_year_lid: Optional[float] = None
    ) -> Dict[str, float]:
        """
        Calculate total lifetime energy generation.

        Args:
            first_year_energy_kwh: First year energy generation (kWh)
            years: System lifetime (years)
            model_type: Degradation model type
            first_year_lid: First-year light-induced degradation (%)

        Returns:
            Dictionary with lifetime statistics
        """
        projection = self.project_energy_with_degradation(
            first_year_energy_kwh=first_year_energy_kwh,
            years=years,
            model_type=model_type,
            first_year_lid=first_year_lid
        )

        # Calculate statistics
        total_energy = projection['annual_energy_kwh'].sum()
        average_annual = projection['annual_energy_kwh'].mean()
        final_capacity = projection['capacity_pct'].iloc[-1]

        return {
            'lifetime_energy_kwh': total_energy,
            'average_annual_energy_kwh': average_annual,
            'first_year_energy_kwh': first_year_energy_kwh,
            'final_year_energy_kwh': projection['annual_energy_kwh'].iloc[-1],
            'final_capacity_pct': final_capacity,
            'total_degradation_pct': 100 - final_capacity,
            'lifetime_years': years
        }

    def calculate_degradation_uncertainty(
        self,
        first_year_energy_kwh: float,
        years: int = 25,
        degradation_std: float = 0.002  # Standard deviation of degradation rate
    ) -> Dict[str, pd.DataFrame]:
        """
        Calculate energy projections with uncertainty ranges (P90, P50, P10).

        Args:
            first_year_energy_kwh: First year energy generation (kWh)
            years: System lifetime (years)
            degradation_std: Standard deviation of degradation rate

        Returns:
            Dictionary with P90, P50, P10 projections
        """
        # P50 (expected): use base degradation rate
        p50 = self.project_energy_with_degradation(
            first_year_energy_kwh=first_year_energy_kwh,
            years=years,
            model_type='linear'
        )

        # P90 (conservative): higher degradation
        p90_rate = self.annual_degradation_rate + 1.28 * degradation_std
        p90_model = DegradationModel(annual_degradation_rate=p90_rate)
        p90 = p90_model.project_energy_with_degradation(
            first_year_energy_kwh=first_year_energy_kwh,
            years=years,
            model_type='linear'
        )

        # P10 (optimistic): lower degradation
        p10_rate = max(0, self.annual_degradation_rate - 1.28 * degradation_std)
        p10_model = DegradationModel(annual_degradation_rate=p10_rate)
        p10 = p10_model.project_energy_with_degradation(
            first_year_energy_kwh=first_year_energy_kwh,
            years=years,
            model_type='linear'
        )

        return {
            'P50': p50,
            'P90': p90,
            'P10': p10
        }

    def verify_warranty_compliance(
        self,
        capacity_at_years: Dict[int, float],
        warranty_periods: Optional[List[Tuple[int, float]]] = None
    ) -> Dict[int, bool]:
        """
        Verify if projected degradation meets warranty guarantees.

        Args:
            capacity_at_years: Dictionary of {year: capacity_pct}
            warranty_periods: List of (year, min_capacity_pct) tuples

        Returns:
            Dictionary of {year: meets_warranty}
        """
        if warranty_periods is None:
            warranty_periods = self.warranty_periods or []

        results = {}
        for year, min_capacity in warranty_periods:
            if year in capacity_at_years:
                actual_capacity = capacity_at_years[year]
                results[year] = actual_capacity >= min_capacity
            else:
                results[year] = None  # Year not in projection

        return results

    def estimate_lid_impact(
        self,
        module_type: str = 'mono_si',
        initial_capacity: float = 100.0
    ) -> Dict[str, float]:
        """
        Estimate light-induced degradation (LID) impact.

        Args:
            module_type: Module technology type
            initial_capacity: Initial capacity (%)

        Returns:
            Dictionary with LID estimates
        """
        # Typical LID by module type (first year)
        lid_rates = {
            'mono_si': 0.02,      # 2% LID typical
            'poly_si': 0.025,     # 2.5% LID
            'perc': 0.015,        # 1.5% LID (lower for PERC)
            'bifacial': 0.015,    # 1.5% LID
            'cdte': 0.03,         # 3% LID (higher initial, stabilizes)
            'cigs': 0.02,         # 2% LID
            'thin_film': 0.03,    # 3% LID
        }

        lid_rate = lid_rates.get(module_type, 0.02)

        return {
            'lid_percentage': lid_rate * 100,
            'capacity_after_lid': initial_capacity * (1 - lid_rate),
            'lid_loss_kwh_per_kwp': 1000 * lid_rate,  # For 1 kWp system
            'module_type': module_type
        }

    def compare_degradation_scenarios(
        self,
        first_year_energy_kwh: float,
        years: int = 25
    ) -> pd.DataFrame:
        """
        Compare different degradation scenarios.

        Args:
            first_year_energy_kwh: First year energy generation (kWh)
            years: System lifetime (years)

        Returns:
            DataFrame comparing scenarios
        """
        scenarios = {
            'Optimistic (0.3%/yr)': 0.003,
            'Typical (0.5%/yr)': 0.005,
            'Conservative (0.7%/yr)': 0.007,
            'Poor (1.0%/yr)': 0.010
        }

        results = []

        for scenario_name, deg_rate in scenarios.items():
            model = DegradationModel(annual_degradation_rate=deg_rate)
            lifetime_stats = model.calculate_lifetime_energy(
                first_year_energy_kwh=first_year_energy_kwh,
                years=years
            )

            results.append({
                'scenario': scenario_name,
                'degradation_rate_pct': deg_rate * 100,
                'lifetime_energy_kwh': lifetime_stats['lifetime_energy_kwh'],
                'final_capacity_pct': lifetime_stats['final_capacity_pct'],
                'average_annual_kwh': lifetime_stats['average_annual_energy_kwh']
            })

        return pd.DataFrame(results)
