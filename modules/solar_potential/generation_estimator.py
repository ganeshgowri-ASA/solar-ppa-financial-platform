"""
Generation Estimator Module

Comprehensive PV generation estimation with detailed loss modeling.
Based on energies-18-05876.pdf methodology.
"""

import numpy as np
import pandas as pd
from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class SystemParameters:
    """PV system parameters"""
    dc_capacity_kw: float
    ac_capacity_kw: float
    module_efficiency: float = 0.20  # 20% typical
    inverter_efficiency: float = 0.98  # 98% typical
    module_temp_coefficient: float = -0.004  # -0.4%/°C
    noct: float = 45.0  # Nominal Operating Cell Temperature (°C)
    bifacial_gain: float = 0.0  # 0-30% for bifacial modules


@dataclass
class LossParameters:
    """Loss parameters for generation estimation"""
    # DC losses
    soiling_loss: float = 0.02  # 2% typical
    shading_loss: float = 0.03  # 3% typical (from Session 2 shadow analysis)
    mismatch_loss: float = 0.02  # 2% typical
    dc_wiring_loss: float = 0.02  # 2% typical
    lid_loss: float = 0.02  # 2% light-induced degradation

    # AC losses
    ac_wiring_loss: float = 0.01  # 1% typical
    transformer_loss: float = 0.01  # 1% typical (if applicable)

    # System losses
    availability_loss: float = 0.02  # 2% (98% availability)
    clipping_loss: float = 0.0  # Calculated based on DC/AC ratio

    # Environmental
    snow_loss: float = 0.0  # Location dependent

    def get_combined_dc_losses(self) -> float:
        """Calculate combined DC loss factor (multiplicative)"""
        losses = [
            self.soiling_loss,
            self.shading_loss,
            self.mismatch_loss,
            self.dc_wiring_loss,
            self.lid_loss
        ]
        # Combined: (1 - L1) * (1 - L2) * ...
        combined = 1.0
        for loss in losses:
            combined *= (1 - loss)
        return 1.0 - combined

    def get_combined_ac_losses(self) -> float:
        """Calculate combined AC loss factor"""
        losses = [
            self.ac_wiring_loss,
            self.transformer_loss,
            self.availability_loss
        ]
        combined = 1.0
        for loss in losses:
            combined *= (1 - loss)
        return 1.0 - combined


@dataclass
class GenerationResult:
    """Result of generation estimation"""
    # Annual totals
    annual_dc_energy_kwh: float
    annual_ac_energy_kwh: float
    annual_ghi_kwh_m2: float
    annual_poa_kwh_m2: float

    # Performance metrics
    capacity_factor: float
    performance_ratio: float
    specific_yield_kwh_kwp: float

    # Hourly profiles
    hourly_profile: Optional[pd.DataFrame] = None

    # Monthly breakdown
    monthly_profile: Optional[pd.DataFrame] = None

    # Loss breakdown
    loss_waterfall: Optional[Dict[str, float]] = field(default_factory=dict)

    # Uncertainty ranges
    p90_annual_ac_kwh: Optional[float] = None
    p50_annual_ac_kwh: Optional[float] = None
    p10_annual_ac_kwh: Optional[float] = None


