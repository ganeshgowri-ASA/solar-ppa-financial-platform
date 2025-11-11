"""Risk Assessment page."""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from modules.risk_assessment import RiskAnalyzer, MitigationRecommender

st.set_page_config(page_title="Risk Assessment", page_icon="⚠️", layout="wide")

st.title("⚠️ Risk Assessment")
st.markdown("Comprehensive disaster risk assessment and mitigation recommendations")

# Sidebar inputs
with st.sidebar:
    st.header("Site Parameters")

    lat = st.number_input("Latitude", value=20.5937)
    lon = st.number_input("Longitude", value=78.9629)
    elevation = st.number_input("Elevation (m)", value=0.0)

    st.subheader("Risk Factors")

    seismic_zone = st.selectbox("Seismic Zone (IS 1893)", [1, 2, 3, 4, 5], index=2)
    distance_coast = st.number_input("Distance from Coast (km)", value=200.0, min_value=0.0)
    rainfall = st.number_input("Annual Rainfall (mm)", value=1000.0, min_value=0.0)
    slope = st.number_input("Terrain Slope (degrees)", value=5.0, min_value=0.0, max_value=45.0)

# Run risk assessment
if st.button("🔍 Assess Risks", type="primary"):
    with st.spinner("Analyzing risks..."):
        analyzer = RiskAnalyzer()

        results = analyzer.assess_all_risks(
            latitude=lat,
            longitude=lon,
            elevation_m=elevation,
            seismic_zone=seismic_zone,
            distance_from_coast_km=distance_coast,
            rainfall_mm_annual=rainfall,
            slope_degree=slope
        )

        st.session_state.risk_results = results
        st.session_state.risk_analyzer = analyzer

# Display results
if 'risk_results' in st.session_state:
    results = st.session_state.risk_results

    # Overall risk
    st.header("Overall Risk Assessment")

    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        risk_level = results['risk_level'].upper()
        risk_color = {
            'LOW': 'green',
            'MEDIUM': 'orange',
            'HIGH': 'red'
        }.get(risk_level, 'gray')

        st.markdown(f"""
        <div style='text-align: center; padding: 2rem; background-color: {risk_color}20; border-radius: 1rem;'>
            <h1 style='color: {risk_color}; margin: 0;'>{risk_level}</h1>
            <h3 style='margin: 0.5rem 0 0 0;'>RISK LEVEL</h3>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.metric(
            "Composite Risk Score",
            f"{results['composite_score']:.2f}/10",
            delta=None
        )

        if 'highest_risk' in results and results['highest_risk']:
            st.info(f"**Highest Risk**: {results['highest_risk'].title()}")

    with col3:
        # Risk spider chart
        categories = list(results['individual_scores'].keys())
        values = [results['individual_scores'][cat]['score'] for cat in categories]

        fig = go.Figure(data=go.Scatterpolar(
            r=values,
            theta=[cat.title() for cat in categories],
            fill='toself'
        ))

        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 10]
                )
            ),
            showlegend=False,
            title="Risk Profile",
            height=300
        )

        st.plotly_chart(fig, use_container_width=True)

    # Individual risk scores
    st.header("Individual Risk Scores")

    risk_df = pd.DataFrame([
        {
            'Risk Category': cat.title(),
            'Score': data['score'],
            'Level': data['level'].upper(),
            'Weight': f"{data['weight']*100:.0f}%",
            'Weighted Score': data['weighted_score']
        }
        for cat, data in results['individual_scores'].items()
    ])

    # Color-code the dataframe
    def color_risk_level(val):
        if val == 'LOW':
            return 'background-color: #90EE90'
        elif val == 'MEDIUM':
            return 'background-color: #FFD700'
        elif val == 'HIGH':
            return 'background-color: #FFB6C1'
        return ''

    styled_df = risk_df.style.applymap(color_risk_level, subset=['Level'])
    st.dataframe(styled_df, use_container_width=True, hide_index=True)

    # Bar chart
    fig = go.Figure(data=[
        go.Bar(
            x=[cat.title() for cat in results['individual_scores'].keys()],
            y=[data['score'] for data in results['individual_scores'].values()],
            marker_color=['red' if s['level'] == 'high' else 'orange' if s['level'] == 'medium' else 'green'
                         for s in results['individual_scores'].values()]
        )
    ])

    fig.update_layout(
        title="Individual Risk Scores",
        xaxis_title="Risk Category",
        yaxis_title="Risk Score (0-10)",
        yaxis_range=[0, 10],
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

    # Mitigation recommendations
    st.header("Mitigation Recommendations")

    individual_scores = {k: v['score'] for k, v in results['individual_scores'].items()}
    recommendations = MitigationRecommender.generate_all_recommendations(individual_scores)

    for category, recs in recommendations.items():
        if results['individual_scores'][category]['score'] >= 3.0:  # Only show for significant risks
            with st.expander(f"🛡️ {category.title()} - {results['individual_scores'][category]['level'].upper()} Risk"):
                for rec in recs:
                    st.markdown(f"- {rec}")

    # Export
    st.header("Export Risk Assessment")

    if st.button("📄 Generate Risk Assessment Report"):
        st.info("Report generation functionality - integrate with ReportGenerator")

else:
    st.info("👈 Configure site parameters and click 'Assess Risks' to begin")

    st.markdown("""
    ### Risk Categories Evaluated

    - **Earthquake**: Based on IS 1893 seismic zones
    - **Flood**: Elevation, proximity to water, rainfall
    - **Cyclone**: Distance from coast, wind zones (IS 875)
    - **Lightning**: Per IEC 62305, thunderstorm frequency
    - **Hailstorm**: Latitude, elevation, historical data
    - **Landslide**: Slope, soil type, rainfall, vegetation
    """)
