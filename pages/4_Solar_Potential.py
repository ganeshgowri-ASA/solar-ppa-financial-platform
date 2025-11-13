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

# I-V Curves at different irradiance and temperature levels
st.markdown("## 📈 I-V Characteristic Curves")

st.markdown("""
Current-Voltage (I-V) curves showing panel performance at different irradiance levels and temperatures.
This is essential for understanding panel behavior under varying conditions.
""")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### I-V Curves at Different Irradiance Levels (25°C)")

    # Constants for a typical 400W panel
    Voc_ref = 49.5  # Open circuit voltage at STC (V)
    Isc_ref = 10.5  # Short circuit current at STC (A)
    Vmp_ref = 41.2  # Voltage at maximum power (V)
    Imp_ref = 9.71  # Current at maximum power (A)

    fig_iv_irrad = go.Figure()

    irradiance_levels = [200, 400, 600, 800, 1000]  # W/m²
    colors = ['#E74C3C', '#F39C12', '#F1C40F', '#FF8C61', '#FF6B35']

    for irrad, color in zip(irradiance_levels, colors):
        # Scale current with irradiance
        scale_factor = irrad / 1000
        Isc = Isc_ref * scale_factor
        Imp = Imp_ref * scale_factor

        # Generate I-V curve
        V = np.linspace(0, Voc_ref, 100)
        I = Isc * (1 - np.exp((V - Voc_ref) / (Voc_ref * 0.15)))
        I = np.maximum(I, 0)

        fig_iv_irrad.add_trace(go.Scatter(
            x=V, y=I,
            mode='lines',
            name=f'{irrad} W/m²',
            line=dict(color=color, width=3),
            hovertemplate='Voltage: %{x:.1f} V<br>Current: %{y:.2f} A<br>Power: %{customdata:.1f} W',
            customdata=V * I
        ))

        # Mark MPP
        fig_iv_irrad.add_trace(go.Scatter(
            x=[Vmp_ref], y=[Imp],
            mode='markers',
            marker=dict(size=8, color=color, symbol='circle'),
            showlegend=False,
            hovertemplate=f'MPP at {irrad} W/m²<br>V: {Vmp_ref:.1f} V<br>I: {Imp:.2f} A<br>P: {Vmp_ref*Imp:.1f} W'
        ))

    fig_iv_irrad.update_layout(
        xaxis_title="Voltage (V)",
        yaxis_title="Current (A)",
        height=400,
        hovermode='closest',
        showlegend=True,
        legend=dict(x=0.7, y=0.95)
    )

    st.plotly_chart(fig_iv_irrad, use_container_width=True)

with col2:
    st.markdown("### I-V Curves at Different Temperatures (1000 W/m²)")

    fig_iv_temp = go.Figure()

    temperatures = [25, 45, 65]  # °C
    colors_temp = ['#2ECC71', '#FF8C61', '#E74C3C']

    for temp, color in zip(temperatures, colors_temp):
        # Voltage decreases with temperature (typical -0.3%/°C)
        temp_coeff_V = -0.003
        Voc = Voc_ref * (1 + temp_coeff_V * (temp - 25))
        Vmp = Vmp_ref * (1 + temp_coeff_V * (temp - 25))

        # Current increases slightly with temperature (typical +0.05%/°C)
        temp_coeff_I = 0.0005
        Isc = Isc_ref * (1 + temp_coeff_I * (temp - 25))
        Imp = Imp_ref * (1 + temp_coeff_I * (temp - 25))

        # Generate I-V curve
        V = np.linspace(0, Voc, 100)
        I = Isc * (1 - np.exp((V - Voc) / (Voc * 0.15)))
        I = np.maximum(I, 0)

        fig_iv_temp.add_trace(go.Scatter(
            x=V, y=I,
            mode='lines',
            name=f'{temp}°C',
            line=dict(color=color, width=3),
            hovertemplate='Voltage: %{x:.1f} V<br>Current: %{y:.2f} A<br>Power: %{customdata:.1f} W',
            customdata=V * I
        ))

        # Mark MPP
        fig_iv_temp.add_trace(go.Scatter(
            x=[Vmp], y=[Imp],
            mode='markers',
            marker=dict(size=8, color=color, symbol='circle'),
            showlegend=False,
            hovertemplate=f'MPP at {temp}°C<br>V: {Vmp:.1f} V<br>I: {Imp:.2f} A<br>P: {Vmp*Imp:.1f} W'
        ))

    fig_iv_temp.update_layout(
        xaxis_title="Voltage (V)",
        yaxis_title="Current (A)",
        height=400,
        hovermode='closest',
        showlegend=True,
        legend=dict(x=0.7, y=0.95)
    )

    st.plotly_chart(fig_iv_temp, use_container_width=True)

