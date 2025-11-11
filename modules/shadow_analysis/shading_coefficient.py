"""
Shading Coefficient Calculator per IEC 61724

Calculates shading coefficients and losses according to IEC 61724 standard
for PV system performance monitoring.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Union
from datetime import datetime


class ShadingCoefficientCalculator:
    """
    Calculate shading coefficients per IEC 61724 standard.

    IEC 61724 defines methods for monitoring photovoltaic system performance,
    including shading loss calculations.
    """

    def __init__(self):
        """Initialize shading coefficient calculator."""
        pass

    def calculate_shading_factor(
        self,
        shaded_percentage: float
    ) -> float:
        """
        Calculate shading factor from shaded percentage.

        Shading Factor = 1 - (Shaded Area / Total Area)

        Args:
            shaded_percentage: Percentage of area that is shaded (0-100)

        Returns:
            Shading factor (0-1), where 1 = no shading, 0 = fully shaded
        """
        if not 0 <= shaded_percentage <= 100:
            raise ValueError("Shaded percentage must be between 0 and 100")

        shading_factor = 1 - (shaded_percentage / 100)
        return shading_factor

    def calculate_shading_loss_percentage(
        self,
        shaded_percentage: float,
        shading_impact_factor: float = 1.0
    ) -> float:
        """
        Calculate shading loss percentage.

        Args:
            shaded_percentage: Percentage of area that is shaded (0-100)
            shading_impact_factor: Impact factor (1.0 = linear, >1.0 = disproportionate)

        Returns:
            Shading loss percentage
        """
        shading_loss = shaded_percentage * shading_impact_factor
        return min(shading_loss, 100)  # Cap at 100%

    def calculate_time_weighted_shading_coefficient(
        self,
        hourly_shading_df: pd.DataFrame,
        irradiance_weights: Optional[pd.Series] = None
    ) -> Dict[str, float]:
        """
        Calculate time-weighted shading coefficient.

        Per IEC 61724, shading losses should be weighted by irradiance
        to accurately reflect impact on energy production.

        Args:
            hourly_shading_df: DataFrame with 'timestamp' and 'shaded_percentage'
            irradiance_weights: Optional Series with irradiance values for weighting

        Returns:
            Dictionary with shading coefficients and statistics
        """
        if len(hourly_shading_df) == 0:
            return {
                'weighted_shading_coefficient': 1.0,
                'weighted_shading_loss_pct': 0.0,
                'unweighted_shading_coefficient': 1.0,
                'unweighted_shading_loss_pct': 0.0
            }

        # Calculate unweighted (time-averaged) shading
        avg_shaded_pct = hourly_shading_df['shaded_percentage'].mean()
        unweighted_coeff = self.calculate_shading_factor(avg_shaded_pct)

        # Calculate weighted shading if irradiance data is provided
        if irradiance_weights is not None and len(irradiance_weights) == len(hourly_shading_df):
            # Normalize irradiance weights
            total_irradiance = irradiance_weights.sum()
            if total_irradiance > 0:
                normalized_weights = irradiance_weights / total_irradiance
                weighted_shaded_pct = (
                    hourly_shading_df['shaded_percentage'] * normalized_weights
                ).sum()
                weighted_coeff = self.calculate_shading_factor(weighted_shaded_pct)
            else:
                weighted_coeff = unweighted_coeff
                weighted_shaded_pct = avg_shaded_pct
        else:
            weighted_coeff = unweighted_coeff
            weighted_shaded_pct = avg_shaded_pct

        return {
            'weighted_shading_coefficient': weighted_coeff,
            'weighted_shading_loss_pct': weighted_shaded_pct,
            'unweighted_shading_coefficient': unweighted_coeff,
            'unweighted_shading_loss_pct': avg_shaded_pct
        }

    def calculate_annual_shading_coefficient(
        self,
        monthly_shading_data: Dict[str, pd.DataFrame],
        monthly_irradiance: Optional[Dict[str, float]] = None
    ) -> Dict[str, float]:
        """
        Calculate annual shading coefficient from monthly data.

        Args:
            monthly_shading_data: Dictionary mapping month name to shading DataFrame
            monthly_irradiance: Optional dictionary with monthly total irradiance

        Returns:
            Dictionary with annual shading statistics
        """
        all_shading_values = []
        all_weights = []

        for month, df in monthly_shading_data.items():
            if len(df) > 0:
                avg_shading = df['shaded_percentage'].mean()
                all_shading_values.append(avg_shading)

                # Use irradiance as weight if available
                if monthly_irradiance and month in monthly_irradiance:
                    weight = monthly_irradiance[month]
                else:
                    weight = 1.0  # Equal weight if no irradiance data
                all_weights.append(weight)

        if len(all_shading_values) == 0:
            return {
                'annual_shading_coefficient': 1.0,
                'annual_shading_loss_pct': 0.0,
                'months_analyzed': 0
            }

        # Calculate weighted average
        all_weights = np.array(all_weights)
        all_shading_values = np.array(all_shading_values)

        if all_weights.sum() > 0:
            weighted_avg_shading = np.average(all_shading_values, weights=all_weights)
        else:
            weighted_avg_shading = np.mean(all_shading_values)

        annual_coeff = self.calculate_shading_factor(weighted_avg_shading)

        return {
            'annual_shading_coefficient': annual_coeff,
            'annual_shading_loss_pct': weighted_avg_shading,
            'months_analyzed': len(all_shading_values)
        }

    def calculate_generation_loss_from_shading(
        self,
        expected_generation_kwh: float,
        shading_coefficient: float,
        system_losses: float = 0.0
    ) -> Dict[str, float]:
        """
        Calculate generation loss due to shading.

        Args:
            expected_generation_kwh: Expected generation without shading (kWh)
            shading_coefficient: Shading coefficient (0-1)
            system_losses: Other system losses as fraction (0-1)

        Returns:
            Dictionary with generation estimates
        """
        # Apply shading coefficient
        generation_after_shading = expected_generation_kwh * shading_coefficient

        # Apply other system losses
        generation_after_all_losses = generation_after_shading * (1 - system_losses)

        # Calculate losses
        shading_loss_kwh = expected_generation_kwh - generation_after_shading
        total_loss_kwh = expected_generation_kwh - generation_after_all_losses

        return {
            'expected_generation_kwh': expected_generation_kwh,
            'generation_after_shading_kwh': generation_after_shading,
            'generation_after_all_losses_kwh': generation_after_all_losses,
            'shading_loss_kwh': shading_loss_kwh,
            'shading_loss_percentage': (shading_loss_kwh / expected_generation_kwh * 100) if expected_generation_kwh > 0 else 0,
            'total_loss_kwh': total_loss_kwh,
            'total_loss_percentage': (total_loss_kwh / expected_generation_kwh * 100) if expected_generation_kwh > 0 else 0
        }

    def calculate_shading_loss_matrix(
        self,
        hourly_shading_df: pd.DataFrame,
        hourly_irradiance_df: Optional[pd.DataFrame] = None
    ) -> pd.DataFrame:
        """
        Create a shading loss matrix showing losses by hour and day.

        Args:
            hourly_shading_df: DataFrame with 'timestamp' and 'shaded_percentage'
            hourly_irradiance_df: Optional DataFrame with 'timestamp' and 'irradiance'

        Returns:
            DataFrame with hour-by-day shading loss matrix
        """
        df = hourly_shading_df.copy()

        # Extract hour and date
        df['hour'] = pd.to_datetime(df['timestamp']).dt.hour
        df['date'] = pd.to_datetime(df['timestamp']).dt.date

        # Add irradiance if available
        if hourly_irradiance_df is not None:
            df = df.merge(
                hourly_irradiance_df[['timestamp', 'irradiance']],
                on='timestamp',
                how='left'
            )
            # Weight shading by irradiance
            df['weighted_shading'] = df['shaded_percentage'] * df['irradiance']
        else:
            df['weighted_shading'] = df['shaded_percentage']

        # Create pivot table
        matrix = df.pivot_table(
            values='weighted_shading',
            index='date',
            columns='hour',
            aggfunc='mean'
        )

        return matrix

    def calculate_iec_61724_performance_ratio_adjustment(
        self,
        measured_pr: float,
        shading_coefficient: float
    ) -> Dict[str, float]:
        """
        Adjust Performance Ratio (PR) for shading per IEC 61724.

        Args:
            measured_pr: Measured performance ratio (0-1)
            shading_coefficient: Shading coefficient (0-1)

        Returns:
            Dictionary with adjusted PR values
        """
        # Adjusted PR accounts for shading losses
        adjusted_pr = measured_pr / shading_coefficient if shading_coefficient > 0 else 0

        return {
            'measured_pr': measured_pr,
            'shading_coefficient': shading_coefficient,
            'adjusted_pr': adjusted_pr,
            'shading_impact_on_pr': measured_pr - (measured_pr / shading_coefficient) if shading_coefficient > 0 else 0
        }

    def calculate_seasonal_shading_pattern(
        self,
        seasonal_data: Dict[str, pd.DataFrame]
    ) -> pd.DataFrame:
        """
        Analyze seasonal shading patterns.

        Args:
            seasonal_data: Dictionary mapping season name to shading DataFrame

        Returns:
            DataFrame with seasonal statistics
        """
        results = []

        for season, df in seasonal_data.items():
            if len(df) > 0:
                result = {
                    'season': season,
                    'avg_shading_pct': df['shaded_percentage'].mean(),
                    'max_shading_pct': df['shaded_percentage'].max(),
                    'min_shading_pct': df['shaded_percentage'].min(),
                    'std_shading_pct': df['shaded_percentage'].std(),
                    'hours_analyzed': len(df)
                }
                results.append(result)

        return pd.DataFrame(results)

    def calculate_disproportionate_shading_factor(
        self,
        partial_shading_percentage: float,
        string_configuration: str = 'parallel'
    ) -> float:
        """
        Calculate disproportionate shading impact factor.

        Partial shading can have disproportionate impact due to string
        configuration and bypass diode behavior.

        Args:
            partial_shading_percentage: Percentage of partial shading (0-100)
            string_configuration: 'parallel', 'series', or 'mixed'

        Returns:
            Impact factor (>1.0 indicates disproportionate impact)
        """
        if partial_shading_percentage <= 0:
            return 1.0

        # Simplified model for disproportionate shading impact
        if string_configuration == 'series':
            # Series strings have highest disproportionate impact
            impact_factor = 1.0 + (partial_shading_percentage / 100) * 0.5
        elif string_configuration == 'parallel':
            # Parallel strings have minimal disproportionate impact
            impact_factor = 1.0 + (partial_shading_percentage / 100) * 0.1
        else:  # mixed
            # Mixed configuration is in between
            impact_factor = 1.0 + (partial_shading_percentage / 100) * 0.3

        return impact_factor

    def generate_shading_report_iec61724(
        self,
        hourly_shading_df: pd.DataFrame,
        system_capacity_kw: float,
        expected_generation_kwh: float,
        irradiance_weights: Optional[pd.Series] = None
    ) -> Dict:
        """
        Generate comprehensive shading report per IEC 61724.

        Args:
            hourly_shading_df: DataFrame with hourly shading data
            system_capacity_kw: System capacity in kW
            expected_generation_kwh: Expected annual generation in kWh
            irradiance_weights: Optional irradiance weights

        Returns:
            Dictionary with comprehensive shading report
        """
        # Calculate shading coefficients
        coefficients = self.calculate_time_weighted_shading_coefficient(
            hourly_shading_df,
            irradiance_weights
        )

        # Calculate generation losses
        generation_losses = self.calculate_generation_loss_from_shading(
            expected_generation_kwh,
            coefficients['weighted_shading_coefficient']
        )

        # Calculate statistics
        stats = {
            'total_hours_analyzed': len(hourly_shading_df),
            'avg_shading_pct': hourly_shading_df['shaded_percentage'].mean(),
            'max_shading_pct': hourly_shading_df['shaded_percentage'].max(),
            'min_shading_pct': hourly_shading_df['shaded_percentage'].min(),
            'hours_with_shading': len(hourly_shading_df[hourly_shading_df['shaded_percentage'] > 0]),
            'hours_shadow_free': len(hourly_shading_df[hourly_shading_df['shaded_percentage'] == 0])
        }

        return {
            'standard': 'IEC 61724',
            'system_capacity_kw': system_capacity_kw,
            'shading_coefficients': coefficients,
            'generation_impact': generation_losses,
            'statistics': stats,
            'timestamp': datetime.now().isoformat()
        }
