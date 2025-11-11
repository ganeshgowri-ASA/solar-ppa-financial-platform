"""
PV Module Database and Selection

Provides tools for filtering, selecting, and analyzing PV modules from a comprehensive database.
Includes algorithms for module selection based on area constraints, budget, efficiency, and performance.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass


@dataclass
class ModuleSelectionCriteria:
    """Criteria for module selection"""
    min_wattage: Optional[float] = None
    max_wattage: Optional[float] = None
    min_efficiency: Optional[float] = None
    max_cost_per_wp: Optional[float] = None
    technology: Optional[List[str]] = None
    application: Optional[List[str]] = None
    bifacial_only: bool = False
    min_warranty: Optional[int] = None
    max_degradation: Optional[float] = None


class ModuleDatabase:
    """
    PV Module Database with selection and analysis capabilities
    """

    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize module database

        Args:
            db_path: Path to PV modules CSV database
        """
        if db_path is None:
            # Default path
            db_path = Path(__file__).parent.parent.parent / "data" / "databases" / "pv_modules.csv"

        self.db_path = db_path
        self.modules_df = pd.read_csv(db_path)

    def get_all_modules(self) -> pd.DataFrame:
        """Get all modules from database"""
        return self.modules_df.copy()

    def filter_modules(self, criteria: ModuleSelectionCriteria) -> pd.DataFrame:
        """
        Filter modules based on selection criteria

        Args:
            criteria: ModuleSelectionCriteria object

        Returns:
            Filtered DataFrame of modules
        """
        df = self.modules_df.copy()

        # Apply filters
        if criteria.min_wattage is not None:
            df = df[df['wattage_w'] >= criteria.min_wattage]

        if criteria.max_wattage is not None:
            df = df[df['wattage_w'] <= criteria.max_wattage]

        if criteria.min_efficiency is not None:
            df = df[df['efficiency_pct'] >= criteria.min_efficiency]

        if criteria.max_cost_per_wp is not None:
            df = df[df['cost_inr_per_wp'] <= criteria.max_cost_per_wp]

        if criteria.technology is not None:
            df = df[df['technology'].isin(criteria.technology)]

        if criteria.application is not None:
            df = df[df['application'].isin(criteria.application)]

        if criteria.bifacial_only:
            df = df[df['bifacial'] == True]

        if criteria.min_warranty is not None:
            df = df[df['warranty_years'] >= criteria.min_warranty]

        if criteria.max_degradation is not None:
            df = df[df['degradation_rate_pct'] <= criteria.max_degradation]

        return df

    def select_best_module(
        self,
        capacity_kw: float,
        available_area_sqm: Optional[float] = None,
        budget_inr: Optional[float] = None,
        criteria: Optional[ModuleSelectionCriteria] = None,
        optimization: str = "cost"  # "cost", "efficiency", "performance"
    ) -> Tuple[pd.Series, Dict]:
        """
        Select the best module for a given system size

        Args:
            capacity_kw: Target system capacity in kW
            available_area_sqm: Available installation area in square meters
            budget_inr: Total budget for modules in INR
            criteria: Additional selection criteria
            optimization: Optimization target ("cost", "efficiency", "performance")

        Returns:
            Tuple of (selected module Series, selection details dict)
        """
        # Filter modules
        if criteria is None:
            criteria = ModuleSelectionCriteria()

        filtered_df = self.filter_modules(criteria)

        if len(filtered_df) == 0:
            raise ValueError("No modules match the specified criteria")

        # Calculate number of modules needed for each option
        capacity_w = capacity_kw * 1000
        filtered_df = filtered_df.copy()
        filtered_df['modules_needed'] = np.ceil(capacity_w / filtered_df['wattage_w'])
        filtered_df['actual_capacity_kw'] = (filtered_df['modules_needed'] * filtered_df['wattage_w']) / 1000

        # Calculate module area (length * width in m²)
        filtered_df['module_area_sqm'] = (filtered_df['length_mm'] * filtered_df['width_mm']) / 1_000_000
        filtered_df['total_area_sqm'] = filtered_df['modules_needed'] * filtered_df['module_area_sqm']

        # Calculate total cost
        filtered_df['total_cost_inr'] = (filtered_df['modules_needed'] *
                                         filtered_df['wattage_w'] *
                                         filtered_df['cost_inr_per_wp'])

        # Apply area constraint
        if available_area_sqm is not None:
            filtered_df = filtered_df[filtered_df['total_area_sqm'] <= available_area_sqm]

        # Apply budget constraint
        if budget_inr is not None:
            filtered_df = filtered_df[filtered_df['total_cost_inr'] <= budget_inr]

        if len(filtered_df) == 0:
            raise ValueError("No modules meet the area and budget constraints")

        # Select based on optimization criteria
        if optimization == "cost":
            # Lowest total cost
            best_idx = filtered_df['total_cost_inr'].idxmin()
        elif optimization == "efficiency":
            # Highest efficiency
            best_idx = filtered_df['efficiency_pct'].idxmax()
        elif optimization == "performance":
            # Best performance score considering efficiency, degradation, and warranty
            filtered_df['performance_score'] = (
                filtered_df['efficiency_pct'] * 0.4 +
                (1 - filtered_df['degradation_rate_pct']) * 100 * 0.3 +
                (filtered_df['warranty_years'] / 30) * 100 * 0.3
            )
            best_idx = filtered_df['performance_score'].idxmax()
        else:
            raise ValueError(f"Unknown optimization: {optimization}")

        selected_module = filtered_df.loc[best_idx]

        # Prepare selection details
        details = {
            'modules_needed': int(selected_module['modules_needed']),
            'actual_capacity_kw': float(selected_module['actual_capacity_kw']),
            'total_area_sqm': float(selected_module['total_area_sqm']),
            'total_cost_inr': float(selected_module['total_cost_inr']),
            'cost_per_kw': float(selected_module['total_cost_inr'] / selected_module['actual_capacity_kw']),
            'area_utilization_pct': (float(selected_module['total_area_sqm'] / available_area_sqm * 100)
                                    if available_area_sqm else None),
            'budget_utilization_pct': (float(selected_module['total_cost_inr'] / budget_inr * 100)
                                       if budget_inr else None),
        }

        return selected_module, details

    def compare_modules(self, module_models: List[str]) -> pd.DataFrame:
        """
        Compare specific modules side by side

        Args:
            module_models: List of module model names

        Returns:
            DataFrame with comparison
        """
        comparison = self.modules_df[self.modules_df['model'].isin(module_models)].copy()

        if len(comparison) == 0:
            raise ValueError("No modules found with specified models")

        # Add calculated fields
        comparison['power_density_w_per_sqm'] = (
            comparison['wattage_w'] /
            ((comparison['length_mm'] * comparison['width_mm']) / 1_000_000)
        )

        # Calculate 25-year degraded power
        comparison['power_year_25_w'] = (
            comparison['wattage_w'] *
            (1 - comparison['degradation_rate_pct'] / 100) ** 25
        )

        # Lifetime cost per Wp
        comparison['lifetime_cost_per_wp'] = (
            comparison['cost_inr_per_wp'] /
            (1 - (comparison['degradation_rate_pct'] / 100 * comparison['warranty_years']))
        )

        return comparison

    def get_statistics(self) -> Dict:
        """Get database statistics"""
        return {
            'total_modules': len(self.modules_df),
            'manufacturers': self.modules_df['manufacturer'].nunique(),
            'technologies': self.modules_df['technology'].unique().tolist(),
            'wattage_range': {
                'min': float(self.modules_df['wattage_w'].min()),
                'max': float(self.modules_df['wattage_w'].max()),
                'mean': float(self.modules_df['wattage_w'].mean()),
            },
            'efficiency_range': {
                'min': float(self.modules_df['efficiency_pct'].min()),
                'max': float(self.modules_df['efficiency_pct'].max()),
                'mean': float(self.modules_df['efficiency_pct'].mean()),
            },
            'cost_range': {
                'min': float(self.modules_df['cost_inr_per_wp'].min()),
                'max': float(self.modules_df['cost_inr_per_wp'].max()),
                'mean': float(self.modules_df['cost_inr_per_wp'].mean()),
            },
        }

    def calculate_lifetime_energy(
        self,
        module: pd.Series,
        system_capacity_kw: float,
        annual_irradiation_kwh_m2: float = 1900,
        performance_ratio: float = 0.80,
        years: int = 25
    ) -> Dict:
        """
        Calculate lifetime energy production for a module

        Args:
            module: Module Series from database
            system_capacity_kw: System capacity in kW
            annual_irradiation_kwh_m2: Annual irradiation in kWh/m²
            performance_ratio: System performance ratio
            years: Project lifetime in years

        Returns:
            Dictionary with energy production details
        """
        degradation_rate = module['degradation_rate_pct'] / 100

        # Calculate yearly energy
        yearly_energy = []
        for year in range(1, years + 1):
            # Account for degradation
            capacity_factor = (1 - degradation_rate) ** year
            year_production = (
                system_capacity_kw *
                annual_irradiation_kwh_m2 *
                performance_ratio *
                capacity_factor
            )
            yearly_energy.append(year_production)

        total_energy = sum(yearly_energy)

        return {
            'yearly_energy_kwh': yearly_energy,
            'total_energy_kwh': total_energy,
            'average_annual_kwh': total_energy / years,
            'year_1_energy_kwh': yearly_energy[0],
            'year_25_energy_kwh': yearly_energy[-1],
            'energy_degradation_pct': (1 - yearly_energy[-1] / yearly_energy[0]) * 100,
        }

    def get_manufacturers(self) -> List[str]:
        """Get list of all manufacturers"""
        return sorted(self.modules_df['manufacturer'].unique().tolist())

    def get_technologies(self) -> List[str]:
        """Get list of all technologies"""
        return sorted(self.modules_df['technology'].unique().tolist())

    def get_applications(self) -> List[str]:
        """Get list of all applications"""
        return sorted(self.modules_df['application'].unique().tolist())


