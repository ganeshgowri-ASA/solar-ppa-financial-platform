"""
DESERT-001 Protocol: Desert Climate Analysis Module
Specialized analysis for solar PPA projects in desert environments
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime
from utils import desert_climate

st.set_page_config(page_title="Desert Climate Analysis", page_icon="🏜️", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #FF6B35 0%, #FFB347 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: white;
    }
    .desert-zone-card {
        background: linear-gradient(135deg, #FFA500 0%, #FF8C00 100%);
        padding: 1.5rem;
        border-radius: 8px;
        color: white;
        margin: 1rem 0;
    }
    .risk-high {
        background-color: #E74C3C;
        color: white;
        padding: 0.5rem;
        border-radius: 5px;
    }
    .risk-moderate {
        background-color: #F39C12;
        color: white;
        padding: 0.5rem;
        border-radius: 5px;
    }
    .risk-low {
        background-color: #2ECC71;
        color: white;
        padding: 0.5rem;
        border-radius: 5px;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #FF6B35;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🏜️ DESERT-001: Desert Climate Analysis</h1>
    <p>Specialized calculations for solar projects in desert environments</p>
    <p><small>Protocol Version: 1.0 | Module: Desert Conditions Tracking & Analysis</small></p>
</div>
""", unsafe_allow_html=True)

# Check prerequisites
if not st.session_state.site_survey.get('completed'):
    st.warning("⚠️ Please complete the Site Survey first")
    st.stop()

if not st.session_state.weather_data.get('completed'):
    st.info("ℹ️ For best results, complete Weather Integration before running desert analysis")

# Get project data
latitude = st.session_state.project_data.get('latitude', 0.0)
longitude = st.session_state.project_data.get('longitude', 0.0)
project_name = st.session_state.project_data.get('name', 'Solar Project')

# Get system data
system_capacity_kw = st.session_state.solar_potential.get('system_capacity', 100.0)
if 'sizing' in st.session_state.solar_potential:
    system_capacity_kw = st.session_state.solar_potential['sizing'].get('recommended_size_kw', system_capacity_kw)

# Initialize session state for desert climate if not exists
if 'desert_climate' not in st.session_state:
    st.session_state.desert_climate = {}

# Desert Zone Identification
st.markdown("## 🌍 Desert Zone Identification")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown(f"""
    **Project Location:**
    - **Latitude:** {latitude}°
    - **Longitude:** {longitude}°
    - **Project Name:** {project_name}
    """)

with col2:
    if st.button("🔍 Identify Desert Zone", type="primary", use_container_width=True):
        desert_zone = desert_climate.identify_desert_zone(latitude, longitude)
        st.session_state.desert_climate['desert_zone'] = desert_zone
        st.success(f"✅ Zone identified: {desert_zone}")

