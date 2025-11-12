"""
PDF report generation utilities
"""
from datetime import datetime
from typing import Dict, List
import io
from utils.config import REPORT_COLORS


def generate_project_summary_html(project_data: Dict) -> str:
    """
    Generate HTML for project summary section

    Args:
        project_data: Dictionary with project information

    Returns:
        HTML string
    """
    html = f"""
    <div class="section">
        <h2>Project Summary</h2>
        <table class="summary-table">
            <tr>
                <td class="label">Project Name:</td>
                <td class="value">{project_data.get('name', 'N/A')}</td>
            </tr>
            <tr>
                <td class="label">Location:</td>
                <td class="value">{project_data.get('location', 'N/A')}</td>
            </tr>
            <tr>
                <td class="label">System Capacity:</td>
                <td class="value">{project_data.get('capacity_kw', 0):.2f} kW</td>
            </tr>
            <tr>
                <td class="label">Report Date:</td>
                <td class="value">{datetime.now().strftime('%B %d, %Y')}</td>
            </tr>
        </table>
    </div>
    """
    return html


def generate_financial_summary_html(financial_data: Dict) -> str:
    """
    Generate HTML for financial summary section
    """
    html = f"""
    <div class="section">
        <h2>Financial Summary</h2>
        <table class="summary-table">
            <tr>
                <td class="label">Total Investment:</td>
                <td class="value">${financial_data.get('total_investment', 0):,.2f}</td>
            </tr>
            <tr>
                <td class="label">NPV:</td>
                <td class="value">${financial_data.get('npv', 0):,.2f}</td>
            </tr>
            <tr>
                <td class="label">IRR:</td>
                <td class="value">{financial_data.get('irr', 0):.2f}%</td>
            </tr>
            <tr>
                <td class="label">Payback Period:</td>
                <td class="value">{financial_data.get('payback_period', 0):.1f} years</td>
            </tr>
            <tr>
                <td class="label">25-Year Total Savings:</td>
                <td class="value">${financial_data.get('total_savings', 0):,.2f}</td>
            </tr>
            <tr>
                <td class="label">LCOE:</td>
                <td class="value">${financial_data.get('lcoe', 0):.4f}/kWh</td>
            </tr>
        </table>
    </div>
    """
    return html


def generate_technical_summary_html(technical_data: Dict) -> str:
    """
    Generate HTML for technical summary section
    """
    html = f"""
    <div class="section">
        <h2>Technical Summary</h2>
        <table class="summary-table">
            <tr>
                <td class="label">Annual Energy Production:</td>
                <td class="value">{technical_data.get('annual_production_kwh', 0):,.0f} kWh</td>
            </tr>
            <tr>
                <td class="label">Number of Panels:</td>
                <td class="value">{technical_data.get('num_panels', 0)}</td>
            </tr>
            <tr>
                <td class="label">Panel Tilt:</td>
                <td class="value">{technical_data.get('panel_tilt', 0):.1f}°</td>
            </tr>
            <tr>
                <td class="label">Panel Azimuth:</td>
                <td class="value">{technical_data.get('panel_azimuth', 0):.1f}°</td>
            </tr>
            <tr>
                <td class="label">Capacity Factor:</td>
                <td class="value">{technical_data.get('capacity_factor', 0):.2f}%</td>
            </tr>
            <tr>
                <td class="label">Estimated CO₂ Offset:</td>
                <td class="value">{technical_data.get('co2_offset_tons', 0):,.1f} tons/year</td>
            </tr>
        </table>
    </div>
    """
    return html


def generate_risk_summary_html(risk_data: Dict) -> str:
    """
    Generate HTML for risk summary section
    """
    risk_score = risk_data.get('overall_risk_score', 0)
    risk_level = risk_data.get('overall_risk_level', 'Unknown')
    risk_rating = risk_data.get('risk_rating', 'N/A')

    # Color coding based on risk level
    if risk_score < 0.2:
        risk_color = REPORT_COLORS['success']
    elif risk_score < 0.4:
        risk_color = REPORT_COLORS['info']
    elif risk_score < 0.6:
        risk_color = REPORT_COLORS['warning']
    else:
        risk_color = REPORT_COLORS['danger']

    html = f"""
    <div class="section">
        <h2>Risk Assessment</h2>
        <div class="risk-header" style="background-color: {risk_color}; color: white; padding: 15px; border-radius: 5px;">
            <h3 style="margin: 0;">Overall Risk Level: {risk_level}</h3>
            <p style="margin: 5px 0 0 0;">Risk Rating: {risk_rating} | Risk Score: {risk_score:.2f}</p>
        </div>
        <h3>Risk Breakdown</h3>
        <table class="summary-table">
            <tr>
                <td class="label">Technical Risk:</td>
                <td class="value">{risk_data.get('risk_breakdown', {}).get('technical', 0):.3f}</td>
            </tr>
            <tr>
                <td class="label">Financial Risk:</td>
                <td class="value">{risk_data.get('risk_breakdown', {}).get('financial', 0):.3f}</td>
            </tr>
            <tr>
                <td class="label">Regulatory Risk:</td>
                <td class="value">{risk_data.get('risk_breakdown', {}).get('regulatory', 0):.3f}</td>
            </tr>
            <tr>
                <td class="label">Environmental Risk:</td>
                <td class="value">{risk_data.get('risk_breakdown', {}).get('environmental', 0):.3f}</td>
            </tr>
            <tr>
                <td class="label">Operational Risk:</td>
                <td class="value">{risk_data.get('risk_breakdown', {}).get('operational', 0):.3f}</td>
            </tr>
        </table>
    </div>
    """
    return html


