"""
BOS (Balance of System) Component Selection Page

Interactive interface for selecting and sizing all solar PV system components.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys
from pathlib import Path
import plotly.graph_objects as go
import plotly.express as px

# Add modules to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from modules.bos_selection.module_database import (
    ModuleDatabase, ModuleSelectionCriteria
)
from modules.bos_selection.inverter_selector import (
    InverterSelector, InverterSelectionCriteria
)
from modules.bos_selection.cable_sizing import CableSizer, CableSizingParameters
from modules.bos_selection.electrical_design import (
    ElectricalDesigner, ElectricalDesignParameters
)
from modules.bos_selection.bom_generator import BOMGenerator, calculate_system_costs

# Page configuration
st.set_page_config(
    page_title="BOS Component Selection",
    page_icon="🔌",
    layout="wide"
)

# Title and description
st.title("🔌 BOS Component Selection System")
st.markdown("""
Select and size all Balance of System components for your solar PV installation.
This tool provides comprehensive electrical design with NEC/IEC compliance.
""")

# Initialize session state
if 'selected_module' not in st.session_state:
    st.session_state.selected_module = None
if 'selected_inverter' not in st.session_state:
    st.session_state.selected_inverter = None
if 'system_design' not in st.session_state:
    st.session_state.system_design = None
if 'bom' not in st.session_state:
    st.session_state.bom = None

# Initialize components
@st.cache_resource
def init_components():
    return {
        'module_db': ModuleDatabase(),
        'inverter_selector': InverterSelector(),
        'cable_sizer': CableSizer(),
        'electrical_designer': ElectricalDesigner(),
        'bom_generator': BOMGenerator(),
    }

components = init_components()

# Tabs for different sections
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 System Parameters",
    "☀️ Module Selection",
    "⚡ Inverter Selection",
    "🔧 Electrical Design",
    "📋 BOM Generation",
    "📈 Analysis"
])

# ============================================================================
# TAB 1: System Parameters
# ============================================================================
with tab1:
    st.header("System Parameters")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Capacity Requirements")
        system_capacity = st.number_input(
            "Target System Capacity (kW)",
            min_value=10.0,
            max_value=50000.0,
            value=1000.0,
            step=10.0,
            help="Target DC system capacity"
        )

        available_area = st.number_input(
            "Available Installation Area (m²)",
            min_value=0.0,
            max_value=1000000.0,
            value=5000.0,
            step=100.0,
            help="Total available area for module installation"
        )

        budget = st.number_input(
            "Module Budget (INR Lakhs)",
            min_value=0.0,
            max_value=10000.0,
            value=100.0,
            step=10.0,
            help="Budget for PV modules only"
        ) * 100000

    with col2:
        st.subheader("Environmental Conditions")
        min_temp = st.number_input(
            "Minimum Temperature (°C)",
            min_value=-20.0,
            max_value=40.0,
            value=5.0,
            step=1.0
        )

        max_temp = st.number_input(
            "Maximum Temperature (°C)",
            min_value=20.0,
            max_value=80.0,
            value=65.0,
            step=1.0
        )

        altitude = st.number_input(
            "Site Altitude (m)",
            min_value=0.0,
            max_value=5000.0,
            value=300.0,
            step=10.0
        )

        latitude = st.number_input(
            "Site Latitude (degrees)",
            min_value=-90.0,
            max_value=90.0,
            value=20.0,
            step=0.1,
            help="For DC:AC ratio optimization"
        )

    st.subheader("Design Preferences")
    col1, col2, col3 = st.columns(3)

    with col1:
        dc_ac_ratio = st.slider(
            "Target DC:AC Ratio",
            min_value=1.0,
            max_value=1.4,
            value=1.2,
            step=0.05
        )

    with col2:
        optimization = st.selectbox(
            "Optimization Target",
            ["cost", "efficiency", "performance"],
            help="Optimize module/inverter selection for cost, efficiency, or overall performance"
        )

    with col3:
        mounting_type = st.selectbox(
            "Mounting Type",
            ["Fixed Tilt-Ground", "Fixed Tilt-Roof", "Single-Axis Tracker"]
        )

# ============================================================================
# TAB 2: Module Selection
# ============================================================================
with tab2:
    st.header("PV Module Selection")

    # Module filtering criteria
    st.subheader("Selection Criteria")
    col1, col2, col3 = st.columns(3)

    with col1:
        wattage_range = st.slider(
            "Module Wattage Range (W)",
            min_value=300,
            max_value=700,
            value=(400, 670),
            step=10
        )

        efficiency_min = st.slider(
            "Minimum Efficiency (%)",
            min_value=15.0,
            max_value=23.0,
            value=19.0,
            step=0.5
        )

    with col2:
        technologies = components['module_db'].get_technologies()
        selected_tech = st.multiselect(
            "Technology",
            technologies,
            default=["Mono PERC"]
        )

        applications = components['module_db'].get_applications()
        selected_app = st.multiselect(
            "Application",
            applications,
            default=["Utility", "Commercial"]
        )

    with col3:
        bifacial_only = st.checkbox("Bifacial Only", value=False)

        max_cost_wp = st.number_input(
            "Max Cost (INR/Wp)",
            min_value=10.0,
            max_value=30.0,
            value=20.0,
            step=0.5
        )

    # Create criteria
    module_criteria = ModuleSelectionCriteria(
        min_wattage=wattage_range[0],
        max_wattage=wattage_range[1],
        min_efficiency=efficiency_min,
        max_cost_per_wp=max_cost_wp,
        technology=selected_tech if selected_tech else None,
        application=selected_app if selected_app else None,
        bifacial_only=bifacial_only,
    )

    # Select module
    if st.button("🔍 Find Best Module", type="primary"):
        try:
            module, details = components['module_db'].select_best_module(
                capacity_kw=system_capacity,
                available_area_sqm=available_area,
                budget_inr=budget,
                criteria=module_criteria,
                optimization=optimization
            )

            st.session_state.selected_module = module
            st.session_state.module_details = details

            st.success(f"✅ Selected: {module['manufacturer']} {module['model']}")

        except Exception as e:
            st.error(f"Error selecting module: {str(e)}")

    # Display selected module
    if st.session_state.selected_module is not None:
        st.subheader("Selected Module")

        module = st.session_state.selected_module
        details = st.session_state.module_details

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Model", f"{module['manufacturer']}\n{module['model']}")
            st.metric("Wattage", f"{module['wattage_w']} W")

        with col2:
            st.metric("Efficiency", f"{module['efficiency_pct']}%")
            st.metric("Cost/Wp", f"₹{module['cost_inr_per_wp']}")

        with col3:
            st.metric("Modules Needed", details['modules_needed'])
            st.metric("Actual Capacity", f"{details['actual_capacity_kw']:.1f} kW")

        with col4:
            st.metric("Total Area", f"{details['total_area_sqm']:.1f} m²")
            st.metric("Total Cost", f"₹{details['total_cost_inr']/100000:.2f} L")

        # Detailed specifications
        with st.expander("📋 Detailed Specifications"):
            col1, col2, col3 = st.columns(3)

            with col1:
                st.write("**Electrical Characteristics**")
                st.write(f"- Voc: {module['voc_v']} V")
                st.write(f"- Isc: {module['isc_a']} A")
                st.write(f"- Vmp: {module['vmp_v']} V")
                st.write(f"- Imp: {module['imp_a']} A")

            with col2:
                st.write("**Physical Dimensions**")
                st.write(f"- Length: {module['length_mm']} mm")
                st.write(f"- Width: {module['width_mm']} mm")
                st.write(f"- Thickness: {module['thickness_mm']} mm")
                st.write(f"- Area: {module['length_mm']*module['width_mm']/1e6:.2f} m²")

            with col3:
                st.write("**Performance**")
                st.write(f"- Technology: {module['technology']}")
                st.write(f"- Degradation: {module['degradation_rate_pct']}%/year")
                st.write(f"- Warranty: {module['warranty_years']} years")
                st.write(f"- Bifacial: {module['bifacial']}")

# ============================================================================
# TAB 3: Inverter Selection
# ============================================================================
with tab3:
    st.header("Inverter Selection")

    if st.session_state.selected_module is None:
        st.warning("⚠️ Please select a module first")
    else:
        # Inverter filtering criteria
        st.subheader("Selection Criteria")
        col1, col2, col3 = st.columns(3)

        with col1:
            inverter_types = components['inverter_selector'].get_types()
            selected_inv_type = st.multiselect(
                "Inverter Type",
                inverter_types,
                default=["Central", "String"]
            )

        with col2:
            min_efficiency_inv = st.slider(
                "Minimum Efficiency (%)",
                min_value=95.0,
                max_value=99.5,
                value=98.0,
                step=0.1
            )

        with col3:
            max_cost_kw = st.number_input(
                "Max Cost (INR/kW)",
                min_value=1000.0,
                max_value=10000.0,
                value=5000.0,
                step=100.0
            )

        # Create criteria
        inv_criteria = InverterSelectionCriteria(
            inverter_type=selected_inv_type if selected_inv_type else None,
            min_efficiency=min_efficiency_inv,
            max_cost_per_kw=max_cost_kw,
        )

        # Select inverter
        if st.button("🔍 Find Best Inverter", type="primary"):
            try:
                module = st.session_state.selected_module

                inverter, inv_details = components['inverter_selector'].size_inverter(
                    dc_capacity_kw=st.session_state.module_details['actual_capacity_kw'],
                    module_vmp=module['vmp_v'],
                    module_voc=module['voc_v'],
                    target_dc_ac_ratio=dc_ac_ratio,
                    criteria=inv_criteria,
                    optimization=optimization
                )

                st.session_state.selected_inverter = inverter
                st.session_state.inverter_details = inv_details

                st.success(f"✅ Selected: {inverter['manufacturer']} {inverter['model']}")

            except Exception as e:
                st.error(f"Error selecting inverter: {str(e)}")

        # Display selected inverter
        if st.session_state.selected_inverter is not None:
            st.subheader("Selected Inverter")

            inverter = st.session_state.selected_inverter
            inv_details = st.session_state.inverter_details

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Model", f"{inverter['manufacturer']}\n{inverter['model']}")
                st.metric("Type", inverter['type'])

            with col2:
                st.metric("AC Capacity", f"{inverter['capacity_kw']} kW")
                st.metric("Efficiency", f"{inverter['efficiency_pct']}%")

            with col3:
                st.metric("DC:AC Ratio", f"{inv_details['dc_ac_ratio']:.2f}")
                st.metric("Num MPPTs", inv_details['num_mppt'])

            with col4:
                st.metric("Cost/kW", f"₹{inverter['cost_inr_per_kw']:,.0f}")
                st.metric("Total Cost", f"₹{inv_details['total_cost_inr']/100000:.2f} L")

            # Detailed specifications
            with st.expander("📋 Detailed Specifications"):
                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Input Specifications**")
                    st.write(f"- Input Voltage Range: {inverter['input_voltage_min_v']}-{inverter['input_voltage_max_v']} V")
                    st.write(f"- MPPT Range: {inverter['mppt_voltage_min_v']}-{inverter['mppt_voltage_max_v']} V")
                    st.write(f"- Max DC Power: {inverter['max_dc_power_kw']} kW")
                    st.write(f"- Number of MPPTs: {inverter['num_mppt']}")
                    st.write(f"- Strings per MPPT: {inverter['strings_per_mppt']}")

                with col2:
                    st.write("**Output Specifications**")
                    st.write(f"- AC Output: {inverter['ac_output_voltage_v']} V")
                    st.write(f"- Max Efficiency: {inverter['efficiency_pct']}%")
                    st.write(f"- IP Rating: {inverter['ip_rating']}")
                    st.write(f"- Application: {inverter['application']}")

# ============================================================================
# TAB 4: Electrical Design
# ============================================================================
with tab4:
    st.header("Electrical Design & Configuration")

    if st.session_state.selected_module is None or st.session_state.selected_inverter is None:
        st.warning("⚠️ Please select module and inverter first")
    else:
        if st.button("⚡ Generate Electrical Design", type="primary"):
            try:
                module = st.session_state.selected_module
                inverter = st.session_state.selected_inverter

                # Prepare design parameters
                params = ElectricalDesignParameters(
                    system_capacity_kw=system_capacity,
                    module_data={
                        'voc_v': module['voc_v'],
                        'vmp_v': module['vmp_v'],
                        'isc_a': module['isc_a'],
                        'imp_a': module['imp_a'],
                        'wattage_w': module['wattage_w'],
                        'temp_coeff_voc_pct': module['temp_coeff_voc_pct'],
                        'temp_coeff_pmax_pct': module['temp_coeff_pmax_pct'],
                    },
                    inverter_data={
                        'capacity_kw': inverter['capacity_kw'],
                        'input_voltage_max_v': inverter['input_voltage_max_v'],
                        'mppt_voltage_min_v': inverter['mppt_voltage_min_v'],
                        'mppt_voltage_max_v': inverter['mppt_voltage_max_v'],
                        'num_mppt': inverter['num_mppt'],
                        'strings_per_mppt': inverter['strings_per_mppt'],
                    },
                    min_temperature_c=min_temp,
                    max_temperature_c=max_temp,
                    altitude_m=altitude,
                    dc_ac_ratio=dc_ac_ratio,
                )

                # Generate design
                design = components['electrical_designer'].design_complete_system(params)
                st.session_state.system_design = design

                st.success("✅ Electrical design generated successfully!")

            except Exception as e:
                st.error(f"Error generating design: {str(e)}")

        # Display design
        if st.session_state.system_design is not None:
            design = st.session_state.system_design

            st.subheader("System Configuration")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Modules", design['summary']['total_modules'])
                st.metric("Modules per String", design['summary']['modules_per_string'])

            with col2:
                st.metric("Total Strings", design['summary']['total_strings'])
                st.metric("DC Capacity", f"{design['summary']['system_dc_capacity_kw']:.1f} kW")

            with col3:
                st.metric("Num Inverters", design['summary']['num_inverters'])
                st.metric("AC Capacity", f"{design['summary']['system_ac_capacity_kw']:.1f} kW")

            with col4:
                st.metric("DC:AC Ratio", f"{design['summary']['dc_ac_ratio']:.2f}")

            # String design details
            st.subheader("String Configuration")
            col1, col2 = st.columns(2)

            with col1:
                st.write("**Voltage Parameters**")
                st.write(f"- String Voc (STC): {design['string_design']['string_voc_stc']:.1f} V")
                st.write(f"- String Vmp (STC): {design['string_design']['string_vmp_stc']:.1f} V")
                st.write(f"- Max Voc (min temp): {design['string_design']['string_voc_max_temp']:.1f} V")
                st.write(f"- Min Vmp (max temp): {design['string_design']['string_vmp_min_temp']:.1f} V")

            with col2:
                st.write("**Current Parameters**")
                st.write(f"- String Isc: {design['string_design']['string_isc']:.2f} A")
                st.write(f"- String Imp: {design['string_design']['string_imp']:.2f} A")
                st.write(f"- Array Current: {design['electrical_parameters']['array_current_imp']:.2f} A")
                st.write(f"- Max ISC: {design['electrical_parameters']['max_short_circuit_current_a']:.2f} A")

            # Validation
            st.subheader("Design Validation")
            validation = components['electrical_designer'].validate_design(design)

            if validation['validated']:
                st.success(f"✅ Design Status: {validation['status']}")
            else:
                st.error(f"❌ Design Status: {validation['status']}")

            if validation['issues']:
                st.error("**Issues:**")
                for issue in validation['issues']:
                    st.write(f"- {issue}")

            if validation['warnings']:
                st.warning("**Warnings:**")
                for warning in validation['warnings']:
                    st.write(f"- {warning}")

            # Performance calculations
            st.subheader("System Performance")

            dc_losses = components['electrical_designer'].calculate_dc_losses()
            ac_losses = components['electrical_designer'].calculate_ac_losses()
            pr = components['electrical_designer'].calculate_system_performance_ratio(
                dc_losses, ac_losses
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("DC Efficiency", f"{dc_losses['dc_efficiency_pct']:.2f}%")
                st.metric("DC Losses", f"{dc_losses['total_dc_loss_pct']:.2f}%")

            with col2:
                st.metric("AC Efficiency", f"{ac_losses['ac_efficiency_pct']:.2f}%")
                st.metric("AC Losses", f"{ac_losses['total_ac_loss_pct']:.2f}%")

            with col3:
                st.metric("Performance Ratio", f"{pr['performance_ratio_pct']:.2f}%")
                st.metric("Total Losses", f"{pr['total_losses_pct']:.2f}%")

# ============================================================================
# TAB 5: BOM Generation
# ============================================================================
with tab5:
    st.header("Bill of Materials")

    if st.session_state.system_design is None:
        st.warning("⚠️ Please complete electrical design first")
    else:
        if st.button("📋 Generate BOM", type="primary"):
            try:
                bom_gen = BOMGenerator()

                design = st.session_state.system_design
                module = st.session_state.selected_module
                inverter = st.session_state.selected_inverter

                # Generate BOM
                bom_df = bom_gen.generate_standard_bom(
                    system_design=design,
                    module_data=module,
                    inverter_data=inverter,
                    cable_sizing={'dc_string_cable_length_m': 50},
                    mounting_type=mounting_type
                )

                st.session_state.bom = bom_df
                st.session_state.bom_generator = bom_gen

                st.success("✅ BOM generated successfully!")

            except Exception as e:
                st.error(f"Error generating BOM: {str(e)}")

        # Display BOM
        if st.session_state.bom is not None:
            bom_df = st.session_state.bom

            # Cost summary
            st.subheader("Cost Summary")
            summary = st.session_state.bom_generator.get_cost_summary()

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Project Cost", f"₹{summary['total_cost_inr']/10000000:.2f} Cr")

            with col2:
                st.metric("Cost per kW", f"₹{summary['total_cost_inr']/system_capacity:,.0f}")

            with col3:
                st.metric("Total Items", summary['total_items'])

            # Category breakdown
            st.subheader("Category-wise Breakdown")

            category_df = pd.DataFrame([
                {'Category': cat, 'Cost (INR)': cost, 'Percentage': pct}
                for cat, cost, pct in zip(
                    summary['category_costs'].keys(),
                    summary['category_costs'].values(),
                    summary['category_percentages'].values()
                )
            ])

            # Pie chart
            fig = px.pie(
                category_df,
                values='Cost (INR)',
                names='Category',
                title='Cost Distribution by Category'
            )
            st.plotly_chart(fig, use_container_width=True)

            # Detailed BOM table
            st.subheader("Detailed BOM")
            st.dataframe(
                bom_df,
                use_container_width=True,
                height=400
            )

            # Export options
            st.subheader("Export BOM")
            col1, col2 = st.columns(2)

            with col1:
                if st.button("📥 Download as Excel"):
                    try:
                        output_path = "/tmp/bom_export.xlsx"
                        st.session_state.bom_generator.export_to_excel(
                            output_path,
                            project_name=f"{system_capacity}kW Solar PV System"
                        )
                        st.success(f"BOM exported to {output_path}")
                    except Exception as e:
                        st.error(f"Error exporting: {str(e)}")

            with col2:
                csv = bom_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download as CSV",
                    data=csv,
                    file_name="bom_export.csv",
                    mime="text/csv"
                )

# ============================================================================
# TAB 6: Analysis
# ============================================================================
with tab6:
    st.header("System Analysis")

    if st.session_state.system_design is None:
        st.warning("⚠️ Please complete electrical design first")
    else:
        module = st.session_state.selected_module
        design = st.session_state.system_design

        # Module comparison
        st.subheader("Module Performance Analysis")

        # Calculate lifetime energy
        lifetime_energy = components['module_db'].calculate_lifetime_energy(
            module=module,
            system_capacity_kw=design['summary']['system_dc_capacity_kw'],
            annual_irradiation_kwh_m2=1900,
            performance_ratio=0.80,
            years=25
        )

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Year 1 Energy", f"{lifetime_energy['year_1_energy_kwh']/1000:,.0f} MWh")
            st.metric("25-Year Total Energy", f"{lifetime_energy['total_energy_kwh']/1000000:.2f} GWh")

        with col2:
            st.metric("Average Annual", f"{lifetime_energy['average_annual_kwh']/1000:,.0f} MWh")
            st.metric("Energy Degradation", f"{lifetime_energy['energy_degradation_pct']:.2f}%")

        # Yearly energy chart
        years = list(range(1, 26))
        energies = [e/1000 for e in lifetime_energy['yearly_energy_kwh']]  # Convert to MWh

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=years,
            y=energies,
            mode='lines+markers',
            name='Annual Energy Production',
            line=dict(color='orange', width=2)
        ))
        fig.update_layout(
            title='25-Year Energy Production Profile',
            xaxis_title='Year',
            yaxis_title='Energy Production (MWh)',
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)

        # Financial metrics
        if st.session_state.bom is not None:
            st.subheader("Financial Metrics")

            summary = st.session_state.bom_generator.get_cost_summary()
            system_costs = calculate_system_costs(
                summary,
                design['summary']['system_dc_capacity_kw']
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("CAPEX", f"₹{system_costs['total_capex_inr']/10000000:.2f} Cr")
                st.metric("Cost/kW", f"₹{system_costs['cost_per_kw_inr']:,.0f}")

            with col2:
                st.metric("Cost/Wp", f"₹{system_costs['cost_per_wp_inr']:.2f}")
                st.metric("Annual O&M", f"₹{system_costs['annual_om_cost_inr']/100000:.2f} L")

            with col3:
                # Simple LCOE calculation
                total_energy_25yr = lifetime_energy['total_energy_kwh']
                capex = system_costs['total_capex_inr']
                annual_om = system_costs['annual_om_cost_inr']
                discount_rate = 0.08

                # NPV of O&M costs
                om_npv = sum([annual_om / ((1 + discount_rate) ** year) for year in range(1, 26)])

                # LCOE = (CAPEX + NPV_OM) / Total Energy
                lcoe = (capex + om_npv) / total_energy_25yr

                st.metric("Estimated LCOE", f"₹{lcoe:.2f}/kWh")
                st.metric("CUF Assumed", "19%")

# Sidebar - Database Statistics
with st.sidebar:
    st.header("Database Statistics")

    module_stats = components['module_db'].get_statistics()
    st.subheader("PV Modules")
    st.write(f"Total Modules: {module_stats['total_modules']}")
    st.write(f"Manufacturers: {module_stats['manufacturers']}")
    st.write(f"Wattage: {module_stats['wattage_range']['min']:.0f}-{module_stats['wattage_range']['max']:.0f}W")

    inv_stats = components['inverter_selector'].get_statistics()
    st.subheader("Inverters")
    st.write(f"Total Inverters: {inv_stats['total_inverters']}")
    st.write(f"Manufacturers: {inv_stats['manufacturers']}")
    st.write(f"Capacity: {inv_stats['capacity_range_kw']['min']:.0f}-{inv_stats['capacity_range_kw']['max']:.0f}kW")

    cable_stats = components['cable_sizer'].get_statistics()
    st.subheader("Cables")
    st.write(f"Total Cables: {cable_stats['total_cables']}")
    st.write(f"Cable Types: {cable_stats['cable_types']}")
