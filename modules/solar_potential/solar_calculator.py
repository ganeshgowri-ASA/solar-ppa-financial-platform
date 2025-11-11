"""Solar potential calculator using PVLIB."""

import pvlib
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Any, Tuple


class SolarCalculator:
    """Calculate solar potential and energy generation."""

    def __init__(self, latitude: float, longitude: float, altitude: float = 0):
        """Initialize calculator."""
        self.latitude = latitude
        self.longitude = longitude
        self.altitude = altitude
        self.location = pvlib.location.Location(
            latitude, longitude, tz='Asia/Kolkata', altitude=altitude
        )

    def calculate_optimal_tilt(self) -> float:
        """Calculate optimal tilt angle."""
        # Rule of thumb: optimal tilt ≈ latitude
        return abs(self.latitude)

    def calculate_annual_generation(
        self,
        capacity_kw: float,
        tilt: Optional[float] = None,
        azimuth: float = 180,
        pr: float = 80.0
    ) -> Dict[str, Any]:
        """
        Calculate annual energy generation.

        Args:
            capacity_kw: System capacity
            tilt: Panel tilt (default: optimal)
            azimuth: Panel azimuth
            pr: Performance ratio (%)

        Returns:
            Generation results
        """
        if tilt is None:
            tilt = self.calculate_optimal_tilt()

        # Simplified calculation using average irradiance
        avg_ghi_kwh_m2_day = 5.5  # Typical for India
        peak_sun_hours = avg_ghi_kwh_m2_day

        # Annual generation with PR
        annual_generation_kwh = (
            capacity_kw * peak_sun_hours * 365 * (pr / 100)
        )

        # Specific yield
        specific_yield = annual_generation_kwh / capacity_kw

        # CUF
        cuf = (annual_generation_kwh / (capacity_kw * 8760)) * 100

        return {
            'annual_generation_kwh': annual_generation_kwh,
            'specific_yield': specific_yield,
            'cuf': cuf,
            'peak_sun_hours': peak_sun_hours,
            'optimal_tilt': tilt,
            'pr': pr
        }

    def calculate_p50_p90(
        self,
        base_generation: float
    ) -> Tuple[float, float]:
        """Calculate P50 and P90 values."""
        p50 = base_generation
        p90 = base_generation * 0.85  # Typically 85% of P50
        return p50, p90
