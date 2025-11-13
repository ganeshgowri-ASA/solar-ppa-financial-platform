"""
HF-001 Humidity Freeze Protocol Testing
IEC 61215 MQT12 - Solar Module Qualification Testing

This page provides a comprehensive interface for conducting and monitoring
HF-001 humidity-freeze tests on PV modules.
"""

import streamlit as st
import sys
from pathlib import Path
import json
from datetime import datetime
import pandas as pd

# Add protocols directory to path
protocols_path = Path(__file__).parent.parent / 'protocols' / 'hf-001'
sys.path.insert(0, str(protocols_path))

from protocol import HF001Protocol
from database import HF001Database
from visualizations import HF001Visualizer

# Page configuration
st.set_page_config(
    page_title="HF-001 Protocol Testing",
    page_icon="🧪",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(120deg, #FF6B35 0%, #004E89 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    .protocol-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 1rem;
    }
    .test-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #FF6B35;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .metric-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
    }
    .status-pass {
        color: #2ECC71;
        font-weight: bold;
    }
    .status-fail {
        color: #E74C3C;
        font-weight: bold;
    }
    .status-pending {
        color: #F39C12;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'protocol' not in st.session_state:
    st.session_state.protocol = HF001Protocol()
if 'db' not in st.session_state:
    st.session_state.db = HF001Database()
if 'visualizer' not in st.session_state:
    st.session_state.visualizer = HF001Visualizer()
if 'current_test_id' not in st.session_state:
    st.session_state.current_test_id = None

# Header
st.markdown('<p class="main-header">🧪 HF-001 Humidity Freeze Protocol Testing</p>', unsafe_allow_html=True)

# Protocol information card
st.markdown("""
<div class="protocol-card">
    <h3>📋 IEC 61215 MQT12 - Humidity-Freeze Test</h3>
    <p><strong>Purpose:</strong> Evaluate PV module resistance to combined effects of high humidity and thermal cycling from freeze to high temperatures.</p>
    <p><strong>Standard Parameters:</strong></p>
    <ul>
        <li>Temperature Range: -40°C to +85°C</li>
        <li>Humidity: 85% RH at high temperature</li>
        <li>Number of Cycles: 10</li>
        <li>Pass Criteria: ≤5% power degradation</li>
    </ul>
</div>
""", unsafe_allow_html=True)

# Main tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📝 New Test",
    "📊 Active Tests",
    "📈 Analysis & Results",
    "🗄️ Test History",
    "📚 Documentation"
])

