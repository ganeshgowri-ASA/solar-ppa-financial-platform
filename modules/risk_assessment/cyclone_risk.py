"""
Cyclone/Hurricane Risk Assessment Module

Evaluates tropical cyclone risk based on:
- Coastal proximity and exposure
- Historical cyclone tracks and frequency
- Wind speed categories (Saffir-Simpson scale)
- Regional cyclone climatology
- Seasonal patterns
- Terrain and topographic protection
"""

from typing import Dict, Optional, Tuple, List
from dataclasses import dataclass
from enum import Enum
import math


class CycloneCategory(Enum):
    """Cyclone intensity categories (Saffir-Simpson scale)"""
    NONE = 0           # No cyclone risk
    TROPICAL_STORM = 1 # 63-118 km/h
    CATEGORY_1 = 2     # 119-153 km/h
    CATEGORY_2 = 3     # 154-177 km/h
    CATEGORY_3 = 4     # 178-208 km/h
    CATEGORY_4 = 5     # 209-251 km/h
    CATEGORY_5 = 6     # > 251 km/h


class CycloneZone(Enum):
    """Cyclone risk zones"""
    NO_RISK = 0
    LOW = 1
    MODERATE = 2
    HIGH = 3
    VERY_HIGH = 4


@dataclass
class CycloneData:
    """Cyclone risk data for a location"""
    distance_to_coast_km: float
    zone: CycloneZone
    max_wind_speed_kmh: float
    historical_events_50yr: int
    average_frequency_per_year: float
    primary_season_months: List[str]
    data_source: str = "calculated"


