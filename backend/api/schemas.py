"""Pydantic schemas for API request/response models."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

from backend.models.project import ProjectType, ProjectStatus
from backend.models.report import ReportType, ReportFormat


# ==================== Project Schemas ====================

class ProjectBase(BaseModel):
    """Base project schema."""
    name: str
    description: Optional[str] = None
    project_type: ProjectType
    latitude: float
    longitude: float
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None


class ProjectCreate(ProjectBase):
    """Schema for creating a project."""
    system_capacity: Optional[float] = None
    site_area: Optional[float] = None


class ProjectUpdate(BaseModel):
    """Schema for updating a project."""
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ProjectStatus] = None
    system_capacity: Optional[float] = None
    estimated_cost: Optional[float] = None
    ppa_rate: Optional[float] = None


class ProjectResponse(ProjectBase):
    """Schema for project response."""
    id: int
    status: ProjectStatus
    system_capacity: Optional[float] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Site Survey Schemas ====================

class SiteSurveyCreate(BaseModel):
    """Schema for creating site survey."""
    survey_date: Optional[str] = None
    surveyor_name: Optional[str] = None
    survey_type: str = "preliminary"
    site_area: Optional[float] = None
    site_length: Optional[float] = None
    site_width: Optional[float] = None
    terrain_type: Optional[str] = None
    soil_type: Optional[str] = None
    trees: Optional[List[Dict]] = []
    buildings: Optional[List[Dict]] = []
    observations: Optional[str] = None


# ==================== Shadow Analysis Schemas ====================

class ShadowAnalysisCreate(BaseModel):
    """Schema for creating shadow analysis."""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    panel_tilt: Optional[float] = 25
    panel_azimuth: Optional[float] = 180
    analysis_type: str = "annual"
    obstructions: List[Dict] = []
    trees: Optional[List[Dict]] = []
    buildings: Optional[List[Dict]] = []


# ==================== Risk Assessment Schemas ====================

class RiskAssessmentCreate(BaseModel):
    """Schema for creating risk assessment."""
    assessor_name: Optional[str] = None
    assessment_type: str = "detailed"
    distance_from_coast: Optional[float] = 1000
    seismic_zone: Optional[str] = "Zone 2"
    flood_zone: Optional[str] = "X"
    thunderstorm_days: Optional[int] = 30
    hail_days_per_year: Optional[int] = 2


# ==================== Financial Model Schemas ====================

class FinancialModelCreate(BaseModel):
    """Schema for creating financial model."""
    model_name: Optional[str] = None
    ppa_rate: Optional[float] = 0.08
    ppa_escalation_rate: Optional[float] = 0.02
    project_life: Optional[int] = 25
    discount_rate: Optional[float] = 0.08
    debt_percentage: Optional[float] = 70
    interest_rate: Optional[float] = 0.08
    loan_term: Optional[int] = 15
    capex: Optional[Dict] = {}
    opex: Optional[Dict] = {}


# ==================== Report Schemas ====================

class ReportCreate(BaseModel):
    """Schema for creating report."""
    report_type: ReportType
    report_format: ReportFormat = ReportFormat.PDF
    include_sections: Optional[Dict] = None


# ==================== Response Schemas ====================

class AnalysisResponse(BaseModel):
    """Generic analysis response."""
    status: str
    data: Dict[str, Any]
    message: Optional[str] = None
