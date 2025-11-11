"""
Comprehensive Tests for Report Generation Module
================================================

Tests for all report generation functionality including PDF, DOCX, PPTX, Excel, and charts.
"""

import pytest
import io
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from modules.report_generation.data_models import (
    ReportData, ReportType, ReportFormat, create_sample_data,
    ProjectInfo, SiteData, SolarResourceData, SystemDesign,
    GenerationEstimate, FinancialData, RiskData, BrandingConfig
)
from modules.report_generation.chart_generator import ChartGenerator
from modules.report_generation.template_manager import TemplateManager
from modules.report_generation.pdf_generator import PDFReportGenerator
from modules.report_generation.docx_generator import DOCXReportGenerator
from modules.report_generation.pptx_generator import PPTXReportGenerator
from modules.report_generation.excel_exporter import ExcelExporter


@pytest.fixture
def sample_report_data():
    """Fixture providing sample report data"""
    return create_sample_data()


class TestDataModels:
    """Tests for data models"""

    def test_create_sample_data(self):
        """Test sample data creation"""
        data = create_sample_data()
        assert isinstance(data, ReportData)
        assert data.project_info.project_name == "Sample Solar PV Project"
        assert data.system_design.system_capacity == 5000
        assert data.financial_data.total_capex > 0

    def test_report_type_enum(self):
        """Test report type enumeration"""
        assert ReportType.TECHNICAL_FEASIBILITY.value == "technical_feasibility"
        assert ReportType.FINANCIAL_BANKABILITY.value == "financial_bankability"
        assert ReportType.EXECUTIVE_SUMMARY.value == "executive_summary"

    def test_report_format_enum(self):
        """Test report format enumeration"""
        assert ReportFormat.PDF.value == "pdf"
        assert ReportFormat.DOCX.value == "docx"
        assert ReportFormat.PPTX.value == "pptx"
        assert ReportFormat.XLSX.value == "xlsx"

    def test_branding_config(self):
        """Test branding configuration"""
        branding = BrandingConfig(
            company_name="Test Company",
            primary_color="#FF0000",
            show_watermark=True,
            watermark_text="TEST"
        )
        assert branding.company_name == "Test Company"
        assert branding.primary_color == "#FF0000"
        assert branding.show_watermark is True


class TestChartGenerator:
    """Tests for chart generation"""

    def test_chart_generator_initialization(self, sample_report_data):
        """Test chart generator initialization"""
        generator = ChartGenerator(sample_report_data)
        assert generator.report_data == sample_report_data
        assert generator.branding == sample_report_data.branding

    def test_monthly_generation_chart(self, sample_report_data):
        """Test monthly generation chart generation"""
        generator = ChartGenerator(sample_report_data)
        chart_bytes = generator.generate_monthly_generation_chart()
        assert isinstance(chart_bytes, io.BytesIO)
        assert chart_bytes.getvalue() is not None
        assert len(chart_bytes.getvalue()) > 0

    def test_yearly_generation_chart(self, sample_report_data):
        """Test yearly generation chart generation"""
        generator = ChartGenerator(sample_report_data)
        chart_bytes = generator.generate_yearly_generation_chart()
        assert isinstance(chart_bytes, io.BytesIO)
        assert len(chart_bytes.getvalue()) > 0

    def test_system_losses_chart(self, sample_report_data):
        """Test system losses chart generation"""
        generator = ChartGenerator(sample_report_data)
        chart_bytes = generator.generate_system_losses_chart()
        assert isinstance(chart_bytes, io.BytesIO)
        assert len(chart_bytes.getvalue()) > 0

    def test_capex_breakdown_chart(self, sample_report_data):
        """Test CAPEX breakdown chart generation"""
        generator = ChartGenerator(sample_report_data)
        chart_bytes = generator.generate_capex_breakdown_chart()
        assert isinstance(chart_bytes, io.BytesIO)
        assert len(chart_bytes.getvalue()) > 0

    def test_opex_breakdown_chart(self, sample_report_data):
        """Test OPEX breakdown chart generation"""
        generator = ChartGenerator(sample_report_data)
        chart_bytes = generator.generate_opex_breakdown_chart()
        assert isinstance(chart_bytes, io.BytesIO)
        assert len(chart_bytes.getvalue()) > 0

    def test_cashflow_chart(self, sample_report_data):
        """Test cash flow chart generation"""
        generator = ChartGenerator(sample_report_data)
        chart_bytes = generator.generate_cashflow_chart()
        assert isinstance(chart_bytes, io.BytesIO)
        assert len(chart_bytes.getvalue()) > 0

    def test_dscr_chart(self, sample_report_data):
        """Test DSCR chart generation"""
        generator = ChartGenerator(sample_report_data)
        chart_bytes = generator.generate_dscr_chart()
        assert isinstance(chart_bytes, io.BytesIO)
        assert len(chart_bytes.getvalue()) > 0

    def test_risk_matrix_chart(self, sample_report_data):
        """Test risk matrix chart generation"""
        generator = ChartGenerator(sample_report_data)
        chart_bytes = generator.generate_risk_matrix_chart()
        assert isinstance(chart_bytes, io.BytesIO)
        assert len(chart_bytes.getvalue()) > 0

    def test_financial_metrics_chart(self, sample_report_data):
        """Test financial metrics chart generation"""
        generator = ChartGenerator(sample_report_data)
        chart_bytes = generator.generate_financial_metrics_chart()
        assert isinstance(chart_bytes, io.BytesIO)
        assert len(chart_bytes.getvalue()) > 0

    def test_generate_all_charts(self, sample_report_data):
        """Test generating all charts at once"""
        generator = ChartGenerator(sample_report_data)
        charts = generator.generate_all_charts()
        assert isinstance(charts, dict)
        assert len(charts) == 9  # All chart types
        assert 'monthly_generation' in charts
        assert 'yearly_generation' in charts
        assert 'capex_breakdown' in charts