# ==================== TAB 1: NEW TEST ====================
with tab1:
    st.header("Create New HF-001 Test")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Module Information")

        serial_number = st.text_input(
            "Module Serial Number *",
            key="module_serial",
            help="Unique identifier for the PV module"
        )

        manufacturer = st.text_input(
            "Manufacturer *",
            key="module_manufacturer"
        )

        model = st.text_input(
            "Model Number *",
            key="module_model"
        )

        rated_power = st.number_input(
            "Rated Power (W) *",
            min_value=0.0,
            value=400.0,
            step=10.0,
            key="module_power"
        )

        technology = st.selectbox(
            "PV Technology *",
            options=["mono-si", "poly-si", "cdte", "cigs", "a-si", "perovskite"],
            key="module_tech"
        )

        st.subheader("Module Dimensions (Optional)")
        dim_col1, dim_col2, dim_col3 = st.columns(3)
        with dim_col1:
            length_mm = st.number_input("Length (mm)", min_value=0.0, value=1722.0, step=1.0)
        with dim_col2:
            width_mm = st.number_input("Width (mm)", min_value=0.0, value=1134.0, step=1.0)
        with dim_col3:
            thickness_mm = st.number_input("Thickness (mm)", min_value=0.0, value=30.0, step=0.1)

    with col2:
        st.subheader("Test Parameters")

        use_standard = st.checkbox(
            "Use IEC 61215 Standard Parameters",
            value=True,
            help="Use standard test parameters per IEC 61215 MQT12"
        )

        if use_standard:
            num_cycles = 10
            temp_min = -40.0
            temp_max = 85.0
            humidity_max = 85.0
            dwell_time = 60
            ramp_rate = 10.0

            st.info("Using standard IEC 61215 parameters")
            st.write(f"- Cycles: {num_cycles}")
            st.write(f"- Temperature Range: {temp_min}°C to {temp_max}°C")
            st.write(f"- Humidity: {humidity_max}% RH")
            st.write(f"- Dwell Time: {dwell_time} minutes")
            st.write(f"- Ramp Rate: {ramp_rate}°C/min")
        else:
            num_cycles = st.number_input("Number of Cycles", min_value=1, value=10, step=1)
            temp_min = st.number_input("Minimum Temperature (°C)", value=-40.0, step=5.0)
            temp_max = st.number_input("Maximum Temperature (°C)", value=85.0, step=5.0)
            humidity_max = st.number_input("Maximum Humidity (%)", min_value=0.0, max_value=100.0, value=85.0, step=5.0)
            dwell_time = st.number_input("Dwell Time (minutes)", min_value=1, value=60, step=5)
            ramp_rate = st.number_input("Ramp Rate (°C/min)", min_value=0.1, value=10.0, step=0.5)

        st.subheader("Pre-Test Inspection")
        st.write("Visual Inspection")
        visual_passed = st.checkbox("Visual inspection passed", value=True)
        visual_defects = st.text_area("Defects found (if any)", height=100)

        st.write("Electrical Parameters")
        elec_col1, elec_col2 = st.columns(2)
        with elec_col1:
            voc = st.number_input("Voc (V)", min_value=0.0, value=48.5, step=0.1)
            vmp = st.number_input("Vmp (V)", min_value=0.0, value=40.2, step=0.1)
            pmax = st.number_input("Pmax (W)", min_value=0.0, value=400.0, step=1.0)
        with elec_col2:
            isc = st.number_input("Isc (A)", min_value=0.0, value=10.5, step=0.1)
            imp = st.number_input("Imp (A)", min_value=0.0, value=9.95, step=0.1)
            fill_factor = st.number_input("Fill Factor", min_value=0.0, max_value=1.0, value=0.78, step=0.01)

        insulation_resistance = st.number_input(
            "Insulation Resistance (MΩ)",
            min_value=0.0,
            value=100.0,
            step=10.0,
            help="Minimum 40 MΩ per IEC 61215"
        )

        operator = st.text_input("Test Operator", value="Lab Technician")

    # Create test button
    st.markdown("---")
    if st.button("🚀 Create Test", type="primary", use_container_width=True):
        if not serial_number or not manufacturer or not model:
            st.error("❌ Please fill in all required fields (marked with *)")
        else:
            # Build test data
            module_info = {
                'serial_number': serial_number,
                'manufacturer': manufacturer,
                'model': model,
                'rated_power': rated_power,
                'technology': technology,
                'dimensions': {
                    'length_mm': length_mm,
                    'width_mm': width_mm,
                    'thickness_mm': thickness_mm
                }
            }

            test_params = {
                'num_cycles': num_cycles,
                'temp_min': temp_min,
                'temp_max': temp_max,
                'humidity_max': humidity_max,
                'dwell_time_minutes': dwell_time,
                'ramp_rate_c_per_min': ramp_rate
            }

            pre_test_inspection = {
                'visual_inspection': {
                    'passed': visual_passed,
                    'defects': [d.strip() for d in visual_defects.split('\n') if d.strip()],
                    'images': []
                },
                'electrical_parameters': {
                    'voc': voc,
                    'isc': isc,
                    'vmp': vmp,
                    'imp': imp,
                    'pmax': pmax,
                    'fill_factor': fill_factor
                },
                'insulation_resistance': insulation_resistance * 1e6  # Convert to Ohms
            }

            # Create test template
            test_data = st.session_state.protocol.create_test_template(module_info, test_params)
            test_data['pre_test_inspection'] = pre_test_inspection
            test_data['test_result']['operator'] = operator

            # Validate
            is_valid, errors = st.session_state.protocol.validate_test_data(test_data)

            if is_valid:
                # Save to database
                test_id = st.session_state.db.create_test(test_data)
                st.session_state.db.add_inspection(test_id, 'pre_test', pre_test_inspection)

                st.success(f"✅ Test created successfully! Test ID: {test_id}")
                st.session_state.current_test_id = test_id

                # Show cycle profile
                cycle_profile = st.session_state.protocol.generate_cycle_profile(test_params)
                st.subheader("Cycle Profile Preview")
                fig = st.session_state.visualizer.plot_cycle_profile(cycle_profile)
                st.plotly_chart(fig, use_container_width=True)

                st.info(f"Total cycle duration: {cycle_profile['total_cycle_duration_minutes']} minutes (~{cycle_profile['total_cycle_duration_minutes']/60:.1f} hours)")
                st.info(f"Estimated total test time: {cycle_profile['total_cycle_duration_minutes'] * num_cycles / 60:.1f} hours")

            else:
                st.error("❌ Validation failed:")
                for error in errors:
                    st.error(f"- {error}")