st.markdown("---")

# Incident Angle Modifier (IAM) Profile
st.markdown("## 🔆 Incident Angle Modifier (IAM) Profile")

st.markdown("""
The IAM describes how panel efficiency changes with the angle of incident sunlight.
This is crucial for accurate energy yield predictions.
""")

# Generate IAM curve
angles = np.linspace(0, 90, 91)
# Typical IAM formula: IAM = 1 - b0 * (1/cos(θ) - 1) for angles < 50°
# Sharp decrease after 50°
b0 = 0.05
iam_values = []
for angle in angles:
    if angle < 50:
        iam = 1 - b0 * (1/np.cos(np.radians(angle)) - 1)
    else:
        # More aggressive decrease after 50°
        iam = 1 - b0 * (1/np.cos(np.radians(50)) - 1)
        iam *= np.exp(-0.03 * (angle - 50))
    iam_values.append(max(0, iam))

fig_iam = go.Figure()

fig_iam.add_trace(go.Scatter(
    x=angles,
    y=iam_values,
    mode='lines',
    fill='tozeroy',
    line=dict(color='#FF6B35', width=3),
    name='IAM',
    hovertemplate='Incidence Angle: %{x:.0f}°<br>IAM Factor: %{y:.3f}<extra></extra>'
))

# Add reference lines
fig_iam.add_hline(y=1.0, line_dash="dash", line_color="gray", annotation_text="Optimal (1.0)")
fig_iam.add_hline(y=0.9, line_dash="dash", line_color="orange", annotation_text="90% efficiency")

fig_iam.update_layout(
    xaxis_title="Angle of Incidence (degrees)",
    yaxis_title="IAM Factor",
    yaxis_range=[0, 1.1],
    height=400,
    showlegend=False
)

st.plotly_chart(fig_iam, use_container_width=True)

st.info("💡 **Key Insight**: Panel efficiency remains above 95% for angles up to 30°, then decreases significantly beyond 50°. This affects morning and evening production.")

st.markdown("---")

# Energy Rating Matrix (Temperature vs Irradiance Heatmap)
st.markdown("## 🌡️ Energy Rating Matrix")

st.markdown("""
Performance heatmap showing panel efficiency across different temperature and irradiance conditions.
Similar to EN 50529 Energy Rating standards.
""")

# Create matrix
temp_range = np.array([15, 25, 35, 45, 55])  # °C
irrad_range = np.array([200, 400, 600, 800, 1000])  # W/m²

# Calculate relative efficiency for each combination
efficiency_matrix = np.zeros((len(temp_range), len(irrad_range)))

for i, temp in enumerate(temp_range):
    for j, irrad in enumerate(irrad_range):
        # Base efficiency at STC (25°C, 1000 W/m²)
        base_eff = 20.0  # 20% efficiency

        # Temperature coefficient (typically -0.4%/°C)
        temp_loss = -0.4 * (temp - 25) / 100

        # Low irradiance loss (panels perform worse at low irradiance)
        if irrad < 500:
            irrad_loss = -0.02 * (1 - irrad / 1000)
        else:
            irrad_loss = 0

        efficiency_matrix[i, j] = base_eff * (1 + temp_loss + irrad_loss)

fig_matrix = go.Figure(data=go.Heatmap(
    z=efficiency_matrix,
    x=[f'{ir} W/m²' for ir in irrad_range],
    y=[f'{t}°C' for t in temp_range],
    colorscale='RdYlGn',
    text=efficiency_matrix,
    texttemplate='%{text:.1f}%',
    textfont={"size": 12},
    colorbar=dict(title="Efficiency (%)"),
    hovertemplate='Temperature: %{y}<br>Irradiance: %{x}<br>Efficiency: %{z:.1f}%<extra></extra>'
))

fig_matrix.update_layout(
    title="Panel Efficiency Matrix",
    xaxis_title="Irradiance",
    yaxis_title="Module Temperature",
    height=400
)

st.plotly_chart(fig_matrix, use_container_width=True)

