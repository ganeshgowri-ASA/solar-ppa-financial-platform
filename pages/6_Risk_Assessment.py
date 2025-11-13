"""
Risk Assessment Module
Comprehensive risk analysis across all project dimensions
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime
from utils import risk_assessment

st.set_page_config(page_title="Risk Assessment", page_icon="⚠️", layout="wide")

# Initialize session state if not already done
if 'project_data' not in st.session_state:
    st.session_state.project_data = {}
if 'site_survey' not in st.session_state:
    st.session_state.site_survey = {}
if 'solar_potential' not in st.session_state:
    st.session_state.solar_potential = {}
if 'financial_model' not in st.session_state:
    st.session_state.financial_model = {}
if 'weather_data' not in st.session_state:
    st.session_state.weather_data = {}
if 'risk_assessment' not in st.session_state:
    st.session_state.risk_assessment = {}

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
    <h1>⚠️ Risk Assessment</h1>
    <p>Comprehensive risk analysis across technical, financial, regulatory, environmental, and operational dimensions</p>
</div>
""", unsafe_allow_html=True)

# Check prerequisites
if not st.session_state.financial_model.get('completed'):
    st.warning("⚠️ Please complete Financial Modeling first")
    st.stop()

# Get data from previous modules
system_capacity = st.session_state.solar_potential.get('system_capacity', 100)
total_cost = st.session_state.financial_model.get('inputs', {}).get('total_cost', 250000)
ppa_rate = st.session_state.financial_model.get('inputs', {}).get('ppa_rate', 0.12)
current_rate = st.session_state.site_survey.get('current_rate', 0.15)
contract_term = st.session_state.financial_model.get('inputs', {}).get('contract_term', 25)
annual_production = st.session_state.solar_potential.get('production', {}).get('annual_kwh', 100000)
annual_revenue = annual_production * ppa_rate
weather_risk_score = st.session_state.weather_data.get('weather_risk', {}).get('overall_weather_risk_score', 3.0)

# Risk Assessment Inputs
st.markdown("## 📋 Risk Assessment Parameters")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Technical", "Financial", "Regulatory", "Environmental", "Operational"])

with tab1:
    st.markdown("### Technical Risk Factors")

    col1, col2 = st.columns(2)

    with col1:
        panel_age = st.number_input(
            "Panel Technology Age (years)",
            min_value=0,
            max_value=20,
            value=0,
            help="Age of the panel technology/model"
        )

        installer_experience = st.number_input(
            "Installer Experience (years)",
            min_value=0,
            max_value=50,
            value=10,
            help="Years of experience of installation company"
        )

    with col2:
        equipment_warranty = st.slider(
            "Equipment Warranty (years)",
            min_value=0,
            max_value=30,
            value=25,
            help="Panel and inverter warranty period"
        )

        has_monitoring = st.checkbox(
            "Real-time Monitoring System",
            value=True,
            help="Will the system have real-time monitoring?"
        )

with tab2:
    st.markdown("### Financial Risk Factors")

    col1, col2 = st.columns(2)

    with col1:
        customer_credit = st.selectbox(
            "Customer Credit Rating",
            ["Excellent", "Good", "Fair", "Poor"],
            index=1
        )

        financing_type = st.selectbox(
            "Financing Type",
            ["Cash", "Loan", "Lease", "PPA"],
            index=3
        )

    with col2:
        debt_equity_ratio = st.slider(
            "Debt-to-Equity Ratio",
            min_value=0.0,
            max_value=5.0,
            value=1.5,
            step=0.1,
            help="Leverage ratio for the project"
        )

with tab3:
    st.markdown("### Regulatory Risk Factors")

    col1, col2 = st.columns(2)

    with col1:
        state = st.text_input(
            "State/Region",
            value=st.session_state.project_data.get('location', '').split(',')[-1].strip() if ',' in st.session_state.project_data.get('location', '') else 'CA'
        )

        has_net_metering = st.session_state.site_survey.get('net_metering_available', True)
        st.checkbox(
            "Net Metering Available",
            value=has_net_metering,
            disabled=True,
            help="From site survey"
        )

    with col2:
        policy_stability = st.slider(
            "Policy Stability Score",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help="0 = Very unstable, 1 = Very stable"
        )

        interconnection_approved = st.checkbox(
            "Interconnection Approved",
            value=False
        )

        permits_obtained = st.checkbox(
            "All Permits Obtained",
            value=False
        )

