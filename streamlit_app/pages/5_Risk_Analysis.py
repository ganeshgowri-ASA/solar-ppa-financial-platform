"""
Module 5: Risk Analysis
Identify risks and perform sensitivity analysis
"""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd

app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

from utils.styling import load_css, display_header
from utils.session_state import initialize_session_state, update_module_status, get_module_status
from components.sidebar import render_sidebar, show_module_dependencies
from components.footer import render_compact_footer
from components.charts import create_npv_sensitivity_chart, create_risk_probability_chart
from components.data_tables import create_risk_register_table, render_editable_table

st.set_page_config(page_title="Risk Analysis - Solar PPA Platform", page_icon="⚠️", layout="wide")

initialize_session_state()
load_css()
render_sidebar()
show_module_dependencies(5)

display_header("Module 5: Risk Analysis", "Identify risks and perform sensitivity analysis")

if get_module_status(4) != "complete":
    st.warning("⚠️ Recommended: Complete Module 4 (Financial Modeling) first.")

with st.expander("ℹ️ Module Instructions", expanded=False):
    st.markdown("""
    ### Objective
    Identify and analyze project risks, perform sensitivity analysis.

    ### Risk Categories
    - **Technical**: Equipment, performance
    - **Financial**: Market rates, costs
    - **Regulatory**: Policy changes, permits
    - **Operational**: Maintenance, downtime

    ### Analysis Methods
    - Risk register
    - Sensitivity analysis
    - Scenario modeling
    """)

if st.session_state.module_status.get(5) == "pending":
    update_module_status(5, "in_progress")

# Get baseline NPV
base_npv = st.session_state.financial_model.get('npv', 0)
base_irr = st.session_state.financial_model.get('irr', 0)

st.markdown("---")
st.markdown("### 🎯 Sensitivity Analysis")

st.info(f"**Baseline Metrics:** NPV = ${base_npv:,.0f} | IRR = {base_irr:.2f}%")

# Sensitivity parameters
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Key Variables")

    # PPA Rate sensitivity
    ppa_variation = st.slider("PPA Rate Variation (%)", -50, 50, 0, 5,
                              help="Analyze impact of PPA rate changes")

    # System performance sensitivity
    performance_variation = st.slider("Performance Variation (%)", -50, 50, 0, 5,
                                     help="Analyze impact of system performance changes")

with col2:
    st.markdown("#### Cost Variables")

    # CAPEX sensitivity
    capex_variation = st.slider("CAPEX Variation (%)", -50, 50, 0, 5,
                                help="Analyze impact of capital cost changes")

    # OPEX sensitivity
    opex_variation = st.slider("OPEX Variation (%)", -50, 50, 0, 5,
                               help="Analyze impact of operating cost changes")

# Calculate sensitivity (simplified)
if base_npv != 0:
    st.markdown("#### 📊 Sensitivity Results")

    variations = [-20, -10, 0, 10, 20]

    # Simulate NPV changes for different parameters
    ppa_npvs = [base_npv * (1 + (v * 0.03)) for v in variations]  # Simplified
    performance_npvs = [base_npv * (1 + (v * 0.025)) for v in variations]
    capex_npvs = [base_npv * (1 - (v * 0.02)) for v in variations]
    opex_npvs = [base_npv * (1 - (v * 0.01)) for v in variations]

    sensitivity_data = {
        'PPA Rate': ppa_npvs,
        'System Performance': performance_npvs,
        'CAPEX': capex_npvs,
        'OPEX': opex_npvs
    }

    fig = create_npv_sensitivity_chart(base_npv, sensitivity_data)
    st.plotly_chart(fig, use_container_width=True)

    # Store sensitivity results
    st.session_state.risk_analysis['sensitivity_analysis'] = sensitivity_data

# Risk Register
st.markdown("---")
st.markdown("### 📋 Risk Register")

st.markdown("#### Technical Risks")

technical_risks_default = [
    {'category': 'Technical', 'description': 'Equipment failure', 'probability': 30, 'impact': 7, 'mitigation': 'Warranty, preventive maintenance'},
    {'category': 'Technical', 'description': 'Lower than expected performance', 'probability': 40, 'impact': 6, 'mitigation': 'Conservative estimates, monitoring'},
    {'category': 'Technical', 'description': 'Panel degradation exceeds estimate', 'probability': 25, 'impact': 5, 'mitigation': 'Quality panels, performance guarantee'}
]

tech_risks_df = render_editable_table(
    st.session_state.risk_analysis.get('technical_risks', technical_risks_default),
    ['category', 'description', 'probability', 'impact', 'mitigation'],
    key='technical_risks'
)

st.session_state.risk_analysis['technical_risks'] = tech_risks_df.to_dict('records')

st.markdown("#### Financial Risks")

financial_risks_default = [
    {'category': 'Financial', 'description': 'PPA rate below market', 'probability': 35, 'impact': 8, 'mitigation': 'Market research, flexible terms'},
    {'category': 'Financial', 'description': 'Interest rate increases', 'probability': 50, 'impact': 6, 'mitigation': 'Fixed-rate financing'},
    {'category': 'Financial', 'description': 'Cost overruns', 'probability': 40, 'impact': 7, 'mitigation': 'Contingency budget, fixed-price contracts'}
]