st.markdown("---")

# CAD Layout Diagram
if 'sizing' in st.session_state.solar_potential:
    st.markdown("## 📐 CAD Array Layout Diagram")

    sizing = st.session_state.solar_potential['sizing']
    num_panels = sizing.get('num_panels', 250)

    # Calculate optimal array configuration
    # Assume panels are 2m x 1m (typical dimensions)
    panel_width = 1.0  # meters
    panel_length = 2.0  # meters
    row_spacing = 0.5  # meters between panels in a row
    string_spacing = 1.5  # meters between strings

    # Calculate configuration (optimize for roughly square layout)
    panels_per_string = 20  # typical for residential/commercial
    num_strings = int(np.ceil(num_panels / panels_per_string))

    st.markdown(f"""
    **Array Configuration:**
    - Total Panels: **{num_panels}** panels
    - Configuration: **{num_strings}** strings × **{panels_per_string}** panels per string
    - Panel Dimensions: **{panel_length}m × {panel_width}m** each
    - Total Array Footprint: **{sizing.get('roof_area_required_sqm', 0):.0f} m²**
    """)

    # Create CAD-style layout
    fig_cad = go.Figure()

    panel_colors = ['#FF6B35', '#FF8C61', '#FFA87D', '#FFC299', '#FFD9B5']

    for string_idx in range(min(num_strings, 10)):  # Limit visualization to 10 strings
        for panel_idx in range(panels_per_string):
            x_pos = string_idx * (panel_width + string_spacing)
            y_pos = panel_idx * (panel_length + row_spacing)

            # Draw rectangle for each panel
            fig_cad.add_shape(
                type="rect",
                x0=x_pos, y0=y_pos,
                x1=x_pos + panel_width, y1=y_pos + panel_length,
                line=dict(color="black", width=1),
                fillcolor=panel_colors[string_idx % len(panel_colors)],
                opacity=0.7
            )

            # Add panel number
            if panel_idx % 5 == 0:  # Label every 5th panel
                fig_cad.add_annotation(
                    x=x_pos + panel_width/2,
                    y=y_pos + panel_length/2,
                    text=f"S{string_idx+1}",
                    showarrow=False,
                    font=dict(size=8, color="white")
                )

    # Add dimensions
    max_x = min(num_strings, 10) * (panel_width + string_spacing)
    max_y = panels_per_string * (panel_length + row_spacing)

    # Width dimension
    fig_cad.add_annotation(
        x=max_x/2, y=-1,
        text=f"Width: {max_x:.1f}m",
        showarrow=False,
        font=dict(size=12, color="black")
    )

    # Length dimension
    fig_cad.add_annotation(
        x=-2, y=max_y/2,
        text=f"Length: {max_y:.1f}m",
        showarrow=False,
        font=dict(size=12, color="black"),
        textangle=-90
    )

    fig_cad.update_layout(
        title=f"Array Layout - {min(num_strings, 10)} Strings × {panels_per_string} Panels (Showing first 10 strings)",
        xaxis=dict(title="Width (meters)", scaleanchor="y", scaleratio=1),
        yaxis=dict(title="Length (meters)"),
        height=600,
        showlegend=False
    )

    st.plotly_chart(fig_cad, use_container_width=True)

    # Add spacing details
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Row Spacing", f"{row_spacing}m", help="Space between panels in a string")
    with col2:
        st.metric("String Spacing", f"{string_spacing}m", help="Space between strings")
    with col3:
        st.metric("Tilt Angle", f"{panel_tilt}°", help="Panel tilt from horizontal")

    st.markdown("---")