class CycloneRiskAssessor:
    """
    Cyclone/Hurricane risk assessment based on coastal proximity and historical data

    Risk Scoring (0-10 scale):
    - Inland > 200km: 0-2 (Very Low)
    - 100-200km from coast: 2-4 (Low)
    - 50-100km from coast: 4-6 (Moderate)
    - 20-50km from coast: 6-8 (High)
    - < 20km from coast: 8-10 (Very High)

    Factors considered:
    - Distance from coastline
    - Historical cyclone frequency
    - Maximum observed wind speeds
    - Seasonal vulnerability
    - Regional climatology
    - Terrain shielding effects
    """

    # Cyclone-prone coastal regions database
    # Format: (lat_min, lat_max, lon_min, lon_max, zone, avg_frequency, max_wind, season, description)
    CYCLONE_PRONE_REGIONS = [
        # India - Bay of Bengal (Very High Risk)
        (10.0, 22.0, 80.0, 90.0, CycloneZone.VERY_HIGH, 4.0, 220, ["Oct", "Nov", "Apr", "May"],
         "Bay of Bengal - High cyclone frequency"),
        (20.0, 24.0, 87.0, 92.0, CycloneZone.VERY_HIGH, 3.5, 200, ["Oct", "Nov", "May"],
         "West Bengal/Bangladesh coast"),
        (15.0, 20.0, 82.0, 87.0, CycloneZone.HIGH, 2.5, 190, ["Oct", "Nov", "May"],
         "Andhra Pradesh/Odisha coast"),

        # India - Arabian Sea (Moderate to High Risk)
        (8.0, 23.0, 68.0, 77.0, CycloneZone.MODERATE, 1.5, 150, ["May", "Jun", "Oct", "Nov"],
         "Arabian Sea - Western India coast"),
        (20.0, 23.0, 68.0, 72.0, CycloneZone.HIGH, 2.0, 180, ["May", "Jun", "Oct"],
         "Gujarat coast"),

        # USA - Atlantic Hurricane Belt (Very High Risk)
        (24.0, 31.0, -85.0, -80.0, CycloneZone.VERY_HIGH, 2.0, 250, ["Aug", "Sep", "Oct"],
         "Florida - Atlantic coast"),
        (25.0, 30.0, -98.0, -88.0, CycloneZone.VERY_HIGH, 2.5, 240, ["Aug", "Sep", "Oct"],
         "Gulf Coast - Texas to Louisiana"),
        (32.0, 36.0, -80.0, -75.0, CycloneZone.HIGH, 1.5, 200, ["Aug", "Sep", "Oct"],
         "Carolinas coast"),

        # Western Pacific (Typhoon Belt) - Very High Risk
        (10.0, 25.0, 115.0, 130.0, CycloneZone.VERY_HIGH, 15.0, 280, ["Jun", "Jul", "Aug", "Sep", "Oct"],
         "Philippines typhoon belt"),
        (20.0, 40.0, 125.0, 145.0, CycloneZone.VERY_HIGH, 12.0, 270, ["Jul", "Aug", "Sep", "Oct"],
         "Japan/Taiwan typhoon belt"),

        # Australia (Cyclone Belt)
        (-25.0, -10.0, 110.0, 155.0, CycloneZone.HIGH, 5.0, 220, ["Jan", "Feb", "Mar"],
         "Northern Australia cyclone belt"),

        # Caribbean
        (10.0, 25.0, -90.0, -60.0, CycloneZone.VERY_HIGH, 3.0, 260, ["Aug", "Sep", "Oct"],
         "Caribbean hurricane belt"),
    ]

    # Distance-based risk scoring (km from coast)
    DISTANCE_RISK_PROFILE = [
        (0, 10, 10.0),      # Direct coastal exposure
        (10, 20, 8.5),      # Very close to coast
        (20, 50, 7.0),      # Close to coast
        (50, 100, 5.0),     # Moderate distance
        (100, 200, 3.0),    # Inland
        (200, 300, 1.5),    # Far inland
        (300, 10000, 0.5),  # Very far inland
    ]

    def __init__(self):
        """Initialize Cyclone Risk Assessor"""
        self._cache = {}

    def calculate_distance_to_coast(self, latitude: float, longitude: float) -> float:
        """
        Calculate approximate distance to nearest coastline

        Args:
            latitude: Location latitude
            longitude: Location longitude

        Returns:
            Distance to coast in kilometers
        """
        # Simplified coastal distance calculation
        # In production, use actual coastline database (GSHHG, Natural Earth, etc.)

        # Check if in known cyclone regions
        for lat_min, lat_max, lon_min, lon_max, zone, freq, wind, season, desc in self.CYCLONE_PRONE_REGIONS:
            if lat_min <= latitude <= lat_max and lon_min <= longitude <= lon_max:
                # Assume coastal region if in cyclone zone
                # Rough estimation: distance from region boundary
                lat_center = (lat_min + lat_max) / 2
                lon_center = (lon_min + lon_max) / 2

                # Calculate approximate distance (simplified)
                lat_dist = abs(latitude - lat_center) * 111  # km per degree latitude
                lon_dist = abs(longitude - lon_center) * 111 * math.cos(math.radians(latitude))

                return math.sqrt(lat_dist**2 + lon_dist**2) * 0.3  # Factor for coastal proximity

        # Default: far from cyclone-prone coast
        return 300.0

    def get_regional_cyclone_data(
        self,
        latitude: float,
        longitude: float
    ) -> Tuple[CycloneZone, float, float, List[str], str]:
        """
        Get regional cyclone climatology data

        Args:
            latitude: Location latitude
            longitude: Location longitude

        Returns:
            Tuple of (zone, frequency, max_wind, season_months, description)
        """
        for lat_min, lat_max, lon_min, lon_max, zone, freq, wind, season, desc in self.CYCLONE_PRONE_REGIONS:
            if lat_min <= latitude <= lat_max and lon_min <= longitude <= lon_max:
                return zone, freq, wind, season, desc

        # Default: no cyclone risk
        return CycloneZone.NO_RISK, 0.0, 0.0, [], "No cyclone risk region"

    def calculate_risk_score(
        self,
        latitude: float,
        longitude: float,
        distance_to_coast_km: Optional[float] = None,
        historical_events: Optional[int] = None
    ) -> Tuple[float, CycloneData]:
        """
        Calculate cyclone risk score

        Args:
            latitude: Location latitude
            longitude: Location longitude
            distance_to_coast_km: Distance to coast (if known)
            historical_events: Number of historical cyclone events in 50 years

        Returns:
            Tuple of (risk_score, cyclone_data)
        """
        # Get distance to coast
        if distance_to_coast_km is None:
            distance_to_coast_km = self.calculate_distance_to_coast(latitude, longitude)

        # Get regional cyclone data
        zone, frequency, max_wind, season, description = self.get_regional_cyclone_data(
            latitude, longitude
        )

        # Calculate base risk from distance to coast
        base_risk = 0.0
        for dist_min, dist_max, risk in self.DISTANCE_RISK_PROFILE:
            if dist_min <= distance_to_coast_km < dist_max:
                base_risk = risk
                break

        # Apply regional zone factor
        zone_multiplier = {
            CycloneZone.NO_RISK: 0.0,
            CycloneZone.LOW: 0.3,
            CycloneZone.MODERATE: 0.6,
            CycloneZone.HIGH: 0.85,
            CycloneZone.VERY_HIGH: 1.0
        }.get(zone, 0.3)

        # Calculate risk score
        risk_score = base_risk * zone_multiplier

        # Adjust for historical frequency
        if frequency > 2.0:
            risk_score += (frequency - 2.0) * 0.3

        # Adjust for maximum wind speed
        if max_wind > 180:
            risk_score += (max_wind - 180) / 100 * 1.0

        # Apply terrain shielding factor (rough approximation)
        if distance_to_coast_km > 50:
            # Inland locations have terrain shielding
            shielding_factor = 1.0 - min(0.5, (distance_to_coast_km - 50) / 200)
            risk_score *= shielding_factor

        # Clamp to 0-10 range
        risk_score = min(10.0, max(0.0, risk_score))

        # Determine historical events if not provided
        if historical_events is None:
            historical_events = int(frequency * 50) if frequency > 0 else 0

        # Create cyclone data object
        cyclone_data = CycloneData(
            distance_to_coast_km=distance_to_coast_km,
            zone=zone,
            max_wind_speed_kmh=max_wind,
            historical_events_50yr=historical_events,
            average_frequency_per_year=frequency,
            primary_season_months=season,
            data_source="regional_database"
        )

        return risk_score, cyclone_data

    def assess_risk(
        self,
        latitude: float,
        longitude: float,
        distance_to_coast_km: Optional[float] = None,
        historical_events: Optional[int] = None
    ) -> Dict:
        """
        Perform complete cyclone risk assessment

        Args:
            latitude: Location latitude
            longitude: Location longitude
            distance_to_coast_km: Distance to coast
            historical_events: Number of historical cyclone events

        Returns:
            Dictionary with risk assessment results
        """
        risk_score, cyclone_data = self.calculate_risk_score(
            latitude, longitude, distance_to_coast_km, historical_events
        )

        # Determine confidence
        confidence = 0.8
        if distance_to_coast_km is not None:
            confidence += 0.1
        if historical_events is not None:
            confidence += 0.1

        # Generate risk description
        if risk_score < 2:
            risk_level = "Very Low"
            description = "Minimal cyclone risk. Standard wind load design sufficient."
        elif risk_score < 4:
            risk_level = "Low"
            description = "Low cyclone risk. Basic wind-resistant design recommended."
        elif risk_score < 6:
            risk_level = "Moderate"
            description = "Moderate cyclone risk. Enhanced wind load design required."
        elif risk_score < 8:
            risk_level = "High"
            description = "High cyclone risk. Cyclone-resistant design mandatory."
        else:
            risk_level = "Very High"
            description = "Very high cyclone risk. Advanced cyclone engineering essential."

        # Get wind speed category
        if cyclone_data.max_wind_speed_kmh < 63:
            wind_category = "Below tropical storm"
        elif cyclone_data.max_wind_speed_kmh < 118:
            wind_category = "Tropical Storm"
        elif cyclone_data.max_wind_speed_kmh < 153:
            wind_category = "Category 1"
        elif cyclone_data.max_wind_speed_kmh < 177:
            wind_category = "Category 2"
        elif cyclone_data.max_wind_speed_kmh < 208:
            wind_category = "Category 3"
        elif cyclone_data.max_wind_speed_kmh < 251:
            wind_category = "Category 4"
        else:
            wind_category = "Category 5"

        return {
            "risk_score": round(risk_score, 2),
            "risk_level": risk_level,
            "description": description,
            "confidence": confidence,
            "cyclone_zone": cyclone_data.zone.name,
            "distance_to_coast_km": round(cyclone_data.distance_to_coast_km, 1),
            "max_wind_speed_kmh": cyclone_data.max_wind_speed_kmh,
            "wind_category": wind_category,
            "historical_events_50yr": cyclone_data.historical_events_50yr,
            "average_frequency_per_year": round(cyclone_data.average_frequency_per_year, 2),
            "primary_season": ", ".join(cyclone_data.primary_season_months) if cyclone_data.primary_season_months else "None",
            "location": {
                "latitude": latitude,
                "longitude": longitude
            }
        }

    def get_design_recommendations(self, risk_score: float, cyclone_data: CycloneData) -> list:
        """
        Get cyclone-specific design recommendations

        Args:
            risk_score: Calculated risk score
            cyclone_data: Cyclone data for location

        Returns:
            List of design recommendations
        """
        recommendations = []

        if risk_score < 4:
            recommendations.extend([
                "Standard wind load design per IS 875 (Part 3) or ASCE 7",
                "Basic wind speed: 33-39 m/s design",
                "Regular mounting structure connections"
            ])
        elif risk_score < 6:
            recommendations.extend([
                "Enhanced wind load design for 39-47 m/s",
                "Use stainless steel or hot-dip galvanized fasteners",
                "Aerodynamic module mounting configuration",
                "Secure all cable trays and conduits",
                "Regular inspection protocol during cyclone season"
            ])
        elif risk_score < 8:
            recommendations.extend([
                "Cyclone-resistant design for 47-55 m/s winds",
                "Heavy-duty ground mounting with deep foundations",
                "Wind tunnel testing for large installations",
                "Redundant structural connections (bolted + welded)",
                "Aerodynamic edge treatments and wind deflectors",
                "Breakaway panels for pressure relief",
                "Rapid shutdown and securing procedures",
                "Module mounting with aerodynamic cleats",
                "Stow position capability for tracking systems"
            ])
        else:
            recommendations.extend([
                "Advanced cyclone engineering for 55+ m/s winds",
                "Certified cyclone-resistant design per AS/NZS 1170.2",
                "Deep pile foundations with seismic-grade connections",
                "Full CFD (Computational Fluid Dynamics) analysis",
                "Low-profile mounting to reduce wind loading",
                "Impact-resistant glazing (hail + debris)",
                "Automated stow systems with backup power",
                "Underground cable routing where possible",
                "Cyclone shelters for critical equipment",
                "Comprehensive insurance coverage",
                "Emergency response and recovery plan",
                "Post-cyclone structural inspection protocol"
            ])

        # Wind speed specific
        if cyclone_data.max_wind_speed_kmh > 180:
            recommendations.append(
                f"Maximum winds {cyclone_data.max_wind_speed_kmh} km/h (Category 3+) - "
                "consider site relocation or underground installation"
            )

        # Frequency specific
        if cyclone_data.average_frequency_per_year > 2:
            recommendations.append(
                f"High frequency ({cyclone_data.average_frequency_per_year}/year) - "
                "invest in robust protective systems and maintenance schedule"
            )

        # Seasonal
        if cyclone_data.primary_season_months:
            recommendations.append(
                f"Cyclone season: {', '.join(cyclone_data.primary_season_months)} - "
                "schedule maintenance and inspections before season starts"
            )

        return recommendations

    def calculate_design_wind_speed(self, risk_score: float, cyclone_data: CycloneData) -> Dict:
        """
        Calculate design wind speed parameters

        Args:
            risk_score: Risk score
            cyclone_data: Cyclone data

        Returns:
            Dictionary with design wind parameters
        """
        # Basic wind speed (3-second gust at 10m height)
        if risk_score < 2:
            basic_wind_speed = 33  # m/s
        elif risk_score < 4:
            basic_wind_speed = 39
        elif risk_score < 6:
            basic_wind_speed = 44
        elif risk_score < 8:
            basic_wind_speed = 50
        else:
            basic_wind_speed = 55

        # Apply safety factors
        design_wind_speed = basic_wind_speed * 1.2  # Safety factor

        # Calculate design pressure (simplified)
        # P = 0.6 * V^2 (N/m²) where V is in m/s
        design_pressure = 0.6 * design_wind_speed**2

        return {
            "basic_wind_speed_ms": basic_wind_speed,
            "design_wind_speed_ms": round(design_wind_speed, 1),
            "design_wind_speed_kmh": round(design_wind_speed * 3.6, 1),
            "design_pressure_pa": round(design_pressure, 0),
            "design_pressure_kpa": round(design_pressure / 1000, 2),
            "design_code": "IS 875 (Part 3) / ASCE 7 / AS/NZS 1170.2"
        }
