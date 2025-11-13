"""
Site Survey Module
Capture detailed site information and specifications
"""

import streamlit as st
from datetime import datetime
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Site Survey", page_icon="📍", layout="wide")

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
    <h1>📍 Site Survey</h1>
    <p>Enter detailed site information and project specifications</p>
</div>
""", unsafe_allow_html=True)

# Project Information Section
st.markdown("## 📋 Project Information")

col1, col2 = st.columns(2)

with col1:
    project_name = st.text_input(
        "Project Name *",
        value=st.session_state.project_data.get('name', ''),
        help="Enter a unique name for this solar project"
    )

    location = st.text_input(
        "Project Location *",
        value=st.session_state.project_data.get('location', ''),
        help="City, State or full address"
    )

    customer_name = st.text_input(
        "Customer Name",
        value=st.session_state.site_survey.get('customer_name', ''),
        help="Customer or facility owner name"
    )

with col2:
    latitude = st.number_input(
        "Latitude *",
        min_value=-90.0,
        max_value=90.0,
        value=st.session_state.project_data.get('latitude', 37.7749),
        format="%.4f",
        help="Decimal degrees (e.g., 37.7749 for San Francisco)"
    )

    longitude = st.number_input(
        "Longitude *",
        min_value=-180.0,
        max_value=180.0,
        value=st.session_state.project_data.get('longitude', -122.4194),
        format="%.4f",
        help="Decimal degrees (e.g., -122.4194 for San Francisco)"
    )

    project_type = st.selectbox(
        "Project Type",
        ["Commercial", "Residential", "Industrial", "Utility-Scale", "Agricultural"],
        index=["Commercial", "Residential", "Industrial", "Utility-Scale", "Agricultural"].index(
            st.session_state.site_survey.get('project_type', 'Commercial')
        )
    )

st.markdown("---")

# Interactive Map
st.markdown("## 🗺️ Site Location Map")

# Create interactive map with project location
m = folium.Map(
    location=[latitude, longitude],
    zoom_start=15,
    tiles='OpenStreetMap'
)

# Add satellite layer option
folium.TileLayer(
    tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    attr='Esri',
    name='Satellite',
    overlay=False
).add_to(m)

# Add topographic layer option
folium.TileLayer(
    tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}',
    attr='Esri',
    name='Topographic',
    overlay=False
).add_to(m)

# Add project location marker
folium.Marker(
    [latitude, longitude],
    popup=f"<b>{location if location else 'Project Location'}</b><br>Lat: {latitude:.4f}<br>Lon: {longitude:.4f}",
    tooltip="Project Site",
    icon=folium.Icon(color='red', icon='info-sign')
).add_to(m)

# Add circle to show approximate project boundary (100m radius)
folium.Circle(
    [latitude, longitude],
    radius=100,
    color='red',
    fill=True,
    fillColor='red',
    fillOpacity=0.2,
    popup='Approximate project boundary'
).add_to(m)

# Add layer control
folium.LayerControl().add_to(m)

# Display map
st_folium(m, width=None, height=400)

st.markdown("---")

# Site Characteristics
st.markdown("## 🏗️ Site Characteristics")

col1, col2, col3 = st.columns(3)

with col1:
    roof_type = st.selectbox(
        "Roof/Ground Type",
        ["Flat Roof", "Sloped Roof", "Ground Mount", "Carport", "Other"],
        index=["Flat Roof", "Sloped Roof", "Ground Mount", "Carport", "Other"].index(
            st.session_state.site_survey.get('roof_type', 'Flat Roof')
        )
    )

    roof_material = st.selectbox(
        "Roof Material",
        ["Concrete", "Metal", "Tile", "Shingle", "TPO/PVC", "EPDM", "N/A - Ground Mount"],
        index=["Concrete", "Metal", "Tile", "Shingle", "TPO/PVC", "EPDM", "N/A - Ground Mount"].index(
            st.session_state.site_survey.get('roof_material', 'Concrete')
        )
    )

with col2:
    available_area = st.number_input(
        "Available Area (sq meters)",
        min_value=0.0,
        value=st.session_state.site_survey.get('available_area', 1000.0),
        format="%.1f",
        help="Total area available for solar installation"
    )

    roof_age = st.number_input(
        "Roof Age (years)",
        min_value=0,
        max_value=100,
        value=st.session_state.site_survey.get('roof_age', 5),
        help="Age of roof or ground surface"
    )

with col3:
    roof_orientation = st.selectbox(
        "Primary Orientation",
        ["South", "Southwest", "Southeast", "East", "West", "North", "Multiple"],
        index=["South", "Southwest", "Southeast", "East", "West", "North", "Multiple"].index(
            st.session_state.site_survey.get('roof_orientation', 'South')
        )
    )

    roof_slope = st.slider(
        "Roof Slope (degrees)",
        min_value=0,
        max_value=45,
        value=st.session_state.site_survey.get('roof_slope', 15),
        help="Angle of roof from horizontal (0 = flat, 45 = steep)"
    )

st.markdown("---")

# Electrical Infrastructure
st.markdown("## ⚡ Electrical Infrastructure")

col1, col2 = st.columns(2)

with col1:
    main_service_size = st.number_input(
        "Main Service Size (Amps)",
        min_value=0,
        value=st.session_state.site_survey.get('main_service_size', 400),
        help="Main electrical service capacity"
    )

    voltage_level = st.selectbox(
        "Voltage Level",
        ["120/240V Single Phase", "120/208V Three Phase", "277/480V Three Phase", "Other"],
        index=["120/240V Single Phase", "120/208V Three Phase", "277/480V Three Phase", "Other"].index(
            st.session_state.site_survey.get('voltage_level', '277/480V Three Phase')
        )
    )

    utility_company = st.text_input(
        "Utility Company",
        value=st.session_state.site_survey.get('utility_company', ''),
        help="Name of electricity provider"
    )

with col2:
    annual_consumption = st.number_input(
        "Annual Electricity Consumption (kWh)",
        min_value=0,
        value=st.session_state.site_survey.get('annual_consumption', 100000),
        help="Total annual electricity usage"
    )

    current_rate = st.number_input(
        "Current Electricity Rate ($/kWh)",
        min_value=0.0,
        max_value=1.0,
        value=st.session_state.site_survey.get('current_rate', 0.15),
        format="%.4f",
        help="Average electricity rate paid to utility"
    )

    net_metering_available = st.checkbox(
        "Net Metering Available",
        value=st.session_state.site_survey.get('net_metering_available', True),
        help="Is net metering offered by utility?"
    )

st.markdown("---")

# System Preferences
st.markdown("## 🔧 System Preferences")

col1, col2 = st.columns(2)

with col1:
    desired_offset = st.slider(
        "Desired Energy Offset (%)",
        min_value=0,
        max_value=150,
        value=st.session_state.site_survey.get('desired_offset', 100),
        help="Percentage of electricity usage to offset with solar"
    )

    panel_preference = st.selectbox(
        "Panel Type Preference",
        ["Monocrystalline (High Efficiency)", "Polycrystalline (Standard)", "Thin Film", "No Preference"],
        index=["Monocrystalline (High Efficiency)", "Polycrystalline (Standard)", "Thin Film", "No Preference"].index(
            st.session_state.site_survey.get('panel_preference', 'Monocrystalline (High Efficiency)')
        )
    )

with col2:
    budget_range = st.selectbox(
        "Budget Range",
        ["Under $100k", "$100k - $250k", "$250k - $500k", "$500k - $1M", "Over $1M", "Not Set"],
        index=["Under $100k", "$100k - $250k", "$250k - $500k", "$500k - $1M", "Over $1M", "Not Set"].index(
            st.session_state.site_survey.get('budget_range', 'Not Set')
        )
    )

    timeline = st.selectbox(
        "Desired Timeline",
        ["ASAP (< 3 months)", "3-6 months", "6-12 months", "1+ years", "Flexible"],
        index=["ASAP (< 3 months)", "3-6 months", "6-12 months", "1+ years", "Flexible"].index(
            st.session_state.site_survey.get('timeline', 'Flexible')
        )
    )

st.markdown("---")

# Additional Notes
st.markdown("## 📝 Additional Information")

site_notes = st.text_area(
    "Site Notes & Observations",
    value=st.session_state.site_survey.get('site_notes', ''),
    height=100,
    help="Any additional observations, concerns, or requirements"
)

special_requirements = st.text_area(
    "Special Requirements",
    value=st.session_state.site_survey.get('special_requirements', ''),
    height=100,
    help="Any special requirements (aesthetic, structural, regulatory, etc.)"
)

st.markdown("---")

# Save button
col1, col2, col3 = st.columns([2, 1, 2])

with col2:
    if st.button("💾 Save Survey Data", type="primary", use_container_width=True):
        if not project_name or not location:
            st.error("⚠️ Please fill in all required fields (marked with *)")
        else:
            # Update project data
            st.session_state.project_data.update({
                'name': project_name,
                'location': location,
                'latitude': latitude,
                'longitude': longitude,
                'last_updated': datetime.now().isoformat()
            })

            # Update site survey data
            st.session_state.site_survey = {
                'customer_name': customer_name,
                'project_type': project_type,
                'roof_type': roof_type,
                'roof_material': roof_material,
                'available_area': available_area,
                'roof_age': roof_age,
                'roof_orientation': roof_orientation,
                'roof_slope': roof_slope,
                'main_service_size': main_service_size,
                'voltage_level': voltage_level,
                'utility_company': utility_company,
                'annual_consumption': annual_consumption,
                'current_rate': current_rate,
                'net_metering_available': net_metering_available,
                'desired_offset': desired_offset,
                'panel_preference': panel_preference,
                'budget_range': budget_range,
                'timeline': timeline,
                'site_notes': site_notes,
                'special_requirements': special_requirements,
                'completed': True,
                'completed_date': datetime.now().isoformat()
            }

            st.success("✅ Site survey data saved successfully!")
            st.balloons()

            # Show summary
            with st.expander("📊 Survey Summary", expanded=True):
                st.markdown(f"""
                **Project:** {project_name}

                **Location:** {location} ({latitude:.4f}, {longitude:.4f})

                **Site Details:**
                - Type: {project_type}
                - Available Area: {available_area:,.0f} sq meters
                - Roof: {roof_type} - {roof_material}
                - Orientation: {roof_orientation} at {roof_slope}° slope

                **Electrical:**
                - Annual Consumption: {annual_consumption:,} kWh
                - Current Rate: ${current_rate:.4f}/kWh
                - Desired Offset: {desired_offset}%

                **Next Steps:**
                👉 Continue to **Shadow Analysis** to evaluate shading impacts
                """)

# Display current data if exists
if st.session_state.site_survey.get('completed'):
    st.markdown("---")
    st.markdown("### ✓ Survey Completed")
    st.info(f"Last updated: {datetime.fromisoformat(st.session_state.site_survey['completed_date']).strftime('%B %d, %Y at %I:%M %p')}")