with tab4:
    st.markdown("### Environmental Risk Factors")

    col1, col2 = st.columns(2)

    with col1:
        flood_zone = st.checkbox(
            "Located in Flood Zone",
            value=False
        )

    with col2:
        seismic_zone = st.slider(
            "Seismic Zone",
            min_value=0,
            max_value=4,
            value=2,
            help="0 = Minimal, 4 = Very High"
        )

with tab5:
    st.markdown("### Operational Risk Factors")

    col1, col2 = st.columns(2)

    with col1:
        distance_to_site = st.number_input(
            "Distance to Site (miles)",
            min_value=0,
            max_value=1000,
            value=50,
            help="Distance from service provider to site"
        )

        local_labor = st.checkbox(
            "Local Labor Available",
            value=True
        )

    with col2:
        spare_parts = st.checkbox(
            "Spare Parts Inventory",
            value=True
        )

        maintenance_plan = st.checkbox(
            "Maintenance Plan Defined",
            value=True
        )

        insurance_coverage = st.slider(
            "Insurance Coverage (%)",
            min_value=0,
            max_value=150,
            value=100
        )

st.markdown("---")

# Calculate Risk Assessment
st.markdown("## 📊 Risk Analysis Results")

if st.button("⚡ Calculate Risk Assessment", type="primary"):
    # Assess each risk category
    technical_risk = risk_assessment.assess_technical_risk(
        system_capacity,
        panel_age,
        installer_experience,
        equipment_warranty,
        has_monitoring
    )

    financial_risk = risk_assessment.assess_financial_risk(
        total_cost,
        ppa_rate,
        current_rate,
        contract_term,
        customer_credit,
        financing_type,
        debt_equity_ratio
    )

    regulatory_risk = risk_assessment.assess_regulatory_risk(
        state,
        has_net_metering,
        policy_stability,
        interconnection_approved,
        permits_obtained
    )

    latitude = st.session_state.project_data.get('latitude', 37.7749)
    longitude = st.session_state.project_data.get('longitude', -122.4194)

    environmental_risk = risk_assessment.assess_environmental_risk(
        latitude,
        longitude,
        weather_risk_score,
        flood_zone,
        seismic_zone
    )

    operational_risk = risk_assessment.assess_operational_risk(
        distance_to_site,
        local_labor,
        spare_parts,
        maintenance_plan,
        insurance_coverage
    )

    # Calculate overall risk
    overall_risk = risk_assessment.calculate_overall_project_risk(
        technical_risk,
        financial_risk,
        regulatory_risk,
        environmental_risk,
        operational_risk
    )

    # Monte Carlo simulation
    monte_carlo = risk_assessment.monte_carlo_risk_simulation(
        annual_production,
        annual_revenue,
        num_simulations=1000
    )

    # Store results
    st.session_state.risk_assessment = {
        'technical': technical_risk,
        'financial': financial_risk,
        'regulatory': regulatory_risk,
        'environmental': environmental_risk,
        'operational': operational_risk,
        'overall': overall_risk,
        'monte_carlo': monte_carlo,
        'completed': True,
        'completed_date': datetime.now().isoformat()
    }

    st.success("✅ Risk assessment completed!")

