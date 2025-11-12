"""Risk assessment service for natural calamities and other risks."""

from typing import Dict, List
from datetime import datetime
import math

from backend.models.risk_assessment import RiskAssessment, RiskLevel
from backend.models.project import Project
from backend.config.settings import get_settings

settings = get_settings()


class RiskAssessmentService:
    """Service for comprehensive risk assessment."""

    def __init__(self):
        """Initialize risk assessment service."""
        self.settings = settings

    def perform_risk_assessment(
        self,
        project: Project,
        assessment_data: Dict
    ) -> RiskAssessment:
        """
        Perform comprehensive risk assessment.

        Args:
            project: Project instance
            assessment_data: Assessment parameters

        Returns:
            RiskAssessment instance
        """
        latitude = project.latitude
        longitude = project.longitude

        # Assess various risk categories
        cyclone_risk = self.assess_cyclone_risk(latitude, longitude, assessment_data)
        earthquake_risk = self.assess_earthquake_risk(latitude, longitude, assessment_data)
        flood_risk = self.assess_flood_risk(latitude, longitude, project.elevation, assessment_data)
        lightning_risk = self.assess_lightning_risk(latitude, longitude, assessment_data)
        hail_risk = self.assess_hail_risk(latitude, longitude, assessment_data)

        # Calculate overall risk
        overall_risk = self.calculate_overall_risk([
            cyclone_risk["risk_score"],
            earthquake_risk["risk_score"],
            flood_risk["risk_score"],
            lightning_risk["risk_score"],
            hail_risk["risk_score"]
        ])

        # Create risk assessment record
        risk_assessment = RiskAssessment(
            project_id=project.id,
            assessment_date=datetime.now().isoformat(),
            assessor_name=assessment_data.get("assessor_name"),
            assessment_type=assessment_data.get("assessment_type", "detailed"),

            # Overall Risk
            overall_risk_level=overall_risk["level"],
            overall_risk_score=overall_risk["score"],
            risk_category=overall_risk["category"],

            # Cyclone Risk
            cyclone_risk_level=cyclone_risk["risk_level"],
            cyclone_risk_score=cyclone_risk["risk_score"],
            cyclone_zone=cyclone_risk.get("zone", "low"),
            max_wind_speed_expected=cyclone_risk.get("max_wind_speed", 0),
            distance_from_coast=cyclone_risk.get("distance_from_coast", 1000),
            cyclone_mitigation_measures=cyclone_risk.get("mitigation_measures", []),

            # Earthquake Risk
            earthquake_risk_level=earthquake_risk["risk_level"],
            earthquake_risk_score=earthquake_risk["risk_score"],
            seismic_zone=earthquake_risk.get("seismic_zone", "Zone 2"),
            expected_pga=earthquake_risk.get("expected_pga", 0.1),
            liquefaction_potential=earthquake_risk.get("liquefaction_potential", "low"),
            earthquake_mitigation_measures=earthquake_risk.get("mitigation_measures", []),

            # Flood Risk
            flood_risk_level=flood_risk["risk_level"],
            flood_risk_score=flood_risk["risk_score"],
            flood_zone=flood_risk.get("flood_zone", "X"),
            elevation_above_flood_level=flood_risk.get("elevation_above_flood", 0),
            flood_mitigation_measures=flood_risk.get("mitigation_measures", []),

            # Lightning Risk
            lightning_risk_level=lightning_risk["risk_level"],
            lightning_risk_score=lightning_risk["risk_score"],
            keraunic_level=lightning_risk.get("keraunic_level", 20),
            lightning_protection_required=lightning_risk.get("protection_required", True),
            lightning_mitigation_measures=lightning_risk.get("mitigation_measures", []),

            # Hail Risk
            hail_risk_level=hail_risk["risk_level"],
            hail_risk_score=hail_risk["risk_score"],
            hail_days_per_year=hail_risk.get("hail_days", 0),
            max_hail_size_expected=hail_risk.get("max_hail_size", 0),
            hail_mitigation_measures=hail_risk.get("mitigation_measures", []),

            # Recommendations
            proceed_recommendation=overall_risk["score"] < 70,
            conditions_for_proceeding=self.generate_conditions(overall_risk),
            design_modifications_required=self.generate_design_modifications(
                cyclone_risk, earthquake_risk, flood_risk, lightning_risk
            ),
        )

        return risk_assessment

    def assess_cyclone_risk(
        self,
        latitude: float,
        longitude: float,
        data: Dict
    ) -> Dict:
        """Assess cyclone/hurricane risk."""
        # Simplified cyclone risk assessment based on geography
        # In production, this would use historical cyclone data and climate models

        # Coastal proximity (assumed, would need real data)
        distance_from_coast = data.get("distance_from_coast", 1000)  # km

        # Tropical regions have higher cyclone risk
        is_tropical = abs(latitude) < 30

        risk_score = 0
        if is_tropical and distance_from_coast < 100:
            risk_score = 75
            risk_level = RiskLevel.HIGH
            zone = "high_risk"
            max_wind = 200  # km/h
        elif is_tropical and distance_from_coast < 300:
            risk_score = 50
            risk_level = RiskLevel.MODERATE
            zone = "moderate_risk"
            max_wind = 150
        elif distance_from_coast < 100:
            risk_score = 40
            risk_level = RiskLevel.MODERATE
            zone = "moderate_risk"
            max_wind = 120
        else:
            risk_score = 20
            risk_level = RiskLevel.LOW
            zone = "low_risk"
            max_wind = 80

        mitigation_measures = []
        if risk_score > 40:
            mitigation_measures.extend([
                "Use wind-resistant mounting systems rated for design wind speed",
                "Implement additional anchoring and bracing",
                "Consider wind tunnel testing for large installations",
                "Install storm protection systems"
            ])

        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "zone": zone,
            "max_wind_speed": max_wind,
            "distance_from_coast": distance_from_coast,
            "mitigation_measures": mitigation_measures
        }

    def assess_earthquake_risk(
        self,
        latitude: float,
        longitude: float,
        data: Dict
    ) -> Dict:
        """Assess earthquake risk."""
        # Simplified seismic risk assessment
        # In production, would use USGS data and local seismic codes

        seismic_zone = data.get("seismic_zone", "Zone 2")

        # Map zones to risk
        zone_risk_map = {
            "Zone 5": (85, RiskLevel.VERY_HIGH, 0.36),
            "Zone 4": (70, RiskLevel.HIGH, 0.24),
            "Zone 3": (50, RiskLevel.MODERATE, 0.16),
            "Zone 2": (30, RiskLevel.LOW, 0.10),
            "Zone 1": (15, RiskLevel.VERY_LOW, 0.06),
        }

        risk_score, risk_level, pga = zone_risk_map.get(
            seismic_zone,
            (30, RiskLevel.LOW, 0.10)
        )

        mitigation_measures = []
        if risk_score > 40:
            mitigation_measures.extend([
                "Design for seismic loading per IS 1893 or equivalent",
                "Use flexible mounting systems to accommodate ground movement",
                "Implement redundant structural support",
                "Consider base isolation for large installations"
            ])

        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "seismic_zone": seismic_zone,
            "expected_pga": pga,
            "liquefaction_potential": "low" if pga < 0.15 else "moderate",
            "mitigation_measures": mitigation_measures
        }

    def assess_flood_risk(
        self,
        latitude: float,
        longitude: float,
        elevation: Optional[float],
        data: Dict
    ) -> Dict:
        """Assess flood risk."""
        flood_zone = data.get("flood_zone", "X")  # X = minimal flood hazard

        # Map flood zones to risk
        zone_risk_map = {
            "A": (80, RiskLevel.VERY_HIGH),  # High flood risk
            "AE": (75, RiskLevel.HIGH),
            "V": (90, RiskLevel.EXTREME),  # Coastal high velocity
            "X": (20, RiskLevel.LOW),  # Minimal risk
            "C": (25, RiskLevel.LOW),
        }

        risk_score, risk_level = zone_risk_map.get(
            flood_zone,
            (30, RiskLevel.MODERATE)
        )

        # Adjust based on elevation
        if elevation and elevation > 10:
            risk_score = max(10, risk_score - 20)
            risk_level = RiskLevel.LOW

        mitigation_measures = []
        if risk_score > 40:
            mitigation_measures.extend([
                "Elevate electrical equipment above flood level",
                "Install flood barriers or bund walls",
                "Implement proper drainage systems",
                "Use waterproof enclosures for electrical components",
                "Consider flood insurance"
            ])

        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "flood_zone": flood_zone,
            "elevation_above_flood": elevation or 0,
            "mitigation_measures": mitigation_measures
        }

    def assess_lightning_risk(
        self,
        latitude: float,
        longitude: float,
        data: Dict
    ) -> Dict:
        """Assess lightning risk."""
        # Thunderstorm days per year (keraunic level)
        keraunic_level = data.get("thunderstorm_days", 30)

        if keraunic_level > 60:
            risk_score = 70
            risk_level = RiskLevel.HIGH
        elif keraunic_level > 40:
            risk_score = 55
            risk_level = RiskLevel.MODERATE
        elif keraunic_level > 20:
            risk_score = 40
            risk_level = RiskLevel.MODERATE
        else:
            risk_score = 25
            risk_level = RiskLevel.LOW

        mitigation_measures = [
            "Install lightning protection system per IEC 62305",
            "Use surge protection devices (SPDs) on all electrical lines",
            "Implement proper grounding and earthing",
            "Bond all metallic components",
            "Install lightning rods and down conductors"
        ]

        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "keraunic_level": keraunic_level,
            "protection_required": True,
            "mitigation_measures": mitigation_measures
        }

    def assess_hail_risk(
        self,
        latitude: float,
        longitude: float,
        data: Dict
    ) -> Dict:
        """Assess hail risk."""
        hail_days = data.get("hail_days_per_year", 2)

        if hail_days > 10:
            risk_score = 65
            risk_level = RiskLevel.HIGH
            max_hail_size = 50  # mm
        elif hail_days > 5:
            risk_score = 45
            risk_level = RiskLevel.MODERATE
            max_hail_size = 35
        elif hail_days > 2:
            risk_score = 30
            risk_level = RiskLevel.LOW
            max_hail_size = 25
        else:
            risk_score = 15
            risk_level = RiskLevel.VERY_LOW
            max_hail_size = 15

        mitigation_measures = []
        if risk_score > 40:
            mitigation_measures.extend([
                "Use hail-resistant panels with tempered glass",
                "Consider panels certified for hail impact (IEC 61215)",
                "Install protective screens in high-risk areas",
                "Implement hail damage insurance coverage"
            ])

        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "hail_days": hail_days,
            "max_hail_size": max_hail_size,
            "mitigation_measures": mitigation_measures
        }

    def calculate_overall_risk(self, risk_scores: List[float]) -> Dict:
        """Calculate overall risk from individual risk scores."""
        avg_score = sum(risk_scores) / len(risk_scores)
        max_score = max(risk_scores)

        # Overall score is weighted average of mean and max
        overall_score = avg_score * 0.6 + max_score * 0.4

        if overall_score > 75:
            level = RiskLevel.VERY_HIGH
            category = "high_risk"
        elif overall_score > 60:
            level = RiskLevel.HIGH
            category = "high_risk"
        elif overall_score > 40:
            level = RiskLevel.MODERATE
            category = "medium_risk"
        elif overall_score > 25:
            level = RiskLevel.LOW
            category = "low_risk"
        else:
            level = RiskLevel.VERY_LOW
            category = "low_risk"

        return {
            "score": round(overall_score, 2),
            "level": level,
            "category": category
        }

    def generate_conditions(self, overall_risk: Dict) -> List[str]:
        """Generate conditions for proceeding with project."""
        conditions = []

        if overall_risk["score"] > 70:
            conditions.append("Comprehensive risk mitigation plan required")
            conditions.append("Additional structural engineering review needed")
            conditions.append("Enhanced insurance coverage mandatory")

        elif overall_risk["score"] > 50:
            conditions.append("Implement all recommended mitigation measures")
            conditions.append("Regular risk monitoring and reassessment")
            conditions.append("Adequate insurance coverage")

        else:
            conditions.append("Standard safety measures sufficient")
            conditions.append("Routine monitoring and maintenance")

        return conditions

    def generate_design_modifications(
        self,
        cyclone: Dict,
        earthquake: Dict,
        flood: Dict,
        lightning: Dict
    ) -> List[Dict]:
        """Generate required design modifications."""
        modifications = []

        if cyclone["risk_score"] > 50:
            modifications.append({
                "category": "structural",
                "modification": "Enhanced wind-resistant mounting system",
                "priority": "high"
            })

        if earthquake["risk_score"] > 50:
            modifications.append({
                "category": "structural",
                "modification": "Seismic-compliant design with flexible joints",
                "priority": "high"
            })

        if flood["risk_score"] > 50:
            modifications.append({
                "category": "electrical",
                "modification": "Elevated electrical equipment and waterproofing",
                "priority": "high"
            })

        if lightning["risk_score"] > 40:
            modifications.append({
                "category": "electrical",
                "modification": "Comprehensive lightning protection system",
                "priority": "medium"
            })

        return modifications