if 'desert_zone' in st.session_state.desert_climate:
    desert_zone = st.session_state.desert_climate['desert_zone']
    zone_data = desert_climate.DESERT_CLIMATE_ZONES[desert_zone]

    st.markdown(f"""
    <div class="desert-zone-card">
        <h3>🏜️ {desert_zone}</h3>
        <p><strong>Temperature Range:</strong> {zone_data['temp_range'][0]}°C to {zone_data['temp_range'][1]}°C</p>
        <p><strong>Humidity Range:</strong> {zone_data['humidity_range'][0]}% to {zone_data['humidity_range'][1]}%</p>
        <p><strong>Dust Risk Level:</strong> {zone_data['dust_risk']}</p>
        <p><strong>Avg Annual Radiation:</strong> {zone_data['avg_annual_radiation']} kWh/m²/day</p>
        <p><strong>Recommended Cleaning:</strong> Every {zone_data['cleaning_frequency_days']} days</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

# Desert Solar Potential Analysis
st.markdown("## ⚡ Desert Solar Potential Analysis")

col1, col2, col3 = st.columns(3)

with col1:
    analysis_capacity = st.number_input(
        "System Capacity (kW)",
        min_value=1.0,
        max_value=10000.0,
        value=system_capacity_kw,
        step=10.0,
        help="System capacity in kilowatts"
    )

with col2:
    panel_tilt = st.number_input(
        "Panel Tilt (degrees)",
        min_value=0.0,
        max_value=90.0,
        value=float(abs(latitude)),
        step=1.0,
        help="Panel tilt angle from horizontal"
    )

with col3:
    cleaning_frequency = st.number_input(
        "Cleaning Frequency (days)",
        min_value=1,
        max_value=365,
        value=14,
        step=1,
        help="Days between panel cleaning"
    )

if st.button("🌞 Analyze Desert Solar Potential", type="primary"):
    with st.spinner("Calculating desert-adjusted solar potential..."):
        # Calculate desert solar potential
        solar_analysis = desert_climate.calculate_desert_solar_potential(
            latitude=latitude,
            longitude=longitude,
            system_capacity_kw=analysis_capacity,
            panel_tilt=panel_tilt,
            cleaning_frequency_days=cleaning_frequency
        )

        st.session_state.desert_climate['solar_analysis'] = solar_analysis
        st.success("✅ Desert solar potential analysis complete!")

if 'solar_analysis' in st.session_state.desert_climate:
    solar_analysis = st.session_state.desert_climate['solar_analysis']

    # Key Metrics
    st.markdown("### 🎯 Desert-Adjusted Performance Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Annual Production (Year 1)",
            f"{solar_analysis['annual_kwh_year1']:,.0f} kWh",
            help="First year energy production with desert adjustments"
        )

    with col2:
        st.metric(
            "Capacity Factor",
            f"{solar_analysis['capacity_factor']:.1f}%",
            help="Ratio of actual to theoretical maximum production"
        )

    with col3:
        st.metric(
            "Dust Impact Factor",
            f"{solar_analysis['dust_soiling_factor']:.1%}",
            delta=f"{(solar_analysis['dust_soiling_factor'] - 1) * 100:.1f}%",
            delta_color="inverse",
            help="Performance reduction due to dust soiling"
        )

    with col4:
        st.metric(
            "Temperature Impact",
            f"{solar_analysis['temperature_impact_avg']:.1%}",
            delta=f"{(solar_analysis['temperature_impact_avg'] - 1) * 100:.1f}%",
            delta_color="inverse",
            help="Performance impact from high temperatures"
        )

    # Monthly Production Chart
    st.markdown("### 📊 Monthly Energy Production Profile")

    monthly_data = solar_analysis['monthly_production']
    months = list(monthly_data.keys())
    production = list(monthly_data.values())

    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    fig_monthly = go.Figure()
    fig_monthly.add_trace(go.Bar(
        x=month_names,
        y=production,
        marker_color='#FF6B35',
        name='Monthly Production',
        text=[f"{p:,.0f}" for p in production],
        textposition='outside'
    ))

    fig_monthly.update_layout(
        title="Desert-Adjusted Monthly Energy Production",
        xaxis_title="Month",
        yaxis_title="Energy Production (kWh)",
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig_monthly, use_container_width=True)

    # 25-Year Production with Degradation
    st.markdown("### 📈 25-Year Production Forecast")

    yearly_data = solar_analysis['yearly_production']
    years = [item['year'] for item in yearly_data]
    yearly_production = [item['production_kwh'] for item in yearly_data]

    fig_yearly = go.Figure()
    fig_yearly.add_trace(go.Scatter(
        x=years,
        y=yearly_production,
        mode='lines+markers',
        line=dict(color='#FF6B35', width=3),
        marker=dict(size=6),
        name='Annual Production',
        fill='tozeroy',
        fillcolor='rgba(255, 107, 53, 0.1)'
    ))

    fig_yearly.update_layout(
        title="25-Year Production Forecast (with 0.5% annual degradation)",
        xaxis_title="Year",
        yaxis_title="Annual Production (kWh)",
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig_yearly, use_container_width=True)

    st.markdown("---")

# Desert Environmental Risk Assessment
st.markdown("## ⚠️ Desert Environmental Risk Assessment")

if st.button("🔍 Assess Desert Environmental Risks", type="primary"):
    with st.spinner("Analyzing desert-specific risks..."):
        risk_analysis = desert_climate.assess_desert_environmental_risks(
            latitude=latitude,
            longitude=longitude,
            system_capacity_kw=analysis_capacity
        )

        st.session_state.desert_climate['risk_analysis'] = risk_analysis
        st.success("✅ Risk assessment complete!")

if 'risk_analysis' in st.session_state.desert_climate:
    risk_analysis = st.session_state.desert_climate['risk_analysis']

    # Overall Risk Score
    col1, col2 = st.columns([1, 2])

    with col1:
        risk_score = risk_analysis['overall_risk_score']
        risk_rating = risk_analysis['risk_rating']

        # Determine risk color
        if risk_score < 0.3:
            risk_class = "risk-low"
        elif risk_score < 0.65:
            risk_class = "risk-moderate"
        else:
            risk_class = "risk-high"

        st.markdown(f"""
        <div class="{risk_class}" style="text-align: center;">
            <h2>{risk_rating}</h2>
            <p>Overall Risk Score: {risk_score:.2f}</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("### Risk Score Breakdown")

        # Risk breakdown chart
        weighted_risks = risk_analysis['weighted_risks']

        fig_risks = go.Figure(data=[
            go.Bar(
                x=list(weighted_risks.values()),
                y=list(weighted_risks.keys()),
                orientation='h',
                marker_color=['#E74C3C' if v > 0.15 else '#F39C12' if v > 0.10 else '#2ECC71'
                             for v in weighted_risks.values()],
                text=[f"{v:.2f}" for v in weighted_risks.values()],
                textposition='outside'
            )
        ])

        fig_risks.update_layout(
            xaxis_title="Weighted Risk Score",
            yaxis_title="Risk Category",
            height=300,
            showlegend=False
        )

        st.plotly_chart(fig_risks, use_container_width=True)

    # Environmental Risk Factors
    st.markdown("### 🌪️ Environmental Risk Factors")

    env_risks = risk_analysis['environmental_risks']

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### Sandstorms")
        sandstorm = env_risks['sandstorms']
        st.markdown(f"""
        - **Frequency:** {sandstorm['frequency']}
        - **Severity:** {sandstorm['severity']}
        - **Risk Score:** {sandstorm['risk_score']:.2f}
        """)

    with col2:
        st.markdown("#### Extreme Heat")
        heat = env_risks['extreme_heat']
        st.markdown(f"""
        - **Frequency:** {heat['frequency']}
        - **Severity:** {heat['severity']}
        - **Risk Score:** {heat['risk_score']:.2f}
        """)

    with col3:
        st.markdown("#### Water Scarcity")
        water = env_risks['water_scarcity']
        st.markdown(f"""
        - **Frequency:** {water['frequency']}
        - **Severity:** {water['severity']}
        - **Risk Score:** {water['risk_score']:.2f}
        """)

    # Mitigation Recommendations
    st.markdown("### ✅ Risk Mitigation Recommendations")

    recommendations = risk_analysis['mitigation_recommendations']

    for i, rec in enumerate(recommendations, 1):
        st.markdown(f"{i}. {rec}")

    st.markdown("---")

# Desert O&M Cost Analysis
st.markdown("## 💰 Desert O&M Cost Analysis")

col1, col2 = st.columns(2)

with col1:
    base_om_cost = st.number_input(
        "Base O&M Cost ($/kW/year)",
        min_value=1.0,
        max_value=100.0,
        value=15.0,
        step=1.0,
        help="Base annual O&M cost per kW (non-desert)"
    )

with col2:
    if st.button("💵 Calculate Desert O&M Costs", type="primary"):
        if 'desert_zone' in st.session_state.desert_climate:
            with st.spinner("Calculating desert-adjusted O&M costs..."):
                om_analysis = desert_climate.calculate_desert_om_costs(
                    base_om_cost_per_kw=base_om_cost,
                    desert_zone=st.session_state.desert_climate['desert_zone'],
                    system_capacity_kw=analysis_capacity,
                    project_years=25
                )

                st.session_state.desert_climate['om_analysis'] = om_analysis
                st.success("✅ O&M cost analysis complete!")
        else:
            st.error("Please identify desert zone first")

if 'om_analysis' in st.session_state.desert_climate:
    om_analysis = st.session_state.desert_climate['om_analysis']

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "O&M Multiplier",
            f"{om_analysis['om_multiplier']:.2f}x",
            help="Desert O&M cost multiplier vs. standard conditions"
        )

    with col2:
        st.metric(
            "Year 1 O&M Cost",
            f"${om_analysis['annual_om_year1']:,.0f}",
            help="First year O&M cost"
        )

    with col3:
        st.metric(
            "25-Year Total O&M",
            f"${om_analysis['total_om_25_years']:,.0f}",
            help="Total O&M costs over 25 years"
        )

    with col4:
        st.metric(
            "Additional Cost vs Base",
            f"${om_analysis['additional_cost_vs_base']:,.0f}",
            delta="Higher due to desert conditions",
            delta_color="inverse",
            help="Additional cost compared to non-desert conditions"
        )

    # O&M Cost Projection
    st.markdown("### 📊 25-Year O&M Cost Projection")

    yearly_om = om_analysis['yearly_om_costs']
    years = [item['year'] for item in yearly_om]
    om_costs = [item['om_cost'] for item in yearly_om]

    fig_om = go.Figure()
    fig_om.add_trace(go.Scatter(
        x=years,
        y=om_costs,
        mode='lines+markers',
        line=dict(color='#F39C12', width=3),
        marker=dict(size=6),
        name='Annual O&M Cost',
        fill='tozeroy',
        fillcolor='rgba(243, 156, 18, 0.1)'
    ))

    fig_om.update_layout(
        title="Desert-Adjusted O&M Cost Projection (with 2% annual escalation)",
        xaxis_title="Year",
        yaxis_title="O&M Cost ($)",
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig_om, use_container_width=True)

    st.markdown("---")

