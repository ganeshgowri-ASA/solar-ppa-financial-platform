"""
Solar PPA Financial Platform
Main Application Entry Point

A comprehensive platform for analyzing solar PPA projects including:
- Site surveys and shadow analysis
- Weather integration and solar potential calculations
- Financial modeling and risk assessment
- Report generation and AI insights
"""

import streamlit as st
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Solar PPA Financial Platform",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful styling
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #FF6B35;
        --secondary-color: #004E89;
        --success-color: #2ECC71;
        --background-color: #F8F9FA;
    }

    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #FF6B35 0%, #FF8C61 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }

    .main-header h1 {
        color: white;
        margin: 0;
        font-size: 2.5rem;
        font-weight: bold;
    }

    .main-header p {
        color: white;
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
        opacity: 0.95;
    }

    /* Feature cards */
    .feature-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
        border-left: 4px solid #FF6B35;
        transition: transform 0.2s;
    }

    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
    }

    .feature-card h3 {
        color: #004E89;
        margin-top: 0;
    }

    /* Stats styling */
    .stat-box {
        background: linear-gradient(135deg, #004E89 0%, #0066B3 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }

    .stat-number {
        font-size: 2rem;
        font-weight: bold;
        margin: 0;
    }

    .stat-label {
        font-size: 0.9rem;
        opacity: 0.9;
        margin-top: 0.5rem;
    }

    /* Button styling */
    .stButton>button {
        background-color: #FF6B35;
        color: white;
        border: none;
        border-radius: 5px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        transition: background-color 0.3s;
    }

    .stButton>button:hover {
        background-color: #E55A2B;
    }

    /* Sidebar styling */
    .css-1d391kg {
        background-color: #F8F9FA;
    }

    /* Info boxes */
    .info-box {
        background-color: #E3F2FD;
        border-left: 4px solid #2196F3;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }

    .success-box {
        background-color: #E8F5E9;
        border-left: 4px solid #4CAF50;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }

    .warning-box {
        background-color: #FFF3E0;
        border-left: 4px solid #FF9800;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'project_data' not in st.session_state:
    st.session_state.project_data = {
        'name': '',
        'location': '',
        'latitude': 0.0,
        'longitude': 0.0,
        'created_date': datetime.now().isoformat()
    }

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

if 'diel_001_results' not in st.session_state:
    st.session_state.diel_001_results = {}

if 'diel_001_setup' not in st.session_state:
    st.session_state.diel_001_setup = {}

if 'diel_001_completed' not in st.session_state:
    st.session_state.diel_001_completed = False

# Main header
st.markdown("""
<div class="main-header">
    <h1>☀️ Solar PPA Financial Platform</h1>
    <p>Comprehensive Analysis & Modeling for Solar Power Purchase Agreements</p>
</div>
""", unsafe_allow_html=True)

# Welcome message
st.markdown("### Welcome to Your Solar PPA Analysis Platform")

# Introduction
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    This comprehensive platform helps you analyze and model solar Power Purchase Agreement (PPA) projects
    from initial site survey through financial modeling and risk assessment.

    **Complete Analysis Workflow:**

    1. **Site Survey** - Capture detailed site information and specifications
    2. **Shadow Analysis** - Evaluate shading impacts and optimal panel placement
    3. **Weather Integration** - Access location-specific weather data and solar radiation
    4. **Solar Potential** - Calculate energy production estimates and system sizing
    5. **Financial Modeling** - Detailed financial projections and ROI analysis
    6. **Risk Assessment** - Comprehensive risk analysis across all project dimensions
    7. **Report Generation** - Professional PDF reports with all findings
    8. **AI Insights** - Data-driven recommendations for project optimization
    9. **DIEL-001 Withstand Test** - IEC 61215 MQT02 dielectric testing and quality assurance
    """)

with col2:
    st.markdown("""
    <div class="stat-box">
        <p class="stat-number">9</p>
        <p class="stat-label">Analysis Modules</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="stat-box" style="background: linear-gradient(135deg, #2ECC71 0%, #27AE60 100%);">
        <p class="stat-number">100%</p>
        <p class="stat-label">Standalone Platform</p>
    </div>
    """, unsafe_allow_html=True)

# Feature highlights
st.markdown("### 🚀 Key Features")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-card">
        <h3>📊 Advanced Analytics</h3>
        <p>Sophisticated financial modeling with NPV, IRR, LCOE, and payback period calculations</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <h3>🎯 Risk Management</h3>
        <p>Comprehensive risk assessment covering technical, financial, regulatory, and environmental factors</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
        <h3>📈 Visual Reports</h3>
        <p>Interactive charts, graphs, and professional PDF reports for stakeholder presentations</p>
    </div>
    """, unsafe_allow_html=True)

# Getting started
st.markdown("### 🎯 Getting Started")

st.markdown("""
<div class="info-box">
    <strong>Quick Start Guide:</strong>
    <ol>
        <li>Navigate to <strong>Site Survey</strong> in the sidebar to enter basic project information</li>
        <li>Complete each module in sequence for comprehensive analysis</li>
        <li>Review results in <strong>Financial Modeling</strong> and <strong>Risk Assessment</strong></li>
        <li>Generate professional reports in <strong>Report Generation</strong></li>
        <li>Get AI-powered optimization recommendations in <strong>AI Insights</strong></li>
    </ol>
</div>
""", unsafe_allow_html=True)

# Current project status
st.markdown("### 📋 Current Project Status")

if st.session_state.project_data.get('name'):
    st.success(f"**Active Project:** {st.session_state.project_data['name']}")

    # Show completion status
    modules_completed = sum([
        bool(st.session_state.site_survey),
        bool(st.session_state.shadow_analysis.get('obstacles')),
        bool(st.session_state.weather_data),
        bool(st.session_state.solar_potential),
        bool(st.session_state.financial_model),
        bool(st.session_state.risk_assessment)
    ])

    progress = modules_completed / 6
    st.progress(progress)
    st.caption(f"{modules_completed} of 6 core modules completed ({progress*100:.0f}%)")

else:
    st.info("👈 **Get started** by creating a new project in the Site Survey module")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p><strong>Solar PPA Financial Platform</strong> v1.0</p>
    <p>All calculations are estimates based on industry-standard models and should be verified by qualified professionals</p>
</div>
""", unsafe_allow_html=True)
