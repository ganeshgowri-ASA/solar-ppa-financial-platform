"""
Module 8: Dashboard
Interactive dashboard with key metrics and visualizations
"""
import streamlit as st
import sys
from pathlib import Path

app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

from utils.styling import load_css, display_header
from utils.session_state import initialize_session_state, update_module_status, get_completion_percentage
from components.sidebar import render_sidebar
from components.footer import render_compact_footer
from components.charts import (
    create_energy_generation_chart,
    create_cost_breakdown_chart,
    create_cash_flow_chart,
    create_irr_comparison_chart,
    create_degradation_chart
)
from components.data_tables import create_module_status_table

st.set_page_config(page_title="Dashboard - Solar PPA Platform", page_icon="📊", layout="wide")

initialize_session_state()
load_css()
render_sidebar()

display_header("Module 8: Project Dashboard", "Interactive overview of key metrics and visualizations")

with st.expander("ℹ️ Dashboard Guide", expanded=False):
    st.markdown("""
    ### Dashboard Overview
    This dashboard provides a comprehensive view of your solar PPA project.

    ### Sections
    - **KPIs**: Key performance indicators at a glance
    - **Project Status**: Module completion tracking
    - **Financial Summary**: NPV, IRR, and other metrics
    - **Energy Production**: Generation forecasts and charts
    - **Cost Analysis**: CAPEX and OPEX breakdown
    - **Risk Overview**: Risk summary and mitigation status

    ### Features
    - Real-time updates as you modify data in other modules
    - Interactive charts with zoom and pan
    - Export capabilities for all visualizations
    """)

if st.session_state.module_status.get(8) == "pending":
    update_module_status(8, "in_progress")

# Project header
project_name = st.session_state.get('project_name', 'Untitled Project')
st.markdown(f"## {project_name}")

completion = get_completion_percentage()
st.progress(completion / 100, text=f"Project Completion: {completion:.0f}%")

st.markdown("---")

