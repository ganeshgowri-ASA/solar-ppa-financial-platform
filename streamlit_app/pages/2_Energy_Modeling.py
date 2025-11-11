"""
Module 2: Energy Modeling
Model energy production, system performance, and degradation
"""
import streamlit as st
import sys
from pathlib import Path
import numpy as np

app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

from utils.styling import load_css, display_header
from utils.session_state import initialize_session_state, update_module_status, get_module_status
from utils.validators import validate_positive_number, validate_efficiency, validate_capacity_range
from components.sidebar import render_sidebar, show_module_dependencies
from components.footer import render_compact_footer
from components.charts import create_energy_generation_chart, create_degradation_chart

st.set_page_config(page_title="Energy Modeling - Solar PPA Platform", page_icon="⚡", layout="wide")

initialize_session_state()
load_css()
render_sidebar()
show_module_dependencies(2)

display_header("Module 2: Energy Modeling", "Model energy production and system performance")

# Check dependencies
if get_module_status(1) != "complete":
    st.warning("⚠️ Recommended: Complete Module 1 (Site Assessment) first for accurate modeling.")

with st.expander("ℹ️ Module Instructions", expanded=False):
    st.markdown("""
    ### Objective
    Calculate expected energy production based on site characteristics and system specifications.

    ### Required Information
    - System capacity and configuration
    - Panel specifications and efficiency
    - Performance ratio and losses
    - Degradation factors

    ### Outputs
    - Annual and monthly energy production estimates
    - Lifetime generation projections
    - Performance degradation analysis
    """)

if st.session_state.module_status.get(2) == "pending":
    update_module_status(2, "in_progress")

st.markdown("---")
st.markdown("### ⚙️ System Specifications")

col1, col2 = st.columns(2)

with col1:
    system_capacity = st.number_input(
        "System Capacity (kW DC)",
        value=float(st.session_state.energy_model.get('system_capacity_kw', 0.0)),
        min_value=0.0,
        format="%.2f",
        help="Total DC capacity of the solar array (typical: 100-10,000 kW)"
    )

    # Auto-calculate based on site area if available
    if st.button("📐 Estimate from Site Area"):
        site_area = st.session_state.site_data.get('area_sqm', 0)
        if site_area > 0:
            # Typical: 150-200W per m² (accounting for spacing)
            estimated_capacity = site_area * 0.15  # 150W/m² in kW
            st.session_state.energy_model['system_capacity_kw'] = estimated_capacity
            st.success(f"✅ Estimated capacity: {estimated_capacity:.2f} kW (based on {site_area:.0f} m² @ 150W/m²)")
            st.rerun()

with col2:
    panel_efficiency = st.number_input(
        "Panel Efficiency (%)",
        value=float(st.session_state.energy_model.get('panel_efficiency', 20.0)),
        min_value=0.0,
        max_value=30.0,
        format="%.2f",
        help="Solar panel conversion efficiency (typical: 18-22%)"
    )

    panel_count = st.number_input(
        "Number of Panels",
        value=int(st.session_state.energy_model.get('panel_count', 0)),
        min_value=0,
        help="Total number of solar panels in the array"
    )

st.markdown("---")
st.markdown("### 📊 Performance Parameters")

col1, col2, col3 = st.columns(3)

with col1:
    performance_ratio = st.number_input(
        "Performance Ratio (%)",
        value=float(st.session_state.energy_model.get('performance_ratio', 80.0)),
        min_value=0.0,
        max_value=100.0,
        format="%.2f",
        help="Overall system performance ratio (typical: 75-85%)"
    )

with col2:
    degradation_rate = st.number_input(
        "Annual Degradation Rate (%)",
        value=float(st.session_state.energy_model.get('degradation_rate', 0.5)),
        min_value=0.0,
        max_value=5.0,
        format="%.3f",
        help="Annual performance degradation (typical: 0.4-0.8%)"
    )

with col3:
    inverter_efficiency = st.number_input(
        "Inverter Efficiency (%)",
        value=float(st.session_state.energy_model.get('inverter_efficiency', 97.0)),
        min_value=0.0,
        max_value=100.0,
        format="%.2f",
        help="DC to AC conversion efficiency (typical: 95-98%)"
    )

st.markdown("---")
st.markdown("### 🌞 Energy Production Calculation")

# Get solar irradiance from site data
solar_irradiance = st.session_state.site_data.get('solar_irradiance', 0)

