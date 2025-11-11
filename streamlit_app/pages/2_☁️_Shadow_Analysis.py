"""Shadow Analysis page."""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from modules.shadow_analysis import ShadowAnalyzer, SunPathCalculator, ShadowVisualizer

st.set_page_config(page_title="Shadow Analysis", page_icon="☁️", layout="wide")

st.title("☁️ Shadow Analysis")
st.markdown("3D shadow modeling with pvlib and IEC 61724 shading coefficient")

# Sidebar
with st.sidebar:
    st.header("Location")
    lat = st.number_input("Latitude", value=20.5937)
    lon = st.number_input("Longitude", value=78.9629)
    altitude = st.number_input("Altitude (m)", value=0.0)

    st.subheader("System Configuration")
    tilt = st.number_input("Panel Tilt (°)", value=20.0)
    azimuth = st.number_input("Panel Azimuth (°)", value=180.0)

if st.button("🌞 Analyze Shadows", type="primary"):
    with st.spinner("Analyzing sun path and shadows..."):
        analyzer = ShadowAnalyzer(lat, lon, altitude)

        # Seasonal analysis
        seasonal_results = analyzer.analyze_seasonal_shadows(tilt, azimuth)

        st.session_state.seasonal_results = seasonal_results
        st.success("Shadow analysis complete!")

if 'seasonal_results' in st.session_state:
    st.header("Seasonal Shadow Analysis")

    results = st.session_state.seasonal_results

    col1, col2, col3, col4 = st.columns(4)

    seasons = ['summer', 'winter', 'spring_equinox', 'fall_equinox']
    season_names = ['Summer', 'Winter', 'Spring', 'Fall']

    for col, season, name in zip([col1, col2, col3, col4], seasons, season_names):
        with col:
            if season in results:
                st.metric(name, f"{results[season]['daylight_hours']} hrs")
                st.caption(f"Peak: {results[season]['peak_elevation']:.1f}°")

    st.info("Full 3D visualization and sun path diagrams require additional Plotly integration")
else:
    st.info("Configure parameters and run shadow analysis")
