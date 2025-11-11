"""
Natural Calamities Risk Assessment Page

Comprehensive multi-factor risk assessment for solar PV installations
"""

import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from modules.risk_assessment import (
    RiskScoreEngine,
    EarthquakeRiskAssessor,
    FloodRiskAssessor,
    CycloneRiskAssessor,
    LightningRiskAssessor,
    MitigationRecommender
)
from streamlit_app.components.risk_dashboard import (
    display_risk_overview,
    display_risk_factors_chart,
    display_mitigation_recommendations,
    display_risk_map
)

# Page configuration
st.set_page_config(
    page_title="Risk Assessment - Solar PPA Platform",
    page_icon="⚠️",
    layout="wide"
)

# Initialize session state
if 'risk_assessment' not in st.session_state:
    st.session_state.risk_assessment = None
if 'location' not in st.session_state:
    st.session_state.location = {"latitude": 28.6139, "longitude": 77.2090}  # Delhi default

# Title and description
st.title("⚠️ Natural Calamities Risk Assessment")
st.markdown("""
Comprehensive multi-factor risk assessment evaluating earthquake, flood, cyclone,
lightning, and other natural calamity risks for solar PV installations.
""")

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📍 Location & Assessment",
    "📊 Risk Dashboard",
    "🛡️ Mitigation Strategies",
    "📄 Reports"
])

# ============================================================================
# TAB 1: Location & Assessment
# ============================================================================
with tab1:
    st.header("Site Location & Risk Assessment")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Location Details")

        # Location input
        latitude = st.number_input(
            "Latitude",
            value=st.session_state.location["latitude"],
            min_value=-90.0,
            max_value=90.0,
            format="%.6f",
            help="Site latitude in decimal degrees"
        )

        longitude = st.number_input(
            "Longitude",
            value=st.session_state.location["longitude"],
            min_value=-180.0,
            max_value=180.0,
            format="%.6f",
            help="Site longitude in decimal degrees"
        )

        # Update location
        st.session_state.location = {"latitude": latitude, "longitude": longitude}

        st.divider()

        st.subheader("Site Characteristics (Optional)")

        # Optional parameters
        elevation = st.number_input(
            "Elevation (meters)",
            value=None,
            min_value=0.0,
            max_value=10000.0,
            help="Leave blank for automatic estimation"
        )

        soil_type = st.selectbox(
            "Soil Type",
            ["unknown", "rock", "hard_soil", "medium_soil", "soft_soil", "very_soft_soil"],
            help="Soil classification for seismic analysis"
        )

        exposure_type = st.selectbox(
            "Topographic Exposure",
            ["normal", "isolated_structure", "hilltop", "elevated", "flat_open", "valley", "sheltered"],
            help="Topographic exposure for lightning risk"
        )

        structure_height = st.number_input(
            "Maximum Structure Height (meters)",
            value=5.0,
            min_value=1.0,
            max_value=50.0,
            help="Tallest structure height"
        )

    with col2:
        st.subheader("Risk Weight Configuration")
        st.markdown("Adjust the importance of each risk factor (must sum to 100%)")

        # Default weights
        default_weights = {
            "earthquake": 20,
            "flood": 25,
            "cyclone": 20,
            "hailstorm": 10,
            "lightning": 10,
            "landslide": 10,
            "extreme_wind": 5
        }

        weights = {}
        for risk_factor, default_value in default_weights.items():
            weights[risk_factor] = st.slider(
                risk_factor.replace("_", " ").title(),
                min_value=0,
                max_value=50,
                value=default_value,
                step=5,
                help=f"Weight for {risk_factor} risk"
            )

        total_weight = sum(weights.values())

        if total_weight != 100:
            st.warning(f"⚠️ Total weight is {total_weight}%. Please adjust to 100%.")
        else:
            st.success(f"✅ Total weight: {total_weight}%")

        st.divider()

        # Normalize weights to 0-1 range
        normalized_weights = {k: v/100 for k, v in weights.items()}

    # Assessment button
    st.divider()
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])

    with col_btn2:
        if st.button("🔍 Assess Risk", type="primary", use_container_width=True):
            with st.spinner("Performing comprehensive risk assessment..."):
                try:
                    # Initialize assessors
                    earthquake_assessor = EarthquakeRiskAssessor()
                    flood_assessor = FloodRiskAssessor()
                    cyclone_assessor = CycloneRiskAssessor()
                    lightning_assessor = LightningRiskAssessor()

                    # Perform individual assessments
                    earthquake_result = earthquake_assessor.assess_risk(
                        latitude, longitude,
                        soil_type=soil_type
                    )

                    flood_result = flood_assessor.assess_risk(
                        latitude, longitude,
                        elevation_m=elevation
                    )

                    cyclone_result = cyclone_assessor.assess_risk(
                        latitude, longitude
                    )

                    lightning_result = lightning_assessor.assess_risk(
                        latitude, longitude,
                        exposure_type=exposure_type,
                        structure_height_m=structure_height
                    )

                    # Simplified scores for hailstorm, landslide, and extreme wind
                    # (can be expanded with dedicated modules)
                    hailstorm_score = 3.0  # Placeholder
                    landslide_score = 2.0  # Placeholder
                    extreme_wind_score = cyclone_result["risk_score"] * 0.5  # Derived from cyclone

                    # Compile risk scores
                    risk_scores = {
                        "earthquake": earthquake_result["risk_score"],
                        "flood": flood_result["risk_score"],
                        "cyclone": cyclone_result["risk_score"],
                        "hailstorm": hailstorm_score,
                        "lightning": lightning_result["risk_score"],
                        "landslide": landslide_score,
                        "extreme_wind": extreme_wind_score
                    }

                    # Confidence scores
                    confidence_scores = {
                        "earthquake": earthquake_result["confidence"],
                        "flood": flood_result["confidence"],
                        "cyclone": cyclone_result["confidence"],
                        "hailstorm": 0.6,
                        "lightning": lightning_result["confidence"],
                        "landslide": 0.6,
                        "extreme_wind": 0.7
                    }

                    # Perform composite assessment
                    engine = RiskScoreEngine(custom_weights=normalized_weights)

                    assessment = engine.assess_risk(
                        latitude=latitude,
                        longitude=longitude,
                        risk_scores=risk_scores,
                        confidence_scores=confidence_scores
                    )

                    # Store in session state
                    st.session_state.risk_assessment = {
                        "composite": assessment.to_dict(),
                        "individual": {
                            "earthquake": earthquake_result,
                            "flood": flood_result,
                            "cyclone": cyclone_result,
                            "lightning": lightning_result
                        }
                    }

                    st.success("✅ Risk assessment completed successfully!")
                    st.rerun()

                except Exception as e:
                    st.error(f"❌ Error during assessment: {str(e)}")

