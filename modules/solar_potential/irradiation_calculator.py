"""
Irradiation Calculator Module

Calculates solar irradiation metrics including:
- Annual solar irradiation (kWh/m²/year)
- Peak sun hours (PSH)
- Monthly irradiation profiles
- Irradiance transposition (GHI to POA)
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class IrradiationCalculator:
    """
    Calculator for solar irradiation metrics.

    Provides methods to calculate:
    - Annual and monthly irradiation
    - Peak sun hours
    - Irradiance components (direct, diffuse, reflected)
    - Temperature-adjusted irradiation
    """

    # Standard Test Conditions (STC)
    STC_IRRADIANCE = 1000  # W/m²
    STC_TEMPERATURE = 25  # °C

    def __init__(
        self,
        latitude: float,
        longitude: float,
        altitude: float = 0.0
    ):
        """
        Initialize irradiation calculator.

        Args:
            latitude: Latitude (degrees)
            longitude: Longitude (degrees)
            altitude: Altitude above sea level (meters)
        """
        self.latitude = latitude
        self.longitude = longitude
        self.altitude = altitude

    def calculate_annual_irradiation(
        self,
        hourly_ghi: np.ndarray
    ) -> float:
        """
        Calculate annual solar irradiation from hourly GHI data.

        Args:
            hourly_ghi: Hourly global horizontal irradiance (W/m²)

        Returns:
            Annual irradiation (kWh/m²/year)
        """
        # Convert W/m² to kWh/m²/year
        # Sum hourly irradiance and divide by 1000 to convert Wh to kWh
        annual_irradiation = np.sum(hourly_ghi) / 1000.0

        return annual_irradiation

    def calculate_monthly_irradiation(
        self,
        hourly_data: pd.DataFrame,
        irradiance_column: str = 'ghi'
    ) -> pd.DataFrame:
        """
        Calculate monthly irradiation profile.

        Args:
            hourly_data: DataFrame with datetime index and irradiance data
            irradiance_column: Column name for irradiance values

        Returns:
            DataFrame with monthly irradiation (kWh/m²/month)
        """
        if not isinstance(hourly_data.index, pd.DatetimeIndex):
            raise ValueError("DataFrame must have DatetimeIndex")

        # Group by month and sum
        monthly = hourly_data.groupby(hourly_data.index.month)[irradiance_column].sum() / 1000.0

        # Create result DataFrame
        result = pd.DataFrame({
            'month': range(1, 13),
            'month_name': [
                'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
            ],
            'irradiation_kwh_m2': [monthly.get(i, 0) for i in range(1, 13)]
        })

        return result

    def calculate_peak_sun_hours(
        self,
        annual_irradiation_kwh_m2: float
    ) -> float:
        """
        Calculate average daily Peak Sun Hours (PSH).

        PSH is the equivalent number of hours per day when solar irradiance
        averages 1000 W/m² (1 kW/m²).

        Args:
            annual_irradiation_kwh_m2: Annual irradiation (kWh/m²/year)

        Returns:
            Average daily peak sun hours (hours/day)
        """
        # PSH = Annual irradiation / 365 days
        psh = annual_irradiation_kwh_m2 / 365.0

        return round(psh, 2)

    def calculate_psh_by_month(
        self,
        monthly_irradiation: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Calculate Peak Sun Hours for each month.

        Args:
            monthly_irradiation: DataFrame with monthly irradiation data

        Returns:
            DataFrame with PSH per month
        """
        days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

        monthly_irradiation['psh'] = [
            monthly_irradiation.iloc[i]['irradiation_kwh_m2'] / days_in_month[i]
            for i in range(12)
        ]

        return monthly_irradiation

    def estimate_sunshine_days(
        self,
        hourly_ghi: np.ndarray,
        threshold_kwh_m2: float = 3.0
    ) -> int:
        """
        Estimate number of sunshine days per year.

        A sunshine day is defined as a day with daily irradiation
        exceeding the threshold.

        Args:
            hourly_ghi: Hourly GHI values (W/m²)
            threshold_kwh_m2: Minimum daily irradiation for a sunshine day (kWh/m²/day)

        Returns:
            Number of sunshine days
        """
        # Reshape to days (assuming 8760 hours = 365 days * 24 hours)
        if len(hourly_ghi) != 8760:
            # Handle non-standard length
            num_days = len(hourly_ghi) // 24
            hourly_ghi = hourly_ghi[:num_days * 24]

        daily_irradiation = hourly_ghi.reshape(-1, 24).sum(axis=1) / 1000.0

        sunshine_days = np.sum(daily_irradiation >= threshold_kwh_m2)

        return int(sunshine_days)

    def calculate_poa_from_ghi(
        self,
        ghi: np.ndarray,
        surface_tilt: float,
        surface_azimuth: float,
        solar_zenith: np.ndarray,
        solar_azimuth: np.ndarray,
        dni: Optional[np.ndarray] = None,
        dhi: Optional[np.ndarray] = None,
        albedo: float = 0.2,
        model: str = 'isotropic'
    ) -> Dict[str, np.ndarray]:
        """
        Calculate plane-of-array (POA) irradiance from GHI.

        Args:
            ghi: Global horizontal irradiance (W/m²)
            surface_tilt: Panel tilt angle (degrees, 0=horizontal)
            surface_azimuth: Panel azimuth (degrees, 180=south)
            solar_zenith: Solar zenith angle (degrees)
            solar_azimuth: Solar azimuth angle (degrees)
            dni: Direct normal irradiance (W/m²), estimated if None
            dhi: Diffuse horizontal irradiance (W/m²), estimated if None
            albedo: Ground reflectance (0-1)
            model: Diffuse irradiance model ('isotropic', 'hay-davies', 'perez')

        Returns:
            Dictionary with POA components
        """
        # Estimate DNI and DHI if not provided
        if dni is None or dhi is None:
            dni, dhi = self.decompose_ghi(ghi, solar_zenith)

        # Calculate angle of incidence
        aoi = self.calculate_aoi(
            surface_tilt=surface_tilt,
            surface_azimuth=surface_azimuth,
            solar_zenith=solar_zenith,
            solar_azimuth=solar_azimuth
        )

        # Calculate direct component
        poa_direct = dni * np.cos(np.radians(aoi))
        poa_direct = np.maximum(poa_direct, 0)

        # Calculate diffuse component (isotropic sky model)
        if model == 'isotropic':
            poa_sky_diffuse = dhi * (1 + np.cos(np.radians(surface_tilt))) / 2
        else:
            # For other models, use isotropic as default
            logger.warning(f"Model {model} not implemented, using isotropic")
            poa_sky_diffuse = dhi * (1 + np.cos(np.radians(surface_tilt))) / 2

        # Calculate ground-reflected component
        poa_ground_diffuse = ghi * albedo * (1 - np.cos(np.radians(surface_tilt))) / 2

        # Total POA irradiance
        poa_global = poa_direct + poa_sky_diffuse + poa_ground_diffuse

        return {
            'poa_global': poa_global,
            'poa_direct': poa_direct,
            'poa_sky_diffuse': poa_sky_diffuse,
            'poa_ground_diffuse': poa_ground_diffuse,
            'aoi': aoi
        }

    @staticmethod
    def decompose_ghi(
        ghi: np.ndarray,
        solar_zenith: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Decompose GHI into DNI and DHI using empirical model.

        Uses the DISC model (Direct Insolation Simulation Code).

        Args:
            ghi: Global horizontal irradiance (W/m²)
            solar_zenith: Solar zenith angle (degrees)

        Returns:
            Tuple of (dni, dhi) arrays
        """
        # Extraterrestrial radiation
        solar_constant = 1367  # W/m²

        # Calculate clearness index
        cos_zenith = np.cos(np.radians(solar_zenith))
        cos_zenith = np.maximum(cos_zenith, 0.01)  # Avoid division by zero

        extraterrestrial = solar_constant * cos_zenith

        kt = np.where(extraterrestrial > 0, ghi / extraterrestrial, 0)
        kt = np.clip(kt, 0, 1)

        # DISC model coefficients
        a = 0.512 - 1.56 * kt + 2.286 * kt**2 - 2.222 * kt**3
        b = 0.37 + 0.962 * kt
        c = -0.28 + 0.932 * kt - 2.048 * kt**2

        # Calculate DNI
        dni = np.where(
            kt > 0.6,
            ghi * (a + b * np.exp(c * solar_zenith)),
            0
        )
        dni = np.maximum(dni, 0)

        # Calculate DHI
        dhi = ghi - dni * cos_zenith
        dhi = np.maximum(dhi, 0)

        return dni, dhi

    @staticmethod
    def calculate_aoi(
        surface_tilt: float,
        surface_azimuth: float,
        solar_zenith: np.ndarray,
        solar_azimuth: np.ndarray
    ) -> np.ndarray:
        """
        Calculate angle of incidence (AOI) between sun and panel.

        Args:
            surface_tilt: Panel tilt angle (degrees, 0=horizontal)
            surface_azimuth: Panel azimuth (degrees, 180=south)
            solar_zenith: Solar zenith angle (degrees)
            solar_azimuth: Solar azimuth angle (degrees)

        Returns:
            Angle of incidence (degrees)
        """
        # Convert to radians
        surface_tilt_rad = np.radians(surface_tilt)
        surface_azimuth_rad = np.radians(surface_azimuth)
        solar_zenith_rad = np.radians(solar_zenith)
        solar_azimuth_rad = np.radians(solar_azimuth)

        # Calculate AOI
        cos_aoi = (
            np.cos(solar_zenith_rad) * np.cos(surface_tilt_rad) +
            np.sin(solar_zenith_rad) * np.sin(surface_tilt_rad) *
            np.cos(solar_azimuth_rad - surface_azimuth_rad)
        )

        # Clip to valid range [-1, 1]
        cos_aoi = np.clip(cos_aoi, -1, 1)

        aoi = np.degrees(np.arccos(cos_aoi))

        return aoi

    def calculate_effective_irradiance(
        self,
        poa_global: np.ndarray,
        aoi: np.ndarray,
        soiling_loss: float = 0.02,
        spectral_loss: float = 0.01,
        iam_loss: float = 0.05
    ) -> np.ndarray:
        """
        Calculate effective irradiance accounting for various losses.

        Args:
            poa_global: Plane-of-array global irradiance (W/m²)
            aoi: Angle of incidence (degrees)
            soiling_loss: Soiling loss factor (0-1)
            spectral_loss: Spectral mismatch loss (0-1)
            iam_loss: Incidence angle modifier loss (0-1)

        Returns:
            Effective irradiance (W/m²)
        """
        # Apply losses
        effective = poa_global * (1 - soiling_loss) * (1 - spectral_loss)

        # Apply incidence angle modifier (simple model)
        # IAM increases with AOI
        iam = 1 - iam_loss * (aoi / 90)**2
        iam = np.clip(iam, 0, 1)

        effective = effective * iam

        return effective

    def calculate_irradiation_statistics(
        self,
        hourly_irradiance: np.ndarray
    ) -> Dict[str, float]:
        """
        Calculate comprehensive irradiation statistics.

        Args:
            hourly_irradiance: Hourly irradiance values (W/m²)

        Returns:
            Dictionary with statistics
        """
        # Convert to daily values
        num_days = len(hourly_irradiance) // 24
        daily_irradiation = (
            hourly_irradiance[:num_days * 24].reshape(-1, 24).sum(axis=1) / 1000.0
        )

        annual_irradiation = daily_irradiation.sum()

        return {
            'annual_irradiation_kwh_m2': annual_irradiation,
            'mean_daily_irradiation_kwh_m2': daily_irradiation.mean(),
            'median_daily_irradiation_kwh_m2': np.median(daily_irradiation),
            'std_daily_irradiation_kwh_m2': daily_irradiation.std(),
            'min_daily_irradiation_kwh_m2': daily_irradiation.min(),
            'max_daily_irradiation_kwh_m2': daily_irradiation.max(),
            'peak_sun_hours': annual_irradiation / 365.0,
            'sunshine_days': int(np.sum(daily_irradiation >= 3.0)),
            'p90_annual_irradiation_kwh_m2': annual_irradiation * 0.9,  # Conservative estimate
            'p50_annual_irradiation_kwh_m2': annual_irradiation,  # Expected value
            'p10_annual_irradiation_kwh_m2': annual_irradiation * 1.1   # Optimistic estimate
        }

    def calculate_tilt_factor(
        self,
        surface_tilt: float,
        latitude: float
    ) -> float:
        """
        Calculate irradiation gain factor for tilted surface vs. horizontal.

        Uses empirical formula for annual optimization.

        Args:
            surface_tilt: Panel tilt angle (degrees)
            latitude: Site latitude (degrees)

        Returns:
            Tilt factor (>1 means gain, <1 means loss)
        """
        # Optimal tilt is approximately equal to latitude
        optimal_tilt = abs(latitude)

        # Calculate factor based on deviation from optimal
        deviation = abs(surface_tilt - optimal_tilt)

        # Empirical formula: factor decreases with deviation
        # Maximum gain at optimal tilt is ~15% over horizontal
        if deviation <= 15:
            factor = 1.15 - 0.005 * deviation
        else:
            factor = 1.075 - 0.01 * (deviation - 15)

        factor = max(factor, 0.85)  # Minimum 85% of horizontal

        return factor

    def estimate_bifacial_gain(
        self,
        poa_global_front: np.ndarray,
        albedo: float,
        bifaciality: float = 0.7,
        height_meters: float = 1.0
    ) -> np.ndarray:
        """
        Estimate additional irradiance from bifacial modules.

        Args:
            poa_global_front: Front-side POA irradiance (W/m²)
            albedo: Ground reflectance (0-1)
            bifaciality: Bifacial factor (0-1)
            height_meters: Module height above ground (meters)

        Returns:
            Rear-side irradiance contribution (W/m²)
        """
        # Simple model: rear irradiance depends on albedo and height
        # Higher mounting increases rear irradiance
        height_factor = min(height_meters / 2.0, 1.0)

        rear_irradiance = poa_global_front * albedo * bifaciality * height_factor

        return rear_irradiance
