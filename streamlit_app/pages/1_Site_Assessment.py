"""
Module 1: Site Assessment
Evaluate site location, solar potential, and technical feasibility
"""
import streamlit as st
import sys
from pathlib import Path

# Add the streamlit_app directory to path
app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

from utils.styling import load_css, display_header
from utils.session_state import initialize_session_state, update_module_status
from utils.validators import validate_coordinates, validate_positive_number, validate_number
from components.sidebar import render_sidebar, show_module_dependencies
from components.footer import render_compact_footer

# Page configuration
st.set_page_config(
    page_title="Site Assessment - Solar PPA Platform",
    page_icon="🗺️",
    layout="wide"
)

# Initialize
initialize_session_state()
load_css()
render_sidebar()
show_module_dependencies(1)

# Header
display_header("Module 1: Site Assessment", "Evaluate location, solar potential, and technical feasibility")

# Instructions
with st.expander("ℹ️ Module Instructions", expanded=False):
    st.markdown("""
    ### Objective
    Assess the physical site characteristics and solar potential for your PPA project.

    ### Required Information
    - Site location coordinates
    - Available installation area
    - Roof/ground mounting specifications
    - Shading analysis
    - Local solar irradiance data

    ### Outputs
    - Site feasibility assessment
    - Solar resource evaluation
    - Technical constraints identification
    """)

# Update module status
if st.session_state.module_status.get(1) == "pending":
    update_module_status(1, "in_progress")

# Main form
st.markdown("---")
st.markdown("### 📍 Site Location")

col1, col2 = st.columns(2)

with col1:
    location = st.text_input(
        "Location Name",
        value=st.session_state.site_data.get('location', ''),
        placeholder="e.g., Phoenix Solar Farm, AZ",
        help="Descriptive name for the project location"
    )

    latitude = st.number_input(
        "Latitude",
        value=float(st.session_state.site_data.get('coordinates', {}).get('lat', 0.0)),
        min_value=-90.0,
        max_value=90.0,
        format="%.6f",
        help="Site latitude in decimal degrees"
    )

    area_sqm = st.number_input(
        "Available Area (m²)",
        value=float(st.session_state.site_data.get('area_sqm', 0.0)),
        min_value=0.0,
        format="%.2f",
        help="Total available area for solar installation"
    )

with col2:
    st.markdown("#### Quick Reference")
    st.info("""
    **Finding Coordinates:**
    - Use Google Maps: Right-click location → coordinates
    - Use address geocoding tools
    - GPS device readings

    **Area Estimation:**
    - 1 acre ≈ 4,047 m²
    - 1 hectare = 10,000 m²
    - Typical commercial roof: 500-5,000 m²
    """)

    longitude = st.number_input(
        "Longitude",
        value=float(st.session_state.site_data.get('coordinates', {}).get('lon', 0.0)),
        min_value=-180.0,
        max_value=180.0,
        format="%.6f",
        help="Site longitude in decimal degrees"
    )

# Installation specifications
st.markdown("---")
st.markdown("### 🏗️ Installation Specifications")

col1, col2, col3 = st.columns(3)

with col1:
    roof_type = st.selectbox(
        "Installation Type",
        options=["", "Flat Roof", "Sloped Roof", "Ground Mount", "Carport", "Floating"],
        index=["", "Flat Roof", "Sloped Roof", "Ground Mount", "Carport", "Floating"].index(
            st.session_state.site_data.get('roof_type', '')
        ) if st.session_state.site_data.get('roof_type', '') in ["", "Flat Roof", "Sloped Roof", "Ground Mount", "Carport", "Floating"] else 0,
        help="Type of mounting structure"
    )

with col2:
    orientation = st.selectbox(
        "Orientation",
        options=["", "South", "Southeast", "Southwest", "East", "West", "North"],
        index=["", "South", "Southeast", "Southwest", "East", "West", "North"].index(
            st.session_state.site_data.get('orientation', '')
        ) if st.session_state.site_data.get('orientation', '') in ["", "South", "Southeast", "Southwest", "East", "West", "North"] else 0,
        help="Primary orientation of panels (South is optimal in Northern Hemisphere)"
    )

with col3:
    tilt_angle = st.number_input(
        "Tilt Angle (degrees)",
        value=float(st.session_state.site_data.get('tilt_angle', 0.0)),
        min_value=0.0,
        max_value=90.0,
        format="%.1f",
        help="Panel tilt angle (typically equals latitude for optimal year-round production)"
    )

# Solar resource data
st.markdown("---")
st.markdown("### ☀️ Solar Resource Data")

st.info("""
**Data Sources:**
- NREL PVWatts Calculator: https://pvwatts.nrel.gov/
- Solargis: https://solargis.com/
- NASA POWER: https://power.larc.nasa.gov/
- Local meteorological stations
""")

col1, col2 = st.columns(2)

with col1:
    solar_irradiance = st.number_input(
        "Annual Solar Irradiance (kWh/m²/year)",
        value=float(st.session_state.site_data.get('solar_irradiance', 0.0)),
        min_value=0.0,
        format="%.2f",
        help="Total annual solar irradiance at the site (typical range: 1,200-2,500 kWh/m²/year)"
    )

    # Provide context
    if solar_irradiance > 0:
        if solar_irradiance < 1200:
            st.warning("⚠️ Low solar resource. Consider if project is viable.")
        elif solar_irradiance < 1500:
            st.info("📊 Moderate solar resource.")
        elif solar_irradiance < 2000:
            st.success("✅ Good solar resource.")
        else:
            st.success("🌟 Excellent solar resource!")

