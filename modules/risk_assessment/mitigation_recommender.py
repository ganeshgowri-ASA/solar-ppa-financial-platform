"""
Mitigation Recommender Module

Provides risk-specific mitigation strategies and recommendations for:
- Earthquake protection
- Flood mitigation
- Cyclone resistance
- Lightning protection
- Hailstorm protection
- Landslide prevention
- Design optimization for risk reduction
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class MitigationCategory(Enum):
    """Categories of mitigation measures"""
    STRUCTURAL = "Structural"
    PROTECTIVE = "Protective"
    OPERATIONAL = "Operational"
    INSURANCE = "Insurance"
    MONITORING = "Monitoring"


@dataclass
class MitigationMeasure:
    """Individual mitigation recommendation"""
    risk_factor: str
    category: MitigationCategory
    priority: str  # "Critical", "High", "Medium", "Low"
    measure: str
    description: str
    estimated_cost_factor: float  # Relative cost multiplier
    effectiveness: str  # "Very High", "High", "Moderate", "Low"
    implementation_time: str  # e.g., "Design phase", "Construction", "Post-installation"
    compliance_standards: List[str]


class MitigationRecommender:
    """
    Comprehensive mitigation recommendations engine

    Provides tailored mitigation strategies based on:
    - Individual risk factor scores
    - Composite risk assessment
    - Site-specific conditions
    - Budget considerations
    - Regulatory requirements
    """

    # Earthquake mitigation strategies
    EARTHQUAKE_MITIGATIONS = {
        "low": [
            MitigationMeasure(
                risk_factor="earthquake",
                category=MitigationCategory.STRUCTURAL,
                priority="Medium",
                measure="Standard Seismic Design",
                description="Design per basic seismic code requirements (Zone II-III)",
                estimated_cost_factor=1.0,
                effectiveness="Moderate",
                implementation_time="Design phase",
                compliance_standards=["IS 1893 Part 1", "IBC"]
            ),
            MitigationMeasure(
                risk_factor="earthquake",
                category=MitigationCategory.STRUCTURAL,
                priority="Medium",
                measure="Ductile Connections",
                description="Use ductile bolted connections for mounting structures",
                estimated_cost_factor=1.05,
                effectiveness="High",
                implementation_time="Construction",
                compliance_standards=["IS 800", "AISC 341"]
            )
        ],
        "moderate": [
            MitigationMeasure(
                risk_factor="earthquake",
                category=MitigationCategory.STRUCTURAL,
                priority="High",
                measure="Enhanced Seismic Design",
                description="Design for Zone III-IV with response spectrum analysis",
                estimated_cost_factor=1.15,
                effectiveness="High",
                implementation_time="Design phase",
                compliance_standards=["IS 1893 Part 1", "ASCE 7"]
            ),
            MitigationMeasure(
                risk_factor="earthquake",
                category=MitigationCategory.STRUCTURAL,
                priority="High",
                measure="Foundation Anchoring",
                description="Deep foundation with seismic-grade anchor bolts",
                estimated_cost_factor=1.2,
                effectiveness="Very High",
                implementation_time="Construction",
                compliance_standards=["IS 13920", "ACI 318"]
            ),
            MitigationMeasure(
                risk_factor="earthquake",
                category=MitigationCategory.MONITORING,
                priority="Medium",
                measure="Seismic Monitoring",
                description="Install accelerometers for ground motion monitoring",
                estimated_cost_factor=1.03,
                effectiveness="Moderate",
                implementation_time="Post-installation",
                compliance_standards=[]
            )
        ],
        "high": [
            MitigationMeasure(
                risk_factor="earthquake",
                category=MitigationCategory.STRUCTURAL,
                priority="Critical",
                measure="Base Isolation System",
                description="Seismic isolation bearings to decouple structure from ground motion",
                estimated_cost_factor=1.5,
                effectiveness="Very High",
                implementation_time="Design phase",
                compliance_standards=["IS 1893 Part 5", "ASCE 7-16"]
            ),
            MitigationMeasure(
                risk_factor="earthquake",
                category=MitigationCategory.STRUCTURAL,
                priority="Critical",
                measure="Energy Dissipation Devices",
                description="Dampers and energy dissipation systems for critical structures",
                estimated_cost_factor=1.4,
                effectiveness="Very High",
                implementation_time="Construction",
                compliance_standards=["ASCE 7", "EN 15129"]
            ),
            MitigationMeasure(
                risk_factor="earthquake",
                category=MitigationCategory.STRUCTURAL,
                priority="Critical",
                measure="Redundant Structural System",
                description="Multiple load paths and redundant connections",
                estimated_cost_factor=1.25,
                effectiveness="Very High",
                implementation_time="Design phase",
                compliance_standards=["IS 800", "AISC 341"]
            )
        ]
    }

    # Flood mitigation strategies
    FLOOD_MITIGATIONS = {
        "low": [
            MitigationMeasure(
                risk_factor="flood",
                category=MitigationCategory.PROTECTIVE,
                priority="Low",
                measure="Basic Drainage",
                description="Site grading with 2% slope and perimeter drainage",
                estimated_cost_factor=1.02,
                effectiveness="Moderate",
                implementation_time="Construction",
                compliance_standards=[]
            )
        ],
        "moderate": [
            MitigationMeasure(
                risk_factor="flood",
                category=MitigationCategory.STRUCTURAL,
                priority="High",
                measure="Elevated Equipment",
                description="Elevate inverters and electrical equipment 0.5-1m above grade",
                estimated_cost_factor=1.1,
                effectiveness="High",
                implementation_time="Construction",
                compliance_standards=["IEC 60529"]
            ),
            MitigationMeasure(
                risk_factor="flood",
                category=MitigationCategory.PROTECTIVE,
                priority="High",
                measure="Waterproofing",
                description="IP67/IP68 rated equipment and waterproof cable conduits",
                estimated_cost_factor=1.08,
                effectiveness="High",
                implementation_time="Design phase",
                compliance_standards=["IEC 60529", "NEMA 250"]
            ),
            MitigationMeasure(
                risk_factor="flood",
                category=MitigationCategory.PROTECTIVE,
                priority="Medium",
                measure="Drainage System",
                description="French drains, catch basins, and stormwater management",
                estimated_cost_factor=1.15,
                effectiveness="High",
                implementation_time="Construction",
                compliance_standards=[]
            )
        ],
        "high": [
            MitigationMeasure(
                risk_factor="flood",
                category=MitigationCategory.STRUCTURAL,
                priority="Critical",
                measure="Flood Platform",
                description="Elevate entire installation 1-2m on flood-resistant platform",
                estimated_cost_factor=1.4,
                effectiveness="Very High",
                implementation_time="Design phase",
                compliance_standards=["FEMA guidelines"]
            ),
            MitigationMeasure(
                risk_factor="flood",
                category=MitigationCategory.PROTECTIVE,
                priority="Critical",
                measure="Flood Barriers",
                description="Perimeter berms or flood walls around critical equipment",
                estimated_cost_factor=1.3,
                effectiveness="Very High",
                implementation_time="Construction",
                compliance_standards=[]
            ),
            MitigationMeasure(
                risk_factor="flood",
                category=MitigationCategory.MONITORING,
                priority="High",
                measure="Flood Detection System",
                description="Automatic flood sensors with equipment shutdown capability",
                estimated_cost_factor=1.05,
                effectiveness="High",
                implementation_time="Post-installation",
                compliance_standards=[]
            ),
            MitigationMeasure(
                risk_factor="flood",
                category=MitigationCategory.INSURANCE,
                priority="Critical",
                measure="Flood Insurance",
                description="Comprehensive flood damage insurance coverage",
                estimated_cost_factor=1.2,
                effectiveness="High",
                implementation_time="Pre-construction",
                compliance_standards=[]
            )
        ]
    }

    # Lightning mitigation strategies
    LIGHTNING_MITIGATIONS = {
        "low": [
            MitigationMeasure(
                risk_factor="lightning",
                category=MitigationCategory.PROTECTIVE,
                priority="High",
                measure="Basic Lightning Protection",
                description="Type 2 SPDs on DC and AC sides, proper grounding",
                estimated_cost_factor=1.05,
                effectiveness="High",
                implementation_time="Construction",
                compliance_standards=["IEC 62305", "IS/IEC 61643"]
            )
        ],
        "moderate": [
            MitigationMeasure(
                risk_factor="lightning",
                category=MitigationCategory.PROTECTIVE,
                priority="High",
                measure="Enhanced SPD System",
                description="Type 1+2 combined SPDs with coordinated protection",
                estimated_cost_factor=1.12,
                effectiveness="Very High",
                implementation_time="Construction",
                compliance_standards=["IEC 62305-4", "UL 1449"]
            ),
            MitigationMeasure(
                risk_factor="lightning",
                category=MitigationCategory.STRUCTURAL,
                priority="High",
                measure="Air Terminal Network",
                description="Lightning rod system with proper down conductors",
                estimated_cost_factor=1.15,
                effectiveness="Very High",
                implementation_time="Construction",
                compliance_standards=["IEC 62305-3", "NFPA 780"]
            ),
            MitigationMeasure(
                risk_factor="lightning",
                category=MitigationCategory.STRUCTURAL,
                priority="High",
                measure="Enhanced Grounding",
                description="Ring earth electrode with multiple ground rods (R < 5Ω)",
                estimated_cost_factor=1.1,
                effectiveness="Very High",
                implementation_time="Construction",
                compliance_standards=["IS 3043", "IEEE 80"]
            )
        ],
        "high": [
            MitigationMeasure(
                risk_factor="lightning",
                category=MitigationCategory.PROTECTIVE,
                priority="Critical",
                measure="LPL I Protection System",
                description="Maximum lightning protection per IEC 62305 Level I",
                estimated_cost_factor=1.3,
                effectiveness="Very High",
                implementation_time="Design phase",
                compliance_standards=["IEC 62305 LPL I"]
            ),
            MitigationMeasure(
                risk_factor="lightning",
                category=MitigationCategory.STRUCTURAL,
                priority="Critical",
                measure="ESE Lightning Rods",
                description="Early Streamer Emission air terminals with overlapping coverage",
                estimated_cost_factor=1.25,
                effectiveness="Very High",
                implementation_time="Construction",
                compliance_standards=["NFC 17-102"]
            ),
            MitigationMeasure(
                risk_factor="lightning",
                category=MitigationCategory.STRUCTURAL,
                priority="Critical",
                measure="Isolated LPS",
                description="Completely isolated lightning protection with separate grounding",
                estimated_cost_factor=1.4,
                effectiveness="Very High",
                implementation_time="Design phase",
                compliance_standards=["IEC 62305-3"]
            ),
            MitigationMeasure(
                risk_factor="lightning",
                category=MitigationCategory.MONITORING,
                priority="High",
                measure="Lightning Detection System",
                description="Real-time lightning detection with automated shutdown",
                estimated_cost_factor=1.15,
                effectiveness="High",
                implementation_time="Post-installation",
                compliance_standards=[]
            )
        ]
    }

    # Cyclone/wind mitigation strategies
    CYCLONE_MITIGATIONS = {
        "low": [
            MitigationMeasure(
                risk_factor="cyclone",
                category=MitigationCategory.STRUCTURAL,
                priority="Medium",
                measure="Standard Wind Design",
                description="Design for 39 m/s (140 km/h) wind speed",
                estimated_cost_factor=1.0,
                effectiveness="Moderate",
                implementation_time="Design phase",
                compliance_standards=["IS 875 Part 3", "ASCE 7"]
            )
        ],
        "moderate": [
            MitigationMeasure(
                risk_factor="cyclone",
                category=MitigationCategory.STRUCTURAL,
                priority="High",
                measure="Enhanced Wind Design",
                description="Design for 47 m/s (170 km/h) with aerodynamic considerations",
                estimated_cost_factor=1.15,
                effectiveness="High",
                implementation_time="Design phase",
                compliance_standards=["IS 875 Part 3", "AS/NZS 1170.2"]
            ),
            MitigationMeasure(
                risk_factor="cyclone",
                category=MitigationCategory.STRUCTURAL,
                priority="High",
                measure="Aerodynamic Mounting",
                description="Low-profile aerodynamic module mounting configuration",
                estimated_cost_factor=1.1,
                effectiveness="High",
                implementation_time="Construction",
                compliance_standards=[]
            )
        ],
        "high": [
            MitigationMeasure(
                risk_factor="cyclone",
                category=MitigationCategory.STRUCTURAL,
                priority="Critical",
                measure="Cyclone-Resistant Design",
                description="Design for 55+ m/s (200+ km/h) with CFD analysis",
                estimated_cost_factor=1.35,
                effectiveness="Very High",
                implementation_time="Design phase",
                compliance_standards=["AS/NZS 1170.2", "ASCE 7-16"]
            ),
            MitigationMeasure(
                risk_factor="cyclone",
                category=MitigationCategory.STRUCTURAL,
                priority="Critical",
                measure="Deep Pile Foundations",
                description="Pile foundations with seismic-grade connections",
                estimated_cost_factor=1.5,
                effectiveness="Very High",
                implementation_time="Construction",
                compliance_standards=["IS 2911", "ACI 318"]
            ),
            MitigationMeasure(
                risk_factor="cyclone",
                category=MitigationCategory.PROTECTIVE,
                priority="High",
                measure="Impact-Resistant Glazing",
                description="High-impact glass or protective screens for windborne debris",
                estimated_cost_factor=1.2,
                effectiveness="High",
                implementation_time="Construction",
                compliance_standards=["ASTM E1996", "AS 1170.2"]
            ),
            MitigationMeasure(
                risk_factor="cyclone",
                category=MitigationCategory.OPERATIONAL,
                priority="Critical",
                measure="Stow System",
                description="Automated stow position for tracking systems during cyclones",
                estimated_cost_factor=1.15,
                effectiveness="Very High",
                implementation_time="Design phase",
                compliance_standards=[]
            )
        ]
    }

    def __init__(self):
        """Initialize Mitigation Recommender"""
        pass

    def get_recommendations(
        self,
        risk_assessment: Dict,
        budget_level: str = "standard"
    ) -> Dict[str, List[MitigationMeasure]]:
        """
        Generate comprehensive mitigation recommendations

        Args:
            risk_assessment: Complete risk assessment dictionary
            budget_level: "minimal", "standard", "comprehensive"

        Returns:
            Dictionary of risk factors to mitigation measures
        """
        recommendations = {}

        # Extract individual risk scores
        risk_factors = risk_assessment.get("risk_factors", [])

        for factor in risk_factors:
            factor_name = factor.get("name", "").lower()
            score = factor.get("score", 0)

            # Determine risk level
            if score < 4:
                level = "low"
            elif score < 7:
                level = "moderate"
            else:
                level = "high"

            # Get appropriate mitigations
            if "earthquake" in factor_name:
                recommendations["earthquake"] = self.EARTHQUAKE_MITIGATIONS.get(level, [])
            elif "flood" in factor_name:
                recommendations["flood"] = self.FLOOD_MITIGATIONS.get(level, [])
            elif "lightning" in factor_name:
                recommendations["lightning"] = self.LIGHTNING_MITIGATIONS.get(level, [])
            elif "cyclone" in factor_name or "wind" in factor_name:
                recommendations["cyclone"] = self.CYCLONE_MITIGATIONS.get(level, [])

        # Filter by budget level
        if budget_level == "minimal":
            recommendations = self._filter_by_priority(recommendations, ["Critical"])
        elif budget_level == "standard":
            recommendations = self._filter_by_priority(recommendations, ["Critical", "High"])

        return recommendations

    def _filter_by_priority(
        self,
        recommendations: Dict[str, List[MitigationMeasure]],
        priorities: List[str]
    ) -> Dict[str, List[MitigationMeasure]]:
        """Filter recommendations by priority level"""
        filtered = {}
        for risk_factor, measures in recommendations.items():
            filtered[risk_factor] = [
                m for m in measures if m.priority in priorities
            ]
        return filtered

    def calculate_total_cost_factor(
        self,
        recommendations: Dict[str, List[MitigationMeasure]]
    ) -> float:
        """
        Calculate total cost factor for all recommendations

        Args:
            recommendations: Dictionary of recommendations

        Returns:
            Total cost multiplier
        """
        base_cost = 1.0
        additional_cost = 0.0

        for measures in recommendations.values():
            for measure in measures:
                additional_cost += (measure.estimated_cost_factor - 1.0)

        return round(base_cost + additional_cost, 2)

    def generate_prioritized_list(
        self,
        recommendations: Dict[str, List[MitigationMeasure]]
    ) -> List[Tuple[str, MitigationMeasure]]:
        """
        Generate prioritized flat list of all recommendations

        Args:
            recommendations: Dictionary of recommendations

        Returns:
            Sorted list of (risk_factor, measure) tuples
        """
        priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}

        flat_list = []
        for risk_factor, measures in recommendations.items():
            for measure in measures:
                flat_list.append((risk_factor, measure))

        # Sort by priority
        flat_list.sort(key=lambda x: priority_order.get(x[1].priority, 4))

        return flat_list

    def generate_summary_report(
        self,
        recommendations: Dict[str, List[MitigationMeasure]]
    ) -> str:
        """
        Generate human-readable mitigation summary report

        Args:
            recommendations: Dictionary of recommendations

        Returns:
            Formatted report string
        """
        report_lines = [
            "=" * 80,
            "RISK MITIGATION RECOMMENDATIONS REPORT",
            "=" * 80,
            ""
        ]

        total_cost_factor = self.calculate_total_cost_factor(recommendations)
        report_lines.extend([
            f"Total Cost Factor: {total_cost_factor:.2f}x (vs. baseline)",
            f"Number of Risk Factors Addressed: {len(recommendations)}",
            ""
        ])

        # Prioritized list
        prioritized = self.generate_prioritized_list(recommendations)

        report_lines.extend([
            "PRIORITIZED MITIGATION MEASURES:",
            "-" * 80,
            ""
        ])

        for i, (risk_factor, measure) in enumerate(prioritized, 1):
            report_lines.extend([
                f"{i}. [{measure.priority}] {measure.measure}",
                f"   Risk Factor: {risk_factor.title()}",
                f"   Category: {measure.category.value}",
                f"   Description: {measure.description}",
                f"   Cost Factor: {measure.estimated_cost_factor:.2f}x",
                f"   Effectiveness: {measure.effectiveness}",
                f"   Implementation: {measure.implementation_time}",
            ])

            if measure.compliance_standards:
                standards = ", ".join(measure.compliance_standards)
                report_lines.append(f"   Standards: {standards}")

            report_lines.append("")

        report_lines.append("=" * 80)

        return "\n".join(report_lines)

    def export_to_json(
        self,
        recommendations: Dict[str, List[MitigationMeasure]]
    ) -> Dict:
        """
        Export recommendations to JSON-serializable format

        Args:
            recommendations: Dictionary of recommendations

        Returns:
            JSON-serializable dictionary
        """
        export_data = {
            "total_cost_factor": self.calculate_total_cost_factor(recommendations),
            "risk_factors": {}
        }

        for risk_factor, measures in recommendations.items():
            export_data["risk_factors"][risk_factor] = [
                {
                    "measure": m.measure,
                    "category": m.category.value,
                    "priority": m.priority,
                    "description": m.description,
                    "cost_factor": m.estimated_cost_factor,
                    "effectiveness": m.effectiveness,
                    "implementation_time": m.implementation_time,
                    "compliance_standards": m.compliance_standards
                }
                for m in measures
            ]

        return export_data
