"""
Inverter Selection and Sizing

Provides tools for selecting and sizing inverters based on PV array configuration,
DC:AC ratio optimization, and electrical compatibility.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass


@dataclass
class InverterSelectionCriteria:
    """Criteria for inverter selection"""
    inverter_type: Optional[List[str]] = None  # "String", "Central", "Micro"
    min_capacity_kw: Optional[float] = None
    max_capacity_kw: Optional[float] = None
    min_efficiency: Optional[float] = None
    max_cost_per_kw: Optional[float] = None
    min_mppt: Optional[int] = None
    application: Optional[List[str]] = None


class InverterSelector:
    """
    Inverter selection and sizing with DC:AC ratio optimization
    """

    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize inverter selector

        Args:
            db_path: Path to inverters CSV database
        """
        if db_path is None:
            db_path = Path(__file__).parent.parent.parent / "data" / "databases" / "inverters.csv"

        self.db_path = db_path
        self.inverters_df = pd.read_csv(db_path)

    def get_all_inverters(self) -> pd.DataFrame:
        """Get all inverters from database"""
        return self.inverters_df.copy()

    def filter_inverters(self, criteria: InverterSelectionCriteria) -> pd.DataFrame:
        """
        Filter inverters based on selection criteria

        Args:
            criteria: InverterSelectionCriteria object

        Returns:
            Filtered DataFrame of inverters
        """
        df = self.inverters_df.copy()

        if criteria.inverter_type is not None:
            df = df[df['type'].isin(criteria.inverter_type)]

        if criteria.min_capacity_kw is not None:
            df = df[df['capacity_kw'] >= criteria.min_capacity_kw]

        if criteria.max_capacity_kw is not None:
            df = df[df['capacity_kw'] <= criteria.max_capacity_kw]

        if criteria.min_efficiency is not None:
            df = df[df['efficiency_pct'] >= criteria.min_efficiency]

        if criteria.max_cost_per_kw is not None:
            df = df[df['cost_inr_per_kw'] <= criteria.max_cost_per_kw]

        if criteria.min_mppt is not None:
            df = df[df['num_mppt'] >= criteria.min_mppt]

        if criteria.application is not None:
            df = df[df['application'].isin(criteria.application)]

        return df

    def size_inverter(
        self,
        dc_capacity_kw: float,
        module_vmp: float,
        module_voc: float,
        target_dc_ac_ratio: float = 1.2,
        dc_ac_ratio_range: Tuple[float, float] = (1.1, 1.3),
        criteria: Optional[InverterSelectionCriteria] = None,
        optimization: str = "cost"
    ) -> Tuple[pd.Series, Dict]:
        """
        Select and size inverter for a given DC array

        Args:
            dc_capacity_kw: DC array capacity in kW
            module_vmp: Module voltage at maximum power point (V)
            module_voc: Module open circuit voltage (V)
            target_dc_ac_ratio: Target DC to AC ratio (typically 1.1-1.3)
            dc_ac_ratio_range: Acceptable range for DC:AC ratio
            criteria: Additional selection criteria
            optimization: Optimization target ("cost", "efficiency", "capacity")

        Returns:
            Tuple of (selected inverter Series, sizing details dict)
        """
        if criteria is None:
            criteria = InverterSelectionCriteria()

        # Filter inverters
        filtered_df = self.filter_inverters(criteria)

        if len(filtered_df) == 0:
            raise ValueError("No inverters match the specified criteria")

        # Calculate required AC capacity
        target_ac_capacity = dc_capacity_kw / target_dc_ac_ratio

        # Filter by AC capacity (allow some margin)
        min_ac = dc_capacity_kw / dc_ac_ratio_range[1]
        max_ac = dc_capacity_kw / dc_ac_ratio_range[0]

        filtered_df = filtered_df[
            (filtered_df['capacity_kw'] >= min_ac * 0.9) &
            (filtered_df['capacity_kw'] <= max_ac * 1.1)
        ].copy()

        if len(filtered_df) == 0:
            raise ValueError(
                f"No inverters found for DC capacity {dc_capacity_kw} kW "
                f"with DC:AC ratio {dc_ac_ratio_range[0]}-{dc_ac_ratio_range[1]}"
            )

        # Calculate actual DC:AC ratio
        filtered_df['dc_ac_ratio'] = dc_capacity_kw / filtered_df['capacity_kw']

        # Filter by DC:AC ratio range
        filtered_df = filtered_df[
            (filtered_df['dc_ac_ratio'] >= dc_ac_ratio_range[0]) &
            (filtered_df['dc_ac_ratio'] <= dc_ac_ratio_range[1])
        ]

        if len(filtered_df) == 0:
            raise ValueError(
                f"No inverters found within DC:AC ratio range {dc_ac_ratio_range[0]}-{dc_ac_ratio_range[1]}"
            )

        # Calculate number of inverters needed
        filtered_df['num_inverters'] = 1  # For single inverter selection
        filtered_df['total_capacity_kw'] = filtered_df['capacity_kw']
        filtered_df['total_cost_inr'] = (
            filtered_df['capacity_kw'] * filtered_df['cost_inr_per_kw']
        )

        # Check voltage compatibility
        # Filter inverters where MPPT range is compatible with module voltage
        # We'll check this for a reasonable string configuration later

        # Select based on optimization
        if optimization == "cost":
            best_idx = filtered_df['total_cost_inr'].idxmin()
        elif optimization == "efficiency":
            best_idx = filtered_df['efficiency_pct'].idxmax()
        elif optimization == "capacity":
            # Closest to target DC:AC ratio
            filtered_df['dc_ac_deviation'] = abs(
                filtered_df['dc_ac_ratio'] - target_dc_ac_ratio
            )
            best_idx = filtered_df['dc_ac_deviation'].idxmin()
        else:
            raise ValueError(f"Unknown optimization: {optimization}")

        selected_inverter = filtered_df.loc[best_idx]

        # Prepare sizing details
        details = {
            'num_inverters': 1,
            'total_ac_capacity_kw': float(selected_inverter['capacity_kw']),
            'dc_ac_ratio': float(selected_inverter['dc_ac_ratio']),
            'total_cost_inr': float(selected_inverter['total_cost_inr']),
            'cost_per_kw_ac': float(selected_inverter['cost_inr_per_kw']),
            'efficiency': float(selected_inverter['efficiency_pct']),
            'num_mppt': int(selected_inverter['num_mppt']),
            'max_dc_power_kw': float(selected_inverter['max_dc_power_kw']),
        }

        return selected_inverter, details

    def size_inverter_multi(
        self,
        dc_capacity_kw: float,
        target_dc_ac_ratio: float = 1.2,
        criteria: Optional[InverterSelectionCriteria] = None,
    ) -> List[Tuple[pd.Series, int, Dict]]:
        """
        Find multiple inverter configurations for a given DC capacity

        Args:
            dc_capacity_kw: Total DC array capacity in kW
            target_dc_ac_ratio: Target DC to AC ratio
            criteria: Additional selection criteria

        Returns:
            List of tuples (inverter Series, number needed, details dict)
        """
        if criteria is None:
            criteria = InverterSelectionCriteria()

        filtered_df = self.filter_inverters(criteria)

        if len(filtered_df) == 0:
            raise ValueError("No inverters match the specified criteria")

        configurations = []

        for idx, inverter in filtered_df.iterrows():
            # Calculate how many inverters needed
            num_inverters = np.ceil(dc_capacity_kw / (inverter['capacity_kw'] * target_dc_ac_ratio))

            total_ac_capacity = num_inverters * inverter['capacity_kw']
            actual_dc_ac_ratio = dc_capacity_kw / total_ac_capacity

            # Check if within acceptable range
            if 1.0 <= actual_dc_ac_ratio <= 1.35:
                details = {
                    'num_inverters': int(num_inverters),
                    'total_ac_capacity_kw': float(total_ac_capacity),
                    'dc_ac_ratio': float(actual_dc_ac_ratio),
                    'total_cost_inr': float(num_inverters * inverter['capacity_kw'] * inverter['cost_inr_per_kw']),
                    'cost_per_kw_dc': float(
                        (num_inverters * inverter['capacity_kw'] * inverter['cost_inr_per_kw']) / dc_capacity_kw
                    ),
                    'efficiency': float(inverter['efficiency_pct']),
                }

                configurations.append((inverter, int(num_inverters), details))

        # Sort by total cost
        configurations.sort(key=lambda x: x[2]['total_cost_inr'])

        return configurations

    def check_voltage_compatibility(
        self,
        inverter: pd.Series,
        module_voc: float,
        module_vmp: float,
        modules_in_series: int,
        temp_coeff_voc: float = -0.0025,
        min_temp_c: float = 0,
        max_temp_c: float = 70
    ) -> Dict:
        """
        Check voltage compatibility between modules and inverter

        Args:
            inverter: Inverter data series
            module_voc: Module open circuit voltage at STC (V)
            module_vmp: Module voltage at max power at STC (V)
            modules_in_series: Number of modules in series
            temp_coeff_voc: Temperature coefficient for Voc (%/°C)
            min_temp_c: Minimum ambient temperature
            max_temp_c: Maximum ambient temperature

        Returns:
            Dictionary with compatibility check results
        """
        # Calculate voltage at extreme temperatures
        # At minimum temperature, Voc increases
        voc_at_min_temp = module_voc * (1 + temp_coeff_voc * (min_temp_c - 25))
        max_string_voc = voc_at_min_temp * modules_in_series

        # At maximum temperature, Vmp decreases
        vmp_at_max_temp = module_vmp * (1 + temp_coeff_voc * 0.8 * (max_temp_c - 25))
        min_string_vmp = vmp_at_max_temp * modules_in_series

        # Standard operating conditions
        string_voc_stc = module_voc * modules_in_series
        string_vmp_stc = module_vmp * modules_in_series

        # Check compatibility
        voc_compatible = max_string_voc <= inverter['input_voltage_max_v']
        mppt_compatible = (
            (min_string_vmp >= inverter['mppt_voltage_min_v']) and
            (string_vmp_stc <= inverter['mppt_voltage_max_v'])
        )
        input_compatible = string_voc_stc >= inverter['input_voltage_min_v']

        overall_compatible = voc_compatible and mppt_compatible and input_compatible

        return {
            'compatible': overall_compatible,
            'voc_compatible': voc_compatible,
            'mppt_compatible': mppt_compatible,
            'input_compatible': input_compatible,
            'string_voc_stc': string_voc_stc,
            'string_vmp_stc': string_vmp_stc,
            'max_string_voc': max_string_voc,
            'min_string_vmp': min_string_vmp,
            'inverter_max_voltage': inverter['input_voltage_max_v'],
            'inverter_mppt_range': f"{inverter['mppt_voltage_min_v']}-{inverter['mppt_voltage_max_v']} V",
            'safety_margin_pct': ((inverter['input_voltage_max_v'] - max_string_voc) /
                                  inverter['input_voltage_max_v'] * 100),
        }

    def calculate_optimal_dc_ac_ratio(
        self,
        latitude: float,
        tilt_angle: Optional[float] = None,
        module_degradation: float = 0.5,
        ac_limit_hours: float = 100
    ) -> float:
        """
        Calculate optimal DC:AC ratio based on location and losses

        Args:
            latitude: Site latitude
            tilt_angle: Module tilt angle (if None, use latitude)
            module_degradation: Annual degradation rate (%)
            ac_limit_hours: Acceptable hours of AC limiting per year

        Returns:
            Recommended DC:AC ratio
        """
        if tilt_angle is None:
            tilt_angle = abs(latitude)

        # Base ratio considering inverter clipping
        # Higher for locations with more consistent irradiance
        base_ratio = 1.15

        # Adjust for latitude (higher DC:AC for lower latitudes - more sun)
        if abs(latitude) < 15:
            base_ratio += 0.10
        elif abs(latitude) < 25:
            base_ratio += 0.05

        # Adjust for degradation (higher ratio to compensate)
        degradation_adjustment = module_degradation / 100 * 0.5
        base_ratio += degradation_adjustment

        # Adjust for acceptable clipping hours
        # More clipping tolerance allows higher ratio
        if ac_limit_hours > 150:
            base_ratio += 0.05
        elif ac_limit_hours < 50:
            base_ratio -= 0.05

        # Cap the ratio
        optimal_ratio = min(max(base_ratio, 1.05), 1.35)

        return round(optimal_ratio, 2)

    def compare_inverters(self, inverter_models: List[str]) -> pd.DataFrame:
        """
        Compare specific inverters side by side

        Args:
            inverter_models: List of inverter model names

        Returns:
            DataFrame with comparison
        """
        comparison = self.inverters_df[
            self.inverters_df['model'].isin(inverter_models)
        ].copy()

        if len(comparison) == 0:
            raise ValueError("No inverters found with specified models")

        # Add calculated fields
        comparison['power_density_kw_per_mppt'] = (
            comparison['capacity_kw'] / comparison['num_mppt']
        )

        comparison['max_strings'] = (
            comparison['num_mppt'] * comparison['strings_per_mppt']
        )

        return comparison

    def get_statistics(self) -> Dict:
        """Get inverter database statistics"""
        return {
            'total_inverters': len(self.inverters_df),
            'manufacturers': self.inverters_df['manufacturer'].nunique(),
            'types': self.inverters_df['type'].unique().tolist(),
            'capacity_range_kw': {
                'min': float(self.inverters_df['capacity_kw'].min()),
                'max': float(self.inverters_df['capacity_kw'].max()),
                'mean': float(self.inverters_df['capacity_kw'].mean()),
            },
            'efficiency_range': {
                'min': float(self.inverters_df['efficiency_pct'].min()),
                'max': float(self.inverters_df['efficiency_pct'].max()),
                'mean': float(self.inverters_df['efficiency_pct'].mean()),
            },
            'cost_range_per_kw': {
                'min': float(self.inverters_df['cost_inr_per_kw'].min()),
                'max': float(self.inverters_df['cost_inr_per_kw'].max()),
                'mean': float(self.inverters_df['cost_inr_per_kw'].mean()),
            },
        }

    def get_manufacturers(self) -> List[str]:
        """Get list of all manufacturers"""
        return sorted(self.inverters_df['manufacturer'].unique().tolist())

    def get_types(self) -> List[str]:
        """Get list of all inverter types"""
        return sorted(self.inverters_df['type'].unique().tolist())


