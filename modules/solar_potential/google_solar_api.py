"""
Google Solar API Integration Module

Provides integration with Google Solar API for solar potential analysis.
"""

import requests
from typing import Dict, Optional, List, Tuple
import logging
from dataclasses import dataclass
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class SolarPanelConfig:
    """Configuration for solar panel analysis"""
    panels_count: int
    yearly_energy_dc_kwh: float
    panel_capacity_watts: float
    panel_height_meters: float
    panel_width_meters: float
    panel_lifetime_years: int


@dataclass
class RoofSegment:
    """Roof segment information"""
    pitch_degrees: float
    azimuth_degrees: float
    area_meters2: float
    center_latitude: float
    center_longitude: float
    stats: Dict[str, float]  # solar flux statistics


@dataclass
class SolarPotentialData:
    """Complete solar potential data from Google Solar API"""
    max_array_panels_count: int
    max_array_area_meters2: float
    max_sunshine_hours_per_year: float
    carbon_offset_factor_kg_per_mwh: float
    panel_configs: List[SolarPanelConfig]
    roof_segments: List[RoofSegment]
    solar_panels_available: bool


class GoogleSolarAPI:
    """
    Google Solar API integration for retrieving solar potential data.

    The Solar API provides detailed information about solar potential
    including roof geometry, solar flux, and energy generation estimates.
    """

    BASE_URL = "https://solar.googleapis.com/v1"

    def __init__(self, api_key: str):
        """
        Initialize Google Solar API client.

        Args:
            api_key: Google Cloud API key with Solar API enabled
        """
        self.api_key = api_key
        self.session = requests.Session()

    def get_building_insights(
        self,
        latitude: float,
        longitude: float,
        required_quality: str = "HIGH"
    ) -> Optional[Dict]:
        """
        Get building insights for a specific location.

        Args:
            latitude: Latitude of the location
            longitude: Longitude of the location
            required_quality: Image quality requirement (LOW, MEDIUM, HIGH)

        Returns:
            Building insights data or None if not available
        """
        url = f"{self.BASE_URL}/buildingInsights:findClosest"

        params = {
            "location.latitude": latitude,
            "location.longitude": longitude,
            "requiredQuality": required_quality,
            "key": self.api_key
        }

        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"No solar data available for location ({latitude}, {longitude})")
                return None
            else:
                logger.error(f"HTTP error getting building insights: {e}")
                raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting building insights: {e}")
            raise

    def get_data_layers(
        self,
        latitude: float,
        longitude: float,
        radius_meters: float = 100.0,
        required_quality: str = "HIGH"
    ) -> Optional[Dict]:
        """
        Get data layers (DSM, RGB, mask, flux) for a location.

        Args:
            latitude: Latitude of the location
            longitude: Longitude of the location
            radius_meters: Radius around the location
            required_quality: Image quality requirement

        Returns:
            Data layers information or None if not available
        """
        url = f"{self.BASE_URL}/dataLayers:get"

        params = {
            "location.latitude": latitude,
            "location.longitude": longitude,
            "radiusMeters": radius_meters,
            "requiredQuality": required_quality,
            "key": self.api_key
        }

        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting data layers: {e}")
            return None

    def parse_solar_potential(self, building_insights: Dict) -> Optional[SolarPotentialData]:
        """
        Parse building insights into structured solar potential data.

        Args:
            building_insights: Raw building insights from API

        Returns:
            Structured solar potential data
        """
        if not building_insights:
            return None

        solar_potential = building_insights.get("solarPotential", {})

        # Parse panel configurations
        panel_configs = []
        for config in solar_potential.get("solarPanelConfigs", []):
            panel_configs.append(SolarPanelConfig(
                panels_count=config.get("panelsCount", 0),
                yearly_energy_dc_kwh=config.get("yearlyEnergyDcKwh", 0.0),
                panel_capacity_watts=config.get("panelCapacityWatts", 0.0),
                panel_height_meters=config.get("panelHeightMeters", 0.0),
                panel_width_meters=config.get("panelWidthMeters", 0.0),
                panel_lifetime_years=config.get("panelLifetimeYears", 25)
            ))

        # Parse roof segments
        roof_segments = []
        for segment in solar_potential.get("roofSegmentStats", []):
            roof_segments.append(RoofSegment(
                pitch_degrees=segment.get("pitchDegrees", 0.0),
                azimuth_degrees=segment.get("azimuthDegrees", 0.0),
                area_meters2=segment.get("areaMeters2", 0.0),
                center_latitude=segment.get("center", {}).get("latitude", 0.0),
                center_longitude=segment.get("center", {}).get("longitude", 0.0),
                stats=segment.get("stats", {})
            ))

        return SolarPotentialData(
            max_array_panels_count=solar_potential.get("maxArrayPanelsCount", 0),
            max_array_area_meters2=solar_potential.get("maxArrayAreaMeters2", 0.0),
            max_sunshine_hours_per_year=solar_potential.get("maxSunshineHoursPerYear", 0.0),
            carbon_offset_factor_kg_per_mwh=solar_potential.get(
                "carbonOffsetFactorKgPerMwh", 0.0
            ),
            panel_configs=panel_configs,
            roof_segments=roof_segments,
            solar_panels_available=bool(panel_configs)
        )

    def get_solar_flux_statistics(
        self,
        latitude: float,
        longitude: float
    ) -> Optional[Dict[str, float]]:
        """
        Get solar flux statistics for a location.

        Args:
            latitude: Latitude of the location
            longitude: Longitude of the location

        Returns:
            Dictionary with solar flux statistics (min, max, mean, stddev)
        """
        insights = self.get_building_insights(latitude, longitude)
        if not insights:
            return None

        solar_potential = insights.get("solarPotential", {})
        whole_roof_stats = solar_potential.get("wholeRoofStats", {})

        return {
            "area_meters2": whole_roof_stats.get("areaMeters2", 0.0),
            "sunlight_hours_per_year": whole_roof_stats.get("sunshineQuantiles", [0])[5] if len(
                whole_roof_stats.get("sunshineQuantiles", [])) > 5 else 0.0,
            "ground_area_meters2": whole_roof_stats.get("groundAreaMeters2", 0.0),
        }

    def calculate_annual_irradiation(
        self,
        roof_segments: List[RoofSegment]
    ) -> float:
        """
        Calculate total annual solar irradiation from roof segments.

        Args:
            roof_segments: List of roof segments with solar flux data

        Returns:
            Annual irradiation in kWh/m²/year
        """
        if not roof_segments:
            return 0.0

        # Weight by area
        total_area = sum(seg.area_meters2 for seg in roof_segments)
        if total_area == 0:
            return 0.0

        weighted_flux = sum(
            seg.stats.get("areaMeters2", 0) *
            seg.stats.get("sunshineQuantiles", [0])[5] if len(
                seg.stats.get("sunshineQuantiles", [])) > 5 else 0
            for seg in roof_segments
        )

        return weighted_flux / total_area if total_area > 0 else 0.0

    def get_optimal_roof_segment(
        self,
        roof_segments: List[RoofSegment]
    ) -> Optional[RoofSegment]:
        """
        Identify the optimal roof segment for solar installation.

        Args:
            roof_segments: List of roof segments

        Returns:
            Best roof segment based on area and solar flux
        """
        if not roof_segments:
            return None

        # Score based on area and sunlight hours
        def score_segment(seg: RoofSegment) -> float:
            sunlight = seg.stats.get("sunshineQuantiles", [0])
            median_sunlight = sunlight[5] if len(sunlight) > 5 else 0
            return seg.area_meters2 * median_sunlight

        return max(roof_segments, key=score_segment)

    def estimate_sunshine_days(
        self,
        max_sunshine_hours_per_year: float
    ) -> int:
        """
        Estimate number of sunshine days per year.

        Args:
            max_sunshine_hours_per_year: Maximum sunshine hours per year

        Returns:
            Estimated number of sunshine days
        """
        # Assuming average of 5-6 sunshine hours per day
        avg_hours_per_day = 5.5
        return int(max_sunshine_hours_per_year / avg_hours_per_day)

    def calculate_peak_sun_hours(
        self,
        annual_irradiation_kwh_m2: float
    ) -> float:
        """
        Calculate Peak Sun Hours (PSH) from annual irradiation.

        PSH is the equivalent number of hours per day when solar irradiance
        averages 1000 W/m² (1 kW/m²).

        Args:
            annual_irradiation_kwh_m2: Annual irradiation in kWh/m²/year

        Returns:
            Peak sun hours per day
        """
        # Convert annual kWh/m² to daily average
        daily_irradiation = annual_irradiation_kwh_m2 / 365

        # PSH = daily irradiation (kWh/m²/day) / 1 kW/m²
        psh = daily_irradiation

        return round(psh, 2)
