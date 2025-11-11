"""
Prompt Templates for GenSpark AI

Structured prompts for various AI tasks including report generation,
analysis, recommendations, and natural language interactions.
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class PromptType(Enum):
    """Types of prompts available"""
    EXECUTIVE_SUMMARY = "executive_summary"
    TECHNICAL_FEASIBILITY = "technical_feasibility"
    FINANCIAL_ANALYSIS = "financial_analysis"
    RISK_ASSESSMENT = "risk_assessment"
    COMPONENT_SELECTION = "component_selection"
    OPTIMIZATION_RECOMMENDATIONS = "optimization_recommendations"
    SENSITIVITY_ANALYSIS = "sensitivity_analysis"
    INVESTMENT_PITCH = "investment_pitch"
    QUESTION_ANSWER = "question_answer"
    DATA_INTERPRETATION = "data_interpretation"


@dataclass
class PromptTemplate:
    """Template for AI prompts"""
    name: str
    system_prompt: str
    user_prompt_template: str
    temperature: float = 0.7
    max_tokens: int = 2048
    description: str = ""

    def format(self, **kwargs) -> str:
        """Format user prompt with provided variables"""
        return self.user_prompt_template.format(**kwargs)


class PromptTemplateManager:
    """Manages and provides access to various prompt templates"""

    def __init__(self):
        self.templates: Dict[PromptType, PromptTemplate] = self._initialize_templates()

    def _initialize_templates(self) -> Dict[PromptType, PromptTemplate]:
        """Initialize all prompt templates"""
        return {
            PromptType.EXECUTIVE_SUMMARY: PromptTemplate(
                name="Executive Summary",
                description="Generate executive summary for solar PPA project",
                system_prompt="""You are a senior financial analyst specializing in renewable energy projects.
Your task is to create concise, insightful executive summaries that highlight key findings,
financial metrics, risks, and opportunities. Focus on strategic decision-making insights.""",
                user_prompt_template="""Create an executive summary for the following solar PPA project:

Project Details:
{project_details}

Financial Metrics:
{financial_metrics}

Risk Assessment:
{risk_assessment}

Please provide:
1. Project Overview (2-3 sentences)
2. Key Financial Highlights
3. Major Risks and Mitigation Strategies
4. Strategic Recommendations
5. Investment Decision Guidance

Format the summary in a professional, board-ready style.""",
                temperature=0.7,
                max_tokens=1500
            ),

            PromptType.TECHNICAL_FEASIBILITY: PromptTemplate(
                name="Technical Feasibility Report",
                description="Analyze technical feasibility of solar installation",
                system_prompt="""You are a solar energy systems engineer with expertise in PV systems,
site assessment, and technical due diligence. Provide detailed technical analysis with
focus on system performance, reliability, and optimization opportunities.""",
                user_prompt_template="""Analyze the technical feasibility of this solar PPA project:

Site Information:
{site_info}

System Design:
{system_design}

Component Specifications:
{components}

Environmental Data:
{environmental_data}

Provide a comprehensive technical feasibility report covering:
1. Site Suitability Assessment
2. System Design Evaluation
3. Performance Projections
4. Technical Risks and Challenges
5. Optimization Opportunities
6. Compliance and Standards
7. Technical Recommendations

Include quantitative assessments where applicable.""",
                temperature=0.6,
                max_tokens=2500
            ),

            PromptType.FINANCIAL_ANALYSIS: PromptTemplate(
                name="Financial Analysis Report",
                description="Comprehensive financial analysis and projections",
                system_prompt="""You are a renewable energy financial analyst with expertise in project finance,
cash flow modeling, and investment analysis. Provide detailed financial insights with
clear explanations of metrics and their implications.""",
                user_prompt_template="""Perform a comprehensive financial analysis for this solar PPA project:

Project Economics:
{project_economics}

Cash Flow Projections:
{cash_flows}

Financial Metrics:
- NPV: {npv}
- IRR: {irr}
- Payback Period: {payback}
- LCOE: {lcoe}

Financing Structure:
{financing}

Create a detailed financial analysis report including:
1. Revenue Model Analysis
2. Cost Structure Breakdown
3. Profitability Assessment
4. Investment Returns Analysis
5. Sensitivity to Key Variables
6. Financing Structure Evaluation
7. Financial Risks and Opportunities
8. Investment Recommendations

