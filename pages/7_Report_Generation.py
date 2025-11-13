"""
Report Generation Module
Generate comprehensive PDF reports and export data
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from utils import report_generator
import base64

st.set_page_config(page_title="Report Generation", page_icon="📄", layout="wide")

# Initialize session state if not already done
if 'project_data' not in st.session_state:
    st.session_state.project_data = {}
if 'site_survey' not in st.session_state:
    st.session_state.site_survey = {}
if 'shadow_analysis' not in st.session_state:
    st.session_state.shadow_analysis = {'obstacles': []}
if 'weather_data' not in st.session_state:
    st.session_state.weather_data = {}
if 'solar_potential' not in st.session_state:
    st.session_state.solar_potential = {}
if 'financial_model' not in st.session_state:
    st.session_state.financial_model = {}
if 'risk_assessment' not in st.session_state:
    st.session_state.risk_assessment = {}

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #FF6B35 0%, #FF8C61 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>📄 Report Generation</h1>
    <p>Generate comprehensive reports and export project data</p>
</div>
""", unsafe_allow_html=True)

# Check prerequisites
required_modules = {
    'Site Survey': st.session_state.site_survey.get('completed', False),
    'Shadow Analysis': st.session_state.shadow_analysis.get('completed', False),
    'Weather Integration': st.session_state.weather_data.get('completed', False),
    'Solar Potential': st.session_state.solar_potential.get('completed', False),
    'Financial Modeling': st.session_state.financial_model.get('completed', False),
    'Risk Assessment': st.session_state.risk_assessment.get('completed', False)
}

incomplete_modules = [name for name, completed in required_modules.items() if not completed]

if incomplete_modules:
    st.warning(f"⚠️ Please complete the following modules before generating reports: {', '.join(incomplete_modules)}")
    st.info("Complete all analysis modules to generate comprehensive reports")
else:
    st.success("✅ All modules completed! Ready to generate reports.")

st.markdown("---")

# Report Options
st.markdown("## 📊 Report Options")

col1, col2 = st.columns(2)

with col1:
    report_type = st.selectbox(
        "Report Type",
        ["Executive Summary", "Full Technical Report", "Financial Analysis", "Risk Assessment", "Complete Report"],
        index=4
    )

    include_charts = st.checkbox("Include Visualizations", value=True)

with col2:
    report_format = st.selectbox(
        "Format",
        ["HTML", "PDF (requires wkhtmltopdf)", "Both"],
        index=0,
        help="HTML format is always available. PDF requires additional dependencies."
    )

    include_recommendations = st.checkbox("Include Recommendations", value=True)

st.markdown("---")

# Generate Report
st.markdown("## 📝 Generate Report")

if not incomplete_modules:
    if st.button("📄 Generate Report", type="primary"):
        with st.spinner("Generating report..."):
            # Collect project data
            project_data = {
                'name': st.session_state.project_data.get('name', 'Solar PPA Project'),
                'location': st.session_state.project_data.get('location', 'N/A'),
                'capacity_kw': st.session_state.solar_potential.get('system_capacity', 0)
            }

            # Collect technical data
            production_data = st.session_state.solar_potential.get('production', {})
            technical_data = {
                'annual_production_kwh': production_data.get('annual_kwh', 0),
                'num_panels': st.session_state.solar_potential.get('sizing', {}).get('num_panels', 0),
                'panel_tilt': st.session_state.shadow_analysis.get('proposed_tilt', 0),
                'panel_azimuth': st.session_state.shadow_analysis.get('proposed_azimuth', 0),
                'capacity_factor': production_data.get('capacity_factor', 0),
                'co2_offset_tons': st.session_state.solar_potential.get('co2_offset_annual', 0)
            }

            # Collect financial data
            financials = st.session_state.financial_model.get('financials', {})
            financial_data = {
                'total_investment': st.session_state.financial_model.get('inputs', {}).get('total_cost', 0),
                'npv': financials.get('npv', 0),
                'irr': financials.get('irr', 0),
                'payback_period': financials.get('payback_period_years', 0),
                'total_savings': financials.get('total_savings', 0),
                'lcoe': financials.get('lcoe', 0)
            }

            # Collect risk data
            risk_data = st.session_state.risk_assessment.get('overall', {})

            # Collect recommendations
            recommendations = []
            insights = []

            if include_recommendations:
                if risk_data:
                    recommendations.extend(risk_data.get('all_recommendations', [])[:10])

            # Generate HTML report
            html_content = report_generator.generate_full_report_html(
                project_data,
                technical_data,
                financial_data,
                risk_data,
                recommendations,
                insights
            )

            st.session_state['report_html'] = html_content
            st.session_state['report_generated'] = True

        st.success("✅ Report generated successfully!")

    # Display and download options
    if st.session_state.get('report_generated'):
        st.markdown("### 📥 Download Report")

        col1, col2 = st.columns(2)

        with col1:
            # HTML download
            html_content = st.session_state.get('report_html', '')

            st.download_button(
                label="📥 Download HTML Report",
                data=html_content,
                file_name=f"solar_ppa_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                mime="text/html",
                use_container_width=True
            )

        with col2:
            st.info("💡 HTML report can be opened in any browser and printed to PDF")

        # Preview
        with st.expander("👁️ Preview Report", expanded=False):
            st.components.v1.html(html_content, height=600, scrolling=True)

st.markdown("---")

# Data Export
st.markdown("## 📊 Data Export")