def calculate_inverter_losses(
    dc_power_kw: float,
    inverter_capacity_kw: float,
    max_efficiency_pct: float = 98.5,
    euro_efficiency_pct: Optional[float] = None
) -> Dict:
    """
    Calculate inverter conversion losses

    Args:
        dc_power_kw: DC input power
        inverter_capacity_kw: Inverter rated capacity
        max_efficiency_pct: Maximum efficiency at rated power
        euro_efficiency_pct: European weighted efficiency

    Returns:
        Dictionary with loss calculations
    """
    loading_pct = (dc_power_kw / inverter_capacity_kw) * 100

    # Efficiency curve (simplified)
    if loading_pct < 5:
        efficiency = max_efficiency_pct * 0.85
    elif loading_pct < 10:
        efficiency = max_efficiency_pct * 0.92
    elif loading_pct < 20:
        efficiency = max_efficiency_pct * 0.96
    elif loading_pct < 30:
        efficiency = max_efficiency_pct * 0.98
    elif loading_pct <= 100:
        efficiency = max_efficiency_pct
    else:
        # Clipping
        efficiency = max_efficiency_pct
        dc_power_kw = inverter_capacity_kw  # Clipped

    ac_power_kw = dc_power_kw * (efficiency / 100)
    power_loss_kw = dc_power_kw - ac_power_kw

    return {
        'loading_pct': loading_pct,
        'efficiency_pct': efficiency,
        'ac_power_kw': ac_power_kw,
        'power_loss_kw': power_loss_kw,
        'clipping': loading_pct > 100,
    }
