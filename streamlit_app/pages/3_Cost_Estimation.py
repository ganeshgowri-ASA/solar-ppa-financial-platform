"""
Module 3: Cost Estimation
Calculate CAPEX, OPEX, and lifecycle costs
"""
import streamlit as st
import sys
from pathlib import Path

app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

from utils.styling import load_css, display_header
from utils.session_state import initialize_session_state, update_module_status, get_module_status
from components.sidebar import render_sidebar, show_module_dependencies
from components.footer import render_compact_footer
from components.charts import create_cost_breakdown_chart
from components.data_tables import create_cost_table

st.set_page_config(page_title="Cost Estimation - Solar PPA Platform", page_icon="💰", layout="wide")

initialize_session_state()
load_css()
render_sidebar()
show_module_dependencies(3)

display_header("Module 3: Cost Estimation", "Calculate CAPEX, OPEX, and lifecycle costs")

if get_module_status(2) != "complete":
    st.warning("⚠️ Recommended: Complete Module 2 (Energy Modeling) first for accurate cost estimates.")

with st.expander("ℹ️ Module Instructions", expanded=False):
    st.markdown("""
    ### Objective
    Estimate all capital and operating costs for the solar PPA project.

    ### Cost Components
    - **CAPEX**: Equipment, installation, soft costs
    - **OPEX**: Maintenance, insurance, monitoring

    ### Typical Costs (2024)
    - Solar panels: $0.40-0.70/W
    - Total installed cost: $1.50-2.50/W
    - Annual O&M: $15-25/kW/year
    """)

if st.session_state.module_status.get(3) == "pending":
    update_module_status(3, "in_progress")

# Get system capacity from previous module
system_capacity = st.session_state.energy_model.get('system_capacity_kw', 0)

if system_capacity > 0:
    st.info(f"📊 System Capacity: {system_capacity:,.2f} kW (from Energy Modeling)")
else:
    st.warning("⚠️ Please complete Energy Modeling first to set system capacity.")

st.markdown("---")
st.markdown("### 💵 CAPEX (Capital Expenditure)")

st.markdown("#### Equipment Costs")

col1, col2 = st.columns(2)

with col1:
    panel_cost_per_w = st.number_input(
        "Panel Cost ($/W)",
        value=0.50,
        min_value=0.0,
        format="%.3f",
        help="Cost per watt for solar panels (typical: $0.40-0.70/W)"
    )

    total_panel_cost = system_capacity * 1000 * panel_cost_per_w
    st.metric("Total Panel Cost", f"${total_panel_cost:,.2f}")

with col2:
    inverter_cost_per_w = st.number_input(
        "Inverter Cost ($/W)",
        value=0.15,
        min_value=0.0,
        format="%.3f",
        help="Cost per watt for inverters (typical: $0.10-0.20/W)"
    )

    total_inverter_cost = system_capacity * 1000 * inverter_cost_per_w
    st.metric("Total Inverter Cost", f"${total_inverter_cost:,.2f}")

st.markdown("#### Installation & BOS Costs")

col1, col2 = st.columns(2)

with col1:
    mounting_cost_per_w = st.number_input(
        "Mounting System Cost ($/W)",
        value=0.20,
        min_value=0.0,
        format="%.3f",
        help="Racking and mounting structure cost (typical: $0.15-0.30/W)"
    )

    total_mounting_cost = system_capacity * 1000 * mounting_cost_per_w
    st.metric("Total Mounting Cost", f"${total_mounting_cost:,.2f}")

    electrical_cost_per_w = st.number_input(
        "Electrical/BOS Cost ($/W)",
        value=0.25,
        min_value=0.0,
        format="%.3f",
        help="Balance of system electrical costs (typical: $0.20-0.35/W)"
    )

    total_electrical_cost = system_capacity * 1000 * electrical_cost_per_w
    st.metric("Total Electrical/BOS Cost", f"${total_electrical_cost:,.2f}")

with col2:
    installation_cost_per_w = st.number_input(
        "Installation Labor ($/W)",
        value=0.30,
        min_value=0.0,
        format="%.3f",
        help="Labor and commissioning costs (typical: $0.25-0.40/W)"
    )

    total_installation_cost = system_capacity * 1000 * installation_cost_per_w
    st.metric("Total Installation Cost", f"${total_installation_cost:,.2f}")

    soft_costs_per_w = st.number_input(
        "Soft Costs ($/W)",
        value=0.20,
        min_value=0.0,
        format="%.3f",
        help="Permits, design, engineering, fees (typical: $0.15-0.30/W)"
    )

    total_soft_costs = system_capacity * 1000 * soft_costs_per_w
    st.metric("Total Soft Costs", f"${total_soft_costs:,.2f}")

# Calculate total CAPEX
total_capex = (total_panel_cost + total_inverter_cost + total_mounting_cost +
               total_electrical_cost + total_installation_cost + total_soft_costs)

