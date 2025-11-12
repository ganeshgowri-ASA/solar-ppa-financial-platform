"""Weather data models."""

from sqlalchemy import Column, String, Float, Integer, JSON, Boolean, ForeignKey, Date
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class WeatherData(BaseModel):
    """Weather data model."""

    __tablename__ = "weather_data"

    # Foreign Keys
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)

    # Data Source
    data_source = Column(String(100))  # OpenWeatherMap, NREL, Visual Crossing, etc.
    data_type = Column(String(50))  # historical, forecast, typical_year
    collection_date = Column(Date)

    # Time Period
    start_date = Column(Date)
    end_date = Column(Date)
    data_frequency = Column(String(50))  # hourly, daily, monthly

    # Solar Radiation
    ghi_annual = Column(Float)  # Global Horizontal Irradiance kWh/m2/year
    dni_annual = Column(Float)  # Direct Normal Irradiance kWh/m2/year
    dhi_annual = Column(Float)  # Diffuse Horizontal Irradiance kWh/m2/year
    ghi_monthly = Column(JSON)  # monthly GHI values
    dni_monthly = Column(JSON)  # monthly DNI values
    dhi_monthly = Column(JSON)  # monthly DHI values
    peak_sun_hours = Column(Float)  # average per day

    # Temperature
    temp_avg_annual = Column(Float)  # Celsius
    temp_max_annual = Column(Float)
    temp_min_annual = Column(Float)
    temp_monthly_avg = Column(JSON)
    temp_monthly_max = Column(JSON)
    temp_monthly_min = Column(JSON)
    heating_degree_days = Column(Float)
    cooling_degree_days = Column(Float)

    # Precipitation
    precipitation_annual = Column(Float)  # mm
    precipitation_monthly = Column(JSON)
    rainy_days_annual = Column(Integer)
    snow_days_annual = Column(Integer)
    hail_days_annual = Column(Integer)

    # Wind
    wind_speed_avg = Column(Float)  # m/s
    wind_speed_max = Column(Float)
    wind_direction_predominant = Column(String(10))  # N, S, E, W, NE, etc.
    wind_monthly_avg = Column(JSON)
    extreme_wind_events = Column(JSON)

    # Humidity
    humidity_avg = Column(Float)  # percentage
    humidity_monthly = Column(JSON)
    dew_point_avg = Column(Float)  # Celsius

    # Cloud Cover
    cloud_cover_avg = Column(Float)  # percentage
    cloud_cover_monthly = Column(JSON)
    clear_days_annual = Column(Integer)
    partly_cloudy_days = Column(Integer)
    cloudy_days = Column(Integer)

    # Atmospheric
    pressure_avg = Column(Float)  # hPa
    visibility_avg = Column(Float)  # km
    air_quality_index = Column(Float)
    dust_concentration = Column(Float)  # particulate matter

    # Extreme Weather Events
    cyclone_count = Column(Integer)
    thunderstorm_days = Column(Integer)
    dust_storm_days = Column(Integer)
    fog_days = Column(Integer)

    # Solar-Specific Metrics
    clearness_index = Column(Float)  # fraction
    sunshine_hours_annual = Column(Float)
    sunshine_hours_monthly = Column(JSON)
    solar_fraction = Column(Float)  # fraction of possible sunshine

    # Energy Production Factors
    temperature_coefficient_impact = Column(Float)  # percentage
    soiling_loss_factor = Column(Float)  # percentage
    snow_loss_factor = Column(Float)  # percentage

    # Detailed Hourly Data (if available)
    hourly_data_url = Column(String(500))  # URL to detailed data file
    has_hourly_data = Column(Boolean, default=False)

    # TMY (Typical Meteorological Year) Data
    is_tmy = Column(Boolean, default=False)
    tmy_version = Column(String(50))
    tmy_source = Column(String(100))

    # Data Quality
    data_completeness = Column(Float)  # percentage
    missing_data_periods = Column(JSON)
    data_quality_score = Column(Float)  # 0-100
    uncertainty_percentage = Column(Float)

    # Analysis Results
    optimal_tilt_angle = Column(Float)  # degrees
    optimal_azimuth = Column(Float)  # degrees
    seasonal_variation = Column(JSON)
    climate_zone = Column(String(50))

    # Raw Data Storage
    raw_data_json = Column(JSON)  # complete raw data
    processed_data_json = Column(JSON)  # processed/cleaned data

    # Relationships
    project = relationship("Project", back_populates="weather_data")
