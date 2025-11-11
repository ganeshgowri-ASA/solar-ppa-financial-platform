"""
Solar PPA Financial Platform - Home Page

Comprehensive solar PPA financial modeling and analysis platform.
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.utils import load_config
from core.database import init_database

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
        color: #FF6B35;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #004E89;
        margin-top: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

def main():
    """Main home page."""

    # Initialize database
    init_database()

    # Header
    st.markdown('<h1 class="main-header">☀️ Solar PPA Financial Platform</h1>', unsafe_allow_html=True)

    st.markdown("""
    ### Comprehensive Solar PPA Financial Modeling & Analysis

    A complete platform for solar project development, from site survey to bankability analysis.
    """)

    # Feature overview
    st.markdown('<h2 class="sub-header">Platform Features</h2>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        #### 📍 Site Analysis
        - **Site Survey**: Interactive mapping with Folium
        - **Shadow Analysis**: 3D shadow modeling with pvlib
        - **Risk Assessment**: Comprehensive disaster scoring
        """)

    with col2:
        st.markdown("""
        #### ⚡ Technical Design
        - **Solar Potential**: PVLIB-based energy modeling
        - **CAD Integration**: DXF import/export with ezdxf
        - **BOS Selection**: Component database & sizing
        """)

    with col3:
        st.markdown("""
        #### 💰 Financial Analysis
        - **Financial Modeling**: 25-year cash flows
        - **Bankability**: IRR, NPV, LCOE, DSCR metrics
        - **Report Generation**: PDF, Word, Excel, PowerPoint
        """)

    # Target metrics
    st.markdown('<h2 class="sub-header">Reference Financial Targets</h2>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("CAPEX", "₹48,000/kW")
        st.metric("OPEX", "1.25% of CAPEX")

    with col2:
        st.metric("Target IRR", "44.58%")
        st.metric("Target LCOE", "₹3.83/kWh")

    with col3:
        st.metric("PPA Tariff", "₹7.00/kWh")
        st.metric("Escalation", "3% p.a.")

    with col4:
        st.metric("Payback Period", "2.17 years")
        st.metric("Debt", "70% @ 9.75%")

    # Quick start guide
    st.markdown('<h2 class="sub-header">Quick Start Guide</h2>', unsafe_allow_html=True)

    st.markdown("""
    1. **📍 Site Survey**: Start by defining your project site using interactive maps
    2. **☁️ Shadow Analysis**: Analyze shading patterns and sun path
    3. **⚠️ Risk Assessment**: Evaluate natural disaster risks
    4. **🌤️ Weather Data**: Fetch historical weather and irradiation data
    5. **⚡ Solar Potential**: Calculate energy generation potential
    6. **📐 CAD Layout**: Design optimal array layout
    7. **🔌 BOS Selection**: Select modules, inverters, and cables
    8. **💰 Financial Model**: Run comprehensive financial analysis
    9. **📊 Reports**: Generate bankability reports
    """)

    # Navigation
    st.markdown('<h2 class="sub-header">Navigate Platform</h2>', unsafe_allow_html=True)

    st.info("👈 Use the sidebar to navigate to different modules")

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
    <p>Solar PPA Financial Platform v1.0.0</p>
    <p>Compliant with IEC 61724, IEC 62305, IS 875, NEC/IEC standards</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
