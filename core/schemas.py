"""
Pydantic schemas for request/response validation and serialization.

This module provides:
- Request validation schemas (Create, Update)
- Response schemas with ORM mapping
- Nested schemas for related entities
- Data validation and type checking
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# Base schemas with common configuration

class BaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(from_attributes=True)


# User Schemas

class UserBase(BaseSchema):
    """Base user schema with common fields."""

    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    full_name: Optional[str] = Field(None, max_length=255)


class UserCreate(UserBase):
    """Schema for creating a new user."""

    password: str = Field(..., min_length=8)


class UserUpdate(BaseSchema):
    """Schema for updating an existing user."""

    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    full_name: Optional[str] = Field(None, max_length=255)
    password: Optional[str] = Field(None, min_length=8)
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Schema for user response."""

    id: int
    is_active: bool
    is_superuser: bool
    last_login: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


# Project Schemas

class ProjectBase(BaseSchema):
    """Base project schema."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    location: Optional[str] = Field(None, max_length=500)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    client_name: Optional[str] = Field(None, max_length=255)
    project_type: Optional[str] = Field(None, max_length=100)
    capacity_kw: Optional[float] = Field(None, gt=0)
    estimated_cost: Optional[float] = Field(None, ge=0)
    metadata: Optional[Dict[str, Any]] = None


class ProjectCreate(ProjectBase):
    """Schema for creating a new project."""

    pass


class ProjectUpdate(BaseSchema):
    """Schema for updating an existing project."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    location: Optional[str] = Field(None, max_length=500)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    status: Optional[str] = Field(None, pattern="^(draft|in_progress|completed|archived)$")
    client_name: Optional[str] = Field(None, max_length=255)
    project_type: Optional[str] = Field(None, max_length=100)
    capacity_kw: Optional[float] = Field(None, gt=0)
    estimated_cost: Optional[float] = Field(None, ge=0)
    metadata: Optional[Dict[str, Any]] = None


class ProjectResponse(ProjectBase):
    """Schema for project response."""

    id: int
    status: str
    owner_id: int
    version: int
    is_deleted: bool
    created_at: datetime
    updated_at: datetime


# Site Survey Schemas

class SiteSurveyBase(BaseSchema):
    """Base site survey schema."""

    boundary: Optional[Dict[str, Any]] = None
    area_sqm: Optional[float] = Field(None, gt=0)
    area_acres: Optional[float] = Field(None, gt=0)
    terrain_type: Optional[str] = Field(None, max_length=100)
    soil_type: Optional[str] = Field(None, max_length=100)
    slope_degrees: Optional[float] = Field(None, ge=0, le=90)
    orientation: Optional[float] = Field(None, ge=0, lt=360)
    grid_connection_distance_m: Optional[float] = Field(None, ge=0)
    road_access: bool = True
    survey_date: Optional[datetime] = None
    surveyor_name: Optional[str] = Field(None, max_length=255)
    survey_method: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None
    attachments: Optional[List[Dict[str, Any]]] = None


class SiteSurveyCreate(SiteSurveyBase):
    """Schema for creating a site survey."""

    project_id: int


class SiteSurveyUpdate(SiteSurveyBase):
    """Schema for updating a site survey."""

    pass


class SiteSurveyResponse(SiteSurveyBase):
    """Schema for site survey response."""

    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime


# Shadow Analysis Schemas

class ShadowAnalysisBase(BaseSchema):
    """Base shadow analysis schema."""

    analysis_date: datetime
    time_period_start: Optional[datetime] = None
    time_period_end: Optional[datetime] = None
    total_shading_loss_percent: Optional[float] = Field(None, ge=0, le=100)
    morning_shading_loss_percent: Optional[float] = Field(None, ge=0, le=100)
    afternoon_shading_loss_percent: Optional[float] = Field(None, ge=0, le=100)
    seasonal_variation: Optional[Dict[str, Any]] = None
    nearby_structures: Optional[List[Dict[str, Any]]] = None
    vegetation: Optional[Dict[str, Any]] = None
    terrain_shading: Optional[Dict[str, Any]] = None
    simulation_tool: Optional[str] = Field(None, max_length=100)
    analysis_method: Optional[str] = Field(None, max_length=100)
    confidence_level: Optional[float] = Field(None, ge=0, le=1)
    detailed_results: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class ShadowAnalysisCreate(ShadowAnalysisBase):
    """Schema for creating a shadow analysis."""

    project_id: int


