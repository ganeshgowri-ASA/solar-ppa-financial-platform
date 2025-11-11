"""
Module 4: Financial Modeling
Analyze NPV, IRR, payback period, and LCOE
"""
import streamlit as st
import sys
from pathlib import Path
import numpy as np
import numpy_financial as npf

app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

from utils.styling import load_css, display_header
from utils.session_state import initialize_session_state, update_module_status, get_module_status
from components.sidebar import render_sidebar, show_module_dependencies
from components.footer import render_compact_footer
from components.charts import create_cash_flow_chart, create_revenue_chart, create_payback_period_chart
from components.data_tables import create_financial_summary_table, create_cash_flow_table

st.set_page_config(page_title="Financial Modeling - Solar PPA Platform", page_icon="📈", layout="wide")

initialize_session_state()
load_css()
render_sidebar()
show_module_dependencies(4)

display_header("Module 4: Financial Modeling", "Analyze project economics and financial viability")

if get_module_status(2) != "complete" or get_module_status(3) != "complete":
    st.warning("⚠️ Recommended: Complete Modules 2 (Energy) and 3 (Costs) first.")

with st.expander("ℹ️ Module Instructions", expanded=False):
    st.markdown("""
    ### Objective
    Evaluate the financial performance of the solar PPA project.

    ### Key Metrics
    - **NPV**: Net Present Value of cash flows
    - **IRR**: Internal Rate of Return
    - **Payback Period**: Time to recover investment
    - **LCOE**: Levelized Cost of Energy

    ### Typical Targets
    - NPV: Positive (>$0)
    - IRR: >10-12%
    - Payback: <10 years
    - LCOE: <$0.10/kWh
    """)

if st.session_state.module_status.get(4) == "pending":
    update_module_status(4, "in_progress")

# Get data from previous modules
system_capacity = st.session_state.energy_model.get('system_capacity_kw', 0)
annual_generation = st.session_state.energy_model.get('annual_generation_kwh', 0)
total_capex = st.session_state.cost_data.get('capex', {}).get('total', 0)
annual_opex = st.session_state.cost_data.get('opex', {}).get('total_annual', 0)

if annual_generation > 0:
    st.info(f"📊 System: {system_capacity:,.0f} kW | Generation: {annual_generation:,.0f} kWh/year | CAPEX: ${total_capex:,.0f}")
else:
    st.warning("⚠️ Please complete Energy Modeling and Cost Estimation first.")

st.markdown("---")
st.markdown("### 💲 Revenue Parameters")

col1, col2, col3 = st.columns(3)

with col1:
    ppa_rate = st.number_input(
        "PPA Rate ($/kWh)",
        value=float(st.session_state.financial_model.get('ppa_rate', 0.08)),
        min_value=0.0,
        max_value=1.0,
        format="%.4f",
        help="Power Purchase Agreement rate (typical: $0.05-0.15/kWh)"
    )

    if ppa_rate > 0:
        if ppa_rate < 0.05:
            st.info("💰 Low PPA rate")
        elif ppa_rate < 0.10:
            st.success("✅ Competitive rate")
        else:
            st.warning("⚠️ High PPA rate")

with col2:
    escalation_rate = st.number_input(
        "Annual Escalation Rate (%)",
        value=float(st.session_state.financial_model.get('escalation_rate', 2.0)),
        min_value=0.0,
        max_value=10.0,
        format="%.2f",
        help="Annual PPA rate increase (typical: 1-3%)"
    )

with col3:
    project_lifetime = st.number_input(
        "Project Lifetime (years)",
        value=int(st.session_state.financial_model.get('project_lifetime', 25)),
        min_value=1,
        max_value=50,
        help="PPA contract duration (typical: 20-25 years)"
    )

st.markdown("---")
st.markdown("### 📊 Financial Assumptions")

col1, col2, col3 = st.columns(3)

with col1:
    discount_rate = st.number_input(
        "Discount Rate (%)",
        value=float(st.session_state.financial_model.get('discount_rate', 8.0)),
        min_value=0.0,
        max_value=20.0,
        format="%.2f",
        help="Required rate of return (typical: 6-12%)"
    )

with col2:
    tax_rate = st.number_input(
        "Corporate Tax Rate (%)",
        value=21.0,
        min_value=0.0,
        max_value=50.0,
        format="%.2f",
        help="Corporate income tax rate"
    )

with col3:
    itc_rate = st.number_input(
        "Investment Tax Credit (%)",
        value=30.0,
        min_value=0.0,
        max_value=50.0,
        format="%.2f",
        help="Federal ITC (30% through 2032)"
    )

