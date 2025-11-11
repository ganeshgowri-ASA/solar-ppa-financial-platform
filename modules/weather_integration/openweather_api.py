"""
OpenWeatherMap API Integration

Provides current, historical, and forecast weather data from OpenWeatherMap.
API Documentation: https://openweathermap.org/api
"""

import requests
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from . import WeatherAPIBase, WeatherData, logger, convert_units


class OpenWeatherMapAPI(WeatherAPIBase):
    """OpenWeatherMap API integration"""

    BASE_URL = "https://api.openweathermap.org/data/2.5"
    ONECALL_URL = "https://api.openweathermap.org/data/3.0/onecall"
    HISTORY_URL = "https://api.openweathermap.org/data/3.0/onecall/timemachine"

    def __init__(self, api_key: str, cache_dir: str = "data/weather_cache"):
        super().__init__(api_key, cache_dir)
        self.rate_limit_delay = 1.0  # Free tier: 60 calls/minute

    def get_current_weather(self, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Get current weather data"""
        cache_key = self._get_cache_key("openweather", "current", latitude, longitude)

        # Check cache (current weather cached for 30 minutes)
        cached_data = self._read_cache(cache_key, max_age_hours=0.5)
        if cached_data:
            logger.info("Using cached current weather data")
            return WeatherData.from_dict(cached_data)

        self._respect_rate_limit()

        try:
            url = f"{self.BASE_URL}/weather"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.api_key,
                'units': 'metric'
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            weather_data = self._parse_current_weather(data, latitude, longitude)

            # Cache the data
            if weather_data:
                self._write_cache(cache_key, weather_data.to_dict())

            return weather_data

        except Exception as e:
            logger.error(f"OpenWeatherMap API error: {e}")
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
        Note: OpenWeatherMap historical data requires a paid subscription
        This is a limited implementation for demonstration
        """
        cache_key = self._get_cache_key(
            "openweather", "historical", latitude, longitude,
            start_date.date(), end_date.date()
        )

        # Check cache (historical data cached for 24 hours)
        cached_data = self._read_cache(cache_key, max_age_hours=24)
        if cached_data:
            logger.info("Using cached historical weather data")
            return [WeatherData.from_dict(d) for d in cached_data]

        weather_data_list = []

        try:
            # OpenWeatherMap Time Machine API (requires subscription)
            # We'll fetch data for each day
            current_date = start_date
            while current_date <= end_date:
                self._respect_rate_limit()

                timestamp = int(current_date.timestamp())
                url = self.HISTORY_URL
                params = {
                    'lat': latitude,
                    'lon': longitude,
                    'dt': timestamp,
                    'appid': self.api_key,
                    'units': 'metric'
                }

                try:
                    response = requests.get(url, params=params, timeout=10)
                    response.raise_for_status()
                    data = response.json()

                    if 'data' in data and len(data['data']) > 0:
                        weather_data = self._parse_historical_data(data['data'][0], latitude, longitude)
                        if weather_data:
                            weather_data_list.append(weather_data)

                except requests.exceptions.HTTPError as e:
                    if e.response.status_code == 401:
                        logger.warning("OpenWeatherMap historical data requires paid subscription")
                        break
                    logger.error(f"Error fetching data for {current_date.date()}: {e}")

                current_date += timedelta(days=1)

            # Cache the results
            if weather_data_list:
                self._write_cache(cache_key, [w.to_dict() for w in weather_data_list])

        except Exception as e:
            logger.error(f"OpenWeatherMap historical API error: {e}")

        return weather_data_list

    def get_forecast(self, latitude: float, longitude: float, days: int = 7) -> List[WeatherData]:
        """Get weather forecast (up to 8 days with One Call API)"""
        cache_key = self._get_cache_key("openweather", "forecast", latitude, longitude, days)

        # Check cache (forecast cached for 3 hours)
        cached_data = self._read_cache(cache_key, max_age_hours=3)
        if cached_data:
            logger.info("Using cached forecast data")
            return [WeatherData.from_dict(d) for d in cached_data]

        self._respect_rate_limit()

        try:
            # Try One Call API 3.0 first (requires subscription)
            url = self.ONECALL_URL
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.api_key,
                'units': 'metric',
                'exclude': 'minutely,alerts'
            }

            response = requests.get(url, params=params, timeout=10)

            if response.status_code == 401:
                # Fallback to free forecast API (5 days)
                logger.info("Using free forecast API (5 days)")
                return self._get_free_forecast(latitude, longitude, min(days, 5))

            response.raise_for_status()
            data = response.json()

            weather_data_list = []

            # Parse daily forecast
            if 'daily' in data:
                for day_data in data['daily'][:days]:
                    weather_data = self._parse_forecast_data(day_data, latitude, longitude)
                    if weather_data:
                        weather_data_list.append(weather_data)

            # Cache the results
            if weather_data_list:
                self._write_cache(cache_key, [w.to_dict() for w in weather_data_list])

            return weather_data_list

        except Exception as e:
            logger.error(f"OpenWeatherMap forecast API error: {e}")
            return []

    def _get_free_forecast(self, latitude: float, longitude: float, days: int) -> List[WeatherData]:
        """Get forecast using free API (5 days, 3-hour intervals)"""
        try:
            url = f"{self.BASE_URL}/forecast"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.api_key,
                'units': 'metric'
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            weather_data_list = []

            # Group by day and take daily averages
            daily_data = {}
            for item in data.get('list', []):
                dt = datetime.fromtimestamp(item['dt'])
                date_key = dt.date()

                if date_key not in daily_data:
                    daily_data[date_key] = []
                daily_data[date_key].append(item)

            # Calculate daily averages
            for date_key in sorted(daily_data.keys())[:days]:
                day_items = daily_data[date_key]
                weather_data = self._aggregate_hourly_to_daily(day_items, latitude, longitude)
                if weather_data:
                    weather_data_list.append(weather_data)

            return weather_data_list

        except Exception as e:
            logger.error(f"Free forecast API error: {e}")
            return []

    def _parse_current_weather(self, data: Dict, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Parse current weather response"""
        try:
            timestamp = datetime.fromtimestamp(data['dt'])

            # Extract weather parameters
            ambient_temp = data['main'].get('temp')
            wind_speed = data['wind'].get('speed')
            humidity = data['main'].get('humidity')
            pressure = data['main'].get('pressure')
            cloud_cover = data['clouds'].get('all')
            visibility = data.get('visibility', 0) / 1000 if 'visibility' in data else None
            wind_direction = data['wind'].get('deg')

            # Estimate GHI from cloud cover (rough approximation)
            ghi = None
            if cloud_cover is not None:
                # Maximum clear sky GHI (rough estimate)
                max_ghi = 1000
                ghi = max_ghi * (1 - cloud_cover / 100) * 0.7

            # Calculate module temperature
            module_temp = None
            if ambient_temp is not None and ghi is not None and wind_speed is not None:
                module_temp = self.calculate_module_temperature(ambient_temp, ghi, wind_speed)

            weather_data = WeatherData(
                timestamp=timestamp,
                latitude=latitude,
                longitude=longitude,
                ghi=ghi,
                ambient_temp=ambient_temp,
                module_temp=module_temp,
                wind_speed=wind_speed,
                wind_direction=wind_direction,
                humidity=humidity,
                cloud_cover=cloud_cover,
                pressure=pressure,
                visibility=visibility,
                source="OpenWeatherMap"
            )

            return weather_data

        except Exception as e:
            logger.error(f"Error parsing current weather: {e}")
            return None

    def _parse_historical_data(self, data: Dict, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Parse historical weather data"""
        try:
            timestamp = datetime.fromtimestamp(data['dt'])

            weather_data = WeatherData(
                timestamp=timestamp,
                latitude=latitude,
                longitude=longitude,
                ambient_temp=data.get('temp'),
                wind_speed=data.get('wind_speed'),
                wind_direction=data.get('wind_deg'),
                humidity=data.get('humidity'),
                cloud_cover=data.get('clouds'),
                pressure=data.get('pressure'),
                source="OpenWeatherMap"
            )

            # Estimate GHI from cloud cover
            if weather_data.cloud_cover is not None:
                max_ghi = 1000
                weather_data.ghi = max_ghi * (1 - weather_data.cloud_cover / 100) * 0.7

            # Calculate module temperature
            if weather_data.ambient_temp and weather_data.ghi and weather_data.wind_speed:
                weather_data.module_temp = self.calculate_module_temperature(
                    weather_data.ambient_temp, weather_data.ghi, weather_data.wind_speed
                )

            return weather_data

        except Exception as e:
            logger.error(f"Error parsing historical data: {e}")
            return None

    def _parse_forecast_data(self, data: Dict, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Parse forecast data"""
        try:
            timestamp = datetime.fromtimestamp(data['dt'])

            # Use day temperature
            temp = data.get('temp', {})
            ambient_temp = temp.get('day') if isinstance(temp, dict) else temp

            weather_data = WeatherData(
                timestamp=timestamp,
                latitude=latitude,
                longitude=longitude,
                ambient_temp=ambient_temp,
                wind_speed=data.get('wind_speed'),
                wind_direction=data.get('wind_deg'),
                humidity=data.get('humidity'),
                cloud_cover=data.get('clouds'),
                pressure=data.get('pressure'),
                uv_index=data.get('uvi'),
                rainfall=data.get('rain', 0),
                source="OpenWeatherMap"
            )

            # Estimate GHI from cloud cover and UV index
            if weather_data.cloud_cover is not None:
                max_ghi = 1000
                weather_data.ghi = max_ghi * (1 - weather_data.cloud_cover / 100) * 0.7

            # Calculate module temperature
            if weather_data.ambient_temp and weather_data.ghi and weather_data.wind_speed:
                weather_data.module_temp = self.calculate_module_temperature(
                    weather_data.ambient_temp, weather_data.ghi, weather_data.wind_speed
                )

            return weather_data

        except Exception as e:
            logger.error(f"Error parsing forecast data: {e}")
            return None

    def _aggregate_hourly_to_daily(
        self,
        hourly_data: List[Dict],
        latitude: float,
        longitude: float
    ) -> Optional[WeatherData]:
        """Aggregate hourly forecast data to daily"""
        try:
            if not hourly_data:
                return None

            # Use the middle timestamp for the day
            timestamp = datetime.fromtimestamp(hourly_data[len(hourly_data) // 2]['dt'])

            # Calculate averages
            temps = [item['main']['temp'] for item in hourly_data]
            humidities = [item['main']['humidity'] for item in hourly_data]
            pressures = [item['main']['pressure'] for item in hourly_data]
            clouds = [item['clouds']['all'] for item in hourly_data]
            wind_speeds = [item['wind']['speed'] for item in hourly_data]

            weather_data = WeatherData(
                timestamp=timestamp,
                latitude=latitude,
                longitude=longitude,
                ambient_temp=sum(temps) / len(temps),
                humidity=sum(humidities) / len(humidities),
                pressure=sum(pressures) / len(pressures),
                cloud_cover=sum(clouds) / len(clouds),
                wind_speed=sum(wind_speeds) / len(wind_speeds),
                source="OpenWeatherMap"
            )

            # Estimate GHI
            if weather_data.cloud_cover is not None:
                max_ghi = 1000
                weather_data.ghi = max_ghi * (1 - weather_data.cloud_cover / 100) * 0.7

            # Calculate module temperature
            if weather_data.ambient_temp and weather_data.ghi and weather_data.wind_speed:
                weather_data.module_temp = self.calculate_module_temperature(
                    weather_data.ambient_temp, weather_data.ghi, weather_data.wind_speed
                )

            return weather_data

        except Exception as e:
            logger.error(f"Error aggregating hourly data: {e}")
            return None


__all__ = ['OpenWeatherMapAPI']