# Electrical Losses Waterfall Diagram (PVsyst-style)
if 'production' in st.session_state.solar_potential:
    st.markdown("## 📉 Electrical Losses Waterfall Diagram")

    st.markdown("""
    PVsyst-style waterfall showing the cascade of losses from theoretical maximum to actual system output.
    """)

    production_data = st.session_state.solar_potential['production']
    annual_kwh = production_data['annual_kwh']

    # Calculate theoretical maximum (based on rated capacity and solar hours)
    system_capacity = st.session_state.solar_potential.get('system_capacity', 100)
    theoretical_max = system_capacity * 8760 * 0.25  # 25% capacity factor theoretical max

    # Loss categories (typical values)
    losses = {
        'Theoretical Max': theoretical_max,
        'IAM Losses': -theoretical_max * 0.02,  # 2%
        'Temperature Losses': -theoretical_max * 0.08,  # 8%
        'Shading Losses': -theoretical_max * (st.session_state.shadow_analysis.get('avg_shadow_loss', 5) / 100),
        'Soiling Losses': -theoretical_max * 0.03,  # 3%
        'Mismatch Losses': -theoretical_max * 0.02,  # 2%
        'DC Cable Losses': -theoretical_max * 0.015,  # 1.5%
        'Inverter Losses': -theoretical_max * 0.04,  # 4%
        'AC Cable Losses': -theoretical_max * 0.01,  # 1%
        'Transformer Losses': -theoretical_max * 0.01,  # 1%
        'System Availability': -theoretical_max * 0.01,  # 1%
        'Final Output': annual_kwh - theoretical_max + sum([v for k, v in losses.items() if k != 'Theoretical Max'])
    }

    # Create waterfall chart
    x_labels = list(losses.keys())
    y_values = list(losses.values())

    # Calculate cumulative for waterfall
    cumulative = [theoretical_max]
    for i in range(1, len(y_values) - 1):
        cumulative.append(cumulative[-1] + y_values[i])
    cumulative.append(annual_kwh)

    fig_waterfall = go.Figure(go.Waterfall(
        x=x_labels,
        y=y_values,
        text=[f"{v/1000:.0f} MWh" if abs(v) > 1000 else f"{v:.0f} kWh" for v in y_values],
        textposition="outside",
        connector={"line": {"color": "rgb(63, 63, 63)"}},
        decreasing={"marker": {"color": "#E74C3C"}},
        increasing={"marker": {"color": "#2ECC71"}},
        totals={"marker": {"color": "#004E89"}}
    ))

    fig_waterfall.update_layout(
        title="Energy Losses Cascade (PVsyst-Style)",
        xaxis_title="Loss Category",
        yaxis_title="Energy (kWh)",
        height=500,
        showlegend=False
    )

    st.plotly_chart(fig_waterfall, use_container_width=True)

    # Calculate and display Performance Ratio
    pr = (annual_kwh / theoretical_max) * 100

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Theoretical Maximum", f"{theoretical_max/1000:.0f} MWh/year")
    with col2:
        st.metric("Final System Output", f"{annual_kwh/1000:.0f} MWh/year")
    with col3:
        st.metric("Performance Ratio (PR)", f"{pr:.1f}%", help="Ratio of actual to theoretical output")

    st.markdown("---")

# Performance Ratio Trends
if 'production' in st.session_state.solar_potential:
    st.markdown("## 📊 Performance Ratio (PR) Trends")

    st.markdown("""
    Expected Performance Ratio over the project lifetime, accounting for degradation and seasonal variations.
    """)

    # Generate PR trend over 25 years
    years = np.arange(0, 26)

    # Initial PR (typically 80-85%)
    initial_pr = 82

    # Annual degradation (typically 0.5%/year)
    degradation_rate = 0.5

    pr_trend = initial_pr * (1 - degradation_rate/100) ** years

    fig_pr = go.Figure()

    fig_pr.add_trace(go.Scatter(
        x=years,
        y=pr_trend,
        mode='lines+markers',
        name='Expected PR',
        line=dict(color='#FF6B35', width=3),
        marker=dict(size=6),
        fill='tozeroy',
        fillcolor='rgba(255, 107, 53, 0.2)',
        hovertemplate='Year %{x}<br>PR: %{y:.1f}%<extra></extra>'
    ))

    # Add warranty threshold line (typically 80% at year 25)
    fig_pr.add_hline(
        y=80,
        line_dash="dash",
        line_color="red",
        annotation_text="Warranty Threshold (80%)",
        annotation_position="right"
    )

    fig_pr.update_layout(
        title="Performance Ratio Over Project Lifetime",
        xaxis_title="Year",
        yaxis_title="Performance Ratio (%)",
        yaxis_range=[70, 90],
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig_pr, use_container_width=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Initial PR", f"{initial_pr:.1f}%", help="Performance Ratio in Year 1")
    with col2:
        st.metric("Year 25 PR", f"{pr_trend[-1]:.1f}%", help="Expected PR after 25 years")
    with col3:
        st.metric("Degradation Rate", f"{degradation_rate:.1f}%/year", help="Annual performance degradation")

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
