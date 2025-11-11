"""Risk mitigation recommendations."""

from typing import Dict, List, Any


class MitigationRecommender:
    """Generate risk mitigation recommendations."""

    @staticmethod
    def get_earthquake_mitigation(score: float) -> List[str]:
        """Get earthquake mitigation recommendations."""
        recommendations = []

        if score < 3:
            recommendations.extend([
                "Standard structural design per IS 1893",
                "Regular structural inspections",
            ])
        elif score < 6:
            recommendations.extend([
                "Enhanced structural design for seismic zone",
                "Seismic bracing for mounting structures",
                "Flexible cable management systems",
                "Regular structural integrity assessments",
            ])
        else:
            recommendations.extend([
                "High-grade seismic design per IS 1893",
                "Reinforced foundation systems",
                "Seismic isolation mounts",
                "Emergency shutdown systems",
                "Comprehensive insurance coverage",
            ])

        return recommendations

    @staticmethod
    def get_flood_mitigation(score: float) -> List[str]:
        """Get flood mitigation recommendations."""
        recommendations = []

        if score < 3:
            recommendations.extend([
                "Standard drainage systems",
                "Waterproofing for electrical equipment",
            ])
        elif score < 6:
            recommendations.extend([
                "Elevated mounting structures",
                "Enhanced drainage and water management",
                "Waterproof inverter enclosures (IP65+)",
                "Flood barriers around critical equipment",
            ])
        else:
            recommendations.extend([
                "Significantly elevated installation (>1.5m)",
                "Comprehensive flood protection systems",
                "Submersible equipment where possible",
                "Emergency pumping systems",
                "Flood insurance coverage",
            ])

        return recommendations

    @staticmethod
    def get_cyclone_mitigation(score: float) -> List[str]:
        """Get cyclone mitigation recommendations."""
        recommendations = []

        if score < 3:
            recommendations.extend([
                "Standard wind load design per IS 875",
                "Quality mounting hardware",
            ])
        elif score < 6:
            recommendations.extend([
                "Enhanced wind load design",
                "Aerodynamic mounting systems",
                "Reinforced module frames",
                "Storm shutdown procedures",
            ])
        else:
            recommendations.extend([
                "Cyclone-rated mounting structures",
                "Hurricane clamps and reinforcement",
                "Low-profile installation design",
                "Automatic storm mode activation",
                "Comprehensive wind damage insurance",
            ])

        return recommendations

    @staticmethod
    def get_lightning_mitigation(score: float) -> List[str]:
        """Get lightning mitigation recommendations."""
        recommendations = []

        base_recs = [
            "Lightning protection system per IEC 62305",
            "Surge protection devices (SPD) - Type 1 & 2",
            "Proper grounding system",
        ]

        if score < 3:
            recommendations.extend(base_recs)
        elif score < 6:
            recommendations.extend(base_recs + [
                "Enhanced surge protection (Type 1, 2, & 3)",
                "Multiple grounding points",
                "Lightning risk assessment per IEC 62305-2",
            ])
        else:
            recommendations.extend(base_recs + [
                "Comprehensive lightning protection system",
                "Early streamer emission (ESE) lightning rods",
                "Advanced SPD coordination",
                "Isolated grounding systems",
                "Lightning event monitoring",
            ])

        return recommendations

    @staticmethod
    def get_hailstorm_mitigation(score: float) -> List[str]:
        """Get hailstorm mitigation recommendations."""
        recommendations = []

        if score < 3:
            recommendations.extend([
                "Standard tempered glass modules",
                "Regular visual inspections",
            ])
        elif score < 6:
            recommendations.extend([
                "Impact-resistant glass (≥3.2mm)",
                "Certified hail resistance (IEC 61215)",
                "Hail guards for critical equipment",
            ])
        else:
            recommendations.extend([
                "High-impact resistant modules (≥4mm glass)",
                "Additional protective screens",
                "Hail detection and alert systems",
                "Rapid inspection protocols post-storm",
                "Hail damage insurance",
            ])

        return recommendations

    @staticmethod
    def get_landslide_mitigation(score: float) -> List[str]:
        """Get landslide mitigation recommendations."""
        recommendations = []

        if score < 3:
            recommendations.extend([
                "Standard foundation design",
                "Basic erosion control",
            ])
        elif score < 6:
            recommendations.extend([
                "Reinforced foundation systems",
                "Terracing and retaining walls",
                "Vegetation stabilization",
                "Drainage management",
            ])
        else:
            recommendations.extend([
                "Geotechnical investigation required",
                "Deep foundation systems",
                "Comprehensive slope stabilization",
                "Continuous monitoring systems",
                "Avoid installation if slope >30°",
            ])

        return recommendations

    @classmethod
    def generate_all_recommendations(
        cls,
        risk_scores: Dict[str, float]
    ) -> Dict[str, List[str]]:
        """
        Generate all mitigation recommendations.

        Args:
            risk_scores: Dictionary of risk scores by category

        Returns:
            Dictionary of recommendations by category
        """
        recommendations = {}

        mitigation_methods = {
            'earthquake': cls.get_earthquake_mitigation,
            'flood': cls.get_flood_mitigation,
            'cyclone': cls.get_cyclone_mitigation,
            'lightning': cls.get_lightning_mitigation,
            'hailstorm': cls.get_hailstorm_mitigation,
            'landslide': cls.get_landslide_mitigation,
        }

        for category, score in risk_scores.items():
            if category in mitigation_methods:
                recommendations[category] = mitigation_methods[category](score)

        return recommendations
