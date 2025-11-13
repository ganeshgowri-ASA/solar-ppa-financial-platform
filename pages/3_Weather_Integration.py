"""
Weather Integration Module
Access location-specific weather data and solar radiation
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime
from utils import weather_data

st.set_page_config(page_title="Weather Integration", page_icon="🌦️", layout="wide")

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
    <h1>🌦️ Weather Integration</h1>
    <p>Analyze location-specific climate data and solar radiation patterns</p>
</div>
""", unsafe_allow_html=True)

# Check prerequisites
if not st.session_state.site_survey.get('completed'):
    st.warning("⚠️ Please complete the Site Survey first")
    st.stop()

# Get site data
latitude = st.session_state.project_data.get('latitude', 37.7749)
longitude = st.session_state.project_data.get('longitude', -122.4194)
location = st.session_state.project_data.get('location', 'Unknown')

# Climate zone information
st.markdown("## 🌍 Climate Zone Analysis")

climate_info = weather_data.get_climate_zone_characteristics(latitude)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Climate Zone", climate_info['zone'])

with col2:
    st.metric("Avg Solar Radiation", f"{climate_info['avg_annual_radiation']:.1f} kWh/m²/day")

with col3:
    st.metric("Seasonal Variation", climate_info['seasonal_variation'])

with col4:
    st.metric("Production Consistency", climate_info['production_consistency'])

st.markdown("---")

# Monthly weather data
st.markdown("## 📊 Monthly Weather Patterns")

if st.button("🔄 Generate Weather Data", type="primary"):
    # Generate weather data for the location
    monthly_weather = weather_data.generate_monthly_weather_data(latitude, longitude)
    st.session_state.weather_data['monthly'] = monthly_weather
    st.success("✅ Weather data generated successfully!")

