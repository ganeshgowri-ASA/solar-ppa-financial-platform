"""
Fire Resistance Protocol (FIRE-001) - IEC 61730 Standard
Comprehensive fire safety assessment and testing protocol for PV installations
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import pandas as pd
import json

from utils import fire_resistance
from utils.config import FIRE_CLASSES, FIRE_SEVERITY_LEVELS, IEC_61730_TESTS

# Page configuration
st.set_page_config(
    page_title="Fire Resistance Protocol - FIRE-001",
    page_icon="🔥",
    layout="wide"
)

# Custom CSS styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(135deg, #E74C3C 0%, #F39C12 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
        margin-bottom: 2rem;
    }
    .protocol-badge {
        background: linear-gradient(135deg, #E74C3C 0%, #F39C12 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
        margin-bottom: 1rem;
    }
    .feature-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #E74C3C;
        margin-bottom: 1rem;
    }
    .stat-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        margin: 0.5rem 0;
    }
    .fire-class-badge {
        font-size: 2rem;
        font-weight: bold;
        padding: 1rem 2rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
    .risk-indicator {
        padding: 0.5rem 1rem;
        border-radius: 5px;
        font-weight: bold;
        display: inline-block;
        margin: 0.25rem;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🔥 Fire Resistance Protocol (FIRE-001)</div>', unsafe_allow_html=True)
st.markdown('<div style="text-align: center; margin-bottom: 2rem;"><span class="protocol-badge">IEC 61730 Standard Compliance</span></div>', unsafe_allow_html=True)

# Introduction
with st.expander("📋 Protocol Overview", expanded=False):
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        ### IEC 61730 Fire Resistance Testing

        This protocol assesses photovoltaic module installations for fire safety compliance
        according to **IEC 61730-1:2016** and **IEC 61730-2:2016** standards.

        **Assessment Categories:**
        - **Material Fire Resistance** (35% weight)
        - **Electrical Fire Safety** (30% weight)
        - **Installation Fire Compliance** (20% weight)
        - **Environmental Fire Factors** (15% weight)
        """)

    with col2:
        st.markdown("""
        ### Fire Class Ratings

        - **Class A**: Effective against severe external fire exposure
        - **Class B**: Effective against moderate external fire exposure
        - **Class C**: Effective against light external fire exposure
        - **Unrated**: Does not meet minimum requirements

        **Key Tests:**
        - MST 23: Fire Test
        - MST 01: Visual Inspection
        - MST 12: Hot Spot Endurance
        - MST 50: Reverse Current Overload
        """)

# Initialize session state
if 'fire_resistance' not in st.session_state:
    st.session_state.fire_resistance = {
        'completed': False,
        'timestamp': None
    }

# Main assessment tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🧱 Material Assessment",
    "⚡ Electrical Safety",
    "🏗️ Installation Compliance",
    "🌍 Environmental Factors",
    "📊 Overall Rating & Results"
])

