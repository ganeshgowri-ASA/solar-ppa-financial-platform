"""
Weather Data Analyzer

Provides advanced analysis and calculations on weather data.
Includes sunshine days, peak sun hours, temperature impacts, and more.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from . import WeatherData, logger


@dataclass
class WeatherStatistics:
    """Statistical summary of weather data"""
    # Solar radiation statistics (W/m²)
    avg_ghi: Optional[float] = None
    max_ghi: Optional[float] = None
    min_ghi: Optional[float] = None
    avg_dni: Optional[float] = None
    avg_dhi: Optional[float] = None

    # Temperature statistics (°C)
    avg_temp: Optional[float] = None
    max_temp: Optional[float] = None
    min_temp: Optional[float] = None
    avg_module_temp: Optional[float] = None

    # Wind statistics (m/s)
    avg_wind_speed: Optional[float] = None
    max_wind_speed: Optional[float] = None

    # Precipitation statistics (mm)
    total_rainfall: Optional[float] = None
    avg_daily_rainfall: Optional[float] = None
    rainy_days: int = 0

    # Other statistics
    avg_humidity: Optional[float] = None
    avg_cloud_cover: Optional[float] = None
    avg_uv_index: Optional[float] = None

    # Sunshine statistics
    sunshine_days: int = 0
    peak_sun_hours: Optional[float] = None
    sunshine_hours_per_year: Optional[float] = None

    # Data quality
    total_days: int = 0
    data_completeness: float = 0.0


class WeatherAnalyzer:
    """Analyze and process weather data"""

    def __init__(self):
        self.ghi_threshold = 200  # W/m² threshold for sunshine day
        self.peak_sun_reference = 1000  # W/m² reference for peak sun hours

    def analyze_data(self, weather_data: List[WeatherData]) -> WeatherStatistics:
        """Perform comprehensive analysis on weather data"""
        if not weather_data:
            return WeatherStatistics()

        df = self._to_dataframe(weather_data)

        stats = WeatherStatistics()

        # Basic counts
        stats.total_days = len(df)

        # Solar radiation statistics
        if 'ghi' in df.columns and df['ghi'].notna().any():
            stats.avg_ghi = df['ghi'].mean()
            stats.max_ghi = df['ghi'].max()
            stats.min_ghi = df['ghi'].min()
            stats.data_completeness = df['ghi'].notna().sum() / len(df)

        if 'dni' in df.columns and df['dni'].notna().any():
            stats.avg_dni = df['dni'].mean()

        if 'dhi' in df.columns and df['dhi'].notna().any():
            stats.avg_dhi = df['dhi'].mean()

        # Temperature statistics
        if 'ambient_temp' in df.columns and df['ambient_temp'].notna().any():
            stats.avg_temp = df['ambient_temp'].mean()
            stats.max_temp = df['ambient_temp'].max()
            stats.min_temp = df['ambient_temp'].min()

        if 'module_temp' in df.columns and df['module_temp'].notna().any():
            stats.avg_module_temp = df['module_temp'].mean()

        # Wind statistics
        if 'wind_speed' in df.columns and df['wind_speed'].notna().any():
            stats.avg_wind_speed = df['wind_speed'].mean()
            stats.max_wind_speed = df['wind_speed'].max()

        # Precipitation statistics
        if 'rainfall' in df.columns and df['rainfall'].notna().any():
            stats.total_rainfall = df['rainfall'].sum()
            stats.avg_daily_rainfall = df['rainfall'].mean()
            stats.rainy_days = (df['rainfall'] > 0).sum()

        # Other statistics
        if 'humidity' in df.columns and df['humidity'].notna().any():
            stats.avg_humidity = df['humidity'].mean()

        if 'cloud_cover' in df.columns and df['cloud_cover'].notna().any():
            stats.avg_cloud_cover = df['cloud_cover'].mean()

        if 'uv_index' in df.columns and df['uv_index'].notna().any():
            stats.avg_uv_index = df['uv_index'].mean()

        # Calculate sunshine statistics
        sunshine_stats = self.calculate_sunshine_statistics(weather_data)
        stats.sunshine_days = sunshine_stats['sunshine_days']
        stats.peak_sun_hours = sunshine_stats['avg_peak_sun_hours']
        stats.sunshine_hours_per_year = sunshine_stats['sunshine_hours_per_year']

        return stats

    def calculate_sunshine_statistics(self, weather_data: List[WeatherData]) -> Dict:
        """Calculate sunshine days and peak sun hours"""
        if not weather_data:
            return {
                'sunshine_days': 0,
                'avg_peak_sun_hours': 0,
                'sunshine_hours_per_year': 0
            }

        df = self._to_dataframe(weather_data)

        # Count sunshine days (days with GHI > threshold)
        sunshine_days = 0
        if 'ghi' in df.columns:
            sunshine_days = (df['ghi'] > self.ghi_threshold).sum()

        # Calculate peak sun hours (PSH)
        # PSH = Total daily irradiation / 1000 W/m²
        peak_sun_hours = []
        if 'ghi' in df.columns:
            for ghi in df['ghi'].dropna():
                psh = ghi / self.peak_sun_reference
                peak_sun_hours.append(psh)

        avg_peak_sun_hours = np.mean(peak_sun_hours) if peak_sun_hours else 0

        # Estimate annual sunshine hours
        # Assume sunshine hours = peak sun hours * 1.2 (rough approximation)
        days_in_data = len(df)
        if days_in_data > 0:
            sunshine_hours_per_year = (sum(peak_sun_hours) / days_in_data) * 365 * 1.2
        else:
            sunshine_hours_per_year = 0

        return {
            'sunshine_days': int(sunshine_days),
            'avg_peak_sun_hours': float(avg_peak_sun_hours),
            'sunshine_hours_per_year': float(sunshine_hours_per_year)
        }

    def calculate_temperature_impact(
        self,
        weather_data: List[WeatherData],
        temp_coefficient: float = -0.004
    ) -> Dict:
        """
        Calculate temperature impact on PV module efficiency

        Args:
            weather_data: List of weather data
            temp_coefficient: Temperature coefficient (%/°C), typically -0.4%/°C

        Returns:
            Dictionary with temperature impact statistics
        """
        df = self._to_dataframe(weather_data)

        if 'module_temp' not in df.columns or df['module_temp'].isna().all():
            return {
                'avg_efficiency_loss': 0,
                'max_efficiency_loss': 0,
                'min_efficiency_loss': 0
            }

        # Standard test condition temperature
        stc_temp = 25  # °C

        # Calculate efficiency loss for each data point
        temp_diff = df['module_temp'] - stc_temp
        efficiency_loss = temp_diff * temp_coefficient * 100  # Convert to percentage

        return {
            'avg_efficiency_loss': float(efficiency_loss.mean()),
            'max_efficiency_loss': float(efficiency_loss.max()),
            'min_efficiency_loss': float(efficiency_loss.min()),
            'avg_module_temp': float(df['module_temp'].mean())
        }

    def calculate_wind_cooling_factor(self, weather_data: List[WeatherData]) -> Dict:
        """Calculate wind cooling impact on module temperature"""
        df = self._to_dataframe(weather_data)

        if 'wind_speed' not in df.columns or df['wind_speed'].isna().all():
            return {'avg_wind_cooling': 0}

        # Estimate temperature reduction due to wind
        # Rough approximation: each m/s of wind reduces temperature by ~1°C
        avg_wind_speed = df['wind_speed'].mean()
        wind_cooling = avg_wind_speed * 1.0  # °C

        return {
            'avg_wind_speed': float(avg_wind_speed),
            'avg_wind_cooling': float(wind_cooling),
            'max_wind_speed': float(df['wind_speed'].max())
        }

    def estimate_soiling_factor(self, weather_data: List[WeatherData]) -> Dict:
        """
        Estimate soiling factor based on rainfall patterns

        More rainfall generally means cleaner panels
        """
        df = self._to_dataframe(weather_data)

        if 'rainfall' not in df.columns or df['rainfall'].isna().all():
            return {
                'estimated_soiling_loss': 2.0,  # Default 2% loss
                'cleaning_frequency': 'monthly'
            }

        # Count days since last rain
        total_days = len(df)
        rainy_days = (df['rainfall'] > 1).sum()  # Days with >1mm rain

        if total_days == 0:
            avg_days_between_rain = 30
        else:
            avg_days_between_rain = total_days / max(rainy_days, 1)

        # Estimate soiling loss based on rainfall frequency
        if avg_days_between_rain < 7:
            soiling_loss = 0.5  # Very frequent rain: minimal soiling
            cleaning_freq = 'quarterly'
        elif avg_days_between_rain < 14:
            soiling_loss = 1.0  # Regular rain: low soiling
            cleaning_freq = 'bi-monthly'
        elif avg_days_between_rain < 30:
            soiling_loss = 2.0  # Moderate rain: moderate soiling
            cleaning_freq = 'monthly'
        else:
            soiling_loss = 3.0  # Rare rain: high soiling
            cleaning_freq = 'bi-weekly'

        return {
            'estimated_soiling_loss': float(soiling_loss),
            'avg_days_between_rain': float(avg_days_between_rain),
            'rainy_days_per_year': int(rainy_days * 365 / total_days) if total_days > 0 else 0,
            'cleaning_frequency': cleaning_freq
        }

    def analyze_seasonal_variation(self, weather_data: List[WeatherData]) -> Dict:
        """Analyze seasonal variations in weather parameters"""
        df = self._to_dataframe(weather_data)

        if df.empty:
            return {}

        # Add season column
        df['month'] = pd.to_datetime(df['timestamp']).dt.month
        df['season'] = df['month'].apply(self._get_season)

        seasonal_stats = {}

        for season in ['Winter', 'Spring', 'Summer', 'Fall']:
            season_data = df[df['season'] == season]

            if len(season_data) == 0:
                continue

            stats = {}

            if 'ghi' in season_data.columns and season_data['ghi'].notna().any():
                stats['avg_ghi'] = float(season_data['ghi'].mean())

            if 'ambient_temp' in season_data.columns and season_data['ambient_temp'].notna().any():
                stats['avg_temp'] = float(season_data['ambient_temp'].mean())

            if 'rainfall' in season_data.columns and season_data['rainfall'].notna().any():
                stats['total_rainfall'] = float(season_data['rainfall'].sum())

            if 'wind_speed' in season_data.columns and season_data['wind_speed'].notna().any():
                stats['avg_wind_speed'] = float(season_data['wind_speed'].mean())

            seasonal_stats[season] = stats

        return seasonal_stats

    def calculate_monthly_averages(self, weather_data: List[WeatherData]) -> pd.DataFrame:
        """Calculate monthly averages for all parameters"""
        df = self._to_dataframe(weather_data)

        if df.empty:
            return pd.DataFrame()

        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)

        # Resample to monthly averages
        monthly_avg = df.resample('M').mean()

        return monthly_avg

    def calculate_annual_averages(self, weather_data: List[WeatherData]) -> pd.DataFrame:
        """Calculate annual averages for all parameters"""
        df = self._to_dataframe(weather_data)

        if df.empty:
            return pd.DataFrame()

        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)

        # Resample to annual averages
        annual_avg = df.resample('Y').mean()

        return annual_avg

    def export_to_csv(self, weather_data: List[WeatherData], filepath: str):
        """Export weather data to CSV"""
        df = self._to_dataframe(weather_data)
        df.to_csv(filepath, index=False)
        logger.info(f"Exported weather data to {filepath}")

    def export_to_excel(self, weather_data: List[WeatherData], filepath: str):
        """Export weather data to Excel with multiple sheets"""
        df = self._to_dataframe(weather_data)

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Raw data
            df.to_excel(writer, sheet_name='Raw Data', index=False)

            # Monthly averages
            monthly_avg = self.calculate_monthly_averages(weather_data)
            if not monthly_avg.empty:
                monthly_avg.to_excel(writer, sheet_name='Monthly Averages')

            # Statistics
            stats = self.analyze_data(weather_data)
            stats_df = pd.DataFrame([vars(stats)])
            stats_df.to_excel(writer, sheet_name='Statistics', index=False)

            # Seasonal variation
            seasonal = self.analyze_seasonal_variation(weather_data)
            if seasonal:
                seasonal_df = pd.DataFrame(seasonal).T
                seasonal_df.to_excel(writer, sheet_name='Seasonal Analysis')

        logger.info(f"Exported weather data to {filepath}")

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

    def _get_season(self, month: int) -> str:
        """Get season from month (Northern Hemisphere)"""
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8]:
            return 'Summer'
        else:
            return 'Fall'

    def generate_summary_report(self, weather_data: List[WeatherData]) -> str:
        """Generate a text summary report of weather data"""
        stats = self.analyze_data(weather_data)
        temp_impact = self.calculate_temperature_impact(weather_data)
        wind_cooling = self.calculate_wind_cooling_factor(weather_data)
        soiling = self.estimate_soiling_factor(weather_data)
        seasonal = self.analyze_seasonal_variation(weather_data)

        report = []
        report.append("=" * 60)
        report.append("WEATHER DATA ANALYSIS REPORT")
        report.append("=" * 60)
        report.append("")

        # General statistics
        report.append("GENERAL STATISTICS")
        report.append("-" * 60)
        report.append(f"Total Days Analyzed: {stats.total_days}")
        report.append(f"Data Completeness: {stats.data_completeness * 100:.1f}%")
        report.append("")

        # Solar radiation
        if stats.avg_ghi:
            report.append("SOLAR RADIATION")
            report.append("-" * 60)
            report.append(f"Average GHI: {stats.avg_ghi:.2f} W/m²")
            report.append(f"Maximum GHI: {stats.max_ghi:.2f} W/m²")
            report.append(f"Minimum GHI: {stats.min_ghi:.2f} W/m²")
            if stats.avg_dni:
                report.append(f"Average DNI: {stats.avg_dni:.2f} W/m²")
            if stats.avg_dhi:
                report.append(f"Average DHI: {stats.avg_dhi:.2f} W/m²")
            report.append("")

        # Sunshine statistics
        report.append("SUNSHINE STATISTICS")
        report.append("-" * 60)
        report.append(f"Sunshine Days per Year: {stats.sunshine_days}")
        if stats.peak_sun_hours:
            report.append(f"Average Peak Sun Hours: {stats.peak_sun_hours:.2f} hours/day")
        if stats.sunshine_hours_per_year:
            report.append(f"Sunshine Hours per Year: {stats.sunshine_hours_per_year:.0f} hours")
        report.append("")

        # Temperature
        if stats.avg_temp:
            report.append("TEMPERATURE")
            report.append("-" * 60)
            report.append(f"Average Ambient: {stats.avg_temp:.1f}°C")
            report.append(f"Maximum: {stats.max_temp:.1f}°C")
            report.append(f"Minimum: {stats.min_temp:.1f}°C")
            if stats.avg_module_temp:
                report.append(f"Average Module: {stats.avg_module_temp:.1f}°C")
            if temp_impact['avg_efficiency_loss']:
                report.append(f"Avg Efficiency Loss (temp): {temp_impact['avg_efficiency_loss']:.2f}%")
            report.append("")

        # Wind
        if stats.avg_wind_speed:
            report.append("WIND")
            report.append("-" * 60)
            report.append(f"Average Wind Speed: {stats.avg_wind_speed:.2f} m/s")
            report.append(f"Maximum Wind Speed: {stats.max_wind_speed:.2f} m/s")
            if wind_cooling['avg_wind_cooling']:
                report.append(f"Cooling Effect: {wind_cooling['avg_wind_cooling']:.2f}°C")
            report.append("")

        # Precipitation
        if stats.total_rainfall:
            report.append("PRECIPITATION")
            report.append("-" * 60)
            report.append(f"Total Rainfall: {stats.total_rainfall:.1f} mm")
            report.append(f"Average Daily: {stats.avg_daily_rainfall:.2f} mm")
            report.append(f"Rainy Days: {stats.rainy_days}")
            report.append(f"Estimated Soiling Loss: {soiling['estimated_soiling_loss']:.1f}%")
            report.append(f"Recommended Cleaning: {soiling['cleaning_frequency']}")
            report.append("")

        # Seasonal variation
        if seasonal:
            report.append("SEASONAL VARIATION")
            report.append("-" * 60)
            for season, data in seasonal.items():
                report.append(f"{season}:")
                if 'avg_ghi' in data:
                    report.append(f"  GHI: {data['avg_ghi']:.2f} W/m²")
                if 'avg_temp' in data:
                    report.append(f"  Temperature: {data['avg_temp']:.1f}°C")
                if 'total_rainfall' in data:
                    report.append(f"  Rainfall: {data['total_rainfall']:.1f} mm")
            report.append("")

        report.append("=" * 60)

        return "\n".join(report)


__all__ = ['WeatherAnalyzer', 'WeatherStatistics']
