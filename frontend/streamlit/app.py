"""Main Streamlit application for Solar PPA Financial Platform."""

import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, Optional
import json

# Page configuration
st.set_page_config(
    page_title="Solar PPA Financial Platform",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = "http://localhost:8000/api"

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f4788;
        margin-bottom: 1rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c5aa0;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f4788;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    """Main application function."""
    # Sidebar navigation
    st.sidebar.markdown("# ☀️ Solar PPA Platform")
    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Navigation",
        [
            "🏠 Home",
            "📊 Dashboard",
            "➕ New Project",
            "📍 Site Survey",
            "🌓 Shadow Analysis",
            "🌤️ Weather Data",
            "⚠️ Risk Assessment",
            "⚡ Solar Potential",
            "💰 Financial Model",
            "📑 Reports",
            "🤖 AI Insights"
        ]
    )

    # Load projects for selection
    if 'current_project_id' not in st.session_state:
        st.session_state.current_project_id = None

    # Route to appropriate page
    if page == "🏠 Home":
        show_home_page()
    elif page == "📊 Dashboard":
        show_dashboard()
    elif page == "➕ New Project":
        show_new_project()
    elif page == "📍 Site Survey":
        show_site_survey()
    elif page == "🌓 Shadow Analysis":
        show_shadow_analysis()
    elif page == "🌤️ Weather Data":
        show_weather_data()
    elif page == "⚠️ Risk Assessment":
        show_risk_assessment()
    elif page == "⚡ Solar Potential":
        show_solar_potential()
    elif page == "💰 Financial Model":
        show_financial_model()
    elif page == "📑 Reports":
        show_reports()
    elif page == "🤖 AI Insights":
        show_ai_insights()


def show_home_page():
    """Show home page."""
    st.markdown('<div class="main-header">☀️ Solar PPA Financial Platform</div>', unsafe_allow_html=True)

    st.markdown("""
    ### Welcome to the Professional Solar PPA Development Platform

    This comprehensive platform provides end-to-end analysis and development tools for solar PPA projects:

    **🔍 Key Features:**
    - **Site Survey & Analysis**: Comprehensive site assessment and feasibility studies
    - **Shadow Analysis**: Advanced shading loss calculations with 3D modeling
    - **Weather Integration**: Multi-source weather data and solar resource assessment
    - **Risk Assessment**: Natural calamities and project risk evaluation
    - **Solar Potential**: Detailed energy production forecasts
    - **Financial Modeling**: Complete financial analysis with NPV, IRR, LCOE
    - **Report Generation**: Professional PDF reports and documentation
    - **AI-Powered Insights**: Intelligent project optimization and recommendations

    **📈 Platform Capabilities:**
    - End-to-end project development workflow
    - Integration with multiple weather APIs
    - Advanced shadow and shading loss analysis
    - Comprehensive financial modeling with sensitivity analysis
    - Natural calamity risk assessment
    - Automated report generation
    - AI-powered project optimization

    👈 **Use the sidebar to navigate** through different modules and start your solar project development journey!
    """)

    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Projects", "0", "0")
    with col2:
        st.metric("Active Projects", "0", "0")
    with col3:
        st.metric("Total Capacity", "0 MW", "0 MW")
    with col4:
        st.metric("Avg. IRR", "N/A", "0%")


def show_dashboard():
    """Show project dashboard."""
    st.markdown('<div class="main-header">📊 Project Dashboard</div>', unsafe_allow_html=True)

    # Project selector
    projects = get_all_projects()

    if projects:
        project_options = {f"{p['name']} (ID: {p['id']})": p['id'] for p in projects}
        selected_project = st.selectbox("Select Project", list(project_options.keys()))

        if selected_project:
            project_id = project_options[selected_project]
            st.session_state.current_project_id = project_id

            # Load project details
            project = get_project(project_id)

            if project:
                # Project Overview
                st.markdown('<div class="section-header">Project Overview</div>', unsafe_allow_html=True)

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("System Capacity", f"{project.get('system_capacity', 0)} kW")
                    st.metric("Project Type", project.get('project_type', 'N/A'))
                with col2:
                    st.metric("Location", f"{project.get('city', 'Unknown')}, {project.get('state', '')}")
                    st.metric("Status", project.get('status', 'N/A'))
                with col3:
                    st.metric("Estimated Cost", f"${project.get('estimated_cost', 0):,.2f}")
                    st.metric("PPA Rate", f"${project.get('ppa_rate', 0):.3f}/kWh")

                # Analysis Status
                st.markdown('<div class="section-header">Analysis Status</div>', unsafe_allow_html=True)

                status_col1, status_col2, status_col3, status_col4 = st.columns(4)
                with status_col1:
                    st.info("🌓 Shadow Analysis\n\nNot Started")
                with status_col2:
                    st.info("🌤️ Weather Data\n\nNot Started")
                with status_col3:
                    st.info("⚠️ Risk Assessment\n\nNot Started")
                with status_col4:
                    st.info("💰 Financial Model\n\nNot Started")

    else:
        st.info("No projects found. Create a new project to get started!")


