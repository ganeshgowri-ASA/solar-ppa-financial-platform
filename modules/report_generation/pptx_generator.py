"""
PPTX Report Generator
=====================

Generates PowerPoint presentations using python-pptx.
"""

import io
from typing import Optional
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

from .data_models import ReportData, ReportType
from .chart_generator import ChartGenerator


class PPTXReportGenerator:
    """Generate PowerPoint presentations for solar PV projects"""

    def __init__(self, report_data: ReportData):
        """
        Initialize PPTX generator

        Args:
            report_data: Complete report data
        """
        self.report_data = report_data
        self.chart_generator = ChartGenerator(report_data)
        self.prs = Presentation()
        self.prs.slide_width = Inches(10)
        self.prs.slide_height = Inches(7.5)

    def _hex_to_rgb(self, hex_color: str) -> RGBColor:
        """Convert hex color to RGB"""
        hex_color = hex_color.lstrip('#')
        return RGBColor(
            int(hex_color[0:2], 16),
            int(hex_color[2:4], 16),
            int(hex_color[4:6], 16)
        )

    def _add_title_slide(self):
        """Add title slide"""
        title_slide_layout = self.prs.slide_layouts[0]
        slide = self.prs.slides.add_slide(title_slide_layout)

        title = slide.shapes.title
        subtitle = slide.placeholders[1]

        title.text = self.report_data.project_info.project_name
        subtitle.text = (
            f"Investor Presentation\n\n"
            f"{self.report_data.project_info.client_name}\n"
            f"{self.report_data.project_info.date_prepared.strftime('%B %d, %Y')}"
        )

        # Style title
        title.text_frame.paragraphs[0].font.size = Pt(44)
        title.text_frame.paragraphs[0].font.bold = True
        title.text_frame.paragraphs[0].font.color.rgb = self._hex_to_rgb(
            self.report_data.branding.primary_color
        )

    def _add_project_overview_slide(self):
        """Add project overview slide"""
        slide_layout = self.prs.slide_layouts[1]  # Title and Content
        slide = self.prs.slides.add_slide(slide_layout)

        title = slide.shapes.title
        title.text = "Project Overview"

        # Add text box with project details
        left = Inches(1)
        top = Inches(2)
        width = Inches(8)
        height = Inches(4)

        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame

        details = [
            f"Location: {self.report_data.project_info.location}",
            f"System Capacity: {self.report_data.system_design.system_capacity:,.0f} kWp",
            f"Technology: {self.report_data.system_design.module_type}",
            f"Mounting: {self.report_data.system_design.mounting_type}",
            f"Annual Generation: {self.report_data.generation_estimate.annual_generation:,.0f} kWh",
            f"Project Investment: ${self.report_data.financial_data.total_capex:,.0f}"
        ]

        for detail in details:
            p = tf.add_paragraph()
            p.text = detail
            p.font.size = Pt(18)
            p.space_after = Pt(12)
            p.level = 0

    def _add_key_metrics_slide(self):
        """Add key metrics slide"""
        slide_layout = self.prs.slide_layouts[5]  # Blank
        slide = self.prs.slides.add_slide(slide_layout)

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
        title_frame = title_box.text_frame
        title_frame.text = "Key Financial Metrics"
        title_frame.paragraphs[0].font.size = Pt(32)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = self._hex_to_rgb(
            self.report_data.branding.primary_color
        )

        # Create metrics boxes
        metrics = [
            ("Project IRR", f"{self.report_data.financial_data.project_irr:.1f}%"),
            ("Equity IRR", f"{self.report_data.financial_data.equity_irr:.1f}%"),
            ("LCOE", f"${self.report_data.financial_data.lcoe:.3f}/kWh"),
            ("Payback", f"{self.report_data.financial_data.payback_period:.1f} years")
        ]

        box_width = Inches(2)
        box_height = Inches(1.5)
        spacing = Inches(0.3)
        start_left = Inches(0.8)
        start_top = Inches(2.5)

        for i, (label, value) in enumerate(metrics):
            left = start_left + (i * (box_width + spacing))

            # Box shape
            shape = slide.shapes.add_shape(
                1,  # Rectangle
                left, start_top, box_width, box_height
            )
            shape.fill.solid()
            shape.fill.fore_color.rgb = self._hex_to_rgb(self.report_data.branding.primary_color)
            shape.line.color.rgb = RGBColor(255, 255, 255)

            # Text
            text_frame = shape.text_frame
            text_frame.clear()

            # Label
            p = text_frame.paragraphs[0]
            p.text = label
            p.font.size = Pt(14)
            p.font.color.rgb = RGBColor(255, 255, 255)
            p.alignment = PP_ALIGN.CENTER

            # Value
            p = text_frame.add_paragraph()
            p.text = value
            p.font.size = Pt(24)
            p.font.bold = True
            p.font.color.rgb = RGBColor(255, 255, 255)
            p.alignment = PP_ALIGN.CENTER

    def _add_system_design_slide(self):
        """Add system design slide"""
        slide_layout = self.prs.slide_layouts[1]
        slide = self.prs.slides.add_slide(slide_layout)

        title = slide.shapes.title
        title.text = "System Design"

        # Create table
        rows, cols = 6, 2
        left = Inches(1.5)
        top = Inches(2)
        width = Inches(7)
        height = Inches(3)

        table = slide.shapes.add_table(rows, cols, left, top, width, height).table

        # Set column widths
        table.columns[0].width = Inches(3.5)
        table.columns[1].width = Inches(3.5)

        # Add data
        data = [
            ("System Capacity", f"{self.report_data.system_design.system_capacity:,.0f} kWp"),
            ("Module Type", self.report_data.system_design.module_type),
            ("Number of Modules", f"{self.report_data.system_design.module_count:,}"),
            ("Inverter Type", self.report_data.system_design.inverter_type),
            ("Tilt / Azimuth", f"{self.report_data.system_design.tilt_angle:.0f}° / {self.report_data.system_design.azimuth:.0f}°"),
            ("DC/AC Ratio", f"{self.report_data.system_design.dc_ac_ratio:.2f}")
        ]

        for i, (label, value) in enumerate(data):
            table.cell(i, 0).text = label
            table.cell(i, 1).text = value

            # Style cells
            for j in range(2):
                cell = table.cell(i, j)
                cell.text_frame.paragraphs[0].font.size = Pt(14)
                if j == 0:
                    cell.text_frame.paragraphs[0].font.bold = True

    def _add_generation_chart_slide(self):
        """Add energy generation chart slide"""
        slide_layout = self.prs.slide_layouts[5]  # Blank
        slide = self.prs.slides.add_slide(slide_layout)

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
        title_frame = title_box.text_frame
        title_frame.text = "Energy Generation"
        title_frame.paragraphs[0].font.size = Pt(32)
        title_frame.paragraphs[0].font.bold = True

        # Add monthly chart
        monthly_chart = self.chart_generator.generate_monthly_generation_chart()
        left = Inches(0.5)
        top = Inches(1.5)
        pic = slide.shapes.add_picture(monthly_chart, left, top, width=Inches(9))

    def _add_financial_charts_slide(self):
        """Add financial charts slide"""
        slide_layout = self.prs.slide_layouts[5]  # Blank
        slide = self.prs.slides.add_slide(slide_layout)

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
        title_frame = title_box.text_frame
        title_frame.text = "Financial Analysis"
        title_frame.paragraphs[0].font.size = Pt(32)
        title_frame.paragraphs[0].font.bold = True

        # Add CAPEX chart
        capex_chart = self.chart_generator.generate_capex_breakdown_chart()
        left = Inches(0.5)
        top = Inches(1.5)
        pic = slide.shapes.add_picture(capex_chart, left, top, width=Inches(4))

        # Add financial metrics chart
        metrics_chart = self.chart_generator.generate_financial_metrics_chart()
        left = Inches(5)
        top = Inches(1.5)
        pic = slide.shapes.add_picture(metrics_chart, left, top, width=Inches(4.5))

    def _add_cashflow_slide(self):
        """Add cash flow slide"""
        slide_layout = self.prs.slide_layouts[5]  # Blank
        slide = self.prs.slides.add_slide(slide_layout)

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
        title_frame = title_box.text_frame
        title_frame.text = "Project Cash Flow & DSCR"
        title_frame.paragraphs[0].font.size = Pt(32)
        title_frame.paragraphs[0].font.bold = True

        # Add cashflow chart
        cashflow_chart = self.chart_generator.generate_cashflow_chart()
        left = Inches(0.5)
        top = Inches(1.5)
        pic = slide.shapes.add_picture(cashflow_chart, left, top, width=Inches(9))

        # Add DSCR chart (on a new slide due to space)
        slide_layout = self.prs.slide_layouts[5]
        slide = self.prs.slides.add_slide(slide_layout)

        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
        title_frame = title_box.text_frame
        title_frame.text = "Debt Service Coverage Ratio"
        title_frame.paragraphs[0].font.size = Pt(32)
        title_frame.paragraphs[0].font.bold = True

        dscr_chart = self.chart_generator.generate_dscr_chart()
        left = Inches(0.5)
        top = Inches(1.5)
        pic = slide.shapes.add_picture(dscr_chart, left, top, width=Inches(9))

    def _add_risk_slide(self):
        """Add risk assessment slide"""
        slide_layout = self.prs.slide_layouts[5]  # Blank
        slide = self.prs.slides.add_slide(slide_layout)

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
        title_frame = title_box.text_frame
        title_frame.text = "Risk Assessment"
        title_frame.paragraphs[0].font.size = Pt(32)
        title_frame.paragraphs[0].font.bold = True

        # Add risk matrix chart
        risk_chart = self.chart_generator.generate_risk_matrix_chart()
        left = Inches(1.5)
        top = Inches(1.5)
        pic = slide.shapes.add_picture(risk_chart, left, top, width=Inches(7))

    def _add_summary_slide(self):
        """Add summary/conclusion slide"""
        slide_layout = self.prs.slide_layouts[1]
        slide = self.prs.slides.add_slide(slide_layout)

        title = slide.shapes.title
        title.text = "Investment Highlights"

        # Add bullet points
        left = Inches(1)
        top = Inches(2)
        width = Inches(8)
        height = Inches(4)

        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame

        highlights = [
            f"Strong technical feasibility with {self.report_data.generation_estimate.performance_ratio:.1f}% performance ratio",
            f"Attractive financial returns: {self.report_data.financial_data.equity_irr:.1f}% Equity IRR",
            f"Competitive LCOE of ${self.report_data.financial_data.lcoe:.3f}/kWh",
            f"Robust debt service coverage (Min DSCR > 1.2x)",
            "Comprehensive risk mitigation strategies in place",
            "Experienced developer with proven track record"
        ]

        for highlight in highlights:
            p = tf.add_paragraph()
            p.text = highlight
            p.font.size = Pt(16)
            p.space_after = Pt(12)
            p.level = 0

    def _add_contact_slide(self):
        """Add contact/closing slide"""
        slide_layout = self.prs.slide_layouts[6]  # Blank
        slide = self.prs.slides.add_slide(slide_layout)

        # Thank you text
        left = Inches(1)
        top = Inches(2.5)
        width = Inches(8)
        height = Inches(2)

        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.text = "Thank You"

        p = tf.paragraphs[0]
        p.font.size = Pt(54)
        p.font.bold = True
        p.alignment = PP_ALIGN.CENTER
        p.font.color.rgb = self._hex_to_rgb(self.report_data.branding.primary_color)

        # Contact info
        contact_box = slide.shapes.add_textbox(Inches(1), Inches(5), Inches(8), Inches(1.5))
        contact_frame = contact_box.text_frame
        contact_frame.text = (
            f"{self.report_data.branding.company_name}\n"
            f"For more information, please contact:\n"
            f"{self.report_data.project_info.developer_name}"
        )
        contact_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        contact_frame.paragraphs[0].font.size = Pt(14)

    def generate_report(self, report_type: ReportType = ReportType.INVESTOR_PRESENTATION,
                       output_path: Optional[str] = None) -> bytes:
        """
        Generate PowerPoint presentation

        Args:
            report_type: Type of report (typically INVESTOR_PRESENTATION)
            output_path: Optional path to save PPTX file

        Returns:
            PPTX as bytes
        """
        # Build presentation
        self._add_title_slide()
        self._add_project_overview_slide()
        self._add_key_metrics_slide()
        self._add_system_design_slide()
        self._add_generation_chart_slide()
        self._add_financial_charts_slide()
        self._add_cashflow_slide()
        self._add_risk_slide()
        self._add_summary_slide()
        self._add_contact_slide()

        # Save to bytes
        buffer = io.BytesIO()
        self.prs.save(buffer)
        pptx_bytes = buffer.getvalue()
        buffer.close()

        # Save to file if path provided
        if output_path:
            self.prs.save(output_path)

        return pptx_bytes
