"""
Solar Potential Analysis Page

Comprehensive solar potential analysis including:
- Google Solar API integration
- Solar irradiation calculation
- Generation estimation
- Tilt optimization
- Degradation modeling
- 8760-hour generation profiles
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import sys
from pathlib import Path

# Add modules to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from modules.solar_potential import (
    GoogleSolarAPI,
    IrradiationCalculator,
    GenerationEstimator,
    PVLibIntegration,
    TiltOptimizer,
    DegradationModel
)
from modules.solar_potential.generation_estimator import (
    SystemParameters,
    LossParameters,
    GenerationResult
)

# Page config
st.set_page_config(
    page_title="Solar Potential Analysis",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Solar Potential Analysis")
st.markdown("Comprehensive solar generation modeling with advanced loss calculations")

# Sidebar configuration
st.sidebar.header("Configuration")

# Analysis mode
analysis_mode = st.sidebar.selectbox(
    "Analysis Mode",
    ["Quick Analysis", "Detailed Simulation", "Google Solar API", "Custom Weather Data"]
)

# Site information
st.sidebar.subheader("Site Information")
col1, col2 = st.sidebar.columns(2)
with col1:
    latitude = st.number_input("Latitude", value=23.0258, format="%.4f")
    longitude = st.number_input("Longitude", value=72.5873, format="%.4f")
with col2:
    altitude = st.number_input("Altitude (m)", value=0.0, step=10.0)
    timezone = st.selectbox("Timezone", ["Asia/Kolkata", "UTC", "America/New_York"])

# System parameters
st.sidebar.subheader("System Parameters")
dc_capacity = st.sidebar.number_input("DC Capacity (kW)", value=1000.0, step=10.0)
ac_capacity = st.sidebar.number_input("AC Capacity (kW)", value=950.0, step=10.0)
dc_ac_ratio = dc_capacity / ac_capacity if ac_capacity > 0 else 1.05
st.sidebar.info(f"DC/AC Ratio: {dc_ac_ratio:.2f}")

# Module parameters
module_type = st.sidebar.selectbox(
    "Module Type",
    ["mono_si", "poly_si", "perc", "bifacial", "cdte", "thin_film"]
)
module_efficiency = st.sidebar.slider("Module Efficiency (%)", 15.0, 25.0, 20.0, 0.5) / 100
inverter_efficiency = st.sidebar.slider("Inverter Efficiency (%)", 90.0, 99.0, 98.0, 0.5) / 100

# Tilt and azimuth
st.sidebar.subheader("Array Configuration")
optimize_tilt = st.sidebar.checkbox("Optimize Tilt Angle", value=True)

if optimize_tilt:
    tilt_optimizer = TiltOptimizer(latitude=latitude, longitude=longitude)
    suggested_tilt = tilt_optimizer.calculate_optimal_tilt_simple('annual')
    surface_tilt = st.sidebar.slider(
        "Surface Tilt (°)",
        0.0, 90.0,
        float(suggested_tilt),
        1.0
    )
else:
    surface_tilt = st.sidebar.slider("Surface Tilt (°)", 0.0, 90.0, 20.0, 1.0)

optimize_azimuth = st.sidebar.checkbox("Optimize Azimuth", value=True)
if optimize_azimuth:
    tilt_optimizer = TiltOptimizer(latitude=latitude, longitude=longitude)
    suggested_azimuth = tilt_optimizer.calculate_optimal_azimuth()
    surface_azimuth = st.sidebar.slider(
        "Surface Azimuth (°)",
        0.0, 360.0,
        float(suggested_azimuth),
        1.0
    )
else:
    surface_azimuth = st.sidebar.slider("Surface Azimuth (°)", 0.0, 360.0, 180.0, 1.0)

# Loss parameters
with st.sidebar.expander("Loss Parameters", expanded=False):
    st.markdown("### DC Losses")
    soiling_loss = st.slider("Soiling Loss (%)", 0.0, 10.0, 2.0, 0.1) / 100
    shading_loss = st.slider("Shading Loss (%)", 0.0, 20.0, 3.0, 0.5) / 100
    mismatch_loss = st.slider("Mismatch Loss (%)", 0.0, 5.0, 2.0, 0.1) / 100
    dc_wiring_loss = st.slider("DC Wiring Loss (%)", 0.0, 5.0, 2.0, 0.1) / 100
    lid_loss = st.slider("LID Loss (%)", 0.0, 5.0, 2.0, 0.1) / 100

    st.markdown("### AC Losses")
    ac_wiring_loss = st.slider("AC Wiring Loss (%)", 0.0, 5.0, 1.0, 0.1) / 100
    transformer_loss = st.slider("Transformer Loss (%)", 0.0, 3.0, 1.0, 0.1) / 100
    availability_loss = st.slider("Availability Loss (%)", 0.0, 5.0, 2.0, 0.1) / 100

# Main content
tabs = st.tabs([
    "📊 Overview",
    "🌞 Solar Resource",
    "⚡ Generation Estimate",
    "📉 Degradation",
    "📈 8760 Profile",
    "🎯 Optimization"
])

# Tab 1: Overview
with tabs[0]:
    st.header("Solar Potential Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Site Latitude", f"{latitude:.4f}°")
        st.metric("Site Longitude", f"{longitude:.4f}°")
        st.metric("Altitude", f"{altitude:.0f} m")

    with col2:
        st.metric("DC Capacity", f"{dc_capacity:.0f} kW")
        st.metric("AC Capacity", f"{ac_capacity:.0f} kW")
        st.metric("DC/AC Ratio", f"{dc_ac_ratio:.2f}")

    with col3:
        st.metric("Surface Tilt", f"{surface_tilt:.1f}°")
        st.metric("Surface Azimuth", f"{surface_azimuth:.1f}°")
        st.metric("Module Efficiency", f"{module_efficiency*100:.1f}%")

    # Quick calculation
    st.subheader("Quick Resource Estimate")

    # Simplified irradiation estimate based on latitude
    # Rough approximation: GHI ranges from 1200-2200 kWh/m²/year
    estimated_ghi = 1800 - abs(latitude) * 5  # Simple model
    estimated_poa = estimated_ghi * (1 + surface_tilt / 90 * 0.15)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Est. GHI", f"{estimated_ghi:.0f} kWh/m²/yr")
    with col2:
        st.metric("Est. POA", f"{estimated_poa:.0f} kWh/m²/yr")
    with col3:
        psh = estimated_poa / 365
        st.metric("Peak Sun Hours", f"{psh:.1f} hrs/day")
    with col4:
        sunshine_days = int(estimated_ghi / 5)
        st.metric("Sunshine Days", f"{sunshine_days} days/yr")

    # Quick generation estimate
    st.subheader("Quick Generation Estimate")

    # Simple calculation
    specific_yield = estimated_poa * module_efficiency * 0.75  # 75% PR
    annual_generation = dc_capacity * specific_yield

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Specific Yield", f"{specific_yield:.0f} kWh/kWp/yr")
    with col2:
        st.metric("Annual Generation", f"{annual_generation:,.0f} kWh/yr")
    with col3:
        capacity_factor = (annual_generation / (ac_capacity * 8760)) * 100
        st.metric("Capacity Factor", f"{capacity_factor:.1f}%")

    st.info("📌 Use other tabs for detailed analysis with actual weather data")

# Tab 2: Solar Resource
with tabs[1]:
    st.header("🌞 Solar Resource Analysis")

    if analysis_mode == "Google Solar API":
        st.subheader("Google Solar API")

        api_key = st.text_input("Google Solar API Key", type="password")

        if st.button("Fetch Solar Data") and api_key:
            try:
                with st.spinner("Fetching data from Google Solar API..."):
                    google_api = GoogleSolarAPI(api_key=api_key)
                    insights = google_api.get_building_insights(
                        latitude=latitude,
                        longitude=longitude
                    )

                    if insights:
                        solar_data = google_api.parse_solar_potential(insights)

                        st.success("✅ Solar data retrieved successfully!")

                        # Display results
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric(
                                "Max Array Area",
                                f"{solar_data.max_array_area_meters2:.0f} m²"
                            )
                        with col2:
                            st.metric(
                                "Max Panels",
                                f"{solar_data.max_array_panels_count}"
                            )
                        with col3:
                            st.metric(
                                "Max Sunshine Hours",
                                f"{solar_data.max_sunshine_hours_per_year:.0f} hrs/yr"
                            )

                        # Roof segments
                        if solar_data.roof_segments:
                            st.subheader("Roof Segments")
                            roof_df = pd.DataFrame([
                                {
                                    'Pitch (°)': seg.pitch_degrees,
                                    'Azimuth (°)': seg.azimuth_degrees,
                                    'Area (m²)': seg.area_meters2,
                                    'Latitude': seg.center_latitude,
                                    'Longitude': seg.center_longitude
                                }
                                for seg in solar_data.roof_segments
                            ])
                            st.dataframe(roof_df, use_container_width=True)

                        # Panel configurations
                        if solar_data.panel_configs:
                            st.subheader("Panel Configurations")
                            config_df = pd.DataFrame([
                                {
                                    'Panels': cfg.panels_count,
                                    'Annual Energy (kWh)': f"{cfg.yearly_energy_dc_kwh:,.0f}",
                                    'Panel Capacity (W)': cfg.panel_capacity_watts,
                                    'Lifetime (years)': cfg.panel_lifetime_years
                                }
                                for cfg in solar_data.panel_configs[:5]  # Top 5
                            ])
                            st.dataframe(config_df, use_container_width=True)

                    else:
                        st.error("❌ No solar data available for this location")

            except Exception as e:
                st.error(f"Error fetching Google Solar data: {str(e)}")

    else:
        st.info("Select 'Google Solar API' mode to use this feature")

    # Irradiation calculator
    st.subheader("Solar Irradiation Calculator")

    calc = IrradiationCalculator(
        latitude=latitude,
        longitude=longitude,
        altitude=altitude
    )

    # Sample calculation
    annual_ghi = estimated_ghi
    st.metric("Annual GHI", f"{annual_ghi:.0f} kWh/m²/year")

    psh = calc.calculate_peak_sun_hours(annual_ghi)
    st.metric("Peak Sun Hours", f"{psh:.2f} hours/day")

    # Tilt factor
    tilt_factor = calc.calculate_tilt_factor(surface_tilt, latitude)
    st.metric("Tilt Factor", f"{tilt_factor:.3f}")

    annual_poa = annual_ghi * tilt_factor
    st.metric("Annual POA (estimated)", f"{annual_poa:.0f} kWh/m²/year")

# Tab 3: Generation Estimate
with tabs[2]:
    st.header("⚡ Generation Estimation")

    # Create system parameters
    system_params = SystemParameters(
        dc_capacity_kw=dc_capacity,
        ac_capacity_kw=ac_capacity,
        module_efficiency=module_efficiency,
        inverter_efficiency=inverter_efficiency,
        module_temp_coefficient=-0.004
    )

    loss_params = LossParameters(
        soiling_loss=soiling_loss,
        shading_loss=shading_loss,
        mismatch_loss=mismatch_loss,
        dc_wiring_loss=dc_wiring_loss,
        lid_loss=lid_loss,
        ac_wiring_loss=ac_wiring_loss,
        transformer_loss=transformer_loss,
        availability_loss=availability_loss
    )

    estimator = GenerationEstimator(
        system_params=system_params,
        loss_params=loss_params
    )

    # Display loss breakdown
    st.subheader("Loss Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### DC Losses")
        dc_combined = loss_params.get_combined_dc_losses() * 100
        st.metric("Combined DC Losses", f"{dc_combined:.2f}%")

        losses_dc = {
            "Soiling": soiling_loss * 100,
            "Shading": shading_loss * 100,
            "Mismatch": mismatch_loss * 100,
            "DC Wiring": dc_wiring_loss * 100,
            "LID": lid_loss * 100
        }
        for name, value in losses_dc.items():
            st.progress(min(value / 10, 1.0), text=f"{name}: {value:.1f}%")

    with col2:
        st.markdown("### AC Losses")
        ac_combined = loss_params.get_combined_ac_losses() * 100
        st.metric("Combined AC Losses", f"{ac_combined:.2f}%")

        losses_ac = {
            "Inverter": (1 - inverter_efficiency) * 100,
            "AC Wiring": ac_wiring_loss * 100,
            "Transformer": transformer_loss * 100,
            "Availability": availability_loss * 100
        }
        for name, value in losses_ac.items():
            st.progress(min(value / 10, 1.0), text=f"{name}: {value:.1f}%")

    # Generation estimate
    st.subheader("Generation Estimate")

    # Simple calculation
    annual_poa_simple = estimated_poa
    theoretical_dc = annual_poa_simple * dc_capacity
    dc_after_losses = theoretical_dc * (1 - dc_combined / 100)
    ac_final = dc_after_losses * inverter_efficiency * (1 - ac_combined / 100)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Theoretical Max", f"{theoretical_dc:,.0f} kWh")
    with col2:
        st.metric("DC Generation", f"{dc_after_losses:,.0f} kWh")
    with col3:
        st.metric("AC Generation", f"{ac_final:,.0f} kWh")
    with col4:
        pr = (ac_final / theoretical_dc) * 100 if theoretical_dc > 0 else 0
        st.metric("Performance Ratio", f"{pr:.1f}%")

    # Uncertainty analysis
    st.subheader("Uncertainty Analysis")

    uncertainty = estimator.estimate_uncertainty_ranges(
        annual_ac_kwh=ac_final,
        weather_uncertainty=0.05,
        model_uncertainty=0.03,
        degradation_uncertainty=0.02
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("P99 (Very Conservative)", f"{uncertainty['P99']:,.0f} kWh")
    with col2:
        st.metric("P90 (Conservative)", f"{uncertainty['P90']:,.0f} kWh")
    with col3:
        st.metric("P50 (Expected)", f"{uncertainty['P50']:,.0f} kWh")
    with col4:
        st.metric("P10 (Optimistic)", f"{uncertainty['P10']:,.0f} kWh")

    st.info(f"Total Uncertainty: ±{uncertainty['uncertainty_pct']:.1f}%")

# Tab 4: Degradation
with tabs[3]:
    st.header("📉 Degradation Modeling")

    # Degradation parameters
    col1, col2 = st.columns(2)
    with col1:
        deg_rate = st.selectbox(
            "Degradation Rate",
            ["0.3%/year (Optimistic)", "0.5%/year (Typical)", "0.7%/year (Conservative)", "1.0%/year (Poor)", "Custom"]
        )
        if deg_rate == "Custom":
            custom_rate = st.slider("Custom Rate (%/year)", 0.1, 2.0, 0.5, 0.1) / 100
        else:
            rate_map = {
                "0.3%/year (Optimistic)": 0.003,
                "0.5%/year (Typical)": 0.005,
                "0.7%/year (Conservative)": 0.007,
                "1.0%/year (Poor)": 0.010
            }
            custom_rate = rate_map[deg_rate]

    with col2:
        lifetime_years = st.slider("System Lifetime (years)", 10, 30, 25, 1)
        first_year_lid = st.slider("First Year LID (%)", 0.0, 5.0, 2.0, 0.1) / 100

    # Create degradation model
    deg_model = DegradationModel(
        annual_degradation_rate=custom_rate,
        module_type=module_type
    )

    # Project degradation
    projection = deg_model.project_energy_with_degradation(
        first_year_energy_kwh=ac_final,
        years=lifetime_years,
        model_type='linear',
        first_year_lid=first_year_lid
    )

    # Display results
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Lifetime Energy", f"{projection['cumulative_energy_kwh'].iloc[-1]:,.0f} kWh")
    with col2:
        st.metric("Average Annual", f"{projection['annual_energy_kwh'].mean():,.0f} kWh")
    with col3:
        st.metric("Final Capacity", f"{projection['capacity_pct'].iloc[-1]:.1f}%")

    # Chart
    st.subheader("25-Year Energy Projection")

    import plotly.graph_objects as go

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=projection['year'],
        y=projection['annual_energy_kwh'],
        mode='lines',
        name='Annual Energy',
        line=dict(color='#1f77b4', width=2)
    ))

    fig.add_trace(go.Scatter(
        x=projection['year'],
        y=projection['capacity_pct'],
        mode='lines',
        name='Capacity %',
        yaxis='y2',
        line=dict(color='#ff7f0e', width=2, dash='dash')
    ))

    fig.update_layout(
        xaxis_title="Year",
        yaxis_title="Annual Energy (kWh)",
        yaxis2=dict(
            title="Capacity (%)",
            overlaying='y',
            side='right'
        ),
        hovermode='x unified',
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

    # Data table
    with st.expander("View Degradation Data"):
        st.dataframe(
            projection.style.format({
                'capacity_pct': '{:.2f}%',
                'degradation_pct': '{:.2f}%',
                'annual_energy_kwh': '{:,.0f}',
                'cumulative_energy_kwh': '{:,.0f}'
            }),
            use_container_width=True
        )

# Tab 5: 8760 Profile
with tabs[4]:
    st.header("📈 8760-Hour Generation Profile")

    st.info("💡 Upload weather data or use integrated weather API (Session 4) for detailed hourly simulation")

    # File uploader for weather data
    uploaded_file = st.file_uploader(
        "Upload TMY3/CSV Weather Data",
        type=['csv'],
        help="CSV with columns: timestamp, ghi, dni, dhi, temp_air, wind_speed"
    )

    if uploaded_file:
        try:
            weather_df = pd.read_csv(uploaded_file)
            weather_df['timestamp'] = pd.to_datetime(weather_df['timestamp'])
            weather_df = weather_df.set_index('timestamp')

            st.success(f"✅ Loaded {len(weather_df)} hours of weather data")

            # Run simulation
            if st.button("Run 8760 Simulation", type="primary"):
                with st.spinner("Running hourly simulation..."):
                    try:
                        result = estimator.estimate_generation_from_weather(
                            weather_data=weather_df,
                            surface_tilt=surface_tilt,
                            surface_azimuth=surface_azimuth,
                            latitude=latitude,
                            longitude=longitude,
                            timezone=timezone
                        )

                        # Display results
                        st.success("✅ Simulation complete!")

                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Annual AC Energy", f"{result.annual_ac_energy_kwh:,.0f} kWh")
                        with col2:
                            st.metric("Capacity Factor", f"{result.capacity_factor:.2f}%")
                        with col3:
                            st.metric("Performance Ratio", f"{result.performance_ratio:.2f}%")
                        with col4:
                            st.metric("Specific Yield", f"{result.specific_yield_kwh_kwp:.0f} kWh/kWp")

                        # Monthly profile
                        if result.monthly_profile is not None:
                            st.subheader("Monthly Generation Profile")

                            fig = go.Figure()
                            fig.add_trace(go.Bar(
                                x=result.monthly_profile['month'],
                                y=result.monthly_profile['ac_energy_kwh'],
                                name='AC Energy',
                                marker_color='#1f77b4'
                            ))

                            fig.update_layout(
                                xaxis_title="Month",
                                yaxis_title="Energy (kWh)",
                                height=300
                            )

                            st.plotly_chart(fig, use_container_width=True)

                        # Download button
                        if result.hourly_profile is not None:
                            csv = result.hourly_profile.to_csv(index=False)
                            st.download_button(
                                label="📥 Download 8760 Profile CSV",
                                data=csv,
                                file_name=f"8760_profile_{datetime.now().strftime('%Y%m%d')}.csv",
                                mime="text/csv"
                            )

                    except ImportError:
                        st.error("❌ PVLIB not installed. Install with: pip install pvlib")
                    except Exception as e:
                        st.error(f"Error running simulation: {str(e)}")

        except Exception as e:
            st.error(f"Error loading weather data: {str(e)}")

    else:
        st.warning("📂 Please upload weather data to generate 8760-hour profile")

# Tab 6: Optimization
with tabs[5]:
    st.header("🎯 Tilt & Azimuth Optimization")

    optimizer = TiltOptimizer(latitude=latitude, longitude=longitude)

    # Simple optimization
    st.subheader("Rule-of-Thumb Optimization")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### Annual")
        annual_tilt = optimizer.calculate_optimal_tilt_simple('annual')
        st.metric("Optimal Tilt", f"{annual_tilt:.1f}°")

    with col2:
        st.markdown("### Summer")
        summer_tilt = optimizer.calculate_optimal_tilt_simple('summer')
        st.metric("Optimal Tilt", f"{summer_tilt:.1f}°")

    with col3:
        st.markdown("### Winter")
        winter_tilt = optimizer.calculate_optimal_tilt_simple('winter')
        st.metric("Optimal Tilt", f"{winter_tilt:.1f}°")

    # Optimal azimuth
    st.subheader("Optimal Azimuth")
    optimal_az = optimizer.calculate_optimal_azimuth()
    st.metric("Optimal Azimuth", f"{optimal_az:.0f}° ({'South' if optimal_az == 180 else 'North'})")

    # Current configuration recommendation
    st.subheader("Current Configuration Analysis")

    recommendation = optimizer.recommend_tilt_for_constraints(
        min_tilt=0,
        max_tilt=90,
        optimization_goal='annual'
    )

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Current Tilt", f"{surface_tilt:.1f}°")
        st.metric("Optimal Tilt", f"{recommendation['optimal_tilt']:.1f}°")
    with col2:
        st.metric("Deviation", f"{recommendation['deviation_degrees']:.1f}°")
        st.metric("Est. Loss", f"{recommendation['estimated_generation_loss_pct']:.2f}%")

    st.info(f"💡 {recommendation['rationale']}")

    # Tracker benefit
    st.subheader("Tracking System Benefit")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Single-Axis Tracking")
        single_axis = optimizer.calculate_tracker_benefit(
            fixed_generation_kwh=ac_final,
            latitude=latitude,
            tracker_type='single_axis'
        )
        st.metric("Additional Generation", f"+{single_axis['additional_generation_kwh']:,.0f} kWh")
        st.metric("Gain", f"+{single_axis['gain_percentage']:.1f}%")

    with col2:
        st.markdown("### Dual-Axis Tracking")
        dual_axis = optimizer.calculate_tracker_benefit(
            fixed_generation_kwh=ac_final,
            latitude=latitude,
            tracker_type='dual_axis'
        )
        st.metric("Additional Generation", f"+{dual_axis['additional_generation_kwh']:,.0f} kWh")
        st.metric("Gain", f"+{dual_axis['gain_percentage']:.1f}%")

# Footer
st.markdown("---")
st.markdown("""
**Solar Potential Analysis Module** | Powered by PVLIB, Google Solar API
📊 Integration Points: Session 1 (Site Boundary) | Session 2 (Shadow Analysis) | Session 4 (Weather Data) → Session 8 (Financial Model)
""")
