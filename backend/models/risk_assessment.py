"""Risk assessment models."""

from sqlalchemy import Column, String, Float, Integer, JSON, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum

from backend.models.base import BaseModel


class RiskLevel(str, enum.Enum):
    """Risk level enumeration."""
    VERY_LOW = "very_low"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    VERY_HIGH = "very_high"
    EXTREME = "extreme"


class RiskAssessment(BaseModel):
    """Risk assessment model."""

    __tablename__ = "risk_assessments"

    # Foreign Keys
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)

    # Assessment Information
    assessment_date = Column(String(50))
    assessor_name = Column(String(255))
    assessment_type = Column(String(50))  # preliminary, detailed, final

    # Overall Risk
    overall_risk_level = Column(SQLEnum(RiskLevel))
    overall_risk_score = Column(Float)  # 0-100
    risk_category = Column(String(50))  # low_risk, medium_risk, high_risk

    # ==================== Natural Calamities ====================

    # Cyclone/Hurricane Risk
    cyclone_risk_level = Column(SQLEnum(RiskLevel))
    cyclone_risk_score = Column(Float)
    cyclone_zone = Column(String(50))
    historical_cyclones = Column(JSON)  # historical events
    cyclone_frequency = Column(Float)  # events per year
    max_wind_speed_expected = Column(Float)  # km/h
    cyclone_season_months = Column(JSON)
    distance_from_coast = Column(Float)  # km
    cyclone_mitigation_measures = Column(JSON)

    # Earthquake Risk
    earthquake_risk_level = Column(SQLEnum(RiskLevel))
    earthquake_risk_score = Column(Float)
    seismic_zone = Column(String(50))
    historical_earthquakes = Column(JSON)
    expected_pga = Column(Float)  # Peak Ground Acceleration (g)
    liquefaction_potential = Column(String(50))
    fault_line_distance = Column(Float)  # km
    earthquake_mitigation_measures = Column(JSON)

    # Flood Risk
    flood_risk_level = Column(SQLEnum(RiskLevel))
    flood_risk_score = Column(Float)
    flood_zone = Column(String(50))
    historical_floods = Column(JSON)
    nearest_water_body = Column(String(255))
    water_body_distance = Column(Float)  # meters
    elevation_above_flood_level = Column(Float)  # meters
    drainage_quality = Column(String(50))
    flood_mitigation_measures = Column(JSON)

    # Tsunami Risk (coastal areas)
    tsunami_risk_level = Column(SQLEnum(RiskLevel))
    tsunami_risk_score = Column(Float)
    tsunami_inundation_zone = Column(Boolean, default=False)
    distance_from_shore = Column(Float)  # meters
    elevation_above_sea_level = Column(Float)  # meters

    # Lightning Risk
    lightning_risk_level = Column(SQLEnum(RiskLevel))
    lightning_risk_score = Column(Float)
    keraunic_level = Column(Float)  # thunderstorm days per year
    ground_flash_density = Column(Float)  # flashes per km2 per year
    lightning_protection_required = Column(Boolean, default=False)
    lightning_mitigation_measures = Column(JSON)

    # Hail Risk
    hail_risk_level = Column(SQLEnum(RiskLevel))
    hail_risk_score = Column(Float)
    hail_days_per_year = Column(Integer)
    max_hail_size_expected = Column(Float)  # mm
    hail_season_months = Column(JSON)
    hail_mitigation_measures = Column(JSON)

    # Drought Risk
    drought_risk_level = Column(SQLEnum(RiskLevel))
    drought_risk_score = Column(Float)
    drought_frequency = Column(Float)  # events per decade
    water_stress_index = Column(Float)

    # Wildfire Risk
    wildfire_risk_level = Column(SQLEnum(RiskLevel))
    wildfire_risk_score = Column(Float)
    vegetation_density = Column(String(50))
    fire_weather_index = Column(Float)
    nearest_fire_station_distance = Column(Float)  # km
    wildfire_mitigation_measures = Column(JSON)

    # Landslide/Subsidence Risk
    landslide_risk_level = Column(SQLEnum(RiskLevel))
    landslide_risk_score = Column(Float)
    slope_stability = Column(String(50))
    soil_erosion_potential = Column(String(50))
    subsidence_history = Column(JSON)

    # Extreme Temperature Risk
    extreme_heat_risk_level = Column(SQLEnum(RiskLevel))
    max_temperature_recorded = Column(Float)  # Celsius
    heat_wave_frequency = Column(Float)  # events per year
    cold_wave_risk_level = Column(SQLEnum(RiskLevel))
    min_temperature_recorded = Column(Float)  # Celsius

    # Dust Storm Risk
    dust_storm_risk_level = Column(SQLEnum(RiskLevel))
    dust_storm_days_per_year = Column(Integer)
    dust_deposition_rate = Column(Float)  # g/m2/month
    soiling_loss_impact = Column(Float)  # percentage

    # Snow/Ice Risk
    snow_risk_level = Column(SQLEnum(RiskLevel))
    snow_days_per_year = Column(Integer)
    max_snow_load_expected = Column(Float)  # kg/m2
    ice_loading_risk = Column(Boolean, default=False)

    # ==================== Other Risks ====================

    # Vandalism/Theft Risk
    security_risk_level = Column(SQLEnum(RiskLevel))
    crime_rate_area = Column(String(50))
    site_isolation_level = Column(String(50))
    security_measures_required = Column(JSON)

    # Grid Stability Risk
    grid_risk_level = Column(SQLEnum(RiskLevel))
    grid_reliability_score = Column(Float)
    power_outage_frequency = Column(Float)  # per year
    voltage_fluctuation_level = Column(String(50))

    # Environmental/Ecological Risk
    environmental_risk_level = Column(SQLEnum(RiskLevel))
    protected_species_present = Column(Boolean, default=False)
    environmental_clearance_required = Column(Boolean, default=False)
    ecological_sensitivity = Column(String(50))

    # Regulatory/Political Risk
    regulatory_risk_level = Column(SQLEnum(RiskLevel))
    policy_stability_score = Column(Float)
    land_acquisition_risk = Column(String(50))
    permitting_complexity = Column(String(50))

    # ==================== Financial Impact ====================

    # Insurance Requirements
    insurance_required = Column(Boolean, default=True)
    estimated_insurance_cost = Column(Float)  # USD per year
    insurance_coverage_recommended = Column(JSON)

    # Risk Mitigation Costs
    total_mitigation_cost = Column(Float)  # USD
    mitigation_cost_breakdown = Column(JSON)
    roi_on_mitigation = Column(Float)  # years

    # Potential Losses
    estimated_annual_loss_low = Column(Float)  # USD
    estimated_annual_loss_high = Column(Float)  # USD
    worst_case_loss_scenario = Column(Float)  # USD

    # ==================== Recommendations ====================

    # Overall Recommendations
    proceed_recommendation = Column(Boolean)  # proceed with project?
    conditions_for_proceeding = Column(JSON)
    design_modifications_required = Column(JSON)
    monitoring_requirements = Column(JSON)

    # Risk Maps and Visualizations
    risk_map_url = Column(String(500))
    hazard_overlay_url = Column(String(500))

    # Supporting Documents
    risk_assessment_report_url = Column(String(500))
    supporting_documents = Column(JSON)

    # Analysis Metadata
    data_sources = Column(JSON)
    methodology = Column(String(255))
    confidence_level = Column(Float)  # percentage

    # Status
    is_complete = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=False)
    approval_notes = Column(String(1000))

    # Relationships
    project = relationship("Project", back_populates="risk_assessments")
