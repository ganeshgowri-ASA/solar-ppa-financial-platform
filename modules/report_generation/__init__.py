"""
Report Generation Module for Solar PPA Financial Platform
=========================================================

This module provides comprehensive report generation capabilities for bankability
documentation including technical feasibility, financial analysis, and risk assessment.

Supported Report Types:
- Technical Feasibility Report
- Financial Bankability Report
- Risk Assessment Report
- Executive Summary
- Investor Presentation
- Detailed Project Report (DPR)

Export Formats:
- PDF (ReportLab)
- Microsoft Word (python-docx)
- PowerPoint (python-pptx)
- Excel (openpyxl)
- HTML (Jinja2)
"""

from .pdf_generator import PDFReportGenerator
from .docx_generator import DOCXReportGenerator
from .pptx_generator import PPTXReportGenerator
from .excel_exporter import ExcelExporter
from .template_manager import TemplateManager
from .chart_generator import ChartGenerator

__version__ = "1.0.0"
__all__ = [
    "PDFReportGenerator",
    "DOCXReportGenerator",
    "PPTXReportGenerator",
    "ExcelExporter",
    "TemplateManager",
    "ChartGenerator",
]
