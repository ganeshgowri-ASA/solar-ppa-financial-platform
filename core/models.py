"""
SQLAlchemy ORM models for Solar PPA Financial Platform.

This module defines all database tables and relationships:
- Project management
- Site surveys and geospatial data
- Shadow analysis results
- Risk assessments
- Weather data integration
- Solar potential calculations
- Layout designs
- Component selections
- Financial models
- User management and audit logs
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from core.database import Base


# Mixins for common fields

class TimestampMixin:
    """Mixin for created_at and updated_at timestamps."""

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class SoftDeleteMixin:
    """Mixin for soft delete functionality."""

    is_deleted = Column(Boolean, default=False, nullable=False, index=True)
    deleted_at = Column(DateTime, nullable=True)


# User Management

class User(Base, TimestampMixin):
    """User accounts for authentication and authorization."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    last_login = Column(DateTime, nullable=True)

    # Relationships
    projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', username='{self.username}')>"


# Project Management

class Project(Base, TimestampMixin, SoftDeleteMixin):
    """Main project entity containing all related data."""

    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    location = Column(String(500), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    status = Column(
        Enum("draft", "in_progress", "completed", "archived", name="project_status"),
        default="draft",
        nullable=False,
        index=True,
    )
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    version = Column(Integer, default=1, nullable=False)

    # Project metadata
    client_name = Column(String(255), nullable=True)
    project_type = Column(String(100), nullable=True)
    capacity_kw = Column(Float, nullable=True)
    estimated_cost = Column(Float, nullable=True)

    # JSON field for flexible metadata
    metadata = Column(JSON, nullable=True)

    # Relationships
    owner = relationship("User", back_populates="projects")
    site_survey = relationship("SiteSurvey", back_populates="project", uselist=False, cascade="all, delete-orphan")
    shadow_analyses = relationship("ShadowAnalysis", back_populates="project", cascade="all, delete-orphan")
    risk_assessment = relationship("RiskAssessment", back_populates="project", uselist=False, cascade="all, delete-orphan")
    weather_data = relationship("WeatherData", back_populates="project", cascade="all, delete-orphan")
    solar_potential = relationship("SolarPotential", back_populates="project", uselist=False, cascade="all, delete-orphan")
    layouts = relationship("Layout", back_populates="project", cascade="all, delete-orphan")
    components = relationship("Component", back_populates="project", cascade="all, delete-orphan")
    financial_model = relationship("FinancialModel", back_populates="project", uselist=False, cascade="all, delete-orphan")
    versions = relationship("ProjectVersion", back_populates="project", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_projects_owner_status", "owner_id", "status"),
        Index("ix_projects_location", "latitude", "longitude"),
    )

    def __repr__(self):
        return f"<Project(id={self.id}, name='{self.name}', status='{self.status}')>"


class ProjectVersion(Base, TimestampMixin):
    """Version history for projects."""

    __tablename__ = "project_versions"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    snapshot = Column(JSON, nullable=False)  # Complete project state
    notes = Column(Text, nullable=True)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    project = relationship("Project", back_populates="versions")

    __table_args__ = (
        UniqueConstraint("project_id", "version_number", name="uq_project_version"),
    )

    def __repr__(self):
        return f"<ProjectVersion(id={self.id}, project_id={self.project_id}, version={self.version_number})>"


# Site Survey

class SiteSurvey(Base, TimestampMixin):
    """Site survey data including geospatial information."""

    __tablename__ = "site_surveys"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), unique=True, nullable=False, index=True)

    # Geospatial data (stored as GeoJSON)
    boundary = Column(JSON, nullable=True)  # GeoJSON polygon
    area_sqm = Column(Float, nullable=True)
    area_acres = Column(Float, nullable=True)

    # Site characteristics
    terrain_type = Column(String(100), nullable=True)
    soil_type = Column(String(100), nullable=True)
    slope_degrees = Column(Float, nullable=True)
    orientation = Column(Float, nullable=True)  # Azimuth angle

    # Access and infrastructure
    grid_connection_distance_m = Column(Float, nullable=True)
    road_access = Column(Boolean, default=True)

    # Survey metadata
    survey_date = Column(DateTime, nullable=True)
    surveyor_name = Column(String(255), nullable=True)
    survey_method = Column(String(100), nullable=True)

    # Additional data
    notes = Column(Text, nullable=True)
    attachments = Column(JSON, nullable=True)  # List of file references

    # Relationships
    project = relationship("Project", back_populates="site_survey")

    def __repr__(self):
        return f"<SiteSurvey(id={self.id}, project_id={self.project_id}, area_sqm={self.area_sqm})>"