class GenerationEstimator:
    """
    Comprehensive generation estimator with detailed loss modeling.

    Implements methodology from energies-18-05876.pdf:
    - Temperature-dependent module efficiency
    - Load-dependent inverter efficiency
    - Detailed loss modeling (DC, AC, system)
    - Performance ratio calculation
    """

    def __init__(
        self,
        system_params: SystemParameters,
        loss_params: Optional[LossParameters] = None
    ):
        """
        Initialize generation estimator.

        Args:
            system_params: System parameters
            loss_params: Loss parameters (uses defaults if None)
        """
        self.system_params = system_params
        self.loss_params = loss_params or LossParameters()

        # Calculate DC/AC ratio
        self.dc_ac_ratio = system_params.dc_capacity_kw / system_params.ac_capacity_kw

        logger.info(f"Generation estimator initialized: "
                   f"DC={system_params.dc_capacity_kw:.2f} kW, "
                   f"AC={system_params.ac_capacity_kw:.2f} kW, "
                   f"DC/AC ratio={self.dc_ac_ratio:.2f}")

    def calculate_dc_generation(
        self,
        poa_irradiance: np.ndarray,
        cell_temperature: np.ndarray,
        reference_irradiance: float = 1000.0,
        reference_temperature: float = 25.0
    ) -> np.ndarray:
        """
        Calculate DC power generation with temperature derating.

        Args:
            poa_irradiance: Plane-of-array irradiance (W/m²)
            cell_temperature: Cell temperature (°C)
            reference_irradiance: Reference irradiance (W/m² at STC)
            reference_temperature: Reference temperature (°C at STC)

        Returns:
            DC power array (kW)
        """
        # Irradiance factor (linear with irradiance)
        irradiance_factor = poa_irradiance / reference_irradiance

        # Temperature factor
        temp_diff = cell_temperature - reference_temperature
        temp_factor = 1 + self.system_params.module_temp_coefficient * temp_diff

        # DC power at module output
        dc_power = (
            self.system_params.dc_capacity_kw *
            irradiance_factor *
            temp_factor
        )

        # Apply DC losses
        dc_loss_factor = 1 - self.loss_params.get_combined_dc_losses()
        dc_power_after_losses = dc_power * dc_loss_factor

        return np.maximum(dc_power_after_losses, 0)

    def calculate_inverter_efficiency(
        self,
        dc_power: np.ndarray,
        ac_capacity_kw: float,
        model: str = 'weighted'
    ) -> np.ndarray:
        """
        Calculate load-dependent inverter efficiency.

        Args:
            dc_power: DC power input (kW)
            ac_capacity_kw: Inverter AC capacity (kW)
            model: Efficiency model ('constant', 'weighted', or 'detailed')

        Returns:
            Inverter efficiency array (0-1)
        """
        if model == 'constant':
            # Simple constant efficiency
            return np.full_like(dc_power, self.system_params.inverter_efficiency)

        elif model == 'weighted':
            # Weighted efficiency based on European standard
            # Efficiency varies with load
            load_ratio = dc_power / (ac_capacity_kw / 0.98)  # Approximate DC input at rated AC

            # Typical efficiency curve
            # Low load: lower efficiency
            # Mid load (20-80%): peak efficiency
            # High load: slightly lower due to losses
            efficiency = np.zeros_like(dc_power)

            # Below 5% load: 90% efficiency
            mask_low = load_ratio < 0.05
            efficiency[mask_low] = 0.90

            # 5-20% load: ramp up to peak
            mask_ramp = (load_ratio >= 0.05) & (load_ratio < 0.20)
            efficiency[mask_ramp] = 0.90 + (load_ratio[mask_ramp] - 0.05) / 0.15 * 0.08

            # 20-100% load: peak efficiency
            mask_peak = (load_ratio >= 0.20) & (load_ratio <= 1.0)
            efficiency[mask_peak] = self.system_params.inverter_efficiency

            # Above 100%: clipping and reduced efficiency
            mask_clip = load_ratio > 1.0
            efficiency[mask_clip] = self.system_params.inverter_efficiency * 0.98

            return efficiency

        else:
            # Detailed Sandia model would go here
            return np.full_like(dc_power, self.system_params.inverter_efficiency)

    def calculate_ac_generation(
        self,
        dc_power: np.ndarray,
        inverter_efficiency_model: str = 'weighted'
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Calculate AC power generation from DC power.

        Args:
            dc_power: DC power (kW)
            inverter_efficiency_model: Inverter efficiency model

        Returns:
            Tuple of (AC power array (kW), clipping losses (kW))
        """
        # Calculate inverter efficiency
        inverter_eff = self.calculate_inverter_efficiency(
            dc_power=dc_power,
            ac_capacity_kw=self.system_params.ac_capacity_kw,
            model=inverter_efficiency_model
        )

        # AC power before clipping
        ac_power_uncapped = dc_power * inverter_eff

        # Apply inverter clipping
        ac_power = np.minimum(ac_power_uncapped, self.system_params.ac_capacity_kw)

        # Calculate clipping losses
        clipping_losses = ac_power_uncapped - ac_power

        # Apply AC losses
        ac_loss_factor = 1 - self.loss_params.get_combined_ac_losses()
        ac_power_final = ac_power * ac_loss_factor

        return ac_power_final, clipping_losses

    def estimate_generation_from_weather(
        self,
        weather_data: pd.DataFrame,
        surface_tilt: float,
        surface_azimuth: float,
        latitude: float,
        longitude: float,
        timezone: str = 'UTC',
        albedo: float = 0.2
    ) -> GenerationResult:
        """
        Estimate generation from weather data.

        Args:
            weather_data: DataFrame with columns: ghi, dni, dhi, temp_air, wind_speed
            surface_tilt: Panel tilt angle (degrees)
            surface_azimuth: Panel azimuth (degrees)
            latitude: Site latitude
            longitude: Site longitude
            timezone: Timezone string
            albedo: Ground reflectance

        Returns:
            GenerationResult with complete analysis
        """
        try:
            from .pvlib_integration import PVLibIntegration

            # Initialize PVLIB
            pvlib = PVLibIntegration(
                latitude=latitude,
                longitude=longitude,
                altitude=0,
                timezone=timezone
            )

            # Generate 8760 profile
            year = weather_data.index[0].year if isinstance(
                weather_data.index, pd.DatetimeIndex
            ) else 2024

            hourly_profile = pvlib.generate_8760_profile(
                year=year,
                weather_data=weather_data,
                surface_tilt=surface_tilt,
                surface_azimuth=surface_azimuth,
                system_capacity_kw=self.system_params.dc_capacity_kw,
                albedo=albedo
            )

            # Calculate DC generation with our loss model
            dc_power = self.calculate_dc_generation(
                poa_irradiance=hourly_profile['poa_global'].values,
                cell_temperature=hourly_profile['temp_cell'].values
            )

            # Calculate AC generation
            ac_power, clipping = self.calculate_ac_generation(dc_power)

            # Update hourly profile
            hourly_profile['dc_power_kw'] = dc_power
            hourly_profile['ac_power_kw'] = ac_power
            hourly_profile['clipping_loss_kw'] = clipping

            # Calculate annual statistics
            annual_dc_kwh = dc_power.sum()
            annual_ac_kwh = ac_power.sum()
            annual_ghi_kwh_m2 = hourly_profile['ghi'].sum() / 1000
            annual_poa_kwh_m2 = hourly_profile['poa_global'].sum() / 1000

            # Calculate performance metrics
            capacity_factor = (
                annual_ac_kwh /
                (self.system_params.ac_capacity_kw * 8760)
            ) * 100

            # Performance Ratio (PR)
            # PR = Actual energy / Ideal energy
            # Ideal energy = POA irradiance * System capacity * (1/Reference irradiance)
            ideal_energy = (
                annual_poa_kwh_m2 * self.system_params.dc_capacity_kw
            )
            performance_ratio = (annual_ac_kwh / ideal_energy * 100) if ideal_energy > 0 else 0

            # Specific yield
            specific_yield = annual_ac_kwh / self.system_params.dc_capacity_kw

            # Monthly profile
            hourly_profile['month'] = pd.to_datetime(hourly_profile['timestamp']).dt.month
            monthly_profile = hourly_profile.groupby('month').agg({
                'dc_power_kw': 'sum',
                'ac_power_kw': 'sum',
                'ghi': lambda x: x.sum() / 1000,
                'poa_global': lambda x: x.sum() / 1000
            }).reset_index()
            monthly_profile.columns = [
                'month', 'dc_energy_kwh', 'ac_energy_kwh',
                'ghi_kwh_m2', 'poa_kwh_m2'
            ]

            # Loss waterfall
            loss_waterfall = self._calculate_loss_waterfall(
                annual_poa_kwh_m2=annual_poa_kwh_m2,
                annual_dc_kwh=annual_dc_kwh,
                annual_ac_kwh=annual_ac_kwh,
                clipping_losses_kwh=clipping.sum()
            )

            # Uncertainty ranges (simple model: ±10% for P90/P10)
            p50_ac = annual_ac_kwh
            p90_ac = annual_ac_kwh * 0.9
            p10_ac = annual_ac_kwh * 1.1

            return GenerationResult(
                annual_dc_energy_kwh=annual_dc_kwh,
                annual_ac_energy_kwh=annual_ac_kwh,
                annual_ghi_kwh_m2=annual_ghi_kwh_m2,
                annual_poa_kwh_m2=annual_poa_kwh_m2,
                capacity_factor=capacity_factor,
                performance_ratio=performance_ratio,
                specific_yield_kwh_kwp=specific_yield,
                hourly_profile=hourly_profile,
                monthly_profile=monthly_profile,
                loss_waterfall=loss_waterfall,
                p90_annual_ac_kwh=p90_ac,
                p50_annual_ac_kwh=p50_ac,
                p10_annual_ac_kwh=p10_ac
            )

        except ImportError:
            logger.error("PVLIB not available for detailed simulation")
            return self._simple_estimation(weather_data, surface_tilt)

    def _simple_estimation(
        self,
        weather_data: pd.DataFrame,
        surface_tilt: float
    ) -> GenerationResult:
        """Fallback simple estimation without PVLIB"""
        # Simple calculation based on GHI
        annual_ghi_kwh_m2 = weather_data['ghi'].sum() / 1000

        # Estimate POA with tilt factor
        tilt_factor = 1.0 + (surface_tilt / 90) * 0.15  # Rough approximation
        annual_poa_kwh_m2 = annual_ghi_kwh_m2 * tilt_factor

        # Estimate generation
        annual_dc_kwh = (
            annual_poa_kwh_m2 *
            self.system_params.dc_capacity_kw *
            self.system_params.module_efficiency
        )

        # Apply losses
        dc_loss_factor = 1 - self.loss_params.get_combined_dc_losses()
        annual_dc_kwh *= dc_loss_factor

        # AC generation
        annual_ac_kwh = annual_dc_kwh * self.system_params.inverter_efficiency
        ac_loss_factor = 1 - self.loss_params.get_combined_ac_losses()
        annual_ac_kwh *= ac_loss_factor

        # Metrics
        capacity_factor = (
            annual_ac_kwh / (self.system_params.ac_capacity_kw * 8760)
        ) * 100
        performance_ratio = 75.0  # Typical PR
        specific_yield = annual_ac_kwh / self.system_params.dc_capacity_kw

        return GenerationResult(
            annual_dc_energy_kwh=annual_dc_kwh,
            annual_ac_energy_kwh=annual_ac_kwh,
            annual_ghi_kwh_m2=annual_ghi_kwh_m2,
            annual_poa_kwh_m2=annual_poa_kwh_m2,
            capacity_factor=capacity_factor,
            performance_ratio=performance_ratio,
            specific_yield_kwh_kwp=specific_yield
        )

    def _calculate_loss_waterfall(
        self,
        annual_poa_kwh_m2: float,
        annual_dc_kwh: float,
        annual_ac_kwh: float,
        clipping_losses_kwh: float
    ) -> Dict[str, float]:
        """Calculate detailed loss waterfall"""
        # Start with theoretical maximum
        theoretical_max = annual_poa_kwh_m2 * self.system_params.dc_capacity_kw

        losses = {
            'theoretical_max_kwh': theoretical_max,
            'module_efficiency_loss_kwh': theoretical_max * (1 - self.system_params.module_efficiency),
            'temperature_loss_kwh': 0,  # Included in module calculation
            'soiling_loss_kwh': theoretical_max * self.loss_params.soiling_loss,
            'shading_loss_kwh': theoretical_max * self.loss_params.shading_loss,
            'mismatch_loss_kwh': theoretical_max * self.loss_params.mismatch_loss,
            'dc_wiring_loss_kwh': theoretical_max * self.loss_params.dc_wiring_loss,
            'lid_loss_kwh': theoretical_max * self.loss_params.lid_loss,
            'dc_subtotal_kwh': annual_dc_kwh,
            'inverter_loss_kwh': annual_dc_kwh * (1 - self.system_params.inverter_efficiency),
            'clipping_loss_kwh': clipping_losses_kwh,
            'ac_wiring_loss_kwh': annual_dc_kwh * self.loss_params.ac_wiring_loss,
            'transformer_loss_kwh': annual_dc_kwh * self.loss_params.transformer_loss,
            'availability_loss_kwh': annual_dc_kwh * self.loss_params.availability_loss,
            'final_ac_kwh': annual_ac_kwh
        }

        return losses

    def export_8760_profile_csv(
        self,
        hourly_profile: pd.DataFrame,
        output_path: str
    ) -> None:
        """
        Export 8760-hour profile to CSV.

        Args:
            hourly_profile: Hourly generation profile DataFrame
            output_path: Output file path
        """
        # Select key columns for export
        export_columns = [
            'timestamp', 'ghi', 'dni', 'dhi', 'poa_global',
            'temp_air', 'temp_cell', 'wind_speed',
            'dc_power_kw', 'ac_power_kw'
        ]

        export_df = hourly_profile[
            [col for col in export_columns if col in hourly_profile.columns]
        ]

        export_df.to_csv(output_path, index=False)
        logger.info(f"Exported 8760-hour profile to {output_path}")

    def calculate_performance_ratio(
        self,
        actual_energy_kwh: float,
        reference_energy_kwh: float
    ) -> float:
        """
        Calculate Performance Ratio (PR).

        PR = Actual energy / Reference energy * 100%

        Args:
            actual_energy_kwh: Actual AC energy generated
            reference_energy_kwh: Reference energy (ideal)

        Returns:
            Performance ratio (%)
        """
        if reference_energy_kwh > 0:
            pr = (actual_energy_kwh / reference_energy_kwh) * 100
            return round(pr, 2)
        else:
            return 0.0

    def estimate_uncertainty_ranges(
        self,
        annual_ac_kwh: float,
        weather_uncertainty: float = 0.05,
        model_uncertainty: float = 0.03,
        degradation_uncertainty: float = 0.02
    ) -> Dict[str, float]:
        """
        Estimate P90, P50, P10 energy values with uncertainty analysis.

        Args:
            annual_ac_kwh: Expected (P50) annual AC energy
            weather_uncertainty: Weather data uncertainty (±%)
            model_uncertainty: Model uncertainty (±%)
            degradation_uncertainty: Degradation uncertainty (±%)

        Returns:
            Dictionary with P90, P50, P10 values
        """
        # Combined uncertainty (root sum square)
        total_uncertainty = np.sqrt(
            weather_uncertainty**2 +
            model_uncertainty**2 +
            degradation_uncertainty**2
        )

        # P90: 90% probability of exceedance (conservative)
        # Use 1.28 standard deviations (90th percentile)
        p90 = annual_ac_kwh * (1 - 1.28 * total_uncertainty)

        # P50: 50% probability (expected value)
        p50 = annual_ac_kwh

        # P10: 10% probability (optimistic)
        p10 = annual_ac_kwh * (1 + 1.28 * total_uncertainty)

        # P99: 99% probability (very conservative, for financing)
        p99 = annual_ac_kwh * (1 - 2.33 * total_uncertainty)

        return {
            'P99': max(p99, 0),
            'P90': max(p90, 0),
            'P50': p50,
            'P10': p10,
            'uncertainty_pct': total_uncertainty * 100
        }
