"""
Earthquake Risk Assessment Module

Evaluates seismic risk based on:
- Seismic zone classification (USGS, IMD, or local standards)
- Historical earthquake data
- Peak Ground Acceleration (PGA) values
- Distance from fault lines
- Soil amplification factors
"""

from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import json
import math


class SeismicZone(Enum):
    """Seismic zone classifications (based on Indian standards and international equivalents)"""
    ZONE_I = 1      # Very Low seismicity (not in India)
    ZONE_II = 2     # Low seismicity
    ZONE_III = 3    # Moderate seismicity
    ZONE_IV = 4     # High seismicity
    ZONE_V = 5      # Very High seismicity


@dataclass
class SeismicData:
    """Seismic data for a location"""
    zone: SeismicZone
    pga: float  # Peak Ground Acceleration in g
    distance_to_fault: Optional[float] = None  # km
    soil_type: str = "unknown"
    historical_events: int = 0
    max_magnitude: float = 0.0
    data_source: str = "calculated"


class EarthquakeRiskAssessor:
    """
    Earthquake risk assessment based on seismic zone analysis

    Risk Scoring (0-10 scale):
    - Zone I: 0-2 (Very Low)
    - Zone II: 2-4 (Low)
    - Zone III: 4-6 (Moderate)
    - Zone IV: 6-8 (High)
    - Zone V: 8-10 (Very High)

    Factors considered:
    - Base seismic zone
    - Peak Ground Acceleration (PGA)
    - Proximity to fault lines
    - Soil amplification
    - Historical seismic activity
    """

    # Zone-based risk scores
    ZONE_BASE_SCORES = {
        SeismicZone.ZONE_I: 1.0,
        SeismicZone.ZONE_II: 3.0,
        SeismicZone.ZONE_III: 5.0,
        SeismicZone.ZONE_IV: 7.0,
        SeismicZone.ZONE_V: 9.0
    }

    # Soil amplification factors
    SOIL_AMPLIFICATION = {
        "rock": 0.8,
        "hard_soil": 1.0,
        "medium_soil": 1.2,
        "soft_soil": 1.5,
        "very_soft_soil": 2.0,
        "unknown": 1.0
    }

    # Simplified seismic zone data for major regions (lat, lon ranges)
    # Format: (lat_min, lat_max, lon_min, lon_max, zone)
    SEISMIC_ZONES_DATABASE = [
        # India - Zone V (Very High)
        (23.0, 29.0, 88.0, 97.5, SeismicZone.ZONE_V),     # Northeast India
        (32.0, 37.0, 73.0, 77.0, SeismicZone.ZONE_V),     # Kashmir/Himachal
        (28.0, 31.0, 77.0, 80.0, SeismicZone.ZONE_V),     # Uttarakhand

        # India - Zone IV (High)
        (20.0, 28.0, 68.0, 74.0, SeismicZone.ZONE_IV),    # Gujarat/Rajasthan
        (10.0, 13.0, 92.0, 94.0, SeismicZone.ZONE_IV),    # Andaman & Nicobar
        (26.0, 28.5, 84.0, 88.5, SeismicZone.ZONE_IV),    # Bihar/North Bengal

        # India - Zone III (Moderate)
        (18.0, 24.0, 72.5, 77.0, SeismicZone.ZONE_III),   # Maharashtra
        (28.0, 32.0, 75.0, 79.0, SeismicZone.ZONE_III),   # Delhi/Haryana/Punjab
        (11.0, 17.0, 74.0, 80.0, SeismicZone.ZONE_III),   # Karnataka/Goa

        # India - Zone II (Low)
        (8.0, 20.0, 75.0, 85.0, SeismicZone.ZONE_II),     # Southern Peninsula
        (21.0, 26.0, 78.0, 88.0, SeismicZone.ZONE_II),    # Central India

        # Other high-risk global regions
        (32.0, 42.0, -125.0, -114.0, SeismicZone.ZONE_V), # California
        (35.0, 41.0, 138.0, 143.0, SeismicZone.ZONE_V),   # Japan
        (-45.0, -34.0, 166.0, 179.0, SeismicZone.ZONE_V), # New Zealand
        (36.0, 42.0, 26.0, 45.0, SeismicZone.ZONE_IV),    # Turkey/Greece
    ]

    def __init__(self, custom_zones: Optional[list] = None):
        """
        Initialize Earthquake Risk Assessor

        Args:
            custom_zones: Optional custom seismic zone database
        """
        self.zones_database = custom_zones or self.SEISMIC_ZONES_DATABASE

    def get_seismic_zone(self, latitude: float, longitude: float) -> SeismicZone:
        """
        Determine seismic zone for a location

        Args:
            latitude: Location latitude
            longitude: Location longitude

        Returns:
            SeismicZone classification
        """
        # Check against database
        for lat_min, lat_max, lon_min, lon_max, zone in self.zones_database:
            if lat_min <= latitude <= lat_max and lon_min <= longitude <= lon_max:
                return zone

        # Default to Zone II if no match found
        return SeismicZone.ZONE_II

    def estimate_pga(
        self,
        zone: SeismicZone,
        distance_to_fault: Optional[float] = None
    ) -> float:
        """
        Estimate Peak Ground Acceleration

        Args:
            zone: Seismic zone
            distance_to_fault: Distance to nearest fault line (km)

        Returns:
            PGA value in g (gravitational acceleration)
        """
        # Base PGA values by zone
        base_pga = {
            SeismicZone.ZONE_I: 0.05,
            SeismicZone.ZONE_II: 0.10,
            SeismicZone.ZONE_III: 0.16,
            SeismicZone.ZONE_IV: 0.24,
            SeismicZone.ZONE_V: 0.36
        }

        pga = base_pga.get(zone, 0.10)

        # Adjust for distance to fault
        if distance_to_fault is not None and distance_to_fault < 50:
            # Increase PGA for proximity to fault (inverse square law approximation)
            proximity_factor = 1.0 + (50 - distance_to_fault) / 50 * 0.5
            pga *= proximity_factor

        return round(pga, 3)

    def calculate_risk_score(
        self,
        latitude: float,
        longitude: float,
        distance_to_fault: Optional[float] = None,
        soil_type: str = "unknown",
        custom_zone: Optional[SeismicZone] = None
    ) -> Tuple[float, SeismicData]:
        """
        Calculate earthquake risk score

        Args:
            latitude: Location latitude
            longitude: Location longitude
            distance_to_fault: Distance to nearest fault line (km)
            soil_type: Soil classification
            custom_zone: Optional custom seismic zone override

        Returns:
            Tuple of (risk_score, seismic_data)
        """
        # Determine seismic zone
        zone = custom_zone if custom_zone else self.get_seismic_zone(latitude, longitude)

        # Get base score from zone
        base_score = self.ZONE_BASE_SCORES.get(zone, 3.0)

        # Estimate PGA
        pga = self.estimate_pga(zone, distance_to_fault)

        # Apply soil amplification
        soil_factor = self.SOIL_AMPLIFICATION.get(soil_type.lower(), 1.0)

        # Calculate final score
        risk_score = base_score * soil_factor

        # Additional adjustment for very close fault lines
        if distance_to_fault is not None and distance_to_fault < 10:
            risk_score += 1.0

        # Clamp to 0-10 range
        risk_score = min(10.0, max(0.0, risk_score))

        # Create seismic data object
        seismic_data = SeismicData(
            zone=zone,
            pga=pga,
            distance_to_fault=distance_to_fault,
            soil_type=soil_type,
            data_source="zone_database"
        )

        return risk_score, seismic_data

    def assess_risk(
        self,
        latitude: float,
        longitude: float,
        distance_to_fault: Optional[float] = None,
        soil_type: str = "unknown",
        custom_zone: Optional[SeismicZone] = None
    ) -> Dict:
        """
        Perform complete earthquake risk assessment

        Args:
            latitude: Location latitude
            longitude: Location longitude
            distance_to_fault: Distance to nearest fault line (km)
            soil_type: Soil classification
            custom_zone: Optional custom seismic zone override

        Returns:
            Dictionary with risk assessment results
        """
        risk_score, seismic_data = self.calculate_risk_score(
            latitude, longitude, distance_to_fault, soil_type, custom_zone
        )

        # Determine confidence based on data availability
        confidence = 0.8  # Base confidence
        if distance_to_fault is not None:
            confidence += 0.1
        if soil_type != "unknown":
            confidence += 0.1

        # Generate risk description
        if risk_score < 2:
            risk_level = "Very Low"
            description = "Minimal seismic activity expected. Standard construction practices sufficient."
        elif risk_score < 4:
            risk_level = "Low"
            description = "Low seismic activity. Basic earthquake-resistant design recommended."
        elif risk_score < 6:
            risk_level = "Moderate"
            description = "Moderate seismic activity. Earthquake-resistant design required."
        elif risk_score < 8:
            risk_level = "High"
            description = "High seismic activity. Enhanced seismic protection mandatory."
        else:
            risk_level = "Very High"
            description = "Very high seismic activity. Advanced seismic engineering essential."

        return {
            "risk_score": round(risk_score, 2),
            "risk_level": risk_level,
            "description": description,
            "confidence": confidence,
            "seismic_zone": seismic_data.zone.name,
            "zone_value": seismic_data.zone.value,
            "pga": seismic_data.pga,
            "soil_type": seismic_data.soil_type,
            "soil_amplification": self.SOIL_AMPLIFICATION.get(soil_type.lower(), 1.0),
            "distance_to_fault_km": distance_to_fault,
            "location": {
                "latitude": latitude,
                "longitude": longitude
            }
        }

    def get_design_recommendations(self, risk_score: float, seismic_data: SeismicData) -> list:
        """
        Get earthquake-specific design recommendations

        Args:
            risk_score: Calculated risk score
            seismic_data: Seismic data for location

        Returns:
            List of design recommendations
        """
        recommendations = []

        if risk_score < 4:
            recommendations.extend([
                "Standard foundation design adequate for low seismic zone",
                "Basic wind load considerations sufficient",
                "Regular structural connections acceptable"
            ])
        elif risk_score < 6:
            recommendations.extend([
                "Design per IS 1893 (Part 1) or equivalent seismic code",
                "Use ductile detailing for structural connections",
                "Consider ground motion response spectrum analysis",
                "Implement proper foundation anchoring"
            ])
        elif risk_score < 8:
            recommendations.extend([
                "Mandatory seismic design per IS 1893 (Part 1) or IBC",
                "Base isolation or energy dissipation systems recommended",
                "Use high-strength bolted connections",
                "Conduct site-specific seismic hazard analysis",
                "Consider seismic gaps for large arrays"
            ])
        else:
            recommendations.extend([
                "Advanced seismic engineering required (Zone IV/V design)",
                "Base isolation system highly recommended",
                "Detailed geotechnical investigation mandatory",
                "Use special moment-resisting frame connections",
                "Install seismic sensors and monitoring systems",
                "Consider liquefaction potential assessment",
                "Implement redundant structural systems"
            ])

        # PGA-specific recommendations
        if seismic_data.pga > 0.3:
            recommendations.append(
                f"High PGA ({seismic_data.pga}g) requires enhanced anchorage design"
            )

        # Soil-specific recommendations
        if seismic_data.soil_type in ["soft_soil", "very_soft_soil"]:
            recommendations.extend([
                "Soft soil amplification concern - consider soil improvement",
                "Deep foundation or piling may be required",
                "Site response analysis recommended"
            ])

        return recommendations
