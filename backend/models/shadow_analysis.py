"""Shadow analysis models."""

from sqlalchemy import Column, String, Float, Integer, JSON, Boolean, ForeignKey, Date
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class ShadowAnalysis(BaseModel):
    """Shadow analysis model."""

    __tablename__ = "shadow_analyses"

    # Foreign Keys
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)

    # Analysis Parameters
    analysis_date = Column(Date, nullable=False)
    analysis_type = Column(String(50))  # daily, monthly, annual
    resolution = Column(Integer)  # grid resolution for analysis
    time_step_minutes = Column(Integer)  # time step for simulation

    # Location Parameters
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    elevation = Column(Float)
    timezone = Column(String(50))

    # Panel Configuration
    panel_tilt = Column(Float)  # degrees
    panel_azimuth = Column(Float)  # degrees
    panel_height = Column(Float)  # meters above ground
    panel_width = Column(Float)  # meters
    panel_length = Column(Float)  # meters
    num_panels = Column(Integer)
    panel_layout = Column(JSON)  # array layout configuration

    # Obstruction Data
    obstructions = Column(JSON)  # list of obstructions with dimensions
    trees = Column(JSON)  # tree locations, heights, canopy sizes
    buildings = Column(JSON)  # building footprints and heights
    terrain_model = Column(JSON)  # 3D terrain data

    # Analysis Results
    total_shading_loss = Column(Float)  # percentage
    monthly_shading_losses = Column(JSON)  # losses by month
    hourly_shading_data = Column(JSON)  # detailed hourly data
    seasonal_analysis = Column(JSON)  # spring, summer, fall, winter

    # Shadow Maps
    shadow_map_url = Column(String(500))  # URL to shadow visualization
    heatmap_url = Column(String(500))  # URL to shading heatmap
    animation_url = Column(String(500))  # URL to shadow animation

    # Critical Periods
    worst_case_scenario = Column(JSON)  # worst shading conditions
    best_case_scenario = Column(JSON)  # best shading conditions
    critical_months = Column(JSON)  # months with highest shading

    # Energy Impact
    annual_energy_loss_kwh = Column(Float)
    annual_energy_loss_percentage = Column(Float)
    financial_impact_usd = Column(Float)
    irradiance_reduction = Column(JSON)  # reduction by time period

    # Shading Patterns
    morning_shading = Column(Float)  # percentage
    afternoon_shading = Column(Float)  # percentage
    winter_shading = Column(Float)  # percentage
    summer_shading = Column(Float)  # percentage

    # Mitigation Recommendations
    recommended_panel_adjustment = Column(JSON)  # tilt/azimuth changes
    obstruction_removal_suggestions = Column(JSON)
    layout_optimization = Column(JSON)
    estimated_improvement = Column(Float)  # percentage improvement

    # 3D Visualization Data
    model_3d_url = Column(String(500))  # URL to 3D model
    sun_path_data = Column(JSON)  # sun path throughout year
    solar_access_percentage = Column(Float)  # percentage of time with sun

    # Validation
    validation_method = Column(String(100))
    validation_accuracy = Column(Float)  # percentage
    measurement_points = Column(JSON)  # validation measurement data

    # Analysis Metadata
    analysis_duration_seconds = Column(Float)
    software_used = Column(String(100))
    algorithm_version = Column(String(50))

    # Status
    is_complete = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=False)
    approval_notes = Column(String(1000))

    # Relationships
    project = relationship("Project", back_populates="shadow_analyses")
