"""Report generation models."""

from sqlalchemy import Column, String, Float, Integer, JSON, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum

from backend.models.base import BaseModel


class ReportType(str, enum.Enum):
    """Report type enumeration."""
    SITE_SURVEY = "site_survey"
    SHADOW_ANALYSIS = "shadow_analysis"
    WEATHER_ANALYSIS = "weather_analysis"
    RISK_ASSESSMENT = "risk_assessment"
    FINANCIAL_MODEL = "financial_model"
    SOLAR_POTENTIAL = "solar_potential"
    FEASIBILITY_STUDY = "feasibility_study"
    COMPREHENSIVE = "comprehensive"
    EXECUTIVE_SUMMARY = "executive_summary"
    TECHNICAL_DESIGN = "technical_design"


class ReportFormat(str, enum.Enum):
    """Report format enumeration."""
    PDF = "pdf"
    DOCX = "docx"
    HTML = "html"
    XLSX = "xlsx"
    JSON = "json"
    DXF = "dxf"  # AutoCAD


class Report(BaseModel):
    """Report model."""

    __tablename__ = "reports"

    # Foreign Keys
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)

    # Report Information
    title = Column(String(500), nullable=False)
    report_type = Column(SQLEnum(ReportType), nullable=False)
    report_format = Column(SQLEnum(ReportFormat), nullable=False)
    description = Column(String(2000))

    # Generation Details
    generated_by = Column(String(255))
    generation_date = Column(String(50))
    generation_duration_seconds = Column(Float)

    # Report Content Sections
    include_executive_summary = Column(Boolean, default=True)
    include_site_analysis = Column(Boolean, default=True)
    include_shadow_analysis = Column(Boolean, default=True)
    include_weather_data = Column(Boolean, default=True)
    include_risk_assessment = Column(Boolean, default=True)
    include_solar_potential = Column(Boolean, default=True)
    include_financial_analysis = Column(Boolean, default=True)
    include_technical_design = Column(Boolean, default=True)
    include_recommendations = Column(Boolean, default=True)
    include_appendices = Column(Boolean, default=True)

    # Executive Summary
    executive_summary = Column(JSON)

    # Site Analysis Section
    site_analysis_data = Column(JSON)
    site_photos = Column(JSON)
    site_maps = Column(JSON)

    # Shadow Analysis Section
    shadow_analysis_data = Column(JSON)
    shadow_visualizations = Column(JSON)
    shading_loss_summary = Column(JSON)

    # Weather Analysis Section
    weather_summary = Column(JSON)
    solar_resource_data = Column(JSON)
    climate_charts = Column(JSON)

    # Risk Assessment Section
    risk_summary = Column(JSON)
    risk_matrix = Column(JSON)
    mitigation_strategies = Column(JSON)

    # Solar Potential Section
    energy_production_forecast = Column(JSON)
    performance_metrics = Column(JSON)
    production_charts = Column(JSON)

    # Financial Analysis Section
    financial_summary = Column(JSON)
    key_financial_metrics = Column(JSON)
    cash_flow_analysis = Column(JSON)
    sensitivity_analysis = Column(JSON)

    # Technical Design Section
    system_design_summary = Column(JSON)
    electrical_design = Column(JSON)
    layout_drawings = Column(JSON)
    equipment_specifications = Column(JSON)

    # Recommendations Section
    recommendations = Column(JSON)
    next_steps = Column(JSON)
    action_items = Column(JSON)

    # Appendices
    appendix_data = Column(JSON)
    supporting_documents = Column(JSON)
    references = Column(JSON)

    # Visualization Assets
    charts_and_graphs = Column(JSON)  # URLs to chart images
    maps_and_diagrams = Column(JSON)  # URLs to maps
    photos_and_images = Column(JSON)  # URLs to photos

    # AutoCAD/DXF Specific (for layout drawings)
    dxf_layers = Column(JSON)
    dxf_settings = Column(JSON)
    cad_drawing_url = Column(String(500))

    # Document Metadata
    document_version = Column(String(50))
    template_used = Column(String(255))
    company_logo_url = Column(String(500))
    company_info = Column(JSON)

    # Branding and Customization
    custom_branding = Column(JSON)
    color_scheme = Column(JSON)
    header_footer = Column(JSON)

    # File Information
    file_name = Column(String(500))
    file_size_bytes = Column(Integer)
    file_url = Column(String(500), nullable=False)
    file_path = Column(String(500))

    # Security and Access
    is_confidential = Column(Boolean, default=False)
    password_protected = Column(Boolean, default=False)
    watermark_enabled = Column(Boolean, default=False)

    # Distribution
    recipient_email = Column(String(255))
    email_sent = Column(Boolean, default=False)
    email_sent_date = Column(String(50))
    download_count = Column(Integer, default=0)

    # Report Quality
    completeness_score = Column(Float)  # percentage
    data_quality_score = Column(Float)  # percentage
    validation_errors = Column(JSON)
    warnings = Column(JSON)

    # Compliance and Standards
    compliance_standards = Column(JSON)  # IEC, IEEE, etc.
    certification_info = Column(JSON)

    # Report Statistics
    total_pages = Column(Integer)
    total_sections = Column(Integer)
    total_charts = Column(Integer)
    total_tables = Column(Integer)

    # Custom Fields
    custom_fields = Column(JSON)  # flexible custom data
    tags = Column(JSON)  # for categorization

    # Status
    is_draft = Column(Boolean, default=True)
    is_final = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=False)
    approved_by = Column(String(255))
    approval_date = Column(String(50))
    approval_notes = Column(String(1000))

    # Version Control
    previous_version_id = Column(Integer, ForeignKey("reports.id"), nullable=True)
    revision_number = Column(Integer, default=1)
    change_log = Column(JSON)

    # Relationships
    project = relationship("Project", back_populates="reports")
    previous_version = relationship("Report", remote_side="Report.id", backref="next_versions")