# ==================== TAB 2: ACTIVE TESTS ====================
with tab2:
    st.header("Active Tests")

    active_tests = st.session_state.db.get_all_tests(status='in_progress')

    if not active_tests:
        st.info("No active tests. Create a new test in the 'New Test' tab.")
    else:
        for test in active_tests:
            with st.expander(f"📋 {test['test_id']} - {test['module_serial']}", expanded=True):
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Module", test['model'])
                    st.metric("Manufacturer", test['manufacturer'])

                with col2:
                    st.metric("Cycles", f"{test['num_cycles']}")
                    st.metric("Status", test['status'])

                with col3:
                    st.metric("Temperature Range", f"{test['temp_min']}°C to {test['temp_max']}°C")
                    st.metric("Humidity", f"{test['humidity_max']}%")

                with col4:
                    created = datetime.fromisoformat(test['created_at'])
                    st.metric("Created", created.strftime("%Y-%m-%d %H:%M"))
                    st.metric("Operator", test['operator'])

                st.markdown("---")

                # Cycle simulation controls
                st.subheader("Test Execution")

                sim_col1, sim_col2 = st.columns([3, 1])

                with sim_col1:
                    num_sim_cycles = st.number_input(
                        "Number of cycles to simulate",
                        min_value=1,
                        max_value=test['num_cycles'],
                        value=1,
                        key=f"sim_cycles_{test['test_id']}"
                    )

                with sim_col2:
                    if st.button("▶️ Run Simulation", key=f"run_sim_{test['test_id']}"):
                        # Generate cycle profile
                        params = {
                            'num_cycles': test['num_cycles'],
                            'temp_min': test['temp_min'],
                            'temp_max': test['temp_max'],
                            'humidity_max': test['humidity_max']
                        }
                        cycle_profile = st.session_state.protocol.generate_cycle_profile(params)

                        # Simulate cycles
                        progress_bar = st.progress(0)
                        status_text = st.empty()

                        for i in range(num_sim_cycles):
                            status_text.text(f"Simulating cycle {i+1}/{num_sim_cycles}...")

                            # Generate cycle data
                            cycle_data = st.session_state.protocol.simulate_cycle_data(
                                cycle_profile,
                                cycle_number=i+1
                            )

                            # Add to database
                            cycle_id = st.session_state.db.add_cycle(
                                test['test_id'],
                                i+1,
                                cycle_data['start_time']
                            )
                            st.session_state.db.add_measurements(cycle_id, cycle_data['measurements'])
                            st.session_state.db.update_cycle_status(
                                cycle_id,
                                'completed',
                                cycle_data['end_time']
                            )

                            progress_bar.progress((i+1) / num_sim_cycles)

                        status_text.text(f"✅ Completed {num_sim_cycles} cycle(s)")
                        st.success("Simulation complete! View results in 'Analysis & Results' tab.")

                # Complete test button
                if st.button("✅ Complete Test", key=f"complete_{test['test_id']}"):
                    st.session_state.current_test_id = test['test_id']
                    st.info("Please proceed to 'Analysis & Results' tab to complete the test with post-test inspection.")

