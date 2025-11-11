"""
Risk Score Engine - Core composite risk calculation system

This module provides the main risk scoring engine that combines multiple
risk factors with configurable weights to produce comprehensive risk assessments.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple
import json
from datetime import datetime


class RiskCategory(Enum):
    """Risk categorization based on composite score"""
    VERY_LOW = "Very Low"
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    VERY_HIGH = "Very High"


@dataclass
class RiskFactor:
    """Individual risk factor score and metadata"""
    name: str
    score: float  # 0-10 scale
    weight: float  # 0-1 (percentage)
    confidence: float = 1.0  # 0-1, data quality indicator
    data_source: str = "calculated"
    notes: str = ""

    def weighted_score(self) -> float:
        """Calculate weighted contribution to composite score"""
        return self.score * self.weight * self.confidence


@dataclass
class RiskAssessment:
    """Complete risk assessment result"""
    location: Dict[str, float]  # lat, lon
    composite_score: float
    category: RiskCategory
    risk_factors: List[RiskFactor]
    assessment_date: datetime
    total_weight: float
    confidence_score: float
    recommendations: List[str] = field(default_factory=list)
    insurance_multiplier: float = 1.0

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization"""
        return {
            "location": self.location,
            "composite_score": round(self.composite_score, 2),
            "category": self.category.value,
            "risk_factors": [
                {
                    "name": rf.name,
                    "score": round(rf.score, 2),
                    "weight": round(rf.weight * 100, 1),
                    "weighted_score": round(rf.weighted_score(), 2),
                    "confidence": round(rf.confidence, 2),
                    "data_source": rf.data_source,
                    "notes": rf.notes
                }
                for rf in self.risk_factors
            ],
            "assessment_date": self.assessment_date.isoformat(),
            "total_weight": round(self.total_weight, 2),
            "confidence_score": round(self.confidence_score, 2),
            "recommendations": self.recommendations,
            "insurance_multiplier": round(self.insurance_multiplier, 2)
        }

    def to_json(self, indent: int = 2) -> str:
        """Export as JSON string"""
        return json.dumps(self.to_dict(), indent=indent)


