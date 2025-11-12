"""Project and site models."""

from sqlalchemy import Column, String, Float, Integer, JSON, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum

from backend.models.base import BaseModel


class ProjectStatus(str, enum.Enum):
    """Project status enumeration."""
    PLANNING = "planning"
    SITE_SURVEY = "site_survey"
    DESIGN = "design"
    FINANCIAL_ANALYSIS = "financial_analysis"
    APPROVED = "approved"
    CONSTRUCTION = "construction"
    OPERATIONAL = "operational"
    DECOMMISSIONED = "decommissioned"


class ProjectType(str, enum.Enum):
    """Project type enumeration."""
    ROOFTOP = "rooftop"
    GROUND_MOUNT = "ground_mount"
    FLOATING = "floating"
    HYBRID = "hybrid"


class Project(BaseModel):
    """Solar project model."""

    __tablename__ = "projects"

    # Basic Information
    name = Column(String(255), nullable=False, index=True)
    description = Column(String(1000))
    project_type = Column(SQLEnum(ProjectType), nullable=False)
    status = Column(SQLEnum(ProjectStatus), default=ProjectStatus.PLANNING, nullable=False)

    # Location
    address = Column(String(500))
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100))
    postal_code = Column(String(20))
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    elevation = Column(Float)  # meters above sea level
    timezone = Column(String(50))

    # Site Characteristics
    site_area = Column(Float)  # square meters
    available_area = Column(Float)  # square meters available for panels
    roof_type = Column(String(100))  # for rooftop projects
    roof_age = Column(Integer)  # years
    roof_condition = Column(String(50))

    # Electrical
    grid_connection_voltage = Column(Float)  # kV
    distance_to_grid = Column(Float)  # meters
    existing_load = Column(Float)  # kW
    sanctioned_load = Column(Float)  # kW

    # System Design
    system_capacity = Column(Float)  # kW
    num_panels = Column(Integer)
    panel_model = Column(String(100))
    panel_wattage = Column(Float)  # W
    inverter_model = Column(String(100))
    inverter_capacity = Column(Float)  # kW
    mounting_type = Column(String(100))
    tilt_angle = Column(Float)  # degrees
    azimuth_angle = Column(Float)  # degrees

    # Financial
    estimated_cost = Column(Float)  # USD
    cost_per_watt = Column(Float)  # USD/W
    ppa_rate = Column(Float)  # USD/kWh
    contract_duration = Column(Integer)  # years

    # Analysis Results (stored as JSON)
    solar_analysis = Column(JSON)
    shadow_analysis = Column(JSON)
    weather_analysis = Column(JSON)
    risk_assessment = Column(JSON)
    financial_analysis = Column(JSON)

    # Metadata
    client_name = Column(String(255))
    client_contact = Column(String(100))
    client_email = Column(String(100))
    assigned_engineer = Column(String(255))

    # Flags
    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)

    # Relationships
    site_surveys = relationship("SiteSurvey", back_populates="project", cascade="all, delete-orphan")
    shadow_analyses = relationship("ShadowAnalysis", back_populates="project", cascade="all, delete-orphan")
    weather_data = relationship("WeatherData", back_populates="project", cascade="all, delete-orphan")
    risk_assessments = relationship("RiskAssessment", back_populates="project", cascade="all, delete-orphan")
    financial_models = relationship("FinancialModel", back_populates="project", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="project", cascade="all, delete-orphan")