# Shadow Analysis

class ShadowAnalysis(Base, TimestampMixin):
    """Shadow analysis and shading loss calculations."""

    __tablename__ = "shadow_analyses"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)

    # Analysis parameters
    analysis_date = Column(DateTime, nullable=False)
    time_period_start = Column(DateTime, nullable=True)
    time_period_end = Column(DateTime, nullable=True)

    # Results
    total_shading_loss_percent = Column(Float, nullable=True)
    morning_shading_loss_percent = Column(Float, nullable=True)
    afternoon_shading_loss_percent = Column(Float, nullable=True)
    seasonal_variation = Column(JSON, nullable=True)  # Monthly breakdown

    # Shading sources
    nearby_structures = Column(JSON, nullable=True)  # List of obstruction objects
    vegetation = Column(JSON, nullable=True)
    terrain_shading = Column(JSON, nullable=True)

    # Analysis metadata
    simulation_tool = Column(String(100), nullable=True)
    analysis_method = Column(String(100), nullable=True)
    confidence_level = Column(Float, nullable=True)

    # Detailed results (3D data, hourly/daily patterns)
    detailed_results = Column(JSON, nullable=True)
    notes = Column(Text, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="shadow_analyses")

    __table_args__ = (
        Index("ix_shadow_analysis_project_date", "project_id", "analysis_date"),
    )

    def __repr__(self):
        return f"<ShadowAnalysis(id={self.id}, project_id={self.project_id}, loss={self.total_shading_loss_percent}%)>"


# Risk Assessment

class RiskAssessment(Base, TimestampMixin):
    """Natural calamities and project risk assessment."""

    __tablename__ = "risk_assessments"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), unique=True, nullable=False, index=True)

    # Assessment date
    assessment_date = Column(DateTime, nullable=False)

    # Risk scores (0-100 scale)
    overall_risk_score = Column(Float, nullable=True)
    flood_risk_score = Column(Float, nullable=True)
    earthquake_risk_score = Column(Float, nullable=True)
    cyclone_risk_score = Column(Float, nullable=True)
    lightning_risk_score = Column(Float, nullable=True)
    hail_risk_score = Column(Float, nullable=True)
    fire_risk_score = Column(Float, nullable=True)

    # Historical data
    historical_events = Column(JSON, nullable=True)  # List of past events

    # Mitigation measures
    recommended_measures = Column(JSON, nullable=True)
    implemented_measures = Column(JSON, nullable=True)

    # Insurance considerations
    insurance_requirements = Column(JSON, nullable=True)
    estimated_insurance_cost = Column(Float, nullable=True)

    # Additional analysis
    proximity_to_hazards = Column(JSON, nullable=True)
    vulnerability_assessment = Column(JSON, nullable=True)
    notes = Column(Text, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="risk_assessment")

    def __repr__(self):
        return f"<RiskAssessment(id={self.id}, project_id={self.project_id}, overall_score={self.overall_risk_score})>"


# Weather Data

class WeatherData(Base, TimestampMixin):
    """Weather data from multiple APIs and sources."""

    __tablename__ = "weather_data"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)

    # Data source and period
    data_source = Column(String(100), nullable=False)  # API name
    data_type = Column(String(50), nullable=False)  # 'historical', 'forecast', 'typical_year'
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    fetch_date = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Key weather parameters (averages/aggregates)
    avg_temperature_c = Column(Float, nullable=True)
    avg_irradiance_kwh_m2_day = Column(Float, nullable=True)
    avg_wind_speed_ms = Column(Float, nullable=True)
    avg_humidity_percent = Column(Float, nullable=True)
    avg_precipitation_mm = Column(Float, nullable=True)

    # Annual totals
    annual_ghi_kwh_m2 = Column(Float, nullable=True)  # Global Horizontal Irradiance
    annual_dni_kwh_m2 = Column(Float, nullable=True)  # Direct Normal Irradiance
    annual_dhi_kwh_m2 = Column(Float, nullable=True)  # Diffuse Horizontal Irradiance

    # Detailed time-series data (hourly/daily)
    time_series_data = Column(JSON, nullable=True)

    # Monthly statistics
    monthly_statistics = Column(JSON, nullable=True)

    # Data quality
    data_quality_score = Column(Float, nullable=True)
    missing_data_percent = Column(Float, nullable=True)

    notes = Column(Text, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="weather_data")

    __table_args__ = (
        Index("ix_weather_data_project_source", "project_id", "data_source"),
        Index("ix_weather_data_date_range", "start_date", "end_date"),
    )

    def __repr__(self):
        return f"<WeatherData(id={self.id}, project_id={self.project_id}, source='{self.data_source}')>"


