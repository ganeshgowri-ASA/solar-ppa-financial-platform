"""Weather API integration for multiple providers."""

import requests
import os
from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class WeatherAPI:
    """Unified weather API client."""

    def __init__(self):
        """Initialize weather API client."""
        self.openweather_key = os.getenv('OPENWEATHERMAP_API_KEY')
        self.tomorrow_key = os.getenv('TOMORROW_IO_API_KEY')

    def get_current_weather(self, lat: float, lon: float) -> Dict[str, Any]:
        """Get current weather data."""
        if self.openweather_key:
            try:
                url = f"https://api.openweathermap.org/data/2.5/weather"
                params = {
                    'lat': lat,
                    'lon': lon,
                    'appid': self.openweather_key,
                    'units': 'metric'
                }
                response = requests.get(url, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    return {
                        'temperature': data['main']['temp'],
                        'humidity': data['main']['humidity'],
                        'wind_speed': data['wind']['speed'],
                        'clouds': data['clouds']['all'],
                        'source': 'OpenWeatherMap'
                    }
            except Exception as e:
                logger.error(f"OpenWeatherMap API error: {e}")

        # Return default data if API fails
        return {
            'temperature': 25.0,
            'humidity': 60.0,
            'wind_speed': 3.0,
            'clouds': 20.0,
            'source': 'Default'
        }

    def get_solar_radiation(self, lat: float, lon: float) -> Dict[str, float]:
        """Estimate solar radiation (simplified)."""
        # Simplified estimation - in production use NASA POWER or similar
        return {
            'ghi': 5.5,  # kWh/m²/day
            'dni': 6.0,
            'dhi': 1.5
        }