Explain complex financial concepts clearly for diverse stakeholders.""",
                temperature=0.6,
                max_tokens=2500
            ),

            PromptType.RISK_ASSESSMENT: PromptTemplate(
                name="Risk Assessment Report",
                description="Identify and analyze project risks",
                system_prompt="""You are a risk management specialist for renewable energy projects.
Identify, quantify, and prioritize risks while providing practical mitigation strategies.
Consider technical, financial, regulatory, and market risks.""",
                user_prompt_template="""Conduct a comprehensive risk assessment for this solar PPA project:

Project Context:
{project_context}

Identified Risks:
{risks}

Risk Metrics:
{risk_metrics}

Market Conditions:
{market_conditions}

Provide a detailed risk assessment report:
1. Risk Identification and Categorization
2. Risk Quantification (probability and impact)
3. Risk Prioritization Matrix
4. Mitigation Strategies for Top Risks
5. Residual Risk Assessment
6. Risk Monitoring Recommendations
7. Contingency Planning
8. Risk-Adjusted Return Analysis

Focus on actionable insights and practical mitigation approaches.""",
                temperature=0.7,
                max_tokens=2000
            ),

            PromptType.COMPONENT_SELECTION: PromptTemplate(
                name="Component Selection Rationale",
                description="Explain component selection decisions",
                system_prompt="""You are a solar systems engineer specializing in component selection
and system optimization. Explain technical decisions clearly with supporting data
and trade-off analysis.""",
                user_prompt_template="""Provide rationale for component selection in this solar PPA project:

Selected Components:
{components}

Selection Criteria:
{criteria}

Alternatives Considered:
{alternatives}

Performance Comparison:
{performance_data}

Create a component selection rationale document:
1. Selection Methodology
2. Evaluation Criteria and Weights
3. Component-by-Component Analysis
   - Solar Panels: {panel_details}
   - Inverters: {inverter_details}
   - Mounting Systems: {mounting_details}
   - Other Components: {other_components}
4. Trade-off Analysis
5. Cost-Benefit Comparison
6. Performance Projections
7. Reliability and Warranty Considerations
8. Final Recommendations

Support recommendations with quantitative data.""",
                temperature=0.6,
                max_tokens=2000
            ),

            PromptType.OPTIMIZATION_RECOMMENDATIONS: PromptTemplate(
                name="Optimization Recommendations",
                description="Suggest project optimizations",
                system_prompt="""You are a solar project optimization consultant with expertise in
maximizing project value through technical, financial, and operational improvements.
Provide specific, actionable recommendations with expected impacts.""",
                user_prompt_template="""Analyze this solar PPA project and provide optimization recommendations:

Current Configuration:
{current_config}

Performance Metrics:
{performance_metrics}

Financial Results:
{financial_results}

Constraints:
{constraints}

Optimization Opportunities:
{opportunities}

Provide comprehensive optimization recommendations:
1. System Design Optimizations
2. Component Upgrade Opportunities
3. Operational Efficiency Improvements
4. Financial Structure Enhancements
5. Risk Mitigation Optimizations
6. Cost Reduction Strategies
7. Revenue Enhancement Opportunities
8. Implementation Roadmap

For each recommendation, provide:
- Specific action items
- Expected benefits (quantified where possible)
- Implementation complexity
- Required investment
- ROI timeline""",
                temperature=0.7,
                max_tokens=2500
            ),

            PromptType.SENSITIVITY_ANALYSIS: PromptTemplate(
                name="Sensitivity Analysis Interpretation",
                description="Interpret sensitivity analysis results",
                system_prompt="""You are a financial analyst specializing in scenario analysis and risk modeling.
Interpret sensitivity analysis results to provide actionable insights about project
resilience and key value drivers.""",
                user_prompt_template="""Interpret the sensitivity analysis results for this solar PPA project:

Baseline Scenario:
{baseline}

Sensitivity Results:
{sensitivity_results}

Key Variables Tested:
{variables}

Scenario Analysis:
{scenarios}