if 'overall' in st.session_state.risk_assessment:
    overall_risk = st.session_state.risk_assessment['overall']

    # Overall Risk Summary
    st.markdown("### 🎯 Overall Risk Rating")

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        # Risk rating with color coding
        risk_colors = {
            'A': '#2ECC71',
            'B': '#3498DB',
            'C': '#F39C12',
            'D': '#E67E22',
            'F': '#E74C3C'
        }

        risk_color = risk_colors.get(overall_risk['risk_rating'], '#95A5A6')

        st.markdown(f"""
        <div style='text-align: center; padding: 30px; background: {risk_color}; border-radius: 15px; color: white;'>
            <h1 style='margin: 0; font-size: 4rem;'>{overall_risk['risk_rating']}</h1>
            <h3 style='margin: 10px 0;'>{overall_risk['overall_risk_level']} Risk</h3>
            <p style='margin: 0; font-size: 1.2rem;'>Risk Score: {overall_risk['overall_risk_score']:.3f}</p>
        </div>
        """, unsafe_allow_html=True)

        st.info(overall_risk['recommendation'])

    # Risk Breakdown
    st.markdown("### 📊 Risk Category Breakdown")

    risk_categories = list(overall_risk['risk_breakdown'].keys())
    risk_scores = list(overall_risk['risk_breakdown'].values())

    fig_breakdown = go.Figure()

    colors = ['#FF6B35', '#004E89', '#F39C12', '#2ECC71', '#9B59B6']

    fig_breakdown.add_trace(go.Bar(
        y=risk_categories,
        x=risk_scores,
        orientation='h',
        marker_color=colors,
        text=[f"{score:.3f}" for score in risk_scores],
        textposition='auto',
    ))

    fig_breakdown.update_layout(
        xaxis_title="Risk Score",
        yaxis_title="Risk Category",
        height=400,
        xaxis_range=[0, 1]
    )

    st.plotly_chart(fig_breakdown, use_container_width=True)

    # Individual Risk Categories
    st.markdown("### 🔍 Detailed Risk Analysis")

    risk_tabs = st.tabs(["Technical", "Financial", "Regulatory", "Environmental", "Operational"])

    risk_data = [
        st.session_state.risk_assessment['technical'],
        st.session_state.risk_assessment['financial'],
        st.session_state.risk_assessment['regulatory'],
        st.session_state.risk_assessment['environmental'],
        st.session_state.risk_assessment['operational']
    ]

    for tab, data in zip(risk_tabs, risk_data):
        with tab:
            col1, col2 = st.columns([1, 2])

            with col1:
                st.metric("Risk Score", f"{data['risk_score']:.3f}")
                st.metric("Risk Level", data['risk_level'])

            with col2:
                if data['risk_factors']:
                    st.markdown("**Risk Factors:**")
                    for factor in data['risk_factors']:
                        st.markdown(f"- {factor}")
                else:
                    st.success("✅ No significant risk factors identified")

            st.markdown("**Mitigation Recommendations:**")
            for rec in data['mitigation_recommendations']:
                st.markdown(f"✓ {rec}")

    # Monte Carlo Simulation Results
    st.markdown("### 🎲 Monte Carlo Risk Simulation")

    st.info("1,000 simulations run to assess production and revenue variability")

    col1, col2 = st.columns(2)

    monte_carlo = st.session_state.risk_assessment['monte_carlo']

    with col1:
        st.markdown("#### Production Forecast (kWh)")

        prod_data = {
            'Percentile': ['P10 (Pessimistic)', 'P50 (Expected)', 'P90 (Optimistic)'],
            'Production (kWh)': [
                f"{monte_carlo['production']['p10']:,.0f}",
                f"{monte_carlo['production']['p50']:,.0f}",
                f"{monte_carlo['production']['p90']:,.0f}"
            ],
            'vs. Expected': [
                f"{((monte_carlo['production']['p10'] / monte_carlo['production']['p50']) - 1) * 100:+.1f}%",
                "0.0%",
                f"{((monte_carlo['production']['p90'] / monte_carlo['production']['p50']) - 1) * 100:+.1f}%"
            ]
        }

        st.dataframe(pd.DataFrame(prod_data), use_container_width=True, hide_index=True)

    with col2:
        st.markdown("#### Revenue Forecast ($)")

        rev_data = {
            'Percentile': ['P10 (Pessimistic)', 'P50 (Expected)', 'P90 (Optimistic)'],
            'Revenue ($)': [
                f"${monte_carlo['revenue']['p10']:,.0f}",
                f"${monte_carlo['revenue']['p50']:,.0f}",
                f"${monte_carlo['revenue']['p90']:,.0f}"
            ],
            'vs. Expected': [
                f"{((monte_carlo['revenue']['p10'] / monte_carlo['revenue']['p50']) - 1) * 100:+.1f}%",
                "0.0%",
                f"{((monte_carlo['revenue']['p90'] / monte_carlo['revenue']['p50']) - 1) * 100:+.1f}%"
            ]
        }

        st.dataframe(pd.DataFrame(rev_data), use_container_width=True, hide_index=True)

    # All risk factors and recommendations
    with st.expander("📋 Complete Risk Factor List"):
        st.markdown("**All Identified Risk Factors:**")
        for i, factor in enumerate(overall_risk['all_risk_factors'], 1):
            st.markdown(f"{i}. {factor}")

    with st.expander("💡 Complete Mitigation Plan"):
        st.markdown("**Recommended Mitigation Actions:**")
        for i, rec in enumerate(overall_risk['all_recommendations'], 1):
            st.markdown(f"{i}. {rec}")

else:
    st.info("👆 Click 'Calculate Risk Assessment' to run the comprehensive risk analysis")

st.markdown("---")

# Save button
col1, col2, col3 = st.columns([2, 1, 2])

with col2:
    if st.button("💾 Save Risk Assessment", type="primary", use_container_width=True):
        if st.session_state.risk_assessment.get('completed'):
            st.success("✅ Risk assessment saved successfully!")
            st.info("👉 Continue to **Report Generation** to create comprehensive PDF reports")
        else:
            st.error("Please calculate the risk assessment first")
