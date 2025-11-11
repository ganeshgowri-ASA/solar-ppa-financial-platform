"""Sun path calculation utilities."""

from typing import Tuple
import numpy as np
import pandas as pd
from datetime import datetime
import pvlib


class SunPathCalculator:
    """Calculate sun path for visualization."""

    def __init__(self, latitude: float, longitude: float, timezone: str = 'Asia/Kolkata'):
        """Initialize calculator."""
        self.latitude = latitude
        self.longitude = longitude
        self.timezone = timezone
        self.location = pvlib.location.Location(latitude, longitude, tz=timezone)

    def get_analemma(self, hour: int = 12) -> pd.DataFrame:
        """
        Get analemma (sun position throughout year at same time).

        Args:
            hour: Hour of day

        Returns:
            DataFrame with sun positions
        """
        year = datetime.now().year
        times = pd.date_range(
            start=f'{year}-01-01 {hour}:00',
            end=f'{year}-12-31 {hour}:00',
            freq='D',
            tz=self.timezone
        )
        return self.location.get_solarposition(times)

    def get_hourly_path(self, date: datetime) -> pd.DataFrame:
        """Get hourly sun path for specific date."""
        times = pd.date_range(
            start=date.replace(hour=0),
            end=date.replace(hour=23),
            freq='H',
            tz=self.timezone
        )
        return self.location.get_solarposition(times)
