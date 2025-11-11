"""
Flood Risk Assessment Module

Evaluates flood risk based on:
- Elevation above sea level
- Distance from water bodies (rivers, lakes, coastline)
- Historical flood data
- Drainage characteristics
- Monsoon/rainfall patterns
- Topographic factors (slope, watershed)
"""

from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import math


class FloodZone(Enum):
    """Flood zone classifications (based on FEMA and local standards)"""
    MINIMAL = 1      # 0.2% annual chance or less
    MODERATE = 2     # 0.2-1% annual chance
    HIGH = 3         # 1-2% annual chance
    VERY_HIGH = 4    # >2% annual chance
    COASTAL = 5      # Coastal flood hazard


@dataclass
class FloodData:
    """Flood risk data for a location"""
    elevation_m: float
    distance_to_water_km: Optional[float]
    flood_zone: FloodZone
    historical_events: int = 0
    max_flood_depth_m: float = 0.0
    rainfall_mm_annual: float = 0.0
    drainage_quality: str = "unknown"
    data_source: str = "calculated"


class FloodRiskAssessor:
    """
    Flood risk assessment based on elevation and proximity to water bodies

    Risk Scoring (0-10 scale):
    - Elevation > 100m, far from water: 0-2 (Very Low)
    - Elevation 50-100m: 2-4 (Low)
    - Elevation 20-50m, near water: 4-6 (Moderate)
    - Elevation 10-20m, close to water: 6-8 (High)
    - Elevation < 10m, very close to water: 8-10 (Very High)

    Factors considered:
    - Absolute elevation
    - Distance to nearest water body
    - Historical flood events
    - Rainfall patterns
    - Drainage characteristics
    - Coastal proximity
    """

    # Elevation-based base risk scores (meters above sea level)
    ELEVATION_RISK_THRESHOLDS = [
        (0, 5, 9.0),      # 0-5m: Very High
        (5, 10, 8.0),     # 5-10m: High
        (10, 20, 6.0),    # 10-20m: Moderate-High
        (20, 50, 4.0),    # 20-50m: Moderate
        (50, 100, 2.0),   # 50-100m: Low
        (100, 500, 1.0),  # 100-500m: Very Low
        (500, 10000, 0.5) # >500m: Minimal
    ]

    # Distance to water body risk factors (km)
    WATER_PROXIMITY_FACTORS = [
        (0, 0.1, 2.0),    # < 100m: Very high risk
        (0.1, 0.5, 1.5),  # 100-500m: High risk
        (0.5, 1.0, 1.2),  # 0.5-1km: Moderate risk
        (1.0, 5.0, 1.0),  # 1-5km: Normal
        (5.0, 10.0, 0.8), # 5-10km: Reduced risk
        (10.0, 1000, 0.5) # >10km: Low risk
    ]

    # High-risk flood regions database (simplified)
    # Format: (lat_min, lat_max, lon_min, lon_max, risk_multiplier, description)
    FLOOD_PRONE_REGIONS = [
        # India - Major flood zones
        (25.0, 27.0, 85.0, 88.0, 1.5, "Bihar flood plains"),
        (22.0, 26.0, 88.0, 92.0, 1.4, "West Bengal/Ganges delta"),
        (26.0, 28.0, 91.0, 94.0, 1.5, "Assam/Brahmaputra valley"),
        (17.0, 19.0, 80.0, 84.0, 1.3, "Godavari delta"),
        (8.0, 12.0, 75.0, 77.0, 1.3, "Kerala monsoon region"),
        (15.0, 17.0, 73.0, 75.0, 1.2, "Coastal Karnataka/Goa"),

        # International flood zones
        (29.0, 30.5, -95.0, -93.5, 1.4, "Houston/Gulf Coast"),
        (25.0, 26.0, -80.5, -80.0, 1.5, "South Florida"),
        (51.0, 52.0, 4.0, 6.0, 1.3, "Netherlands low-lands"),
    ]

    def __init__(self, elevation_api_available: bool = True):
        """
        Initialize Flood Risk Assessor

        Args:
            elevation_api_available: Whether elevation API is available for queries
        """
        self.elevation_api_available = elevation_api_available
        self._elevation_cache = {}

    def get_elevation(self, latitude: float, longitude: float) -> Optional[float]:
        """
        Get elevation for a location (simplified - would use API in production)

        Args:
            latitude: Location latitude
            longitude: Location longitude

        Returns:
            Elevation in meters (or None if unavailable)
        """
        # Check cache
        cache_key = f"{latitude:.4f},{longitude:.4f}"
        if cache_key in self._elevation_cache:
            return self._elevation_cache[cache_key]

        # Simplified elevation estimation based on known regions
        # In production, use elevation API (SRTM, Open-Elevation, etc.)

        # Coastal regions - low elevation
        if self._is_coastal(latitude, longitude):
            elevation = 5.0
        # Mountain regions - high elevation
        elif self._is_mountainous(latitude, longitude):
            elevation = 500.0
        # Plains - moderate elevation
        else:
            # Rough estimation based on latitude (simplification)
            elevation = abs(latitude) * 2 + 50

        self._elevation_cache[cache_key] = elevation
        return elevation

    def _is_coastal(self, latitude: float, longitude: float) -> bool:
        """Check if location is in coastal region"""
        # Simplified coastal check (would use actual coastline database)
        coastal_regions = [
            (8, 22, 68, 78),    # West coast India
            (8, 20, 78, 88),    # East coast India
            (24, 26, -82, -80), # Florida
            (40, 42, -74, -71), # Northeast US
        ]

        for lat_min, lat_max, lon_min, lon_max in coastal_regions:
            if lat_min <= latitude <= lat_max and lon_min <= longitude <= lon_max:
                return True
        return False

    def _is_mountainous(self, latitude: float, longitude: float) -> bool:
        """Check if location is in mountainous region"""
        # Simplified mountain region check
        mountain_regions = [
            (28, 35, 73, 80),    # Himalayas
            (36, 42, -120, -105),# US Rockies
            (43, 48, 5, 11),     # Alps
        ]

        for lat_min, lat_max, lon_min, lon_max in mountain_regions:
            if lat_min <= latitude <= lat_max and lon_min <= longitude <= lon_max:
                return True
        return False

    def get_regional_flood_factor(self, latitude: float, longitude: float) -> Tuple[float, str]:
        """
        Get regional flood risk multiplier

        Args:
            latitude: Location latitude
            longitude: Location longitude

        Returns:
            Tuple of (multiplier, description)
        """
        for lat_min, lat_max, lon_min, lon_max, multiplier, description in self.FLOOD_PRONE_REGIONS:
            if lat_min <= latitude <= lat_max and lon_min <= longitude <= lon_max:
                return multiplier, description

        return 1.0, "Standard flood risk region"

    def calculate_distance_to_coast(self, latitude: float, longitude: float) -> float:
        """
        Estimate distance to nearest coastline (simplified)

        Args:
            latitude: Location latitude
            longitude: Location longitude

        Returns:
            Approximate distance to coast in km
        """
        # Simplified calculation - would use actual coastline database
        # For now, use a rough approximation

        if self._is_coastal(latitude, longitude):
            return 5.0  # Assume 5km if in coastal zone

        # Rough distance calculation based on known coastal coordinates
        # India coastal approximations
        india_west_coast_lon = 73.0
        india_east_coast_lon = 85.0

        if 8 <= latitude <= 22:
            dist_west = abs(longitude - india_west_coast_lon) * 111  # km per degree
            dist_east = abs(longitude - india_east_coast_lon) * 111
            return min(dist_west, dist_east)

        # Default for non-coastal areas
        return 100.0

    def calculate_risk_score(
        self,
        latitude: float,
        longitude: float,
        elevation_m: Optional[float] = None,
        distance_to_water_km: Optional[float] = None,
        historical_flood_events: int = 0,
        annual_rainfall_mm: float = 1000.0
    ) -> Tuple[float, FloodData]:
        """
        Calculate flood risk score

        Args:
            latitude: Location latitude
            longitude: Location longitude
            elevation_m: Elevation above sea level (if known)
            distance_to_water_km: Distance to nearest water body (if known)
            historical_flood_events: Number of historical flood events
            annual_rainfall_mm: Annual rainfall in millimeters

        Returns:
            Tuple of (risk_score, flood_data)
        """
        # Get elevation
        if elevation_m is None:
            elevation_m = self.get_elevation(latitude, longitude) or 50.0

        # Get base risk from elevation
        base_risk = 3.0
        for elev_min, elev_max, risk in self.ELEVATION_RISK_THRESHOLDS:
            if elev_min <= elevation_m < elev_max:
                base_risk = risk
                break

        # Apply water proximity factor
        if distance_to_water_km is None:
            distance_to_water_km = self.calculate_distance_to_coast(latitude, longitude)

        proximity_factor = 1.0
        for dist_min, dist_max, factor in self.WATER_PROXIMITY_FACTORS:
            if dist_min <= distance_to_water_km < dist_max:
                proximity_factor = factor
                break

        # Get regional flood factor
        regional_factor, regional_desc = self.get_regional_flood_factor(latitude, longitude)

        # Calculate composite risk
        risk_score = base_risk * proximity_factor * regional_factor

        # Adjust for historical events
        if historical_flood_events > 0:
            risk_score += min(2.0, historical_flood_events * 0.3)

        # Adjust for high rainfall
        if annual_rainfall_mm > 2000:
            risk_score += (annual_rainfall_mm - 2000) / 2000 * 1.0

        # Clamp to 0-10 range
        risk_score = min(10.0, max(0.0, risk_score))

        # Determine flood zone
        if risk_score < 2:
            flood_zone = FloodZone.MINIMAL
        elif risk_score < 4:
            flood_zone = FloodZone.MODERATE
        elif risk_score < 7:
            flood_zone = FloodZone.HIGH
        else:
            flood_zone = FloodZone.VERY_HIGH

        # Create flood data object
        flood_data = FloodData(
            elevation_m=elevation_m,
            distance_to_water_km=distance_to_water_km,
            flood_zone=flood_zone,
            historical_events=historical_flood_events,
            rainfall_mm_annual=annual_rainfall_mm,
            data_source="calculated"
        )

        return risk_score, flood_data

    def assess_risk(
        self,
        latitude: float,
        longitude: float,
        elevation_m: Optional[float] = None,
        distance_to_water_km: Optional[float] = None,
        historical_flood_events: int = 0,
        annual_rainfall_mm: float = 1000.0
    ) -> Dict:
        """
        Perform complete flood risk assessment

        Args:
            latitude: Location latitude
            longitude: Location longitude
            elevation_m: Elevation above sea level
            distance_to_water_km: Distance to nearest water body
            historical_flood_events: Number of historical flood events
            annual_rainfall_mm: Annual rainfall

        Returns:
            Dictionary with risk assessment results
        """
        risk_score, flood_data = self.calculate_risk_score(
            latitude, longitude, elevation_m, distance_to_water_km,
            historical_flood_events, annual_rainfall_mm
        )

        # Determine confidence based on data availability
        confidence = 0.7  # Base confidence
        if elevation_m is not None:
            confidence += 0.1
        if distance_to_water_km is not None:
            confidence += 0.1
        if historical_flood_events > 0:
            confidence += 0.1

        # Generate risk description
        if risk_score < 2:
            risk_level = "Very Low"
            description = "Minimal flood risk. Elevated location with good drainage expected."
        elif risk_score < 4:
            risk_level = "Low"
            description = "Low flood risk. Basic drainage measures recommended."
        elif risk_score < 6:
            risk_level = "Moderate"
            description = "Moderate flood risk. Enhanced drainage and waterproofing required."
        elif risk_score < 8:
            risk_level = "High"
            description = "High flood risk. Significant elevation or flood protection measures needed."
        else:
            risk_level = "Very High"
            description = "Very high flood risk. Extensive flood mitigation essential or site reconsideration."

        regional_factor, regional_desc = self.get_regional_flood_factor(latitude, longitude)

        return {
            "risk_score": round(risk_score, 2),
            "risk_level": risk_level,
            "description": description,
            "confidence": confidence,
            "flood_zone": flood_data.flood_zone.name,
            "elevation_m": round(flood_data.elevation_m, 1),
            "distance_to_water_km": round(flood_data.distance_to_water_km, 2) if flood_data.distance_to_water_km else None,
            "historical_events": historical_flood_events,
            "annual_rainfall_mm": annual_rainfall_mm,
            "regional_factor": regional_factor,
            "regional_description": regional_desc,
            "location": {
                "latitude": latitude,
                "longitude": longitude
            }
        }

    def get_mitigation_recommendations(self, risk_score: float, flood_data: FloodData) -> list:
        """
        Get flood-specific mitigation recommendations

        Args:
            risk_score: Calculated risk score
            flood_data: Flood data for location

        Returns:
            List of mitigation recommendations
        """
        recommendations = []

        if risk_score < 4:
            recommendations.extend([
                "Basic site grading for drainage",
                "Standard cable glands and connectors",
                "Ground-level installation acceptable"
            ])
        elif risk_score < 6:
            recommendations.extend([
                "Elevate electrical equipment 0.5-1m above ground",
                "Install proper drainage channels and French drains",
                "Use IP67-rated inverters and combiner boxes",
                "Waterproof all underground cable conduits",
                "Grade site with 2-3% slope for runoff"
            ])
        elif risk_score < 8:
            recommendations.extend([
                "Elevate all equipment 1-2m above ground (flood platform)",
                "Install flood barriers or berms around critical equipment",
                "Use IP68-rated equipment with waterproof enclosures",
                "Implement comprehensive drainage system with pumps",
                "Consider elevated racking or ground clearance > 1m",
                "Install flood sensors and automatic shutdown systems",
                "Create flood emergency response plan"
            ])
        else:
            recommendations.extend([
                "Seriously reconsider site location if possible",
                "Elevate entire facility 2-3m above maximum flood level",
                "Install flood walls or levees around perimeter",
                "Use floating or amphibious mounting systems (if applicable)",
                "Underground equipment bunkers with waterproof sealing",
                "Automatic flood detection and equipment protection",
                "Comprehensive flood insurance coverage",
                "Regular flood risk monitoring and updates",
                "Emergency power isolation and grounding protection"
            ])

        # Elevation-specific
        if flood_data.elevation_m < 10:
            recommendations.append(
                f"Very low elevation ({flood_data.elevation_m}m) - consider site fill or elevation"
            )

        # Rainfall-specific
        if flood_data.rainfall_mm_annual > 2500:
            recommendations.append(
                f"High rainfall region ({flood_data.rainfall_mm_annual}mm/year) - enhanced drainage critical"
            )

        return recommendations
