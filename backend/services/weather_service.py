"""Weather data integration service."""

import requests
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json

from backend.models.weather import WeatherData
from backend.models.project import Project
from backend.config.settings import get_settings

settings = get_settings()


class WeatherService:
    """Service for weather data integration from multiple sources."""

    def __init__(self):
        """Initialize weather service."""
        self.settings = settings
        self.base_urls = {
            "openweathermap": "https://api.openweathermap.org/data/2.5",
            "nrel": "https://developer.nrel.gov/api/solar",
            "visual_crossing": "https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services"
        }

    def fetch_weather_data(
        self,
        project: Project,
        data_source: str = "openweathermap"
    ) -> WeatherData:
        """
        Fetch weather data from specified source.

        Args:
            project: Project instance
            data_source: Weather data source (openweathermap, nrel, visual_crossing)

        Returns:
            WeatherData instance
        """
        latitude = project.latitude
        longitude = project.longitude

        # Fetch data based on source
        if data_source == "nrel" and self.settings.nrel_api_key:
            weather_data = self._fetch_nrel_data(latitude, longitude)
        elif data_source == "openweathermap" and self.settings.openweathermap_api_key:
            weather_data = self._fetch_openweathermap_data(latitude, longitude)
        else:
            # Use simulated data
            weather_data = self._generate_simulated_data(latitude, longitude)

        # Create weather data record
        weather_record = WeatherData(
            project_id=project.id,
            data_source=data_source,
            data_type="typical_year",
            collection_date=datetime.now().date(),

            # Solar Radiation
            ghi_annual=weather_data.get("ghi_annual", 1800),
            dni_annual=weather_data.get("dni_annual", 1600),
            dhi_annual=weather_data.get("dhi_annual", 600),
            ghi_monthly=weather_data.get("ghi_monthly", {}),
            peak_sun_hours=weather_data.get("peak_sun_hours", 5.0),

            # Temperature
            temp_avg_annual=weather_data.get("temp_avg_annual", 25),
            temp_max_annual=weather_data.get("temp_max_annual", 42),
            temp_min_annual=weather_data.get("temp_min_annual", 8),
            temp_monthly_avg=weather_data.get("temp_monthly_avg", {}),

            # Precipitation
            precipitation_annual=weather_data.get("precipitation_annual", 800),
            precipitation_monthly=weather_data.get("precipitation_monthly", {}),
            rainy_days_annual=weather_data.get("rainy_days_annual", 60),

            # Wind
            wind_speed_avg=weather_data.get("wind_speed_avg", 3.5),
            wind_speed_max=weather_data.get("wind_speed_max", 15),
            wind_direction_predominant=weather_data.get("wind_direction", "SW"),

            # Humidity
            humidity_avg=weather_data.get("humidity_avg", 65),

            # Cloud Cover
            cloud_cover_avg=weather_data.get("cloud_cover_avg", 40),
            clear_days_annual=weather_data.get("clear_days_annual", 180),

            # Solar Metrics
            clearness_index=weather_data.get("clearness_index", 0.55),
            sunshine_hours_annual=weather_data.get("sunshine_hours_annual", 2800),

            # Analysis
            optimal_tilt_angle=weather_data.get("optimal_tilt_angle", abs(latitude) * 0.9),
            optimal_azimuth=180 if latitude > 0 else 0,  # South in N.H., North in S.H.
            climate_zone=weather_data.get("climate_zone", "temperate"),

            # Data Quality
            data_completeness=weather_data.get("data_completeness", 95.0),
            data_quality_score=weather_data.get("data_quality_score", 85.0),
        )

        return weather_record

    def _fetch_nrel_data(self, latitude: float, longitude: float) -> Dict:
        """Fetch data from NREL API."""
        try:
            url = f"{self.base_urls['nrel']}/solar_resource/v1.json"
            params = {
                "api_key": self.settings.nrel_api_key,
                "lat": latitude,
                "lon": longitude
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            return self._parse_nrel_response(data)
        except Exception as e:
            print(f"Error fetching NREL data: {e}")
            return self._generate_simulated_data(latitude, longitude)

    def _fetch_openweathermap_data(self, latitude: float, longitude: float) -> Dict:
        """Fetch data from OpenWeatherMap API."""
        try:
            url = f"{self.base_urls['openweathermap']}/onecall"
            params = {
                "lat": latitude,
                "lon": longitude,
                "appid": self.settings.openweathermap_api_key,
                "units": "metric"
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            return self._parse_openweathermap_response(data)
        except Exception as e:
            print(f"Error fetching OpenWeatherMap data: {e}")
            return self._generate_simulated_data(latitude, longitude)

    def _parse_nrel_response(self, data: Dict) -> Dict:
        """Parse NREL API response."""
        outputs = data.get("outputs", {})
        avg_data = outputs.get("avg", {})

        return {
            "ghi_annual": avg_data.get("ghi", {}).get("annual", 1800),
            "dni_annual": avg_data.get("dni", {}).get("annual", 1600),
            "dhi_annual": avg_data.get("dhi", {}).get("annual", 600),
            "ghi_monthly": avg_data.get("ghi", {}).get("monthly", {}),
            "temp_avg_annual": avg_data.get("temp_air", {}).get("annual", 20),
            "wind_speed_avg": avg_data.get("wind_speed", {}).get("annual", 3.5),
            "data_completeness": 95.0,
            "data_quality_score": 90.0,
        }

    def _parse_openweathermap_response(self, data: Dict) -> Dict:
        """Parse OpenWeatherMap API response."""
        current = data.get("current", {})

        return {
            "temp_avg_annual": current.get("temp", 25),
            "humidity_avg": current.get("humidity", 65),
            "wind_speed_avg": current.get("wind_speed", 3.5),
            "cloud_cover_avg": current.get("clouds", 40),
            "data_completeness": 85.0,
            "data_quality_score": 80.0,
        }

    def _generate_simulated_data(self, latitude: float, longitude: float) -> Dict:
        """Generate simulated weather data based on location."""
        # Approximate GHI based on latitude
        # Generally, GHI decreases as you move away from the equator
        ghi_annual = 2000 - abs(latitude) * 20
        ghi_annual = max(1200, min(2400, ghi_annual))  # Clamp between realistic values

        # Simulate monthly GHI (higher in summer, lower in winter)
        months = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
        ghi_monthly = {}

        for i, month in enumerate(months):
            # Create seasonal variation
            if latitude > 0:  # Northern Hemisphere
                seasonal_factor = 1.0 + 0.3 * (i - 6) / 6 if i < 6 else 1.0 - 0.3 * (i - 6) / 6
            else:  # Southern Hemisphere
                seasonal_factor = 1.0 - 0.3 * (i - 6) / 6 if i < 6 else 1.0 + 0.3 * (i - 6) / 6

            ghi_monthly[month] = round(ghi_annual / 12 * seasonal_factor, 2)

        return {
            "ghi_annual": round(ghi_annual, 2),
            "dni_annual": round(ghi_annual * 0.85, 2),
            "dhi_annual": round(ghi_annual * 0.30, 2),
            "ghi_monthly": ghi_monthly,
            "peak_sun_hours": round(ghi_annual / 365, 2),
            "temp_avg_annual": 25 - abs(latitude) * 0.3,
            "temp_max_annual": 35 - abs(latitude) * 0.2,
            "temp_min_annual": 15 - abs(latitude) * 0.4,
            "precipitation_annual": 800,
            "rainy_days_annual": 60,
            "wind_speed_avg": 3.5,
            "wind_speed_max": 15,
            "humidity_avg": 65,
            "cloud_cover_avg": 40,
            "clear_days_annual": 180,
            "clearness_index": 0.55,
            "sunshine_hours_annual": 2800,
            "optimal_tilt_angle": abs(latitude) * 0.9,
            "climate_zone": self._determine_climate_zone(latitude),
            "data_completeness": 100.0,
            "data_quality_score": 75.0,  # Lower score for simulated data
        }

    def _determine_climate_zone(self, latitude: float) -> str:
        """Determine climate zone based on latitude."""
        abs_lat = abs(latitude)

        if abs_lat < 23.5:
            return "tropical"
        elif abs_lat < 35:
            return "subtropical"
        elif abs_lat < 50:
            return "temperate"
        elif abs_lat < 66.5:
            return "cold"
        else:
            return "polar"

    def calculate_solar_resource_metrics(self, weather_data: WeatherData) -> Dict:
        """
        Calculate solar resource quality metrics.

        Args:
            weather_data: WeatherData instance

        Returns:
            Dictionary with solar resource metrics
        """
        ghi = weather_data.ghi_annual or 1800
        dni = weather_data.dni_annual or 1600

        # Classify solar resource quality
        if ghi > 2000:
            quality = "excellent"
        elif ghi > 1800:
            quality = "very_good"
        elif ghi > 1600:
            quality = "good"
        elif ghi > 1400:
            quality = "fair"
        else:
            quality = "poor"

        return {
            "solar_resource_quality": quality,
            "ghi_annual": ghi,
            "dni_annual": dni,
            "peak_sun_hours": weather_data.peak_sun_hours,
            "clearness_index": weather_data.clearness_index,
            "estimated_capacity_factor": self._estimate_capacity_factor(ghi),
        }

    def _estimate_capacity_factor(self, ghi_annual: float) -> float:
        """
        Estimate capacity factor based on GHI.

        Args:
            ghi_annual: Annual GHI in kWh/m2/year

        Returns:
            Estimated capacity factor (0-1)
        """
        # Typical relationship between GHI and capacity factor
        # This is a simplified model
        cf = (ghi_annual / 8760) * 0.8  # 8760 hours in a year, 80% system efficiency
        return min(0.30, max(0.12, cf))  # Clamp between 12% and 30%