st.markdown("---")
st.markdown("### 📊 Total CAPEX Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total CAPEX", f"${total_capex:,.2f}")

with col2:
    cost_per_watt = total_capex / (system_capacity * 1000) if system_capacity > 0 else 0
    st.metric("Cost per Watt", f"${cost_per_watt:.2f}/W")

    if cost_per_watt > 0:
        if cost_per_watt < 1.50:
            st.success("✅ Competitive pricing")
        elif cost_per_watt < 2.50:
            st.info("📊 Market rate pricing")
        else:
            st.warning("⚠️ Above market pricing")

with col3:
    cost_per_kw = total_capex / system_capacity if system_capacity > 0 else 0
    st.metric("Cost per kW", f"${cost_per_kw:,.0f}/kW")

# CAPEX breakdown chart
if total_capex > 0:
    capex_breakdown = {
        'Panels': total_panel_cost,
        'Inverters': total_inverter_cost,
        'Mounting': total_mounting_cost,
        'Electrical/BOS': total_electrical_cost,
        'Installation': total_installation_cost,
        'Soft Costs': total_soft_costs
    }

    fig = create_cost_breakdown_chart(capex_breakdown)
    st.plotly_chart(fig, use_container_width=True)

# OPEX Section
st.markdown("---")
st.markdown("### 🔧 OPEX (Operating Expenditure)")

col1, col2 = st.columns(2)

with col1:
    maintenance_per_kw = st.number_input(
        "Annual Maintenance ($/kW/year)",
        value=15.0,
        min_value=0.0,
        format="%.2f",
        help="Regular O&M costs (typical: $15-25/kW/year)"
    )

    annual_maintenance = system_capacity * maintenance_per_kw
    st.metric("Annual Maintenance Cost", f"${annual_maintenance:,.2f}")

    insurance_per_kw = st.number_input(
        "Annual Insurance ($/kW/year)",
        value=8.0,
        min_value=0.0,
        format="%.2f",
        help="Property and liability insurance (typical: $5-10/kW/year)"
    )

    annual_insurance = system_capacity * insurance_per_kw
    st.metric("Annual Insurance Cost", f"${annual_insurance:,.2f}")

with col2:
    monitoring_per_kw = st.number_input(
        "Annual Monitoring ($/kW/year)",
        value=3.0,
        min_value=0.0,
        format="%.2f",
        help="Remote monitoring and data systems (typical: $2-5/kW/year)"
    )

    annual_monitoring = system_capacity * monitoring_per_kw
    st.metric("Annual Monitoring Cost", f"${annual_monitoring:,.2f}")

    repairs_per_kw = st.number_input(
        "Annual Repairs/Reserve ($/kW/year)",
        value=5.0,
        min_value=0.0,
        format="%.2f",
        help="Component replacement reserve (typical: $3-8/kW/year)"
    )

    annual_repairs = system_capacity * repairs_per_kw
    st.metric("Annual Repairs Reserve", f"${annual_repairs:,.2f}")

# Total OPEX
total_annual_opex = annual_maintenance + annual_insurance + annual_monitoring + annual_repairs

st.markdown("---")
st.markdown("### 📊 Total OPEX Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Annual OPEX", f"${total_annual_opex:,.2f}")

with col2:
    opex_per_kw = total_annual_opex / system_capacity if system_capacity > 0 else 0
    st.metric("OPEX per kW", f"${opex_per_kw:.2f}/kW/year")

with col3:
    # Calculate lifetime OPEX (25 years typical)
    lifetime_opex = total_annual_opex * 25
    st.metric("25-Year OPEX", f"${lifetime_opex:,.2f}")

# Cost table
st.markdown("---")
st.markdown("### 📋 Detailed Cost Breakdown")

cost_data = {
    'capex': {
        'panels': total_panel_cost,
        'inverters': total_inverter_cost,
        'mounting': total_mounting_cost,
        'electrical': total_electrical_cost,
        'installation': total_installation_cost,
        'soft_costs': total_soft_costs,
        'total': total_capex
    },
    'opex': {
        'maintenance': annual_maintenance,
        'insurance': annual_insurance,
        'monitoring': annual_monitoring,
        'repairs': annual_repairs,
        'total_annual': total_annual_opex
    }
}

df = create_cost_table(cost_data)
st.dataframe(df, use_container_width=True, hide_index=True)

# Save button
st.markdown("---")

col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    if st.button("💾 Save Cost Estimation", type="primary", use_container_width=True):
        st.session_state.cost_data = cost_data

        update_module_status(3, "complete")
        st.success("✅ Cost estimation saved successfully!")
        st.balloons()
        st.info("👉 Next: Proceed to Module 4 (Financial Modeling) to analyze project economics.")

render_compact_footer()