# ===== TAB 1: MATERIAL ASSESSMENT =====
with tab1:
    st.header("Material Fire Resistance Assessment")
    st.markdown("Assess fire resistance properties of PV module materials per IEC 61730-2 MST 23")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Backsheet & Encapsulation")

        backsheet_material = st.selectbox(
            "Backsheet Material Type",
            ['TPT', 'TPE', 'PET', 'PVF', 'PVDF', 'OTHER'],
            help="Type of backsheet material used in modules"
        )

        backsheet_fire_rating = st.selectbox(
            "Backsheet Fire Rating (UL 94)",
            ['V-0', 'V-1', 'V-2', 'HB', 'NONE'],
            help="UL 94 flammability rating"
        )

        encapsulant_type = st.selectbox(
            "Encapsulant Material",
            ['SILICONE', 'POE', 'EVA', 'PVB', 'TPU'],
            help="Encapsulant material type"
        )

        glass_thickness_mm = st.number_input(
            "Front Glass Thickness (mm)",
            min_value=2.0,
            max_value=8.0,
            value=3.2,
            step=0.1,
            help="Thickness of front tempered glass"
        )

    with col2:
        st.subheader("Frame & Junction Box")

        frame_material = st.selectbox(
            "Frame Material",
            ['ALUMINUM', 'STEEL', 'FRAMELESS', 'COMPOSITE'],
            help="Module frame material type"
        )

        junction_box_material = st.selectbox(
            "Junction Box Material",
            ['METAL', 'POLYCARBONATE', 'ABS', 'PLASTIC'],
            help="Junction box housing material"
        )

        protective_coating = st.checkbox(
            "Fire-Resistant Protective Coating Applied",
            value=False,
            help="Additional fire-resistant coating on module"
        )

    if st.button("🔬 Assess Material Fire Resistance", type="primary", key="assess_material"):
        with st.spinner("Analyzing material fire resistance..."):
            material_results = fire_resistance.assess_material_fire_resistance(
                backsheet_material=backsheet_material,
                backsheet_fire_rating=backsheet_fire_rating,
                frame_material=frame_material,
                junction_box_material=junction_box_material,
                encapsulant_type=encapsulant_type,
                glass_thickness_mm=glass_thickness_mm,
                protective_coating=protective_coating
            )

            st.session_state.fire_resistance['material'] = material_results

            # Display results
            st.success("✅ Material Assessment Complete!")

            col1, col2, col3 = st.columns(3)

            with col1:
                score_color = '#2ECC71' if material_results['resistance_score'] >= 0.70 else '#F39C12' if material_results['resistance_score'] >= 0.50 else '#E74C3C'
                st.markdown(f"""
                <div class="stat-box" style="background: {score_color};">
                    <h3>Resistance Score</h3>
                    <h1>{material_results['resistance_score']:.3f}</h1>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="stat-box">
                    <h3>Resistance Level</h3>
                    <h1>{material_results['resistance_level']}</h1>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown(f"""
                <div class="stat-box">
                    <h3>Fire Rating</h3>
                    <h1>{material_results['fire_rating']}</h1>
                </div>
                """, unsafe_allow_html=True)

            # Component breakdown chart
            breakdown_data = material_results['material_breakdown']
            fig = go.Figure(data=[
                go.Bar(
                    x=list(breakdown_data.keys()),
                    y=list(breakdown_data.values()),
                    marker_color=['#E74C3C', '#F39C12', '#3498DB', '#9B59B6', '#2ECC71'],
                    text=[f"{v:.3f}" for v in breakdown_data.values()],
                    textposition='auto'
                )
            ])
            fig.update_layout(
                title="Material Component Contribution to Fire Resistance",
                xaxis_title="Component",
                yaxis_title="Weighted Score",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

            # Risk factors and recommendations
            if material_results['risk_factors']:
                st.warning("⚠️ **Risk Factors Identified:**")
                for risk in material_results['risk_factors']:
                    st.markdown(f"- {risk}")

            if material_results['recommendations']:
                st.info("💡 **Recommendations:**")
                for rec in material_results['recommendations']:
                    st.markdown(f"- {rec}")

# ===== TAB 2: ELECTRICAL SAFETY =====
with tab2:
    st.header("Electrical Fire Safety Assessment")
    st.markdown("Evaluate electrical components and protection systems per IEC 61730-2 MST 50")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Electrical Components")

        junction_box_rating = st.selectbox(
            "Junction Box Rating",
            ['UL_1741', 'UL_1703', 'IEC_60529_IP67', 'BASIC'],
            help="Junction box certification standard"
        )

        wire_insulation_type = st.selectbox(
            "Wire Insulation Type",
            ['THHN_90C', 'THWN_75C', 'TW_60C'],
            help="Wire insulation temperature rating"
        )

        conduit_type = st.selectbox(
            "Conduit Type",
            ['METALLIC', 'PVC_SCHEDULE_80', 'PVC_SCHEDULE_40', 'FLEXIBLE'],
            help="Electrical conduit material"
        )

        max_system_voltage = st.number_input(
            "Maximum System Voltage (VDC)",
            min_value=0.0,
            max_value=1500.0,
            value=600.0,
            step=50.0,
            help="Maximum DC system voltage"
        )

    with col2:
        st.subheader("Protection Systems")

        has_arc_fault_protection = st.checkbox(
            "Arc Fault Circuit Interrupter (AFCI) Installed",
            value=True,
            help="Arc fault protection per NEC 690.11"
        )

        has_ground_fault_protection = st.checkbox(
            "Ground Fault Protection Installed",
            value=True,
            help="Ground fault protection per NEC 690.5"
        )

        conductor_sizing_adequate = st.checkbox(
            "Conductors Properly Sized (125% of Isc)",
            value=True,
            help="Conductor sizing per NEC 690.8"
        )

        dc_disconnect_rated = st.checkbox(
            "DC-Rated Disconnect Switches",
            value=True,
            help="Disconnect switches rated for DC operation"
        )

    if st.button("⚡ Assess Electrical Fire Safety", type="primary", key="assess_electrical"):
        with st.spinner("Analyzing electrical fire safety..."):
            electrical_results = fire_resistance.assess_electrical_fire_safety(
                junction_box_rating=junction_box_rating,
                wire_insulation_type=wire_insulation_type,
                conduit_type=conduit_type,
                has_arc_fault_protection=has_arc_fault_protection,
                has_ground_fault_protection=has_ground_fault_protection,
                conductor_sizing_adequate=conductor_sizing_adequate,
                max_system_voltage=max_system_voltage,
                dc_disconnect_rated=dc_disconnect_rated
            )

            st.session_state.fire_resistance['electrical'] = electrical_results

            st.success("✅ Electrical Assessment Complete!")

            col1, col2 = st.columns(2)

            with col1:
                score_color = '#2ECC71' if electrical_results['safety_score'] >= 0.70 else '#F39C12' if electrical_results['safety_score'] >= 0.50 else '#E74C3C'
                st.markdown(f"""
                <div class="stat-box" style="background: {score_color};">
                    <h3>Safety Score</h3>
                    <h1>{electrical_results['safety_score']:.3f}</h1>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="stat-box">
                    <h3>Safety Level</h3>
                    <h1>{electrical_results['safety_level']}</h1>
                </div>
                """, unsafe_allow_html=True)

            # Component breakdown chart
            breakdown_data = electrical_results['electrical_breakdown']
            fig = go.Figure(data=[
                go.Bar(
                    x=list(breakdown_data.keys()),
                    y=list(breakdown_data.values()),
                    marker_color=['#3498DB', '#9B59B6', '#E67E22', '#1ABC9C', '#E74C3C', '#F39C12'],
                    text=[f"{v:.3f}" for v in breakdown_data.values()],
                    textposition='auto'
                )
            ])
            fig.update_layout(
                title="Electrical Component Contribution to Fire Safety",
                xaxis_title="Component",
                yaxis_title="Weighted Score",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

            # Risk factors and recommendations
            if electrical_results['risk_factors']:
                st.warning("⚠️ **Risk Factors Identified:**")
                for risk in electrical_results['risk_factors']:
                    st.markdown(f"- {risk}")

            if electrical_results['recommendations']:
                st.info("💡 **Recommendations:**")
                for rec in electrical_results['recommendations']:
                    st.markdown(f"- {rec}")

# ===== TAB 3: INSTALLATION COMPLIANCE =====
with tab3:
    st.header("Installation Fire Compliance Assessment")
    st.markdown("Evaluate installation fire safety per IEC 61730-2 requirements")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Installation Configuration")

        mounting_type = st.selectbox(
            "Mounting Type",
            ['GROUND_MOUNT', 'FLAT_ROOF_BALLASTED', 'SLOPED_ROOF_ATTACHED', 'BUILDING_INTEGRATED'],
            help="Type of PV system mounting"
        )

        roof_penetrations = st.number_input(
            "Number of Roof Penetrations",
            min_value=0,
            max_value=100,
            value=0,
            step=1,
            help="Count of roof penetrations for mounting or conduit"
        )

        fire_barrier_installed = st.checkbox(
            "Fire Barrier Installed",
            value=False,
            help="Fire-rated barrier between modules and roof"
        )

        roof_access_adequate = st.checkbox(
            "Adequate Roof Access for Emergency Responders",
            value=True,
            help="Clear access pathways per fire code"
        )

    with col2:
        st.subheader("Clearance Distances (mm)")

        clearance_distances = {}

        clearance_distances['roof_penetration_min'] = st.number_input(
            "Roof Penetration Clearance",
            min_value=0,
            max_value=500,
            value=100,
            step=10,
            help="Minimum clearance around roof penetrations (mm)"
        )

        clearance_distances['junction_box_spacing'] = st.number_input(
            "Junction Box Spacing",
            min_value=0,
            max_value=200,
            value=50,
            step=5,
            help="Spacing between junction boxes (mm)"
        )

        clearance_distances['combiner_box_clearance'] = st.number_input(
            "Combiner Box Clearance",
            min_value=0,
            max_value=500,
            value=150,
            step=10,
            help="Clearance around combiner boxes (mm)"
        )

        clearance_distances['inverter_clearance'] = st.number_input(
            "Inverter Clearance",
            min_value=0,
            max_value=1000,
            value=300,
            step=10,
            help="Clearance around inverter (mm)"
        )

    st.subheader("Fire Protection Systems")

    col3, col4 = st.columns(2)

    with col3:
        fire_suppression_type = st.selectbox(
            "Fire Suppression System",
            ['AUTOMATIC_SPRINKLER', 'MANUAL_EXTINGUISHER', 'NONE'],
            help="Type of fire suppression available"
        )

    with col4:
        building_fire_rating = st.selectbox(
            "Building Fire Rating",
            ['TYPE_I', 'TYPE_II', 'TYPE_III', 'TYPE_IV', 'TYPE_V'],
            help="Building construction fire resistance type"
        )

    if st.button("🏗️ Assess Installation Compliance", type="primary", key="assess_installation"):
        with st.spinner("Analyzing installation fire compliance..."):
            installation_results = fire_resistance.assess_installation_fire_compliance(
                mounting_type=mounting_type,
                roof_penetrations=roof_penetrations,
                clearance_distances=clearance_distances,
                fire_barrier_installed=fire_barrier_installed,
                fire_suppression_type=fire_suppression_type,
                building_fire_rating=building_fire_rating,
                roof_access_adequate=roof_access_adequate
            )

            st.session_state.fire_resistance['installation'] = installation_results

            st.success("✅ Installation Assessment Complete!")

            col1, col2 = st.columns(2)

            with col1:
                score_color = '#2ECC71' if installation_results['compliance_score'] >= 0.70 else '#F39C12' if installation_results['compliance_score'] >= 0.50 else '#E74C3C'
                st.markdown(f"""
                <div class="stat-box" style="background: {score_color};">
                    <h3>Compliance Score</h3>
                    <h1>{installation_results['compliance_score']:.3f}</h1>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="stat-box">
                    <h3>Compliance Level</h3>
                    <h1>{installation_results['compliance_level'].replace('_', ' ')}</h1>
                </div>
                """, unsafe_allow_html=True)

            # Compliance items
            if installation_results['compliance_items']:
                st.success("✅ **Compliance Items:**")
                for item in installation_results['compliance_items']:
                    st.markdown(f"- {item}")

            # Component breakdown chart
            breakdown_data = installation_results['installation_breakdown']
            fig = go.Figure(data=[
                go.Bar(
                    x=list(breakdown_data.keys()),
                    y=list(breakdown_data.values()),
                    marker_color=['#E74C3C', '#F39C12', '#3498DB', '#9B59B6', '#2ECC71', '#1ABC9C'],
                    text=[f"{v:.3f}" for v in breakdown_data.values()],
                    textposition='auto'
                )
            ])
            fig.update_layout(
                title="Installation Component Contribution to Fire Compliance",
                xaxis_title="Component",
                yaxis_title="Weighted Score",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

            # Risk factors and recommendations
            if installation_results['risk_factors']:
                st.warning("⚠️ **Risk Factors Identified:**")
                for risk in installation_results['risk_factors']:
                    st.markdown(f"- {risk}")

            if installation_results['recommendations']:
                st.info("💡 **Recommendations:**")
                for rec in installation_results['recommendations']:
                    st.markdown(f"- {rec}")

# ===== TAB 4: ENVIRONMENTAL FACTORS =====
with tab4:
    st.header("Environmental Fire Factors Assessment")
    st.markdown("Assess environmental conditions affecting fire risk")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Climate & Location")

        climate_zone = st.selectbox(
            "Climate Zone",
            ['COLD', 'TEMPERATE', 'TROPICAL', 'ARID'],
            help="Climate classification of installation location"
        )

        wildfire_risk_zone = st.selectbox(
            "Wildfire Risk Zone",
            ['MINIMAL', 'LOW', 'MODERATE', 'HIGH', 'EXTREME'],
            help="Wildfire risk level in area"
        )

        ambient_temp_max = st.number_input(
            "Maximum Ambient Temperature (°C)",
            min_value=-20.0,
            max_value=60.0,
            value=35.0,
            step=1.0,
            help="Highest expected ambient temperature"
        )

    with col2:
        st.subheader("Site Conditions")

        vegetation_proximity_m = st.number_input(
            "Vegetation Proximity (meters)",
            min_value=0.0,
            max_value=100.0,
            value=10.0,
            step=1.0,
            help="Distance to nearest vegetation"
        )

        wind_exposure = st.selectbox(
            "Wind Exposure Level",
            ['LOW', 'MODERATE', 'HIGH'],
            help="Wind exposure at installation site"
        )

        historical_fire_incidents = st.number_input(
            "Historical Fire Incidents (last 10 years)",
            min_value=0,
            max_value=50,
            value=0,
            step=1,
            help="Number of fire incidents in area"
        )

    if st.button("🌍 Assess Environmental Factors", type="primary", key="assess_environmental"):
        with st.spinner("Analyzing environmental fire factors..."):
            environmental_results = fire_resistance.assess_environmental_fire_factors(
                climate_zone=climate_zone,
                wildfire_risk_zone=wildfire_risk_zone,
                ambient_temp_max=ambient_temp_max,
                vegetation_proximity_m=vegetation_proximity_m,
                wind_exposure=wind_exposure,
                historical_fire_incidents=historical_fire_incidents
            )

            st.session_state.fire_resistance['environmental'] = environmental_results

            st.success("✅ Environmental Assessment Complete!")

            col1, col2 = st.columns(2)

            with col1:
                score_color = '#2ECC71' if environmental_results['environmental_score'] >= 0.70 else '#F39C12' if environmental_results['environmental_score'] >= 0.50 else '#E74C3C'
                st.markdown(f"""
                <div class="stat-box" style="background: {score_color};">
                    <h3>Environmental Score</h3>
                    <h1>{environmental_results['environmental_score']:.3f}</h1>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="stat-box">
                    <h3>Risk Level</h3>
                    <h1>{environmental_results['risk_level']}</h1>
                </div>
                """, unsafe_allow_html=True)

            # Environmental factors breakdown chart
            breakdown_data = environmental_results['environmental_breakdown']
            fig = go.Figure(data=[
                go.Bar(
                    x=list(breakdown_data.keys()),
                    y=list(breakdown_data.values()),
                    marker_color=['#E74C3C', '#F39C12', '#3498DB', '#9B59B6', '#2ECC71', '#1ABC9C'],
                    text=[f"{v:.3f}" for v in breakdown_data.values()],
                    textposition='auto'
                )
            ])
            fig.update_layout(
                title="Environmental Factor Contributions",
                xaxis_title="Factor",
                yaxis_title="Score",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

            # Risk factors and recommendations
            if environmental_results['risk_factors']:
                st.warning("⚠️ **Risk Factors Identified:**")
                for risk in environmental_results['risk_factors']:
                    st.markdown(f"- {risk}")

            if environmental_results['recommendations']:
                st.info("💡 **Recommendations:**")
                for rec in environmental_results['recommendations']:
                    st.markdown(f"- {rec}")

# ===== TAB 5: OVERALL RATING & RESULTS =====
with tab5:
    st.header("Overall Fire Resistance Rating")
    st.markdown("Comprehensive assessment results per IEC 61730 standard")

    # Check if all assessments are complete
    required_assessments = ['material', 'electrical', 'installation', 'environmental']
    assessments_complete = all(
        key in st.session_state.fire_resistance
        for key in required_assessments
    )

    if not assessments_complete:
        st.warning("⚠️ **Please complete all assessments in the previous tabs before calculating overall rating.**")
        st.info("""
        Required assessments:
        1. Material Assessment
        2. Electrical Safety Assessment
        3. Installation Compliance Assessment
        4. Environmental Factors Assessment
        """)
    else:
        if st.button("🔥 Calculate Overall Fire Resistance Rating", type="primary", key="calculate_overall"):
            with st.spinner("Calculating overall fire resistance rating..."):
                overall_results = fire_resistance.calculate_overall_fire_resistance_rating(
                    material_assessment=st.session_state.fire_resistance['material'],
                    electrical_assessment=st.session_state.fire_resistance['electrical'],
                    installation_assessment=st.session_state.fire_resistance['installation'],
                    environmental_assessment=st.session_state.fire_resistance['environmental']
                )

                st.session_state.fire_resistance['overall'] = overall_results
                st.session_state.fire_resistance['completed'] = True
                st.session_state.fire_resistance['timestamp'] = datetime.now().isoformat()

                st.balloons()
                st.success("✅ **Overall Fire Resistance Rating Complete!**")

                # Fire Class Badge
                fire_class = overall_results['fire_class']
                fire_class_color = overall_results['fire_class_color']
                st.markdown(f"""
                <div class="fire-class-badge" style="background: {fire_class_color}; color: white;">
                    FIRE CLASS: {fire_class}
                </div>
                """, unsafe_allow_html=True)

                st.markdown(f"**{overall_results['fire_class_description']}**")

                # Key metrics
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.markdown(f"""
                    <div class="stat-box" style="background: {overall_results['severity_color']};">
                        <h3>Overall Score</h3>
                        <h1>{overall_results['overall_score']:.3f}</h1>
                    </div>
                    """, unsafe_allow_html=True)

                with col2:
                    cert_color = '#2ECC71' if 'CERTIFIED' in overall_results['certification_status'] else '#E74C3C'
                    st.markdown(f"""
                    <div class="stat-box" style="background: {cert_color};">
                        <h3>Certification</h3>
                        <h2>{overall_results['certification_status'].replace('_', ' ')}</h2>
                    </div>
                    """, unsafe_allow_html=True)

                with col3:
                    st.markdown(f"""
                    <div class="stat-box">
                        <h3>Severity Level</h3>
                        <h2>{overall_results['severity_level']}</h2>
                    </div>
                    """, unsafe_allow_html=True)

                with col4:
                    validation_color = '#2ECC71' if overall_results['validation_results']['is_valid'] else '#E74C3C'
                    validation_status = 'PASSED' if overall_results['validation_results']['is_valid'] else 'FAILED'
                    st.markdown(f"""
                    <div class="stat-box" style="background: {validation_color};">
                        <h3>Validation</h3>
                        <h2>{validation_status}</h2>
                    </div>
                    """, unsafe_allow_html=True)

                # Category scores comparison chart
                st.subheader("Category Scores Comparison")
                category_scores = overall_results['category_scores']

                fig = go.Figure()

                fig.add_trace(go.Bar(
                    name='Category Scores',
                    x=list(category_scores.keys()),
                    y=list(category_scores.values()),
                    marker_color=['#E74C3C', '#F39C12', '#3498DB', '#2ECC71'],
                    text=[f"{v:.3f}" for v in category_scores.values()],
                    textposition='auto'
                ))

                fig.add_hline(
                    y=0.60,
                    line_dash="dash",
                    line_color="red",
                    annotation_text="Minimum Threshold"
                )

                fig.update_layout(
                    title="Fire Resistance Category Scores",
                    xaxis_title="Assessment Category",
                    yaxis_title="Score",
                    height=400,
                    yaxis_range=[0, 1]
                )

                st.plotly_chart(fig, use_container_width=True)

                # Weighted contributions pie chart
                st.subheader("Weighted Contributions to Overall Score")
                weighted_contrib = overall_results['weighted_contributions']

                fig = go.Figure(data=[go.Pie(
                    labels=list(weighted_contrib.keys()),
                    values=list(weighted_contrib.values()),
                    marker_colors=['#E74C3C', '#F39C12', '#3498DB', '#2ECC71'],
                    textinfo='label+percent',
                    hovertemplate='%{label}<br>Contribution: %{value:.3f}<extra></extra>'
                )])

                fig.update_layout(
                    title="Category Contributions to Overall Fire Resistance",
                    height=400
                )

                st.plotly_chart(fig, use_container_width=True)

                # Validation Results
                st.subheader("Validation Results")
                validation = overall_results['validation_results']

                st.markdown(f"""
                **Validation Status:** {'✅ PASSED' if validation['is_valid'] else '❌ FAILED'}
                **Pass Count:** {validation['pass_count']} / {validation['pass_count'] + validation['fail_count']}
                **Timestamp:** {validation['validation_timestamp']}
                """)

                # Validation items table
                validation_df = pd.DataFrame(validation['validation_items'])
                st.dataframe(validation_df, use_container_width=True, hide_index=True)

                # Required Tests
                st.subheader("Required Tests")
                for test in overall_results['required_tests']:
                    st.markdown(f"- {test}")

                # Required Certifications
                st.subheader("Required Certifications")
                for cert in overall_results['required_certifications']:
                    st.markdown(f"- {cert}")

                # Risk Factors
                if overall_results['all_risk_factors']:
                    st.subheader("⚠️ All Risk Factors")
                    st.warning(f"**Total Risk Factors: {overall_results['risk_factor_count']}**")
                    for i, risk in enumerate(overall_results['all_risk_factors'], 1):
                        st.markdown(f"{i}. {risk}")

                # Recommendations
                if overall_results['all_recommendations']:
                    st.subheader("💡 All Recommendations")
                    st.info(f"**Total Recommendations: {overall_results['recommendation_count']}**")
                    for i, rec in enumerate(overall_results['all_recommendations'], 1):
                        st.markdown(f"{i}. {rec}")

                # Traceability Data
                with st.expander("📋 Traceability & Audit Trail"):
                    traceability = overall_results['traceability']

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown(f"""
                        **Protocol ID:** {traceability['protocol_id']}
                        **Protocol Version:** {traceability['protocol_version']}
                        **Standard Reference:** {traceability['standard_reference']}
                        **Assessment ID:** {traceability['assessment_id']}
                        **Assessment Type:** {traceability['assessment_type']}
                        """)

                    with col2:
                        st.markdown(f"""
                        **Assessment Date:** {traceability['assessment_date']}
                        **Assessment Time:** {traceability['assessment_time']}
                        **Fire Class:** {traceability['fire_class_determined']}
                        **Validation Passed:** {'✅ Yes' if traceability['validation_passed'] else '❌ No'}
                        **Data Integrity Hash:** `{traceability['data_integrity_hash']}`
                        """)

                # JSON Export
                st.subheader("📥 Export Protocol Data")

                col1, col2 = st.columns(2)

                with col1:
                    json_data = fire_resistance.export_protocol_data_json(overall_results)
                    st.download_button(
                        label="📄 Download JSON Report",
                        data=json_data,
                        file_name=f"fire_resistance_protocol_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )

                with col2:
                    # Export as CSV summary
                    summary_data = {
                        'Metric': [
                            'Overall Score',
                            'Fire Class',
                            'Material Score',
                            'Electrical Score',
                            'Installation Score',
                            'Environmental Score',
                            'Certification Status',
                            'Validation Status'
                        ],
                        'Value': [
                            overall_results['overall_score'],
                            overall_results['fire_class'],
                            category_scores['material'],
                            category_scores['electrical'],
                            category_scores['installation'],
                            category_scores['environmental'],
                            overall_results['certification_status'],
                            'PASSED' if validation['is_valid'] else 'FAILED'
                        ]
                    }
                    summary_df = pd.DataFrame(summary_data)
                    csv_data = summary_df.to_csv(index=False)

                    st.download_button(
                        label="📊 Download CSV Summary",
                        data=csv_data,
                        file_name=f"fire_resistance_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )

# Display saved results if available
if st.session_state.fire_resistance.get('completed') and st.session_state.fire_resistance.get('overall'):
    with st.expander("📊 View Saved Assessment Results", expanded=False):
        overall = st.session_state.fire_resistance['overall']
        st.markdown(f"""
        ### Saved Assessment
        **Fire Class:** {overall['fire_class']}
        **Overall Score:** {overall['overall_score']:.3f}
        **Certification:** {overall['certification_status']}
        **Timestamp:** {st.session_state.fire_resistance['timestamp']}
        """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #7F8C8D; padding: 1rem;">
    Fire Resistance Protocol (FIRE-001) | IEC 61730:2016 Standard | Solar PPA Financial Platform
</div>
""", unsafe_allow_html=True)
