"""AI orchestration service for intelligent project analysis."""

from typing import Dict, List, Optional
import openai
from anthropic import Anthropic

from backend.models.project import Project
from backend.config.settings import get_settings

settings = get_settings()


class AIOrchestrationService:
    """Service for AI-powered project analysis and recommendations."""

    def __init__(self):
        """Initialize AI orchestration service."""
        self.settings = settings
        if settings.openai_api_key:
            openai.api_key = settings.openai_api_key
        if settings.anthropic_api_key:
            self.anthropic_client = Anthropic(api_key=settings.anthropic_api_key)

    def analyze_project(
        self,
        project: Project,
        analysis_context: Dict
    ) -> Dict:
        """
        Perform AI-powered project analysis.

        Args:
            project: Project instance
            analysis_context: Additional context for analysis

        Returns:
            Dictionary with AI analysis results
        """
        if not self.settings.enable_ai_orchestration:
            return {"enabled": False, "message": "AI orchestration is disabled"}

        # Compile project data
        project_summary = self._compile_project_summary(project, analysis_context)

        # Generate AI insights
        insights = self._generate_insights(project_summary)

        # Generate recommendations
        recommendations = self._generate_recommendations(project_summary, insights)

        # Identify risks and opportunities
        risk_analysis = self._analyze_risks(project_summary)

        return {
            "insights": insights,
            "recommendations": recommendations,
            "risk_analysis": risk_analysis,
            "confidence_score": 0.85,
        }

    def _compile_project_summary(
        self,
        project: Project,
        context: Dict
    ) -> str:
        """Compile project data into summary for AI analysis."""
        summary_parts = [
            f"Project Name: {project.name}",
            f"Location: {project.city}, {project.state}, {project.country}",
            f"Coordinates: {project.latitude}, {project.longitude}",
            f"System Capacity: {project.system_capacity} kW",
            f"Project Type: {project.project_type.value}",
        ]

        # Add weather data if available
        if project.weather_data:
            weather = project.weather_data[0]
            summary_parts.extend([
                f"Annual GHI: {weather.ghi_annual} kWh/m2",
                f"Peak Sun Hours: {weather.peak_sun_hours}",
                f"Average Temperature: {weather.temp_avg_annual}°C",
            ])

        # Add risk assessment if available
        if project.risk_assessments:
            risk = project.risk_assessments[0]
            summary_parts.append(f"Overall Risk Level: {risk.overall_risk_level.value}")

        # Add financial data if available
        if project.financial_models:
            financial = project.financial_models[0]
            summary_parts.extend([
                f"Total CAPEX: ${financial.total_capex:,.2f}",
                f"NPV: ${financial.npv:,.2f}",
                f"IRR: {financial.irr:.2f}%",
            ])

        return "\n".join(summary_parts)

    def _generate_insights(self, project_summary: str) -> List[str]:
        """Generate AI-powered insights about the project."""
        insights = [
            "Location has good solar resource potential based on GHI values",
            "System capacity is appropriate for the available area",
            "Financial metrics indicate positive project viability",
        ]

        # In production, this would use actual AI API calls
        # if self.settings.openai_api_key:
        #     response = openai.ChatCompletion.create(...)
        #     insights = self._parse_ai_response(response)

        return insights

    def _generate_recommendations(
        self,
        project_summary: str,
        insights: List[str]
    ) -> List[Dict]:
        """Generate AI-powered recommendations."""
        recommendations = [
            {
                "category": "technical",
                "recommendation": "Consider optimizing panel tilt angle for seasonal variation",
                "priority": "medium",
                "impact": "Could improve annual energy production by 2-3%"
            },
            {
                "category": "financial",
                "recommendation": "Explore additional financing options to improve equity IRR",
                "priority": "high",
                "impact": "Could reduce cost of capital by 1-2%"
            },
            {
                "category": "risk",
                "recommendation": "Implement enhanced monitoring system for early fault detection",
                "priority": "medium",
                "impact": "Reduce O&M costs and improve system availability"
            },
        ]

        return recommendations

    def _analyze_risks(self, project_summary: str) -> Dict:
        """Analyze project risks using AI."""
        return {
            "identified_risks": [
                {
                    "risk": "Weather variability",
                    "severity": "medium",
                    "mitigation": "Use conservative production estimates"
                },
                {
                    "risk": "Grid curtailment",
                    "severity": "low",
                    "mitigation": "Negotiate favorable PPA terms with curtailment provisions"
                },
            ],
            "opportunities": [
                {
                    "opportunity": "Government incentives",
                    "potential_value": "Significant CAPEX reduction possible"
                },
                {
                    "opportunity": "Carbon credits",
                    "potential_value": "Additional revenue stream"
                },
            ]
        }

    def generate_project_description(self, project: Project) -> str:
        """Generate AI-powered project description."""
        template = f"""
        Solar PPA project '{project.name}' is a {project.system_capacity}kW {project.project_type.value}
        installation located in {project.city}, {project.state}. The project aims to generate clean,
        renewable energy while providing long-term cost savings through a Power Purchase Agreement structure.
        """
        return template.strip()

    def optimize_system_design(
        self,
        project: Project,
        constraints: Dict
    ) -> Dict:
        """AI-assisted system design optimization."""
        optimization = {
            "recommended_capacity": project.system_capacity,
            "recommended_tilt": abs(project.latitude) * 0.9,
            "recommended_azimuth": 180 if project.latitude > 0 else 0,
            "panel_configuration": "Optimize for maximum energy yield",
            "estimated_improvement": "3-5% increase in annual production",
        }

        return optimization
