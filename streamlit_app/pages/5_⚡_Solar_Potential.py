"""Solar Potential Analysis page."""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from modules.solar_potential import SolarCalculator

st.set_page_config(page_title="Solar Potential", page_icon="⚡", layout="wide")

st.title("⚡ Solar Potential Analysis")
st.markdown("PVLIB-based energy generation modeling and P50/P90 analysis")

# Sidebar inputs
with st.sidebar:
    st.header("Location Parameters")

    lat = st.number_input("Latitude", value=20.5937, format="%.4f")
    lon = st.number_input("Longitude", value=78.9629, format="%.4f")
    altitude = st.number_input("Altitude (m)", value=0.0, min_value=0.0)

    st.subheader("System Parameters")

    capacity_kw = st.number_input("System Capacity (kW)", value=1000, min_value=1)
    tilt = st.number_input("Tilt Angle (°)", value=20.0, min_value=0.0, max_value=90.0)
    azimuth = st.number_input("Azimuth (°)", value=180.0, min_value=0.0, max_value=360.0)

    st.subheader("Performance Parameters")

    pr = st.slider("Performance Ratio (%)", 75.0, 85.0, 80.0, 0.5)
    degradation = st.number_input("Annual Degradation (%)", value=0.8, min_value=0.0, max_value=2.0)

# Calculate button
if st.button("⚡ Calculate Solar Potential", type="primary"):
    with st.spinner("Calculating solar potential..."):
        calculator = SolarCalculator(lat, lon, altitude)

        # Calculate optimal tilt if not specified
        optimal_tilt = calculator.calculate_optimal_tilt()

        # Calculate annual generation
        results = calculator.calculate_annual_generation(
            capacity_kw=capacity_kw,
            tilt=tilt if tilt > 0 else optimal_tilt,
            azimuth=azimuth,
            pr=pr
        )

        # Calculate P50/P90
        p50, p90 = calculator.calculate_p50_p90(results['annual_generation_kwh'])

        st.session_state.solar_results = {
            **results,
            'p50': p50,
            'p90': p90,
            'optimal_tilt': optimal_tilt
        }

# Display results
if 'solar_results' in st.session_state:
    results = st.session_state.solar_results

    # Key metrics
    st.header("Generation Estimates")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Annual Generation (P50)",
            f"{results['p50']/1000000:.2f} MWh",
            help="Expected annual generation"
        )

    with col2:
        st.metric(
            "Annual Generation (P90)",
            f"{results['p90']/1000000:.2f} MWh",
            help="Conservative estimate (90% confidence)"
        )

    with col3:
        st.metric(
            "Specific Yield",
            f"{results['specific_yield']:.0f} kWh/kWp",
            help="Energy per kW installed"
        )

    with col4:
        st.metric(
            "CUF",
            f"{results['cuf']:.1f}%",
            help="Capacity Utilization Factor"
        )

    # Additional metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Peak Sun Hours", f"{results['peak_sun_hours']:.2f} hrs/day")

    with col2:
        st.metric("Performance Ratio", f"{results['pr']:.1f}%")

    with col3:
        st.metric("Optimal Tilt", f"{results['optimal_tilt']:.1f}°")

    # 25-year generation projection
    st.header("25-Year Generation Projection")

    years = list(range(1, 26))
    p50_projection = [
        results['p50'] * (1 - degradation/100) ** (y-1)
        for y in years
    ]
    p90_projection = [
        results['p90'] * (1 - degradation/100) ** (y-1)
        for y in years
    ]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=years,
        y=[p/1000000 for p in p50_projection],
        mode='lines',
        name='P50',
        line=dict(color='blue', width=2)
    ))

    fig.add_trace(go.Scatter(
        x=years,
        y=[p/1000000 for p in p90_projection],
        mode='lines',
        name='P90',
        line=dict(color='red', width=2, dash='dash')
    ))

    fig.update_layout(
        title=f'Generation Projection with {degradation}% Annual Degradation',
        xaxis_title='Year',
        yaxis_title='Annual Generation (MWh)',
        hovermode='x unified',
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)

    # Monthly generation profile
    st.header("Estimated Monthly Generation")

    # Simplified monthly profile (normalized)
    monthly_factors = [0.95, 1.0, 1.05, 1.1, 1.15, 1.05, 0.9, 0.85, 0.95, 1.0, 0.95, 0.9]
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    monthly_gen = [
        (results['p50'] / 12) * factor / 1000
        for factor in monthly_factors
    ]

    fig = go.Figure(data=[
        go.Bar(x=months, y=monthly_gen, marker_color='gold')
    ])

    fig.update_layout(
        title='Estimated Monthly Generation Profile',
        xaxis_title='Month',
        yaxis_title='Generation (MWh)',
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

    # Summary table
    st.header("Summary")

    summary_df = pd.DataFrame([
        {'Parameter': 'System Capacity', 'Value': f'{capacity_kw:,.0f} kW'},
        {'Parameter': 'Annual Generation (P50)', 'Value': f'{results["p50"]:,.0f} kWh'},
        {'Parameter': 'Annual Generation (P90)', 'Value': f'{results["p90"]:,.0f} kWh'},
        {'Parameter': 'Specific Yield', 'Value': f'{results["specific_yield"]:.0f} kWh/kWp'},
        {'Parameter': 'Capacity Utilization Factor', 'Value': f'{results["cuf"]:.2f}%'},
        {'Parameter': 'Performance Ratio', 'Value': f'{results["pr"]:.1f}%'},
        {'Parameter': 'Peak Sun Hours', 'Value': f'{results["peak_sun_hours"]:.2f} hrs/day'},
        {'Parameter': 'Optimal Tilt', 'Value': f'{results["optimal_tilt"]:.1f}°'},
    ])

    st.dataframe(summary_df, use_container_width=True, hide_index=True)

else:
    st.info("👈 Configure parameters and click 'Calculate Solar Potential'")

    st.markdown("""
    ### Solar Potential Analysis

    This module uses PVLIB methodology to calculate:

    - **P50**: Expected annual generation (50% probability of exceedance)
    - **P90**: Conservative estimate (90% probability of exceedance)
    - **Specific Yield**: kWh generated per kWp installed
    - **CUF**: Capacity Utilization Factor (%)
    - **Peak Sun Hours**: Equivalent hours of 1000 W/m² irradiance
    - **Performance Ratio**: System efficiency vs theoretical max

    #### Methodology
    - Irradiance modeling using location-based data
    - Temperature derating
    - System losses (soiling, inverter, transformer)
    - Annual degradation modeling
    """)