# ==================== TAB 3: ANALYSIS & RESULTS ====================
with tab3:
    st.header("Test Analysis & Results")

    # Select test to analyze
    all_tests = st.session_state.db.get_all_tests()

    if not all_tests:
        st.info("No tests available. Create a new test first.")
    else:
        test_options = {f"{t['test_id']} - {t['module_serial']}": t['test_id'] for t in all_tests}
        selected_test_label = st.selectbox("Select Test", list(test_options.keys()))
        selected_test_id = test_options[selected_test_label]

        # Load test data
        test_data = st.session_state.db.get_test(selected_test_id)

        if test_data:
            # Display test info
            info_col1, info_col2, info_col3, info_col4 = st.columns(4)

            with info_col1:
                st.metric("Test ID", test_data['test_id'])
            with info_col2:
                st.metric("Module", test_data['module_serial'])
            with info_col3:
                status_class = f"status-{test_data['pass_fail']}" if test_data['pass_fail'] != 'pending' else 'status-pending'
                st.markdown(f"**Status:** <span class='{status_class}'>{test_data['status'].upper()}</span>", unsafe_allow_html=True)
            with info_col4:
                if test_data['pass_fail'] != 'pending':
                    result_class = 'status-pass' if test_data['pass_fail'] == 'pass' else 'status-fail'
                    st.markdown(f"**Result:** <span class='{result_class}'>{test_data['pass_fail'].upper()}</span>", unsafe_allow_html=True)
                else:
                    st.markdown("**Result:** <span class='status-pending'>PENDING</span>", unsafe_allow_html=True)

            st.markdown("---")

            # Visualization tabs
            viz_tab1, viz_tab2, viz_tab3, viz_tab4 = st.tabs([
                "📊 Summary Dashboard",
                "🌡️ Cycle Data",
                "⚡ Electrical Analysis",
                "📋 Post-Test Inspection"
            ])

            with viz_tab1:
                st.subheader("Test Summary Dashboard")
                if test_data['cycles']:
                    dashboard_fig = st.session_state.visualizer.plot_test_summary_dashboard(test_data)
                    st.plotly_chart(dashboard_fig, use_container_width=True)
                else:
                    st.warning("No cycle data available yet.")

            with viz_tab2:
                st.subheader("Cycle Measurements")

                if test_data['cycles']:
                    # All cycles overview
                    st.write("**All Cycles Overview**")
                    all_cycles_fig = st.session_state.visualizer.plot_all_cycles(test_data)
                    st.plotly_chart(all_cycles_fig, use_container_width=True)

                    # Individual cycle selection
                    st.write("**Individual Cycle Analysis**")
                    cycle_numbers = [c['cycle_number'] for c in test_data['cycles']]
                    selected_cycle_num = st.selectbox("Select Cycle", cycle_numbers)

                    selected_cycle = next(c for c in test_data['cycles'] if c['cycle_number'] == selected_cycle_num)

                    if selected_cycle['measurements']:
                        cycle_fig = st.session_state.visualizer.plot_cycle_measurements(selected_cycle)
                        st.plotly_chart(cycle_fig, use_container_width=True)

                        # Cycle statistics
                        df = pd.DataFrame(selected_cycle['measurements'])
                        stat_col1, stat_col2 = st.columns(2)

                        with stat_col1:
                            st.write("**Temperature Statistics**")
                            st.write(f"- Min: {df['temperature'].min():.2f}°C")
                            st.write(f"- Max: {df['temperature'].max():.2f}°C")
                            st.write(f"- Mean: {df['temperature'].mean():.2f}°C")
                            st.write(f"- Std Dev: {df['temperature'].std():.2f}°C")

                        with stat_col2:
                            st.write("**Humidity Statistics**")
                            st.write(f"- Min: {df['humidity'].min():.2f}%")
                            st.write(f"- Max: {df['humidity'].max():.2f}%")
                            st.write(f"- Mean: {df['humidity'].mean():.2f}%")
                            st.write(f"- Std Dev: {df['humidity'].std():.2f}%")
                    else:
                        st.info("No measurements recorded for this cycle.")
                else:
                    st.warning("No cycle data available yet. Run test simulation first.")

            with viz_tab3:
                st.subheader("Electrical Parameter Analysis")

                # Check if we have inspection data
                inspections = test_data.get('inspections', [])
                pre_inspection = next((i for i in inspections if i['inspection_type'] == 'pre_test'), None)
                post_inspection = next((i for i in inspections if i['inspection_type'] == 'post_test'), None)

                if pre_inspection:
                    st.write("**Pre-Test Electrical Parameters**")
                    pre_col1, pre_col2, pre_col3, pre_col4, pre_col5 = st.columns(5)
                    with pre_col1:
                        st.metric("Voc", f"{pre_inspection['voc']:.2f} V" if pre_inspection['voc'] else "N/A")
                    with pre_col2:
                        st.metric("Isc", f"{pre_inspection['isc']:.2f} A" if pre_inspection['isc'] else "N/A")
                    with pre_col3:
                        st.metric("Vmp", f"{pre_inspection['vmp']:.2f} V" if pre_inspection['vmp'] else "N/A")
                    with pre_col4:
                        st.metric("Imp", f"{pre_inspection['imp']:.2f} A" if pre_inspection['imp'] else "N/A")
                    with pre_col5:
                        st.metric("Pmax", f"{pre_inspection['pmax']:.2f} W" if pre_inspection['pmax'] else "N/A")

                    if post_inspection:
                        st.write("**Post-Test Electrical Parameters**")
                        post_col1, post_col2, post_col3, post_col4, post_col5 = st.columns(5)
                        with post_col1:
                            delta_voc = ((post_inspection['voc'] - pre_inspection['voc']) / pre_inspection['voc'] * 100) if pre_inspection['voc'] else 0
                            st.metric("Voc", f"{post_inspection['voc']:.2f} V" if post_inspection['voc'] else "N/A", f"{delta_voc:+.2f}%")
                        with post_col2:
                            delta_isc = ((post_inspection['isc'] - pre_inspection['isc']) / pre_inspection['isc'] * 100) if pre_inspection['isc'] else 0
                            st.metric("Isc", f"{post_inspection['isc']:.2f} A" if post_inspection['isc'] else "N/A", f"{delta_isc:+.2f}%")
                        with post_col3:
                            delta_vmp = ((post_inspection['vmp'] - pre_inspection['vmp']) / pre_inspection['vmp'] * 100) if pre_inspection['vmp'] else 0
                            st.metric("Vmp", f"{post_inspection['vmp']:.2f} V" if post_inspection['vmp'] else "N/A", f"{delta_vmp:+.2f}%")
                        with post_col4:
                            delta_imp = ((post_inspection['imp'] - pre_inspection['imp']) / pre_inspection['imp'] * 100) if pre_inspection['imp'] else 0
                            st.metric("Imp", f"{post_inspection['imp']:.2f} A" if post_inspection['imp'] else "N/A", f"{delta_imp:+.2f}%")
                        with post_col5:
                            delta_pmax = ((post_inspection['pmax'] - pre_inspection['pmax']) / pre_inspection['pmax'] * 100) if pre_inspection['pmax'] else 0
                            st.metric("Pmax", f"{post_inspection['pmax']:.2f} W" if post_inspection['pmax'] else "N/A", f"{delta_pmax:+.2f}%")

                        # Convert back to dict format for visualization
                        pre_test_dict = {
                            'electrical_parameters': {
                                'voc': pre_inspection['voc'],
                                'isc': pre_inspection['isc'],
                                'vmp': pre_inspection['vmp'],
                                'imp': pre_inspection['imp'],
                                'pmax': pre_inspection['pmax']
                            }
                        }
                        post_test_dict = {
                            'electrical_parameters': {
                                'voc': post_inspection['voc'],
                                'isc': post_inspection['isc'],
                                'vmp': post_inspection['vmp'],
                                'imp': post_inspection['imp'],
                                'pmax': post_inspection['pmax']
                            }
                        }

                        # Comparison charts
                        param_fig = st.session_state.visualizer.plot_electrical_parameters(pre_test_dict, post_test_dict)
                        st.plotly_chart(param_fig, use_container_width=True)

                        power_fig = st.session_state.visualizer.plot_power_degradation({'pre_test_inspection': pre_test_dict, 'post_test_inspection': post_test_dict})
                        st.plotly_chart(power_fig, use_container_width=True)

                    else:
                        st.info("Post-test inspection not completed yet. Complete inspection below.")
                else:
                    st.warning("Pre-test inspection data not available.")

            with viz_tab4:
                st.subheader("Post-Test Inspection")

                # Check if already completed
                if post_inspection:
                    st.success("✅ Post-test inspection already completed.")
                    st.write("**Visual Inspection:**", "Passed" if post_inspection['visual_passed'] else "Failed")
                    if post_inspection['defects']:
                        defects = json.loads(post_inspection['defects']) if isinstance(post_inspection['defects'], str) else post_inspection['defects']
                        if defects:
                            st.write("**Defects:**", ", ".join(defects))

                    if post_inspection['degradation_percent'] is not None:
                        deg_val = post_inspection['degradation_percent']
                        if deg_val <= 5:
                            st.success(f"✅ Power degradation: {deg_val:.2f}% (PASS)")
                        elif deg_val <= 8:
                            st.warning(f"⚠️ Power degradation: {deg_val:.2f}% (CONDITIONAL)")
                        else:
                            st.error(f"❌ Power degradation: {deg_val:.2f}% (FAIL)")
                else:
                    st.write("Complete post-test inspection to finalize test results.")

                    with st.form("post_test_inspection_form"):
                        st.write("**Visual Inspection**")
                        post_visual_passed = st.checkbox("Visual inspection passed", value=True)
                        post_visual_defects = st.text_area("Defects found (if any)", height=100)

                        st.write("**Electrical Parameters**")
                        post_elec_col1, post_elec_col2 = st.columns(2)

                        with post_elec_col1:
                            post_voc = st.number_input("Voc (V)", min_value=0.0, value=48.2, step=0.1, key="post_voc")
                            post_vmp = st.number_input("Vmp (V)", min_value=0.0, value=39.8, step=0.1, key="post_vmp")
                            post_pmax = st.number_input("Pmax (W)", min_value=0.0, value=390.0, step=1.0, key="post_pmax")

                        with post_elec_col2:
                            post_isc = st.number_input("Isc (A)", min_value=0.0, value=10.3, step=0.1, key="post_isc")
                            post_imp = st.number_input("Imp (A)", min_value=0.0, value=9.8, step=0.1, key="post_imp")
                            post_fill_factor = st.number_input("Fill Factor", min_value=0.0, max_value=1.0, value=0.77, step=0.01, key="post_ff")

                        post_insulation = st.number_input(
                            "Insulation Resistance (MΩ)",
                            min_value=0.0,
                            value=95.0,
                            step=10.0,
                            key="post_insulation"
                        )

                        reviewer = st.text_input("QA Reviewer", value="QA Engineer")

                        submit_inspection = st.form_submit_button("Submit Inspection", type="primary")

                        if submit_inspection:
                            # Build post-test inspection data
                            post_test_inspection_data = {
                                'visual_inspection': {
                                    'passed': post_visual_passed,
                                    'defects': [d.strip() for d in post_visual_defects.split('\n') if d.strip()],
                                    'images': []
                                },
                                'electrical_parameters': {
                                    'voc': post_voc,
                                    'isc': post_isc,
                                    'vmp': post_vmp,
                                    'imp': post_imp,
                                    'pmax': post_pmax,
                                    'fill_factor': post_fill_factor
                                },
                                'insulation_resistance': post_insulation * 1e6,
                                'inspector': reviewer
                            }

                            # Get pre-test data for evaluation
                            if pre_inspection:
                                pre_test_data = {
                                    'electrical_parameters': {
                                        'voc': pre_inspection['voc'],
                                        'isc': pre_inspection['isc'],
                                        'vmp': pre_inspection['vmp'],
                                        'imp': pre_inspection['imp'],
                                        'pmax': pre_inspection['pmax']
                                    }
                                }

                                # Evaluate pass/fail
                                pass_fail, degradation, comments = st.session_state.protocol.evaluate_pass_fail(
                                    pre_test_data,
                                    post_test_inspection_data
                                )

                                post_test_inspection_data['degradation_percent'] = degradation

                                # Save to database
                                st.session_state.db.add_inspection(selected_test_id, 'post_test', post_test_inspection_data)
                                st.session_state.db.update_test_status(
                                    selected_test_id,
                                    'completed',
                                    pass_fail,
                                    datetime.now().isoformat(),
                                    reviewer
                                )

                                st.success(f"✅ Post-test inspection submitted successfully!")

                                # Display result
                                if pass_fail == 'pass':
                                    st.success(f"🎉 TEST PASSED - {comments}")
                                elif pass_fail == 'conditional':
                                    st.warning(f"⚠️ CONDITIONAL PASS - {comments}")
                                else:
                                    st.error(f"❌ TEST FAILED - {comments}")

                                st.rerun()
                            else:
                                st.error("Pre-test inspection data not found. Cannot evaluate test result.")

