"""Report generation service for creating comprehensive project reports."""

from typing import Dict, Optional
from datetime import datetime
import json
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors

from backend.models.report import Report, ReportType, ReportFormat
from backend.models.project import Project
from backend.config.settings import get_settings

settings = get_settings()


class ReportGenerationService:
    """Service for generating comprehensive project reports."""

    def __init__(self):
        """Initialize report generation service."""
        self.settings = settings

    def generate_report(
        self,
        project: Project,
        report_type: ReportType,
        report_format: ReportFormat = ReportFormat.PDF,
        include_sections: Optional[Dict] = None
    ) -> Report:
        """
        Generate comprehensive project report.

        Args:
            project: Project instance
            report_type: Type of report to generate
            report_format: Output format
            include_sections: Sections to include

        Returns:
            Report instance
        """
        if include_sections is None:
            include_sections = self._get_default_sections(report_type)

        # Generate report content
        content = self._compile_report_content(project, report_type, include_sections)

        # Generate file
        file_path, file_url = self._generate_report_file(
            project=project,
            content=content,
            report_type=report_type,
            report_format=report_format
        )

        # Create report record
        report = Report(
            project_id=project.id,
            title=self._generate_title(project, report_type),
            report_type=report_type,
            report_format=report_format,
            description=self._generate_description(report_type),

            generated_by="System",
            generation_date=datetime.now().isoformat(),

            # Sections
            include_executive_summary=include_sections.get("executive_summary", True),
            include_site_analysis=include_sections.get("site_analysis", True),
            include_shadow_analysis=include_sections.get("shadow_analysis", True),
            include_weather_data=include_sections.get("weather_data", True),
            include_risk_assessment=include_sections.get("risk_assessment", True),
            include_solar_potential=include_sections.get("solar_potential", True),
            include_financial_analysis=include_sections.get("financial_analysis", True),
            include_technical_design=include_sections.get("technical_design", True),

            # Content
            executive_summary=content.get("executive_summary"),
            site_analysis_data=content.get("site_analysis"),
            shadow_analysis_data=content.get("shadow_analysis"),
            weather_summary=content.get("weather_data"),
            risk_summary=content.get("risk_assessment"),
            energy_production_forecast=content.get("solar_potential"),
            financial_summary=content.get("financial_analysis"),
            system_design_summary=content.get("technical_design"),
            recommendations=content.get("recommendations"),

            # File information
            file_name=f"{project.name}_{report_type.value}_report.{report_format.value}",
            file_url=file_url,
            file_path=file_path,

            is_draft=False,
            is_final=True,
        )

        return report

    def _get_default_sections(self, report_type: ReportType) -> Dict:
        """Get default sections for report type."""
        if report_type == ReportType.EXECUTIVE_SUMMARY:
            return {
                "executive_summary": True,
                "site_analysis": False,
                "shadow_analysis": False,
                "weather_data": False,
                "risk_assessment": True,
                "solar_potential": True,
                "financial_analysis": True,
                "technical_design": False,
            }
        elif report_type == ReportType.TECHNICAL_DESIGN:
            return {
                "executive_summary": True,
                "site_analysis": True,
                "shadow_analysis": True,
                "weather_data": True,
                "risk_assessment": True,
                "solar_potential": True,
                "financial_analysis": False,
                "technical_design": True,
            }
        else:  # COMPREHENSIVE
            return {
                "executive_summary": True,
                "site_analysis": True,
                "shadow_analysis": True,
                "weather_data": True,
                "risk_assessment": True,
                "solar_potential": True,
                "financial_analysis": True,
                "technical_design": True,
            }

    def _compile_report_content(
        self,
        project: Project,
        report_type: ReportType,
        include_sections: Dict
    ) -> Dict:
        """Compile report content from project data."""
        content = {}

        if include_sections.get("executive_summary"):
            content["executive_summary"] = self._generate_executive_summary(project)

        if include_sections.get("site_analysis"):
            content["site_analysis"] = self._extract_site_analysis(project)

        if include_sections.get("shadow_analysis"):
            content["shadow_analysis"] = self._extract_shadow_analysis(project)

        if include_sections.get("weather_data"):
            content["weather_data"] = self._extract_weather_data(project)

        if include_sections.get("risk_assessment"):
            content["risk_assessment"] = self._extract_risk_assessment(project)

        if include_sections.get("solar_potential"):
            content["solar_potential"] = self._extract_solar_potential(project)

        if include_sections.get("financial_analysis"):
            content["financial_analysis"] = self._extract_financial_analysis(project)

        if include_sections.get("technical_design"):
            content["technical_design"] = self._extract_technical_design(project)

        content["recommendations"] = self._generate_recommendations(project)

        return content

    def _generate_executive_summary(self, project: Project) -> Dict:
        """Generate executive summary section."""
        return {
            "project_overview": {
                "name": project.name,
                "location": f"{project.city}, {project.state}, {project.country}",
                "system_capacity": f"{project.system_capacity} kW",
                "project_type": project.project_type.value,
                "status": project.status.value,
            },
            "key_highlights": [
                f"System Capacity: {project.system_capacity} kW",
                f"Estimated Annual Production: TBD kWh",
                f"Project Cost: ${project.estimated_cost:,.2f}" if project.estimated_cost else "TBD",
                f"PPA Rate: ${project.ppa_rate}/kWh" if project.ppa_rate else "TBD",
            ],
            "feasibility": "Feasible - Pending detailed analysis"
        }

    def _extract_site_analysis(self, project: Project) -> Dict:
        """Extract site analysis data."""
        if project.site_surveys:
            survey = project.site_surveys[0]
            return {
                "site_area": survey.site_length * survey.site_width if survey.site_length else 0,
                "usable_area": survey.usable_area,
                "terrain_type": survey.terrain_type,
                "slope": survey.slope_percentage,
                "accessibility": survey.access_quality,
            }
        return {}

    def _extract_shadow_analysis(self, project: Project) -> Dict:
        """Extract shadow analysis data."""
        if project.shadow_analyses:
            analysis = project.shadow_analyses[0]
            return {
                "total_shading_loss": analysis.total_shading_loss,
                "energy_loss": analysis.annual_energy_loss_percentage,
                "critical_periods": "Winter months",
            }
        return {}

    def _extract_weather_data(self, project: Project) -> Dict:
        """Extract weather data summary."""
        if project.weather_data:
            weather = project.weather_data[0]
            return {
                "ghi_annual": weather.ghi_annual,
                "peak_sun_hours": weather.peak_sun_hours,
                "average_temperature": weather.temp_avg_annual,
                "solar_resource_quality": "Good" if weather.ghi_annual > 1600 else "Fair",
            }
        return {}

    def _extract_risk_assessment(self, project: Project) -> Dict:
        """Extract risk assessment summary."""
        if project.risk_assessments:
            risk = project.risk_assessments[0]
            return {
                "overall_risk": risk.overall_risk_level.value,
                "major_risks": [],
                "mitigation_required": risk.proceed_recommendation,
            }
        return {}

    def _extract_solar_potential(self, project: Project) -> Dict:
        """Extract solar potential data."""
        return {
            "system_capacity": project.system_capacity,
            "estimated_production": "TBD",
            "capacity_factor": "TBD",
        }

    def _extract_financial_analysis(self, project: Project) -> Dict:
        """Extract financial analysis data."""
        if project.financial_models:
            model = project.financial_models[0]
            return {
                "total_investment": model.total_capex,
                "npv": model.npv,
                "irr": model.irr,
                "payback_period": model.simple_payback_years,
                "lcoe": model.lcoe,
            }
        return {}

    def _extract_technical_design(self, project: Project) -> Dict:
        """Extract technical design data."""
        return {
            "num_panels": project.num_panels,
            "panel_model": project.panel_model,
            "inverter_model": project.inverter_model,
            "mounting_type": project.mounting_type,
            "tilt_angle": project.tilt_angle,
            "azimuth": project.azimuth_angle,
        }

    def _generate_recommendations(self, project: Project) -> List[str]:
        """Generate project recommendations."""
        recommendations = [
            "Proceed with detailed engineering design",
            "Conduct final site assessment before construction",
            "Implement recommended risk mitigation measures",
            "Secure necessary permits and approvals",
        ]
        return recommendations

    def _generate_report_file(
        self,
        project: Project,
        content: Dict,
        report_type: ReportType,
        report_format: ReportFormat
    ) -> tuple:
        """Generate actual report file."""
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{project.name}_{report_type.value}_{timestamp}.{report_format.value}"
        file_path = f"{settings.report_dir}/{filename}"

        if report_format == ReportFormat.PDF:
            self._generate_pdf_report(file_path, project, content, report_type)
        elif report_format == ReportFormat.JSON:
            self._generate_json_report(file_path, content)

        file_url = f"/reports/{filename}"

        return file_path, file_url

    def _generate_pdf_report(
        self,
        file_path: str,
        project: Project,
        content: Dict,
        report_type: ReportType
    ) -> None:
        """Generate PDF report."""
        doc = SimpleDocTemplate(file_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=30,
            alignment=1  # Center
        )

        story.append(Paragraph(f"Solar PPA Project Report", title_style))
        story.append(Paragraph(f"{project.name}", styles['Heading2']))
        story.append(Spacer(1, 0.3 * inch))

        # Executive Summary
        if content.get("executive_summary"):
            story.append(Paragraph("Executive Summary", styles['Heading2']))
            exec_sum = content["executive_summary"]
            for key, value in exec_sum.get("project_overview", {}).items():
                story.append(Paragraph(f"<b>{key.replace('_', ' ').title()}:</b> {value}", styles['Normal']))
            story.append(Spacer(1, 0.2 * inch))

        # Build PDF
        doc.build(story)

    def _generate_json_report(self, file_path: str, content: Dict) -> None:
        """Generate JSON report."""
        with open(file_path, 'w') as f:
            json.dump(content, f, indent=2, default=str)

    def _generate_title(self, project: Project, report_type: ReportType) -> str:
        """Generate report title."""
        type_titles = {
            ReportType.COMPREHENSIVE: "Comprehensive Project Report",
            ReportType.EXECUTIVE_SUMMARY: "Executive Summary Report",
            ReportType.TECHNICAL_DESIGN: "Technical Design Report",
            ReportType.FINANCIAL_MODEL: "Financial Analysis Report",
            ReportType.FEASIBILITY_STUDY: "Feasibility Study Report",
        }
        base_title = type_titles.get(report_type, "Project Report")
        return f"{project.name} - {base_title}"

    def _generate_description(self, report_type: ReportType) -> str:
        """Generate report description."""
        descriptions = {
            ReportType.COMPREHENSIVE: "Complete analysis including site survey, shadow analysis, weather data, risk assessment, and financial modeling",
            ReportType.EXECUTIVE_SUMMARY: "High-level summary of key project metrics and recommendations",
            ReportType.TECHNICAL_DESIGN: "Detailed technical specifications and system design",
            ReportType.FINANCIAL_MODEL: "Comprehensive financial analysis and projections",
        }
        return descriptions.get(report_type, "Project analysis report")
