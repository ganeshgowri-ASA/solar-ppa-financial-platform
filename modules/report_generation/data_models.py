"""
Data Models for Report Generation
==================================

Defines data structures for integration with other modules.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum


class ReportType(Enum):
    """Supported report types"""
    TECHNICAL_FEASIBILITY = "technical_feasibility"
    FINANCIAL_BANKABILITY = "financial_bankability"
    RISK_ASSESSMENT = "risk_assessment"
    EXECUTIVE_SUMMARY = "executive_summary"
    INVESTOR_PRESENTATION = "investor_presentation"
    DETAILED_PROJECT_REPORT = "detailed_project_report"


class ReportFormat(Enum):
    """Supported export formats"""
    PDF = "pdf"
    DOCX = "docx"
    PPTX = "pptx"
    XLSX = "xlsx"
    HTML = "html"


@dataclass
class ProjectInfo:
    """Basic project information"""
    project_name: str
    project_id: str
    location: str
    latitude: float
    longitude: float
    client_name: str
    developer_name: str
    date_prepared: datetime = field(default_factory=datetime.now)
    revision: str = "1.0"
    status: str = "Draft"  # Draft or Final


@dataclass
class SiteData:
    """Site survey and geospatial data"""
    site_area: float  # in sq meters
    usable_area: float  # in sq meters
    terrain_type: str
    elevation: float  # in meters
    soil_type: str
    access_road_distance: float  # in km
    grid_distance: float  # in km
    survey_date: datetime
    survey_images: List[str] = field(default_factory=list)  # Image paths
    site_map: Optional[str] = None  # Map image path


@dataclass
class SolarResourceData:
    """Solar resource assessment data"""
    annual_ghi: float  # kWh/m²/year
    annual_dni: float  # kWh/m²/year
    annual_dhi: float  # kWh/m²/year
    peak_sun_hours: float  # hours/day
    avg_temperature: float  # °C
    avg_wind_speed: float  # m/s
    data_source: str  # e.g., "NASA POWER", "Meteonorm"
    uncertainty: float = 5.0  # percentage


@dataclass
class ShadowAnalysis:
    """Shadow analysis results"""
    annual_shading_loss: float  # percentage
    monthly_shading_losses: Dict[int, float]  # month -> loss percentage
    critical_periods: List[Dict[str, Any]]  # Times with significant shading
    shadow_map: Optional[str] = None  # Shadow map image path


@dataclass
class SystemDesign:
    """Solar PV system design specifications"""
    system_capacity: float  # kWp
    module_type: str
    module_power: float  # Wp
    module_count: int
    inverter_type: str
    inverter_capacity: float  # kW
    inverter_count: int
    mounting_type: str  # Ground, Rooftop, Carport, etc.
    tilt_angle: float  # degrees
    azimuth: float  # degrees
    dc_ac_ratio: float
    string_configuration: str
    array_layout: Optional[str] = None  # Layout diagram path


@dataclass
class GenerationEstimate:
    """Energy generation estimates"""
    annual_generation: float  # kWh/year
    specific_yield: float  # kWh/kWp/year
    performance_ratio: float  # percentage
    monthly_generation: Dict[int, float]  # month -> kWh
    yearly_generation: Dict[int, float]  # year -> kWh (25 years)
    degradation_rate: float = 0.5  # percentage per year
    losses: Dict[str, float] = field(default_factory=dict)  # Loss category -> %


@dataclass
class FinancialData:
    """Financial analysis data"""
    # CAPEX
    module_cost: float
    inverter_cost: float
    bos_cost: float
    installation_cost: float
    engineering_cost: float
    land_cost: float
    grid_connection_cost: float
    other_capex: float
    total_capex: float

    # OPEX (annual)
    om_cost: float
    insurance_cost: float
    land_lease_cost: float
    monitoring_cost: float
    admin_cost: float
    total_opex: float

    # Revenue
    ppa_rate: float  # $/kWh
    escalation_rate: float  # percentage per year

    # Financing
    equity_percentage: float
    debt_percentage: float
    interest_rate: float
    loan_tenure: int  # years

    # Metrics
    project_irr: float
    equity_irr: float
    npv: float
    lcoe: float
    payback_period: float

    # Cash flows
    cashflows: Dict[int, Dict[str, float]] = field(default_factory=dict)  # year -> flows
    dscr: Dict[int, float] = field(default_factory=dict)  # year -> DSCR


@dataclass
class RiskData:
    """Risk assessment data"""
    risks: List[Dict[str, Any]]  # List of risk dictionaries
    risk_matrix: Optional[str] = None  # Risk matrix image path
    mitigation_strategies: Dict[str, str] = field(default_factory=dict)
    insurance_recommendations: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class BrandingConfig:
    """Report branding configuration"""
    company_name: str = "Solar PPA Platform"
    logo_path: Optional[str] = None
    primary_color: str = "#1f77b4"
    secondary_color: str = "#ff7f0e"
    accent_color: str = "#2ca02c"
    font_name: str = "Helvetica"
    show_watermark: bool = True
    watermark_text: str = "DRAFT"


@dataclass
class ReportData:
    """Complete report data structure"""
    project_info: ProjectInfo
    site_data: SiteData
    solar_resource: SolarResourceData
    shadow_analysis: ShadowAnalysis
    system_design: SystemDesign
    generation_estimate: GenerationEstimate
    financial_data: FinancialData
    risk_data: RiskData
    branding: BrandingConfig = field(default_factory=BrandingConfig)

    # Additional sections
    executive_summary: str = ""
    recommendations: str = ""
    assumptions: List[str] = field(default_factory=list)
    references: List[str] = field(default_factory=list)

    # Metadata
    generated_by: str = "Solar PPA Platform"
    generated_at: datetime = field(default_factory=datetime.now)


def create_sample_data() -> ReportData:
    """Create sample data for testing and demonstration"""
    project_info = ProjectInfo(
        project_name="Sample Solar PV Project",
        project_id="SOLAR-2025-001",
        location="Mumbai, Maharashtra, India",
        latitude=19.0760,
        longitude=72.8777,
        client_name="ABC Industries Ltd.",
        developer_name="XYZ Solar Solutions",
        status="Draft"
    )

    site_data = SiteData(
        site_area=50000,
        usable_area=45000,
        terrain_type="Flat",
        elevation=15,
        soil_type="Sandy loam",
        access_road_distance=0.5,
        grid_distance=2.0,
        survey_date=datetime(2025, 1, 15)
    )

    solar_resource = SolarResourceData(
        annual_ghi=1850,
        annual_dni=1650,
        annual_dhi=750,
        peak_sun_hours=5.2,
        avg_temperature=28.5,
        avg_wind_speed=3.5,
        data_source="NASA POWER"
    )

    shadow_analysis = ShadowAnalysis(
        annual_shading_loss=2.5,
        monthly_shading_losses={i: 2.0 + i * 0.1 for i in range(1, 13)},
        critical_periods=[]
    )

    system_design = SystemDesign(
        system_capacity=5000,
        module_type="Poly-crystalline 550Wp",
        module_power=550,
        module_count=9091,
        inverter_type="Central Inverter 1000kW",
        inverter_capacity=1000,
        inverter_count=5,
        mounting_type="Ground-mounted Fixed Tilt",
        tilt_angle=20,
        azimuth=180,
        dc_ac_ratio=1.0,
        string_configuration="22 modules per string"
    )

    monthly_gen = {
        1: 625000, 2: 680000, 3: 750000, 4: 720000,
        5: 680000, 6: 600000, 7: 550000, 8: 570000,
        9: 620000, 10: 700000, 11: 680000, 12: 650000
    }

    yearly_gen = {year: 8225000 * (1 - 0.005 * (year - 1)) for year in range(1, 26)}

    generation_estimate = GenerationEstimate(
        annual_generation=8225000,
        specific_yield=1645,
        performance_ratio=82.5,
        monthly_generation=monthly_gen,
        yearly_generation=yearly_gen,
        losses={
            "Soiling": 2.0,
            "Shading": 2.5,
            "Temperature": 5.0,
            "Inverter": 2.0,
            "DC cables": 1.5,
            "AC cables": 0.5,
            "Transformer": 1.0,
            "Availability": 1.0
        }
    )

    financial_data = FinancialData(
        module_cost=1800000,
        inverter_cost=400000,
        bos_cost=800000,
        installation_cost=500000,
        engineering_cost=200000,
        land_cost=300000,
        grid_connection_cost=150000,
        other_capex=100000,
        total_capex=4250000,
        om_cost=60000,
        insurance_cost=25000,
        land_lease_cost=15000,
        monitoring_cost=10000,
        admin_cost=15000,
        total_opex=125000,
        ppa_rate=0.055,
        escalation_rate=3.0,
        equity_percentage=30,
        debt_percentage=70,
        interest_rate=9.5,
        loan_tenure=10,
        project_irr=12.5,
        equity_irr=18.7,
        npv=1850000,
        lcoe=0.042,
        payback_period=7.8
    )

    risks = [
        {
            "category": "Technical",
            "risk": "Equipment failure",
            "probability": "Low",
            "impact": "Medium",
            "score": 4,
            "mitigation": "Regular maintenance and monitoring"
        },
        {
            "category": "Financial",
            "risk": "PPA rate revision",
            "probability": "Medium",
            "impact": "High",
            "score": 6,
            "mitigation": "Long-term PPA with escalation clause"
        },
        {
            "category": "Environmental",
            "risk": "Natural calamities",
            "probability": "Low",
            "impact": "High",
            "score": 5,
            "mitigation": "Comprehensive insurance coverage"
        }
    ]

    risk_data = RiskData(
        risks=risks,
        mitigation_strategies={
            "Technical": "Implement predictive maintenance and real-time monitoring",
            "Financial": "Secure long-term PPAs with creditworthy offtakers",
            "Environmental": "Design for local climate conditions and obtain insurance"
        },
        insurance_recommendations=[
            {"type": "Property All Risk", "coverage": "100% of asset value"},
            {"type": "Business Interruption", "coverage": "1 year revenue"},
            {"type": "Third Party Liability", "coverage": "$1M"}
        ]
    )

    report_data = ReportData(
        project_info=project_info,
        site_data=site_data,
        solar_resource=solar_resource,
        shadow_analysis=shadow_analysis,
        system_design=system_design,
        generation_estimate=generation_estimate,
        financial_data=financial_data,
        risk_data=risk_data,
        executive_summary="This 5 MWp solar PV project demonstrates strong technical and financial viability with an equity IRR of 18.7% and a payback period of 7.8 years.",
        assumptions=[
            "Solar resource data from NASA POWER database",
            "System degradation rate of 0.5% per year",
            "PPA rate escalation of 3% per year",
            "O&M costs escalate at 2% per year"
        ]
    )

    return report_data