fin_risks_df = render_editable_table(
    st.session_state.risk_analysis.get('financial_risks', financial_risks_default),
    ['category', 'description', 'probability', 'impact', 'mitigation'],
    key='financial_risks'
)

st.session_state.risk_analysis['financial_risks'] = fin_risks_df.to_dict('records')

st.markdown("#### Regulatory Risks")

regulatory_risks_default = [
    {'category': 'Regulatory', 'description': 'Policy changes affecting incentives', 'probability': 30, 'impact': 8, 'mitigation': 'Conservative assumptions, lobbying'},
    {'category': 'Regulatory', 'description': 'Permitting delays', 'probability': 45, 'impact': 5, 'mitigation': 'Early engagement, experienced consultants'},
    {'category': 'Regulatory', 'description': 'Grid interconnection issues', 'probability': 25, 'impact': 9, 'mitigation': 'Pre-application study, backup plans'}
]

reg_risks_df = render_editable_table(
    st.session_state.risk_analysis.get('regulatory_risks', regulatory_risks_default),
    ['category', 'description', 'probability', 'impact', 'mitigation'],
    key='regulatory_risks'
)

st.session_state.risk_analysis['regulatory_risks'] = reg_risks_df.to_dict('records')

# Combined risk visualization
st.markdown("---")
st.markdown("### 📊 Risk Matrix Visualization")

all_risks = (tech_risks_df.to_dict('records') +
            fin_risks_df.to_dict('records') +
            reg_risks_df.to_dict('records'))

# Add name field for chart
for i, risk in enumerate(all_risks):
    risk['name'] = f"{risk['category'][:4]}-{i+1}"

fig = create_risk_probability_chart(all_risks)
st.plotly_chart(fig, use_container_width=True)

# Risk summary table
st.markdown("#### 📋 Complete Risk Register")
df_risks = create_risk_register_table(all_risks)
st.dataframe(df_risks, use_container_width=True, hide_index=True)

# Scenario Analysis
st.markdown("---")
st.markdown("### 🎲 Scenario Analysis")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("#### 📉 Worst Case")
    worst_npv = base_npv * 0.6  # 40% reduction
    worst_irr = base_irr * 0.7  # 30% reduction

    st.metric("NPV", f"${worst_npv:,.0f}", f"{-40}%")
    st.metric("IRR", f"{worst_irr:.2f}%", f"{-30}%")

    st.caption("Assumptions: Low performance, high costs, unfavorable market")

with col2:
    st.markdown("#### 📊 Base Case")
    st.metric("NPV", f"${base_npv:,.0f}", "0%")
    st.metric("IRR", f"{base_irr:.2f}%", "0%")

    st.caption("Assumptions: Expected performance and costs")

with col3:
    st.markdown("#### 📈 Best Case")
    best_npv = base_npv * 1.35  # 35% increase
    best_irr = base_irr * 1.25  # 25% increase

    st.metric("NPV", f"${best_npv:,.0f}", f"{+35}%")
    st.metric("IRR", f"{best_irr:.2f}%", f"{+25}%")

    st.caption("Assumptions: High performance, low costs, favorable market")

# Risk mitigation recommendations
st.markdown("---")
st.markdown("### 💡 Risk Mitigation Recommendations")

with st.expander("View Recommendations"):
    st.markdown("""
    #### Technical Risk Mitigation
    1. **Equipment Quality**: Use Tier 1 manufacturers with strong warranties
    2. **Performance Monitoring**: Implement real-time monitoring systems
    3. **Maintenance Plan**: Establish comprehensive O&M procedures
    4. **Insurance**: Obtain equipment breakdown and performance insurance

    #### Financial Risk Mitigation
    1. **Conservative Modeling**: Use conservative assumptions in financial models
    2. **Contingency Reserve**: Maintain 10-15% contingency budget
    3. **Fixed-Price Contracts**: Minimize cost uncertainty with fixed-price EPC
    4. **Hedging**: Consider financial instruments for rate protection

    #### Regulatory Risk Mitigation
    1. **Early Engagement**: Start permitting process early
    2. **Expert Support**: Hire experienced regulatory consultants
    3. **Stakeholder Management**: Build relationships with authorities
    4. **Alternative Plans**: Develop backup plans for regulatory scenarios

    #### Operational Risk Mitigation
    1. **Experienced Operator**: Select proven O&M provider
    2. **Spare Parts**: Maintain critical spare parts inventory
    3. **Training**: Ensure staff properly trained
    4. **Emergency Procedures**: Establish clear emergency protocols
    """)

# Save button
st.markdown("---")

col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    if st.button("💾 Save Risk Analysis", type="primary", use_container_width=True):
        update_module_status(5, "complete")
        st.success("✅ Risk analysis saved successfully!")
        st.balloons()
        st.info("👉 Next: Proceed to Module 6 (Contract Terms) to define PPA structure.")

render_compact_footer()
