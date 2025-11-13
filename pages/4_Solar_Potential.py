"""
Solar Potential Module
Calculate energy production estimates and system sizing
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime
from utils import solar_calculations, weather_data

st.set_page_config(page_title="Solar Potential", page_icon="⚡", layout="wide")

# Initialize session state if not already done
if 'project_data' not in st.session_state:
    st.session_state.project_data = {}
if 'site_survey' not in st.session_state:
    st.session_state.site_survey = {}
if 'shadow_analysis' not in st.session_state:
    st.session_state.shadow_analysis = {'obstacles': []}
if 'weather_data' not in st.session_state:
    st.session_state.weather_data = {}
if 'solar_potential' not in st.session_state:
    st.session_state.solar_potential = {}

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
    .big-metric {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B35;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>⚡ Solar Potential Analysis</h1>
    <p>Calculate energy production estimates and optimize system sizing</p>
</div>
""", unsafe_allow_html=True)

# Check prerequisites
if not st.session_state.site_survey.get('completed'):
    st.warning("⚠️ Please complete the Site Survey first")
    st.stop()

# Get data from previous modules
latitude = st.session_state.project_data.get('latitude', 37.7749)
annual_consumption = st.session_state.site_survey.get('annual_consumption', 100000)
desired_offset = st.session_state.site_survey.get('desired_offset', 100)
available_area = st.session_state.site_survey.get('available_area', 1000)

# Get shadow and weather data if available
panel_tilt = st.session_state.shadow_analysis.get('proposed_tilt', int(abs(latitude)))
panel_azimuth = st.session_state.shadow_analysis.get('proposed_azimuth', 180)
obstacles = st.session_state.shadow_analysis.get('obstacles', [])

monthly_weather = st.session_state.weather_data.get('monthly', {})
monthly_radiation = {m: data['solar_radiation_kwh_m2_day'] for m, data in monthly_weather.items()} if monthly_weather else None

# System Sizing
st.markdown("## 🔧 System Sizing Recommendations")

if st.button("🎯 Calculate Optimal System Size", type="primary"):
    sizing = solar_calculations.calculate_system_size(
        annual_consumption,
        latitude,
        desired_offset
    )

    st.session_state.solar_potential['sizing'] = sizing
    st.success("✅ System sizing calculated!")

if 'sizing' in st.session_state.solar_potential:
    sizing = st.session_state.solar_potential['sizing']

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Recommended System Size",
            f"{sizing['recommended_size_kw']:.1f} kW",
            help="Optimal system capacity to meet energy goals"
        )

    with col2:
        st.metric(
            "Number of Panels",
            f"{sizing['num_panels']:,}",
            help="Based on 400W panels"
        )

    with col3:
        st.metric(
            "Roof Area Required",
            f"{sizing['roof_area_required_sqm']:.0f} m²",
            help="Including spacing for installation and maintenance"
        )

    with col4:
        area_available = available_area >= sizing['roof_area_required_sqm']
        area_status = "✅ Sufficient" if area_available else "⚠️ Insufficient"
        st.metric(
            "Area Status",
            area_status,
            f"{available_area:.0f} m² available"
        )

    if not area_available:
        st.warning(f"⚠️ Available area ({available_area:.0f} m²) is less than required ({sizing['roof_area_required_sqm']:.0f} m²). Consider reducing system size or finding additional space.")

    st.markdown("---")

# Energy Production Analysis
st.markdown("## 📊 Energy Production Analysis")

col1, col2 = st.columns(2)

with col1:
    system_capacity = st.number_input(
        "System Capacity (kW)",
        min_value=1.0,
        max_value=10000.0,
        value=st.session_state.solar_potential.get('sizing', {}).get('recommended_size_kw', 100.0),
        step=1.0,
        help="System capacity in kilowatts"
    )

with col2:
    if st.button("⚡ Calculate Production", type="primary"):
        # Calculate annual production
        production_data = solar_calculations.calculate_annual_energy_production(
            system_capacity,
            latitude,
            panel_tilt,
            panel_azimuth,
            obstacles,
            monthly_radiation
        )

        st.session_state.solar_potential['production'] = production_data
        st.session_state.solar_potential['system_capacity'] = system_capacity
        st.success("✅ Production calculated!")