# ==================== TAB 4: TEST HISTORY ====================
with tab4:
    st.header("Test History & Traceability")

    # Filter options
    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        filter_status = st.selectbox(
            "Filter by Status",
            options=["All", "in_progress", "completed", "failed", "aborted"]
        )

    with filter_col2:
        search_serial = st.text_input("Search by Module Serial Number")

    # Get tests
    if filter_status == "All":
        tests = st.session_state.db.get_all_tests()
    else:
        tests = st.session_state.db.get_all_tests(status=filter_status)

    # Filter by serial number if provided
    if search_serial:
        tests = [t for t in tests if search_serial.lower() in t['module_serial'].lower()]

    if not tests:
        st.info("No tests found matching the criteria.")
    else:
        # Create summary DataFrame
        summary_data = []
        for test in tests:
            summary_data.append({
                'Test ID': test['test_id'],
                'Module Serial': test['module_serial'],
                'Manufacturer': test['manufacturer'],
                'Model': test['model'],
                'Status': test['status'],
                'Result': test['pass_fail'],
                'Created': datetime.fromisoformat(test['created_at']).strftime('%Y-%m-%d'),
                'Operator': test['operator']
            })

        df = pd.DataFrame(summary_data)
        st.dataframe(df, use_container_width=True)

        # Module history lookup
        st.subheader("Module Test History")
        module_serial_lookup = st.text_input("Enter Module Serial Number to view complete history")

        if module_serial_lookup:
            module_history = st.session_state.db.get_module_history(module_serial_lookup)

            if module_history:
                st.write(f"**Module:** {module_history['serial_number']}")
                st.write(f"**Manufacturer:** {module_history['manufacturer']}")
                st.write(f"**Model:** {module_history['model']}")
                st.write(f"**Total Tests:** {module_history['total_tests']}")

                if module_history['tests']:
                    st.write("**Test History:**")
                    for test in module_history['tests']:
                        result_emoji = "✅" if test['pass_fail'] == 'pass' else "❌" if test['pass_fail'] == 'fail' else "⏳"
                        st.write(f"{result_emoji} {test['test_id']} - {test['status']} - {test['pass_fail']} - {datetime.fromisoformat(test['created_at']).strftime('%Y-%m-%d')}")
            else:
                st.warning(f"No history found for module: {module_serial_lookup}")