class TestTemplateManager:
    """Tests for template management"""

    def test_template_manager_initialization(self):
        """Test template manager initialization"""
        manager = TemplateManager()
        assert manager.template_dir is not None
        assert manager.env is not None

    def test_format_currency_filter(self, sample_report_data):
        """Test currency formatting filter"""
        manager = TemplateManager()
        assert manager._format_currency(1000000) == "$1.00M"
        assert manager._format_currency(5000) == "$5.00K"
        assert manager._format_currency(500) == "$500.00"

    def test_format_percentage_filter(self, sample_report_data):
        """Test percentage formatting filter"""
        manager = TemplateManager()
        assert manager._format_percentage(12.5) == "12.5%"
        assert manager._format_percentage(100) == "100.0%"

    def test_render_executive_summary(self, sample_report_data):
        """Test executive summary rendering"""
        manager = TemplateManager()
        content = manager.render_executive_summary(sample_report_data)
        assert isinstance(content, str)
        assert "Executive Summary" in content
        assert sample_report_data.project_info.project_name in content

    def test_render_technical_section(self, sample_report_data):
        """Test technical section rendering"""
        manager = TemplateManager()
        content = manager.render_technical_section(sample_report_data)
        assert isinstance(content, str)
        assert "Technical Feasibility" in content
        assert "Solar Resource" in content

    def test_render_financial_section(self, sample_report_data):
        """Test financial section rendering"""
        manager = TemplateManager()
        content = manager.render_financial_section(sample_report_data)
        assert isinstance(content, str)
        assert "Financial Bankability" in content
        assert "CAPEX" in content

    def test_render_risk_section(self, sample_report_data):
        """Test risk section rendering"""
        manager = TemplateManager()
        content = manager.render_risk_section(sample_report_data)
        assert isinstance(content, str)
        assert "Risk Assessment" in content

    def test_render_html_report(self, sample_report_data):
        """Test HTML report rendering"""
        manager = TemplateManager()
        html = manager.render_html_report(sample_report_data, ReportType.EXECUTIVE_SUMMARY)
        assert isinstance(html, str)
        assert "<!DOCTYPE html>" in html
        assert sample_report_data.project_info.project_name in html


class TestPDFGenerator:
    """Tests for PDF generation"""

    def test_pdf_generator_initialization(self, sample_report_data):
        """Test PDF generator initialization"""
        generator = PDFReportGenerator(sample_report_data)
        assert generator.report_data == sample_report_data
        assert generator.chart_generator is not None

    def test_generate_executive_summary_pdf(self, sample_report_data):
        """Test executive summary PDF generation"""
        generator = PDFReportGenerator(sample_report_data)
        pdf_bytes = generator.generate_report(ReportType.EXECUTIVE_SUMMARY)
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        assert pdf_bytes[:4] == b'%PDF'  # PDF header

    def test_generate_technical_pdf(self, sample_report_data):
        """Test technical feasibility PDF generation"""
        generator = PDFReportGenerator(sample_report_data)
        pdf_bytes = generator.generate_report(ReportType.TECHNICAL_FEASIBILITY)
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        assert pdf_bytes[:4] == b'%PDF'

    def test_generate_financial_pdf(self, sample_report_data):
        """Test financial bankability PDF generation"""
        generator = PDFReportGenerator(sample_report_data)
        pdf_bytes = generator.generate_report(ReportType.FINANCIAL_BANKABILITY)
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        assert pdf_bytes[:4] == b'%PDF'

    def test_generate_full_report_pdf(self, sample_report_data):
        """Test detailed project report PDF generation"""
        generator = PDFReportGenerator(sample_report_data)
        pdf_bytes = generator.generate_report(ReportType.DETAILED_PROJECT_REPORT)
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        assert pdf_bytes[:4] == b'%PDF'


