"""
Solar PPA Financial Platform - Home Page

Main landing page for the Solar PPA Financial Platform application.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st

from core.constants import APP_NAME, APP_VERSION, UIConfig
from core.utils import load_config, setup_logging

# Page configuration
st.set_page_config(
    page_title=UIConfig.PAGE_TITLE,
    page_icon=UIConfig.PAGE_ICON,
    layout=UIConfig.LAYOUT,
    initial_sidebar_state=UIConfig.SIDEBAR_STATE,
)

# Setup logging
try:
    config = load_config()
    log_config = config.get("logging", {})
    setup_logging(
        log_level=log_config.get("level", "INFO"),
        log_file=f"{log_config.get('log_dir', 'logs')}/{log_config.get('log_file', 'app.log')}",
    )
except Exception:
    # Fallback to basic logging if config fails
    setup_logging()

# Custom CSS
st.markdown(
    """
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        color: #FF4B4B;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #262730;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-card {
        background-color: #F0F2F6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        border-left: 4px solid #FF4B4B;
    }
    .feature-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #262730;
        margin-bottom: 0.5rem;
    }
    .feature-description {
        color: #555;
        font-size: 1rem;
    }
    .stats-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.markdown(
    f'<div class="main-header">{UIConfig.PAGE_ICON} {APP_NAME}</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub-header">Comprehensive Financial Analysis & Site Assessment Platform for Solar PPAs</div>',
    unsafe_allow_html=True,
)

st.markdown("---")

# Introduction
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### Welcome to the Solar PPA Financial Platform")
    st.markdown(
        """
        A professional-grade platform designed for comprehensive evaluation 
        of commercial and industrial solar installations under Power Purchase 
        Agreements (PPAs).
        
        This platform integrates geospatial analysis, financial modeling, 
        and performance estimation to streamline the solar project development 
        process from site survey through financial closing.
        """
    )

with col2:
    st.markdown(
        f"""
        <div class="stats-box">
            <h2 style="margin:0;">v{APP_VERSION}</h2>
            <p style="margin:0.5rem 0 0 0;">Current Version</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")

# Features
st.markdown("### Platform Features")

col1, col2 = st.columns(2)

with col1:
    st.markdown(
        """
        <div class="feature-card">
            <div class="feature-title">🗺️ Site Survey & Mapping</div>
            <div class="feature-description">
                Interactive geospatial tools for site boundary definition, 
                area calculations, and location analysis with satellite imagery.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="feature-card">
            <div class="feature-title">💰 Financial Modeling</div>
            <div class="feature-description">
                Comprehensive financial analysis including revenue projections, 
                cost modeling, and ROI calculations for PPA structures.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        """
        <div class="feature-card">
            <div class="feature-title">⚡ Performance Analysis</div>
            <div class="feature-description">
                Energy yield estimation, system optimization, and long-term 
                performance forecasting for solar installations.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="feature-card">
            <div class="feature-title">📋 Compliance Tracking</div>
            <div class="feature-description">
                Regulatory compliance management, permitting requirements, 
                and documentation tracking throughout project lifecycle.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")

# Key capabilities
st.markdown("### Site Survey Module Capabilities")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("#### Mapping Tools")
    st.markdown(
        """
        - Interactive Folium maps
        - Satellite imagery layers
        - Drawing tools (polygon, rectangle, freehand)
        - Location search & geocoding
        - Coordinate capture
        """
    )

with col2:
    st.markdown("#### Analysis Features")
    st.markdown(
        """
        - Area calculations (m², ft², acres, ha)
        - Boundary validation
        - Setback calculations
        - Multi-sector splitting
        - Perimeter measurements
        """
    )

with col3:
    st.markdown("#### Data Export")
    st.markdown(
        """
        - GeoJSON format
        - KML/KMZ files
        - CSV data export
        - Database persistence
        - Session state management
        """
    )

st.markdown("---")

# Getting started
st.markdown("### Getting Started")

st.markdown(
    """
    1. **Site Survey**: Navigate to the Site Survey page to begin defining your project site
    2. **Define Boundaries**: Use the interactive map tools to draw and refine site boundaries
    3. **Calculate Areas**: Review area calculations in multiple units
    4. **Export Data**: Save your work and export in various formats
    5. **Continue Analysis**: Proceed to other modules for comprehensive project evaluation
    """
)

# Configuration notice
with st.expander("⚙️ Configuration"):
    st.markdown(
        """
        ### API Configuration
        
        To use all features, configure your API keys:
        
        1. Copy `config/api_keys.yaml.template` to `config/api_keys.yaml`
        2. Add your Google Maps API key for geocoding features
        3. Restart the application
        
        ### Database Setup
        
        The platform uses SQLite by default for development. 
        For production deployments, configure PostgreSQL in `config/app_settings.yaml`.
        """
    )

# Footer
st.markdown("---")

footer_col1, footer_col2, footer_col3 = st.columns(3)

with footer_col1:
    st.markdown("**📚 Documentation**")
    st.markdown("[View README](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform)")

with footer_col2:
    st.markdown("**🐛 Report Issues**")
    st.markdown("[GitHub Issues](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues)")

with footer_col3:
    st.markdown("**📝 License**")
    st.markdown("MIT License © 2025")

st.markdown(
    f"""
    <div style="text-align: center; color: #888; margin-top: 2rem;">
        {APP_NAME} v{APP_VERSION} | Built with ❤️ for the solar industry
    </div>
    """,
    unsafe_allow_html=True,
)
