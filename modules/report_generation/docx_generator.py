"""
DOCX Report Generator
=====================

Generates editable Word documents using python-docx.
"""

import io
from typing import Optional
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE

from .data_models import ReportData, ReportType
from .chart_generator import ChartGenerator


class DOCXReportGenerator:
    """Generate Word document reports for solar PV projects"""

    def __init__(self, report_data: ReportData):
        """
        Initialize DOCX generator

        Args:
            report_data: Complete report data
        """
        self.report_data = report_data
        self.chart_generator = ChartGenerator(report_data)
        self.doc = Document()
        self._setup_styles()

    def _setup_styles(self):
        """Setup custom document styles"""
        styles = self.doc.styles

        # Modify Heading 1
        heading1 = styles['Heading 1']
        heading1.font.size = Pt(18)
        heading1.font.bold = True
        heading1.font.color.rgb = self._hex_to_rgb(self.report_data.branding.primary_color)

        # Modify Heading 2
        heading2 = styles['Heading 2']
        heading2.font.size = Pt(14)
        heading2.font.bold = True
        heading2.font.color.rgb = self._hex_to_rgb(self.report_data.branding.secondary_color)

        # Modify Heading 3
        heading3 = styles['Heading 3']
        heading3.font.size = Pt(12)
        heading3.font.bold = True
        heading3.font.color.rgb = self._hex_to_rgb(self.report_data.branding.accent_color)

    def _hex_to_rgb(self, hex_color: str) -> RGBColor:
        """Convert hex color to RGB"""
        hex_color = hex_color.lstrip('#')
        return RGBColor(
            int(hex_color[0:2], 16),
            int(hex_color[2:4], 16),
            int(hex_color[4:6], 16)
        )

    def _add_cover_page(self):
        """Add cover page"""
        # Title
        title = self.doc.add_heading(self.report_data.project_info.project_name, level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Subtitle
        subtitle = self.doc.add_paragraph("Technical & Financial Bankability Report")
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle.runs[0].font.size = Pt(16)
        subtitle.runs[0].font.bold = True

        self.doc.add_paragraph()  # Spacing

        # Project details table
        table = self.doc.add_table(rows=7, cols=2)
        table.style = 'Light Grid Accent 1'

        details = [
            ('Project ID:', self.report_data.project_info.project_id),
            ('Location:', self.report_data.project_info.location),
            ('Client:', self.report_data.project_info.client_name),
            ('Developer:', self.report_data.project_info.developer_name),
            ('Date:', self.report_data.project_info.date_prepared.strftime("%B %d, %Y")),
            ('Revision:', self.report_data.project_info.revision),
            ('Status:', self.report_data.project_info.status)
        ]

        for i, (label, value) in enumerate(details):
            table.rows[i].cells[0].text = label
            table.rows[i].cells[1].text = value
            table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True

        self.doc.add_page_break()

    def _add_executive_summary(self):
        """Add executive summary section"""
        self.doc.add_heading('Executive Summary', level=1)

        if self.report_data.executive_summary:
            self.doc.add_paragraph(self.report_data.executive_summary)

        # Key metrics table
        self.doc.add_heading('Key Project Metrics', level=2)

        metrics_data = [
            ('System Capacity', f"{self.report_data.system_design.system_capacity:,.0f} kWp"),
            ('Annual Generation', f"{self.report_data.generation_estimate.annual_generation:,.0f} kWh"),
            ('Specific Yield', f"{self.report_data.generation_estimate.specific_yield:,.0f} kWh/kWp"),
            ('Performance Ratio', f"{self.report_data.generation_estimate.performance_ratio:.1f}%"),
            ('Total CAPEX', f"${self.report_data.financial_data.total_capex:,.0f}"),
            ('Specific Cost', f"${self.report_data.financial_data.total_capex/self.report_data.system_design.system_capacity:,.2f}/Wp"),
            ('LCOE', f"${self.report_data.financial_data.lcoe:.3f}/kWh"),
            ('Project IRR', f"{self.report_data.financial_data.project_irr:.1f}%"),
            ('Equity IRR', f"{self.report_data.financial_data.equity_irr:.1f}%"),
            ('NPV', f"${self.report_data.financial_data.npv:,.0f}"),
            ('Payback Period', f"{self.report_data.financial_data.payback_period:.1f} years")
        ]

        table = self.doc.add_table(rows=len(metrics_data) + 1, cols=2)
        table.style = 'Light Grid Accent 1'

        # Header row
        table.rows[0].cells[0].text = 'Metric'
        table.rows[0].cells[1].text = 'Value'
        for cell in table.rows[0].cells:
            cell.paragraphs[0].runs[0].font.bold = True

        # Data rows
        for i, (metric, value) in enumerate(metrics_data, start=1):
            table.rows[i].cells[0].text = metric
            table.rows[i].cells[1].text = value

        self.doc.add_page_break()

    def _add_technical_section(self):
        """Add technical feasibility section"""
        self.doc.add_heading('Technical Feasibility Analysis', level=1)

        # Site information
        self.doc.add_heading('1. Site Information', level=2)

        site_table = self.doc.add_table(rows=8, cols=2)
        site_table.style = 'Light Grid Accent 1'

        site_data = [
            ('Parameter', 'Value'),
            ('Site Area', f"{self.report_data.site_data.site_area:,.0f} m²"),
            ('Usable Area', f"{self.report_data.site_data.usable_area:,.0f} m²"),
            ('Terrain', self.report_data.site_data.terrain_type),
            ('Elevation', f"{self.report_data.site_data.elevation:.0f} m"),
            ('Soil Type', self.report_data.site_data.soil_type),
            ('Access Road Distance', f"{self.report_data.site_data.access_road_distance:.1f} km"),
            ('Grid Distance', f"{self.report_data.site_data.grid_distance:.1f} km")
        ]

        for i, (param, value) in enumerate(site_data):
            site_table.rows[i].cells[0].text = param
            site_table.rows[i].cells[1].text = value
            if i == 0:
                site_table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
                site_table.rows[i].cells[1].paragraphs[0].runs[0].font.bold = True

        # Solar resource
        self.doc.add_heading('2. Solar Resource Assessment', level=2)

        solar_table = self.doc.add_table(rows=6, cols=2)
        solar_table.style = 'Light Grid Accent 1'

        solar_data = [
            ('Parameter', 'Value'),
            ('Annual GHI', f"{self.report_data.solar_resource.annual_ghi:,.0f} kWh/m²/year"),
            ('Peak Sun Hours', f"{self.report_data.solar_resource.peak_sun_hours:.1f} hours/day"),
            ('Avg Temperature', f"{self.report_data.solar_resource.avg_temperature:.1f}°C"),
            ('Data Source', self.report_data.solar_resource.data_source),
            ('Uncertainty', f"±{self.report_data.solar_resource.uncertainty:.1f}%")
        ]

        for i, (param, value) in enumerate(solar_data):
            solar_table.rows[i].cells[0].text = param
            solar_table.rows[i].cells[1].text = value
            if i == 0:
                solar_table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
                solar_table.rows[i].cells[1].paragraphs[0].runs[0].font.bold = True

        # System design
        self.doc.add_heading('3. System Design', level=2)

        system_table = self.doc.add_table(rows=11, cols=2)
        system_table.style = 'Light Grid Accent 1'

        system_data = [
            ('Parameter', 'Value'),
            ('System Capacity', f"{self.report_data.system_design.system_capacity:,.0f} kWp"),
            ('Module Type', self.report_data.system_design.module_type),
            ('Module Power', f"{self.report_data.system_design.module_power:.0f} Wp"),
            ('Module Count', f"{self.report_data.system_design.module_count:,}"),
            ('Inverter Type', self.report_data.system_design.inverter_type),
            ('Inverter Count', str(self.report_data.system_design.inverter_count)),
            ('Mounting Type', self.report_data.system_design.mounting_type),
            ('Tilt Angle', f"{self.report_data.system_design.tilt_angle:.0f}°"),
            ('Azimuth', f"{self.report_data.system_design.azimuth:.0f}°"),
            ('DC/AC Ratio', f"{self.report_data.system_design.dc_ac_ratio:.2f}")
        ]

        for i, (param, value) in enumerate(system_data):
            system_table.rows[i].cells[0].text = param
            system_table.rows[i].cells[1].text = value
            if i == 0:
                system_table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
                system_table.rows[i].cells[1].paragraphs[0].runs[0].font.bold = True

        # Add charts
        self.doc.add_heading('4. Energy Generation Analysis', level=2)

        # Monthly generation chart
        monthly_chart = self.chart_generator.generate_monthly_generation_chart()
        self.doc.add_picture(monthly_chart, width=Inches(6))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

        # System losses chart
        losses_chart = self.chart_generator.generate_system_losses_chart()
        self.doc.add_picture(losses_chart, width=Inches(6))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

        self.doc.add_page_break()

    def _add_financial_section(self):
        """Add financial analysis section"""
        self.doc.add_heading('Financial Analysis', level=1)

        # CAPEX
        self.doc.add_heading('1. Capital Expenditure (CAPEX)', level=2)

        capex_table = self.doc.add_table(rows=10, cols=3)
        capex_table.style = 'Light Grid Accent 1'

        fin = self.report_data.financial_data

        capex_data = [
            ('Component', 'Cost', 'Percentage'),
            ('Solar Modules', f"${fin.module_cost:,.0f}", f"{fin.module_cost/fin.total_capex*100:.1f}%"),
            ('Inverters', f"${fin.inverter_cost:,.0f}", f"{fin.inverter_cost/fin.total_capex*100:.1f}%"),
            ('Balance of System', f"${fin.bos_cost:,.0f}", f"{fin.bos_cost/fin.total_capex*100:.1f}%"),
            ('Installation', f"${fin.installation_cost:,.0f}", f"{fin.installation_cost/fin.total_capex*100:.1f}%"),
            ('Engineering', f"${fin.engineering_cost:,.0f}", f"{fin.engineering_cost/fin.total_capex*100:.1f}%"),
            ('Land', f"${fin.land_cost:,.0f}", f"{fin.land_cost/fin.total_capex*100:.1f}%"),
            ('Grid Connection', f"${fin.grid_connection_cost:,.0f}", f"{fin.grid_connection_cost/fin.total_capex*100:.1f}%"),
            ('Other', f"${fin.other_capex:,.0f}", f"{fin.other_capex/fin.total_capex*100:.1f}%"),
            ('TOTAL', f"${fin.total_capex:,.0f}", "100%")
        ]

        for i, row_data in enumerate(capex_data):
            for j, cell_data in enumerate(row_data):
                capex_table.rows[i].cells[j].text = cell_data
                if i == 0 or i == len(capex_data) - 1:
                    capex_table.rows[i].cells[j].paragraphs[0].runs[0].font.bold = True

        # Add CAPEX chart
        capex_chart = self.chart_generator.generate_capex_breakdown_chart()
        self.doc.add_picture(capex_chart, width=Inches(5))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

        # OPEX
        self.doc.add_heading('2. Operating Expenditure (OPEX)', level=2)

        opex_table = self.doc.add_table(rows=7, cols=2)
        opex_table.style = 'Light Grid Accent 1'

        opex_data = [
            ('Component', 'Annual Cost'),
            ('Operation & Maintenance', f"${fin.om_cost:,.0f}"),
            ('Insurance', f"${fin.insurance_cost:,.0f}"),
            ('Land Lease', f"${fin.land_lease_cost:,.0f}"),
            ('Monitoring', f"${fin.monitoring_cost:,.0f}"),
            ('Administration', f"${fin.admin_cost:,.0f}"),
            ('TOTAL', f"${fin.total_opex:,.0f}")
        ]

        for i, (component, cost) in enumerate(opex_data):
            opex_table.rows[i].cells[0].text = component
            opex_table.rows[i].cells[1].text = cost
            if i == 0 or i == len(opex_data) - 1:
                opex_table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
                opex_table.rows[i].cells[1].paragraphs[0].runs[0].font.bold = True

        # Financial metrics
        self.doc.add_heading('3. Financial Performance Metrics', level=2)

        metrics_chart = self.chart_generator.generate_financial_metrics_chart()
        self.doc.add_picture(metrics_chart, width=Inches(6))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Cash flow chart
        self.doc.add_heading('4. Project Cash Flows', level=2)
        cashflow_chart = self.chart_generator.generate_cashflow_chart()
        self.doc.add_picture(cashflow_chart, width=Inches(6))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

        # DSCR chart
        self.doc.add_heading('5. Debt Service Coverage Ratio', level=2)
        dscr_chart = self.chart_generator.generate_dscr_chart()
        self.doc.add_picture(dscr_chart, width=Inches(6))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

        self.doc.add_page_break()

    def _add_risk_section(self):
        """Add risk assessment section"""
        self.doc.add_heading('Risk Assessment', level=1)

        # Risk matrix chart
        self.doc.add_heading('1. Risk Matrix', level=2)
        risk_chart = self.chart_generator.generate_risk_matrix_chart()
        self.doc.add_picture(risk_chart, width=Inches(5.5))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Risk register table
        self.doc.add_heading('2. Risk Register', level=2)

        risk_table = self.doc.add_table(rows=len(self.report_data.risk_data.risks) + 1, cols=5)
        risk_table.style = 'Light Grid Accent 1'

        # Header
        headers = ['Category', 'Risk', 'Probability', 'Impact', 'Score']
        for i, header in enumerate(headers):
            risk_table.rows[0].cells[i].text = header
            risk_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True

        # Risks
        for i, risk in enumerate(self.report_data.risk_data.risks, start=1):
            risk_table.rows[i].cells[0].text = risk.get('category', '')
            risk_table.rows[i].cells[1].text = risk.get('risk', '')
            risk_table.rows[i].cells[2].text = risk.get('probability', '')
            risk_table.rows[i].cells[3].text = risk.get('impact', '')
            risk_table.rows[i].cells[4].text = str(risk.get('score', ''))

        # Mitigation strategies
        self.doc.add_heading('3. Mitigation Strategies', level=2)

        for category, strategy in self.report_data.risk_data.mitigation_strategies.items():
            self.doc.add_heading(f"{category} Risks", level=3)
            self.doc.add_paragraph(strategy)

        self.doc.add_page_break()

    def generate_report(self, report_type: ReportType, output_path: Optional[str] = None) -> bytes:
        """
        Generate complete DOCX report

        Args:
            report_type: Type of report to generate
            output_path: Optional path to save DOCX file

        Returns:
            DOCX as bytes
        """
        # Add cover page
        self._add_cover_page()

        # Add sections based on report type
        if report_type in [ReportType.EXECUTIVE_SUMMARY, ReportType.DETAILED_PROJECT_REPORT]:
            self._add_executive_summary()

        if report_type in [ReportType.TECHNICAL_FEASIBILITY, ReportType.DETAILED_PROJECT_REPORT]:
            self._add_technical_section()

        if report_type in [ReportType.FINANCIAL_BANKABILITY, ReportType.DETAILED_PROJECT_REPORT]:
            self._add_financial_section()

        if report_type in [ReportType.RISK_ASSESSMENT, ReportType.DETAILED_PROJECT_REPORT]:
            self._add_risk_section()

        # Save to bytes
        buffer = io.BytesIO()
        self.doc.save(buffer)
        docx_bytes = buffer.getvalue()
        buffer.close()

        # Save to file if path provided
        if output_path:
            self.doc.save(output_path)

        return docx_bytes