# Calculate financial metrics
if annual_generation > 0 and ppa_rate > 0:
    st.markdown("---")
    st.markdown("### 💰 Financial Projections")

    degradation_rate = st.session_state.energy_model.get('degradation_rate', 0.5)

    # Calculate year-by-year cash flows
    cash_flows = []
    revenue_projections = []
    cumulative_cash_flow = []
    cumulative = -total_capex  # Initial investment

    # Year 0: Investment + ITC
    itc_benefit = total_capex * (itc_rate / 100)
    cash_flows.append(-total_capex + itc_benefit)
    revenue_projections.append(itc_benefit)

    for year in range(1, project_lifetime + 1):
        # Revenue with degradation and escalation
        year_generation = annual_generation * ((1 - degradation_rate / 100) ** (year - 1))
        year_ppa_rate = ppa_rate * ((1 + escalation_rate / 100) ** (year - 1))
        year_revenue = year_generation * year_ppa_rate

        # Operating costs (escalate with inflation)
        year_opex = annual_opex * ((1 + 0.02) ** (year - 1))  # 2% inflation

        # Net cash flow (simplified - not including taxes in detail)
        net_cash_flow = year_revenue - year_opex

        cash_flows.append(net_cash_flow)
        revenue_projections.append(year_revenue)

        # Cumulative
        cumulative += net_cash_flow
        cumulative_cash_flow.append(cumulative)

    # Store projections
    st.session_state.financial_model['cash_flows'] = cash_flows
    st.session_state.financial_model['revenue_projections'] = revenue_projections

    # Calculate NPV
    npv = sum([cf / ((1 + discount_rate / 100) ** i) for i, cf in enumerate(cash_flows)])
    st.session_state.financial_model['npv'] = npv

    # Calculate IRR
    try:
        irr = npf.irr(cash_flows) * 100
        st.session_state.financial_model['irr'] = irr
    except:
        irr = 0
        st.session_state.financial_model['irr'] = 0

    # Calculate Payback Period
    payback_years = 0
    cumulative_check = 0
    for i, cf in enumerate(cash_flows):
        cumulative_check += cf
        if cumulative_check > 0:
            payback_years = i
            break

    if payback_years == 0:
        payback_years = project_lifetime  # Never pays back

    st.session_state.financial_model['payback_period'] = payback_years

    # Calculate LCOE
    total_costs_pv = total_capex + sum([annual_opex * ((1 + 0.02) ** (year - 1)) / ((1 + discount_rate / 100) ** year)
                                        for year in range(1, project_lifetime + 1)])
    total_energy_pv = sum([annual_generation * ((1 - degradation_rate / 100) ** (year - 1)) /
                          ((1 + discount_rate / 100) ** year)
                          for year in range(1, project_lifetime + 1)])

    lcoe = total_costs_pv / total_energy_pv if total_energy_pv > 0 else 0
    st.session_state.financial_model['lcoe'] = lcoe

    # Display key metrics
    st.markdown("#### 📊 Key Financial Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Net Present Value (NPV)",
            f"${npv:,.0f}",
            delta="Positive" if npv > 0 else "Negative",
            delta_color="normal" if npv > 0 else "inverse"
        )

    with col2:
        st.metric(
            "Internal Rate of Return (IRR)",
            f"{irr:.2f}%",
            delta="Above target" if irr > 10 else "Below target",
            delta_color="normal" if irr > 10 else "inverse"
        )

    with col3:
        st.metric(
            "Payback Period",
            f"{payback_years:.1f} years",
            delta="Good" if payback_years < 10 else "Long",
            delta_color="normal" if payback_years < 10 else "inverse"
        )

    with col4:
        st.metric(
            "LCOE",
            f"${lcoe:.4f}/kWh",
            delta="Competitive" if lcoe < 0.10 else "High",
            delta_color="normal" if lcoe < 0.10 else "inverse"
        )

    # Financial summary table
    st.markdown("---")
    st.markdown("#### 📋 Financial Summary")

    financial_data = {
        'ppa_rate': ppa_rate,
        'escalation_rate': escalation_rate,
        'project_lifetime': project_lifetime,
        'discount_rate': discount_rate,
        'npv': npv,
        'irr': irr,
        'payback_period': payback_years,
        'lcoe': lcoe
    }

    df = create_financial_summary_table(financial_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Cash flow chart
    st.markdown("---")
    st.markdown("#### 💵 Cash Flow Analysis")

    fig = create_cash_flow_chart(project_lifetime + 1, cash_flows)
    st.plotly_chart(fig, use_container_width=True)

    # Revenue chart
    fig = create_revenue_chart(project_lifetime, revenue_projections[1:])  # Skip year 0
    st.plotly_chart(fig, use_container_width=True)

    # Payback period chart
    fig = create_payback_period_chart(project_lifetime, cumulative_cash_flow)
    st.plotly_chart(fig, use_container_width=True)

    # Detailed cash flow table
    with st.expander("📊 Detailed Year-by-Year Cash Flow"):
        # Prepare data for table
        opex_list = [annual_opex * ((1 + 0.02) ** (year - 1)) for year in range(project_lifetime)]

        df_cf = create_cash_flow_table(
            project_lifetime,
            cash_flows[1:],  # Skip year 0
            revenue_projections[1:],
            opex_list
        )
        st.dataframe(df_cf, use_container_width=True, hide_index=True)

# Save button
st.markdown("---")

col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    if st.button("💾 Save Financial Model", type="primary", use_container_width=True):
        st.session_state.financial_model.update({
            'ppa_rate': ppa_rate,
            'escalation_rate': escalation_rate,
            'project_lifetime': project_lifetime,
            'discount_rate': discount_rate
        })

        update_module_status(4, "complete")
        st.success("✅ Financial model saved successfully!")
        st.balloons()
        st.info("👉 Next: Proceed to Module 5 (Risk Analysis) to evaluate project risks.")

render_compact_footer()