# ============================================================================
# TAB 2: Risk Dashboard
# ============================================================================
with tab2:
    st.header("Risk Assessment Dashboard")

    if st.session_state.risk_assessment is None:
        st.info("👈 Please perform a risk assessment in the 'Location & Assessment' tab first.")
    else:
        assessment = st.session_state.risk_assessment["composite"]

        # Display overview
        display_risk_overview(assessment)

        st.divider()

        # Display risk factors chart
        display_risk_factors_chart(assessment)

        st.divider()

        # Display individual risk details
        st.subheader("Individual Risk Factor Details")

        individual_results = st.session_state.risk_assessment["individual"]

        col1, col2 = st.columns(2)

        with col1:
            # Earthquake details
            with st.expander("🌍 Earthquake Risk Details", expanded=False):
                eq = individual_results["earthquake"]
                st.metric("Risk Score", f"{eq['risk_score']:.2f}/10")
                st.write(f"**Level:** {eq['risk_level']}")
                st.write(f"**Seismic Zone:** {eq['seismic_zone']}")
                st.write(f"**PGA:** {eq['pga']:.3f}g")
                st.write(f"**Description:** {eq['description']}")

            # Flood details
            with st.expander("🌊 Flood Risk Details", expanded=False):
                fl = individual_results["flood"]
                st.metric("Risk Score", f"{fl['risk_score']:.2f}/10")
                st.write(f"**Level:** {fl['risk_level']}")
                st.write(f"**Flood Zone:** {fl['flood_zone']}")
                st.write(f"**Elevation:** {fl['elevation_m']:.1f}m")
                st.write(f"**Description:** {fl['description']}")

        with col2:
            # Cyclone details
            with st.expander("🌀 Cyclone Risk Details", expanded=False):
                cy = individual_results["cyclone"]
                st.metric("Risk Score", f"{cy['risk_score']:.2f}/10")
                st.write(f"**Level:** {cy['risk_level']}")
                st.write(f"**Wind Category:** {cy['wind_category']}")
                st.write(f"**Max Wind Speed:** {cy['max_wind_speed_kmh']} km/h")
                st.write(f"**Distance to Coast:** {cy['distance_to_coast_km']:.1f} km")
                st.write(f"**Description:** {cy['description']}")

            # Lightning details
            with st.expander("⚡ Lightning Risk Details", expanded=False):
                li = individual_results["lightning"]
                st.metric("Risk Score", f"{li['risk_score']:.2f}/10")
                st.write(f"**Level:** {li['risk_level']}")
                st.write(f"**Protection Level:** {li['protection_level']}")
                st.write(f"**Keraunic Level:** {li['keraunic_level']:.1f} days/year")
                st.write(f"**Ground Flash Density:** {li['ground_flash_density']:.2f} flashes/km²/year")
                st.write(f"**Description:** {li['description']}")