Provide a comprehensive interpretation:
1. Key Value Drivers
2. Project Sensitivity Assessment
3. Downside Risk Analysis
4. Upside Potential
5. Break-even Analysis
6. Scenario Comparisons
7. Risk Mitigation Priorities
8. Strategic Insights

Highlight which variables have the most impact and what this means for decision-making.""",
                temperature=0.7,
                max_tokens=2000
            ),

            PromptType.INVESTMENT_PITCH: PromptTemplate(
                name="Investment Pitch",
                description="Create investor presentation content",
                system_prompt="""You are an investment banker specializing in renewable energy deals.
Create compelling, data-driven investment narratives that address investor concerns
and highlight value propositions.""",
                user_prompt_template="""Create an investment pitch for this solar PPA project:

Investment Opportunity:
{opportunity}

Financial Highlights:
{financials}

Market Context:
{market}

Competitive Advantages:
{advantages}

Management Team:
{team}

Create a compelling investment pitch deck content:
1. Investment Thesis (The Opportunity)
2. Market Opportunity and Trends
3. Project Overview and Highlights
4. Technology and Competitive Advantages
5. Financial Projections and Returns
6. Risk Analysis and Mitigation
7. Use of Proceeds
8. Investment Terms
9. Exit Strategy
10. Call to Action

Make it compelling while being factual and addressing likely investor questions.""",
                temperature=0.8,
                max_tokens=2500
            ),

            PromptType.QUESTION_ANSWER: PromptTemplate(
                name="Question Answering",
                description="Answer questions about the project",
                system_prompt="""You are an AI assistant with deep expertise in solar PPA projects,
financial modeling, and renewable energy. Answer questions accurately, cite specific
data when available, and explain complex concepts clearly.""",
                user_prompt_template="""Answer the following question about the solar PPA project:

Question: {question}

Project Context:
{context}

Relevant Data:
{data}

Provide a comprehensive, accurate answer that:
1. Directly addresses the question
2. Cites specific data and metrics
3. Explains reasoning and assumptions
4. Provides additional context if helpful
5. Suggests follow-up questions if relevant

Be concise but thorough.""",
                temperature=0.7,
                max_tokens=1500
            ),

            PromptType.DATA_INTERPRETATION: PromptTemplate(
                name="Data Interpretation",
                description="Interpret complex data and metrics",
                system_prompt="""You are a data analyst specializing in renewable energy projects.
Interpret data to extract meaningful insights, identify trends, and explain
what the numbers really mean for project stakeholders.""",
                user_prompt_template="""Interpret the following data for this solar PPA project:

Data to Interpret:
{data}

Context:
{context}

Comparison Benchmarks:
{benchmarks}

Provide a clear interpretation:
1. Key Findings
2. Trend Analysis
3. Comparison to Benchmarks
4. Outliers and Anomalies
5. Implications for Project
6. Actionable Insights
7. Recommended Actions

Explain complex data in terms non-technical stakeholders can understand.""",
                temperature=0.6,
                max_tokens=1500
            ),
        }

    def get_template(self, prompt_type: PromptType) -> PromptTemplate:
        """Get a specific prompt template"""
        return self.templates[prompt_type]

    def get_all_templates(self) -> Dict[PromptType, PromptTemplate]:
        """Get all available templates"""
        return self.templates

    def list_templates(self) -> Dict[str, str]:
        """List all templates with descriptions"""
        return {
            pt.value: template.description
            for pt, template in self.templates.items()
        }

    def create_custom_template(
        self,
        name: str,
        system_prompt: str,
        user_prompt_template: str,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        description: str = ""
    ) -> PromptTemplate:
        """Create a custom prompt template"""
        return PromptTemplate(
            name=name,
            system_prompt=system_prompt,
            user_prompt_template=user_prompt_template,
            temperature=temperature,
            max_tokens=max_tokens,
            description=description
        )


# Convenience functions
def get_template_manager() -> PromptTemplateManager:
    """Get singleton instance of template manager"""
    if not hasattr(get_template_manager, "_instance"):
        get_template_manager._instance = PromptTemplateManager()
    return get_template_manager._instance


def get_template(prompt_type: PromptType) -> PromptTemplate:
    """Get a specific prompt template"""
    return get_template_manager().get_template(prompt_type)
