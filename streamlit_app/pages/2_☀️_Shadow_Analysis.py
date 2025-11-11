"""
Shadow Analysis Page for Solar PV Financial Platform

Provides comprehensive shadow analysis interface including:
- Building/obstruction data input
- Sun path visualization
- Shadow polygon calculation
- 3D visualization
- IEC 61724 shading coefficient calculation
- Generation impact estimation
"""

import streamlit as st
import pandas as pd
import geopandas as gpd
from datetime import datetime, timedelta
import json
from pathlib import Path
import sys

# Add modules to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from modules.shadow_analysis import (
    SunPathCalculator,
    ShadowPolygonCalculator,
    ShadingCoefficientCalculator,
    PyBDShadowIntegration,
    ShadowVisualization
)
from shapely.geometry import Polygon, box

# Page configuration
st.set_page_config(
    page_title="Shadow Analysis",
    page_icon="☀️",
    layout="wide"
)

# Title
st.title("☀️ Shadow Analysis System")
st.markdown("""
Comprehensive shadow analysis for solar PV installations using advanced 3D shadow casting,
sun path calculations, and IEC 61724 standard shading coefficient methodology.
""")

# Initialize session state
if 'shadow_results' not in st.session_state:
    st.session_state.shadow_results = None

# Sidebar - Configuration
st.sidebar.header("Configuration")

# Location settings
st.sidebar.subheader("Site Location")
latitude = st.sidebar.number_input("Latitude", value=28.6139, format="%.4f")
longitude = st.sidebar.number_input("Longitude", value=77.2090, format="%.4f")
altitude = st.sidebar.number_input("Altitude (m)", value=0.0, format="%.1f")
timezone = st.sidebar.text_input("Timezone", value="Asia/Kolkata")

# Date range selection
st.sidebar.subheader("Analysis Period")
analysis_type = st.sidebar.selectbox(
    "Analysis Type",
    ["Single Day", "Multiple Days", "Seasonal", "Worst Case Analysis"]
)

if analysis_type == "Single Day":
    analysis_date = st.sidebar.date_input(
        "Select Date",
        value=datetime.now().date()
    )
    time_freq = st.sidebar.selectbox(
        "Time Resolution",
        ["15min", "30min", "1H"],
        index=2
    )
elif analysis_type == "Multiple Days":
    start_date = st.sidebar.date_input(
        "Start Date",
        value=datetime.now().date()
    )
    end_date = st.sidebar.date_input(
        "End Date",
        value=(datetime.now() + timedelta(days=7)).date()
    )
    time_freq = st.sidebar.selectbox(
        "Time Resolution",
        ["1H", "2H", "3H"],
        index=0
    )
elif analysis_type == "Seasonal":
    year = st.sidebar.number_input("Year", value=datetime.now().year, min_value=2020, max_value=2030)
    months = st.sidebar.multiselect(
        "Select Months",
        list(range(1, 13)),
        default=[3, 6, 9, 12],
        format_func=lambda x: datetime(2000, x, 1).strftime('%B')
    )
    time_freq = st.sidebar.selectbox(
        "Time Resolution",
        ["1H", "2H"],
        index=0
    )
else:  # Worst Case Analysis
    start_date = st.sidebar.date_input(
        "Start Date",
        value=datetime.now().date()
    )
    end_date = st.sidebar.date_input(
        "End Date",
        value=(datetime.now() + timedelta(days=30)).date()
    )
    top_n = st.sidebar.number_input("Number of worst cases", value=10, min_value=1, max_value=50)

# Main content tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Input Data",
    "🌅 Sun Path",
    "🏢 Shadow Analysis",
    "📈 Results & Metrics",
    "📄 Reports"
])