# Cleaning Frequency Optimization
st.markdown("## 🧹 Cleaning Frequency Cost-Benefit Analysis")

col1, col2 = st.columns(2)

with col1:
    electricity_rate = st.number_input(
        "Electricity Rate ($/kWh)",
        min_value=0.01,
        max_value=1.0,
        value=0.12,
        step=0.01,
        help="PPA electricity rate"
    )

with col2:
    if st.button("📊 Optimize Cleaning Frequency", type="primary"):
        if 'desert_zone' in st.session_state.desert_climate:
            with st.spinner("Analyzing cleaning frequency cost-benefit..."):
                cleaning_analysis = desert_climate.calculate_cleaning_cost_benefit(
                    desert_zone=st.session_state.desert_climate['desert_zone'],
                    system_capacity_kw=analysis_capacity,
                    electricity_rate_per_kwh=electricity_rate,
                    cleaning_frequencies=[7, 14, 21, 28, 30, 60, 90]
                )

                st.session_state.desert_climate['cleaning_analysis'] = cleaning_analysis
                st.success("✅ Cleaning analysis complete!")
        else:
            st.error("Please identify desert zone first")

if 'cleaning_analysis' in st.session_state.desert_climate:
    cleaning_analysis = st.session_state.desert_climate['cleaning_analysis']

    # Optimal frequency
    optimal = cleaning_analysis['optimal_frequency']

    st.markdown(f"""
    <div class="desert-zone-card">
        <h3>🎯 Optimal Cleaning Strategy</h3>
        <p><strong>{cleaning_analysis['recommendation']}</strong></p>
        <p><strong>Net Annual Benefit:</strong> ${optimal['net_annual_benefit']:,.2f}</p>
        <p><strong>ROI:</strong> {optimal['roi_percent']:.1f}%</p>
    </div>
    """, unsafe_allow_html=True)

    # Comparison table
    st.markdown("### 📋 Cleaning Frequency Comparison")

    df_cleaning = pd.DataFrame(cleaning_analysis['analysis_results'])
    df_cleaning = df_cleaning[[
        'cleaning_frequency_days', 'cleanings_per_year', 'annual_production_kwh',
        'additional_revenue', 'annual_cleaning_cost', 'net_annual_benefit', 'roi_percent'
    ]]
    df_cleaning.columns = [
        'Frequency (days)', 'Cleanings/Year', 'Annual Production (kWh)',
        'Revenue ($)', 'Cleaning Cost ($)', 'Net Benefit ($)', 'ROI (%)'
    ]

    # Highlight optimal row
    st.dataframe(
        df_cleaning.style.highlight_max(subset=['Net Benefit ($)'], color='lightgreen'),
        use_container_width=True,
        hide_index=True
    )

    # Visualization
    fig_cleaning = go.Figure()

    fig_cleaning.add_trace(go.Scatter(
        x=df_cleaning['Frequency (days)'],
        y=df_cleaning['Net Benefit ($)'],
        mode='lines+markers',
        line=dict(color='#2ECC71', width=3),
        marker=dict(size=10),
        name='Net Benefit'
    ))

    fig_cleaning.update_layout(
        title="Net Annual Benefit vs. Cleaning Frequency",
        xaxis_title="Cleaning Frequency (days)",
        yaxis_title="Net Annual Benefit ($)",
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig_cleaning, use_container_width=True)

    st.markdown("---")