class ShadowAnalysisUpdate(ShadowAnalysisBase):
    """Schema for updating a shadow analysis."""

    analysis_date: Optional[datetime] = None


class ShadowAnalysisResponse(ShadowAnalysisBase):
    """Schema for shadow analysis response."""

    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime


# Risk Assessment Schemas

class RiskAssessmentBase(BaseSchema):
    """Base risk assessment schema."""

    assessment_date: datetime
    overall_risk_score: Optional[float] = Field(None, ge=0, le=100)
    flood_risk_score: Optional[float] = Field(None, ge=0, le=100)
    earthquake_risk_score: Optional[float] = Field(None, ge=0, le=100)
    cyclone_risk_score: Optional[float] = Field(None, ge=0, le=100)
    lightning_risk_score: Optional[float] = Field(None, ge=0, le=100)
    hail_risk_score: Optional[float] = Field(None, ge=0, le=100)
    fire_risk_score: Optional[float] = Field(None, ge=0, le=100)
    historical_events: Optional[List[Dict[str, Any]]] = None
    recommended_measures: Optional[List[Dict[str, Any]]] = None
    implemented_measures: Optional[List[Dict[str, Any]]] = None
    insurance_requirements: Optional[Dict[str, Any]] = None
    estimated_insurance_cost: Optional[float] = Field(None, ge=0)
    proximity_to_hazards: Optional[Dict[str, Any]] = None
    vulnerability_assessment: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class RiskAssessmentCreate(RiskAssessmentBase):
    """Schema for creating a risk assessment."""

    project_id: int


class RiskAssessmentUpdate(RiskAssessmentBase):
    """Schema for updating a risk assessment."""

    assessment_date: Optional[datetime] = None


class RiskAssessmentResponse(RiskAssessmentBase):
    """Schema for risk assessment response."""

    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime


# Weather Data Schemas

class WeatherDataBase(BaseSchema):
    """Base weather data schema."""

    data_source: str = Field(..., max_length=100)
    data_type: str = Field(..., max_length=50)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    avg_temperature_c: Optional[float] = None
    avg_irradiance_kwh_m2_day: Optional[float] = Field(None, ge=0)
    avg_wind_speed_ms: Optional[float] = Field(None, ge=0)
    avg_humidity_percent: Optional[float] = Field(None, ge=0, le=100)
    avg_precipitation_mm: Optional[float] = Field(None, ge=0)
    annual_ghi_kwh_m2: Optional[float] = Field(None, ge=0)
    annual_dni_kwh_m2: Optional[float] = Field(None, ge=0)
    annual_dhi_kwh_m2: Optional[float] = Field(None, ge=0)
    time_series_data: Optional[Dict[str, Any]] = None
    monthly_statistics: Optional[Dict[str, Any]] = None
    data_quality_score: Optional[float] = Field(None, ge=0, le=100)
    missing_data_percent: Optional[float] = Field(None, ge=0, le=100)
    notes: Optional[str] = None


class WeatherDataCreate(WeatherDataBase):
    """Schema for creating weather data."""

    project_id: int


class WeatherDataUpdate(BaseSchema):
    """Schema for updating weather data."""

    time_series_data: Optional[Dict[str, Any]] = None
    monthly_statistics: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class WeatherDataResponse(WeatherDataBase):
    """Schema for weather data response."""

    id: int
    project_id: int
    fetch_date: datetime
    created_at: datetime
    updated_at: datetime


# Solar Potential Schemas

