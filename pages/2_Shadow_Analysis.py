"""
Shadow Analysis Module
Evaluate shading impacts and optimal panel placement
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
from datetime import datetime
from utils import solar_calculations

st.set_page_config(page_title="Shadow Analysis", page_icon="🌤️", layout="wide")

# Initialize session state if not already done
if 'project_data' not in st.session_state:
    st.session_state.project_data = {}
if 'site_survey' not in st.session_state:
    st.session_state.site_survey = {}
if 'shadow_analysis' not in st.session_state:
    st.session_state.shadow_analysis = {'obstacles': []}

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
    <h1>🌤️ Shadow Analysis</h1>
    <p>Evaluate shading impacts from obstacles and optimize panel placement</p>
</div>
""", unsafe_allow_html=True)

# Check if site survey is completed
if not st.session_state.site_survey.get('completed'):
    st.warning("⚠️ Please complete the Site Survey first before proceeding with Shadow Analysis")
    st.stop()

# Get site data
latitude = st.session_state.project_data.get('latitude', 37.7749)
longitude = st.session_state.project_data.get('longitude', -122.4194)

# Obstacle Management
st.markdown("## 🏢 Obstacle Identification")

st.markdown("""
Identify any obstacles that may cast shadows on the solar installation. This includes:
- Buildings and structures
- Trees and vegetation
- Chimneys and vents
- Other roof-mounted equipment
""")

# Initialize obstacles list
if 'obstacles' not in st.session_state.shadow_analysis:
    st.session_state.shadow_analysis['obstacles'] = []

# Add new obstacle
with st.expander("➕ Add New Obstacle", expanded=len(st.session_state.shadow_analysis['obstacles']) == 0):
    col1, col2, col3 = st.columns(3)

    with col1:
        obstacle_name = st.text_input("Obstacle Name", key="new_obstacle_name")
        obstacle_height = st.number_input("Height (meters)", min_value=0.0, value=5.0, step=0.5, key="new_obstacle_height")

    with col2:
        obstacle_distance = st.number_input("Distance (meters)", min_value=0.0, value=10.0, step=0.5, key="new_obstacle_distance")
        obstacle_azimuth = st.slider("Azimuth (degrees)", min_value=0, max_value=360, value=180, key="new_obstacle_azimuth", help="0=North, 90=East, 180=South, 270=West")

    with col3:
        obstacle_type = st.selectbox("Type", ["Building", "Tree", "Chimney", "Equipment", "Other"], key="new_obstacle_type")

        if st.button("➕ Add Obstacle", use_container_width=True):
            if obstacle_name:
                st.session_state.shadow_analysis['obstacles'].append({
                    'name': obstacle_name,
                    'height': obstacle_height,
                    'distance': obstacle_distance,
                    'azimuth': obstacle_azimuth,
                    'type': obstacle_type
                })
                st.success(f"✅ Added obstacle: {obstacle_name}")
                st.rerun()
            else:
                st.error("Please enter an obstacle name")