# Desert Weather Profile
st.markdown("## 🌤️ Desert Weather Profile")

if st.button("📅 Generate Desert Weather Profile", type="primary"):
    if 'desert_zone' in st.session_state.desert_climate:
        with st.spinner("Generating desert weather profile..."):
            weather_profile = desert_climate.generate_desert_weather_profile(
                desert_zone=st.session_state.desert_climate['desert_zone'],
                year=1
            )

            st.session_state.desert_climate['weather_profile'] = weather_profile
            st.success("✅ Weather profile generated!")
    else:
        st.error("Please identify desert zone first")

if 'weather_profile' in st.session_state.desert_climate:
    weather_profile = st.session_state.desert_climate['weather_profile']

    # Monthly weather table
    df_weather = pd.DataFrame(weather_profile['monthly_weather'])
    df_weather['month'] = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                            'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    st.dataframe(df_weather[[
        'month', 'avg_temperature_celsius', 'avg_radiation_kwh_m2_day',
        'avg_humidity_percent', 'dust_risk'
    ]].rename(columns={
        'month': 'Month',
        'avg_temperature_celsius': 'Temp (°C)',
        'avg_radiation_kwh_m2_day': 'Radiation (kWh/m²/day)',
        'avg_humidity_percent': 'Humidity (%)',
        'dust_risk': 'Dust Risk'
    }), use_container_width=True, hide_index=True)

    st.markdown("---")

