"""
Home Page for Solar PPA Financial Platform

Main entry point for the Streamlit application.
"""

import streamlit as st
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Solar PPA Financial Platform",
    page_icon="🌞",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Main title
st.title("🌞 Solar PPA Financial Platform")

st.markdown("""
## Professional-grade Solar PV Project Development Platform

Welcome to the Solar PPA (Power Purchase Agreement) Financial Platform - a comprehensive
solution for solar photovoltaic project development, analysis, and financial modeling.
""")

# Feature overview
st.header("📋 Platform Features")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("☀️ Shadow Analysis")
    st.markdown("""
    - 3D shadow casting using pybdshadow
    - Sun path calculations with pvlib
    - IEC 61724 shading coefficients
    - Interactive 3D visualizations
    - Generation impact estimation
    - Seasonal analysis
    """)
    if st.button("Go to Shadow Analysis"):
        st.switch_page("pages/2_☀️_Shadow_Analysis.py")

with col2:
    st.subheader("🌍 Site Survey & GIS")
    st.markdown("""
    - Geospatial analysis
    - Site boundary definition
    - Building/obstruction mapping
    - Terrain analysis
    - GeoJSON import/export
    """)
    st.info("Coming in Session 1")

with col3:
    st.subheader("⚡ Generation Estimation")
    st.markdown("""
    - Solar potential calculation
    - Weather data integration
    - Performance modeling
    - Energy yield forecasting
    - Degradation analysis
    """)
    st.info("Coming in Session 3")

# Technical specifications
st.header("🔧 Technical Stack")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    ### Core Libraries
    - **pvlib** - Solar position and irradiance calculations
    - **pybdshadow** - 3D shadow casting
    - **geopandas** - Geospatial data processing
    - **plotly** - Interactive visualizations
    - **pandas/numpy** - Data analysis
    """)

with col2:
    st.markdown("""
    ### Standards Compliance
    - **IEC 61724** - PV system performance monitoring
    - **IEC 61853** - PV module performance testing
    - **ASTM G173** - Solar spectral irradiance
    - **ISO 9060** - Solar irradiance classification
    """)

# Quick start guide
st.header("🚀 Quick Start")

st.markdown("""
### 1. Shadow Analysis

Navigate to the **Shadow Analysis** page to:

1. Upload or create building/obstruction data
2. Define your PV installation area
3. Calculate sun paths for your location
4. Run comprehensive shadow analysis
5. View IEC 61724 shading coefficients
6. Export reports and visualizations

### 2. Data Format

Use GeoJSON format for building data:

```json
{
  "type": "FeatureCollection",
  "features": [{
    "type": "Feature",
    "properties": {
      "building_id": "B001",
      "height": 15.0,
      "name": "Building A"
    },
    "geometry": {
      "type": "Polygon",
      "coordinates": [...]
    }
  }]
}
```

### 3. Sample Data

Sample building data is provided in `data/sample_data/building_heights.geojson`
for testing and demonstration purposes.
""")

# System status
st.header("📊 System Status")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Shadow Analysis",
        value="✅ Active",
        delta="Session 2"
    )

with col2:
    st.metric(
        label="Site Survey",
        value="🔄 Pending",
        delta="Session 1"
    )

with col3:
    st.metric(
        label="Weather Data",
        value="🔄 Pending",
        delta="Session 3"
    )

with col4:
    st.metric(
        label="Financial Model",
        value="🔄 Pending",
        delta="Session 4"
    )

# Documentation
st.header("📚 Documentation")

st.markdown("""
Comprehensive documentation is available:

- **Shadow Analysis**: See `SHADOW_ANALYSIS_README.md` for detailed API documentation
- **Testing**: Run `pytest tests/test_shadow_analysis.py` to verify installation
- **Examples**: Check the documentation for complete workflow examples
""")

# Footer
st.markdown("---")
st.markdown("""
**Solar PPA Financial Platform** v1.0.0
Professional-grade solar PV project development and analysis
© 2024
""")

# Sidebar
with st.sidebar:
    st.header("About")
    st.markdown("""
    This platform provides comprehensive tools for solar PV project development,
    including shadow analysis, generation estimation, financial modeling, and risk assessment.
    """)

    st.header("Navigation")
    st.markdown("""
    Use the pages menu to navigate between different modules:

    - 🏠 **Home** - This page
    - ☀️ **Shadow Analysis** - Comprehensive shadow analysis
    """)

    st.header("Support")
    st.markdown("""
    For support and documentation, refer to the README files in the project directory.
    """)
