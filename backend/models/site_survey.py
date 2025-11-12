"""Site survey models."""

from sqlalchemy import Column, String, Float, Integer, JSON, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class SiteSurvey(BaseModel):
    """Site survey model."""

    __tablename__ = "site_surveys"

    # Foreign Keys
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)

    # Survey Information
    survey_date = Column(String(50))
    surveyor_name = Column(String(255))
    survey_type = Column(String(50))  # preliminary, detailed, final

    # Site Access
    site_access_type = Column(String(100))  # road, rail, air
    access_quality = Column(String(50))  # good, fair, poor
    access_restrictions = Column(Text)

    # Site Conditions
    terrain_type = Column(String(100))  # flat, sloped, hilly, mixed
    slope_percentage = Column(Float)
    soil_type = Column(String(100))
    vegetation_type = Column(String(100))
    vegetation_density = Column(String(50))  # sparse, moderate, dense

    # Existing Infrastructure
    has_existing_structures = Column(Boolean, default=False)
    existing_structures = Column(JSON)  # list of structures
    has_utilities = Column(Boolean, default=False)
    utilities_available = Column(JSON)  # water, electricity, etc.

    # Site Measurements
    site_length = Column(Float)  # meters
    site_width = Column(Float)  # meters
    site_perimeter = Column(Float)  # meters
    usable_area = Column(Float)  # square meters
    shaded_area = Column(Float)  # square meters
    exclusion_zones = Column(JSON)  # areas to avoid

    # Geotechnical
    soil_bearing_capacity = Column(Float)  # kN/m2
    groundwater_level = Column(Float)  # meters below surface
    soil_resistivity = Column(Float)  # ohm-meter
    seismic_zone = Column(String(50))

    # Environmental
    ambient_temperature_avg = Column(Float)  # Celsius
    humidity_avg = Column(Float)  # percentage
    wind_speed_avg = Column(Float)  # m/s
    dust_level = Column(String(50))  # low, medium, high
    pollution_level = Column(String(50))

    # Shading Sources
    trees = Column(JSON)  # list of tree locations and heights
    buildings = Column(JSON)  # list of building locations and heights
    towers = Column(JSON)  # transmission towers, cell towers, etc.
    other_obstructions = Column(JSON)

    # Electrical Infrastructure
    nearest_substation = Column(String(255))
    substation_distance = Column(Float)  # meters
    substation_capacity = Column(Float)  # MVA
    transmission_line_voltage = Column(Float)  # kV
    transformer_capacity = Column(Float)  # kVA

    # Photos and Documents
    photos = Column(JSON)  # list of photo URLs
    documents = Column(JSON)  # list of document URLs
    site_map = Column(String(500))  # URL to site map
    survey_report = Column(String(500))  # URL to survey report

    # Observations and Notes
    observations = Column(Text)
    recommendations = Column(Text)
    special_considerations = Column(Text)

    # GIS Data
    boundary_coordinates = Column(JSON)  # polygon coordinates
    topography_data = Column(JSON)  # elevation data
    aerial_imagery_url = Column(String(500))

    # Survey Status
    is_complete = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=False)
    approval_notes = Column(Text)

    # Relationships
    project = relationship("Project", back_populates="site_surveys")
