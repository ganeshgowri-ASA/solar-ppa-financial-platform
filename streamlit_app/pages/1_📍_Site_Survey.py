"""Site Survey page."""

import streamlit as st
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from modules.site_survey import SiteSurvey, MapGenerator, Geocoder
from streamlit_folium import st_folium
import folium

st.set_page_config(page_title="Site Survey", page_icon="📍", layout="wide")

st.title("📍 Site Survey")

# Initialize session state
if 'survey' not in st.session_state:
    st.session_state.survey = SiteSurvey()

# Sidebar inputs
with st.sidebar:
    st.header("Site Information")

    address = st.text_input("Address or Location", "")

    col1, col2 = st.columns(2)
    with col1:
        lat = st.number_input("Latitude", value=20.5937, format="%.4f")
    with col2:
        lon = st.number_input("Longitude", value=78.9629, format="%.4f")

    if st.button("Geocode Address") and address:
        geocoder = Geocoder()
        coords = geocoder.geocode(address)
        if coords:
            lat, lon = coords
            st.success(f"Coordinates: {lat:.4f}, {lon:.4f}")

# Main content
tab1, tab2, tab3 = st.tabs(["Map", "Site Details", "Analysis"])

with tab1:
    st.subheader("Interactive Site Map")

    # Create map
    map_gen = MapGenerator(center=(lat, lon), zoom=15)
    m = map_gen.create_base_map()
    map_gen.add_satellite_layer()
    map_gen.add_drawing_tools()
    map_gen.add_measure_control()

    # Display map
    map_data = st_folium(m, width=1200, height=600)

with tab2:
    st.subheader("Site Details")

    col1, col2 = st.columns(2)

    with col1:
        project_name = st.text_input("Project Name", "Solar Project 1")
        capacity_kw = st.number_input("Target Capacity (kW)", value=1000, min_value=1)

    with col2:
        elevation = st.number_input("Elevation (m)", value=0.0)
        slope = st.number_input("Slope (degrees)", value=0.0, min_value=0.0, max_value=45.0)

    if st.button("Calculate Site Area"):
        # Example calculation
        st.session_state.survey.create_rectangle(lat, lon, 100, 100)
        area_sqm = st.session_state.survey.get_area("sqm")
        area_acres = st.session_state.survey.get_area("acres")

        col1, col2, col3 = st.columns(3)
        col1.metric("Area (m²)", f"{area_sqm:,.0f}")
        col2.metric("Area (acres)", f"{area_acres:.2f}")
        col3.metric("Estimated Capacity", f"{capacity_kw:.0f} kW")

with tab3:
    st.subheader("Site Analysis")

    if st.session_state.survey.area_sqm > 0:
        st.success(f"Site area defined: {st.session_state.survey.area_sqm:,.0f} m²")

        # Usable area analysis
        gcr = st.slider("Ground Coverage Ratio", 0.3, 0.5, 0.4, 0.05)
        usable_area = st.session_state.survey.estimate_usable_area(gcr=gcr)

        col1, col2 = st.columns(2)
        col1.metric("Usable Area", f"{usable_area:,.0f} m²")

        estimated_cap = st.session_state.survey.estimate_capacity(gcr=gcr)
        col2.metric("Estimated Capacity", f"{estimated_cap:.0f} kW")
    else:
        st.info("Define site boundary on the map to see analysis")
