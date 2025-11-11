"""
Weather Integration Module

Provides weather data from multiple sources with automatic failover.
Supports OpenWeatherMap, Tomorrow.io, Open-Meteo, and NASA POWER APIs.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json
import os
import hashlib
from pathlib import Path
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class WeatherData:
    """Standard weather data structure"""
    timestamp: datetime
    latitude: float
    longitude: float

    # Solar radiation (W/m²)
    ghi: Optional[float] = None  # Global Horizontal Irradiance
    dni: Optional[float] = None  # Direct Normal Irradiance
    dhi: Optional[float] = None  # Diffuse Horizontal Irradiance

    # Temperature (°C)
    ambient_temp: Optional[float] = None
    module_temp: Optional[float] = None  # Calculated

    # Wind
    wind_speed: Optional[float] = None  # m/s
    wind_direction: Optional[float] = None  # degrees

    # Precipitation and humidity
    rainfall: Optional[float] = None  # mm
    humidity: Optional[float] = None  # %

    # Other parameters
    uv_index: Optional[float] = None
    cloud_cover: Optional[float] = None  # %
    pressure: Optional[float] = None  # hPa
    visibility: Optional[float] = None  # km

    # Metadata
    source: str = "unknown"
    quality_score: float = 1.0

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp.isoformat(),
            'latitude': self.latitude,
            'longitude': self.longitude,
            'ghi': self.ghi,
            'dni': self.dni,
            'dhi': self.dhi,
            'ambient_temp': self.ambient_temp,
            'module_temp': self.module_temp,
            'wind_speed': self.wind_speed,
            'wind_direction': self.wind_direction,
            'rainfall': self.rainfall,
            'humidity': self.humidity,
            'uv_index': self.uv_index,
            'cloud_cover': self.cloud_cover,
            'pressure': self.pressure,
            'visibility': self.visibility,
            'source': self.source,
            'quality_score': self.quality_score
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'WeatherData':
        """Create from dictionary"""
        data = data.copy()
        if isinstance(data['timestamp'], str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


class WeatherAPIBase(ABC):
    """Abstract base class for weather API integrations"""

    def __init__(self, api_key: Optional[str] = None, cache_dir: str = "data/weather_cache"):
        self.api_key = api_key
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.rate_limit_delay = 1.0  # seconds between requests
        self.last_request_time = 0
        self.max_retries = 3
        self.retry_delay = 2.0  # seconds

    @abstractmethod
    def get_current_weather(self, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Get current weather data"""
        pass

    @abstractmethod
    def get_historical_weather(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime
    ) -> List[WeatherData]:
        """Get historical weather data"""
        pass

    @abstractmethod
    def get_forecast(
        self,
        latitude: float,
        longitude: float,
        days: int = 7
    ) -> List[WeatherData]:
        """Get weather forecast"""
        pass

    def _respect_rate_limit(self):
        """Ensure rate limiting between requests"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - elapsed)
        self.last_request_time = time.time()

    def _get_cache_key(self, *args) -> str:
        """Generate cache key from arguments"""
        key_string = "_".join(str(arg) for arg in args)
        return hashlib.md5(key_string.encode()).hexdigest()

    def _get_cache_path(self, cache_key: str) -> Path:
        """Get cache file path"""
        return self.cache_dir / f"{cache_key}.json"

    def _read_cache(self, cache_key: str, max_age_hours: int = 24) -> Optional[Dict]:
        """Read data from cache if valid"""
        cache_path = self._get_cache_path(cache_key)

        if not cache_path.exists():
            return None

        # Check cache age
        cache_age = time.time() - cache_path.stat().st_mtime
        if cache_age > max_age_hours * 3600:
            logger.info(f"Cache expired for key {cache_key}")
            return None

        try:
            with open(cache_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading cache: {e}")
            return None

    def _write_cache(self, cache_key: str, data: Dict):
        """Write data to cache"""
        cache_path = self._get_cache_path(cache_key)

        try:
            with open(cache_path, 'w') as f:
                json.dump(data, f, default=str)
        except Exception as e:
            logger.error(f"Error writing cache: {e}")

    def calculate_module_temperature(
        self,
        ambient_temp: float,
        ghi: float,
        wind_speed: float = 1.0,
        noct: float = 45.0
    ) -> float:
        """
        Calculate module operating temperature

        Args:
            ambient_temp: Ambient temperature (°C)
            ghi: Global Horizontal Irradiance (W/m²)
            wind_speed: Wind speed (m/s)
            noct: Nominal Operating Cell Temperature (°C)

        Returns:
            Module temperature (°C)
        """
        # Ross equation with wind correction
        temp_rise = (ghi / 800) * (noct - 20) * (1 - 0.02 * (wind_speed - 1))
        return ambient_temp + temp_rise


class WeatherAPIManager:
    """Manages multiple weather APIs with automatic failover"""

    def __init__(self, cache_dir: str = "data/weather_cache"):
        self.apis: List[WeatherAPIBase] = []
        self.cache_dir = cache_dir

    def add_api(self, api: WeatherAPIBase):
        """Add a weather API to the manager"""
        self.apis.append(api)
        logger.info(f"Added API: {api.__class__.__name__}")

    def get_current_weather(self, latitude: float, longitude: float) -> Optional[WeatherData]:
        """Get current weather with automatic failover"""
        for api in self.apis:
            try:
                logger.info(f"Trying {api.__class__.__name__} for current weather")
                data = api.get_current_weather(latitude, longitude)
                if data:
                    logger.info(f"Successfully retrieved data from {api.__class__.__name__}")
                    return data
            except Exception as e:
                logger.warning(f"API {api.__class__.__name__} failed: {e}")
                continue

        logger.error("All weather APIs failed for current weather")
        return None

    def get_historical_weather(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime
    ) -> List[WeatherData]:
        """Get historical weather with automatic failover"""
        for api in self.apis:
            try:
                logger.info(f"Trying {api.__class__.__name__} for historical weather")
                data = api.get_historical_weather(latitude, longitude, start_date, end_date)
                if data:
                    logger.info(f"Successfully retrieved {len(data)} records from {api.__class__.__name__}")
                    return data
            except Exception as e:
                logger.warning(f"API {api.__class__.__name__} failed: {e}")
                continue

        logger.error("All weather APIs failed for historical weather")
        return []

    def get_forecast(
        self,
        latitude: float,
        longitude: float,
        days: int = 7
    ) -> List[WeatherData]:
        """Get weather forecast with automatic failover"""
        for api in self.apis:
            try:
                logger.info(f"Trying {api.__class__.__name__} for forecast")
                data = api.get_forecast(latitude, longitude, days)
                if data:
                    logger.info(f"Successfully retrieved forecast from {api.__class__.__name__}")
                    return data
            except Exception as e:
                logger.warning(f"API {api.__class__.__name__} failed: {e}")
                continue

        logger.error("All weather APIs failed for forecast")
        return []


def convert_units(value: float, from_unit: str, to_unit: str) -> float:
    """Convert between different units"""
    conversions = {
        # Temperature
        ('C', 'F'): lambda x: x * 9/5 + 32,
        ('F', 'C'): lambda x: (x - 32) * 5/9,
        ('K', 'C'): lambda x: x - 273.15,
        ('C', 'K'): lambda x: x + 273.15,

        # Speed
        ('m/s', 'km/h'): lambda x: x * 3.6,
        ('km/h', 'm/s'): lambda x: x / 3.6,
        ('m/s', 'mph'): lambda x: x * 2.237,
        ('mph', 'm/s'): lambda x: x / 2.237,

        # Pressure
        ('hPa', 'Pa'): lambda x: x * 100,
        ('Pa', 'hPa'): lambda x: x / 100,
        ('hPa', 'inHg'): lambda x: x * 0.02953,
        ('inHg', 'hPa'): lambda x: x / 0.02953,

        # Distance
        ('km', 'm'): lambda x: x * 1000,
        ('m', 'km'): lambda x: x / 1000,
        ('mi', 'km'): lambda x: x * 1.609,
        ('km', 'mi'): lambda x: x / 1.609,
    }

    if from_unit == to_unit:
        return value

    key = (from_unit, to_unit)
    if key in conversions:
        return conversions[key](value)

    raise ValueError(f"Conversion from {from_unit} to {to_unit} not supported")


__all__ = [
    'WeatherData',
    'WeatherAPIBase',
    'WeatherAPIManager',
    'convert_units',
    'logger'
]
