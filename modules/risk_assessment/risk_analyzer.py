"""Risk assessment analyzer for solar projects."""

from typing import Dict, Any, List, Optional
import numpy as np
from dataclasses import dataclass


@dataclass
class RiskScore:
    """Risk score data class."""
    category: str
    score: float
    level: str
    weight: float
    weighted_score: float


class RiskAnalyzer:
    """
    Comprehensive risk assessment for solar projects.

    Evaluates earthquake, flood, cyclone, lightning, hailstorm, and landslide risks.
    """

    def __init__(self):
        """Initialize risk analyzer."""
        self.weights = {
            'earthquake': 0.20,
            'flood': 0.20,
            'cyclone': 0.15,
            'lightning': 0.15,
            'hailstorm': 0.15,
            'landslide': 0.15,
        }
        self.risk_scores: Dict[str, RiskScore] = {}
        self.composite_score: float = 0.0
        self.risk_level: str = ""

    def assess_earthquake_risk(
        self,
        seismic_zone: int,
        distance_from_fault_km: float = 100.0,
        soil_type: str = "medium"
    ) -> float:
        """
        Assess earthquake risk (0-10 scale).

        Args:
            seismic_zone: Seismic zone (1-5, IS 1893)
            distance_from_fault_km: Distance from nearest fault line
            soil_type: Soil type (hard, medium, soft)

        Returns:
            Risk score (0-10)
        """
        # Base score from seismic zone
        zone_scores = {1: 1.0, 2: 3.0, 3: 5.0, 4: 7.0, 5: 9.0}
        score = zone_scores.get(seismic_zone, 5.0)

        # Adjust for distance from fault
        if distance_from_fault_km < 10:
            score += 1.0
        elif distance_from_fault_km < 50:
            score += 0.5

        # Adjust for soil type
        soil_factors = {'hard': -0.5, 'medium': 0.0, 'soft': 1.0}
        score += soil_factors.get(soil_type, 0.0)

        return min(10.0, max(0.0, score))

    def assess_flood_risk(
        self,
        elevation_m: float,
        distance_from_water_km: float,
        rainfall_mm_annual: float = 1000.0,
        flood_history: int = 0
    ) -> float:
        """
        Assess flood risk (0-10 scale).

        Args:
            elevation_m: Site elevation
            distance_from_water_km: Distance from water body
            rainfall_mm_annual: Annual rainfall
            flood_history: Number of floods in last 20 years

        Returns:
            Risk score (0-10)
        """
        score = 5.0

        # Elevation factor
        if elevation_m < 5:
            score += 3.0
        elif elevation_m < 20:
            score += 1.5
        elif elevation_m > 100:
            score -= 2.0

        # Distance from water
        if distance_from_water_km < 0.5:
            score += 2.0
        elif distance_from_water_km < 2:
            score += 1.0
        elif distance_from_water_km > 10:
            score -= 1.0

        # Rainfall
        if rainfall_mm_annual > 2500:
            score += 1.5
        elif rainfall_mm_annual < 500:
            score -= 1.0

        # Flood history
        score += min(flood_history * 0.5, 2.0)

        return min(10.0, max(0.0, score))

    def assess_cyclone_risk(
        self,
        distance_from_coast_km: float,
        wind_zone: int = 2,
        cyclone_frequency: int = 0
    ) -> float:
        """
        Assess cyclone risk (0-10 scale).

        Args:
            distance_from_coast_km: Distance from coastline
            wind_zone: Wind zone (IS 875)
            cyclone_frequency: Cyclones in last 20 years

        Returns:
            Risk score (0-10)
        """
        # Base score from distance to coast
        if distance_from_coast_km > 200:
            score = 1.0
        elif distance_from_coast_km > 100:
            score = 3.0
        elif distance_from_coast_km > 50:
            score = 5.0
        elif distance_from_coast_km > 20:
            score = 7.0
        else:
            score = 9.0

        # Wind zone adjustment (IS 875)
        wind_adjustment = {1: -1.0, 2: 0.0, 3: 0.5, 4: 1.0, 5: 1.5, 6: 2.0}
        score += wind_adjustment.get(wind_zone, 0.0)

        # Historical frequency
        score += min(cyclone_frequency * 0.3, 2.0)

        return min(10.0, max(0.0, score))

    def assess_lightning_risk(
        self,
        thunderstorm_days: int = 30,
        elevation_m: float = 0.0,
        terrain: str = "plain"
    ) -> float:
        """
        Assess lightning risk (0-10 scale).

        Args:
            thunderstorm_days: Annual thunderstorm days
            elevation_m: Site elevation
            terrain: Terrain type (plain, hill, mountain)

        Returns:
            Risk score (0-10)
        """
        # Base score from thunderstorm frequency
        if thunderstorm_days > 80:
            score = 8.0
        elif thunderstorm_days > 50:
            score = 6.0
        elif thunderstorm_days > 30:
            score = 4.0
        else:
            score = 2.0

        # Elevation factor
        if elevation_m > 1000:
            score += 2.0
        elif elevation_m > 500:
            score += 1.0

        # Terrain factor
        terrain_factors = {'plain': 0.0, 'hill': 1.0, 'mountain': 2.0}
        score += terrain_factors.get(terrain, 0.0)

        return min(10.0, max(0.0, score))

    def assess_hailstorm_risk(
        self,
        latitude: float,
        elevation_m: float = 0.0,
        hail_days_annual: int = 2
    ) -> float:
        """
        Assess hailstorm risk (0-10 scale).

        Args:
            latitude: Site latitude
            elevation_m: Site elevation
            hail_days_annual: Annual hail days

        Returns:
            Risk score (0-10)
        """
        # Base score from historical hail days
        score = min(hail_days_annual * 1.5, 7.0)

        # Elevation factor (higher elevation = more hail)
        if elevation_m > 1500:
            score += 2.0
        elif elevation_m > 800:
            score += 1.0

        # Latitude factor (temperate regions have more hail)
        abs_lat = abs(latitude)
        if 25 <= abs_lat <= 45:
            score += 1.5
        elif 15 <= abs_lat < 25 or 45 < abs_lat <= 60:
            score += 0.5

        return min(10.0, max(0.0, score))

    def assess_landslide_risk(
        self,
        slope_degree: float,
        soil_type: str = "stable",
        rainfall_mm_annual: float = 1000.0,
        vegetation_cover: float = 0.5
    ) -> float:
        """
        Assess landslide risk (0-10 scale).

        Args:
            slope_degree: Terrain slope
            soil_type: Soil type (stable, moderate, unstable)
            rainfall_mm_annual: Annual rainfall
            vegetation_cover: Vegetation coverage (0-1)

        Returns:
            Risk score (0-10)
        """
        # Base score from slope
        if slope_degree < 5:
            score = 0.5
        elif slope_degree < 15:
            score = 2.0
        elif slope_degree < 25:
            score = 4.0
        elif slope_degree < 35:
            score = 6.0
        else:
            score = 8.0

        # Soil type factor
        soil_factors = {'stable': -1.0, 'moderate': 0.0, 'unstable': 2.0}
        score += soil_factors.get(soil_type, 0.0)

        # Rainfall factor
        if rainfall_mm_annual > 2000:
            score += 2.0
        elif rainfall_mm_annual > 1500:
            score += 1.0

        # Vegetation factor (more vegetation = less risk)
        score -= vegetation_cover * 2.0

        return min(10.0, max(0.0, score))

    def calculate_composite_risk(
        self,
        individual_scores: Dict[str, float],
        weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Calculate composite risk score.

        Args:
            individual_scores: Dictionary of risk scores by category
            weights: Custom weights (optional)

        Returns:
            Dictionary with composite risk analysis
        """
        if weights is None:
            weights = self.weights

        # Calculate weighted scores
        weighted_total = 0.0
        risk_scores = []

        for category, score in individual_scores.items():
            weight = weights.get(category, 0.0)
            weighted_score = score * weight

            level = self._get_risk_level(score)

            risk_score = RiskScore(
                category=category,
                score=score,
                level=level,
                weight=weight,
                weighted_score=weighted_score
            )
            risk_scores.append(risk_score)
            self.risk_scores[category] = risk_score
            weighted_total += weighted_score

        # Overall risk level
        self.composite_score = weighted_total
        self.risk_level = self._get_risk_level(weighted_total)

        return {
            'composite_score': weighted_total,
            'risk_level': self.risk_level,
            'individual_scores': {
                cat: {
                    'score': rs.score,
                    'level': rs.level,
                    'weight': rs.weight,
                    'weighted_score': rs.weighted_score
                }
                for cat, rs in self.risk_scores.items()
            },
            'highest_risk': max(
                self.risk_scores.items(),
                key=lambda x: x[1].score
            )[0] if self.risk_scores else None,
        }

    def _get_risk_level(self, score: float) -> str:
        """
        Determine risk level from score.

        Args:
            score: Risk score (0-10)

        Returns:
            Risk level (low, medium, high)
        """
        if score < 3.0:
            return "low"
        elif score < 6.0:
            return "medium"
        else:
            return "high"

    def get_risk_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive risk summary.

        Returns:
            Risk summary dictionary
        """
        return {
            'composite_score': self.composite_score,
            'risk_level': self.risk_level,
            'risk_scores': {
                cat: {
                    'score': rs.score,
                    'level': rs.level,
                    'weighted_score': rs.weighted_score
                }
                for cat, rs in self.risk_scores.items()
            },
            'weights': self.weights,
        }

    def assess_all_risks(
        self,
        latitude: float,
        longitude: float,
        elevation_m: float,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Perform comprehensive risk assessment.

        Args:
            latitude: Site latitude
            longitude: Site longitude
            elevation_m: Site elevation
            **kwargs: Additional parameters for specific risk assessments

        Returns:
            Complete risk assessment
        """
        # Default values
        seismic_zone = kwargs.get('seismic_zone', 3)
        distance_from_coast_km = kwargs.get('distance_from_coast_km', 200)
        rainfall_mm_annual = kwargs.get('rainfall_mm_annual', 1000)
        slope_degree = kwargs.get('slope_degree', 5)

        # Assess individual risks
        individual_scores = {
            'earthquake': self.assess_earthquake_risk(
                seismic_zone,
                kwargs.get('distance_from_fault_km', 100),
                kwargs.get('soil_type', 'medium')
            ),
            'flood': self.assess_flood_risk(
                elevation_m,
                kwargs.get('distance_from_water_km', 10),
                rainfall_mm_annual,
                kwargs.get('flood_history', 0)
            ),
            'cyclone': self.assess_cyclone_risk(
                distance_from_coast_km,
                kwargs.get('wind_zone', 2),
                kwargs.get('cyclone_frequency', 0)
            ),
            'lightning': self.assess_lightning_risk(
                kwargs.get('thunderstorm_days', 30),
                elevation_m,
                kwargs.get('terrain', 'plain')
            ),
            'hailstorm': self.assess_hailstorm_risk(
                latitude,
                elevation_m,
                kwargs.get('hail_days_annual', 2)
            ),
            'landslide': self.assess_landslide_risk(
                slope_degree,
                kwargs.get('soil_type', 'stable'),
                rainfall_mm_annual,
                kwargs.get('vegetation_cover', 0.5)
            ),
        }

        # Calculate composite risk
        composite_result = self.calculate_composite_risk(individual_scores)

        return composite_result