# Solar Potential

class SolarPotential(Base, TimestampMixin):
    """Solar energy generation potential estimates."""

    __tablename__ = "solar_potentials"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), unique=True, nullable=False, index=True)

    # Calculation date and method
    calculation_date = Column(DateTime, nullable=False)
    calculation_method = Column(String(100), nullable=True)

    # System capacity
    system_capacity_kw = Column(Float, nullable=False)
    system_capacity_kwp = Column(Float, nullable=True)  # Peak capacity

    # Annual generation estimates
    annual_generation_kwh = Column(Float, nullable=True)
    annual_generation_kwh_kwp = Column(Float, nullable=True)  # Specific yield

    # Performance metrics
    capacity_factor_percent = Column(Float, nullable=True)
    performance_ratio_percent = Column(Float, nullable=True)

    # Loss factors
    shading_loss_percent = Column(Float, nullable=True)
    soiling_loss_percent = Column(Float, nullable=True)
    temperature_loss_percent = Column(Float, nullable=True)
    inverter_loss_percent = Column(Float, nullable=True)
    dc_cable_loss_percent = Column(Float, nullable=True)
    ac_cable_loss_percent = Column(Float, nullable=True)
    transformer_loss_percent = Column(Float, nullable=True)
    total_losses_percent = Column(Float, nullable=True)

    # Monthly generation profile
    monthly_generation = Column(JSON, nullable=True)
    hourly_generation_profile = Column(JSON, nullable=True)

    # Degradation and long-term projection
    degradation_rate_percent_year = Column(Float, default=0.5)
    projected_25_year_generation = Column(JSON, nullable=True)

    # Uncertainty and confidence
    p50_generation_kwh = Column(Float, nullable=True)
    p90_generation_kwh = Column(Float, nullable=True)
    confidence_interval = Column(JSON, nullable=True)

    notes = Column(Text, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="solar_potential")

    def __repr__(self):
        return f"<SolarPotential(id={self.id}, project_id={self.project_id}, capacity={self.system_capacity_kw}kW)>"


# Layout Design

class Layout(Base, TimestampMixin, SoftDeleteMixin):
    """AutoCAD layout designs and configurations."""

    __tablename__ = "layouts"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)

    # Layout metadata
    layout_name = Column(String(255), nullable=False)
    layout_version = Column(Integer, default=1, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    # File references
    dxf_file_path = Column(String(500), nullable=True)
    pdf_file_path = Column(String(500), nullable=True)
    thumbnail_path = Column(String(500), nullable=True)

    # Layout specifications
    total_modules = Column(Integer, nullable=True)
    modules_per_string = Column(Integer, nullable=True)
    number_of_strings = Column(Integer, nullable=True)
    module_orientation = Column(String(50), nullable=True)  # 'portrait' or 'landscape'
    tilt_angle = Column(Float, nullable=True)
    azimuth = Column(Float, nullable=True)
    row_spacing_m = Column(Float, nullable=True)

    # Area utilization
    total_array_area_sqm = Column(Float, nullable=True)
    ground_coverage_ratio = Column(Float, nullable=True)

    # Design parameters
    design_parameters = Column(JSON, nullable=True)

    # Annotations and notes
    notes = Column(Text, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="layouts")

    __table_args__ = (
        Index("ix_layouts_project_active", "project_id", "is_active"),
    )

    def __repr__(self):
        return f"<Layout(id={self.id}, name='{self.layout_name}', modules={self.total_modules})>"


# Component Selection

class Component(Base, TimestampMixin):
    """BOS (Balance of System) components and electrical design."""

    __tablename__ = "components"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)

    # Component type
    component_type = Column(
        Enum("module", "inverter", "transformer", "cable", "structure", "other", name="component_type"),
        nullable=False,
        index=True,
    )
    component_category = Column(String(100), nullable=True)

    # Component details
    manufacturer = Column(String(255), nullable=True)
    model = Column(String(255), nullable=True)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=True)
    total_price = Column(Float, nullable=True)

    # Technical specifications
    specifications = Column(JSON, nullable=True)

    # Module-specific fields
    module_power_wp = Column(Float, nullable=True)
    module_efficiency_percent = Column(Float, nullable=True)
    module_technology = Column(String(100), nullable=True)

    # Inverter-specific fields
    inverter_power_kw = Column(Float, nullable=True)
    inverter_efficiency_percent = Column(Float, nullable=True)
    inverter_type = Column(String(100), nullable=True)

    # Supplier information
    supplier = Column(String(255), nullable=True)
    lead_time_days = Column(Integer, nullable=True)
    warranty_years = Column(Integer, nullable=True)

    # Status
    selection_status = Column(
        Enum("proposed", "approved", "ordered", "delivered", name="component_status"),
        default="proposed",
        nullable=False,
    )

    notes = Column(Text, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="components")

    __table_args__ = (
        Index("ix_components_project_type", "project_id", "component_type"),
    )

    def __repr__(self):
        return f"<Component(id={self.id}, type='{self.component_type}', model='{self.model}', qty={self.quantity})>"