if 'monthly' in st.session_state.weather_data:
    monthly_weather = st.session_state.weather_data['monthly']

    # Create DataFrame for display
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    weather_df = pd.DataFrame({
        'Month': months,
        'Solar Radiation (kWh/m²/day)': [monthly_weather[m]['solar_radiation_kwh_m2_day'] for m in range(1, 13)],
        'Avg Temperature (°C)': [monthly_weather[m]['avg_temperature_c'] for m in range(1, 13)],
        'Cloud Cover (%)': [monthly_weather[m]['cloud_cover_percent'] for m in range(1, 13)],
        'Precipitation (mm)': [monthly_weather[m]['precipitation_mm'] for m in range(1, 13)],
        'Peak Sun Hours': [monthly_weather[m]['peak_sun_hours'] for m in range(1, 13)]
    })

    # Display data table
    st.dataframe(weather_df.style.format({
        'Solar Radiation (kWh/m²/day)': '{:.2f}',
        'Avg Temperature (°C)': '{:.1f}',
        'Cloud Cover (%)': '{:.1f}',
        'Precipitation (mm)': '{:.0f}',
        'Peak Sun Hours': '{:.2f}'
    }), use_container_width=True)

    # Solar radiation chart
    st.markdown("### ☀️ Monthly Solar Radiation")

    fig_radiation = go.Figure()

    fig_radiation.add_trace(go.Bar(
        x=months,
        y=weather_df['Solar Radiation (kWh/m²/day)'],
        marker_color='#FF6B35',
        name='Solar Radiation'
    ))

    fig_radiation.update_layout(
        xaxis_title="Month",
        yaxis_title="Solar Radiation (kWh/m²/day)",
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig_radiation, use_container_width=True)

    # Temperature and cloud cover
    st.markdown("### 🌡️ Temperature & Cloud Cover")

    fig_temp = go.Figure()

    fig_temp.add_trace(go.Scatter(
        x=months,
        y=weather_df['Avg Temperature (°C)'],
        mode='lines+markers',
        name='Temperature',
        line=dict(color='#E74C3C', width=3),
        yaxis='y'
    ))

    fig_temp.add_trace(go.Scatter(
        x=months,
        y=weather_df['Cloud Cover (%)'],
        mode='lines+markers',
        name='Cloud Cover',
        line=dict(color='#3498DB', width=3),
        yaxis='y2'
    ))

    fig_temp.update_layout(
        xaxis_title="Month",
        yaxis=dict(
            title="Temperature (°C)",
            titlefont=dict(color='#E74C3C'),
            tickfont=dict(color='#E74C3C')
        ),
        yaxis2=dict(
            title="Cloud Cover (%)",
            titlefont=dict(color='#3498DB'),
            tickfont=dict(color='#3498DB'),
            overlaying='y',
            side='right'
        ),
        height=400,
        hovermode='x unified'
    )

    st.plotly_chart(fig_temp, use_container_width=True)

    # Climate data visualization - Wind rose and additional charts
    st.markdown("### 🌬️ Additional Climate Patterns")

    col1, col2 = st.columns(2)

    with col1:
        # Precipitation pattern
        st.markdown("**Monthly Precipitation Pattern**")

        fig_precip = go.Figure()

        fig_precip.add_trace(go.Bar(
            x=months,
            y=weather_df['Precipitation (mm)'],
            marker_color='#3498DB',
            name='Precipitation'
        ))

        fig_precip.update_layout(
            xaxis_title="Month",
            yaxis_title="Precipitation (mm)",
            height=350,
            showlegend=False
        )

        st.plotly_chart(fig_precip, use_container_width=True)

    with col2:
        # Peak sun hours comparison
        st.markdown("**Peak Sun Hours vs Solar Radiation**")

        fig_comparison = go.Figure()

        fig_comparison.add_trace(go.Scatter(
            x=weather_df['Solar Radiation (kWh/m²/day)'],
            y=weather_df['Peak Sun Hours'],
            mode='markers+text',
            text=months,
            textposition='top center',
            marker=dict(size=12, color='#FF6B35'),
            name='Months'
        ))

        fig_comparison.update_layout(
            xaxis_title="Solar Radiation (kWh/m²/day)",
            yaxis_title="Peak Sun Hours",
            height=350,
            showlegend=False
        )

        st.plotly_chart(fig_comparison, use_container_width=True)

    # Annual climate summary polar chart
    st.markdown("### 📊 Annual Climate Summary (Polar View)")

    fig_polar = go.Figure()

    # Solar radiation on polar chart
    fig_polar.add_trace(go.Scatterpolar(
        r=weather_df['Solar Radiation (kWh/m²/day)'],
        theta=months,
        fill='toself',
        name='Solar Radiation',
        line=dict(color='#FF6B35', width=2),
        fillcolor='rgba(255, 107, 53, 0.3)'
    ))

    # Normalize temperature to similar scale for comparison
    temp_normalized = (weather_df['Avg Temperature (°C)'] / weather_df['Avg Temperature (°C)'].max()) * weather_df['Solar Radiation (kWh/m²/day)'].max()

    fig_polar.add_trace(go.Scatterpolar(
        r=temp_normalized,
        theta=months,
        fill='toself',
        name='Temperature (normalized)',
        line=dict(color='#E74C3C', width=2),
        fillcolor='rgba(231, 76, 60, 0.2)'
    ))

    fig_polar.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, weather_df['Solar Radiation (kWh/m²/day)'].max() * 1.1])
        ),
        showlegend=True,
        height=500,
        title="Annual Solar Radiation and Temperature Patterns"
    )

    st.plotly_chart(fig_polar, use_container_width=True)

    st.markdown("---")

    # Annual summary
    st.markdown("### 📈 Annual Summary")

    col1, col2, col3 = st.columns(3)

    annual_radiation = sum(weather_df['Solar Radiation (kWh/m²/day)']) / 12
    annual_temp = sum(weather_df['Avg Temperature (°C)']) / 12
    total_precip = sum(weather_df['Precipitation (mm)'])

    with col1:
        st.metric(
            "Annual Avg Solar Radiation",
            f"{annual_radiation:.2f} kWh/m²/day",
            help="Average daily solar radiation across the year"
        )

    with col2:
        st.metric(
            "Annual Avg Temperature",
            f"{annual_temp:.1f}°C",
            help="Average temperature across the year"
        )

    with col3:
        st.metric(
            "Total Annual Precipitation",
            f"{total_precip:.0f} mm",
            help="Total precipitation for the year"
        )