def generate_recommendations_html(recommendations: List[str], insights: List[str] = None) -> str:
    """
    Generate HTML for recommendations and insights
    """
    html = """
    <div class="section">
        <h2>Recommendations & Insights</h2>
    """

    if recommendations:
        html += "<h3>Key Recommendations</h3><ul class='recommendations'>"
        for rec in recommendations[:10]:  # Limit to top 10
            html += f"<li>{rec}</li>"
        html += "</ul>"

    if insights:
        html += "<h3>AI-Powered Insights</h3><ul class='insights'>"
        for insight in insights[:8]:  # Limit to top 8
            html += f"<li>{insight}</li>"
        html += "</ul>"

    html += "</div>"
    return html


def generate_full_report_html(
    project_data: Dict,
    technical_data: Dict,
    financial_data: Dict,
    risk_data: Dict,
    recommendations: List[str] = None,
    insights: List[str] = None
) -> str:
    """
    Generate complete HTML report

    Returns:
        Complete HTML document as string
    """
    if recommendations is None:
        recommendations = []
    if insights is None:
        insights = []

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Solar PPA Financial Analysis Report</title>
        <style>
            @page {{
                size: A4;
                margin: 1.5cm;
            }}
            body {{
                font-family: 'Helvetica', 'Arial', sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
            }}
            .header {{
                text-align: center;
                border-bottom: 3px solid {REPORT_COLORS['primary']};
                padding-bottom: 20px;
                margin-bottom: 30px;
            }}
            .header h1 {{
                color: {REPORT_COLORS['primary']};
                margin: 0;
                font-size: 32px;
            }}
            .header p {{
                color: {REPORT_COLORS['secondary']};
                margin: 10px 0 0 0;
                font-size: 14px;
            }}
            .section {{
                margin-bottom: 30px;
                page-break-inside: avoid;
            }}
            .section h2 {{
                color: {REPORT_COLORS['secondary']};
                border-bottom: 2px solid {REPORT_COLORS['primary']};
                padding-bottom: 10px;
                margin-bottom: 15px;
            }}
            .section h3 {{
                color: {REPORT_COLORS['secondary']};
                margin-top: 20px;
            }}
            .summary-table {{
                width: 100%;
                border-collapse: collapse;
                margin: 15px 0;
            }}
            .summary-table td {{
                padding: 10px;
                border-bottom: 1px solid #ddd;
            }}
            .summary-table .label {{
                font-weight: bold;
                width: 40%;
                color: {REPORT_COLORS['secondary']};
            }}
            .summary-table .value {{
                width: 60%;
            }}
            .recommendations, .insights {{
                list-style-type: none;
                padding-left: 0;
            }}
            .recommendations li, .insights li {{
                padding: 10px;
                margin: 8px 0;
                background-color: #f8f9fa;
                border-left: 4px solid {REPORT_COLORS['primary']};
                border-radius: 3px;
            }}
            .insights li {{
                border-left-color: {REPORT_COLORS['info']};
            }}
            .footer {{
                margin-top: 40px;
                padding-top: 20px;
                border-top: 2px solid #ddd;
                text-align: center;
                font-size: 12px;
                color: #666;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Solar PPA Financial Analysis Report</h1>
            <p>Comprehensive Analysis & Risk Assessment</p>
            <p>Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
        </div>

        {generate_project_summary_html(project_data)}
        {generate_technical_summary_html(technical_data)}
        {generate_financial_summary_html(financial_data)}
        {generate_risk_summary_html(risk_data)}
        {generate_recommendations_html(recommendations, insights)}

        <div class="footer">
            <p>This report was generated by the Solar PPA Financial Platform</p>
            <p>All calculations are estimates and should be verified by qualified professionals</p>
        </div>
    </body>
    </html>
    """
    return html


def create_csv_export(data: Dict, data_type: str) -> str:
    """
    Create CSV export for various data types

    Args:
        data: Data dictionary
        data_type: Type of data ('financial', 'technical', 'risk')

    Returns:
        CSV string
    """
    import csv
    import io

    output = io.StringIO()
    writer = csv.writer(output)

    if data_type == 'financial' and 'annual_details' in data:
        # Financial annual details
        writer.writerow(['Year', 'Production (kWh)', 'PPA Rate ($/kWh)', 'Revenue ($)', 'O&M Cost ($)', 'Net Cash Flow ($)'])
        for detail in data['annual_details']:
            writer.writerow([
                detail['year'],
                f"{detail['production_kwh']:.0f}",
                f"{detail['ppa_rate']:.4f}",
                f"{detail['revenue']:.2f}",
                f"{detail['om_cost']:.2f}",
                f"{detail['net_cash_flow']:.2f}"
            ])

    elif data_type == 'monthly_production' and 'monthly_kwh' in data:
        # Monthly production
        writer.writerow(['Month', 'Production (kWh)'])
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        for month, production in data['monthly_kwh'].items():
            writer.writerow([month_names[month - 1], f"{production:.0f}"])

    elif data_type == 'risk':
        # Risk assessment
        writer.writerow(['Risk Category', 'Score', 'Level'])
        if 'risk_breakdown' in data:
            for category, score in data['risk_breakdown'].items():
                writer.writerow([category.capitalize(), f"{score:.3f}", 'TBD'])

    return output.getvalue()
