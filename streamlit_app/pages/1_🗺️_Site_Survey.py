"""
Site Survey & Geospatial Mapping Page

Interactive site survey interface with mapping, boundary tools, and area calculations.
"""

import json
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import folium
from folium import plugins
import geopandas as gpd
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from core.constants import AREA_UNITS, MapColors, UIConfig, ValidationLimits
from core.database import get_database
from core.utils import ensure_directory, format_area, load_config
from modules.site_survey import AreaCalculator, BoundaryTools, LocationSelector

# Page configuration
st.set_page_config(
    page_title="Site Survey - Solar PPA Platform",
    page_icon="🗺️",
    layout=UIConfig.LAYOUT,
)

# Load configuration
try:
    config = load_config()
    site_config = config.get("site_survey", {})
    map_config = site_config.get("map", {})
except Exception as e:
    st.error(f"Error loading configuration: {e}")
    map_config = {}

# Initialize session state
if "site_data" not in st.session_state:
    st.session_state.site_data = None

if "drawn_boundary" not in st.session_state:
    st.session_state.drawn_boundary = None

if "setback_boundary" not in st.session_state:
    st.session_state.setback_boundary = None

if "sectors" not in st.session_state:
    st.session_state.sectors = []

if "selected_unit" not in st.session_state:
    st.session_state.selected_unit = "sqm"

if "map_center" not in st.session_state:
    default_center = map_config.get("default_center", {})
    st.session_state.map_center = [
        default_center.get("latitude", 20.5937),
        default_center.get("longitude", 78.9629),
    ]

if "map_zoom" not in st.session_state:
    st.session_state.map_zoom = map_config.get("default_zoom", 5)

