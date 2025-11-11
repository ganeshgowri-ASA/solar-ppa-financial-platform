"""
Report Generator for GenSpark AI

Automated generation of various reports including executive summaries,
technical feasibility, financial analysis, risk assessments, and more.
Supports export to multiple formats (Markdown, PDF, DOCX).
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime
from enum import Enum

from genspark_integration.client import GenSparkClient
from genspark_integration.orchestrator import AIOrchestrator
from genspark_integration.prompt_templates import PromptType
from genspark_integration.response_parser import ResponseParser, ParsedResponse
from genspark_integration.context_manager import ContextManager, get_context_manager

logger = logging.getLogger(__name__)


class ReportFormat(Enum):
    """Report output formats"""
    MARKDOWN = "markdown"
    HTML = "html"
    PDF = "pdf"
    DOCX = "docx"
    JSON = "json"


class ReportType(Enum):
    """Types of reports"""
    EXECUTIVE_SUMMARY = "executive_summary"
    TECHNICAL_FEASIBILITY = "technical_feasibility"
    FINANCIAL_ANALYSIS = "financial_analysis"
    RISK_ASSESSMENT = "risk_assessment"
    COMPONENT_SELECTION = "component_selection"
    OPTIMIZATION = "optimization"
    SENSITIVITY_ANALYSIS = "sensitivity_analysis"
    INVESTMENT_PITCH = "investment_pitch"
    COMPREHENSIVE = "comprehensive"  # All-in-one report


class ReportGenerator:
    """
    Generates various reports for solar PPA projects

    Features:
    - Multiple report types
    - AI-generated content
    - Template-based formatting
    - Export to multiple formats
    - Batch report generation
    - Report customization
    """

    def __init__(
        self,
        client: Optional[GenSparkClient] = None,
        orchestrator: Optional[AIOrchestrator] = None,
        context_manager: Optional[ContextManager] = None
    ):
        """
        Initialize report generator

        Args:
            client: GenSpark client instance
            orchestrator: AI orchestrator instance
            context_manager: Context manager instance
        """
        self.client = client or GenSparkClient()
        self.orchestrator = orchestrator or AIOrchestrator(client=self.client)
        self.context_manager = context_manager or get_context_manager()
        self.parser = ResponseParser()

    async def generate_executive_summary(
        self,
        project_data: Dict[str, Any]
    ) -> ParsedResponse:
        """
        Generate executive summary

        Args:
            project_data: Project data including metrics, risks, etc.

        Returns:
            Parsed executive summary
        """
        logger.info("Generating executive summary")

        # Prepare data
        data = {
            "project_details": project_data.get("project_details", {}),
            "financial_metrics": project_data.get("financial_metrics", {}),
            "risk_assessment": project_data.get("risk_assessment", {}),
        }

        # Generate report
        result = await self.orchestrator.generate_report(
            report_type=PromptType.EXECUTIVE_SUMMARY,
            data=data
        )

        return result

    async def generate_technical_feasibility(
        self,
        project_data: Dict[str, Any]
    ) -> ParsedResponse:
        """
        Generate technical feasibility report

        Args:
            project_data: Project technical data

        Returns:
            Parsed technical report
        """
        logger.info("Generating technical feasibility report")

        data = {
            "site_info": project_data.get("site_info", {}),
            "system_design": project_data.get("system_design", {}),
            "components": project_data.get("components", {}),
            "environmental_data": project_data.get("environmental_data", {}),
        }

        result = await self.orchestrator.generate_report(
            report_type=PromptType.TECHNICAL_FEASIBILITY,
            data=data
        )

        return result

    async def generate_financial_analysis(
        self,
        project_data: Dict[str, Any]
    ) -> ParsedResponse:
        """
        Generate financial analysis report

        Args:
            project_data: Project financial data

        Returns:
            Parsed financial report
        """
        logger.info("Generating financial analysis report")

        data = {
            "project_economics": project_data.get("project_economics", {}),
            "cash_flows": project_data.get("cash_flows", {}),
            "npv": project_data.get("npv", "N/A"),
            "irr": project_data.get("irr", "N/A"),
            "payback": project_data.get("payback", "N/A"),
            "lcoe": project_data.get("lcoe", "N/A"),
            "financing": project_data.get("financing", {}),
        }

        result = await self.orchestrator.generate_report(
            report_type=PromptType.FINANCIAL_ANALYSIS,
            data=data
        )

        return result

    async def generate_risk_assessment(
        self,
        project_data: Dict[str, Any]
    ) -> ParsedResponse:
        """
        Generate risk assessment report

        Args:
            project_data: Project risk data

        Returns:
            Parsed risk report
        """
        logger.info("Generating risk assessment report")

        data = {
            "project_context": project_data.get("project_context", {}),
            "risks": project_data.get("risks", []),
            "risk_metrics": project_data.get("risk_metrics", {}),
            "market_conditions": project_data.get("market_conditions", {}),
        }

        result = await self.orchestrator.generate_report(
            report_type=PromptType.RISK_ASSESSMENT,
            data=data
        )

        return result

    async def generate_component_selection_rationale(
        self,
        project_data: Dict[str, Any]
    ) -> ParsedResponse:
        """
        Generate component selection rationale

        Args:
            project_data: Component data

        Returns:
            Parsed rationale report
        """
        logger.info("Generating component selection rationale")

        data = {
            "components": project_data.get("components", {}),
            "criteria": project_data.get("criteria", {}),
            "alternatives": project_data.get("alternatives", []),
            "performance_data": project_data.get("performance_data", {}),
            "panel_details": project_data.get("panel_details", "N/A"),
            "inverter_details": project_data.get("inverter_details", "N/A"),
            "mounting_details": project_data.get("mounting_details", "N/A"),
            "other_components": project_data.get("other_components", "N/A"),
        }

        result = await self.orchestrator.generate_report(
            report_type=PromptType.COMPONENT_SELECTION,
            data=data
        )

        return result

    async def generate_optimization_recommendations(
        self,
        project_data: Dict[str, Any]
    ) -> ParsedResponse:
        """
        Generate optimization recommendations

        Args:
            project_data: Current project configuration

        Returns:
            Parsed recommendations
        """
        logger.info("Generating optimization recommendations")

        data = {
            "current_config": project_data.get("current_config", {}),
            "performance_metrics": project_data.get("performance_metrics", {}),
            "financial_results": project_data.get("financial_results", {}),
            "constraints": project_data.get("constraints", {}),
            "opportunities": project_data.get("opportunities", []),
        }

        result = await self.orchestrator.generate_report(
            report_type=PromptType.OPTIMIZATION_RECOMMENDATIONS,
            data=data
        )

        return result

    async def generate_sensitivity_analysis_interpretation(
        self,
        project_data: Dict[str, Any]
    ) -> ParsedResponse:
        """
        Generate sensitivity analysis interpretation

        Args:
            project_data: Sensitivity analysis results

        Returns:
            Parsed interpretation
        """
        logger.info("Generating sensitivity analysis interpretation")

        data = {
            "baseline": project_data.get("baseline", {}),
            "sensitivity_results": project_data.get("sensitivity_results", {}),
            "variables": project_data.get("variables", []),
            "scenarios": project_data.get("scenarios", {}),
        }

        result = await self.orchestrator.generate_report(
            report_type=PromptType.SENSITIVITY_ANALYSIS,
            data=data
        )

        return result

    async def generate_investment_pitch(
        self,
        project_data: Dict[str, Any]
    ) -> ParsedResponse:
        """
        Generate investment pitch

        Args:
            project_data: Project investment data

        Returns:
            Parsed pitch content
        """
        logger.info("Generating investment pitch")

        data = {
            "opportunity": project_data.get("opportunity", {}),
            "financials": project_data.get("financials", {}),
            "market": project_data.get("market", {}),
            "advantages": project_data.get("advantages", []),
            "team": project_data.get("team", {}),
        }

        result = await self.orchestrator.generate_report(
            report_type=PromptType.INVESTMENT_PITCH,
            data=data
        )

        return result

    async def generate_comprehensive_report(
        self,
        project_data: Dict[str, Any],
        include_sections: Optional[List[str]] = None
    ) -> Dict[str, ParsedResponse]:
        """
        Generate comprehensive report with multiple sections

        Args:
            project_data: Complete project data
            include_sections: List of sections to include (None = all)

        Returns:
            Dictionary of section names to parsed reports
        """
        logger.info("Generating comprehensive report")

        all_sections = {
            "executive_summary": self.generate_executive_summary,
            "technical_feasibility": self.generate_technical_feasibility,
            "financial_analysis": self.generate_financial_analysis,
            "risk_assessment": self.generate_risk_assessment,
            "component_selection": self.generate_component_selection_rationale,
            "optimization": self.generate_optimization_recommendations,
            "sensitivity_analysis": self.generate_sensitivity_analysis_interpretation,
        }

        # Filter sections
        if include_sections:
            sections = {
                k: v for k, v in all_sections.items()
                if k in include_sections
            }
        else:
            sections = all_sections

        # Generate all sections in parallel
        results = {}
        tasks = []

        for section_name, generator_func in sections.items():
            tasks.append(generator_func(project_data))

        # Execute in parallel
        section_results = await asyncio.gather(*tasks, return_exceptions=True)

        # Collect results
        for section_name, result in zip(sections.keys(), section_results):
            if isinstance(result, Exception):
                logger.error(f"Error generating {section_name}: {str(result)}")
                results[section_name] = None
            else:
                results[section_name] = result

        return results

    def format_report_markdown(
        self,
        report: ParsedResponse,
        title: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Format report as Markdown

        Args:
            report: Parsed report
            title: Report title
            metadata: Additional metadata

        Returns:
            Markdown-formatted report
        """
        lines = []

        # Header
        lines.append(f"# {title}")
        lines.append("")

        # Metadata
        if metadata:
            lines.append("---")
            for key, value in metadata.items():
                lines.append(f"**{key}:** {value}")
            lines.append("---")
            lines.append("")

        # Content
        lines.append(report.raw_text)

        # Footer
        lines.append("")
        lines.append("---")
        lines.append(f"*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")

        return "\n".join(lines)

    def format_comprehensive_report_markdown(
        self,
        reports: Dict[str, ParsedResponse],
        project_name: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Format comprehensive report as Markdown

        Args:
            reports: Dictionary of section reports
            project_name: Project name
            metadata: Additional metadata

        Returns:
            Markdown-formatted comprehensive report
        """
        lines = []

        # Title page
        lines.append(f"# {project_name}")
        lines.append("## Comprehensive Project Report")
        lines.append("")

        # Metadata
        if metadata:
            lines.append("### Project Information")
            lines.append("")
            for key, value in metadata.items():
                lines.append(f"**{key}:** {value}")
            lines.append("")

        # Table of contents
        lines.append("## Table of Contents")
        lines.append("")
        for i, section_name in enumerate(reports.keys(), 1):
            title = section_name.replace("_", " ").title()
            lines.append(f"{i}. [{title}](#{section_name})")
        lines.append("")
        lines.append("---")
        lines.append("")

        # Sections
        for section_name, report in reports.items():
            if report is None:
                continue

            title = section_name.replace("_", " ").title()
            lines.append(f"## {title} {{#{section_name}}}")
            lines.append("")
            lines.append(report.raw_text)
            lines.append("")
            lines.append("---")
            lines.append("")

        # Footer
        lines.append(f"*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")

        return "\n".join(lines)

    async def export_report(
        self,
        report: ParsedResponse,
        output_path: str,
        format: ReportFormat = ReportFormat.MARKDOWN,
        title: str = "Report",
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Export report to file

        Args:
            report: Parsed report
            output_path: Output file path
            format: Output format
            title: Report title
            metadata: Additional metadata
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if format == ReportFormat.MARKDOWN:
            content = self.format_report_markdown(report, title, metadata)
            output_path.write_text(content)
            logger.info(f"Report exported to {output_path}")

        elif format == ReportFormat.JSON:
            import json
            content = {
                "title": title,
                "metadata": metadata or {},
                "sections": report.sections,
                "raw_text": report.raw_text,
                "generated_at": datetime.now().isoformat()
            }
            output_path.write_text(json.dumps(content, indent=2))
            logger.info(f"Report exported to {output_path}")

        elif format == ReportFormat.HTML:
            html_content = self.parser.format_for_display(report.raw_text, format="html")
            html_template = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; }}
        h1, h2, h3 {{ color: #2c3e50; }}
        .metadata {{ background: #f8f9fa; padding: 15px; border-left: 4px solid #3498db; }}
        .footer {{ margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    {"<div class='metadata'>" + "<br>".join([f"<strong>{k}:</strong> {v}" for k, v in (metadata or {}).items()]) + "</div>" if metadata else ""}
    <div class="content">
        {html_content}
    </div>
    <div class="footer">
        <em>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</em>
    </div>
</body>
</html>
"""
            output_path.write_text(html_template)
            logger.info(f"Report exported to {output_path}")

        elif format == ReportFormat.PDF:
            # PDF export requires additional libraries (e.g., weasyprint, reportlab)
            logger.warning("PDF export not implemented. Use external tool to convert HTML/Markdown.")
            # Fallback to HTML
            await self.export_report(report, str(output_path).replace('.pdf', '.html'),
                                    ReportFormat.HTML, title, metadata)

        elif format == ReportFormat.DOCX:
            # DOCX export requires python-docx
            logger.warning("DOCX export not implemented. Use external tool to convert HTML/Markdown.")
            # Fallback to Markdown
            await self.export_report(report, str(output_path).replace('.docx', '.md'),
                                    ReportFormat.MARKDOWN, title, metadata)

        else:
            raise ValueError(f"Unsupported format: {format}")

    async def export_comprehensive_report(
        self,
        reports: Dict[str, ParsedResponse],
        output_path: str,
        format: ReportFormat = ReportFormat.MARKDOWN,
        project_name: str = "Solar PPA Project",
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Export comprehensive report to file

        Args:
            reports: Dictionary of section reports
            output_path: Output file path
            format: Output format
            project_name: Project name
            metadata: Additional metadata
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if format == ReportFormat.MARKDOWN:
            content = self.format_comprehensive_report_markdown(
                reports, project_name, metadata
            )
            output_path.write_text(content)
            logger.info(f"Comprehensive report exported to {output_path}")

        else:
            # For other formats, export each section separately
            logger.info("Exporting sections individually")
            for section_name, report in reports.items():
                if report is None:
                    continue
                section_path = output_path.parent / f"{output_path.stem}_{section_name}{output_path.suffix}"
                await self.export_report(
                    report,
                    str(section_path),
                    format,
                    section_name.replace("_", " ").title(),
                    metadata
                )


# Synchronous wrapper
class ReportGeneratorSync:
    """Synchronous wrapper for ReportGenerator"""

    def __init__(self, **kwargs):
        self.generator = ReportGenerator(**kwargs)
        self._loop = asyncio.get_event_loop()

    def generate_executive_summary(self, *args, **kwargs) -> ParsedResponse:
        """Synchronous method"""
        return self._loop.run_until_complete(
            self.generator.generate_executive_summary(*args, **kwargs)
        )

    def generate_comprehensive_report(self, *args, **kwargs) -> Dict[str, ParsedResponse]:
        """Synchronous method"""
        return self._loop.run_until_complete(
            self.generator.generate_comprehensive_report(*args, **kwargs)
        )

    def export_report(self, *args, **kwargs):
        """Synchronous method"""
        return self._loop.run_until_complete(
            self.generator.export_report(*args, **kwargs)
        )
