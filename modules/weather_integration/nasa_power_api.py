"""
NASA POWER API Integration

Provides solar radiation and meteorological data from NASA's POWER (Prediction Of Worldwide Energy Resources) project.
Excellent for long-term historical data (40+ years) and climatology.
No API key required.
API Documentation: https://power.larc.nasa.gov/docs/
"""

import requests
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from . import WeatherAPIBase, WeatherData, logger


class NASAPowerAPI(WeatherAPIBase):
    """NASA POWER API integration (no API key required)"""

    BASE_URL = "https://power.larc.nasa.gov/api/temporal"

    # Parameter codes for NASA POWER API
    SOLAR_PARAMS = [
        'ALLSKY_SFC_SW_DWN',  # All Sky Surface Shortwave Downward Irradiance (kWh/m²/day)
        'ALLSKY_SFC_SW_DNI',  # All Sky Surface Shortwave Direct Normal Irradiance
        'ALLSKY_SFC_SW_DIFF',  # All Sky Surface Shortwave Diffuse Irradiance
        'CLRSKY_SFC_SW_DWN',  # Clear Sky Surface Shortwave Downward Irradiance
    ]

    METEO_PARAMS = [
        'T2M',  # Temperature at 2 Meters (°C)
        'T2M_MAX',  # Maximum Temperature at 2 Meters
        'T2M_MIN',  # Minimum Temperature at 2 Meters
        'WS10M',  # Wind Speed at 10 Meters (m/s)
        'WD10M',  # Wind Direction at 10 Meters (degrees)
        'RH2M',  # Relative Humidity at 2 Meters (%)
        'PRECTOTCORR',  # Precipitation Corrected (mm/day)
        'PS',  # Surface Pressure (kPa)
        'ALLSKY_SFC_UV_INDEX',  # All Sky Surface UV Index
        'CLOUD_AMT',  # Cloud Amount (%)
    ]

    def __init__(self, cache_dir: str = "data/weather_cache"):
        super().__init__(api_key=None, cache_dir=cache_dir)
        self.rate_limit_delay = 1.0  # Be respectful with free API

    def get_current_weather(self, latitude: float, longitude: float) -> Optional[WeatherData]:
        """
        Get current weather data
        Note: NASA POWER doesn't provide real-time data, returns most recent available
        """
        # Get the last 7 days and return the most recent
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)

        historical_data = self.get_historical_weather(latitude, longitude, start_date, end_date)

        if historical_data:
            return historical_data[-1]  # Return most recent

        return None

    def get_historical_weather(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime
    ) -> List[WeatherData]:
        """
        Get historical weather data
        NASA POWER provides data from 1981 onwards
        """
        cache_key = self._get_cache_key(
            "nasa_power", "historical", latitude, longitude,
            start_date.date(), end_date.date()
        )

        # Check cache (historical data cached for 7 days)
        cached_data = self._read_cache(cache_key, max_age_hours=168)
        if cached_data:
            logger.info("Using cached NASA POWER data")
            return [WeatherData.from_dict(d) for d in cached_data]

        self._respect_rate_limit()

        try:
            # Combine solar and meteorological parameters
            parameters = ','.join(self.SOLAR_PARAMS + self.METEO_PARAMS)

            url = f"{self.BASE_URL}/daily/point"
            params = {
                'parameters': parameters,
                'community': 'RE',  # Renewable Energy community
                'longitude': longitude,
                'latitude': latitude,
                'start': start_date.strftime('%Y%m%d'),
                'end': end_date.strftime('%Y%m%d'),
                'format': 'JSON'
            }

            logger.info(f"Fetching NASA POWER data for {start_date.date()} to {end_date.date()}")

            response = requests.get(url, params=params, timeout=60)
            response.raise_for_status()
            data = response.json()

            weather_data_list = self._parse_daily_data(data, latitude, longitude)

            # Cache the results
            if weather_data_list:
                self._write_cache(cache_key, [w.to_dict() for w in weather_data_list])

            logger.info(f"Retrieved {len(weather_data_list)} records from NASA POWER")

            return weather_data_list

        except Exception as e:
            logger.error(f"NASA POWER API error: {e}")
            return []

    def get_forecast(self, latitude: float, longitude: float, days: int = 7) -> List[WeatherData]:
        """
        Get weather forecast
        Note: NASA POWER doesn't provide forecasts, only historical data
        """
        logger.warning("NASA POWER API does not provide weather forecasts")
        return []

    def get_climatology(
        self,
        latitude: float,
        longitude: float,
        start_year: int = 1991,
        end_year: int = 2020
    ) -> Dict[int, List[WeatherData]]:
        """
        Get climatology data (multi-year monthly averages)
        Useful for Typical Meteorological Year (TMY) generation
        """
        cache_key = self._get_cache_key(
            "nasa_power", "climatology", latitude, longitude,
            start_year, end_year
        )

        # Check cache (climatology cached for 30 days)
        cached_data = self._read_cache(cache_key, max_age_hours=720)
        if cached_data:
            logger.info("Using cached NASA POWER climatology data")
            result = {}
            for year_str, data_list in cached_data.items():
                result[int(year_str)] = [WeatherData.from_dict(d) for d in data_list]
            return result

        self._respect_rate_limit()

        try:
            parameters = ','.join(self.SOLAR_PARAMS + self.METEO_PARAMS)

            url = f"{self.BASE_URL}/climatology/point"
            params = {
                'parameters': parameters,
                'community': 'RE',
                'longitude': longitude,
                'latitude': latitude,
                'format': 'JSON'
            }

            logger.info(f"Fetching NASA POWER climatology data")

            response = requests.get(url, params=params, timeout=60)
            response.raise_for_status()
            data = response.json()

            climatology_data = self._parse_climatology_data(data, latitude, longitude)

            # Cache the results
            if climatology_data:
                cache_data = {}
                for year, data_list in climatology_data.items():
                    cache_data[str(year)] = [w.to_dict() for w in data_list]
                self._write_cache(cache_key, cache_data)

            return climatology_data

        except Exception as e:
            logger.error(f"NASA POWER climatology API error: {e}")
            return {}

    def get_monthly_averages(
        self,
        latitude: float,
        longitude: float,
        start_year: int,
        end_year: int
    ) -> List[WeatherData]:
        """
        Get monthly average data for multiple years
        """
        cache_key = self._get_cache_key(
            "nasa_power", "monthly", latitude, longitude,
            start_year, end_year
        )

        # Check cache
        cached_data = self._read_cache(cache_key, max_age_hours=168)
        if cached_data:
            logger.info("Using cached NASA POWER monthly data")
            return [WeatherData.from_dict(d) for d in cached_data]

        self._respect_rate_limit()

        try:
            parameters = ','.join(self.SOLAR_PARAMS + self.METEO_PARAMS)

            url = f"{self.BASE_URL}/monthly/point"
            params = {
                'parameters': parameters,
                'community': 'RE',
                'longitude': longitude,
                'latitude': latitude,
                'start': f"{start_year}01",
                'end': f"{end_year}12",
                'format': 'JSON'
            }

            logger.info(f"Fetching NASA POWER monthly data for {start_year}-{end_year}")

            response = requests.get(url, params=params, timeout=60)
            response.raise_for_status()
            data = response.json()

            weather_data_list = self._parse_monthly_data(data, latitude, longitude)

            # Cache the results
            if weather_data_list:
                self._write_cache(cache_key, [w.to_dict() for w in weather_data_list])

            return weather_data_list

        except Exception as e:
            logger.error(f"NASA POWER monthly API error: {e}")
            return []

    def _parse_daily_data(self, data: Dict, latitude: float, longitude: float) -> List[WeatherData]:
        """Parse daily weather data from NASA POWER"""
        weather_data_list = []

        try:
            if 'properties' not in data or 'parameter' not in data['properties']:
                return weather_data_list

            parameters = data['properties']['parameter']

            # Get all dates from one parameter
            dates = None
            for param_name, param_data in parameters.items():
                if isinstance(param_data, dict):
                    dates = list(param_data.keys())
                    break

            if not dates:
                return weather_data_list

            for date_str in dates:
                try:
                    # Parse date (format: YYYYMMDD or YYYYMM)
                    if len(date_str) == 8:
                        timestamp = datetime.strptime(date_str, '%Y%m%d')
                    elif len(date_str) == 6:
                        timestamp = datetime.strptime(date_str, '%Y%m')
                    else:
                        continue

                    # Extract parameters
                    ghi_kwh = parameters.get('ALLSKY_SFC_SW_DWN', {}).get(date_str)
                    dni_kwh = parameters.get('ALLSKY_SFC_SW_DNI', {}).get(date_str)
                    dhi_kwh = parameters.get('ALLSKY_SFC_SW_DIFF', {}).get(date_str)

                    # Convert kWh/m²/day to W/m² (average over 24 hours)
                    ghi = (ghi_kwh * 1000 / 24) if ghi_kwh is not None and ghi_kwh >= 0 else None
                    dni = (dni_kwh * 1000 / 24) if dni_kwh is not None and dni_kwh >= 0 else None
                    dhi = (dhi_kwh * 1000 / 24) if dhi_kwh is not None and dhi_kwh >= 0 else None

                    # Temperature
                    temp = parameters.get('T2M', {}).get(date_str)
                    temp = temp if temp is not None and temp >= -100 else None

                    # Wind
                    wind_speed = parameters.get('WS10M', {}).get(date_str)
                    wind_speed = wind_speed if wind_speed is not None and wind_speed >= 0 else None

                    wind_direction = parameters.get('WD10M', {}).get(date_str)
                    wind_direction = wind_direction if wind_direction is not None and wind_direction >= 0 else None

                    # Other parameters
                    humidity = parameters.get('RH2M', {}).get(date_str)
                    humidity = humidity if humidity is not None and 0 <= humidity <= 100 else None

                    rainfall = parameters.get('PRECTOTCORR', {}).get(date_str)
                    rainfall = rainfall if rainfall is not None and rainfall >= 0 else None

                    pressure_kpa = parameters.get('PS', {}).get(date_str)
                    pressure = (pressure_kpa * 10) if pressure_kpa is not None and pressure_kpa > 0 else None  # Convert kPa to hPa

                    uv_index = parameters.get('ALLSKY_SFC_UV_INDEX', {}).get(date_str)
                    uv_index = uv_index if uv_index is not None and uv_index >= 0 else None

                    cloud_cover = parameters.get('CLOUD_AMT', {}).get(date_str)
                    cloud_cover = cloud_cover if cloud_cover is not None and 0 <= cloud_cover <= 100 else None

                    # Calculate module temperature
                    module_temp = None
                    if temp is not None and ghi is not None and wind_speed is not None:
                        module_temp = self.calculate_module_temperature(temp, ghi, wind_speed)

                    weather_data = WeatherData(
                        timestamp=timestamp,
                        latitude=latitude,
                        longitude=longitude,
                        ghi=ghi,
                        dni=dni,
                        dhi=dhi,
                        ambient_temp=temp,
                        module_temp=module_temp,
                        wind_speed=wind_speed,
                        wind_direction=wind_direction,
                        rainfall=rainfall,
                        humidity=humidity,
                        uv_index=uv_index,
                        cloud_cover=cloud_cover,
                        pressure=pressure,
                        source="NASA POWER"
                    )

                    weather_data_list.append(weather_data)

                except Exception as e:
                    logger.debug(f"Error parsing date {date_str}: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error parsing NASA POWER data: {e}")

        return weather_data_list

    def _parse_monthly_data(self, data: Dict, latitude: float, longitude: float) -> List[WeatherData]:
        """Parse monthly data (similar to daily but different date format)"""
        return self._parse_daily_data(data, latitude, longitude)

    def _parse_climatology_data(self, data: Dict, latitude: float, longitude: float) -> Dict[int, List[WeatherData]]:
        """Parse climatology data (monthly averages)"""
        climatology = {}

        try:
            if 'properties' not in data or 'parameter' not in data['properties']:
                return climatology

            parameters = data['properties']['parameter']

            # Climatology data is organized by month (1-12)
            for month in range(1, 13):
                month_str = str(month)

                # Extract parameters for this month
                ghi_kwh = parameters.get('ALLSKY_SFC_SW_DWN', {}).get(month_str)
                dni_kwh = parameters.get('ALLSKY_SFC_SW_DNI', {}).get(month_str)
                dhi_kwh = parameters.get('ALLSKY_SFC_SW_DIFF', {}).get(month_str)

                # Convert kWh/m²/day to W/m²
                ghi = (ghi_kwh * 1000 / 24) if ghi_kwh is not None and ghi_kwh >= 0 else None
                dni = (dni_kwh * 1000 / 24) if dni_kwh is not None and dni_kwh >= 0 else None
                dhi = (dhi_kwh * 1000 / 24) if dhi_kwh is not None and dhi_kwh >= 0 else None

                temp = parameters.get('T2M', {}).get(month_str)
                wind_speed = parameters.get('WS10M', {}).get(month_str)
                wind_direction = parameters.get('WD10M', {}).get(month_str)
                humidity = parameters.get('RH2M', {}).get(month_str)
                rainfall = parameters.get('PRECTOTCORR', {}).get(month_str)

                pressure_kpa = parameters.get('PS', {}).get(month_str)
                pressure = (pressure_kpa * 10) if pressure_kpa is not None else None

                cloud_cover = parameters.get('CLOUD_AMT', {}).get(month_str)

                # Use a representative year (e.g., 2000) for climatology
                timestamp = datetime(2000, month, 15)

                # Calculate module temperature
                module_temp = None
                if temp is not None and ghi is not None and wind_speed is not None:
                    module_temp = self.calculate_module_temperature(temp, ghi, wind_speed)

                weather_data = WeatherData(
                    timestamp=timestamp,
                    latitude=latitude,
                    longitude=longitude,
                    ghi=ghi,
                    dni=dni,
                    dhi=dhi,
                    ambient_temp=temp,
                    module_temp=module_temp,
                    wind_speed=wind_speed,
                    wind_direction=wind_direction,
                    rainfall=rainfall,
                    humidity=humidity,
                    cloud_cover=cloud_cover,
                    pressure=pressure,
                    source="NASA POWER Climatology"
                )

                if 0 not in climatology:
                    climatology[0] = []
                climatology[0].append(weather_data)

        except Exception as e:
            logger.error(f"Error parsing climatology data: {e}")

        return climatology


__all__ = ['NASAPowerAPI']