def calculate_temperature_adjusted_power(
    module: pd.Series,
    cell_temperature_c: float,
    stc_temperature_c: float = 25
) -> float:
    """
    Calculate temperature-adjusted module power

    Args:
        module: Module data series
        cell_temperature_c: Operating cell temperature
        stc_temperature_c: Standard test condition temperature (25°C)

    Returns:
        Temperature-adjusted power in watts
    """
    temp_diff = cell_temperature_c - stc_temperature_c
    temp_coeff = module['temp_coeff_pmax_pct'] / 100

    adjusted_power = module['wattage_w'] * (1 + temp_coeff * temp_diff)

    return adjusted_power


def calculate_cell_temperature(
    ambient_temp_c: float,
    irradiance_w_m2: float,
    noct: float = 45,
    noct_irradiance: float = 800
) -> float:
    """
    Calculate cell temperature from ambient conditions

    Args:
        ambient_temp_c: Ambient temperature in °C
        irradiance_w_m2: Irradiance in W/m²
        noct: Nominal Operating Cell Temperature (typically 45°C)
        noct_irradiance: NOCT irradiance condition (800 W/m²)

    Returns:
        Cell temperature in °C
    """
    cell_temp = ambient_temp_c + (irradiance_w_m2 / noct_irradiance) * (noct - 20)
    return cell_temp