# ============================================================================
# TAB 3: Mitigation Strategies
# ============================================================================
with tab3:
    st.header("Risk Mitigation Recommendations")

    if st.session_state.risk_assessment is None:
        st.info("👈 Please perform a risk assessment first.")
    else:
        assessment = st.session_state.risk_assessment["composite"]

        # Budget level selection
        budget_level = st.selectbox(
            "Select Implementation Budget Level",
            ["minimal", "standard", "comprehensive"],
            index=1,
            help="Minimal: Critical only, Standard: Critical + High, Comprehensive: All recommendations"
        )

        # Generate recommendations
        recommender = MitigationRecommender()
        recommendations = recommender.get_recommendations(assessment, budget_level)

        # Display recommendations
        display_mitigation_recommendations(recommendations, recommender)

        st.divider()

        # Export options
        st.subheader("Export Recommendations")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("📄 Download Text Report", use_container_width=True):
                report = recommender.generate_summary_report(recommendations)
                st.download_button(
                    label="Download Report",
                    data=report,
                    file_name="mitigation_recommendations.txt",
                    mime="text/plain"
                )

        with col2:
            if st.button("📊 Download JSON", use_container_width=True):
                import json
                json_data = recommender.export_to_json(recommendations)
                st.download_button(
                    label="Download JSON",
                    data=json.dumps(json_data, indent=2),
                    file_name="mitigation_recommendations.json",
                    mime="application/json"
                )

# ============================================================================
# TAB 4: Reports
# ============================================================================
with tab4:
    st.header("Risk Assessment Reports")

    if st.session_state.risk_assessment is None:
        st.info("👈 Please perform a risk assessment first.")
    else:
        assessment = st.session_state.risk_assessment["composite"]

        # Generate summary report
        engine = RiskScoreEngine()

        from modules.risk_assessment.risk_score_engine import RiskAssessment, RiskFactor, RiskCategory
        from datetime import datetime

        # Reconstruct RiskAssessment object
        risk_factors = []
        for rf in assessment["risk_factors"]:
            risk_factors.append(RiskFactor(
                name=rf["name"],
                score=rf["score"],
                weight=rf["weight"]/100,
                confidence=rf["confidence"],
                data_source=rf["data_source"],
                notes=rf["notes"]
            ))

        risk_assessment_obj = RiskAssessment(
            location=assessment["location"],
            composite_score=assessment["composite_score"],
            category=RiskCategory(assessment["category"]),
            risk_factors=risk_factors,
            assessment_date=datetime.fromisoformat(assessment["assessment_date"]),
            total_weight=assessment["total_weight"],
            confidence_score=assessment["confidence_score"],
            insurance_multiplier=assessment["insurance_multiplier"]
        )

        report_text = engine.generate_summary_report(risk_assessment_obj)

        st.subheader("Summary Report")
        st.text(report_text)

        st.divider()

        # Download options
        col1, col2, col3 = st.columns(3)

        with col1:
            st.download_button(
                label="📄 Download Text Report",
                data=report_text,
                file_name=f"risk_assessment_{datetime.now().strftime('%Y%m%d')}.txt",
                mime="text/plain",
                use_container_width=True
            )

        with col2:
            import json
            st.download_button(
                label="📊 Download JSON",
                data=json.dumps(assessment, indent=2),
                file_name=f"risk_assessment_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json",
                use_container_width=True
            )

        with col3:
            st.download_button(
                label="📈 Download CSV",
                data="\n".join([
                    "Risk Factor,Score,Weight,Weighted Score,Confidence",
                    *[f"{rf['name']},{rf['score']},{rf['weight']},{rf['weighted_score']},{rf['confidence']}"
                      for rf in assessment["risk_factors"]]
                ]),
                file_name=f"risk_factors_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: gray; font-size: 0.9em;'>
Natural Calamities Risk Assessment Engine v1.0<br>
Comprehensive multi-factor risk evaluation for solar PV installations
</div>
""", unsafe_allow_html=True)
