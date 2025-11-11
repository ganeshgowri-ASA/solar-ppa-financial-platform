"""
Sun Path Calculator using pvlib

Calculates solar position (azimuth and elevation) for any location and time.
Provides sun path data for shadow analysis and visualization.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import pvlib
from pvlib import solarposition


class SunPathCalculator:
    """
    Calculate sun position and path for shadow analysis.

    Uses pvlib for accurate solar position calculations based on
    location coordinates and time.
    """

    def __init__(self, latitude: float, longitude: float, altitude: float = 0):
        """
        Initialize sun path calculator.

        Args:
            latitude: Location latitude in degrees
            longitude: Location longitude in degrees
            altitude: Location altitude in meters (default: 0)
        """
        self.latitude = latitude
        self.longitude = longitude
        self.altitude = altitude
        self._cache = {}

    def calculate_sun_position(
        self,
        timestamp: datetime,
        method: str = 'nrel_numpy'
    ) -> Dict[str, float]:
        """
        Calculate sun position for a specific timestamp.

        Args:
            timestamp: DateTime for calculation
            method: Calculation method (default: 'nrel_numpy')

        Returns:
            Dictionary with 'azimuth', 'elevation', 'zenith' in degrees
        """
        # Create cache key
        cache_key = (timestamp, method)
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Calculate solar position
        solar_pos = solarposition.get_solarposition(
            timestamp,
            self.latitude,
            self.longitude,
            altitude=self.altitude,
            method=method
        )

        result = {
            'azimuth': float(solar_pos['azimuth'].iloc[0]),
            'elevation': float(solar_pos['apparent_elevation'].iloc[0]),
            'zenith': float(solar_pos['apparent_zenith'].iloc[0])
        }

        # Cache result
        self._cache[cache_key] = result
        return result

    def calculate_sun_path_daily(
        self,
        date: datetime,
        freq: str = '15min',
        sunrise_offset: int = 0,
        sunset_offset: int = 0
    ) -> pd.DataFrame:
        """
        Calculate sun path for entire day from sunrise to sunset.

        Args:
            date: Date for calculation
            freq: Time frequency (e.g., '15min', '1H')
            sunrise_offset: Minutes before sunrise to start (default: 0)
            sunset_offset: Minutes after sunset to end (default: 0)

        Returns:
            DataFrame with columns: timestamp, azimuth, elevation, zenith
        """
        # Generate time range for the day
        start_time = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(days=1)
        times = pd.date_range(start_time, end_time, freq='1min', inclusive='left')

        # Calculate solar position for all times
        solar_pos = solarposition.get_solarposition(
            times,
            self.latitude,
            self.longitude,
            altitude=self.altitude
        )

        # Filter for daylight hours (elevation > 0)
        daylight = solar_pos[solar_pos['apparent_elevation'] > 0].copy()

        if len(daylight) == 0:
            # No daylight (polar night)
            return pd.DataFrame(columns=['timestamp', 'azimuth', 'elevation', 'zenith'])

        # Apply sunrise/sunset offsets
        sunrise_time = daylight.index[0] - timedelta(minutes=sunrise_offset)
        sunset_time = daylight.index[-1] + timedelta(minutes=sunset_offset)

        # Resample to desired frequency
        times_range = pd.date_range(sunrise_time, sunset_time, freq=freq)

        # Recalculate for final time range
        solar_pos_final = solarposition.get_solarposition(
            times_range,
            self.latitude,
            self.longitude,
            altitude=self.altitude
        )

        # Create result dataframe
        result = pd.DataFrame({
            'timestamp': times_range,
            'azimuth': solar_pos_final['azimuth'].values,
            'elevation': solar_pos_final['apparent_elevation'].values,
            'zenith': solar_pos_final['apparent_zenith'].values
        })

        # Filter out negative elevations
        result = result[result['elevation'] > 0].reset_index(drop=True)

        return result

    def calculate_sun_path_seasonal(
        self,
        year: int,
        months: Optional[List[int]] = None,
        day_of_month: int = 15,
        freq: str = '1H'
    ) -> Dict[str, pd.DataFrame]:
        """
        Calculate sun paths for multiple months (seasonal analysis).

        Args:
            year: Year for calculation
            months: List of months (1-12). If None, uses [3, 6, 9, 12] for quarterly
            day_of_month: Day of month to use (default: 15 for mid-month)
            freq: Time frequency (e.g., '15min', '1H')

        Returns:
            Dictionary mapping month name to sun path DataFrame
        """
        if months is None:
            months = [3, 6, 9, 12]  # Quarterly: Spring, Summer, Fall, Winter

        results = {}
        month_names = {
            1: 'January', 2: 'February', 3: 'March', 4: 'April',
            5: 'May', 6: 'June', 7: 'July', 8: 'August',
            9: 'September', 10: 'October', 11: 'November', 12: 'December'
        }

        for month in months:
            date = datetime(year, month, day_of_month)
            sun_path = self.calculate_sun_path_daily(date, freq=freq)
            results[month_names[month]] = sun_path

        return results

    def calculate_sun_path_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        freq: str = '1H'
    ) -> pd.DataFrame:
        """
        Calculate sun path for a date range.

        Args:
            start_date: Start date and time
            end_date: End date and time
            freq: Time frequency (e.g., '15min', '1H')

        Returns:
            DataFrame with columns: timestamp, azimuth, elevation, zenith
        """
        times = pd.date_range(start_date, end_date, freq=freq)

        solar_pos = solarposition.get_solarposition(
            times,
            self.latitude,
            self.longitude,
            altitude=self.altitude
        )

        result = pd.DataFrame({
            'timestamp': times,
            'azimuth': solar_pos['azimuth'].values,
            'elevation': solar_pos['apparent_elevation'].values,
            'zenith': solar_pos['apparent_zenith'].values
        })

        # Filter for daylight hours
        result = result[result['elevation'] > 0].reset_index(drop=True)

        return result

    def find_sunrise_sunset(self, date: datetime) -> Dict[str, datetime]:
        """
        Find sunrise and sunset times for a specific date.

        Args:
            date: Date for calculation

        Returns:
            Dictionary with 'sunrise' and 'sunset' datetime objects
        """
        # Generate hourly times for the day
        start_time = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(days=1)
        times = pd.date_range(start_time, end_time, freq='1min', inclusive='left')

        # Calculate solar position
        solar_pos = solarposition.get_solarposition(
            times,
            self.latitude,
            self.longitude,
            altitude=self.altitude
        )

        # Find daylight hours
        daylight = solar_pos[solar_pos['apparent_elevation'] > 0]

        if len(daylight) == 0:
            return {'sunrise': None, 'sunset': None}

        return {
            'sunrise': daylight.index[0].to_pydatetime(),
            'sunset': daylight.index[-1].to_pydatetime()
        }

    def find_worst_case_shadow_hours(
        self,
        date_range: Tuple[datetime, datetime],
        top_n: int = 10
    ) -> List[Dict]:
        """
        Identify hours with worst-case shadow conditions (lowest sun elevation).

        Args:
            date_range: Tuple of (start_date, end_date)
            top_n: Number of worst-case hours to return

        Returns:
            List of dictionaries with timestamp and sun position data
        """
        start_date, end_date = date_range
        sun_path = self.calculate_sun_path_date_range(start_date, end_date, freq='1H')

        # Sort by elevation (ascending) to get lowest sun positions
        worst_cases = sun_path.nsmallest(top_n, 'elevation')

        results = []
        for _, row in worst_cases.iterrows():
            results.append({
                'timestamp': row['timestamp'],
                'azimuth': row['azimuth'],
                'elevation': row['elevation'],
                'zenith': row['zenith']
            })

        return results

    def get_sun_angles_for_shadow_calculation(
        self,
        timestamp: datetime
    ) -> Dict[str, float]:
        """
        Get sun angles optimized for shadow calculation.

        Args:
            timestamp: DateTime for calculation

        Returns:
            Dictionary with shadow-relevant angles in radians and degrees
        """
        pos = self.calculate_sun_position(timestamp)

        # Convert to radians for calculations
        azimuth_rad = np.radians(pos['azimuth'])
        elevation_rad = np.radians(pos['elevation'])

        return {
            'azimuth_deg': pos['azimuth'],
            'elevation_deg': pos['elevation'],
            'zenith_deg': pos['zenith'],
            'azimuth_rad': azimuth_rad,
            'elevation_rad': elevation_rad,
            'shadow_azimuth_deg': (pos['azimuth'] + 180) % 360,  # Opposite direction
            'shadow_length_factor': 1 / np.tan(elevation_rad) if elevation_rad > 0 else float('inf')
        }

    def clear_cache(self):
        """Clear the calculation cache."""
        self._cache = {}

    def get_cache_info(self) -> Dict:
        """
        Get information about the cache.

        Returns:
            Dictionary with cache statistics
        """
        return {
            'cached_entries': len(self._cache),
            'memory_estimate_kb': len(self._cache) * 0.5  # Rough estimate
        }