class SolarPotentialBase(BaseSchema):
    """Base solar potential schema."""

    calculation_date: datetime
    calculation_method: Optional[str] = Field(None, max_length=100)
    system_capacity_kw: float = Field(..., gt=0)
    system_capacity_kwp: Optional[float] = Field(None, gt=0)
    annual_generation_kwh: Optional[float] = Field(None, gt=0)
    annual_generation_kwh_kwp: Optional[float] = Field(None, gt=0)
    capacity_factor_percent: Optional[float] = Field(None, ge=0, le=100)
    performance_ratio_percent: Optional[float] = Field(None, ge=0, le=100)
    shading_loss_percent: Optional[float] = Field(None, ge=0, le=100)
    soiling_loss_percent: Optional[float] = Field(None, ge=0, le=100)
    temperature_loss_percent: Optional[float] = Field(None, ge=0, le=100)
    inverter_loss_percent: Optional[float] = Field(None, ge=0, le=100)
    dc_cable_loss_percent: Optional[float] = Field(None, ge=0, le=100)
    ac_cable_loss_percent: Optional[float] = Field(None, ge=0, le=100)
    transformer_loss_percent: Optional[float] = Field(None, ge=0, le=100)
    total_losses_percent: Optional[float] = Field(None, ge=0, le=100)
    monthly_generation: Optional[Dict[str, Any]] = None
    hourly_generation_profile: Optional[Dict[str, Any]] = None
    degradation_rate_percent_year: float = Field(0.5, ge=0, le=5)
    projected_25_year_generation: Optional[Dict[str, Any]] = None
    p50_generation_kwh: Optional[float] = Field(None, gt=0)
    p90_generation_kwh: Optional[float] = Field(None, gt=0)
    confidence_interval: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class SolarPotentialCreate(SolarPotentialBase):
    """Schema for creating solar potential."""

    project_id: int


class SolarPotentialUpdate(BaseSchema):
    """Schema for updating solar potential."""

    calculation_date: Optional[datetime] = None
    calculation_method: Optional[str] = Field(None, max_length=100)
    system_capacity_kw: Optional[float] = Field(None, gt=0)
    annual_generation_kwh: Optional[float] = Field(None, gt=0)
    monthly_generation: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class SolarPotentialResponse(SolarPotentialBase):
    """Schema for solar potential response."""

    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime


# Layout Schemas

class LayoutBase(BaseSchema):
    """Base layout schema."""

    layout_name: str = Field(..., max_length=255)
    layout_version: int = Field(1, ge=1)
    is_active: bool = True
    dxf_file_path: Optional[str] = Field(None, max_length=500)
    pdf_file_path: Optional[str] = Field(None, max_length=500)
    thumbnail_path: Optional[str] = Field(None, max_length=500)
    total_modules: Optional[int] = Field(None, gt=0)
    modules_per_string: Optional[int] = Field(None, gt=0)
    number_of_strings: Optional[int] = Field(None, gt=0)
    module_orientation: Optional[str] = Field(None, pattern="^(portrait|landscape)$")
    tilt_angle: Optional[float] = Field(None, ge=0, le=90)
    azimuth: Optional[float] = Field(None, ge=0, lt=360)
    row_spacing_m: Optional[float] = Field(None, gt=0)
    total_array_area_sqm: Optional[float] = Field(None, gt=0)
    ground_coverage_ratio: Optional[float] = Field(None, ge=0, le=1)
    design_parameters: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class LayoutCreate(LayoutBase):
    """Schema for creating a layout."""

    project_id: int


class LayoutUpdate(BaseSchema):
    """Schema for updating a layout."""

    layout_name: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None
    dxf_file_path: Optional[str] = Field(None, max_length=500)
    notes: Optional[str] = None


class LayoutResponse(LayoutBase):
    """Schema for layout response."""

    id: int
    project_id: int
    is_deleted: bool
    created_at: datetime
    updated_at: datetime


# Component Schemas

class ComponentBase(BaseSchema):
    """Base component schema."""

    component_type: str = Field(..., pattern="^(module|inverter|transformer|cable|structure|other)$")
    component_category: Optional[str] = Field(None, max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=255)
    model: Optional[str] = Field(None, max_length=255)
    quantity: int = Field(..., gt=0)
    unit_price: Optional[float] = Field(None, ge=0)
    total_price: Optional[float] = Field(None, ge=0)
    specifications: Optional[Dict[str, Any]] = None
    module_power_wp: Optional[float] = Field(None, gt=0)
    module_efficiency_percent: Optional[float] = Field(None, ge=0, le=100)
    module_technology: Optional[str] = Field(None, max_length=100)
    inverter_power_kw: Optional[float] = Field(None, gt=0)
    inverter_efficiency_percent: Optional[float] = Field(None, ge=0, le=100)
    inverter_type: Optional[str] = Field(None, max_length=100)
    supplier: Optional[str] = Field(None, max_length=255)
    lead_time_days: Optional[int] = Field(None, ge=0)
    warranty_years: Optional[int] = Field(None, ge=0)
    selection_status: str = Field("proposed", pattern="^(proposed|approved|ordered|delivered)$")
    notes: Optional[str] = None


