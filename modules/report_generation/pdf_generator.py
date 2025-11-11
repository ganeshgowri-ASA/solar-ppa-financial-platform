"""
PDF Report Generator
====================

Generates professional PDF reports using ReportLab.
"""

import io
from typing import Optional, Dict, Any
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether
)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfgen import canvas

from .data_models import ReportData, ReportType
from .chart_generator import ChartGenerator


class NumberedCanvas(canvas.Canvas):
    """Custom canvas for page numbering and headers/footers"""

    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []
        self.project_name = kwargs.get('project_name', '')
        self.report_type = kwargs.get('report_type', '')
        self.watermark_text = kwargs.get('watermark_text', '')
        self.show_watermark = kwargs.get('show_watermark', False)

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_decorations(self, page_count):
        """Draw headers, footers, and watermarks"""
        page_num = self._pageNumber

        # Watermark
        if self.show_watermark and self.watermark_text:
            self.saveState()
            self.setFont('Helvetica-Bold', 80)
            self.setFillColorRGB(0.9, 0.9, 0.9, alpha=0.3)
            self.translate(letter[0] / 2, letter[1] / 2)
            self.rotate(45)
            self.drawCentredString(0, 0, self.watermark_text)
            self.restoreState()

        # Header
        self.saveState()
        self.setFont('Helvetica', 9)
        self.setFillColorRGB(0.3, 0.3, 0.3)
        self.drawString(0.75 * inch, letter[1] - 0.5 * inch, self.project_name)
        self.drawRightString(letter[0] - 0.75 * inch, letter[1] - 0.5 * inch,
                            datetime.now().strftime("%B %d, %Y"))
        self.line(0.75 * inch, letter[1] - 0.55 * inch,
                 letter[0] - 0.75 * inch, letter[1] - 0.55 * inch)
        self.restoreState()

        # Footer
        self.saveState()
        self.setFont('Helvetica', 9)
        self.setFillColorRGB(0.3, 0.3, 0.3)
        self.drawString(0.75 * inch, 0.5 * inch, self.report_type)
        self.drawCentredString(letter[0] / 2, 0.5 * inch, f"Page {page_num} of {page_count}")
        self.drawRightString(letter[0] - 0.75 * inch, 0.5 * inch, "Confidential")
        self.line(0.75 * inch, 0.55 * inch,
                 letter[0] - 0.75 * inch, 0.55 * inch)
        self.restoreState()


