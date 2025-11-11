"""
Module 6: Contract Terms
Define PPA structure, terms, and conditions
"""
import streamlit as st
import sys
from pathlib import Path

app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

from utils.styling import load_css, display_header
from utils.session_state import initialize_session_state, update_module_status
from components.sidebar import render_sidebar, show_module_dependencies
from components.footer import render_compact_footer

st.set_page_config(page_title="Contract Terms - Solar PPA Platform", page_icon="📜", layout="wide")

initialize_session_state()
load_css()
render_sidebar()
show_module_dependencies(6)

display_header("Module 6: Contract Terms", "Define PPA structure, terms, and conditions")

with st.expander("ℹ️ Module Instructions", expanded=False):
    st.markdown("""
    ### Objective
    Define the structure and key terms of the Power Purchase Agreement.

    ### Key Elements
    - Contract duration and structure
    - Payment terms and escalation
    - Performance guarantees
    - Termination clauses
    - Insurance requirements

    ### Typical PPA Terms
    - Duration: 20-25 years
    - Payment: Monthly based on generation
    - Escalation: 2-3% annually
    - Performance guarantee: 80-90% of expected
    """)

if st.session_state.module_status.get(6) == "pending":
    update_module_status(6, "in_progress")

st.markdown("---")
st.markdown("### 📋 Contract Structure")

col1, col2 = st.columns(2)

with col1:
    ppa_duration = st.number_input(
        "PPA Duration (years)",
        value=int(st.session_state.contract_terms.get('ppa_duration', 25)),
        min_value=1,
        max_value=50,
        help="Length of the power purchase agreement"
    )

    ppa_structure = st.selectbox(
        "PPA Structure",
        options=["Physical PPA", "Virtual PPA", "Sleeved PPA", "Corporate PPA"],
        index=0 if not st.session_state.contract_terms.get('ppa_structure') else
              ["Physical PPA", "Virtual PPA", "Sleeved PPA", "Corporate PPA"].index(
                  st.session_state.contract_terms.get('ppa_structure', 'Physical PPA')
              ),
        help="Type of PPA agreement"
    )

with col2:
    payment_frequency = st.selectbox(
        "Payment Frequency",
        options=["Monthly", "Quarterly", "Annually"],
        help="How often payments are made"
    )

    payment_basis = st.selectbox(
        "Payment Basis",
        options=["Actual Generation", "Expected Generation", "Capacity-based"],
        help="Basis for calculating payments"
    )

st.markdown("---")
st.markdown("### 💲 Pricing and Escalation")

col1, col2, col3 = st.columns(3)

with col1:
    base_ppa_rate = st.session_state.financial_model.get('ppa_rate', 0.08)
    st.metric("Base PPA Rate", f"${base_ppa_rate:.4f}/kWh", help="From Financial Modeling")

with col2:
    escalation = st.session_state.financial_model.get('escalation_rate', 2.0)
    st.metric("Annual Escalation", f"{escalation:.2f}%", help="From Financial Modeling")

with col3:
    year_10_rate = base_ppa_rate * ((1 + escalation / 100) ** 9)
    st.metric("Year 10 Rate (projected)", f"${year_10_rate:.4f}/kWh")

st.info("💡 Pricing terms are derived from Module 4 (Financial Modeling)")

st.markdown("---")
st.markdown("### ✅ Performance Guarantees")

col1, col2 = st.columns(2)

with col1:
    performance_guarantee = st.slider(
        "Minimum Performance Guarantee (%)",
        min_value=70,
        max_value=100,
        value=85,
        help="Minimum annual generation as % of expected (typical: 80-90%)"
    )

    availability_guarantee = st.slider(
        "System Availability Guarantee (%)",
        min_value=90,
        max_value=100,
        value=98,
        help="Minimum system uptime percentage"
    )

with col2:
    liquidated_damages = st.number_input(
        "Liquidated Damages Rate ($/kWh)",
        value=0.05,
        min_value=0.0,
        max_value=1.0,
        format="%.4f",
        help="Penalty rate for underperformance"
    )

    cure_period = st.number_input(
        "Cure Period (days)",
        value=30,
        min_value=0,
        max_value=365,
        help="Time allowed to remedy defaults"
    )

st.markdown("---")
st.markdown("### 📜 Termination Clauses")

st.markdown("#### Early Termination Events")

col1, col2 = st.columns(2)

with col1:
    st.checkbox("Force Majeure", value=True, help="Natural disasters, war, etc.")
    st.checkbox("Material Breach by Either Party", value=True)
    st.checkbox("Change in Law", value=True, help="Regulatory changes making project infeasible")
    st.checkbox("Equipment Failure Beyond Repair", value=True)

with col2:
    st.checkbox("Bankruptcy of Either Party", value=True)
    st.checkbox("Failure to Achieve Commercial Operation", value=True)
    st.checkbox("Mutual Agreement", value=True)
    st.checkbox("Chronic Underperformance", value=False)

st.markdown("#### Termination Payment")

termination_payment = st.radio(
    "Termination Payment Method",
    options=[
        "Fair Market Value of Project",
        "Remaining Book Value",
        "Pre-determined Schedule",
        "No Payment Required"
    ],
    help="How termination payment is calculated"
)

