"""Database models for Solar PPA Financial Platform."""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    Float,
    String,
    DateTime,
    Boolean,
    Text,
    ForeignKey,
    JSON,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import os

Base = declarative_base()


class Project(Base):
    """Main project model."""

    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    location = Column(String(500))
    latitude = Column(Float)
    longitude = Column(Float)
    elevation = Column(Float)
    area_sqm = Column(Float)
    capacity_kw = Column(Float)
    status = Column(String(50), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    site_survey = relationship("SiteSurvey", back_populates="project", uselist=False)
    shadow_analysis = relationship("ShadowAnalysis", back_populates="project")
    risk_assessment = relationship("RiskAssessment", back_populates="project", uselist=False)
    weather_data = relationship("WeatherData", back_populates="project")
    solar_potential = relationship("SolarPotential", back_populates="project", uselist=False)
    financial_model = relationship("FinancialModel", back_populates="project", uselist=False)


class SiteSurvey(Base):
    """Site survey data model."""

    __tablename__ = "site_surveys"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    polygon_coordinates = Column(JSON)
    area_sqm = Column(Float)
    area_acres = Column(Float)
    area_hectares = Column(Float)
    perimeter_m = Column(Float)
    elevation_m = Column(Float)
    slope_degree = Column(Float)
    aspect_degree = Column(Float)
    land_use = Column(String(100))
    soil_type = Column(String(100))
    access_road = Column(Boolean, default=False)
    grid_connection_distance_m = Column(Float)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    project = relationship("Project", back_populates="site_survey")


class ShadowAnalysis(Base):
    """Shadow analysis results model."""

    __tablename__ = "shadow_analyses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    analysis_date = Column(DateTime)
    season = Column(String(20))  # summer, winter, equinox
    hour = Column(Integer)
    shadow_loss_percentage = Column(Float)
    shading_coefficient = Column(Float)
    obstruction_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    project = relationship("Project", back_populates="shadow_analysis")


class RiskAssessment(Base):
    """Risk assessment model."""

    __tablename__ = "risk_assessments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    earthquake_score = Column(Float)
    flood_score = Column(Float)
    cyclone_score = Column(Float)
    lightning_score = Column(Float)
    hailstorm_score = Column(Float)
    landslide_score = Column(Float)
    composite_risk_score = Column(Float)
    risk_level = Column(String(20))  # low, medium, high
    mitigation_recommendations = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    project = relationship("Project", back_populates="risk_assessment")


class WeatherData(Base):
    """Weather data model."""

    __tablename__ = "weather_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    timestamp = Column(DateTime)
    ghi = Column(Float)  # Global Horizontal Irradiance
    dni = Column(Float)  # Direct Normal Irradiance
    dhi = Column(Float)  # Diffuse Horizontal Irradiance
    temperature = Column(Float)
    wind_speed = Column(Float)
    rainfall = Column(Float)
    humidity = Column(Float)
    uv_index = Column(Float)
    cloud_cover = Column(Float)
    data_source = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    project = relationship("Project", back_populates="weather_data")


class SolarPotential(Base):
    """Solar potential analysis model."""

    __tablename__ = "solar_potentials"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    annual_ghi = Column(Float)
    peak_sun_hours = Column(Float)
    sunshine_days = Column(Integer)
    optimal_tilt = Column(Float)
    optimal_azimuth = Column(Float)
    performance_ratio = Column(Float)
    annual_energy_p50 = Column(Float)
    annual_energy_p90 = Column(Float)
    specific_yield = Column(Float)
    capacity_utilization_factor = Column(Float)
    simulation_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    project = relationship("Project", back_populates="solar_potential")


class FinancialModel(Base):
    """Financial model results."""

    __tablename__ = "financial_models"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    # CAPEX
    total_capex = Column(Float)
    module_cost = Column(Float)
    inverter_cost = Column(Float)
    structure_cost = Column(Float)
    cable_cost = Column(Float)
    civil_cost = Column(Float)
    other_cost = Column(Float)

    # Financing
    debt_amount = Column(Float)
    equity_amount = Column(Float)
    debt_interest_rate = Column(Float)
    debt_tenure_years = Column(Integer)

    # Revenue
    ppa_tariff = Column(Float)
    ppa_escalation = Column(Float)
    annual_generation_p50 = Column(Float)

    # OPEX
    annual_opex = Column(Float)

    # Metrics
    irr = Column(Float)
    equity_irr = Column(Float)
    npv = Column(Float)
    lcoe = Column(Float)
    payback_period = Column(Float)
    min_dscr = Column(Float)
    avg_dscr = Column(Float)
    roe = Column(Float)
    roa = Column(Float)

    # Cash flows (25 years)
    cash_flows = Column(JSON)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    project = relationship("Project", back_populates="financial_model")


class Component(Base):
    """BOS component catalog."""

    __tablename__ = "components"

    id = Column(Integer, primary_key=True, autoincrement=True)
    component_type = Column(String(50))  # module, inverter, cable, etc.
    manufacturer = Column(String(200))
    model = Column(String(200))
    specifications = Column(JSON)
    cost = Column(Float)
    warranty_years = Column(Integer)
    efficiency = Column(Float)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Report(Base):
    """Generated reports."""

    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    report_type = Column(String(50))  # technical, financial, bankability
    format = Column(String(20))  # pdf, docx, pptx, xlsx
    file_path = Column(String(500))
    generated_at = Column(DateTime, default=datetime.utcnow)


# Database initialization
def init_database(database_url: str = None):
    """
    Initialize database and create tables.

    Args:
        database_url: Database connection URL
    """
    if database_url is None:
        database_url = os.getenv(
            "DATABASE_URL",
            "sqlite:///data/databases/solar_ppa.db"
        )

    engine = create_engine(database_url, echo=False)
    Base.metadata.create_all(engine)
    return engine


def get_session(engine):
    """
    Get database session.

    Args:
        engine: SQLAlchemy engine

    Returns:
        Database session
    """
    Session = sessionmaker(bind=engine)
    return Session()
