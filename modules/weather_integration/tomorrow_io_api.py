"""
Tomorrow.io Weather API Integration

Provides current, historical, and forecast weather data from Tomorrow.io.
API Documentation: https://docs.tomorrow.io/reference/welcome
"""

import requests
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from . import WeatherAPIBase, WeatherData, logger


class TomorrowIOAPI(WeatherAPIBase):
    """Tomorrow.io API integration"""

    BASE_URL = "https://api.tomorrow.io/v4"

    def __init__(self, api_key: str, cache_dir: str = "data/weather_cache"):
        super().__init__(api_key, cache_dir)
        self.rate_limit_delay = 1.0  # Adjust based on your plan

    def get_current_weather(self, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Get current weather data"""
        cache_key = self._get_cache_key("tomorrow_io", "current", latitude, longitude)

        # Check cache (current weather cached for 30 minutes)
        cached_data = self._read_cache(cache_key, max_age_hours=0.5)
        if cached_data:
            logger.info("Using cached current weather data")
            return WeatherData.from_dict(cached_data)

        self._respect_rate_limit()

        try:
            url = f"{self.BASE_URL}/weather/realtime"
            params = {
                'location': f"{latitude},{longitude}",
                'apikey': self.api_key,
                'units': 'metric'
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            weather_data = self._parse_realtime_data(data, latitude, longitude)

            # Cache the data
            if weather_data:
                self._write_cache(cache_key, weather_data.to_dict())

            return weather_data

        except Exception as e:
            logger.error(f"Tomorrow.io API error: {e}")
            return None

    def get_historical_weather(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime
    ) -> List[WeatherData]:
        """Get historical weather data"""
        cache_key = self._get_cache_key(
            "tomorrow_io", "historical", latitude, longitude,
            start_date.date(), end_date.date()
        )

        # Check cache (historical data cached for 24 hours)
        cached_data = self._read_cache(cache_key, max_age_hours=24)
        if cached_data:
            logger.info("Using cached historical weather data")
            return [WeatherData.from_dict(d) for d in cached_data]

        weather_data_list = []

        try:
            # Tomorrow.io supports historical data up to 5 years
            url = f"{self.BASE_URL}/weather/history/recent"

            # Format timestamps in ISO format
            start_time = start_date.isoformat() + 'Z'
            end_time = end_date.isoformat() + 'Z'

            params = {
                'location': f"{latitude},{longitude}",
                'apikey': self.api_key,
                'timesteps': '1d',  # Daily data
                'startTime': start_time,
                'endTime': end_time,
                'units': 'metric',
                'fields': [
                    'temperature',
                    'temperatureApparent',
                    'humidity',
                    'windSpeed',
                    'windDirection',
                    'precipitationIntensity',
                    'pressureSurfaceLevel',
                    'uvIndex',
                    'cloudCover',
                    'visibility',
                    'solarGHI',
                    'solarDNI',
                    'solarDHI'
                ]
            }

            self._respect_rate_limit()

            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            # Parse timeline data
            if 'data' in data and 'timelines' in data['data']:
                for timeline in data['data']['timelines']:
                    if 'intervals' in timeline:
                        for interval in timeline['intervals']:
                            weather_data = self._parse_timeline_interval(interval, latitude, longitude)
                            if weather_data:
                                weather_data_list.append(weather_data)

            # Cache the results
            if weather_data_list:
                self._write_cache(cache_key, [w.to_dict() for w in weather_data_list])

        except Exception as e:
            logger.error(f"Tomorrow.io historical API error: {e}")

        return weather_data_list

    def get_forecast(self, latitude: float, longitude: float, days: int = 7) -> List[WeatherData]:
        """Get weather forecast"""
        cache_key = self._get_cache_key("tomorrow_io", "forecast", latitude, longitude, days)

        # Check cache (forecast cached for 3 hours)
        cached_data = self._read_cache(cache_key, max_age_hours=3)
        if cached_data:
            logger.info("Using cached forecast data")
            return [WeatherData.from_dict(d) for d in cached_data]

        self._respect_rate_limit()

        try:
            url = f"{self.BASE_URL}/weather/forecast"

            # Calculate end time
            end_time = (datetime.now() + timedelta(days=days)).isoformat() + 'Z'

            params = {
                'location': f"{latitude},{longitude}",
                'apikey': self.api_key,
                'timesteps': '1d',  # Daily forecast
                'endTime': end_time,
                'units': 'metric',
                'fields': [
                    'temperature',
                    'temperatureApparent',
                    'humidity',
                    'windSpeed',
                    'windDirection',
                    'precipitationIntensity',
                    'precipitationProbability',
                    'pressureSurfaceLevel',
                    'uvIndex',
                    'cloudCover',
                    'visibility',
                    'solarGHI',
                    'solarDNI',
                    'solarDHI'
                ]
            }

            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            weather_data_list = []

            # Parse timeline data
            if 'data' in data and 'timelines' in data['data']:
                for timeline in data['data']['timelines']:
                    if 'intervals' in timeline:
                        for interval in timeline['intervals'][:days]:
                            weather_data = self._parse_timeline_interval(interval, latitude, longitude)
                            if weather_data:
                                weather_data_list.append(weather_data)

            # Cache the results
            if weather_data_list:
                self._write_cache(cache_key, [w.to_dict() for w in weather_data_list])

            return weather_data_list

        except Exception as e:
            logger.error(f"Tomorrow.io forecast API error: {e}")
            return []

    def _parse_realtime_data(self, data: Dict, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Parse realtime weather response"""
        try:
            if 'data' not in data:
                return None

            timestamp_str = data['data'].get('time')
            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))

            values = data['data'].get('values', {})

            # Extract weather parameters
            ambient_temp = values.get('temperature')
            wind_speed = values.get('windSpeed')
            wind_direction = values.get('windDirection')
            humidity = values.get('humidity')
            pressure = values.get('pressureSurfaceLevel')
            cloud_cover = values.get('cloudCover')
            visibility = values.get('visibility')
            uv_index = values.get('uvIndex')
            rainfall = values.get('precipitationIntensity', 0)

            # Solar radiation (if available)
            ghi = values.get('solarGHI')
            dni = values.get('solarDNI')
            dhi = values.get('solarDHI')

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
                uv_index=uv_index,
                cloud_cover=cloud_cover,
                pressure=pressure,
                visibility=visibility,
                source="Tomorrow.io"
            )

            return weather_data

        except Exception as e:
            logger.error(f"Error parsing realtime data: {e}")
            return None

    def _parse_timeline_interval(self, interval: Dict, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Parse timeline interval data"""
        try:
            timestamp_str = interval.get('startTime')
            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))

            values = interval.get('values', {})

            # Extract weather parameters
            ambient_temp = values.get('temperature')
            wind_speed = values.get('windSpeed')
            wind_direction = values.get('windDirection')
            humidity = values.get('humidity')
            pressure = values.get('pressureSurfaceLevel')
            cloud_cover = values.get('cloudCover')
            visibility = values.get('visibility')
            uv_index = values.get('uvIndex')
            rainfall = values.get('precipitationIntensity', 0)

            # Solar radiation
            ghi = values.get('solarGHI')
            dni = values.get('solarDNI')
            dhi = values.get('solarDHI')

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
                uv_index=uv_index,
                cloud_cover=cloud_cover,
                pressure=pressure,
                visibility=visibility,
                source="Tomorrow.io"
            )

            return weather_data

        except Exception as e:
            logger.error(f"Error parsing timeline interval: {e}")
            return None


__all__ = ['TomorrowIOAPI']