class PDFReportGenerator:
    """Generate PDF reports for solar PV projects"""

    def __init__(self, report_data: ReportData):
        """
        Initialize PDF generator

        Args:
            report_data: Complete report data
        """
        self.report_data = report_data
        self.chart_generator = ChartGenerator(report_data)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor(self.report_data.branding.primary_color),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))

        # Heading1 custom
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor(self.report_data.branding.primary_color),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))

        # Heading2 custom
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor(self.report_data.branding.secondary_color),
            spaceAfter=10,
            spaceBefore=10,
            fontName='Helvetica-Bold'
        ))

        # Heading3 custom
        self.styles.add(ParagraphStyle(
            name='CustomHeading3',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor(self.report_data.branding.accent_color),
            spaceAfter=8,
            spaceBefore=8,
            fontName='Helvetica-Bold'
        ))

        # Body text
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=10,
            alignment=TA_JUSTIFY,
            spaceAfter=6
        ))

    def _create_cover_page(self) -> list:
        """Create report cover page"""
        story = []

        # Add logo if available
        if self.report_data.branding.logo_path and Path(self.report_data.branding.logo_path).exists():
            logo = Image(self.report_data.branding.logo_path, width=2 * inch, height=1 * inch)
            story.append(logo)
            story.append(Spacer(1, 0.5 * inch))

        # Project name
        story.append(Spacer(1, 2 * inch))
        story.append(Paragraph(self.report_data.project_info.project_name, self.styles['CustomTitle']))
        story.append(Spacer(1, 0.5 * inch))

        # Report type
        report_type_text = "Technical & Financial Bankability Report"
        story.append(Paragraph(report_type_text, self.styles['CustomHeading1']))
        story.append(Spacer(1, inch))

        # Project details table
        project_details = [
            ['Project ID:', self.report_data.project_info.project_id],
            ['Location:', self.report_data.project_info.location],
            ['Client:', self.report_data.project_info.client_name],
            ['Developer:', self.report_data.project_info.developer_name],
            ['Date:', self.report_data.project_info.date_prepared.strftime("%B %d, %Y")],
            ['Revision:', self.report_data.project_info.revision],
            ['Status:', self.report_data.project_info.status]
        ]

        table = Table(project_details, colWidths=[2 * inch, 4 * inch])
        table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor(self.report_data.branding.primary_color)),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(table)
        story.append(Spacer(1, inch))

        # Footer text
        footer_text = f"Prepared by {self.report_data.branding.company_name}"
        story.append(Paragraph(footer_text, self.styles['Normal']))

        story.append(PageBreak())
        return story

    def _create_executive_summary(self) -> list:
        """Create executive summary section"""
        story = []

        story.append(Paragraph("Executive Summary", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.2 * inch))

        # Summary text
        if self.report_data.executive_summary:
            story.append(Paragraph(self.report_data.executive_summary, self.styles['CustomBody']))
            story.append(Spacer(1, 0.2 * inch))

        # Key metrics table
        story.append(Paragraph("Key Project Metrics", self.styles['CustomHeading2']))

        metrics_data = [
            ['Metric', 'Value'],
            ['System Capacity', f"{self.report_data.system_design.system_capacity:,.0f} kWp"],
            ['Annual Generation', f"{self.report_data.generation_estimate.annual_generation:,.0f} kWh"],
            ['Specific Yield', f"{self.report_data.generation_estimate.specific_yield:,.0f} kWh/kWp"],
            ['Performance Ratio', f"{self.report_data.generation_estimate.performance_ratio:.1f}%"],
            ['Total CAPEX', f"${self.report_data.financial_data.total_capex:,.0f}"],
            ['Specific Cost', f"${self.report_data.financial_data.total_capex/self.report_data.system_design.system_capacity:,.2f}/Wp"],
            ['LCOE', f"${self.report_data.financial_data.lcoe:.3f}/kWh"],
            ['Project IRR', f"{self.report_data.financial_data.project_irr:.1f}%"],
            ['Equity IRR', f"{self.report_data.financial_data.equity_irr:.1f}%"],
            ['NPV', f"${self.report_data.financial_data.npv:,.0f}"],
            ['Payback Period', f"{self.report_data.financial_data.payback_period:.1f} years"]
        ]

        table = Table(metrics_data, colWidths=[3 * inch, 3 * inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(self.report_data.branding.primary_color)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))
        story.append(table)
        story.append(PageBreak())

        return story

    def _create_technical_section(self) -> list:
        """Create technical feasibility section"""
        story = []

        story.append(Paragraph("Technical Feasibility Analysis", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.2 * inch))

        # Site information
        story.append(Paragraph("1. Site Information", self.styles['CustomHeading2']))
        site_data = [
            ['Parameter', 'Value'],
            ['Location', self.report_data.site_data.terrain_type],
            ['Site Area', f"{self.report_data.site_data.site_area:,.0f} m²"],
            ['Usable Area', f"{self.report_data.site_data.usable_area:,.0f} m²"],
            ['Terrain', self.report_data.site_data.terrain_type],
            ['Elevation', f"{self.report_data.site_data.elevation:.0f} m"],
            ['Access Road Distance', f"{self.report_data.site_data.access_road_distance:.1f} km"],
            ['Grid Distance', f"{self.report_data.site_data.grid_distance:.1f} km"]
        ]

        table = Table(site_data, colWidths=[3 * inch, 3 * inch])
        table.setStyle(self._get_default_table_style())
        story.append(table)
        story.append(Spacer(1, 0.3 * inch))

        # Solar resource
        story.append(Paragraph("2. Solar Resource Assessment", self.styles['CustomHeading2']))
        solar_data = [
            ['Parameter', 'Value'],
            ['Annual GHI', f"{self.report_data.solar_resource.annual_ghi:,.0f} kWh/m²/year"],
            ['Peak Sun Hours', f"{self.report_data.solar_resource.peak_sun_hours:.1f} hours/day"],
            ['Avg Temperature', f"{self.report_data.solar_resource.avg_temperature:.1f}°C"],
            ['Data Source', self.report_data.solar_resource.data_source],
            ['Uncertainty', f"±{self.report_data.solar_resource.uncertainty:.1f}%"]
        ]

        table = Table(solar_data, colWidths=[3 * inch, 3 * inch])
        table.setStyle(self._get_default_table_style())
        story.append(table)
        story.append(Spacer(1, 0.3 * inch))

        # System design
        story.append(Paragraph("3. System Design", self.styles['CustomHeading2']))
        system_data = [
            ['Parameter', 'Value'],
            ['System Capacity', f"{self.report_data.system_design.system_capacity:,.0f} kWp"],
            ['Module Type', self.report_data.system_design.module_type],
            ['Module Count', f"{self.report_data.system_design.module_count:,}"],
            ['Inverter Type', self.report_data.system_design.inverter_type],
            ['Inverter Count', str(self.report_data.system_design.inverter_count)],
            ['Mounting Type', self.report_data.system_design.mounting_type],
            ['Tilt Angle', f"{self.report_data.system_design.tilt_angle:.0f}°"],
            ['Azimuth', f"{self.report_data.system_design.azimuth:.0f}°"],
            ['DC/AC Ratio', f"{self.report_data.system_design.dc_ac_ratio:.2f}"]
        ]

        table = Table(system_data, colWidths=[3 * inch, 3 * inch])
        table.setStyle(self._get_default_table_style())
        story.append(table)
        story.append(Spacer(1, 0.3 * inch))

        # Add monthly generation chart
        story.append(Paragraph("4. Energy Generation Analysis", self.styles['CustomHeading2']))
        monthly_chart = self.chart_generator.generate_monthly_generation_chart()
        img = Image(monthly_chart, width=6 * inch, height=3 * inch)
        story.append(img)
        story.append(Spacer(1, 0.2 * inch))

        # Add system losses chart
        losses_chart = self.chart_generator.generate_system_losses_chart()
        img = Image(losses_chart, width=6 * inch, height=3 * inch)
        story.append(img)

        story.append(PageBreak())
        return story

    def _create_financial_section(self) -> list:
        """Create financial analysis section"""
        story = []

        story.append(Paragraph("Financial Analysis", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.2 * inch))

        # CAPEX chart
        story.append(Paragraph("1. Capital Expenditure (CAPEX)", self.styles['CustomHeading2']))
        capex_chart = self.chart_generator.generate_capex_breakdown_chart()
        img = Image(capex_chart, width=5 * inch, height=4 * inch)
        story.append(img)
        story.append(Spacer(1, 0.3 * inch))

        # OPEX chart
        story.append(Paragraph("2. Operating Expenditure (OPEX)", self.styles['CustomHeading2']))
        opex_chart = self.chart_generator.generate_opex_breakdown_chart()
        img = Image(opex_chart, width=5 * inch, height=4 * inch)
        story.append(img)
        story.append(PageBreak())

        # Financial metrics
        story.append(Paragraph("3. Financial Performance Metrics", self.styles['CustomHeading2']))
        metrics_chart = self.chart_generator.generate_financial_metrics_chart()
        img = Image(metrics_chart, width=6 * inch, height=3.5 * inch)
        story.append(img)
        story.append(Spacer(1, 0.3 * inch))

        # Cash flow
        story.append(Paragraph("4. Project Cash Flows", self.styles['CustomHeading2']))
        cashflow_chart = self.chart_generator.generate_cashflow_chart()
        img = Image(cashflow_chart, width=6.5 * inch, height=3.5 * inch)
        story.append(img)
        story.append(Spacer(1, 0.3 * inch))

        # DSCR
        story.append(Paragraph("5. Debt Service Coverage Ratio", self.styles['CustomHeading2']))
        dscr_chart = self.chart_generator.generate_dscr_chart()
        img = Image(dscr_chart, width=6.5 * inch, height=3.5 * inch)
        story.append(img)

        story.append(PageBreak())
        return story

    def _create_risk_section(self) -> list:
        """Create risk assessment section"""
        story = []

        story.append(Paragraph("Risk Assessment", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.2 * inch))

        # Risk matrix chart
        story.append(Paragraph("1. Risk Matrix", self.styles['CustomHeading2']))
        risk_chart = self.chart_generator.generate_risk_matrix_chart()
        img = Image(risk_chart, width=6 * inch, height=4.5 * inch)
        story.append(img)
        story.append(Spacer(1, 0.3 * inch))

        # Risk table
        story.append(Paragraph("2. Risk Register", self.styles['CustomHeading2']))
        risk_data = [['Category', 'Risk', 'Probability', 'Impact', 'Score']]

        for risk in self.report_data.risk_data.risks:
            risk_data.append([
                risk.get('category', ''),
                risk.get('risk', ''),
                risk.get('probability', ''),
                risk.get('impact', ''),
                str(risk.get('score', ''))
            ])

        table = Table(risk_data, colWidths=[1.2 * inch, 2.5 * inch, 1.2 * inch, 1.2 * inch, 0.8 * inch])
        table.setStyle(self._get_default_table_style())
        story.append(table)

        story.append(PageBreak())
        return story

    def _get_default_table_style(self) -> TableStyle:
        """Get default table style"""
        return TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(self.report_data.branding.primary_color)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ])

    def generate_report(self, report_type: ReportType, output_path: Optional[str] = None) -> bytes:
        """
        Generate complete PDF report

        Args:
            report_type: Type of report to generate
            output_path: Optional path to save PDF file

        Returns:
            PDF as bytes
        """
        # Create PDF buffer
        buffer = io.BytesIO()

        # Create document
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.75 * inch,
            leftMargin=0.75 * inch,
            topMargin=inch,
            bottomMargin=inch
        )

        # Build story
        story = []

        # Cover page
        story.extend(self._create_cover_page())

        # Add sections based on report type
        if report_type in [ReportType.EXECUTIVE_SUMMARY, ReportType.DETAILED_PROJECT_REPORT]:
            story.extend(self._create_executive_summary())

        if report_type in [ReportType.TECHNICAL_FEASIBILITY, ReportType.DETAILED_PROJECT_REPORT]:
            story.extend(self._create_technical_section())

        if report_type in [ReportType.FINANCIAL_BANKABILITY, ReportType.DETAILED_PROJECT_REPORT]:
            story.extend(self._create_financial_section())

        if report_type in [ReportType.RISK_ASSESSMENT, ReportType.DETAILED_PROJECT_REPORT]:
            story.extend(self._create_risk_section())

        # Build PDF with custom canvas
        doc.build(
            story,
            canvasmaker=lambda *args, **kwargs: NumberedCanvas(
                *args,
                project_name=self.report_data.project_info.project_name,
                report_type=report_type.value.replace('_', ' ').title(),
                watermark_text=self.report_data.branding.watermark_text,
                show_watermark=self.report_data.branding.show_watermark,
                **kwargs
            )
        )

        # Get PDF bytes
        pdf_bytes = buffer.getvalue()
        buffer.close()

        # Save to file if path provided
        if output_path:
            with open(output_path, 'wb') as f:
                f.write(pdf_bytes)

        return pdf_bytes
