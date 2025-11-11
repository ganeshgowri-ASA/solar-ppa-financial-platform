"""
Lightning Risk Assessment Module

Evaluates lightning strike risk based on:
- Keraunic level (thunderstorm days per year)
- Ground flash density (flashes per km² per year)
- Topographic exposure
- Regional lightning climatology
- IEC 62305 lightning protection standards
- Seasonal patterns
"""

from typing import Dict, Optional, Tuple, List
from dataclasses import dataclass
from enum import Enum
import math


class LightningProtectionLevel(Enum):
    """IEC 62305 Lightning Protection Levels"""
    LPL_IV = 1  # Basic protection
    LPL_III = 2  # Normal protection
    LPL_II = 3   # Enhanced protection
    LPL_I = 4    # Maximum protection


class LightningZone(Enum):
    """Lightning risk zones"""
    VERY_LOW = 1    # < 5 thunderstorm days/year
    LOW = 2         # 5-20 days/year
    MODERATE = 3    # 20-40 days/year
    HIGH = 4        # 40-60 days/year
    VERY_HIGH = 5   # > 60 days/year


@dataclass
class LightningData:
    """Lightning risk data for a location"""
    keraunic_level: float  # Thunderstorm days per year
    ground_flash_density: float  # Flashes per km² per year
    zone: LightningZone
    protection_level: LightningProtectionLevel
    seasonal_peak_months: List[str]
    topographic_factor: float
    data_source: str = "calculated"