class TestDOCXGenerator:
    """Tests for DOCX generation"""

    def test_docx_generator_initialization(self, sample_report_data):
        """Test DOCX generator initialization"""
        generator = DOCXReportGenerator(sample_report_data)
        assert generator.report_data == sample_report_data
        assert generator.doc is not None

    def test_generate_executive_summary_docx(self, sample_report_data):
        """Test executive summary DOCX generation"""
        generator = DOCXReportGenerator(sample_report_data)
        docx_bytes = generator.generate_report(ReportType.EXECUTIVE_SUMMARY)
        assert isinstance(docx_bytes, bytes)
        assert len(docx_bytes) > 0

    def test_generate_technical_docx(self, sample_report_data):
        """Test technical feasibility DOCX generation"""
        generator = DOCXReportGenerator(sample_report_data)
        docx_bytes = generator.generate_report(ReportType.TECHNICAL_FEASIBILITY)
        assert isinstance(docx_bytes, bytes)
        assert len(docx_bytes) > 0

    def test_generate_full_report_docx(self, sample_report_data):
        """Test detailed project report DOCX generation"""
        generator = DOCXReportGenerator(sample_report_data)
        docx_bytes = generator.generate_report(ReportType.DETAILED_PROJECT_REPORT)
        assert isinstance(docx_bytes, bytes)
        assert len(docx_bytes) > 0


class TestPPTXGenerator:
    """Tests for PowerPoint generation"""

    def test_pptx_generator_initialization(self, sample_report_data):
        """Test PPTX generator initialization"""
        generator = PPTXReportGenerator(sample_report_data)
        assert generator.report_data == sample_report_data
        assert generator.prs is not None

    def test_generate_investor_presentation(self, sample_report_data):
        """Test investor presentation generation"""
        generator = PPTXReportGenerator(sample_report_data)
        pptx_bytes = generator.generate_report(ReportType.INVESTOR_PRESENTATION)
        assert isinstance(pptx_bytes, bytes)
        assert len(pptx_bytes) > 0

    def test_presentation_has_slides(self, sample_report_data):
        """Test that presentation has multiple slides"""
        generator = PPTXReportGenerator(sample_report_data)
        generator.generate_report(ReportType.INVESTOR_PRESENTATION)
        assert len(generator.prs.slides) >= 10  # Should have at least 10 slides


class TestExcelExporter:
    """Tests for Excel export"""

    def test_excel_exporter_initialization(self, sample_report_data):
        """Test Excel exporter initialization"""
        exporter = ExcelExporter(sample_report_data)
        assert exporter.report_data == sample_report_data
        assert exporter.wb is not None

    def test_generate_excel_export(self, sample_report_data):
        """Test Excel export generation"""
        exporter = ExcelExporter(sample_report_data)
        excel_bytes = exporter.generate_export()
        assert isinstance(excel_bytes, bytes)
        assert len(excel_bytes) > 0

    def test_excel_has_multiple_sheets(self, sample_report_data):
        """Test that Excel workbook has multiple sheets"""
        exporter = ExcelExporter(sample_report_data)
        exporter.generate_export()
        assert len(exporter.wb.sheetnames) >= 5  # Summary, CAPEX, OPEX, Generation, Financial Model


class TestIntegration:
    """Integration tests for complete workflows"""

    def test_generate_all_report_formats(self, sample_report_data):
        """Test generating all report formats"""
        # PDF
        pdf_gen = PDFReportGenerator(sample_report_data)
        pdf_bytes = pdf_gen.generate_report(ReportType.DETAILED_PROJECT_REPORT)
        assert len(pdf_bytes) > 0

        # DOCX
        docx_gen = DOCXReportGenerator(sample_report_data)
        docx_bytes = docx_gen.generate_report(ReportType.DETAILED_PROJECT_REPORT)
        assert len(docx_bytes) > 0

        # PPTX
        pptx_gen = PPTXReportGenerator(sample_report_data)
        pptx_bytes = pptx_gen.generate_report(ReportType.INVESTOR_PRESENTATION)
        assert len(pptx_bytes) > 0

        # Excel
        excel_exp = ExcelExporter(sample_report_data)
        excel_bytes = excel_exp.generate_export()
        assert len(excel_bytes) > 0

    def test_custom_branding(self, sample_report_data):
        """Test custom branding in reports"""
        sample_report_data.branding = BrandingConfig(
            company_name="Custom Company",
            primary_color="#FF5733",
            show_watermark=True,
            watermark_text="CONFIDENTIAL"
        )

        pdf_gen = PDFReportGenerator(sample_report_data)
        pdf_bytes = pdf_gen.generate_report(ReportType.EXECUTIVE_SUMMARY)
        assert len(pdf_bytes) > 0

    def test_financial_calculations(self, sample_report_data):
        """Test financial calculations consistency"""
        fin = sample_report_data.financial_data

        # Test CAPEX total
        capex_sum = (
            fin.module_cost + fin.inverter_cost + fin.bos_cost +
            fin.installation_cost + fin.engineering_cost + fin.land_cost +
            fin.grid_connection_cost + fin.other_capex
        )
        assert abs(capex_sum - fin.total_capex) < 0.01

        # Test OPEX total
        opex_sum = (
            fin.om_cost + fin.insurance_cost + fin.land_lease_cost +
            fin.monitoring_cost + fin.admin_cost
        )
        assert abs(opex_sum - fin.total_opex) < 0.01


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
