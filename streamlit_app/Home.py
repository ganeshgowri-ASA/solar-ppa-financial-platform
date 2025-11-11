"""
Solar PPA Financial Platform - Main Application
===============================================

Professional-grade web application for solar PV project development
with comprehensive report generation capabilities.
"""

import streamlit as st
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Solar PPA Financial Platform",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        text-align: center;
        color: #555;
        margin-bottom: 2rem;
    }
    .feature-box {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">☀️ Solar PPA Financial Platform</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Professional Solar PV Project Development & Bankability Analysis</p>', unsafe_allow_html=True)

# Welcome section
st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 📊 Comprehensive Analysis")
    st.markdown("""
    - Site Survey & Geospatial Analysis
    - Shadow Analysis & Shading Loss
    - Solar Resource Assessment
    - Generation Estimation
    - Financial Modeling
    - Risk Assessment
    """)

with col2:
    st.markdown("### 📄 Professional Reports")
    st.markdown("""
    - Executive Summary
    - Technical Feasibility Report
    - Financial Bankability Report
    - Risk Assessment Report
    - Investor Presentation
    - Detailed Project Report (DPR)
    """)

with col3:
    st.markdown("### 🎯 Export Formats")
    st.markdown("""
    - PDF (Professional)
    - Microsoft Word (Editable)
    - PowerPoint (Presentations)
    - Excel (Financial Models)
    - HTML (Web Viewing)
    """)

st.markdown("---")

# Quick Start Guide
st.header("🚀 Quick Start")

with st.expander("**Getting Started with Report Generation**", expanded=True):
    st.markdown("""
    ### Step 1: Navigate to Reports Page
    Click on **📄 Reports** in the sidebar to access the report generation system.

    ### Step 2: Configure Your Report
    - Select the report type (Executive Summary, Technical Feasibility, Financial Bankability, etc.)
    - Choose export formats (PDF, DOCX, PPTX, XLSX, HTML)
    - Customize branding (company name, colors, watermark)

    ### Step 3: Generate Reports
    Click the **Generate Reports** button to create professional bankability reports.

    ### Step 4: Download
    Download your generated reports in the selected formats.
    """)

# Features Section
st.header("✨ Key Features")

col1, col2 = st.columns(2)

with col1:
    with st.container():
        st.markdown("#### 📈 Financial Analysis")
        st.markdown("""
        - **CAPEX/OPEX Breakdown**: Detailed cost analysis
        - **Revenue Projections**: 25-year cash flow models
        - **Financial Metrics**: IRR, NPV, LCOE, Payback Period
        - **DSCR Analysis**: Debt service coverage ratio
        - **Sensitivity Analysis**: Risk modeling
        - **Sources and Uses**: Capital structure
        """)

    with st.container():
        st.markdown("#### 🔧 Technical Analysis")
        st.markdown("""
        - **Site Survey**: Geospatial data and terrain analysis
        - **Solar Resource**: GHI, DNI, DHI assessment
        - **System Design**: Component specifications
        - **Generation Estimation**: PVsyst-level accuracy
        - **Loss Analysis**: Comprehensive loss waterfall
        - **Performance Ratio**: Industry-standard metrics
        """)

with col2:
    with st.container():
        st.markdown("#### 📊 Visualization & Charts")
        st.markdown("""
        - **Monthly Generation**: Bar charts
        - **25-Year Projection**: Line charts with degradation
        - **Financial Breakdown**: Pie charts for CAPEX/OPEX
        - **Cash Flow Analysis**: Cumulative cash flow graphs
        - **DSCR Charts**: Debt coverage visualization
        - **Risk Matrix**: Heat map visualization
        """)

    with st.container():
        st.markdown("#### 🎨 Customization")
        st.markdown("""
        - **Custom Branding**: Logo, colors, company name
        - **Professional Formatting**: Industry-standard layouts
        - **Watermarking**: Draft/Final status indicators
        - **Multiple Languages**: Support for localization
        - **Template System**: Reusable templates
        - **Revision Tracking**: Version control
        """)

st.markdown("---")

# Sample Metrics
st.header("📊 Sample Project Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="System Capacity",
        value="5.0 MWp",
        delta="Utility Scale"
    )

with col2:
    st.metric(
        label="Annual Generation",
        value="8.2 GWh",
        delta="1,645 kWh/kWp"
    )

with col3:
    st.metric(
        label="Equity IRR",
        value="18.7%",
        delta="+6.2% vs benchmark"
    )

with col4:
    st.metric(
        label="LCOE",
        value="$0.042/kWh",
        delta="Competitive"
    )

st.markdown("---")

# Technology Stack
with st.expander("🛠️ Technology Stack"):
    st.markdown("""
    ### Report Generation
    - **PDF**: ReportLab for professional PDF generation
    - **Word**: python-docx for editable documents
    - **PowerPoint**: python-pptx for presentations
    - **Excel**: openpyxl for financial models
    - **Templates**: Jinja2 for flexible templating

    ### Visualization
    - **Matplotlib**: Static charts and graphs
    - **Plotly**: Interactive visualizations
    - **Seaborn**: Statistical visualizations

    ### Data Processing
    - **Pandas**: Data manipulation and analysis
    - **NumPy**: Numerical computations

    ### Web Framework
    - **Streamlit**: Modern web application framework
    """)

# System Status
st.header("🔋 System Status")

col1, col2, col3 = st.columns(3)

with col1:
    st.success("✅ Report Generation: **Operational**")

with col2:
    st.success("✅ All Export Formats: **Available**")

with col3:
    st.success("✅ Chart Generation: **Active**")

st.markdown("---")

# Footer
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem 0;'>
    <p><strong>Solar PPA Financial Platform</strong> | Version 1.0.0</p>
    <p>Professional Solar PV Project Development & Bankability Analysis</p>
    <p>© 2025 Solar PPA Platform. All rights reserved.</p>
</div>
""", unsafe_allow_html=True)

# Sidebar information
with st.sidebar:
    st.header("📱 Navigation")
    st.markdown("""
    Use the navigation menu above to access:

    - **📄 Reports**: Generate comprehensive bankability reports
    - More features coming soon...
    """)

    st.divider()

    st.header("📚 Resources")
    st.markdown("""
    - [User Guide](#)
    - [API Documentation](#)
    - [Sample Reports](#)
    - [Support](#)
    """)

    st.divider()

    st.info("""
    **Need Help?**

    Check the documentation or contact support for assistance.
    """)