st.markdown("Export project data in various formats for further analysis")

export_options = st.multiselect(
    "Select Data to Export",
    ["Financial Annual Details", "Monthly Production", "Risk Assessment", "Project Summary"],
    default=["Financial Annual Details"]
)

if st.button("📥 Export Data", type="secondary"):
    exports = {}

    if "Financial Annual Details" in export_options and st.session_state.financial_model.get('financials'):
        csv_data = report_generator.create_csv_export(
            st.session_state.financial_model['financials'],
            'financial'
        )
        exports['financial_details.csv'] = csv_data

    if "Monthly Production" in export_options and st.session_state.solar_potential.get('production'):
        csv_data = report_generator.create_csv_export(
            st.session_state.solar_potential['production'],
            'monthly_production'
        )
        exports['monthly_production.csv'] = csv_data

    if "Risk Assessment" in export_options and st.session_state.risk_assessment.get('overall'):
        csv_data = report_generator.create_csv_export(
            st.session_state.risk_assessment['overall'],
            'risk'
        )
        exports['risk_assessment.csv'] = csv_data

    if "Project Summary" in export_options:
        # Create project summary CSV
        summary_data = {
            'Parameter': [
                'Project Name',
                'Location',
                'System Capacity (kW)',
                'Annual Production (kWh)',
                'Total Investment',
                'NPV',
                'IRR (%)',
                'Payback Period (years)',
                'Risk Rating'
            ],
            'Value': [
                st.session_state.project_data.get('name', 'N/A'),
                st.session_state.project_data.get('location', 'N/A'),
                st.session_state.solar_potential.get('system_capacity', 0),
                st.session_state.solar_potential.get('production', {}).get('annual_kwh', 0),
                st.session_state.financial_model.get('inputs', {}).get('total_cost', 0),
                st.session_state.financial_model.get('financials', {}).get('npv', 0),
                st.session_state.financial_model.get('financials', {}).get('irr', 0),
                st.session_state.financial_model.get('financials', {}).get('payback_period_years', 0),
                st.session_state.risk_assessment.get('overall', {}).get('risk_rating', 'N/A')
            ]
        }

        summary_df = pd.DataFrame(summary_data)
        exports['project_summary.csv'] = summary_df.to_csv(index=False)

    st.session_state['exports'] = exports
    st.success(f"✅ {len(exports)} file(s) ready for download!")

# Download exported files
if st.session_state.get('exports'):
    st.markdown("### 📥 Download Exported Files")

    for filename, data in st.session_state['exports'].items():
        st.download_button(
            label=f"📥 Download {filename}",
            data=data,
            file_name=filename,
            mime="text/csv"
        )

st.markdown("---")

# Report Summary
st.markdown("## 📋 Project Summary")

if not incomplete_modules:
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### Project Details")
        st.markdown(f"""
        - **Name:** {st.session_state.project_data.get('name', 'N/A')}
        - **Location:** {st.session_state.project_data.get('location', 'N/A')}
        - **Capacity:** {st.session_state.solar_potential.get('system_capacity', 0):.1f} kW
        - **Panels:** {st.session_state.solar_potential.get('sizing', {}).get('num_panels', 0):,}
        """)

    with col2:
        st.markdown("### Financial Performance")
        financials = st.session_state.financial_model.get('financials', {})
        st.markdown(f"""
        - **NPV:** ${financials.get('npv', 0):,.0f}
        - **IRR:** {financials.get('irr', 0):.2f}%
        - **Payback:** {financials.get('payback_period_years', 0):.1f} years
        - **LCOE:** ${financials.get('lcoe', 0):.4f}/kWh
        """)

    with col3:
        st.markdown("### Risk Profile")
        risk_data = st.session_state.risk_assessment.get('overall', {})
        st.markdown(f"""
        - **Rating:** {risk_data.get('risk_rating', 'N/A')}
        - **Level:** {risk_data.get('overall_risk_level', 'N/A')}
        - **Score:** {risk_data.get('overall_risk_score', 0):.3f}
        - **Status:** {"✅ Approved" if risk_data.get('risk_rating', 'F') in ['A', 'B', 'C'] else "⚠️ Review Required"}
        """)

    st.markdown("---")

    # Key takeaways
    st.markdown("### 🎯 Key Takeaways")

    production = st.session_state.solar_potential.get('production', {})
    savings = st.session_state.financial_model.get('savings', {})

    st.success(f"""
    ✅ **Project Highlights:**

    - System will produce **{production.get('annual_kwh', 0):,.0f} kWh** annually
    - Offset **{(production.get('annual_kwh', 0) / st.session_state.site_survey.get('annual_consumption', 1)) * 100:.1f}%** of energy consumption
    - Save **${savings.get('total_savings', 0):,.0f}** over {st.session_state.financial_model.get('inputs', {}).get('contract_term', 25)} years
    - Avoid **{st.session_state.solar_potential.get('co2_offset_annual', 0) * 25:.0f} metric tons** of CO₂ emissions
    - Risk rating: **{risk_data.get('risk_rating', 'N/A')}** ({risk_data.get('overall_risk_level', 'N/A')} Risk)
    """)
else:
    st.info("Complete all analysis modules to view project summary")

st.markdown("---")

st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p>Reports generated on {}</p>
    <p>All data should be verified by qualified professionals before making investment decisions</p>
</div>
""".format(datetime.now().strftime('%B %d, %Y at %I:%M %p')), unsafe_allow_html=True)