if termination_payment == "Pre-determined Schedule":
    st.info("💡 Consider creating a declining payment schedule based on project age")

st.markdown("---")
st.markdown("### 🛡️ Insurance Requirements")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Required Coverage")

    property_insurance = st.checkbox("Property/Equipment Insurance", value=True)
    property_limit = st.number_input(
        "Property Insurance Limit ($)",
        value=1000000,
        min_value=0,
        disabled=not property_insurance
    ) if property_insurance else 0

    liability_insurance = st.checkbox("General Liability Insurance", value=True)
    liability_limit = st.number_input(
        "Liability Limit ($)",
        value=5000000,
        min_value=0,
        disabled=not liability_insurance
    ) if liability_insurance else 0

with col2:
    st.markdown("#### Optional Coverage")

    performance_insurance = st.checkbox("Performance/Business Interruption", value=False)
    environmental_insurance = st.checkbox("Environmental Liability", value=False)
    cyber_insurance = st.checkbox("Cyber Security Insurance", value=False)

st.markdown("---")
st.markdown("### 🔄 Operations & Maintenance")

col1, col2 = st.columns(2)

with col1:
    om_responsibility = st.radio(
        "O&M Responsibility",
        options=["Owner/Developer", "Third-Party O&M Provider", "Shared Responsibility"],
        help="Who handles operations and maintenance"
    )

    reporting_frequency = st.selectbox(
        "Performance Reporting Frequency",
        options=["Daily", "Weekly", "Monthly", "Quarterly"],
        index=2,
        help="How often performance reports are provided"
    )

with col2:
    planned_outage = st.number_input(
        "Maximum Planned Outage (days/year)",
        value=5,
        min_value=0,
        max_value=30,
        help="Allowable planned maintenance downtime"
    )

    response_time = st.number_input(
        "Emergency Response Time (hours)",
        value=24,
        min_value=1,
        max_value=168,
        help="Maximum time to respond to system failures"
    )

st.markdown("---")
st.markdown("### 🏢 Additional Terms")

with st.expander("Assignment and Transfer Rights"):
    st.checkbox("Developer can assign to affiliated entities", value=True)
    st.checkbox("Offtaker consent required for third-party assignment", value=True)
    st.checkbox("Offtaker has right of first refusal on sale", value=False)

with st.expander("Dispute Resolution"):
    dispute_method = st.radio(
        "Primary Dispute Resolution Method",
        options=["Binding Arbitration", "Mediation then Litigation", "Direct Litigation", "Expert Determination"]
    )

    governing_law = st.text_input(
        "Governing Law Jurisdiction",
        placeholder="e.g., State of California",
        help="Which jurisdiction's laws govern the contract"
    )

with st.expander("Representations and Warranties"):
    warranty_period = st.number_input(
        "Equipment Warranty Period (years)",
        value=25,
        min_value=1,
        max_value=50,
        help="Manufacturer warranty duration"
    )

    workmanship_warranty = st.number_input(
        "Workmanship Warranty (years)",
        value=10,
        min_value=1,
        max_value=25,
        help="Installation workmanship warranty"
    )

st.markdown("---")
st.markdown("### 📝 Special Provisions")

special_provisions = st.text_area(
    "Additional Contract Terms or Notes",
    value=st.session_state.contract_terms.get('special_provisions', ''),
    placeholder="Enter any special provisions, conditions, or notes...",
    height=150,
    help="Document unique terms specific to this project"
)

# Summary
st.markdown("---")
st.markdown("### 📊 Contract Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Contract Duration", f"{ppa_duration} years")
    st.metric("Structure", ppa_structure)

with col2:
    st.metric("Performance Guarantee", f"{performance_guarantee}%")
    st.metric("Payment Basis", payment_basis)

with col3:
    st.metric("Property Insurance", f"${property_limit:,.0f}" if property_insurance else "Not Required")
    st.metric("Liability Insurance", f"${liability_limit:,.0f}" if liability_insurance else "Not Required")

# Save button
st.markdown("---")

col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    if st.button("💾 Save Contract Terms", type="primary", use_container_width=True):
        st.session_state.contract_terms = {
            'ppa_duration': ppa_duration,
            'ppa_structure': ppa_structure,
            'payment_terms': {
                'frequency': payment_frequency,
                'basis': payment_basis
            },
            'performance_guarantees': {
                'minimum_performance': performance_guarantee,
                'availability': availability_guarantee,
                'liquidated_damages_rate': liquidated_damages
            },
            'insurance_requirements': {
                'property': property_limit if property_insurance else 0,
                'liability': liability_limit if liability_insurance else 0,
                'performance': performance_insurance,
                'environmental': environmental_insurance
            },
            'operations': {
                'responsibility': om_responsibility,
                'reporting_frequency': reporting_frequency,
                'max_outage_days': planned_outage,
                'response_time_hours': response_time
            },
            'special_provisions': special_provisions
        }

        update_module_status(6, "complete")
        st.success("✅ Contract terms saved successfully!")
        st.balloons()
        st.info("👉 Next: Proceed to Module 7 (Reporting) to generate project documentation.")

render_compact_footer()