# Custom CSS
st.markdown(
    """
    <style>
    .metric-card {
        background-color: #F0F2F6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #FF4B4B;
    }
    .info-box {
        background-color: #E3F2FD;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2196F3;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #E8F5E9;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #4CAF50;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #FFF3E0;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #FF9800;
        margin: 1rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.title("🗺️ Site Survey & Geospatial Mapping")
st.markdown("Define site boundaries, calculate areas, and analyze locations for solar installations.")

st.markdown("---")

# Sidebar controls
st.sidebar.header("Site Survey Controls")

# Location search
st.sidebar.subheader("1. Location Search")
location_selector = LocationSelector()

search_method = st.sidebar.radio(
    "Search by:",
    ["Address", "Coordinates"],
    help="Choose how to specify the site location"
)

location = None

if search_method == "Address":
    address = st.sidebar.text_input(
        "Enter address:",
        placeholder="e.g., Mumbai, India",
        help="Enter site address or place name"
    )
    
    if st.sidebar.button("🔍 Search Address", use_container_width=True):
        if address:
            with st.spinner("Geocoding address..."):
                location = location_selector.geocode_address(address)
                if location:
                    st.session_state.map_center = [location.latitude, location.longitude]
                    st.session_state.map_zoom = 16
                    st.sidebar.success(f"Found: {location.formatted_address}")
                else:
                    st.sidebar.error("Address not found. Please try a different search.")
        else:
            st.sidebar.warning("Please enter an address to search.")

else:  # Coordinates
    col1, col2 = st.sidebar.columns(2)
    with col1:
        latitude = st.number_input(
            "Latitude:",
            min_value=-90.0,
            max_value=90.0,
            value=st.session_state.map_center[0],
            format="%.6f",
            help="Latitude in decimal degrees"
        )
    with col2:
        longitude = st.number_input(
            "Longitude:",
            min_value=-180.0,
            max_value=180.0,
            value=st.session_state.map_center[1],
            format="%.6f",
            help="Longitude in decimal degrees"
        )
    
    if st.sidebar.button("📍 Go to Location", use_container_width=True):
        location = location_selector.reverse_geocode(latitude, longitude)
        if location:
            st.session_state.map_center = [latitude, longitude]
            st.session_state.map_zoom = 16
            if location.formatted_address:
                st.sidebar.success(f"Location: {location.formatted_address}")

st.sidebar.markdown("---")

# Drawing instructions
st.sidebar.subheader("2. Draw Boundary")
st.sidebar.markdown(
    """
    **Instructions:**
    1. Use drawing tools on map
    2. Draw site boundary
    3. Click "Process Boundary" below
    """
)

# Area unit selection
st.sidebar.subheader("3. Measurement Units")
selected_unit = st.sidebar.selectbox(
    "Display unit:",
    AREA_UNITS,
    index=AREA_UNITS.index(st.session_state.selected_unit),
    help="Unit for area measurements"
)
st.session_state.selected_unit = selected_unit

# Setback controls
st.sidebar.markdown("---")
st.sidebar.subheader("4. Setback Boundary")
setback_distance = st.sidebar.slider(
    "Setback distance (meters):",
    min_value=float(ValidationLimits.MIN_SETBACK_M),
    max_value=float(ValidationLimits.MAX_SETBACK_M),
    value=float(ValidationLimits.DEFAULT_SETBACK_M),
    step=0.5,
    help="Distance to offset boundary inward"
)

# Sector controls
st.sidebar.markdown("---")
st.sidebar.subheader("5. Sector Division")
num_sectors = st.sidebar.slider(
    "Number of sectors:",
    min_value=1,
    max_value=10,
    value=1,
    help="Divide site into multiple sectors"
)

# Main map area
st.subheader("Interactive Map")

# Create Folium map
m = folium.Map(
    location=st.session_state.map_center,
    zoom_start=st.session_state.map_zoom,
    tiles="OpenStreetMap",
)

# Add satellite layer toggle
folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    attr="Esri",
    name="Satellite",
    overlay=False,
    control=True,
).add_to(m)

folium.LayerControl().add_to(m)

# Add drawing tools
draw = plugins.Draw(
    export=True,
    draw_options={
        "polyline": False,
        "polygon": {"allowIntersection": False},
        "circle": False,
        "rectangle": True,
        "marker": False,
        "circlemarker": False,
    },
)
draw.add_to(m)

# Add measurement tool
plugins.MeasureControl(position="topleft", primary_length_unit="meters").add_to(m)

# Add fullscreen option
plugins.Fullscreen().add_to(m)

# Display existing boundary if available
if st.session_state.drawn_boundary:
    folium.GeoJson(
        st.session_state.drawn_boundary,
        style_function=lambda x: {
            "fillColor": MapColors.SITE_BOUNDARY,
            "color": MapColors.SITE_BOUNDARY,
            "weight": 3,
            "fillOpacity": 0.3,
        },
        name="Site Boundary",
    ).add_to(m)

# Display setback boundary if available
if st.session_state.setback_boundary:
    folium.GeoJson(
        st.session_state.setback_boundary,
        style_function=lambda x: {
            "fillColor": MapColors.SETBACK_BOUNDARY,
            "color": MapColors.SETBACK_BOUNDARY,
            "weight": 2,
            "fillOpacity": 0.2,
        },
        name="Setback Boundary",
    ).add_to(m)

# Display sectors if available
if st.session_state.sectors:
    for i, sector in enumerate(st.session_state.sectors):
        folium.GeoJson(
            sector,
            style_function=lambda x: {
                "fillColor": MapColors.SECTOR,
                "color": MapColors.SECTOR,
                "weight": 2,
                "fillOpacity": 0.1,
            },
            name=f"Sector {i+1}",
        ).add_to(m)

# Render map
map_data = st_folium(m, width=None, height=600, returned_objects=["all_drawings"])

# Process drawn boundary
if map_data and map_data.get("all_drawings"):
    drawings = map_data["all_drawings"]
    
    if drawings and len(drawings) > 0:
        # Get the last drawn feature
        last_drawing = drawings[-1]
        
        if last_drawing["geometry"]["type"] in ["Polygon", "Rectangle"]:
            coords = last_drawing["geometry"]["coordinates"][0]
            
            # Button to process boundary
            if st.button("✅ Process Boundary", use_container_width=True, type="primary"):
                # Validate and process the boundary
                is_valid, error_msg, polygon = BoundaryTools.validate_polygon(coords)
                
                if is_valid:
                    # Store boundary in session state
                    st.session_state.drawn_boundary = BoundaryTools.to_geojson(polygon)
                    
                    # Calculate setback if requested
                    if setback_distance > 0:
                        setback_poly = BoundaryTools.create_setback_boundary(
                            polygon, setback_distance
                        )
                        if setback_poly:
                            st.session_state.setback_boundary = BoundaryTools.to_geojson(
                                setback_poly
                            )
                        else:
                            st.warning("Setback distance too large for site boundary.")
                            st.session_state.setback_boundary = None
                    else:
                        st.session_state.setback_boundary = None
                    
                    # Split into sectors if requested
                    if num_sectors > 1:
                        sectors = BoundaryTools.split_into_sectors(polygon, num_sectors)
                        st.session_state.sectors = [
                            BoundaryTools.to_geojson(s) for s in sectors
                        ]
                    else:
                        st.session_state.sectors = []
                    
                    st.success("Boundary processed successfully!")
                    st.rerun()
                else:
                    st.error(f"Invalid boundary: {error_msg}")

# Display results
if st.session_state.drawn_boundary:
    st.markdown("---")
    st.subheader("📊 Site Analysis")
    
    # Parse polygon from stored GeoJSON
    polygon = BoundaryTools.from_geojson(st.session_state.drawn_boundary)
    
    if polygon:
        # Initialize calculator
        calculator = AreaCalculator(default_unit=selected_unit)
        
        # Calculate main boundary area
        area_measurement = calculator.calculate_polygon_area(polygon, selected_unit)
        perimeter_m = BoundaryTools.calculate_perimeter(polygon)
        centroid = BoundaryTools.get_centroid(polygon)
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Site Area",
                area_measurement.format(),
                help="Total site area"
            )
        
        with col2:
            st.metric(
                "Perimeter",
                f"{perimeter_m:,.2f} m",
                help="Site perimeter length"
            )
        
        with col3:
            st.metric(
                "Centroid Lat",
                f"{centroid[0]:.6f}",
                help="Centroid latitude"
            )
        
        with col4:
            st.metric(
                "Centroid Lon",
                f"{centroid[1]:.6f}",
                help="Centroid longitude"
            )
        
        # Area in all units
        with st.expander("📏 Area in All Units"):
            all_units = calculator.calculate_all_units(area_measurement.area_sqm)
            
            cols = st.columns(4)
            for i, (unit, data) in enumerate(all_units.items()):
                with cols[i % 4]:
                    st.markdown(
                        f"**{data['unit_name']}**  \n{data['formatted']}"
                    )
        
        # Setback analysis
        if st.session_state.setback_boundary:
            st.markdown("### Setback Boundary Analysis")
            
            setback_poly = BoundaryTools.from_geojson(st.session_state.setback_boundary)
            if setback_poly:
                setback_analysis = calculator.calculate_setback_area_loss(
                    polygon, setback_poly, selected_unit
                )
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric(
                        "Original Area",
                        format_area(setback_analysis["original_area_sqm"], selected_unit),
                    )
                
                with col2:
                    st.metric(
                        "Setback Area",
                        format_area(setback_analysis["setback_area_sqm"], selected_unit),
                    )
                
                with col3:
                    st.metric(
                        "Lost Area",
                        format_area(setback_analysis["lost_area"] * AREA_UNITS.index(selected_unit), selected_unit),
                    )
                
                with col4:
                    st.metric(
                        "Area Loss",
                        f"{setback_analysis['percentage_loss']:.2f}%",
                    )
        
        # Sector analysis
        if st.session_state.sectors and len(st.session_state.sectors) > 1:
            st.markdown("### Sector Distribution")
            
            sector_polys = [
                BoundaryTools.from_geojson(s) for s in st.session_state.sectors
            ]
            sector_polys = [p for p in sector_polys if p is not None]
            
            if sector_polys:
                sector_data = calculator.calculate_sector_distribution(
                    sector_polys, selected_unit
                )
                
                # Display as table
                df = pd.DataFrame(sector_data)
                df["Sector"] = df["sector_index"] + 1
                df["Area"] = df["area"].apply(lambda x: f"{x:,.2f}")
                df["Percentage"] = df["percentage"].apply(lambda x: f"{x:.2f}%")
                
                st.dataframe(
                    df[["Sector", "Area", "Percentage"]],
                    hide_index=True,
                    use_container_width=True,
                )
        
        # Export options
        st.markdown("---")
        st.subheader("💾 Export Data")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Export GeoJSON
            geojson_data = BoundaryTools.to_geojson(
                polygon,
                properties={
                    "name": "Site Boundary",
                    "area_sqm": area_measurement.area_sqm,
                    "perimeter_m": perimeter_m,
                }
            )
            
            st.download_button(
                "📄 Download GeoJSON",
                data=json.dumps(geojson_data, indent=2),
                file_name="site_boundary.geojson",
                mime="application/json",
                use_container_width=True,
            )
        
        with col2:
            # Export KML
            kml_data = BoundaryTools.to_kml(polygon, "Site Boundary")
            if kml_data:
                st.download_button(
                    "🗺️ Download KML",
                    data=kml_data,
                    file_name="site_boundary.kml",
                    mime="application/vnd.google-earth.kml+xml",
                    use_container_width=True,
                )
        
        with col3:
            # Export CSV
            csv_data = pd.DataFrame([{
                "latitude": centroid[0],
                "longitude": centroid[1],
                "area_sqm": area_measurement.area_sqm,
                "perimeter_m": perimeter_m,
                "unit": selected_unit,
                "area_in_unit": area_measurement.area_in_unit,
            }])
            
            st.download_button(
                "📊 Download CSV",
                data=csv_data.to_csv(index=False),
                file_name="site_data.csv",
                mime="text/csv",
                use_container_width=True,
            )
        
        with col4:
            # Save to database
            if st.button("💾 Save to Database", use_container_width=True):
                try:
                    db = get_database()
                    
                    # Create site record
                    site = db.create_site(
                        name=f"Site_{centroid[0]:.4f}_{centroid[1]:.4f}",
                        latitude=centroid[0],
                        longitude=centroid[1],
                        area_sqm=area_measurement.area_sqm,
                        address=location.formatted_address if location else None,
                    )
                    
                    # Save main boundary
                    db.create_boundary(
                        site_id=site.id,
                        geometry=geojson_data["geometry"],
                        boundary_type="main",
                        area_sqm=area_measurement.area_sqm,
                        perimeter_m=perimeter_m,
                    )
                    
                    # Save setback if exists
                    if st.session_state.setback_boundary:
                        db.create_boundary(
                            site_id=site.id,
                            geometry=st.session_state.setback_boundary["geometry"],
                            boundary_type="setback",
                        )
                    
                    # Save sectors if exist
                    if st.session_state.sectors:
                        for i, sector_geojson in enumerate(st.session_state.sectors):
                            sector_poly = BoundaryTools.from_geojson(sector_geojson)
                            if sector_poly:
                                sector_area = BoundaryTools.calculate_area(sector_poly)
                                db.create_sector(
                                    site_id=site.id,
                                    name=f"Sector {i+1}",
                                    geometry=sector_geojson["geometry"],
                                    area_sqm=sector_area,
                                    sector_index=i,
                                )
                    
                    st.success(f"✅ Site saved to database (ID: {site.id})")
                    
                except Exception as e:
                    st.error(f"Error saving to database: {e}")

# Help section
with st.sidebar.expander("ℹ️ Help & Tips"):
    st.markdown(
        """
        **Quick Start:**
        1. Search for a location
        2. Draw boundary on map
        3. Click "Process Boundary"
        4. View analysis results
        5. Export or save data
        
        **Drawing Tools:**
        - Polygon: Click points to draw
        - Rectangle: Click and drag
        - Delete: Click trash icon
        
        **Units:**
        - m²: Square meters
        - ft²: Square feet
        - acres: Acres
        - ha: Hectares
        """
    )