# Display existing obstacles
if st.session_state.shadow_analysis['obstacles']:
    st.markdown("### Current Obstacles")

    for idx, obstacle in enumerate(st.session_state.shadow_analysis['obstacles']):
        col1, col2 = st.columns([4, 1])

        with col1:
            st.markdown(f"""
            **{obstacle['name']}** ({obstacle['type']})
            - Height: {obstacle['height']} m | Distance: {obstacle['distance']} m | Azimuth: {obstacle['azimuth']}°
            """)

        with col2:
            if st.button("🗑️ Remove", key=f"remove_{idx}"):
                st.session_state.shadow_analysis['obstacles'].pop(idx)
                st.rerun()

        st.markdown("---")

    # Visualize obstacles
    st.markdown("### 🎯 Obstacle Visualization")

    # Polar plot of obstacles
    fig = go.Figure()

    for obstacle in st.session_state.shadow_analysis['obstacles']:
        # Calculate elevation angle
        elevation_angle = np.degrees(np.arctan(obstacle['height'] / obstacle['distance']))

        # Add to polar plot
        fig.add_trace(go.Scatterpolar(
            r=[obstacle['distance']],
            theta=[obstacle['azimuth']],
            mode='markers+text',
            name=obstacle['name'],
            text=[obstacle['name']],
            textposition="top center",
            marker=dict(size=15, symbol='circle'),
            hovertemplate=f"<b>{obstacle['name']}</b><br>" +
                         f"Distance: {obstacle['distance']} m<br>" +
                         f"Height: {obstacle['height']} m<br>" +
                         f"Elevation Angle: {elevation_angle:.1f}°<br>" +
                         f"Azimuth: {obstacle['azimuth']}°"
        ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(title="Distance (m)", showticklabels=True),
            angularaxis=dict(direction="clockwise", rotation=90)
        ),
        title="Obstacle Positions (Bird's Eye View)",
        showlegend=True,
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)

    # Shadow analysis calculations
    st.markdown("### 📊 Shadow Impact Analysis")

    # Calculate shadow impact throughout the year
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    hours = list(range(6, 19))  # 6 AM to 6 PM

    # Calculate average daily shadow loss for each month
    monthly_shadow_loss = []

    for month in range(1, 13):
        # Use mid-month day
        day_of_year = (month - 1) * 30 + 15

        daily_losses = []
        for hour in hours:
            # Calculate sun position
            altitude, azimuth = solar_calculations.calculate_solar_angles(latitude, day_of_year, hour)

            if altitude > 0:
                # Calculate shadow loss
                shadow_loss = solar_calculations.calculate_shadow_loss(
                    st.session_state.shadow_analysis['obstacles'],
                    (altitude, azimuth)
                )
                daily_losses.append(shadow_loss * 100)  # Convert to percentage

        avg_loss = np.mean(daily_losses) if daily_losses else 0
        monthly_shadow_loss.append(avg_loss)

    # Plot monthly shadow loss
    fig_monthly = go.Figure()

    fig_monthly.add_trace(go.Bar(
        x=months,
        y=monthly_shadow_loss,
        marker_color='#FF6B35',
        text=[f"{loss:.1f}%" for loss in monthly_shadow_loss],
        textposition='auto',
    ))

    fig_monthly.update_layout(
        title="Average Monthly Shadow Loss",
        xaxis_title="Month",
        yaxis_title="Shadow Loss (%)",
        yaxis_range=[0, max(monthly_shadow_loss) * 1.2 if monthly_shadow_loss else 100],
        height=400
    )

    st.plotly_chart(fig_monthly, use_container_width=True)

    # Calculate annual impact
    avg_annual_shadow_loss = np.mean(monthly_shadow_loss)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Average Annual Shadow Loss",
            f"{avg_annual_shadow_loss:.1f}%",
            help="Percentage of potential production lost to shading"
        )

    with col2:
        st.metric(
            "Worst Month",
            months[np.argmax(monthly_shadow_loss)],
            f"{max(monthly_shadow_loss):.1f}%"
        )

    with col3:
        st.metric(
            "Best Month",
            months[np.argmin(monthly_shadow_loss)],
            f"{min(monthly_shadow_loss):.1f}%"
        )

    # Recommendations
    st.markdown("### 💡 Recommendations")

    if avg_annual_shadow_loss < 5:
        st.success("""
        ✅ **Minimal Shading Impact**

        The site has excellent solar access with minimal shading. No special mitigation required.
        """)
    elif avg_annual_shadow_loss < 15:
        st.info("""
        ℹ️ **Moderate Shading Impact**

        Consider these mitigation strategies:
        - Optimize panel placement to avoid heavily shaded areas
        - Use microinverters or power optimizers to minimize impact of partial shading
        - Trim or remove vegetation if feasible
        """)
    else:
        st.warning("""
        ⚠️ **Significant Shading Impact**

        Recommended actions:
        - Redesign system layout to avoid shaded areas
        - Consider removing or relocating obstacles if possible
        - Use microinverters or DC optimizers (required)
        - Evaluate alternative mounting locations
        - Account for reduced production in financial model
        """)

else:
    st.info("📌 No obstacles added yet. Add obstacles above to begin shadow analysis.")

st.markdown("---")

# Panel Placement Optimization
st.markdown("## 🎯 Panel Placement Optimization")

col1, col2 = st.columns(2)

with col1:
    proposed_tilt = st.slider(
        "Proposed Panel Tilt (degrees)",
        min_value=0,
        max_value=45,
        value=int(abs(latitude)) if -90 <= latitude <= 90 else 20,
        help="Optimal tilt is typically close to latitude"
    )

with col2:
    proposed_azimuth = st.slider(
        "Proposed Panel Azimuth (degrees)",
        min_value=0,
        max_value=360,
        value=180,
        help="0=North, 90=East, 180=South (optimal for Northern hemisphere), 270=West"
    )

# Calculate optimal orientation factor
optimal_production = 0
days_to_check = [15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349]  # Mid-month days

for day in days_to_check:
    for hour in range(6, 19):
        altitude, azimuth = solar_calculations.calculate_solar_angles(latitude, day, hour)
        if altitude > 0:
            orientation_factor = solar_calculations.calculate_panel_orientation_factor(
                proposed_tilt, proposed_azimuth, altitude, azimuth
            )
            optimal_production += orientation_factor

# Normalize to percentage
optimal_production_pct = (optimal_production / (len(days_to_check) * 13)) * 100

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Orientation Efficiency",
        f"{optimal_production_pct:.1f}%",
        help="How well the proposed orientation captures available sunlight"
    )

with col2:
    if optimal_production_pct > 90:
        st.success("✅ Excellent orientation")
    elif optimal_production_pct > 80:
        st.info("ℹ️ Good orientation")
    else:
        st.warning("⚠️ Consider adjusting orientation")

st.markdown("---")

# Save analysis
col1, col2, col3 = st.columns([2, 1, 2])

with col2:
    if st.button("💾 Save Analysis", type="primary", use_container_width=True):
        st.session_state.shadow_analysis.update({
            'proposed_tilt': proposed_tilt,
            'proposed_azimuth': proposed_azimuth,
            'avg_shadow_loss': avg_annual_shadow_loss if st.session_state.shadow_analysis['obstacles'] else 0,
            'monthly_shadow_loss': monthly_shadow_loss if st.session_state.shadow_analysis['obstacles'] else [0] * 12,
            'orientation_efficiency': optimal_production_pct,
            'completed': True,
            'completed_date': datetime.now().isoformat()
        })

        st.success("✅ Shadow analysis saved successfully!")
        st.info("👉 Continue to **Weather Integration** to analyze climate data")