if solar_irradiance > 0 and system_capacity > 0:
    # Calculate annual generation
    # Formula: Capacity (kW) × Solar Hours × Performance Ratio
    solar_hours = solar_irradiance / 1000  # Convert to peak sun hours equivalent
    annual_generation = system_capacity * solar_hours * (performance_ratio / 100) * 365

    st.session_state.energy_model['annual_generation_kwh'] = annual_generation

    # Display calculation
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Annual Generation (Year 1)", f"{annual_generation:,.0f} kWh")

    with col2:
        capacity_factor = (annual_generation / (system_capacity * 8760)) * 100
        st.metric("Capacity Factor", f"{capacity_factor:.1f}%")

    with col3:
        specific_yield = annual_generation / system_capacity
        st.metric("Specific Yield", f"{specific_yield:.0f} kWh/kW")

    # Monthly distribution (simplified - assumes seasonal variation)
    st.markdown("#### Monthly Energy Production")

    # Generate monthly values with seasonal variation
    monthly_gen = []
    for month in range(12):
        # Simple seasonal model: peak in summer, lower in winter
        seasonal_factor = 1 + 0.3 * np.sin((month - 2) * np.pi / 6)
        monthly_value = (annual_generation / 12) * seasonal_factor
        monthly_gen.append(monthly_value)

    st.session_state.energy_model['monthly_generation'] = monthly_gen

    # Display chart
    fig = create_energy_generation_chart(monthly_gen)
    st.plotly_chart(fig, use_container_width=True)

    # Lifetime generation
    st.markdown("---")
    st.markdown("### 📅 Lifetime Energy Production")

    project_lifetime = st.number_input(
        "Project Lifetime (years)",
        value=25,
        min_value=1,
        max_value=50,
        help="Expected operational lifetime of the project"
    )

    # Calculate lifetime generation with degradation
    lifetime_gen = 0
    yearly_gen = []

    for year in range(project_lifetime):
        year_gen = annual_generation * ((1 - degradation_rate / 100) ** year)
        yearly_gen.append(year_gen)
        lifetime_gen += year_gen

    st.session_state.energy_model['lifetime_generation'] = lifetime_gen
    st.session_state.energy_model['yearly_generation'] = yearly_gen

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Lifetime Generation", f"{lifetime_gen:,.0f} kWh")
        st.metric("Average Annual Generation", f"{lifetime_gen / project_lifetime:,.0f} kWh/year")

    with col2:
        # Show degradation impact
        final_year_gen = annual_generation * ((1 - degradation_rate / 100) ** (project_lifetime - 1))
        degradation_loss = ((annual_generation - final_year_gen) / annual_generation) * 100

        st.metric("Year 1 Generation", f"{annual_generation:,.0f} kWh")
        st.metric(f"Year {project_lifetime} Generation", f"{final_year_gen:,.0f} kWh",
                 delta=f"-{degradation_loss:.1f}%", delta_color="inverse")

    # Degradation chart
    fig = create_degradation_chart(project_lifetime, system_capacity, degradation_rate)
    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("⚡ Enter system capacity and complete Site Assessment (Module 1) to calculate energy production.")

# Additional factors
st.markdown("---")
st.markdown("### 🔧 Loss Factors (Optional)")

with st.expander("Detailed Loss Analysis"):
    col1, col2 = st.columns(2)

    with col1:
        soiling_loss = st.slider("Soiling Losses (%)", 0.0, 10.0, 2.0, 0.1,
                                 help="Energy loss due to dirt and debris")
        shading_loss = st.slider("Shading Losses (%)", 0.0, 30.0, 3.0, 0.1,
                                  help="Energy loss due to shading")
        snow_loss = st.slider("Snow Losses (%)", 0.0, 10.0, 0.0, 0.1,
                              help="Energy loss due to snow coverage")

    with col2:
        mismatch_loss = st.slider("Module Mismatch (%)", 0.0, 5.0, 1.0, 0.1,
                                   help="Loss due to module variations")
        wiring_loss = st.slider("Wiring Losses (%)", 0.0, 5.0, 2.0, 0.1,
                                help="Electrical wiring losses")
        temperature_loss = st.slider("Temperature Losses (%)", 0.0, 15.0, 5.0, 0.1,
                                      help="Loss due to high temperatures")

    total_losses = soiling_loss + shading_loss + snow_loss + mismatch_loss + wiring_loss + temperature_loss
    st.warning(f"⚠️ Total Additional Losses: {total_losses:.1f}% (consider adjusting Performance Ratio)")

# Save button
st.markdown("---")

col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    if st.button("💾 Save Energy Model", type="primary", use_container_width=True):
        errors = []

        if system_capacity <= 0:
            errors.append("System capacity must be greater than zero")

        if errors:
            for error in errors:
                st.error(f"❌ {error}")
        else:
            st.session_state.energy_model.update({
                'system_capacity_kw': system_capacity,
                'panel_efficiency': panel_efficiency,
                'panel_count': panel_count,
                'performance_ratio': performance_ratio,
                'degradation_rate': degradation_rate,
                'inverter_efficiency': inverter_efficiency,
                'project_lifetime': project_lifetime if 'project_lifetime' in locals() else 25
            })

            update_module_status(2, "complete")
            st.success("✅ Energy model saved successfully!")
            st.balloons()
            st.info("👉 Next: Proceed to Module 3 (Cost Estimation) to calculate project costs.")

render_compact_footer()