class RiskScoreEngine:
    """
    Main Risk Score Engine for composite natural calamities risk assessment

    Default Risk Weights:
    - Earthquake: 20%
    - Flood: 25%
    - Cyclone: 20%
    - Hailstorm: 10%
    - Lightning: 10%
    - Landslide: 10%
    - Extreme Wind: 5%
    """

    DEFAULT_WEIGHTS = {
        "earthquake": 0.20,
        "flood": 0.25,
        "cyclone": 0.20,
        "hailstorm": 0.10,
        "lightning": 0.10,
        "landslide": 0.10,
        "extreme_wind": 0.05
    }

    # Risk category thresholds (composite score 0-10)
    CATEGORY_THRESHOLDS = {
        RiskCategory.VERY_LOW: (0.0, 2.0),
        RiskCategory.LOW: (2.0, 4.0),
        RiskCategory.MODERATE: (4.0, 6.0),
        RiskCategory.HIGH: (6.0, 8.0),
        RiskCategory.VERY_HIGH: (8.0, 10.0)
    }

    # Insurance cost multipliers by risk category
    INSURANCE_MULTIPLIERS = {
        RiskCategory.VERY_LOW: 1.0,
        RiskCategory.LOW: 1.2,
        RiskCategory.MODERATE: 1.5,
        RiskCategory.HIGH: 2.0,
        RiskCategory.VERY_HIGH: 3.0
    }

    def __init__(self, custom_weights: Optional[Dict[str, float]] = None):
        """
        Initialize Risk Score Engine

        Args:
            custom_weights: Optional custom weight configuration
        """
        self.weights = self.DEFAULT_WEIGHTS.copy()
        if custom_weights:
            self.weights.update(custom_weights)

        # Normalize weights to sum to 1.0
        total = sum(self.weights.values())
        if total > 0:
            self.weights = {k: v/total for k, v in self.weights.items()}

    def calculate_composite_score(
        self,
        risk_factors: List[RiskFactor]
    ) -> Tuple[float, float]:
        """
        Calculate weighted composite risk score

        Args:
            risk_factors: List of individual risk factor assessments

        Returns:
            Tuple of (composite_score, confidence_score)
        """
        if not risk_factors:
            return 0.0, 0.0

        # Calculate weighted sum
        weighted_sum = sum(rf.weighted_score() for rf in risk_factors)

        # Calculate total weight (accounting for missing factors)
        total_weight = sum(rf.weight for rf in risk_factors)

        # Normalize to 0-10 scale
        if total_weight > 0:
            composite_score = weighted_sum / total_weight
        else:
            composite_score = 0.0

        # Calculate overall confidence (average of factor confidences weighted by score)
        total_score = sum(rf.score for rf in risk_factors)
        if total_score > 0:
            confidence = sum(rf.confidence * rf.score for rf in risk_factors) / total_score
        else:
            confidence = 1.0

        return min(10.0, max(0.0, composite_score)), confidence

    def categorize_risk(self, composite_score: float) -> RiskCategory:
        """
        Categorize risk based on composite score

        Args:
            composite_score: Composite risk score (0-10)

        Returns:
            RiskCategory enum value
        """
        for category, (lower, upper) in self.CATEGORY_THRESHOLDS.items():
            if lower <= composite_score < upper:
                return category
        return RiskCategory.VERY_HIGH  # Default for scores >= 10

    def get_insurance_multiplier(self, category: RiskCategory) -> float:
        """
        Get insurance cost multiplier for risk category

        Args:
            category: Risk category

        Returns:
            Insurance cost multiplier
        """
        return self.INSURANCE_MULTIPLIERS.get(category, 1.5)

    def assess_risk(
        self,
        latitude: float,
        longitude: float,
        risk_scores: Dict[str, float],
        confidence_scores: Optional[Dict[str, float]] = None,
        data_sources: Optional[Dict[str, str]] = None,
        notes: Optional[Dict[str, str]] = None
    ) -> RiskAssessment:
        """
        Perform comprehensive risk assessment

        Args:
            latitude: Site latitude
            longitude: Site longitude
            risk_scores: Dictionary of risk factor scores (0-10)
            confidence_scores: Optional confidence scores for each factor
            data_sources: Optional data source descriptions
            notes: Optional notes for each factor

        Returns:
            Complete RiskAssessment object
        """
        # Initialize confidence, sources, and notes
        confidence_scores = confidence_scores or {}
        data_sources = data_sources or {}
        notes = notes or {}

        # Build risk factors list
        risk_factors = []
        for factor_name, weight in self.weights.items():
            if factor_name in risk_scores:
                score = risk_scores[factor_name]
                risk_factors.append(RiskFactor(
                    name=factor_name.replace('_', ' ').title(),
                    score=min(10.0, max(0.0, score)),
                    weight=weight,
                    confidence=confidence_scores.get(factor_name, 1.0),
                    data_source=data_sources.get(factor_name, "calculated"),
                    notes=notes.get(factor_name, "")
                ))

        # Calculate composite score
        composite_score, overall_confidence = self.calculate_composite_score(risk_factors)

        # Categorize risk
        category = self.categorize_risk(composite_score)

        # Get insurance multiplier
        insurance_multiplier = self.get_insurance_multiplier(category)

        # Calculate total weight
        total_weight = sum(rf.weight for rf in risk_factors)

        # Create assessment
        assessment = RiskAssessment(
            location={"latitude": latitude, "longitude": longitude},
            composite_score=composite_score,
            category=category,
            risk_factors=risk_factors,
            assessment_date=datetime.now(),
            total_weight=total_weight,
            confidence_score=overall_confidence,
            insurance_multiplier=insurance_multiplier
        )

        return assessment

    def generate_summary_report(self, assessment: RiskAssessment) -> str:
        """
        Generate human-readable summary report

        Args:
            assessment: RiskAssessment object

        Returns:
            Formatted summary report string
        """
        report_lines = [
            "=" * 70,
            "NATURAL CALAMITIES RISK ASSESSMENT REPORT",
            "=" * 70,
            f"Location: {assessment.location['latitude']:.6f}°N, {assessment.location['longitude']:.6f}°E",
            f"Assessment Date: {assessment.assessment_date.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            f"COMPOSITE RISK SCORE: {assessment.composite_score:.2f}/10",
            f"RISK CATEGORY: {assessment.category.value}",
            f"CONFIDENCE LEVEL: {assessment.confidence_score*100:.1f}%",
            f"INSURANCE MULTIPLIER: {assessment.insurance_multiplier:.2f}x",
            "",
            "INDIVIDUAL RISK FACTORS:",
            "-" * 70,
            f"{'Factor':<20} {'Score':<10} {'Weight':<10} {'Weighted':<10} {'Conf.':<10}",
            "-" * 70
        ]

        for rf in assessment.risk_factors:
            report_lines.append(
                f"{rf.name:<20} {rf.score:<10.2f} {rf.weight*100:<9.1f}% "
                f"{rf.weighted_score():<10.2f} {rf.confidence*100:<9.1f}%"
            )

        if assessment.recommendations:
            report_lines.extend([
                "",
                "RECOMMENDATIONS:",
                "-" * 70
            ])
            for i, rec in enumerate(assessment.recommendations, 1):
                report_lines.append(f"{i}. {rec}")

        report_lines.append("=" * 70)

        return "\n".join(report_lines)

    def compare_scenarios(
        self,
        assessments: List[RiskAssessment],
        labels: Optional[List[str]] = None
    ) -> str:
        """
        Compare multiple risk assessments

        Args:
            assessments: List of RiskAssessment objects
            labels: Optional labels for each assessment

        Returns:
            Comparison report string
        """
        if not assessments:
            return "No assessments to compare"

        labels = labels or [f"Scenario {i+1}" for i in range(len(assessments))]

        report_lines = [
            "=" * 80,
            "RISK ASSESSMENT COMPARISON",
            "=" * 80,
            ""
        ]

        # Summary table
        report_lines.extend([
            f"{'Scenario':<20} {'Composite':<12} {'Category':<15} {'Insurance':<12}",
            "-" * 80
        ])

        for label, assessment in zip(labels, assessments):
            report_lines.append(
                f"{label:<20} {assessment.composite_score:<12.2f} "
                f"{assessment.category.value:<15} {assessment.insurance_multiplier:<12.2f}x"
            )

        report_lines.append("=" * 80)

        return "\n".join(report_lines)