class ComponentCreate(ComponentBase):
    """Schema for creating a component."""

    project_id: int


class ComponentUpdate(BaseSchema):
    """Schema for updating a component."""

    quantity: Optional[int] = Field(None, gt=0)
    unit_price: Optional[float] = Field(None, ge=0)
    total_price: Optional[float] = Field(None, ge=0)
    selection_status: Optional[str] = Field(None, pattern="^(proposed|approved|ordered|delivered)$")
    notes: Optional[str] = None


class ComponentResponse(ComponentBase):
    """Schema for component response."""

    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime


# Financial Model Schemas

class FinancialModelBase(BaseSchema):
    """Base financial model schema."""

    model_date: datetime
    model_version: int = Field(1, ge=1)
    module_cost: Optional[float] = Field(None, ge=0)
    inverter_cost: Optional[float] = Field(None, ge=0)
    structure_cost: Optional[float] = Field(None, ge=0)
    electrical_bos_cost: Optional[float] = Field(None, ge=0)
    installation_cost: Optional[float] = Field(None, ge=0)
    land_cost: Optional[float] = Field(None, ge=0)
    development_cost: Optional[float] = Field(None, ge=0)
    total_capex: Optional[float] = Field(None, ge=0)
    capex_per_watt: Optional[float] = Field(None, ge=0)
    annual_om_cost: Optional[float] = Field(None, ge=0)
    annual_insurance_cost: Optional[float] = Field(None, ge=0)
    annual_land_lease: Optional[float] = Field(None, ge=0)
    annual_admin_cost: Optional[float] = Field(None, ge=0)
    total_annual_opex: Optional[float] = Field(None, ge=0)
    ppa_tariff: Optional[float] = Field(None, gt=0)
    escalation_rate_percent: Optional[float] = Field(None, ge=0)
    ppa_duration_years: Optional[int] = Field(None, gt=0)
    project_irr_percent: Optional[float] = None
    equity_irr_percent: Optional[float] = None
    npv: Optional[float] = None
    payback_period_years: Optional[float] = Field(None, gt=0)
    lcoe: Optional[float] = Field(None, gt=0)
    equity_percent: Optional[float] = Field(None, ge=0, le=100)
    debt_percent: Optional[float] = Field(None, ge=0, le=100)
    debt_interest_rate_percent: Optional[float] = Field(None, ge=0)
    debt_tenure_years: Optional[int] = Field(None, gt=0)
    cash_flow_projections: Optional[Dict[str, Any]] = None
    sensitivity_analysis: Optional[Dict[str, Any]] = None
    assumptions: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class FinancialModelCreate(FinancialModelBase):
    """Schema for creating a financial model."""

    project_id: int


class FinancialModelUpdate(BaseSchema):
    """Schema for updating a financial model."""

    model_date: Optional[datetime] = None
    total_capex: Optional[float] = Field(None, ge=0)
    total_annual_opex: Optional[float] = Field(None, ge=0)
    ppa_tariff: Optional[float] = Field(None, gt=0)
    cash_flow_projections: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class FinancialModelResponse(FinancialModelBase):
    """Schema for financial model response."""

    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime


# Project Export Schema

class ProjectExport(BaseSchema):
    """Complete project export with all related data."""

    project: ProjectResponse
    site_survey: Optional[SiteSurveyResponse] = None
    shadow_analyses: List[ShadowAnalysisResponse] = []
    risk_assessment: Optional[RiskAssessmentResponse] = None
    weather_data: List[WeatherDataResponse] = []
    solar_potential: Optional[SolarPotentialResponse] = None
    layouts: List[LayoutResponse] = []
    components: List[ComponentResponse] = []
    financial_model: Optional[FinancialModelResponse] = None


# Authentication Schemas

class Token(BaseSchema):
    """JWT token response."""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseSchema):
    """Token payload data."""

    username: Optional[str] = None
    user_id: Optional[int] = None


class LoginRequest(BaseSchema):
    """Login request schema."""

    username: str
    password: str


# Pagination Schemas

class PaginationParams(BaseSchema):
    """Pagination parameters."""

    skip: int = Field(0, ge=0)
    limit: int = Field(100, ge=1, le=1000)


class PaginatedResponse(BaseSchema):
    """Generic paginated response."""

    total: int
    skip: int
    limit: int
    items: List[Any]
