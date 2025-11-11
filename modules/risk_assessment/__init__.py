"""
Natural Calamities Risk Assessment Engine

This module provides comprehensive risk assessment for solar PV installations,
evaluating multiple natural calamity factors and generating composite risk scores.

Main Components:
- RiskScoreEngine: Core engine for composite risk calculation
- Individual risk assessors: Earthquake, Flood, Cyclone, Lightning, etc.
- GIS Analysis: Geographic data processing and spatial analysis
- Mitigation Recommender: Risk-specific mitigation strategies

Risk Factors Assessed:
- Earthquake (20% weight)
- Flood (25% weight)
- Cyclone/Hurricane (20% weight)
- Hailstorm (10% weight)
- Lightning Strike (10% weight)
- Landslide (10% weight)
- Extreme Wind (5% weight)

Risk Scale: 0-10 for each factor
Risk Categories: Very Low, Low, Moderate, High, Very High
"""

from .risk_score_engine import RiskScoreEngine, RiskCategory
from .earthquake_risk import EarthquakeRiskAssessor
from .flood_risk import FloodRiskAssessor
from .cyclone_risk import CycloneRiskAssessor
from .lightning_risk import LightningRiskAssessor
from .gis_analysis import GISAnalyzer
from .mitigation_recommender import MitigationRecommender

__version__ = "1.0.0"

__all__ = [
    "RiskScoreEngine",
    "RiskCategory",
    "EarthquakeRiskAssessor",
    "FloodRiskAssessor",
    "CycloneRiskAssessor",
    "LightningRiskAssessor",
    "GISAnalyzer",
    "MitigationRecommender",
]
