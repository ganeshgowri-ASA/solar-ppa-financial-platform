"""
Open-Meteo API Integration

Provides weather data from Open-Meteo (free, no API key required).
Excellent for historical solar radiation and meteorological data.
API Documentation: https://open-meteo.com/en/docs
"""

import requests
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from . import WeatherAPIBase, WeatherData, logger


class OpenMeteoAPI(WeatherAPIBase):
    """Open-Meteo API integration (no API key required)"""

    BASE_URL = "https://api.open-meteo.com/v1"
    ARCHIVE_URL = "https://archive-api.open-meteo.com/v1"

    def __init__(self, cache_dir: str = "data/weather_cache"):
        super().__init__(api_key=None, cache_dir=cache_dir)
        self.rate_limit_delay = 0.5  # Be respectful with free API

    def get_current_weather(self, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Get current weather data"""
        cache_key = self._get_cache_key("open_meteo", "current", latitude, longitude)

        # Check cache (current weather cached for 30 minutes)
        cached_data = self._read_cache(cache_key, max_age_hours=0.5)
        if cached_data:
            logger.info("Using cached current weather data")
            return WeatherData.from_dict(cached_data)

        self._respect_rate_limit()

        try:
            url = f"{self.BASE_URL}/forecast"
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'current': [
                    'temperature_2m',
                    'relative_humidity_2m',
                    'apparent_temperature',
                    'precipitation',
                    'rain',
                    'cloud_cover',
                    'pressure_msl',
                    'surface_pressure',
                    'wind_speed_10m',
                    'wind_direction_10m'
                ],
                'hourly': [
                    'shortwave_radiation',
                    'direct_radiation',
                    'diffuse_radiation'
                ],
                'timezone': 'auto'
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            weather_data = self._parse_current_data(data, latitude, longitude)

            # Cache the data
            if weather_data:
                self._write_cache(cache_key, weather_data.to_dict())

            return weather_data

        except Exception as e:
            logger.error(f"Open-Meteo API error: {e}")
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
        Open-Meteo Archive API provides data from 1940 onwards
        """
        cache_key = self._get_cache_key(
            "open_meteo", "historical", latitude, longitude,
            start_date.date(), end_date.date()
        )

        # Check cache (historical data cached for 24 hours)
        cached_data = self._read_cache(cache_key, max_age_hours=24)
        if cached_data:
            logger.info("Using cached historical weather data")
            return [WeatherData.from_dict(d) for d in cached_data]

        self._respect_rate_limit()

        try:
            url = f"{self.ARCHIVE_URL}/archive"
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'start_date': start_date.strftime('%Y-%m-%d'),
                'end_date': end_date.strftime('%Y-%m-%d'),
                'daily': [
                    'temperature_2m_max',
                    'temperature_2m_min',
                    'temperature_2m_mean',
                    'apparent_temperature_max',
                    'apparent_temperature_min',
                    'apparent_temperature_mean',
                    'precipitation_sum',
                    'rain_sum',
                    'shortwave_radiation_sum',
                    'wind_speed_10m_max',
                    'wind_direction_10m_dominant',
                    'et0_fao_evapotranspiration'
                ],
                'timezone': 'auto'
            }

            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            weather_data_list = self._parse_daily_data(data, latitude, longitude)

            # Cache the results
            if weather_data_list:
                self._write_cache(cache_key, [w.to_dict() for w in weather_data_list])

            return weather_data_list

        except Exception as e:
            logger.error(f"Open-Meteo historical API error: {e}")
            return []

    def get_forecast(self, latitude: float, longitude: float, days: int = 7) -> List[WeatherData]:
        """Get weather forecast (up to 16 days)"""
        cache_key = self._get_cache_key("open_meteo", "forecast", latitude, longitude, days)

        # Check cache (forecast cached for 3 hours)
        cached_data = self._read_cache(cache_key, max_age_hours=3)
        if cached_data:
            logger.info("Using cached forecast data")
            return [WeatherData.from_dict(d) for d in cached_data]

        self._respect_rate_limit()

        try:
            url = f"{self.BASE_URL}/forecast"
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'daily': [
                    'temperature_2m_max',
                    'temperature_2m_min',
                    'temperature_2m_mean',
                    'apparent_temperature_max',
                    'apparent_temperature_min',
                    'apparent_temperature_mean',
                    'precipitation_sum',
                    'rain_sum',
                    'shortwave_radiation_sum',
                    'wind_speed_10m_max',
                    'wind_direction_10m_dominant',
                    'uv_index_max',
                    'precipitation_probability_max'
                ],
                'forecast_days': min(days, 16),
                'timezone': 'auto'
            }

            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            weather_data_list = self._parse_daily_data(data, latitude, longitude)

            # Cache the results
            if weather_data_list:
                self._write_cache(cache_key, [w.to_dict() for w in weather_data_list])

            return weather_data_list

        except Exception as e:
            logger.error(f"Open-Meteo forecast API error: {e}")
            return []

    def get_solar_radiation_history(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime
    ) -> List[WeatherData]:
        """
        Get detailed solar radiation history
        Specialized method for solar radiation data
        """
        cache_key = self._get_cache_key(
            "open_meteo", "solar", latitude, longitude,
            start_date.date(), end_date.date()
        )

        # Check cache (solar data cached for 7 days)
        cached_data = self._read_cache(cache_key, max_age_hours=168)
        if cached_data:
            logger.info("Using cached solar radiation data")
            return [WeatherData.from_dict(d) for d in cached_data]

        self._respect_rate_limit()

        try:
            url = f"{self.ARCHIVE_URL}/archive"
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'start_date': start_date.strftime('%Y-%m-%d'),
                'end_date': end_date.strftime('%Y-%m-%d'),
                'hourly': [
                    'shortwave_radiation',
                    'direct_radiation',
                    'diffuse_radiation',
                    'direct_normal_irradiance',
                    'global_tilted_irradiance',
                    'terrestrial_radiation',
                    'shortwave_radiation_instant',
                    'direct_radiation_instant',
                    'diffuse_radiation_instant',
                    'direct_normal_irradiance_instant',
                    'global_tilted_irradiance_instant',
                    'terrestrial_radiation_instant'
                ],
                'timezone': 'auto'
            }

            response = requests.get(url, params=params, timeout=60)
            response.raise_for_status()
            data = response.json()

            weather_data_list = self._parse_hourly_solar_data(data, latitude, longitude)

            # Cache the results
            if weather_data_list:
                self._write_cache(cache_key, [w.to_dict() for w in weather_data_list])

            return weather_data_list

        except Exception as e:
            logger.error(f"Open-Meteo solar radiation API error: {e}")
            return []

    def _parse_current_data(self, data: Dict, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Parse current weather data"""
        try:
            if 'current' not in data:
                return None

            current = data['current']
            timestamp_str = current.get('time')
            timestamp = datetime.fromisoformat(timestamp_str)

            # Get current radiation from hourly data (most recent hour)
            ghi = None
            dni = None
            dhi = None

            if 'hourly' in data:
                hourly = data['hourly']
                if 'time' in hourly and len(hourly['time']) > 0:
                    # Get most recent hour
                    ghi = hourly.get('shortwave_radiation', [None])[-1]
                    dni = hourly.get('direct_radiation', [None])[-1]
                    dhi = hourly.get('diffuse_radiation', [None])[-1]

            ambient_temp = current.get('temperature_2m')
            wind_speed = current.get('wind_speed_10m')
            wind_direction = current.get('wind_direction_10m')
            humidity = current.get('relative_humidity_2m')
            pressure = current.get('pressure_msl')
            cloud_cover = current.get('cloud_cover')
            rainfall = current.get('rain', 0)

            # Calculate module temperature
            module_temp = None
            if ambient_temp is not None and ghi is not None and wind_speed is not None:
                module_temp = self.calculate_module_temperature(ambient_temp, ghi, wind_speed)

            weather_data = WeatherData(
                timestamp=timestamp,
                latitude=latitude,
                longitude=longitude,
                ghi=ghi,
                dni=dni,
                dhi=dhi,
                ambient_temp=ambient_temp,
                module_temp=module_temp,
                wind_speed=wind_speed,
                wind_direction=wind_direction,
                rainfall=rainfall,
                humidity=humidity,
                cloud_cover=cloud_cover,
                pressure=pressure,
                source="Open-Meteo"
            )

            return weather_data

        except Exception as e:
            logger.error(f"Error parsing current data: {e}")
            return None

    def _parse_daily_data(self, data: Dict, latitude: float, longitude: float) -> List[WeatherData]:
        """Parse daily weather data"""
        weather_data_list = []

        try:
            if 'daily' not in data:
                return weather_data_list

            daily = data['daily']
            times = daily.get('time', [])

            for i, time_str in enumerate(times):
                timestamp = datetime.fromisoformat(time_str)

                # Use mean temperature, fallback to average of min and max
                temp_mean = daily.get('temperature_2m_mean', [None] * len(times))[i]
                if temp_mean is None:
                    temp_max = daily.get('temperature_2m_max', [None] * len(times))[i]
                    temp_min = daily.get('temperature_2m_min', [None] * len(times))[i]
                    if temp_max is not None and temp_min is not None:
                        temp_mean = (temp_max + temp_min) / 2

                # Solar radiation (convert from MJ/m² to W/m² average)
                radiation_sum = daily.get('shortwave_radiation_sum', [None] * len(times))[i]
                ghi = None
                if radiation_sum is not None:
                    # Convert MJ/m²/day to W/m² (average over 24 hours)
                    ghi = (radiation_sum * 1_000_000) / (24 * 3600)

                wind_speed = daily.get('wind_speed_10m_max', [None] * len(times))[i]
                wind_direction = daily.get('wind_direction_10m_dominant', [None] * len(times))[i]
                rainfall = daily.get('rain_sum', [None] * len(times))[i]
                uv_index = daily.get('uv_index_max', [None] * len(times))[i]

                # Calculate module temperature
                module_temp = None
                if temp_mean is not None and ghi is not None and wind_speed is not None:
                    module_temp = self.calculate_module_temperature(temp_mean, ghi, wind_speed)

                weather_data = WeatherData(
                    timestamp=timestamp,
                    latitude=latitude,
                    longitude=longitude,
                    ghi=ghi,
                    ambient_temp=temp_mean,
                    module_temp=module_temp,
                    wind_speed=wind_speed,
                    wind_direction=wind_direction,
                    rainfall=rainfall,
                    uv_index=uv_index,
                    source="Open-Meteo"
                )

                weather_data_list.append(weather_data)

        except Exception as e:
            logger.error(f"Error parsing daily data: {e}")

        return weather_data_list

    def _parse_hourly_solar_data(self, data: Dict, latitude: float, longitude: float) -> List[WeatherData]:
        """Parse hourly solar radiation data"""
        weather_data_list = []

        try:
            if 'hourly' not in data:
                return weather_data_list

            hourly = data['hourly']
            times = hourly.get('time', [])

            for i, time_str in enumerate(times):
                timestamp = datetime.fromisoformat(time_str)

                ghi = hourly.get('shortwave_radiation', [None] * len(times))[i]
                dni = hourly.get('direct_normal_irradiance', [None] * len(times))[i]
                dhi = hourly.get('diffuse_radiation', [None] * len(times))[i]

                weather_data = WeatherData(
                    timestamp=timestamp,
                    latitude=latitude,
                    longitude=longitude,
                    ghi=ghi,
                    dni=dni,
                    dhi=dhi,
                    source="Open-Meteo"
                )

                weather_data_list.append(weather_data)

        except Exception as e:
            logger.error(f"Error parsing hourly solar data: {e}")

        return weather_data_list


__all__ = ['OpenMeteoAPI']