# Traceability and Validation
st.markdown("## 📋 Analysis Traceability")

if st.session_state.desert_climate:
    st.markdown("### ✅ Completed Analyses")

    completed_analyses = []
    if 'desert_zone' in st.session_state.desert_climate:
        completed_analyses.append("✓ Desert Zone Identification")
    if 'solar_analysis' in st.session_state.desert_climate:
        completed_analyses.append("✓ Desert Solar Potential Analysis")
    if 'risk_analysis' in st.session_state.desert_climate:
        completed_analyses.append("✓ Environmental Risk Assessment")
    if 'om_analysis' in st.session_state.desert_climate:
        completed_analyses.append("✓ O&M Cost Analysis")
    if 'cleaning_analysis' in st.session_state.desert_climate:
        completed_analyses.append("✓ Cleaning Frequency Optimization")
    if 'weather_profile' in st.session_state.desert_climate:
        completed_analyses.append("✓ Desert Weather Profile")

    for analysis in completed_analyses:
        st.markdown(analysis)

    st.markdown("### 📊 Analysis Parameters")
    st.json({
        'protocol_version': 'DESERT-001 v1.0',
        'latitude': latitude,
        'longitude': longitude,
        'system_capacity_kw': analysis_capacity,
        'panel_tilt': panel_tilt if 'solar_analysis' in st.session_state.desert_climate else None,
        'cleaning_frequency_days': cleaning_frequency if 'solar_analysis' in st.session_state.desert_climate else None,
        'analysis_timestamp': datetime.now().isoformat()
    })

st.markdown("---")

# Save Analysis
col1, col2, col3 = st.columns([2, 1, 2])

with col2:
    if st.button("💾 Save Desert Analysis", type="primary", use_container_width=True):
        if 'desert_zone' in st.session_state.desert_climate:
            st.session_state.desert_climate.update({
                'completed': True,
                'completed_date': datetime.now().isoformat(),
                'protocol_version': 'DESERT-001 v1.0'
            })

            st.success("✅ Desert climate analysis saved!")
            st.info("👉 This analysis can be integrated with Financial Modeling and Risk Assessment")
        else:
            st.error("Please complete at least desert zone identification first")