# Tab 1: Input Data
with tab1:
    st.header("Input Data")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Building/Obstruction Data")

        # Option to upload or use sample data
        data_source = st.radio(
            "Data Source",
            ["Upload GeoJSON", "Use Sample Data", "Manual Entry"]
        )

        if data_source == "Upload GeoJSON":
            uploaded_file = st.file_uploader(
                "Upload Building Heights GeoJSON",
                type=['geojson', 'json']
            )

            if uploaded_file:
                buildings_data = gpd.read_file(uploaded_file)
                st.success(f"Loaded {len(buildings_data)} buildings")
                st.dataframe(buildings_data.head())
                st.session_state.buildings_gdf = buildings_data

        elif data_source == "Use Sample Data":
            sample_path = Path(__file__).parent.parent.parent / "data/sample_data/building_heights.geojson"
            if sample_path.exists():
                buildings_data = gpd.read_file(sample_path)
                st.success(f"Loaded {len(buildings_data)} sample buildings")
                st.dataframe(buildings_data.head())
                st.session_state.buildings_gdf = buildings_data
            else:
                st.warning("Sample data not found. Please create sample data first.")

        else:  # Manual Entry
            st.markdown("**Create Simple Building**")
            building_x = st.number_input("Center X coordinate", value=0.0)
            building_y = st.number_input("Center Y coordinate", value=0.0)
            building_width = st.number_input("Width (m)", value=20.0, min_value=1.0)
            building_length = st.number_input("Length (m)", value=30.0, min_value=1.0)
            building_height = st.number_input("Height (m)", value=15.0, min_value=1.0)

            if st.button("Create Building"):
                # Create rectangular building
                half_w = building_width / 2
                half_l = building_length / 2
                building_poly = box(
                    building_x - half_w,
                    building_y - half_l,
                    building_x + half_w,
                    building_y + half_l
                )

                buildings_data = gpd.GeoDataFrame(
                    {'height': [building_height]},
                    geometry=[building_poly],
                    crs='EPSG:4326'
                )
                st.session_state.buildings_gdf = buildings_data
                st.success("Building created!")

    with col2:
        st.subheader("PV Installation Area")

        pv_source = st.radio(
            "PV Area Source",
            ["Manual Entry", "Upload GeoJSON"]
        )

        if pv_source == "Manual Entry":
            st.markdown("**Define Rectangular PV Area**")
            pv_x = st.number_input("Center X coordinate (PV)", value=50.0)
            pv_y = st.number_input("Center Y coordinate (PV)", value=0.0)
            pv_width = st.number_input("Width (m) (PV)", value=40.0, min_value=1.0)
            pv_length = st.number_input("Length (m) (PV)", value=60.0, min_value=1.0)

            if st.button("Create PV Area"):
                half_w = pv_width / 2
                half_l = pv_length / 2
                pv_poly = box(
                    pv_x - half_w,
                    pv_y - half_l,
                    pv_x + half_w,
                    pv_y + half_l
                )
                st.session_state.pv_area = pv_poly
                st.success("PV area created!")
        else:
            pv_file = st.file_uploader("Upload PV Area GeoJSON", type=['geojson', 'json'])
            if pv_file:
                pv_gdf = gpd.read_file(pv_file)
                st.session_state.pv_area = pv_gdf.unary_union
                st.success("PV area loaded!")

    # System parameters
    st.subheader("System Parameters")
    col3, col4 = st.columns(2)
    with col3:
        system_capacity_kw = st.number_input("System Capacity (kW)", value=100.0, min_value=1.0)
    with col4:
        expected_generation_kwh = st.number_input(
            "Expected Annual Generation (kWh)",
            value=150000.0,
            min_value=1000.0
        )

    st.session_state.system_capacity_kw = system_capacity_kw
    st.session_state.expected_generation_kwh = expected_generation_kwh