class LightningRiskAssessor:
    """
    Lightning risk assessment based on keraunic level and ground flash density

    Risk Scoring (0-10 scale):
    - Keraunic level < 5: 0-2 (Very Low)
    - Keraunic level 5-20: 2-4 (Low)
    - Keraunic level 20-40: 4-6 (Moderate)
    - Keraunic level 40-60: 6-8 (High)
    - Keraunic level > 60: 8-10 (Very High)

    Factors considered:
    - Keraunic level (Td - thunderstorm days per year)
    - Ground flash density (Ng - flashes/km²/year)
    - Topographic exposure (elevation, isolation)
    - Regional lightning climatology
    - Seasonal patterns
    """

    # Regional lightning data
    # Format: (lat_min, lat_max, lon_min, lon_max, keraunic_level, flash_density, peak_months, description)
    LIGHTNING_REGIONS = [
        # India - Very High Risk Regions
        (8.0, 12.0, 75.0, 78.0, 80.0, 8.0, ["Apr", "May", "Jun", "Oct", "Nov"],
         "Kerala - High lightning activity"),
        (12.0, 19.0, 73.0, 80.0, 70.0, 7.0, ["May", "Jun", "Sep", "Oct"],
         "Karnataka/Maharashtra - Significant activity"),
        (23.0, 27.0, 85.0, 90.0, 75.0, 7.5, ["Mar", "Apr", "May", "Jun"],
         "Bihar/Jharkhand - High incidence"),
        (22.0, 28.0, 88.0, 95.0, 90.0, 9.0, ["Mar", "Apr", "May", "Jun"],
         "West Bengal/Bangladesh - Very high"),

        # India - Moderate to High Risk
        (20.0, 28.0, 72.0, 78.0, 50.0, 5.0, ["Jun", "Jul", "Aug", "Sep"],
         "Central India - Moderate to high"),
        (28.0, 32.0, 75.0, 80.0, 40.0, 4.0, ["Jul", "Aug", "Sep"],
         "North India - Moderate"),

        # India - Low Risk
        (8.0, 15.0, 77.0, 80.0, 30.0, 3.0, ["Oct", "Nov", "Dec"],
         "Tamil Nadu - Lower activity"),

        # USA - High Risk Regions
        (25.0, 31.0, -88.0, -80.0, 90.0, 10.0, ["Jun", "Jul", "Aug", "Sep"],
         "Florida - Lightning capital"),
        (30.0, 37.0, -100.0, -85.0, 60.0, 6.0, ["May", "Jun", "Jul", "Aug"],
         "Southern US - High activity"),

        # Southeast Asia - Very High Risk
        (0.0, 10.0, 95.0, 120.0, 120.0, 12.0, ["Mar", "Apr", "May", "Sep", "Oct"],
         "Equatorial Southeast Asia - Extreme"),

        # Africa - High Risk
        (-5.0, 10.0, 20.0, 35.0, 100.0, 10.0, ["All Year"],
         "Equatorial Africa - Very high"),

        # Europe - Low to Moderate
        (40.0, 55.0, -5.0, 20.0, 25.0, 2.5, ["Jun", "Jul", "Aug"],
         "Central/Southern Europe"),
    ]

    # Topographic exposure factors
    EXPOSURE_FACTORS = {
        "isolated_structure": 2.0,      # Isolated, exposed structure
        "hilltop": 1.8,                 # On hilltop or ridge
        "elevated": 1.5,                # Elevated terrain
        "flat_open": 1.2,               # Flat, open area
        "normal": 1.0,                  # Normal terrain
        "valley": 0.8,                  # In valley or depression
        "sheltered": 0.6                # Sheltered by taller structures
    }

    def __init__(self):
        """Initialize Lightning Risk Assessor"""
        pass

    def get_keraunic_level(self, latitude: float, longitude: float) -> Tuple[float, float, List[str], str]:
        """
        Get keraunic level and ground flash density for location

        Args:
            latitude: Location latitude
            longitude: Location longitude

        Returns:
            Tuple of (keraunic_level, flash_density, peak_months, description)
        """
        # Check regional database
        for lat_min, lat_max, lon_min, lon_max, kl, gfd, months, desc in self.LIGHTNING_REGIONS:
            if lat_min <= latitude <= lat_max and lon_min <= longitude <= lon_max:
                return kl, gfd, months, desc

        # Default moderate values if region not found
        # Estimate based on latitude (tropical regions have more lightning)
        abs_lat = abs(latitude)
        if abs_lat < 15:  # Tropical
            return 60.0, 6.0, ["All Year"], "Tropical region (estimated)"
        elif abs_lat < 30:  # Subtropical
            return 40.0, 4.0, ["Summer"], "Subtropical region (estimated)"
        elif abs_lat < 50:  # Temperate
            return 25.0, 2.5, ["Summer"], "Temperate region (estimated)"
        else:  # High latitude
            return 10.0, 1.0, ["Summer"], "High latitude region (estimated)"

    def calculate_ground_flash_density(self, keraunic_level: float) -> float:
        """
        Estimate ground flash density from keraunic level
        Using empirical relationship: Ng = 0.1 * Td (approximate)

        Args:
            keraunic_level: Thunderstorm days per year

        Returns:
            Ground flash density (flashes/km²/year)
        """
        # Empirical relationship (varies by region)
        return keraunic_level * 0.1

    def calculate_risk_score(
        self,
        latitude: float,
        longitude: float,
        keraunic_level: Optional[float] = None,
        ground_flash_density: Optional[float] = None,
        exposure_type: str = "normal",
        structure_height_m: float = 5.0
    ) -> Tuple[float, LightningData]:
        """
        Calculate lightning risk score

        Args:
            latitude: Location latitude
            longitude: Location longitude
            keraunic_level: Thunderstorm days per year (if known)
            ground_flash_density: Ground flash density (if known)
            exposure_type: Topographic exposure type
            structure_height_m: Maximum structure height

        Returns:
            Tuple of (risk_score, lightning_data)
        """
        # Get keraunic level and flash density
        if keraunic_level is None or ground_flash_density is None:
            kl, gfd, peak_months, description = self.get_keraunic_level(latitude, longitude)
            keraunic_level = keraunic_level or kl
            ground_flash_density = ground_flash_density or gfd
        else:
            _, _, peak_months, description = self.get_keraunic_level(latitude, longitude)

        # Calculate base risk from keraunic level
        if keraunic_level < 5:
            base_risk = 1.0
            zone = LightningZone.VERY_LOW
        elif keraunic_level < 20:
            base_risk = 3.0
            zone = LightningZone.LOW
        elif keraunic_level < 40:
            base_risk = 5.0
            zone = LightningZone.MODERATE
        elif keraunic_level < 60:
            base_risk = 7.0
            zone = LightningZone.HIGH
        else:
            base_risk = 9.0
            zone = LightningZone.VERY_HIGH

        # Apply exposure factor
        exposure_factor = self.EXPOSURE_FACTORS.get(exposure_type, 1.0)

        # Apply height factor (taller structures have higher risk)
        if structure_height_m > 10:
            height_factor = 1.0 + (structure_height_m - 10) / 50 * 0.5
        else:
            height_factor = 1.0

        # Calculate final risk score
        risk_score = base_risk * exposure_factor * height_factor

        # Adjust for ground flash density
        if ground_flash_density > 5.0:
            risk_score += (ground_flash_density - 5.0) * 0.2

        # Clamp to 0-10 range
        risk_score = min(10.0, max(0.0, risk_score))

        # Determine IEC 62305 protection level
        if risk_score < 3:
            protection_level = LightningProtectionLevel.LPL_IV
        elif risk_score < 5:
            protection_level = LightningProtectionLevel.LPL_III
        elif risk_score < 7:
            protection_level = LightningProtectionLevel.LPL_II
        else:
            protection_level = LightningProtectionLevel.LPL_I

        # Create lightning data object
        lightning_data = LightningData(
            keraunic_level=keraunic_level,
            ground_flash_density=ground_flash_density,
            zone=zone,
            protection_level=protection_level,
            seasonal_peak_months=peak_months,
            topographic_factor=exposure_factor,
            data_source="regional_database"
        )

        return risk_score, lightning_data

    def assess_risk(
        self,
        latitude: float,
        longitude: float,
        keraunic_level: Optional[float] = None,
        ground_flash_density: Optional[float] = None,
        exposure_type: str = "normal",
        structure_height_m: float = 5.0
    ) -> Dict:
        """
        Perform complete lightning risk assessment

        Args:
            latitude: Location latitude
            longitude: Location longitude
            keraunic_level: Thunderstorm days per year
            ground_flash_density: Ground flash density
            exposure_type: Topographic exposure
            structure_height_m: Maximum structure height

        Returns:
            Dictionary with risk assessment results
        """
        risk_score, lightning_data = self.calculate_risk_score(
            latitude, longitude, keraunic_level, ground_flash_density,
            exposure_type, structure_height_m
        )

        # Determine confidence
        confidence = 0.75
        if keraunic_level is not None:
            confidence += 0.1
        if ground_flash_density is not None:
            confidence += 0.15

        # Generate risk description
        if risk_score < 2:
            risk_level = "Very Low"
            description = "Minimal lightning risk. Basic lightning protection recommended."
        elif risk_score < 4:
            risk_level = "Low"
            description = "Low lightning risk. Standard lightning protection system required."
        elif risk_score < 6:
            risk_level = "Moderate"
            description = "Moderate lightning risk. Enhanced lightning protection per IEC 62305 required."
        elif risk_score < 8:
            risk_level = "High"
            description = "High lightning risk. Comprehensive lightning protection system mandatory."
        else:
            risk_level = "Very High"
            description = "Very high lightning risk. Maximum protection per IEC 62305 LPL I essential."

        return {
            "risk_score": round(risk_score, 2),
            "risk_level": risk_level,
            "description": description,
            "confidence": confidence,
            "lightning_zone": lightning_data.zone.name,
            "keraunic_level": round(lightning_data.keraunic_level, 1),
            "ground_flash_density": round(lightning_data.ground_flash_density, 2),
            "protection_level": lightning_data.protection_level.name,
            "protection_level_description": self._get_lpl_description(lightning_data.protection_level),
            "seasonal_peak": ", ".join(lightning_data.seasonal_peak_months),
            "exposure_type": exposure_type,
            "topographic_factor": lightning_data.topographic_factor,
            "structure_height_m": structure_height_m,
            "location": {
                "latitude": latitude,
                "longitude": longitude
            }
        }

    def _get_lpl_description(self, lpl: LightningProtectionLevel) -> str:
        """Get description for lightning protection level"""
        descriptions = {
            LightningProtectionLevel.LPL_IV: "Basic protection for low-risk areas",
            LightningProtectionLevel.LPL_III: "Normal protection for standard installations",
            LightningProtectionLevel.LPL_II: "Enhanced protection for high-value installations",
            LightningProtectionLevel.LPL_I: "Maximum protection for critical installations"
        }
        return descriptions.get(lpl, "Unknown")

    def get_design_recommendations(self, risk_score: float, lightning_data: LightningData) -> list:
        """
        Get lightning-specific design recommendations

        Args:
            risk_score: Calculated risk score
            lightning_data: Lightning data for location

        Returns:
            List of design recommendations
        """
        recommendations = []

        # Basic recommendations for all levels
        recommendations.append("Implement IEC 62305 compliant lightning protection system")
        recommendations.append("Install SPD (Surge Protection Devices) on all electrical circuits")

        if risk_score < 4:
            recommendations.extend([
                f"Lightning Protection Level: {lightning_data.protection_level.name}",
                "Type 2 SPD on DC side (between strings and inverter)",
                "Type 2 SPD on AC side (inverter output)",
                "Proper grounding system with earth resistance < 10Ω",
                "Bond all metallic structures to ground"
            ])
        elif risk_score < 6:
            recommendations.extend([
                f"Lightning Protection Level: {lightning_data.protection_level.name} (Enhanced)",
                "Type 1+2 combined SPD on DC side",
                "Type 1+2 combined SPD on AC side",
                "Earth resistance < 5Ω",
                "Lightning conductor system (air terminals)",
                "Down conductor system with multiple paths",
                "Equipotential bonding of all systems",
                "Surge arresters on communication lines"
            ])
        elif risk_score < 8:
            recommendations.extend([
                f"Lightning Protection Level: {lightning_data.protection_level.name} (Comprehensive)",
                "Coordinated SPD cascade (Type 1 + Type 2 + Type 3)",
                "ESE (Early Streamer Emission) lightning rods",
                "Meshed air terminal network",
                "Ring earth electrode + earth rods",
                "Earth resistance < 3Ω",
                "Isolated lightning protection system (if possible)",
                "Fiber optic communication cables (galvanic isolation)",
                "Lightning strike counter/recorder",
                "Regular testing and maintenance (annual)"
            ])
        else:
            recommendations.extend([
                f"Lightning Protection Level: {lightning_data.protection_level.name} (Maximum)",
                "Full IEC 62305 LPL I protection system",
                "Multiple ESE air terminals with overlapping coverage",
                "Redundant down conductor system (4+ paths)",
                "Foundation earth electrode + ring + vertical rods",
                "Earth resistance < 2Ω (target < 1Ω)",
                "Completely isolated lightning protection (separate grounding)",
                "Hybrid SPD system with backup protection",
                "Real-time lightning detection system",
                "Automated shutdown on lightning detection",
                "Comprehensive insurance against lightning damage",
                "Quarterly inspection and testing protocol",
                "Lightning event data logging and analysis"
            ])

        # Keraunic level specific
        if lightning_data.keraunic_level > 80:
            recommendations.append(
                f"Very high keraunic level ({lightning_data.keraunic_level} days/year) - "
                "invest in premium protection and monitoring systems"
            )

        # Ground flash density specific
        if lightning_data.ground_flash_density > 8:
            recommendations.append(
                f"High ground flash density ({lightning_data.ground_flash_density} flashes/km²/year) - "
                "consider isolated LPS with separate grounding"
            )

        # Seasonal recommendations
        if lightning_data.seasonal_peak_months:
            recommendations.append(
                f"Peak lightning season: {', '.join(lightning_data.seasonal_peak_months)} - "
                "conduct pre-season system testing and inspections"
            )

        return recommendations

    def calculate_annual_probability(
        self,
        ground_flash_density: float,
        collection_area_m2: float,
        structure_height_m: float = 5.0
    ) -> float:
        """
        Calculate annual probability of direct lightning strike (IEC 62305 method)

        Args:
            ground_flash_density: Ng (flashes/km²/year)
            collection_area_m2: Effective collection area
            structure_height_m: Structure height

        Returns:
            Annual probability of strike
        """
        # IEC 62305-2 formula (simplified)
        # Nd = Ng * Ae * Cd * 10^-6
        # where Ae is collection area and Cd is location factor

        # Collection area factor (includes structure height effect)
        Cd = 1.0  # Isolated structure factor (would vary)

        # Calculate effective collection area (includes height factor)
        # Simplified: Ae ≈ collection_area + perimeter effect from height
        perimeter_effect = structure_height_m * 4 * math.sqrt(collection_area_m2)
        effective_area = collection_area_m2 + perimeter_effect

        # Annual number of dangerous events
        Nd = ground_flash_density * effective_area * Cd * 1e-6

        return round(Nd, 6)