else:
    st.info("👆 Click 'Generate Weather Data' to analyze weather patterns for this location")

st.markdown("---")

# Extreme weather risk
st.markdown("## ⚠️ Extreme Weather Risk Assessment")

weather_risk = weather_data.calculate_extreme_weather_risk(latitude, longitude)

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Risk Factors")

    risk_data = {
        'Risk Type': ['Hurricane/Typhoon', 'Snow/Ice', 'Hail', 'Wind'],
        'Risk Level': [
            weather_risk['hurricane_risk'],
            weather_risk['snow_risk'],
            weather_risk['hail_risk'],
            weather_risk['wind_risk']
        ],
        'Details': [
            f"{weather_risk['hurricane_annual_probability']*100:.1f}% annual probability",
            f"Load factor: {weather_risk['snow_load_factor']:.2f}",
            f"{weather_risk['hail_annual_probability']*100:.1f}% annual probability",
            f"Design speed: {weather_risk['design_wind_speed_mph']} mph"
        ]
    }

    risk_df = pd.DataFrame(risk_data)
    st.dataframe(risk_df, use_container_width=True, hide_index=True)

with col2:
    st.markdown("### Overall Weather Risk Score")

    risk_score = weather_risk['overall_weather_risk_score']

    # Create gauge chart
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=risk_score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Risk Score"},
        gauge={
            'axis': {'range': [0, 10]},
            'bar': {'color': "#FF6B35"},
            'steps': [
                {'range': [0, 3], 'color': "#2ECC71"},
                {'range': [3, 6], 'color': "#F39C12"},
                {'range': [6, 10], 'color': "#E74C3C"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 7
            }
        }
    ))

    fig_gauge.update_layout(height=300)
    st.plotly_chart(fig_gauge, use_container_width=True)

    if risk_score < 3:
        st.success("✅ Low weather risk")
    elif risk_score < 6:
        st.warning("⚠️ Moderate weather risk - ensure adequate protection")
    else:
        st.error("❌ High weather risk - enhanced protection required")

st.markdown("---")

# Design recommendations
st.markdown("## 💡 Design Recommendations")

recommendations = []

if weather_risk['hurricane_risk'] == "High":
    recommendations.append("Use hurricane-rated mounting systems and enhanced anchoring")

if weather_risk['snow_risk'] == "High":
    recommendations.append("Design for snow load; consider steeper tilt angles for snow shedding")

if weather_risk['hail_risk'] in ["Moderate", "High"]:
    recommendations.append("Select hail-resistant panels with appropriate impact ratings")

if weather_risk['wind_risk'] == "High":
    recommendations.append(f"Design for wind speeds up to {weather_risk['design_wind_speed_mph']} mph")

temp_to_check = annual_temp if 'monthly' in st.session_state.weather_data else 25
if temp_to_check > 30:
    recommendations.append("High temperatures expected - account for temperature coefficient losses")

if recommendations:
    for i, rec in enumerate(recommendations, 1):
        st.markdown(f"{i}. {rec}")
else:
    st.success("Standard design practices are appropriate for this location")

st.markdown("---")

# Save weather data
col1, col2, col3 = st.columns([2, 1, 2])

with col2:
    if st.button("💾 Save Weather Data", type="primary", use_container_width=True):
        if 'monthly' in st.session_state.weather_data:
            st.session_state.weather_data.update({
                'climate_zone': climate_info,
                'weather_risk': weather_risk,
                'completed': True,
                'completed_date': datetime.now().isoformat()
            })

            st.success("✅ Weather data saved successfully!")
            st.info("👉 Continue to **Solar Potential** to calculate energy production")
        else:
            st.error("Please generate weather data first")