# Financial Model

class FinancialModel(Base, TimestampMixin):
    """Financial modeling and PPA metrics."""

    __tablename__ = "financial_models"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), unique=True, nullable=False, index=True)

    # Model metadata
    model_date = Column(DateTime, nullable=False)
    model_version = Column(Integer, default=1, nullable=False)

    # Capital costs (CAPEX)
    module_cost = Column(Float, nullable=True)
    inverter_cost = Column(Float, nullable=True)
    structure_cost = Column(Float, nullable=True)
    electrical_bos_cost = Column(Float, nullable=True)
    installation_cost = Column(Float, nullable=True)
    land_cost = Column(Float, nullable=True)
    development_cost = Column(Float, nullable=True)
    total_capex = Column(Float, nullable=True)
    capex_per_watt = Column(Float, nullable=True)

    # Operating costs (OPEX)
    annual_om_cost = Column(Float, nullable=True)
    annual_insurance_cost = Column(Float, nullable=True)
    annual_land_lease = Column(Float, nullable=True)
    annual_admin_cost = Column(Float, nullable=True)
    total_annual_opex = Column(Float, nullable=True)

    # Revenue assumptions
    ppa_tariff = Column(Float, nullable=True)  # Price per kWh
    escalation_rate_percent = Column(Float, nullable=True)
    ppa_duration_years = Column(Integer, nullable=True)

    # Financial metrics
    project_irr_percent = Column(Float, nullable=True)
    equity_irr_percent = Column(Float, nullable=True)
    npv = Column(Float, nullable=True)
    payback_period_years = Column(Float, nullable=True)
    lcoe = Column(Float, nullable=True)  # Levelized Cost of Energy

    # Financing structure
    equity_percent = Column(Float, nullable=True)
    debt_percent = Column(Float, nullable=True)
    debt_interest_rate_percent = Column(Float, nullable=True)
    debt_tenure_years = Column(Integer, nullable=True)

    # Cash flow projections
    cash_flow_projections = Column(JSON, nullable=True)  # Year-by-year

    # Sensitivity analysis
    sensitivity_analysis = Column(JSON, nullable=True)

    # Assumptions and notes
    assumptions = Column(JSON, nullable=True)
    notes = Column(Text, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="financial_model")

    def __repr__(self):
        return f"<FinancialModel(id={self.id}, project_id={self.project_id}, IRR={self.project_irr_percent}%)>"


# Audit Logging

class AuditLog(Base):
    """Audit trail for all database operations."""

    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # User and action
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    action = Column(String(50), nullable=False)  # 'create', 'read', 'update', 'delete'

    # Target entity
    entity_type = Column(String(100), nullable=False, index=True)
    entity_id = Column(Integer, nullable=True)

    # Changes made
    changes = Column(JSON, nullable=True)  # Old and new values

    # Request metadata
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(String(500), nullable=True)
    request_id = Column(String(100), nullable=True)

    # Additional context
    notes = Column(Text, nullable=True)

    # Relationships
    user = relationship("User", back_populates="audit_logs")

    __table_args__ = (
        Index("ix_audit_logs_entity", "entity_type", "entity_id"),
        Index("ix_audit_logs_user_timestamp", "user_id", "timestamp"),
    )

    def __repr__(self):
        return f"<AuditLog(id={self.id}, action='{self.action}', entity='{self.entity_type}:{self.entity_id}')>"