with col2:
    annual_sunshine = st.number_input(
        "Annual Sunshine Hours",
        value=float(st.session_state.site_data.get('annual_sunshine_hours', 0.0)),
        min_value=0.0,
        max_value=8760.0,
        format="%.0f",
        help="Total hours of sunshine per year (typical range: 2,000-4,000 hours)"
    )

    if annual_sunshine > 0:
        daily_avg = annual_sunshine / 365
        st.metric("Average Daily Sunshine", f"{daily_avg:.1f} hours")

# Shading analysis
st.markdown("---")
st.markdown("### 🌳 Shading Analysis")

col1, col2 = st.columns([2, 1])

with col1:
    shading_present = st.radio(
        "Are there shading obstacles?",
        options=["No significant shading", "Minor shading", "Moderate shading", "Significant shading"],
        help="Assess trees, buildings, or other obstacles that may cast shadows"
    )

    if shading_present != "No significant shading":
        st.warning("⚠️ Shading will reduce energy production. Consider mitigation strategies.")

        shading_details = st.text_area(
            "Shading Details",
            placeholder="Describe shading sources and affected areas...",
            help="Document shading obstacles for detailed analysis"
        )
    else:
        shading_details = ""

with col2:
    st.markdown("#### Shading Impact")
    st.markdown("""
    **Typical Production Loss:**
    - Minor: 5-10%
    - Moderate: 10-25%
    - Significant: >25%

    **Mitigation:**
    - Tree trimming
    - Optimized layout
    - Microinverters
    - Panel relocation
    """)

# Additional site considerations
st.markdown("---")
st.markdown("### 🔧 Additional Considerations")

col1, col2 = st.columns(2)

with col1:
    structural_capacity = st.select_slider(
        "Structural Capacity (for roof installations)",
        options=["Not Assessed", "Insufficient", "Marginal", "Adequate", "Excellent"],
        value="Not Assessed",
        help="Roof load-bearing capacity assessment"
    )

    electrical_infrastructure = st.select_slider(
        "Electrical Infrastructure",
        options=["Not Assessed", "Poor", "Fair", "Good", "Excellent"],
        value="Not Assessed",
        help="Existing electrical system and grid connection capability"
    )

with col2:
    accessibility = st.select_slider(
        "Site Accessibility",
        options=["Difficult", "Moderate", "Easy"],
        value="Moderate",
        help="Equipment delivery and maintenance access"
    )

    permitting_complexity = st.select_slider(
        "Permitting Complexity",
        options=["Not Assessed", "Simple", "Moderate", "Complex"],
        value="Not Assessed",
        help="Expected permitting and approval process complexity"
    )

# Notes
notes = st.text_area(
    "Additional Notes",
    value=st.session_state.site_data.get('notes', ''),
    placeholder="Add any additional site-specific notes, concerns, or observations...",
    help="Document important site characteristics or constraints"
)

# Save button
st.markdown("---")

col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    if st.button("💾 Save Site Assessment", type="primary", use_container_width=True):
        # Validate inputs
        errors = []

        if not location:
            errors.append("Location name is required")

        coord_valid, coord_msg = validate_coordinates(latitude, longitude)
        if not coord_valid:
            errors.append(coord_msg)

        if area_sqm <= 0:
            errors.append("Available area must be greater than zero")

        if errors:
            for error in errors:
                st.error(f"❌ {error}")
        else:
            # Save to session state
            st.session_state.site_data = {
                'location': location,
                'coordinates': {'lat': latitude, 'lon': longitude},
                'area_sqm': area_sqm,
                'roof_type': roof_type,
                'orientation': orientation,
                'tilt_angle': tilt_angle,
                'shading_analysis': {
                    'level': shading_present,
                    'details': shading_details
                },
                'solar_irradiance': solar_irradiance,
                'annual_sunshine_hours': annual_sunshine,
                'structural_capacity': structural_capacity,
                'electrical_infrastructure': electrical_infrastructure,
                'accessibility': accessibility,
                'permitting_complexity': permitting_complexity,
                'notes': notes
            }

            update_module_status(1, "complete")

            st.success("✅ Site assessment saved successfully!")
            st.balloons()

            # Suggest next step
            st.info("👉 Next: Proceed to Module 2 (Energy Modeling) to estimate energy production.")

# Display current data summary
if st.session_state.site_data.get('location'):
    st.markdown("---")
    st.markdown("### 📋 Current Assessment Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Location", st.session_state.site_data.get('location', 'Not set'))
        st.metric("Area", f"{st.session_state.site_data.get('area_sqm', 0):,.0f} m²")

    with col2:
        st.metric("Solar Irradiance", f"{st.session_state.site_data.get('solar_irradiance', 0):,.0f} kWh/m²/year")
        st.metric("Installation Type", st.session_state.site_data.get('roof_type', 'Not set'))

    with col3:
        st.metric("Orientation", st.session_state.site_data.get('orientation', 'Not set'))
        st.metric("Tilt Angle", f"{st.session_state.site_data.get('tilt_angle', 0):.1f}°")

# Footer
render_compact_footer()
