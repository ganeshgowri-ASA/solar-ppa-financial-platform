"""
PVLIB Integration Module

Provides solar position, irradiance modeling, and PV system calculations
using the PVLIB library.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple, List
import logging

try:
    import pvlib
    from pvlib import location, pvsystem, modelchain, temperature
    from pvlib.irradiance import get_total_irradiance
    PVLIB_AVAILABLE = True
except ImportError:
    PVLIB_AVAILABLE = False
    logging.warning("pvlib not available. Install with: pip install pvlib")

logger = logging.getLogger(__name__)


class PVLibIntegration:
    """
    Integration with PVLIB for solar calculations.

    Provides methods for:
    - Solar position calculation
    - Irradiance modeling (GHI, DNI, DHI to POA)
    - Temperature modeling
    - DC power generation
    - System performance simulation
    """

    def __init__(
        self,
        latitude: float,
        longitude: float,
        altitude: float = 0.0,
        timezone: str = "UTC"
    ):
        """
        Initialize PVLIB integration.

        Args:
            latitude: Latitude of the location (degrees)
            longitude: Longitude of the location (degrees)
            altitude: Altitude above sea level (meters)
            timezone: Timezone string (e.g., 'Asia/Kolkata', 'UTC')
        """
        if not PVLIB_AVAILABLE:
            raise ImportError("pvlib is required. Install with: pip install pvlib")

        self.latitude = latitude
        self.longitude = longitude
        self.altitude = altitude
        self.timezone = timezone

        # Create location object
        self.location = location.Location(
            latitude=latitude,
            longitude=longitude,
            altitude=altitude,
            tz=timezone
        )

    def get_solar_position(
        self,
        times: pd.DatetimeIndex
    ) -> pd.DataFrame:
        """
        Calculate solar position for given times.

        Args:
            times: DateTime index for calculations

        Returns:
            DataFrame with solar position (azimuth, elevation, zenith)
        """
        solar_position = self.location.get_solar_position(times)
        return solar_position

    def calculate_sunrise_sunset(
        self,
        date: datetime
    ) -> Tuple[datetime, datetime]:
        """
        Calculate sunrise and sunset times for a given date.

        Args:
            date: Date for calculation

        Returns:
            Tuple of (sunrise, sunset) datetime objects
        """
        times = pd.date_range(
            start=date.replace(hour=0, minute=0),
            end=date.replace(hour=23, minute=59),
            freq='1min',
            tz=self.timezone
        )

        solar_position = self.get_solar_position(times)

        # Sunrise: first time when elevation > 0
        sunrise_mask = solar_position['elevation'] > 0
        if sunrise_mask.any():
            sunrise = times[sunrise_mask][0]
            sunset = times[sunrise_mask][-1]
            return sunrise, sunset
        else:
            # No sunrise/sunset (polar regions)
            return None, None

    def calculate_sunshine_hours(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> float:
        """
        Calculate total sunshine hours between two dates.

        Args:
            start_date: Start date
            end_date: End date

        Returns:
            Total sunshine hours
        """
        times = pd.date_range(
            start=start_date,
            end=end_date,
            freq='1H',
            tz=self.timezone
        )

        solar_position = self.get_solar_position(times)

        # Count hours when sun is above horizon
        sunshine_hours = (solar_position['elevation'] > 0).sum()

        return float(sunshine_hours)

    def calculate_poa_irradiance(
        self,
        times: pd.DatetimeIndex,
        ghi: np.ndarray,
        dni: np.ndarray,
        dhi: np.ndarray,
        surface_tilt: float,
        surface_azimuth: float,
        albedo: float = 0.2
    ) -> pd.DataFrame:
        """
        Calculate plane-of-array (POA) irradiance from global horizontal irradiance.

        Args:
            times: DateTime index
            ghi: Global horizontal irradiance (W/m²)
            dni: Direct normal irradiance (W/m²)
            dhi: Diffuse horizontal irradiance (W/m²)
            surface_tilt: Panel tilt angle (degrees, 0=horizontal)
            surface_azimuth: Panel azimuth angle (degrees, 180=south)
            albedo: Ground reflectance (0-1)

        Returns:
            DataFrame with POA components (poa_global, poa_direct, poa_diffuse, poa_sky_diffuse, poa_ground_diffuse)
        """
        solar_position = self.get_solar_position(times)

        poa_irradiance = get_total_irradiance(
            surface_tilt=surface_tilt,
            surface_azimuth=surface_azimuth,
            solar_zenith=solar_position['apparent_zenith'],
            solar_azimuth=solar_position['azimuth'],
            dni=dni,
            ghi=ghi,
            dhi=dhi,
            albedo=albedo,
            model='isotropic'
        )

        return poa_irradiance

    def estimate_cell_temperature(
        self,
        times: pd.DatetimeIndex,
        poa_global: np.ndarray,
        ambient_temperature: np.ndarray,
        wind_speed: np.ndarray,
        model: str = 'sapm'
    ) -> np.ndarray:
        """
        Estimate PV cell temperature.

        Args:
            times: DateTime index
            poa_global: Plane-of-array irradiance (W/m²)
            ambient_temperature: Ambient temperature (°C)
            wind_speed: Wind speed (m/s)
            model: Temperature model ('sapm', 'pvsyst', 'faiman')

        Returns:
            Cell temperature array (°C)
        """
        if model == 'sapm':
            # Sandia Array Performance Model parameters
            # Open rack, glass/glass module
            params = temperature.TEMPERATURE_MODEL_PARAMETERS['sapm']['open_rack_glass_glass']

            cell_temp = temperature.sapm_cell(
                poa_global=poa_global,
                temp_air=ambient_temperature,
                wind_speed=wind_speed,
                a=params['a'],
                b=params['b'],
                deltaT=params['deltaT']
            )
        elif model == 'pvsyst':
            # PVsyst model
            cell_temp = temperature.pvsyst_cell(
                poa_global=poa_global,
                temp_air=ambient_temperature,
                wind_speed=wind_speed
            )
        else:
            # Faiman model (default)
            cell_temp = temperature.faiman(
                poa_global=poa_global,
                temp_air=ambient_temperature,
                wind_speed=wind_speed
            )

        return np.array(cell_temp)

    def calculate_dc_power(
        self,
        poa_global: np.ndarray,
        cell_temperature: np.ndarray,
        module_parameters: Dict,
        strings_per_inverter: int = 1,
        modules_per_string: int = 1
    ) -> np.ndarray:
        """
        Calculate DC power output.

        Args:
            poa_global: Plane-of-array irradiance (W/m²)
            cell_temperature: Cell temperature (°C)
            module_parameters: Module parameters dict
            strings_per_inverter: Number of strings
            modules_per_string: Modules per string

        Returns:
            DC power array (W)
        """
        # Default Sandia module parameters if not provided
        if 'Impo' not in module_parameters:
            # Use a generic module
            module_parameters = {
                'Impo': 8.0,  # Current at maximum power point (A)
                'Vmpo': 40.0,  # Voltage at maximum power point (V)
                'Aisc': 0.0008,  # Temperature coefficient for Isc
                'Aimp': 0.0005,  # Temperature coefficient for Imp
                'Bvoco': -0.15,  # Temperature coefficient for Voc
                'Mbvoc': 0,
                'Bvmpo': -0.15,  # Temperature coefficient for Vmp
                'Mbvmp': 0,
                'N': 1.3,  # Diode ideality factor
                'C0': 1.0,
                'C1': 0.0,
                'C2': 0.0,
                'C3': 0.0,
                'C4': 0.0,
                'C5': 0.0,
                'C6': 0.0,
                'C7': 0.0,
                'A0': 0.94,
                'A1': 0.05,
                'A2': -0.01,
                'A3': 0.001,
                'A4': -0.0001,
                'B0': 1.0,
                'B1': -0.002,
                'B2': 0.0003,
                'B3': -0.00001,
                'B4': 0.000001,
                'B5': -0.0000001,
                'FD': 1.0
            }

        # Use PVWatts model for simplicity
        gamma_pdc = module_parameters.get('gamma_pdc', -0.004)  # Power temp coefficient (%/°C)
        pdc0 = module_parameters.get('pdc0', 320)  # Rated DC power (W)

        # PVWatts DC power calculation
        dc_power = pvlib.pvsystem.pvwatts_dc(
            g_poa_effective=poa_global,
            temp_cell=cell_temperature,
            pdc0=pdc0 * strings_per_inverter * modules_per_string,
            gamma_pdc=gamma_pdc
        )

        return np.array(dc_power)

    def calculate_ac_power(
        self,
        dc_power: np.ndarray,
        inverter_parameters: Dict
    ) -> np.ndarray:
        """
        Calculate AC power output using inverter model.

        Args:
            dc_power: DC power input (W)
            inverter_parameters: Inverter parameters dict

        Returns:
            AC power array (W)
        """
        # Default inverter parameters if not provided
        if 'pdc0' not in inverter_parameters:
            # Generic inverter using PVWatts model
            pac0 = inverter_parameters.get('pac0', dc_power.max() * 0.96)
            eta_inv_nom = inverter_parameters.get('eta_inv_nom', 0.96)

            ac_power = pvlib.inverter.pvwatts(
                pdc=dc_power,
                pdc0=pac0 / eta_inv_nom,
                eta_inv_nom=eta_inv_nom
            )
        else:
            # Sandia inverter model
            ac_power = pvlib.inverter.sandia(
                v_dc=inverter_parameters.get('v_dc', 400),
                p_dc=dc_power,
                inverter=inverter_parameters
            )

        return np.array(ac_power)

    def generate_8760_profile(
        self,
        year: int,
        weather_data: pd.DataFrame,
        surface_tilt: float,
        surface_azimuth: float,
        system_capacity_kw: float,
        module_parameters: Optional[Dict] = None,
        inverter_parameters: Optional[Dict] = None,
        albedo: float = 0.2
    ) -> pd.DataFrame:
        """
        Generate 8760-hour generation profile for a year.

        Args:
            year: Year for simulation
            weather_data: DataFrame with columns: ghi, dni, dhi, temp_air, wind_speed
            surface_tilt: Panel tilt angle (degrees)
            surface_azimuth: Panel azimuth angle (degrees)
            system_capacity_kw: System DC capacity (kW)
            module_parameters: Optional module parameters
            inverter_parameters: Optional inverter parameters
            albedo: Ground reflectance

        Returns:
            DataFrame with hourly generation profile
        """
        # Create hourly time series
        times = pd.date_range(
            start=f'{year}-01-01',
            end=f'{year}-12-31 23:00:00',
            freq='H',
            tz=self.timezone
        )

        # Ensure weather data matches time series
        if len(weather_data) != len(times):
            logger.warning(f"Weather data length {len(weather_data)} != {len(times)}")
            # Interpolate or repeat data as needed
            weather_data = weather_data.iloc[:len(times)]

        # Calculate solar position
        solar_position = self.get_solar_position(times)

        # Calculate POA irradiance
        poa = self.calculate_poa_irradiance(
            times=times,
            ghi=weather_data['ghi'].values,
            dni=weather_data['dni'].values,
            dhi=weather_data['dhi'].values,
            surface_tilt=surface_tilt,
            surface_azimuth=surface_azimuth,
            albedo=albedo
        )

        # Calculate cell temperature
        cell_temp = self.estimate_cell_temperature(
            times=times,
            poa_global=poa['poa_global'].values,
            ambient_temperature=weather_data['temp_air'].values,
            wind_speed=weather_data['wind_speed'].values
        )

        # Set default module parameters
        if module_parameters is None:
            module_parameters = {
                'pdc0': system_capacity_kw * 1000,  # Convert kW to W
                'gamma_pdc': -0.004  # -0.4%/°C
            }

        # Calculate DC power
        dc_power = self.calculate_dc_power(
            poa_global=poa['poa_global'].values,
            cell_temperature=cell_temp,
            module_parameters=module_parameters
        )

        # Set default inverter parameters
        if inverter_parameters is None:
            inverter_parameters = {
                'pac0': system_capacity_kw * 1000 * 0.96,  # 96% of DC capacity
                'eta_inv_nom': 0.96
            }

        # Calculate AC power
        ac_power = self.calculate_ac_power(
            dc_power=dc_power,
            inverter_parameters=inverter_parameters
        )

        # Create output DataFrame
        result = pd.DataFrame({
            'timestamp': times,
            'ghi': weather_data['ghi'].values,
            'dni': weather_data['dni'].values,
            'dhi': weather_data['dhi'].values,
            'poa_global': poa['poa_global'].values,
            'poa_direct': poa['poa_direct'].values,
            'poa_diffuse': poa['poa_diffuse'].values,
            'solar_azimuth': solar_position['azimuth'].values,
            'solar_elevation': solar_position['elevation'].values,
            'temp_air': weather_data['temp_air'].values,
            'temp_cell': cell_temp,
            'wind_speed': weather_data['wind_speed'].values,
            'dc_power_w': dc_power,
            'ac_power_w': ac_power,
            'dc_energy_kwh': dc_power / 1000,  # Hourly energy
            'ac_energy_kwh': ac_power / 1000
        })

        return result

    def calculate_annual_energy(
        self,
        hourly_profile: pd.DataFrame
    ) -> Dict[str, float]:
        """
        Calculate annual energy statistics from hourly profile.

        Args:
            hourly_profile: DataFrame from generate_8760_profile

        Returns:
            Dictionary with annual statistics
        """
        return {
            'annual_dc_energy_kwh': hourly_profile['dc_energy_kwh'].sum(),
            'annual_ac_energy_kwh': hourly_profile['ac_energy_kwh'].sum(),
            'capacity_factor': (
                hourly_profile['ac_energy_kwh'].sum() /
                (hourly_profile['dc_power_w'].max() / 1000 * 8760)
            ) if hourly_profile['dc_power_w'].max() > 0 else 0,
            'peak_dc_power_kw': hourly_profile['dc_power_w'].max() / 1000,
            'peak_ac_power_kw': hourly_profile['ac_power_w'].max() / 1000,
            'avg_dc_power_kw': hourly_profile['dc_power_w'].mean() / 1000,
            'avg_ac_power_kw': hourly_profile['ac_power_w'].mean() / 1000,
            'performance_ratio': (
                hourly_profile['ac_energy_kwh'].sum() /
                (hourly_profile['poa_global'].sum() / 1000 *
                 hourly_profile['dc_power_w'].max() / 1000)
            ) if hourly_profile['poa_global'].sum() > 0 and hourly_profile['dc_power_w'].max() > 0 else 0
        }