# Tab 2: Sun Path
with tab2:
    st.header("Sun Path Visualization")

    if st.button("Calculate Sun Path", key="calc_sun_path"):
        with st.spinner("Calculating sun path..."):
            # Initialize calculator
            sun_calc = SunPathCalculator(latitude, longitude, altitude)

            if analysis_type == "Single Day":
                date_obj = datetime.combine(analysis_date, datetime.min.time())
                sun_path_df = sun_calc.calculate_sun_path_daily(date_obj, freq=time_freq)
                st.session_state.sun_path_df = sun_path_df

                # Display sunrise/sunset
                sunrise_sunset = sun_calc.find_sunrise_sunset(date_obj)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Sunrise", sunrise_sunset['sunrise'].strftime("%H:%M"))
                with col2:
                    st.metric("Sunset", sunrise_sunset['sunset'].strftime("%H:%M"))

            elif analysis_type == "Seasonal":
                sun_path_seasonal = sun_calc.calculate_sun_path_seasonal(
                    year,
                    months=months,
                    freq=time_freq
                )
                st.session_state.sun_path_seasonal = sun_path_seasonal

                # Show data for each month
                for month_name, df in sun_path_seasonal.items():
                    with st.expander(f"{month_name} - {len(df)} data points"):
                        st.dataframe(df.head())

            elif analysis_type == "Multiple Days":
                start_dt = datetime.combine(start_date, datetime.min.time())
                end_dt = datetime.combine(end_date, datetime.min.time())
                sun_path_df = sun_calc.calculate_sun_path_date_range(
                    start_dt,
                    end_dt,
                    freq=time_freq
                )
                st.session_state.sun_path_df = sun_path_df

            else:  # Worst Case
                start_dt = datetime.combine(start_date, datetime.min.time())
                end_dt = datetime.combine(end_date, datetime.min.time())
                worst_cases = sun_calc.find_worst_case_shadow_hours(
                    (start_dt, end_dt),
                    top_n=top_n
                )
                st.session_state.worst_cases = worst_cases

                st.subheader(f"Top {top_n} Worst Case Shadow Hours")
                worst_df = pd.DataFrame(worst_cases)
                st.dataframe(worst_df)

            st.success("Sun path calculated!")

    # Visualizations
    if 'sun_path_df' in st.session_state or 'sun_path_seasonal' in st.session_state:
        viz = ShadowVisualization()

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("3D Sun Path")
            if 'sun_path_df' in st.session_state:
                fig_3d = viz.plot_sun_path_3d(st.session_state.sun_path_df)
                st.plotly_chart(fig_3d, use_container_width=True)

        with col2:
            st.subheader("Polar Sun Path")
            if 'sun_path_seasonal' in st.session_state:
                fig_polar = viz.plot_sun_path_polar(st.session_state.sun_path_seasonal)
                st.plotly_chart(fig_polar, use_container_width=True)
            elif 'sun_path_df' in st.session_state:
                seasonal_single = {"Selected Period": st.session_state.sun_path_df}
                fig_polar = viz.plot_sun_path_polar(seasonal_single)
                st.plotly_chart(fig_polar, use_container_width=True)

