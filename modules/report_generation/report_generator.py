"""Report generation for PDF, Word, PowerPoint, Excel."""

from typing import Dict, Any, Optional
import pandas as pd
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generate reports in multiple formats."""

    def __init__(self, project_data: Dict[str, Any]):
        """Initialize report generator."""
        self.project_data = project_data

    def generate_pdf_report(self, filepath: str) -> bool:
        """Generate PDF report."""
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import inch

            doc = SimpleDocTemplate(filepath, pagesize=A4)
            story = []
            styles = getSampleStyleSheet()

            # Title
            title = Paragraph(
                f"Solar PPA Project Report - {self.project_data.get('name', 'Project')}",
                styles['Title']
            )
            story.append(title)
            story.append(Spacer(1, 0.2*inch))

            # Executive Summary
            story.append(Paragraph("Executive Summary", styles['Heading1']))
            story.append(Paragraph(
                f"Capacity: {self.project_data.get('capacity_kw', 0)} kW",
                styles['Normal']
            ))

            doc.build(story)
            return True

        except Exception as e:
            logger.error(f"PDF generation failed: {e}")
            return False

    def generate_excel_report(self, filepath: str) -> bool:
        """Generate Excel report."""
        try:
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                # Summary sheet
                summary = pd.DataFrame([self.project_data])
                summary.to_excel(writer, sheet_name='Summary', index=False)

                # Cash flows if available
                if 'cash_flows' in self.project_data:
                    cf_df = pd.DataFrame(self.project_data['cash_flows'])
                    cf_df.to_excel(writer, sheet_name='Cash Flows', index=False)

            return True

        except Exception as e:
            logger.error(f"Excel generation failed: {e}")
            return False
