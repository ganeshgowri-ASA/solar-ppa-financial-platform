"""Shadow analysis functionality using pvlib and 3D modeling."""

from typing import List, Tuple, Dict, Any, Optional
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import pvlib
from pvlib import solarposition, irradiance
import logging

logger = logging.getLogger(__name__)


class ShadowAnalyzer:
    """
    Shadow analysis for solar installations.

    Implements IEC 61724 shading coefficient calculations and
    performs hourly/seasonal shadow analysis.
    """

    def __init__(
        self,
        latitude: float,
        longitude: float,
        altitude: float = 0.0,
        timezone: str = 'Asia/Kolkata'
    ):
        """
        Initialize shadow analyzer.

        Args:
            latitude: Site latitude
            longitude: Site longitude
            altitude: Site altitude (m)
            timezone: Timezone string
        """
        self.latitude = latitude
        self.longitude = longitude
        self.altitude = altitude
        self.timezone = timezone

    def calculate_sun_position(
        self,
        times: pd.DatetimeIndex
    ) -> pd.DataFrame:
        """
        Calculate sun position for given times.

        Args:
            times: Pandas DatetimeIndex with times

        Returns:
            DataFrame with solar position data
        """
        location = pvlib.location.Location(
            latitude=self.latitude,
            longitude=self.longitude,
            altitude=self.altitude,
            tz=self.timezone
        )

        solar_pos = location.get_solarposition(times)
        return solar_pos

    def calculate_shading_coefficient(
        self,
        obstruction_angles: List[Tuple[float, float]],
        analysis_period_days: int = 365
    ) -> float:
        """
        Calculate shading coefficient per IEC 61724.

        Args:
            obstruction_angles: List of (azimuth, elevation) tuples in degrees
            analysis_period_days: Number of days to analyze

        Returns:
            Shading coefficient (0-1, where 1 = no shading)
        """
        # Generate hourly timestamps for analysis period
        start_time = pd.Timestamp.now(tz=self.timezone).floor('D')
        times = pd.date_range(
            start=start_time,
            periods=analysis_period_days * 24,
            freq='H'
        )

        # Calculate sun positions
        solar_pos = self.calculate_sun_position(times)

        # Filter for when sun is above horizon
        daytime = solar_pos[solar_pos['elevation'] > 0]

        if len(daytime) == 0:
            return 0.0

        # Calculate shading
        total_hours = len(daytime)
        shaded_hours = 0

        for idx, row in daytime.iterrows():
            sun_az = row['azimuth']
            sun_el = row['elevation']

            # Check if sun is blocked by any obstruction
            for obs_az, obs_el in obstruction_angles:
                # Simple check: if sun is in direction of obstacle and below it
                az_diff = abs(sun_az - obs_az)
                if az_diff < 30 and sun_el < obs_el:  # Within 30° azimuth cone
                    shaded_hours += 1
                    break

        # Shading coefficient is fraction of unshaded hours
        shading_coeff = 1 - (shaded_hours / total_hours)

        return shading_coeff

    def analyze_seasonal_shadows(
        self,
        tilt: float = 20.0,
        azimuth: float = 180.0
    ) -> Dict[str, Any]:
        """
        Analyze shadows for different seasons.

        Args:
            tilt: Panel tilt angle (degrees)
            azimuth: Panel azimuth angle (degrees)

        Returns:
            Dictionary with seasonal shadow analysis
        """
        # Define key dates for each season
        now = datetime.now()
        year = now.year

        seasons = {
            'summer': datetime(year, 6, 21, 12, 0),  # Summer solstice
            'winter': datetime(year, 12, 21, 12, 0),  # Winter solstice
            'spring_equinox': datetime(year, 3, 20, 12, 0),
            'fall_equinox': datetime(year, 9, 22, 12, 0),
        }

        results = {}

        for season_name, date in seasons.items():
            # Analyze full day
            times = pd.date_range(
                start=date.replace(hour=0),
                end=date.replace(hour=23),
                freq='H',
                tz=self.timezone
            )

            solar_pos = self.calculate_sun_position(times)

            # Calculate POA irradiance
            dni_extra = pvlib.irradiance.get_extra_radiation(times)

            results[season_name] = {
                'date': date.strftime('%Y-%m-%d'),
                'solar_positions': solar_pos.to_dict('records'),
                'sunrise': self._get_sunrise_sunset(date)[0],
                'sunset': self._get_sunrise_sunset(date)[1],
                'peak_elevation': float(solar_pos['elevation'].max()),
                'daylight_hours': len(solar_pos[solar_pos['elevation'] > 0]),
            }

        return results

    def analyze_hourly_shadows(
        self,
        date: datetime,
        obstructions: Optional[List[Dict[str, Any]]] = None
    ) -> pd.DataFrame:
        """
        Analyze shadows hour by hour for a specific day.

        Args:
            date: Date to analyze
            obstructions: List of obstruction objects with positions and heights

        Returns:
            DataFrame with hourly shadow analysis
        """
        times = pd.date_range(
            start=date.replace(hour=0),
            end=date.replace(hour=23),
            freq='H',
            tz=self.timezone
        )

        solar_pos = self.calculate_sun_position(times)

        results = []

        for idx, row in solar_pos.iterrows():
            hour_data = {
                'timestamp': idx,
                'hour': idx.hour,
                'azimuth': row['azimuth'],
                'elevation': row['elevation'],
                'is_daytime': row['elevation'] > 0,
                'shadow_length_ratio': self._calculate_shadow_length(
                    row['elevation']
                ),
            }

            # Check obstructions
            if obstructions:
                hour_data['is_shaded'] = self._check_obstruction(
                    row['azimuth'],
                    row['elevation'],
                    obstructions
                )
            else:
                hour_data['is_shaded'] = False

            results.append(hour_data)

        return pd.DataFrame(results)

    def _calculate_shadow_length(self, sun_elevation: float) -> float:
        """
        Calculate shadow length ratio.

        Args:
            sun_elevation: Sun elevation angle (degrees)

        Returns:
            Shadow length / object height ratio
        """
        if sun_elevation <= 0:
            return float('inf')

        # Shadow length = height / tan(elevation)
        elevation_rad = np.radians(sun_elevation)
        return 1 / np.tan(elevation_rad)

    def _check_obstruction(
        self,
        sun_azimuth: float,
        sun_elevation: float,
        obstructions: List[Dict[str, Any]]
    ) -> bool:
        """
        Check if sun is obstructed.

        Args:
            sun_azimuth: Sun azimuth (degrees)
            sun_elevation: Sun elevation (degrees)
            obstructions: List of obstruction objects

        Returns:
            True if sun is obstructed
        """
        for obs in obstructions:
            obs_az = obs.get('azimuth', 0)
            obs_el = obs.get('elevation', 0)

            # Check if sun is in direction of obstacle
            az_diff = abs(sun_azimuth - obs_az)
            if az_diff < 30 and sun_elevation < obs_el:
                return True

        return False

    def _get_sunrise_sunset(
        self,
        date: datetime
    ) -> Tuple[datetime, datetime]:
        """
        Get sunrise and sunset times.

        Args:
            date: Date

        Returns:
            Tuple of (sunrise, sunset)
        """
        times = pd.date_range(
            start=date.replace(hour=0),
            end=date.replace(hour=23, minute=59),
            freq='1min',
            tz=self.timezone
        )

        solar_pos = self.calculate_sun_position(times)
        daytime = solar_pos[solar_pos['elevation'] > 0]

        if len(daytime) > 0:
            sunrise = daytime.index[0]
            sunset = daytime.index[-1]
            return (sunrise, sunset)
        else:
            return (date, date)

    def calculate_row_spacing(
        self,
        module_height: float,
        tilt: float,
        gcr: float = 0.4,
        min_elevation: float = 20.0
    ) -> float:
        """
        Calculate optimal row spacing to minimize shading.

        Args:
            module_height: Module height (m)
            tilt: Tilt angle (degrees)
            gcr: Ground coverage ratio
            min_elevation: Minimum sun elevation to avoid shading (degrees)

        Returns:
            Row spacing in meters
        """
        # Calculate shadow length at minimum sun elevation
        shadow_length = module_height * np.sin(np.radians(tilt)) / \
                       np.tan(np.radians(min_elevation))

        # Row spacing based on GCR
        module_pitch = module_height * np.cos(np.radians(tilt))
        spacing_from_gcr = module_pitch / gcr

        # Use maximum of shadow-based and GCR-based spacing
        row_spacing = max(shadow_length, spacing_from_gcr)

        return row_spacing

    def estimate_shading_loss(
        self,
        obstructions: List[Dict[str, Any]],
        analysis_days: int = 365
    ) -> Dict[str, float]:
        """
        Estimate annual shading losses.

        Args:
            obstructions: List of obstruction objects
            analysis_days: Number of days to analyze

        Returns:
            Dictionary with shading loss estimates
        """
        # Sample days throughout the year
        start_date = datetime.now()
        sample_dates = [
            start_date + timedelta(days=i * (365 // analysis_days))
            for i in range(analysis_days)
        ]

        total_daylight_hours = 0
        total_shaded_hours = 0

        for date in sample_dates:
            hourly_analysis = self.analyze_hourly_shadows(date, obstructions)
            daylight = hourly_analysis[hourly_analysis['is_daytime']]
            shaded = daylight[daylight['is_shaded']]

            total_daylight_hours += len(daylight)
            total_shaded_hours += len(shaded)

        shading_loss_percent = (
            total_shaded_hours / total_daylight_hours * 100
            if total_daylight_hours > 0 else 0
        )

        return {
            'total_daylight_hours': total_daylight_hours,
            'total_shaded_hours': total_shaded_hours,
            'shading_loss_percent': shading_loss_percent,
            'shading_coefficient': 1 - (shading_loss_percent / 100),
        }

    def get_sun_path_data(
        self,
        year: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Get sun path data for visualization.

        Args:
            year: Year (default: current year)

        Returns:
            DataFrame with sun path data
        """
        if year is None:
            year = datetime.now().year

        # Generate timestamps for key dates
        dates = [
            datetime(year, 6, 21),  # Summer solstice
            datetime(year, 12, 21), # Winter solstice
            datetime(year, 3, 20),  # Spring equinox
            datetime(year, 9, 22),  # Fall equinox
        ]

        all_data = []

        for date in dates:
            times = pd.date_range(
                start=date.replace(hour=0),
                end=date.replace(hour=23),
                freq='30min',
                tz=self.timezone
            )

            solar_pos = self.calculate_sun_position(times)
            solar_pos['date'] = date.strftime('%Y-%m-%d')
            solar_pos['season'] = self._get_season(date)

            all_data.append(solar_pos)

        return pd.concat(all_data)

    def _get_season(self, date: datetime) -> str:
        """Get season for date."""
        month = date.month
        if month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8]:
            return 'Summer'
        elif month in [9, 10, 11]:
            return 'Fall'
        else:
            return 'Winter'