# KPIs Section
st.markdown("### 📊 Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

system_capacity = st.session_state.energy_model.get('system_capacity_kw', 0)
annual_generation = st.session_state.energy_model.get('annual_generation_kwh', 0)
total_capex = st.session_state.cost_data.get('capex', {}).get('total', 0)
npv = st.session_state.financial_model.get('npv', 0)
irr = st.session_state.financial_model.get('irr', 0)
payback = st.session_state.financial_model.get('payback_period', 0)
lcoe = st.session_state.financial_model.get('lcoe', 0)

with col1:
    st.metric(
        "System Capacity",
        f"{system_capacity:,.0f} kW",
        help="Total DC capacity of solar array"
    )

with col2:
    st.metric(
        "Year 1 Generation",
        f"{annual_generation:,.0f} kWh",
        help="Expected first-year energy production"
    )

with col3:
    st.metric(
        "Total CAPEX",
        f"${total_capex:,.0f}",
        help="Total capital expenditure"
    )

with col4:
    st.metric(
        "NPV",
        f"${npv:,.0f}",
        delta="Positive" if npv > 0 else "Negative",
        delta_color="normal" if npv > 0 else "inverse",
        help="Net present value of project"
    )

with col5:
    st.metric(
        "IRR",
        f"{irr:.2f}%",
        delta="Target met" if irr > 10 else "Below target",
        delta_color="normal" if irr > 10 else "inverse",
        help="Internal rate of return"
    )

st.markdown("---")

# Module Status
st.markdown("### ✅ Project Progress")

col1, col2 = st.columns([2, 1])

with col1:
    df_status = create_module_status_table(st.session_state.module_status)
    st.dataframe(df_status, use_container_width=True, hide_index=True)

with col2:
    completed = sum(1 for status in st.session_state.module_status.values() if status == "complete")

    st.metric("Modules Completed", f"{completed}/8")
    st.metric("Completion Rate", f"{completion:.0f}%")

    if completed == 8:
        st.success("🎉 All modules complete!")
    elif completed >= 4:
        st.info("📊 Project halfway complete")
    else:
        st.warning("⚠️ More modules to complete")

st.markdown("---")

# Financial Dashboard
st.markdown("### 💰 Financial Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("#### Return Metrics")
    st.metric("NPV", f"${npv:,.0f}")
    st.metric("IRR", f"{irr:.2f}%")
    st.metric("Payback Period", f"{payback:.1f} years")

with col2:
    st.markdown("#### Cost Metrics")
    st.metric("LCOE", f"${lcoe:.4f}/kWh")
    st.metric("Cost per Watt", f"${total_capex / (system_capacity * 1000):.2f}/W" if system_capacity > 0 else "$0.00/W")
    annual_opex = st.session_state.cost_data.get('opex', {}).get('total_annual', 0)
    st.metric("Annual OPEX", f"${annual_opex:,.0f}")

with col3:
    st.markdown("#### Revenue Metrics")
    ppa_rate = st.session_state.financial_model.get('ppa_rate', 0)
    st.metric("PPA Rate", f"${ppa_rate:.4f}/kWh")
    year1_revenue = annual_generation * ppa_rate
    st.metric("Year 1 Revenue", f"${year1_revenue:,.0f}")
    escalation = st.session_state.financial_model.get('escalation_rate', 0)
    st.metric("Annual Escalation", f"{escalation:.2f}%")

# Financial Assessment
if npv > 0 and irr > 10 and payback < 10:
    st.success("✅ **Project Status:** Financially viable with strong returns")
elif npv > 0:
    st.info("📊 **Project Status:** Positive NPV but some metrics need attention")
else:
    st.warning("⚠️ **Project Status:** Financial optimization recommended")

st.markdown("---")

# Charts Section
st.markdown("### 📈 Visual Analytics")

tab1, tab2, tab3, tab4 = st.tabs(["⚡ Energy", "💵 Costs", "📊 Cash Flow", "📉 Performance"])

with tab1:
    st.markdown("#### Monthly Energy Production")

    monthly_gen = st.session_state.energy_model.get('monthly_generation', [0] * 12)

    if sum(monthly_gen) > 0:
        fig = create_energy_generation_chart(monthly_gen)
        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            total_annual = sum(monthly_gen)
            st.metric("Total Annual", f"{total_annual:,.0f} kWh")

        with col2:
            avg_monthly = total_annual / 12
            st.metric("Average Monthly", f"{avg_monthly:,.0f} kWh")
    else:
        st.info("Complete Module 2 (Energy Modeling) to view energy production charts")

with tab2:
    st.markdown("#### Cost Breakdown")

    if total_capex > 0:
        capex_breakdown = {
            'Panels': st.session_state.cost_data.get('capex', {}).get('panels', 0),
            'Inverters': st.session_state.cost_data.get('capex', {}).get('inverters', 0),
            'Mounting': st.session_state.cost_data.get('capex', {}).get('mounting', 0),
            'Electrical/BOS': st.session_state.cost_data.get('capex', {}).get('electrical', 0),
            'Installation': st.session_state.cost_data.get('capex', {}).get('installation', 0),
            'Soft Costs': st.session_state.cost_data.get('capex', {}).get('soft_costs', 0)
        }

        fig = create_cost_breakdown_chart(capex_breakdown)
        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            largest_cost = max(capex_breakdown, key=capex_breakdown.get)
            st.metric("Largest Cost Component", largest_cost)

        with col2:
            largest_pct = (capex_breakdown[largest_cost] / total_capex) * 100
            st.metric("Percentage", f"{largest_pct:.1f}%")
    else:
        st.info("Complete Module 3 (Cost Estimation) to view cost charts")

with tab3:
    st.markdown("#### Project Cash Flow")

    cash_flows = st.session_state.financial_model.get('cash_flows', [])

    if cash_flows:
        project_lifetime = st.session_state.financial_model.get('project_lifetime', 25)

        fig = create_cash_flow_chart(project_lifetime + 1, cash_flows)
        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            total_cf = sum(cash_flows)
            st.metric("Total Cash Flow (nominal)", f"${total_cf:,.0f}")

        with col2:
            positive_years = sum(1 for cf in cash_flows if cf > 0)
            st.metric("Years with Positive CF", f"{positive_years}/{len(cash_flows)}")
    else:
        st.info("Complete Module 4 (Financial Modeling) to view cash flow analysis")

with tab4:
    st.markdown("#### System Performance Degradation")

    degradation_rate = st.session_state.energy_model.get('degradation_rate', 0.5)
    project_lifetime = st.session_state.financial_model.get('project_lifetime', 25)

    if system_capacity > 0:
        fig = create_degradation_chart(project_lifetime, system_capacity, degradation_rate)
        st.plotly_chart(fig, use_container_width=True)

        final_capacity = system_capacity * ((1 - degradation_rate / 100) ** project_lifetime)
        total_degradation = ((system_capacity - final_capacity) / system_capacity) * 100

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Year 1 Capacity", f"{system_capacity:,.0f} kW")

        with col2:
            st.metric(f"Year {project_lifetime} Capacity", f"{final_capacity:,.0f} kW",
                     delta=f"-{total_degradation:.1f}%", delta_color="inverse")
    else:
        st.info("Complete Module 2 (Energy Modeling) to view performance degradation")

# Risk Summary
st.markdown("---")
st.markdown("### ⚠️ Risk Overview")

all_risks = (st.session_state.risk_analysis.get('technical_risks', []) +
            st.session_state.risk_analysis.get('financial_risks', []) +
            st.session_state.risk_analysis.get('regulatory_risks', []))

if all_risks:
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Risks Identified", len(all_risks))

    with col2:
        high_risks = sum(1 for r in all_risks
                        if isinstance(r, dict) and r.get('probability', 0) * r.get('impact', 0) > 50)
        st.metric("High Priority Risks", high_risks)

    with col3:
        st.metric("Risk Categories", "3 (Technical, Financial, Regulatory)")

    # Risk distribution
    risk_counts = {
        'Technical': len(st.session_state.risk_analysis.get('technical_risks', [])),
        'Financial': len(st.session_state.risk_analysis.get('financial_risks', [])),
        'Regulatory': len(st.session_state.risk_analysis.get('regulatory_risks', []))
    }

    st.bar_chart(risk_counts)
else:
    st.info("Complete Module 5 (Risk Analysis) to view risk overview")

# Quick Actions
st.markdown("---")
st.markdown("### 🚀 Quick Actions")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📊 View Reports", use_container_width=True):
        st.switch_page("pages/7_Reporting.py")

with col2:
    if st.button("💾 Save Project", use_container_width=True):
        st.session_state.show_save_dialog = True
        st.rerun()

with col3:
    if st.button("🏠 Return Home", use_container_width=True):
        st.switch_page("Home.py")

# Mark module complete
if completion == 100:
    if st.session_state.module_status.get(8) != "complete":
        update_module_status(8, "complete")

        st.success("🎉 **Congratulations!** All modules completed!")
        st.balloons()

render_compact_footer()
