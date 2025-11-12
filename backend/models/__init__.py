"""Database models for Solar PPA Financial Platform."""

from backend.models.base import BaseModel, TimestampMixin
from backend.models.project import Project, ProjectStatus, ProjectType
from backend.models.site_survey import SiteSurvey
from backend.models.shadow_analysis import ShadowAnalysis
from backend.models.weather import WeatherData
from backend.models.risk_assessment import RiskAssessment, RiskLevel
from backend.models.financial import FinancialModel
from backend.models.report import Report, ReportType, ReportFormat

__all__ = [
    # Base
    "BaseModel",
    "TimestampMixin",
    # Project
    "Project",
    "ProjectStatus",
    "ProjectType",
    # Site Survey
    "SiteSurvey",
    # Shadow Analysis
    "ShadowAnalysis",
    # Weather
    "WeatherData",
    # Risk Assessment
    "RiskAssessment",
    "RiskLevel",
    # Financial
    "FinancialModel",
    # Report
    "Report",
    "ReportType",
    "ReportFormat",
]