if 'production' in st.session_state.solar_potential:
    production_data = st.session_state.solar_potential['production']

    # Key metrics
    st.markdown("### 🎯 Key Performance Metrics")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, #FF6B35 0%, #FF8C61 100%); border-radius: 10px; color: white;'>
            <div style='font-size: 0.9rem; opacity: 0.9;'>Annual Production</div>
            <div class='big-metric' style='color: white;'>{production_data['annual_kwh']:,.0f}</div>
            <div style='font-size: 0.9rem;'>kWh/year</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        offset_achieved = (production_data['annual_kwh'] / annual_consumption) * 100
        st.markdown(f"""
        <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, #004E89 0%, #0066B3 100%); border-radius: 10px; color: white;'>
            <div style='font-size: 0.9rem; opacity: 0.9;'>Energy Offset</div>
            <div class='big-metric' style='color: white;'>{offset_achieved:.1f}%</div>
            <div style='font-size: 0.9rem;'>of consumption</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, #2ECC71 0%, #27AE60 100%); border-radius: 10px; color: white;'>
            <div style='font-size: 0.9rem; opacity: 0.9;'>Capacity Factor</div>
            <div class='big-metric' style='color: white;'>{production_data['capacity_factor']:.1f}%</div>
            <div style='font-size: 0.9rem;'>utilization</div>
        </div>
        """, unsafe_allow_html=True)

    # Monthly production chart
    st.markdown("### 📈 Monthly Production Profile")

    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    monthly_production = [production_data['monthly_kwh'][m] for m in range(1, 13)]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=months,
        y=monthly_production,
        marker_color='#FF6B35',
        text=[f"{p:,.0f}" for p in monthly_production],
        textposition='auto',
        name='Production'
    ))

    # Add consumption comparison if available
    if annual_consumption > 0:
        monthly_consumption = [annual_consumption / 12] * 12
        fig.add_trace(go.Scatter(
            x=months,
            y=monthly_consumption,
            mode='lines',
            line=dict(color='#E74C3C', width=3, dash='dash'),
            name='Avg Monthly Consumption'
        ))

    fig.update_layout(
        xaxis_title="Month",
        yaxis_title="Energy (kWh)",
        height=450,
        hovermode='x unified'
    )

    st.plotly_chart(fig, use_container_width=True)

    # Environmental impact
    st.markdown("### 🌱 Environmental Impact")

    # Calculate CO2 offset (average 0.92 lbs CO2 per kWh, converted to metric tons)
    co2_offset_annual = (production_data['annual_kwh'] * 0.92 * 0.453592) / 1000  # metric tons
    co2_offset_25yr = co2_offset_annual * 25

    # Equivalent metrics
    trees_equivalent = co2_offset_annual * 16  # ~16 trees per metric ton CO2
    cars_equivalent = co2_offset_annual / 4.6  # avg car emits ~4.6 metric tons/year

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Annual CO₂ Offset",
            f"{co2_offset_annual:.1f} tons",
            help="Carbon dioxide emissions avoided per year"
        )

    with col2:
        st.metric(
            "Equivalent Trees Planted",
            f"{trees_equivalent:.0f}",
            help="Approximate number of tree seedlings grown for 10 years"
        )

    with col3:
        st.metric(
            "Cars Off the Road",
            f"{cars_equivalent:.1f}",
            help="Equivalent number of passenger vehicles removed from roads"
        )

    st.info(f"💚 Over 25 years, this system will offset approximately **{co2_offset_25yr:.0f} metric tons** of CO₂ emissions")

    # Store environmental data
    st.session_state.solar_potential['co2_offset_annual'] = co2_offset_annual

else:
    st.info("👆 Click 'Calculate Production' to analyze energy production")

st.markdown("---")

# Performance comparison
st.markdown("## 📊 Performance Comparison")

if 'production' in st.session_state.solar_potential:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Production vs. Consumption")

        comparison_data = {
            'Category': ['Annual Production', 'Annual Consumption', 'Net (Surplus/Deficit)'],
            'kWh': [
                production_data['annual_kwh'],
                annual_consumption,
                production_data['annual_kwh'] - annual_consumption
            ]
        }

        comp_df = pd.DataFrame(comparison_data)
        st.dataframe(comp_df.style.format({'kWh': '{:,.0f}'}), use_container_width=True, hide_index=True)

    with col2:
        st.markdown("### System Performance Metrics")

        metrics_data = {
            'Metric': [
                'Specific Yield',
                'Performance Ratio',
                'Capacity Factor',
                'Production per Panel'
            ],
            'Value': [
                f"{production_data['annual_kwh'] / system_capacity:.0f} kWh/kW/year",
                "~85%",  # Typical performance ratio
                f"{production_data['capacity_factor']:.1f}%",
                f"{production_data['annual_kwh'] / st.session_state.solar_potential.get('sizing', {}).get('num_panels', 1):.0f} kWh/panel/year"
            ]
        }

        metrics_df = pd.DataFrame(metrics_data)
        st.dataframe(metrics_df, use_container_width=True, hide_index=True)

st.markdown("---")

# Save analysis
col1, col2, col3 = st.columns([2, 1, 2])

with col2:
    if st.button("💾 Save Analysis", type="primary", use_container_width=True):
        if 'production' in st.session_state.solar_potential:
            st.session_state.solar_potential.update({
                'panel_tilt': panel_tilt,
                'panel_azimuth': panel_azimuth,
                'completed': True,
                'completed_date': datetime.now().isoformat()
            })

            st.success("✅ Solar potential analysis saved!")
            st.info("👉 Continue to **Financial Modeling** for ROI analysis")
        else:
            st.error("Please calculate production first")
