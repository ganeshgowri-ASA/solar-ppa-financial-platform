"""
Typical Meteorological Year (TMY) Generator

Generates TMY data by selecting typical months from multiple years of historical data.
Based on the Sandia method for TMY generation.
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Optional
from . import WeatherData, logger


class TMYGenerator:
    """Generate Typical Meteorological Year from historical data"""

    def __init__(self):
        # Weights for different parameters (Sandia method)
        self.weights = {
            'ghi': 0.5,  # Highest weight for solar radiation
            'ambient_temp': 0.2,
            'wind_speed': 0.1,
            'humidity': 0.1,
            'dni': 0.05,
            'dhi': 0.05
        }

    def generate_tmy(
        self,
        weather_data: List[WeatherData],
        method: str = 'sandia'
    ) -> List[WeatherData]:
        """
        Generate TMY data from multiple years of historical weather data

        Args:
            weather_data: List of weather data spanning multiple years
            method: Method to use ('sandia' or 'simple')

        Returns:
            List of weather data representing a typical meteorological year
        """
        if not weather_data:
            logger.error("No weather data provided for TMY generation")
            return []

        df = self._to_dataframe(weather_data)

        if df.empty:
            return []

        # Ensure timestamp is datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])

        # Extract year and month
        df['year'] = df['timestamp'].dt.year
        df['month'] = df['timestamp'].dt.month

        # Check if we have multiple years
        years = df['year'].unique()
        if len(years) < 2:
            logger.warning("TMY generation requires at least 2 years of data")
            return weather_data

        logger.info(f"Generating TMY from {len(years)} years of data ({years.min()}-{years.max()})")

        if method == 'sandia':
            tmy_df = self._generate_tmy_sandia(df)
        else:
            tmy_df = self._generate_tmy_simple(df)

        # Convert back to WeatherData list
        tmy_data = self._from_dataframe(tmy_df)

        logger.info(f"Generated TMY with {len(tmy_data)} data points")

        return tmy_data

    def _generate_tmy_sandia(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate TMY using Sandia method

        This method selects typical months based on cumulative distribution function (CDF)
        of daily values compared to long-term monthly means.
        """
        tmy_months = []

        # Calculate long-term monthly statistics
        monthly_stats = self._calculate_monthly_statistics(df)

        # For each month, select the most typical month from all available years
        for month in range(1, 13):
            month_data = df[df['month'] == month]
            years = month_data['year'].unique()

            if len(years) == 0:
                continue

            best_year = None
            best_score = float('inf')

            # Evaluate each year's month
            for year in years:
                year_month_data = month_data[month_data['year'] == year]

                if len(year_month_data) < 20:  # Require at least 20 days of data
                    continue

                # Calculate deviation score
                score = self._calculate_month_deviation_score(
                    year_month_data,
                    monthly_stats[month]
                )

                if score < best_score:
                    best_score = score
                    best_year = year

            if best_year is not None:
                selected_month = month_data[month_data['year'] == best_year].copy()
                logger.info(f"Selected {best_year}-{month:02d} for TMY (score: {best_score:.4f})")
                tmy_months.append(selected_month)

        if not tmy_months:
            logger.error("Failed to generate TMY - no months selected")
            return pd.DataFrame()

        # Combine all months
        tmy_df = pd.concat(tmy_months, ignore_index=True)

        # Sort by timestamp
        tmy_df = tmy_df.sort_values('timestamp')

        # Normalize to a single year (use most recent year or 2000)
        tmy_df = self._normalize_to_single_year(tmy_df)

        return tmy_df

    def _generate_tmy_simple(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate TMY using simple averaging method

        This method simply calculates the average values for each day of the year.
        """
        # Add day of year
        df['dayofyear'] = df['timestamp'].dt.dayofyear

        # Group by day of year and calculate mean
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        tmy_df = df.groupby('dayofyear')[numeric_columns].mean().reset_index()

        # Create timestamps for a typical year (use 2000)
        base_year = 2000
        tmy_df['timestamp'] = pd.to_datetime(base_year * 1000 + tmy_df['dayofyear'], format='%Y%j')

        # Remove dayofyear column
        tmy_df = tmy_df.drop('dayofyear', axis=1)

        return tmy_df

    def _calculate_monthly_statistics(self, df: pd.DataFrame) -> Dict[int, Dict]:
        """Calculate long-term monthly statistics for all parameters"""
        monthly_stats = {}

        for month in range(1, 13):
            month_data = df[df['month'] == month]

            if len(month_data) == 0:
                continue

            stats = {}

            # Calculate statistics for each weighted parameter
            for param in self.weights.keys():
                if param in month_data.columns:
                    values = month_data[param].dropna()
                    if len(values) > 0:
                        stats[param] = {
                            'mean': values.mean(),
                            'std': values.std(),
                            'min': values.min(),
                            'max': values.max()
                        }

            monthly_stats[month] = stats

        return monthly_stats

    def _calculate_month_deviation_score(
        self,
        month_data: pd.DataFrame,
        reference_stats: Dict
    ) -> float:
        """
        Calculate deviation score for a month compared to reference statistics

        Lower score means more typical month
        """
        total_score = 0.0
        total_weight = 0.0

        for param, weight in self.weights.items():
            if param not in month_data.columns or param not in reference_stats:
                continue

            values = month_data[param].dropna()
            if len(values) == 0:
                continue

            ref = reference_stats[param]

            # Calculate normalized deviation
            mean_diff = abs(values.mean() - ref['mean'])
            std_diff = abs(values.std() - ref['std'])

            # Normalize by reference standard deviation to make dimensionless
            if ref['std'] > 0:
                normalized_deviation = (mean_diff / ref['std']) + (std_diff / ref['std'])
            else:
                normalized_deviation = mean_diff

            total_score += weight * normalized_deviation
            total_weight += weight

        # Return average weighted score
        if total_weight > 0:
            return total_score / total_weight
        else:
            return float('inf')

    def _normalize_to_single_year(self, df: pd.DataFrame, target_year: int = 2000) -> pd.DataFrame:
        """Normalize all timestamps to a single year while preserving month and day"""
        df = df.copy()

        df['timestamp'] = pd.to_datetime(
            df.apply(
                lambda row: f"{target_year}-{row['timestamp'].month:02d}-{row['timestamp'].day:02d}",
                axis=1
            )
        )

        # Update year column
        df['year'] = target_year

        return df

    def analyze_tmy_quality(
        self,
        tmy_data: List[WeatherData],
        historical_data: List[WeatherData]
    ) -> Dict:
        """
        Analyze the quality of generated TMY data compared to historical data

        Returns metrics showing how well the TMY represents the historical data
        """
        tmy_df = self._to_dataframe(tmy_data)
        hist_df = self._to_dataframe(historical_data)

        quality_metrics = {}

        # Compare key parameters
        for param in ['ghi', 'ambient_temp', 'wind_speed', 'humidity']:
            if param not in tmy_df.columns or param not in hist_df.columns:
                continue

            tmy_values = tmy_df[param].dropna()
            hist_values = hist_df[param].dropna()

            if len(tmy_values) == 0 or len(hist_values) == 0:
                continue

            # Calculate comparison metrics
            tmy_mean = tmy_values.mean()
            hist_mean = hist_values.mean()
            mean_diff_pct = abs(tmy_mean - hist_mean) / hist_mean * 100 if hist_mean != 0 else 0

            tmy_std = tmy_values.std()
            hist_std = hist_values.std()
            std_diff_pct = abs(tmy_std - hist_std) / hist_std * 100 if hist_std != 0 else 0

            quality_metrics[param] = {
                'tmy_mean': float(tmy_mean),
                'historical_mean': float(hist_mean),
                'mean_difference_pct': float(mean_diff_pct),
                'tmy_std': float(tmy_std),
                'historical_std': float(hist_std),
                'std_difference_pct': float(std_diff_pct)
            }

        return quality_metrics

    def export_tmy_to_csv(self, tmy_data: List[WeatherData], filepath: str):
        """Export TMY data to CSV in standard TMY format"""
        df = self._to_dataframe(tmy_data)

        # Add standard TMY columns
        df['Date'] = df['timestamp'].dt.strftime('%m/%d/%Y')
        df['Time'] = df['timestamp'].dt.strftime('%H:%M')

        # Reorder columns
        columns = ['Date', 'Time', 'ghi', 'dni', 'dhi', 'ambient_temp', 'wind_speed',
                   'wind_direction', 'humidity', 'pressure']
        export_columns = [col for col in columns if col in df.columns]

        df[export_columns].to_csv(filepath, index=False)
        logger.info(f"Exported TMY data to {filepath}")

    def _to_dataframe(self, weather_data: List[WeatherData]) -> pd.DataFrame:
        """Convert list of WeatherData to pandas DataFrame"""
        if not weather_data:
            return pd.DataFrame()

        data_dicts = [wd.to_dict() for wd in weather_data]
        df = pd.DataFrame(data_dicts)

        # Convert timestamp to datetime if it's a string
        if 'timestamp' in df.columns and df['timestamp'].dtype == 'object':
            df['timestamp'] = pd.to_datetime(df['timestamp'])

        return df

    def _from_dataframe(self, df: pd.DataFrame) -> List[WeatherData]:
        """Convert DataFrame back to list of WeatherData"""
        if df.empty:
            return []

        weather_data_list = []

        for _, row in df.iterrows():
            try:
                # Convert row to dict and filter valid parameters
                row_dict = row.to_dict()

                # Ensure timestamp is datetime
                if isinstance(row_dict.get('timestamp'), str):
                    row_dict['timestamp'] = pd.to_datetime(row_dict['timestamp'])

                # Create WeatherData object
                # Only include parameters that exist in WeatherData
                valid_params = {}
                for key, value in row_dict.items():
                    if pd.notna(value) and key in WeatherData.__annotations__:
                        valid_params[key] = value

                # Ensure required fields
                if 'timestamp' in valid_params and 'latitude' in valid_params and 'longitude' in valid_params:
                    weather_data = WeatherData(**valid_params)
                    weather_data_list.append(weather_data)

            except Exception as e:
                logger.debug(f"Error converting row to WeatherData: {e}")
                continue

        return weather_data_list


__all__ = ['TMYGenerator']