def show_new_project():
    """Show new project creation form."""
    st.markdown('<div class="main-header">➕ Create New Project</div>', unsafe_allow_html=True)

    with st.form("new_project_form"):
        st.markdown('<div class="section-header">Basic Information</div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            project_name = st.text_input("Project Name *", placeholder="My Solar Project")
            project_type = st.selectbox("Project Type *", ["rooftop", "ground_mount", "floating", "hybrid"])
            system_capacity = st.number_input("System Capacity (kW) *", min_value=1.0, value=100.0)

        with col2:
            description = st.text_area("Description", placeholder="Project description...")
            site_area = st.number_input("Site Area (m²)", min_value=0.0, value=1000.0)

        st.markdown('<div class="section-header">Location</div>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            city = st.text_input("City", placeholder="City name")
            latitude = st.number_input("Latitude *", value=28.6139, format="%.4f")
        with col2:
            state = st.text_input("State", placeholder="State name")
            longitude = st.number_input("Longitude *", value=77.2090, format="%.4f")
        with col3:
            country = st.text_input("Country", value="India")

        submitted = st.form_submit_button("Create Project", type="primary")

        if submitted:
            if not project_name:
                st.error("Project name is required!")
            else:
                project_data = {
                    "name": project_name,
                    "description": description,
                    "project_type": project_type,
                    "latitude": latitude,
                    "longitude": longitude,
                    "city": city,
                    "state": state,
                    "country": country,
                    "system_capacity": system_capacity,
                    "site_area": site_area
                }

                success, result = create_project(project_data)
                if success:
                    st.success(f"✅ Project '{project_name}' created successfully!")
                    st.session_state.current_project_id = result['id']
                    st.balloons()
                else:
                    st.error(f"❌ Error creating project: {result}")


def show_site_survey():
    """Show site survey module."""
    st.markdown('<div class="main-header">📍 Site Survey</div>', unsafe_allow_html=True)

    project_id = st.session_state.get('current_project_id')
    if not project_id:
        st.warning("⚠️ Please select a project from the Dashboard first.")
        return

    with st.form("site_survey_form"):
        st.markdown('<div class="section-header">Survey Information</div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            surveyor_name = st.text_input("Surveyor Name")
            survey_type = st.selectbox("Survey Type", ["preliminary", "detailed", "final"])
        with col2:
            survey_date = st.date_input("Survey Date")

        st.markdown('<div class="section-header">Site Measurements</div>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            site_length = st.number_input("Site Length (m)", value=50.0)
        with col2:
            site_width = st.number_input("Site Width (m)", value=30.0)
        with col3:
            terrain_type = st.selectbox("Terrain Type", ["flat", "sloped", "hilly", "mixed"])

        observations = st.text_area("Observations", placeholder="Site observations and notes...")

        submitted = st.form_submit_button("Submit Survey", type="primary")

        if submitted:
            survey_data = {
                "surveyor_name": surveyor_name,
                "survey_type": survey_type,
                "survey_date": str(survey_date),
                "site_length": site_length,
                "site_width": site_width,
                "terrain_type": terrain_type,
                "observations": observations
            }

            success, result = create_site_survey(project_id, survey_data)
            if success:
                st.success("✅ Site survey completed successfully!")
            else:
                st.error(f"❌ Error: {result}")


def show_shadow_analysis():
    """Show shadow analysis module."""
    st.markdown('<div class="main-header">🌓 Shadow Analysis</div>', unsafe_allow_html=True)

    project_id = st.session_state.get('current_project_id')
    if not project_id:
        st.warning("⚠️ Please select a project from the Dashboard first.")
        return

    st.markdown('<div class="section-header">Analysis Parameters</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        panel_tilt = st.slider("Panel Tilt Angle (°)", 0, 90, 25)
        panel_azimuth = st.slider("Panel Azimuth (°)", 0, 360, 180)
    with col2:
        analysis_type = st.selectbox("Analysis Type", ["annual", "monthly", "daily"])

    if st.button("Run Shadow Analysis", type="primary"):
        with st.spinner("Performing shadow analysis..."):
            analysis_params = {
                "panel_tilt": panel_tilt,
                "panel_azimuth": panel_azimuth,
                "analysis_type": analysis_type,
                "obstructions": []
            }

            success, result = perform_shadow_analysis(project_id, analysis_params)
            if success:
                st.success("✅ Shadow analysis completed!")

                # Display results
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Shading Loss", f"{result.get('total_shading_loss', 0):.2f}%")
                with col2:
                    st.metric("Energy Loss", f"{result.get('annual_energy_loss_percentage', 0):.2f}%")
                with col3:
                    st.metric("Morning Shading", f"{result.get('morning_shading', 0):.2f}%")
            else:
                st.error(f"❌ Error: {result}")


def show_weather_data():
    """Show weather data module."""
    st.markdown('<div class="main-header">🌤️ Weather Data</div>', unsafe_allow_html=True)

    project_id = st.session_state.get('current_project_id')
    if not project_id:
        st.warning("⚠️ Please select a project from the Dashboard first.")
        return

    data_source = st.selectbox("Data Source", ["openweathermap", "nrel", "simulated"])

    if st.button("Fetch Weather Data", type="primary"):
        with st.spinner("Fetching weather data..."):
            success, result = fetch_weather_data(project_id, data_source)
            if success:
                st.success("✅ Weather data fetched successfully!")

                # Display metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Annual GHI", f"{result.get('ghi_annual', 0):.0f} kWh/m²")
                with col2:
                    st.metric("Peak Sun Hours", f"{result.get('peak_sun_hours', 0):.1f} hrs/day")
                with col3:
                    st.metric("Avg Temperature", f"{result.get('temp_avg_annual', 0):.1f}°C")
                with col4:
                    st.metric("Solar Quality", result.get('climate_zone', 'N/A').title())
            else:
                st.error(f"❌ Error: {result}")


def show_risk_assessment():
    """Show risk assessment module."""
    st.markdown('<div class="main-header">⚠️ Risk Assessment</div>', unsafe_allow_html=True)

    project_id = st.session_state.get('current_project_id')
    if not project_id:
        st.warning("⚠️ Please select a project from the Dashboard first.")
        return

    st.markdown('<div class="section-header">Risk Parameters</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        distance_from_coast = st.number_input("Distance from Coast (km)", value=1000.0)
        seismic_zone = st.selectbox("Seismic Zone", ["Zone 1", "Zone 2", "Zone 3", "Zone 4", "Zone 5"])
    with col2:
        flood_zone = st.selectbox("Flood Zone", ["X", "C", "AE", "A", "V"])
        thunderstorm_days = st.number_input("Thunderstorm Days/Year", value=30)

    if st.button("Perform Risk Assessment", type="primary"):
        with st.spinner("Analyzing risks..."):
            assessment_data = {
                "distance_from_coast": distance_from_coast,
                "seismic_zone": seismic_zone,
                "flood_zone": flood_zone,
                "thunderstorm_days": thunderstorm_days
            }

            success, result = perform_risk_assessment(project_id, assessment_data)
            if success:
                st.success("✅ Risk assessment completed!")

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Overall Risk", result.get('overall_risk_level', 'N/A').replace('_', ' ').title())
                with col2:
                    st.metric("Risk Score", f"{result.get('overall_risk_score', 0):.1f}/100")
                with col3:
                    recommend = "✅ Proceed" if result.get('proceed_recommendation') else "⚠️ Review Required"
                    st.metric("Recommendation", recommend)
            else:
                st.error(f"❌ Error: {result}")


def show_solar_potential():
    """Show solar potential analysis."""
    st.markdown('<div class="main-header">⚡ Solar Potential Analysis</div>', unsafe_allow_html=True)

    project_id = st.session_state.get('current_project_id')
    if not project_id:
        st.warning("⚠️ Please select a project from the Dashboard first.")
        return

    if st.button("Calculate Solar Potential", type="primary"):
        with st.spinner("Calculating solar potential..."):
            success, result = calculate_solar_potential(project_id)
            if success:
                st.success("✅ Solar potential calculated!")

                # Display metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    year1_kwh = result.get('annual_production', {}).get('year1_kwh', 0)
                    st.metric("Annual Production", f"{year1_kwh:,.0f} kWh")
                with col2:
                    st.metric("Capacity Factor", f"{result.get('capacity_factor', 0):.1f}%")
                with col3:
                    st.metric("Specific Yield", f"{result.get('specific_yield', 0):.0f} kWh/kWp")
                with col4:
                    st.metric("Solar Quality", result.get('solar_resource_quality', 'N/A').title())

                # Environmental impact
                st.markdown('<div class="section-header">Environmental Impact</div>', unsafe_allow_html=True)
                env = result.get('environmental_impact', {})

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("CO₂ Avoided (Annual)", f"{env.get('annual_co2_avoided_tons', 0):.1f} tons")
                with col2:
                    st.metric("CO₂ Avoided (Lifetime)", f"{env.get('lifetime_co2_avoided_tons', 0):,.0f} tons")
                with col3:
                    st.metric("Trees Equivalent", f"{env.get('trees_planted_equivalent', 0):,.0f} trees")
            else:
                st.error(f"❌ Error: {result}")


def show_financial_model():
    """Show financial modeling module."""
    st.markdown('<div class="main-header">💰 Financial Model</div>', unsafe_allow_html=True)

    project_id = st.session_state.get('current_project_id')
    if not project_id:
        st.warning("⚠️ Please select a project from the Dashboard first.")
        return

    st.markdown('<div class="section-header">Financial Parameters</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        ppa_rate = st.number_input("PPA Rate ($/kWh)", value=0.08, format="%.4f")
        ppa_escalation = st.number_input("PPA Escalation (%)", value=2.0) / 100
        project_life = st.number_input("Project Life (years)", value=25)
    with col2:
        discount_rate = st.number_input("Discount Rate (%)", value=8.0) / 100
        debt_percentage = st.number_input("Debt (%)", value=70.0)
        interest_rate = st.number_input("Interest Rate (%)", value=8.0) / 100

    if st.button("Create Financial Model", type="primary"):
        with st.spinner("Creating financial model..."):
            financial_params = {
                "ppa_rate": ppa_rate,
                "ppa_escalation_rate": ppa_escalation,
                "project_life": project_life,
                "discount_rate": discount_rate,
                "debt_percentage": debt_percentage,
                "interest_rate": interest_rate
            }

            success, result = create_financial_model(project_id, financial_params)
            if success:
                st.success("✅ Financial model created!")

                # Key metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("NPV", f"${result.get('npv', 0):,.0f}")
                with col2:
                    st.metric("IRR", f"{result.get('irr', 0):.2f}%")
                with col3:
                    st.metric("Payback", f"{result.get('simple_payback_years', 0):.1f} years")
                with col4:
                    st.metric("LCOE", f"${result.get('lcoe', 0):.4f}/kWh")
            else:
                st.error(f"❌ Error: {result}")


def show_reports():
    """Show report generation module."""
    st.markdown('<div class="main-header">📑 Reports</div>', unsafe_allow_html=True)

    project_id = st.session_state.get('current_project_id')
    if not project_id:
        st.warning("⚠️ Please select a project from the Dashboard first.")
        return

    col1, col2 = st.columns(2)
    with col1:
        report_type = st.selectbox(
            "Report Type",
            ["comprehensive", "executive_summary", "technical_design", "financial_model"]
        )
    with col2:
        report_format = st.selectbox("Format", ["pdf", "json", "html"])

    if st.button("Generate Report", type="primary"):
        with st.spinner("Generating report..."):
            report_params = {
                "report_type": report_type,
                "report_format": report_format
            }

            success, result = generate_report(project_id, report_params)
            if success:
                st.success("✅ Report generated successfully!")
                st.info(f"Report available at: {result.get('file_url', 'N/A')}")
                st.download_button(
                    "Download Report",
                    data="Report content here",
                    file_name=result.get('file_name', 'report.pdf')
                )
            else:
                st.error(f"❌ Error: {result}")


def show_ai_insights():
    """Show AI insights module."""
    st.markdown('<div class="main-header">🤖 AI Insights</div>', unsafe_allow_html=True)

    project_id = st.session_state.get('current_project_id')
    if not project_id:
        st.warning("⚠️ Please select a project from the Dashboard first.")
        return

    if st.button("Generate AI Insights", type="primary"):
        with st.spinner("Analyzing project with AI..."):
            success, result = get_ai_insights(project_id)
            if success:
                st.success("✅ AI analysis completed!")

                # Insights
                st.markdown('<div class="section-header">Key Insights</div>', unsafe_allow_html=True)
                for insight in result.get('insights', []):
                    st.info(f"💡 {insight}")

                # Recommendations
                st.markdown('<div class="section-header">Recommendations</div>', unsafe_allow_html=True)
                for rec in result.get('recommendations', []):
                    st.success(f"✅ **{rec.get('category', 'General').title()}**: {rec.get('recommendation', '')}")

                # Risks and Opportunities
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Identified Risks:**")
                    for risk in result.get('risk_analysis', {}).get('identified_risks', []):
                        st.warning(f"⚠️ {risk.get('risk', '')}")
                with col2:
                    st.markdown("**Opportunities:**")
                    for opp in result.get('risk_analysis', {}).get('opportunities', []):
                        st.info(f"🌟 {opp.get('opportunity', '')}")
            else:
                st.error(f"❌ Error: {result}")


# ==================== API Helper Functions ====================

def get_all_projects():
    """Get all projects from API."""
    try:
        response = requests.get(f"{API_BASE_URL}/projects/")
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []


def get_project(project_id: int):
    """Get project by ID."""
    try:
        response = requests.get(f"{API_BASE_URL}/projects/{project_id}")
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


def create_project(data: Dict):
    """Create new project."""
    try:
        response = requests.post(f"{API_BASE_URL}/projects/", json=data)
        if response.status_code == 200:
            return True, response.json()
        return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)


def create_site_survey(project_id: int, data: Dict):
    """Create site survey."""
    try:
        response = requests.post(f"{API_BASE_URL}/projects/{project_id}/site-survey", json=data)
        if response.status_code == 200:
            return True, response.json()
        return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)


def perform_shadow_analysis(project_id: int, params: Dict):
    """Perform shadow analysis."""
    try:
        response = requests.post(f"{API_BASE_URL}/projects/{project_id}/shadow-analysis", json=params)
        if response.status_code == 200:
            return True, response.json()
        return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)


def fetch_weather_data(project_id: int, source: str):
    """Fetch weather data."""
    try:
        response = requests.post(f"{API_BASE_URL}/projects/{project_id}/weather-data?data_source={source}")
        if response.status_code == 200:
            return True, response.json()
        return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)


def perform_risk_assessment(project_id: int, data: Dict):
    """Perform risk assessment."""
    try:
        response = requests.post(f"{API_BASE_URL}/projects/{project_id}/risk-assessment", json=data)
        if response.status_code == 200:
            return True, response.json()
        return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)


def calculate_solar_potential(project_id: int):
    """Calculate solar potential."""
    try:
        response = requests.post(f"{API_BASE_URL}/projects/{project_id}/solar-analysis")
        if response.status_code == 200:
            return True, response.json()
        return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)


def create_financial_model(project_id: int, params: Dict):
    """Create financial model."""
    try:
        response = requests.post(f"{API_BASE_URL}/projects/{project_id}/financial-model", json=params)
        if response.status_code == 200:
            return True, response.json()
        return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)


def generate_report(project_id: int, params: Dict):
    """Generate report."""
    try:
        response = requests.post(f"{API_BASE_URL}/projects/{project_id}/reports", json=params)
        if response.status_code == 200:
            return True, response.json()
        return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)


def get_ai_insights(project_id: int):
    """Get AI insights."""
    try:
        response = requests.post(f"{API_BASE_URL}/projects/{project_id}/ai-analysis")
        if response.status_code == 200:
            return True, response.json()
        return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)


if __name__ == "__main__":
    main()