# Tab 3: Shadow Analysis
with tab3:
    st.header("Shadow Analysis")

    if st.button("Run Shadow Analysis", key="run_shadow"):
        if 'buildings_gdf' not in st.session_state:
            st.error("Please input building data first!")
        elif 'pv_area' not in st.session_state:
            st.error("Please define PV area first!")
        elif 'sun_path_df' not in st.session_state and 'sun_path_seasonal' not in st.session_state:
            st.error("Please calculate sun path first!")
        else:
            with st.spinner("Running shadow analysis..."):
                buildings_gdf = st.session_state.buildings_gdf
                pv_area = st.session_state.pv_area

                # Initialize calculators
                shadow_calc = ShadowPolygonCalculator(crs=buildings_gdf.crs)
                shading_coeff_calc = ShadingCoefficientCalculator()
                viz = ShadowVisualization()

                # Run analysis based on type
                if 'sun_path_df' in st.session_state:
                    sun_path_df = st.session_state.sun_path_df

                    # Hourly shadow analysis
                    hourly_results = shadow_calc.analyze_hourly_shadows(
                        buildings_gdf,
                        pv_area,
                        sun_path_df
                    )
                    st.session_state.hourly_results = hourly_results

                    # Calculate shading coefficient
                    shading_metrics = shading_coeff_calc.calculate_time_weighted_shading_coefficient(
                        hourly_results
                    )
                    st.session_state.shading_metrics = shading_metrics

                    # Generate comprehensive report
                    report = shading_coeff_calc.generate_shading_report_iec61724(
                        hourly_results,
                        st.session_state.system_capacity_kw,
                        st.session_state.expected_generation_kwh
                    )
                    st.session_state.shadow_report = report

                st.success("Shadow analysis complete!")

    # Display results
    if 'hourly_results' in st.session_state:
        st.subheader("Shadow Analysis Results")

        # Key metrics
        metrics = st.session_state.shading_metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Shading Coefficient",
                f"{metrics['weighted_shading_coefficient']:.3f}"
            )
        with col2:
            st.metric(
                "Avg Shading Loss",
                f"{metrics['weighted_shading_loss_pct']:.1f}%"
            )
        with col3:
            hourly_df = st.session_state.hourly_results
            st.metric(
                "Max Shading",
                f"{hourly_df['shaded_percentage'].max():.1f}%"
            )
        with col4:
            st.metric(
                "Hours Analyzed",
                len(hourly_df)
            )

        # Visualizations
        viz = ShadowVisualization()

        st.subheader("Hourly Shadow Analysis")
        fig_hourly = viz.plot_hourly_shadow_analysis(st.session_state.hourly_results)
        st.plotly_chart(fig_hourly, use_container_width=True)

        # 3D Visualization
        st.subheader("3D Buildings and Shadows")
        # Take a sample timestamp
        sample_time = st.session_state.hourly_results.iloc[len(st.session_state.hourly_results)//2]
        timestamp = sample_time['timestamp']

        # Calculate shadow for this timestamp
        shadow_calc = ShadowPolygonCalculator(crs=st.session_state.buildings_gdf.crs)
        shadow_gdf = shadow_calc.create_shadow_polygons_batch(
            st.session_state.buildings_gdf,
            sample_time['sun_azimuth'],
            sample_time['sun_elevation']
        )

        fig_3d = viz.plot_3d_buildings_and_shadows(
            st.session_state.buildings_gdf,
            shadow_gdf,
            st.session_state.pv_area,
            title=f"Shadow at {timestamp}"
        )
        st.plotly_chart(fig_3d, use_container_width=True)

# Tab 4: Results & Metrics
with tab4:
    st.header("Results & Metrics")

    if 'shadow_report' in st.session_state:
        report = st.session_state.shadow_report

        st.subheader("IEC 61724 Shading Report")

        # Shading Coefficients
        st.markdown("### Shading Coefficients")
        coeff_df = pd.DataFrame([report['shading_coefficients']])
        st.dataframe(coeff_df)

        # Generation Impact
        st.markdown("### Generation Impact")
        gen_impact = report['generation_impact']

        viz = ShadowVisualization()
        fig_gen = viz.plot_generation_impact(gen_impact)
        st.plotly_chart(fig_gen, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            st.metric(
                "Expected Generation",
                f"{gen_impact['expected_generation_kwh']:,.0f} kWh"
            )
            st.metric(
                "Generation After Shading",
                f"{gen_impact['generation_after_shading_kwh']:,.0f} kWh"
            )
        with col2:
            st.metric(
                "Shading Loss",
                f"{gen_impact['shading_loss_kwh']:,.0f} kWh",
                delta=f"-{gen_impact['shading_loss_percentage']:.1f}%"
            )

        # Statistics
        st.markdown("### Analysis Statistics")
        stats_df = pd.DataFrame([report['statistics']])
        st.dataframe(stats_df)

    else:
        st.info("Run shadow analysis to see results and metrics.")

# Tab 5: Reports
with tab5:
    st.header("Export Reports")

    if 'shadow_report' in st.session_state:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("JSON Report")
            report_json = json.dumps(st.session_state.shadow_report, indent=2, default=str)
            st.download_button(
                label="Download JSON Report",
                data=report_json,
                file_name=f"shadow_analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

        with col2:
            st.subheader("CSV Data Export")
            if 'hourly_results' in st.session_state:
                csv_data = st.session_state.hourly_results.to_csv(index=False)
                st.download_button(
                    label="Download Hourly Data (CSV)",
                    data=csv_data,
                    file_name=f"shadow_hourly_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )

        # Display report
        st.subheader("Full Report")
        st.json(st.session_state.shadow_report)

    else:
        st.info("Generate shadow analysis results to export reports.")

# Footer
st.markdown("---")
st.markdown("""
**Shadow Analysis System** - Part of Solar PV Financial Platform
Using: pybdshadow, pvlib, IEC 61724 Standard
© 2024
""")