# ==================== TAB 5: DOCUMENTATION ====================
with tab5:
    st.header("Protocol Documentation")

    doc_tab1, doc_tab2, doc_tab3 = st.tabs([
        "📖 IEC 61215 Standard",
        "🔬 Test Procedure",
        "📊 Data Export"
    ])

    with doc_tab1:
        st.subheader("IEC 61215 MQT12 - Humidity-Freeze Test")

        st.markdown("""
        ### Purpose
        The humidity-freeze test evaluates the ability of PV modules to withstand the effects of high temperature
        and humidity followed by sub-zero temperatures.

        ### Test Sequence
        Each cycle consists of:

        1. **Ramp to Humid-Hot Conditions**
           - From ambient (25°C) to +85°C
           - Humidity ramped to 85% RH
           - Duration: ~6 minutes (at 10°C/min ramp rate)

        2. **Dwell at Humid-Hot**
           - Temperature: +85°C ± 2°C
           - Humidity: 85% ± 3% RH
           - Duration: 60 minutes

        3. **Ramp to Freeze**
           - From +85°C to -40°C
           - Humidity not controlled
           - Duration: ~12.5 minutes

        4. **Dwell at Freeze**
           - Temperature: -40°C ± 2°C
           - Duration: 60 minutes

        5. **Ramp to Ambient**
           - From -40°C to 25°C
           - Duration: ~6.5 minutes

        ### Pass/Fail Criteria
        - Maximum power degradation: ≤ 5%
        - No major visual defects (delamination, broken cells, broken interconnects)
        - Insulation resistance: ≥ 40 MΩ
        - Wet leakage current test passed

        ### Standard Reference
        - IEC 61215-2:2021 - Terrestrial photovoltaic (PV) modules - Design qualification and type approval
        - Section MQT 12: Humidity-freeze test
        """)

    with doc_tab2:
        st.subheader("Test Procedure")

        st.markdown("""
        ### Pre-Test Requirements

        1. **Module Conditioning**
           - Modules shall be at room temperature (25°C ± 5°C)
           - Modules shall be dry (no condensation)

        2. **Pre-Test Measurements**
           - Visual inspection for defects
           - Electrical performance (I-V curve)
           - Insulation resistance measurement
           - Optional: Electroluminescence (EL) imaging

        3. **Test Setup**
           - Mount module in environmental chamber
           - Connect monitoring sensors (if applicable)
           - Program chamber with cycle profile

        ### During Test

        1. **Monitoring**
           - Log temperature and humidity every minute
           - Check for condensation during transitions
           - Monitor chamber alarms

        2. **Data Collection**
           - Automated data logging recommended
           - Manual spot-checks acceptable
           - Note any anomalies or interruptions

        ### Post-Test Requirements

        1. **Module Recovery**
           - Allow module to stabilize at room temperature (minimum 2 hours)
           - Ensure module is completely dry

        2. **Post-Test Measurements**
           - Visual inspection (compare to pre-test)
           - Electrical performance (I-V curve, same conditions as pre-test)
           - Insulation resistance
           - Optional: EL imaging for comparison

        3. **Evaluation**
           - Calculate power degradation: ((P_pre - P_post) / P_pre) × 100%
           - Compare visual condition
           - Determine pass/fail per IEC 61215

        ### Safety Considerations
        - High voltage disconnect during chamber access
        - Proper PPE when handling modules
        - Follow chamber manufacturer's safety guidelines
        """)

    with doc_tab3:
        st.subheader("Export Test Data")

        export_tests = st.session_state.db.get_all_tests()

        if export_tests:
            export_test_options = {f"{t['test_id']} - {t['module_serial']}": t['test_id'] for t in export_tests}
            export_test_label = st.selectbox("Select Test to Export", list(export_test_options.keys()), key="export_select")
            export_test_id = export_test_options[export_test_label]

            export_col1, export_col2 = st.columns(2)

            with export_col1:
                if st.button("📥 Export as JSON"):
                    export_data = st.session_state.db.get_test(export_test_id)
                    json_str = json.dumps(export_data, indent=2)
                    st.download_button(
                        label="Download JSON",
                        data=json_str,
                        file_name=f"{export_test_id}_test_data.json",
                        mime="application/json"
                    )

            with export_col2:
                if st.button("📥 Export Measurements as CSV"):
                    export_data = st.session_state.db.get_test(export_test_id)

                    # Combine all measurements
                    all_measurements = []
                    for cycle in export_data.get('cycles', []):
                        for measurement in cycle.get('measurements', []):
                            all_measurements.append({
                                'test_id': export_test_id,
                                'cycle_number': cycle['cycle_number'],
                                **measurement
                            })

                    if all_measurements:
                        df_export = pd.DataFrame(all_measurements)
                        csv = df_export.to_csv(index=False)
                        st.download_button(
                            label="Download CSV",
                            data=csv,
                            file_name=f"{export_test_id}_measurements.csv",
                            mime="text/csv"
                        )
                    else:
                        st.warning("No measurement data available for export.")

        else:
            st.info("No tests available to export.")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>HF-001 Humidity Freeze Protocol Testing Interface v1.0.0</p>
    <p>Compliant with IEC 61215-2:2021 MQT12</p>
</div>
""", unsafe_allow_html=True)
