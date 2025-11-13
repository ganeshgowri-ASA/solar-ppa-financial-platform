"""
DIEL-001 Dielectric Withstand Test
IEC 61215 MQT02 - Test Protocol Interface

This page provides a comprehensive interface for executing and monitoring
dielectric withstand tests on PV modules according to IEC 61215 MQT02.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import json
import io

# Import protocol modules
from protocols import DIEL001Protocol
from protocols.diel_001_validation import validate_test_parameters, validate_environment
from utils.config import DIEL_001_CONFIG

# Page configuration
st.set_page_config(
    page_title="DIEL-001 Dielectric Withstand Test",
    page_icon="⚡",
    layout="wide"
)

# Custom CSS styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 30px;
        border-radius: 10px;
        margin-bottom: 30px;
        color: white;
        text-align: center;
    }
    .test-status-pass {
        background-color: #d4edda;
        border: 2px solid #28a745;
        border-radius: 5px;
        padding: 15px;
        text-align: center;
        font-weight: bold;
        color: #155724;
    }
    .test-status-fail {
        background-color: #f8d7da;
        border: 2px solid #dc3545;
        border-radius: 5px;
        padding: 15px;
        text-align: center;
        font-weight: bold;
        color: #721c24;
    }
    .test-status-marginal {
        background-color: #fff3cd;
        border: 2px solid #ffc107;
        border-radius: 5px;
        padding: 15px;
        text-align: center;
        font-weight: bold;
        color: #856404;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        margin: 10px 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 15px;
        border-radius: 4px;
        margin: 15px 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 15px;
        border-radius: 4px;
        margin: 15px 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>⚡ DIEL-001 Dielectric Withstand Test</h1>
    <p style="font-size: 18px; margin: 10px 0 0 0;">IEC 61215 MQT02 - PV Module Quality Test</p>
</div>
""", unsafe_allow_html=True)

# Initialize session state for DIEL-001 results
if 'diel_001_results' not in st.session_state:
    st.session_state.diel_001_results = {}

# Initialize protocol
protocol = DIEL001Protocol()

# Display protocol information
with st.expander("ℹ️ About This Test Protocol", expanded=False):
    st.markdown(f"""
    **Protocol ID:** {protocol.protocol_id}
    **Protocol Name:** {protocol.protocol_name}
    **Standard:** {protocol.standard}
    **Version:** {protocol.version}

    ### Purpose
    The dielectric withstand test verifies that PV modules can withstand specified high voltage
    without breakdown or excessive leakage current. This ensures the module's insulation integrity
    and electrical safety.

    ### Test Method
    - Apply test voltage (1000V + 2× system voltage) for 60 seconds
    - Monitor leakage current continuously
    - Verify no dielectric breakdown occurs
    - Measure post-test insulation resistance

    ### Pass/Fail Criteria
    - Leakage current must remain below {DIEL_001_CONFIG['electrical']['max_leakage_current']}μA
    - No dielectric breakdown or arcing
    - Post-test insulation resistance ≥ {DIEL_001_CONFIG['electrical']['min_insulation_resistance']}MΩ
    """)

# Create tabs for different sections
tab1, tab2, tab3, tab4 = st.tabs([
    "📋 Test Setup",
    "🔬 Execute Test",
    "📊 Results & Analysis",
    "📄 Reports & Export"
])

# ============================================================================
# TAB 1: TEST SETUP
# ============================================================================
with tab1:
    st.header("Test Setup and Configuration")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Module Information")

        serial_number = st.text_input(
            "Module Serial Number *",
            value="PV-2025-001",
            help="Enter the unique serial number of the PV module"
        )

        model = st.text_input(
            "Module Model *",
            value="ABC-400W-MONO",
            help="Enter the module model designation"
        )

        manufacturer = st.text_input(
            "Manufacturer",
            value="Solar Tech Industries",
            help="Enter the module manufacturer name"
        )

        system_voltage = st.number_input(
            "Maximum System Voltage (V) *",
            min_value=50.0,
            max_value=1500.0,
            value=600.0,
            step=50.0,
            help="Enter the maximum system voltage the module will be exposed to"
        )

        # Calculate test voltage
        voltage_calc = protocol.calculate_test_voltage(system_voltage)

        st.markdown("### Calculated Test Voltage")
        st.markdown(f"""
        <div class="metric-card">
            <h2 style="margin: 0; color: #667eea;">{voltage_calc['test_voltage']:.0f} V</h2>
            <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">
                Formula: {voltage_calc['formula']}
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.subheader("Environmental Conditions")

        temperature = st.number_input(
            "Temperature (°C) *",
            min_value=15.0,
            max_value=35.0,
            value=22.5,
            step=0.5,
            help=f"Optimal range: {DIEL_001_CONFIG['environment']['temperature_min']}-{DIEL_001_CONFIG['environment']['temperature_max']}°C"
        )

        humidity = st.number_input(
            "Relative Humidity (%RH) *",
            min_value=20.0,
            max_value=90.0,
            value=60.0,
            step=5.0,
            help=f"Optimal range: {DIEL_001_CONFIG['environment']['humidity_min']}-{DIEL_001_CONFIG['environment']['humidity_max']}%RH"
        )

        pressure = st.number_input(
            "Atmospheric Pressure (kPa)",
            min_value=80.0,
            max_value=110.0,
            value=101.325,
            step=0.1,
            help=f"Acceptable range: {DIEL_001_CONFIG['environment']['pressure_min']}-{DIEL_001_CONFIG['environment']['pressure_max']}kPa"
        )

        # Validate environmental conditions
        env_conditions = {
            'temperature': temperature,
            'humidity': humidity,
            'pressure': pressure
        }

        env_validation = validate_environment(env_conditions)

        if env_validation['status'] == 'optimal':
            st.success("✅ Environmental conditions are optimal")
        elif env_validation['status'] == 'acceptable':
            st.warning("⚠️ Environmental conditions are acceptable but not optimal")
            for warning in env_validation['warnings']:
                st.warning(f"• {warning}")
        else:
            st.error("❌ Environmental conditions are out of specification")
            for error in env_validation['errors']:
                st.error(f"• {error}")

    st.divider()

    # Advanced test parameters
    with st.expander("🔧 Advanced Test Parameters", expanded=False):
        col3, col4 = st.columns(2)

        with col3:
            test_duration = st.number_input(
                "Test Duration (seconds)",
                min_value=60,
                max_value=120,
                value=DIEL_001_CONFIG['duration']['nominal'],
                step=10,
                help="Duration to maintain test voltage"
            )

            frequency = st.selectbox(
                "Test Frequency (Hz)",
                options=[50, 60],
                index=1,
                help="AC test frequency"
            )

        with col4:
            test_voltage_override = st.number_input(
                "Test Voltage Override (V)",
                min_value=1000.0,
                max_value=5000.0,
                value=voltage_calc['test_voltage'],
                step=100.0,
                help="Override calculated test voltage (use with caution)"
            )

            operator_name = st.text_input(
                "Test Operator",
                value="System",
                help="Name of person conducting the test"
            )

    # Test quality simulation parameters
    with st.expander("🎯 Simulation Parameters", expanded=False):
        st.markdown("""
        <div class="info-box">
        <strong>Note:</strong> These parameters simulate different module quality levels for demonstration purposes.
        In real testing, these would be determined by actual module conditions.
        </div>
        """, unsafe_allow_html=True)

        insulation_quality = st.slider(
            "Module Insulation Quality",
            min_value=0.5,
            max_value=1.0,
            value=0.95,
            step=0.05,
            help="Simulated insulation quality (1.0 = perfect, 0.5 = poor)"
        )

        quality_description = {
            1.0: "Excellent - New module with perfect insulation",
            0.95: "Very Good - Standard production quality",
            0.90: "Good - Slight aging or minor defects",
            0.85: "Acceptable - Moderate aging",
            0.80: "Marginal - Significant aging or defects",
            0.75: "Poor - Near failure threshold",
            0.70: "Very Poor - Likely to fail",
            0.65: "Critical - Will likely fail",
            0.60: "Failing - Expected failure",
            0.55: "Failed - Catastrophic failure expected",
            0.50: "Catastrophic - Complete failure"
        }

        closest_quality = min(quality_description.keys(), key=lambda x: abs(x - insulation_quality))
        st.info(f"**Quality Level:** {quality_description[closest_quality]}")

    # Store setup parameters in session state
    st.session_state.diel_001_setup = {
        'module_specs': {
            'serial_number': serial_number,
            'model': model,
            'manufacturer': manufacturer,
            'system_voltage': system_voltage,
            'insulation_quality': insulation_quality,
            'operator': operator_name
        },
        'environmental_conditions': env_conditions,
        'test_parameters': {
            'test_voltage': test_voltage_override,
            'test_duration': test_duration,
            'frequency': frequency
        }
    }

# ============================================================================
# TAB 2: EXECUTE TEST
# ============================================================================
with tab2:
    st.header("Test Execution")

    if 'diel_001_setup' not in st.session_state:
        st.warning("⚠️ Please complete the Test Setup in Tab 1 before executing the test.")
    else:
        setup = st.session_state.diel_001_setup

        # Display test summary
        st.subheader("Test Summary")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Module", setup['module_specs']['serial_number'])
        with col2:
            st.metric("Test Voltage", f"{setup['test_parameters']['test_voltage']:.0f} V")
        with col3:
            st.metric("Duration", f"{setup['test_parameters']['test_duration']} s")
        with col4:
            st.metric("Temperature", f"{setup['environmental_conditions']['temperature']:.1f} °C")

        st.divider()

        # Pre-test validation
        st.subheader("Pre-Test Validation")

        # Validate parameters
        param_validation = validate_test_parameters({
            'system_voltage': setup['module_specs']['system_voltage'],
            'test_voltage': setup['test_parameters']['test_voltage'],
            'test_duration': setup['test_parameters']['test_duration'],
            'frequency': setup['test_parameters']['frequency']
        })

        # Validate environment
        env_validation = validate_environment(setup['environmental_conditions'])

        validation_passed = param_validation['valid'] and env_validation['valid']

        col1, col2 = st.columns(2)

        with col1:
            if param_validation['valid']:
                st.success("✅ Test parameters validated")
            else:
                st.error("❌ Test parameters invalid")
                for error in param_validation['errors']:
                    st.error(f"• {error}")

            if param_validation['warnings']:
                for warning in param_validation['warnings']:
                    st.warning(f"⚠️ {warning}")

        with col2:
            if env_validation['valid']:
                st.success("✅ Environmental conditions validated")
            else:
                st.error("❌ Environmental conditions invalid")
                for error in env_validation['errors']:
                    st.error(f"• {error}")

        st.divider()

        # Test execution button
        st.subheader("Execute Test")

        if not validation_passed:
            st.error("❌ Cannot execute test: Validation failed. Please correct the issues above.")
        else:
            st.success("✅ All pre-test validations passed. Ready to execute test.")

            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("🚀 Execute Dielectric Withstand Test", type="primary", use_container_width=True):
                    with st.spinner("Executing test... Please wait..."):
                        # Execute test simulation
                        test_results = protocol.run_test_simulation(
                            module_specs=setup['module_specs'],
                            environmental_conditions=setup['environmental_conditions'],
                            test_parameters=setup['test_parameters']
                        )

                        # Store results
                        st.session_state.diel_001_results = test_results
                        st.session_state.diel_001_completed = True

                        # Display immediate result
                        if test_results['status'] == 'completed':
                            result = test_results['test_result']['result']

                            if result == 'PASS':
                                st.success("🎉 TEST PASSED!")
                            elif result == 'MARGINAL':
                                st.warning("⚠️ TEST MARGINAL - Review required")
                            else:
                                st.error("❌ TEST FAILED")

                            st.info("✅ Test completed. View detailed results in the 'Results & Analysis' tab.")

# ============================================================================
# TAB 3: RESULTS & ANALYSIS
# ============================================================================
with tab3:
    st.header("Test Results and Analysis")

    if not st.session_state.diel_001_results:
        st.info("ℹ️ No test results available. Please execute a test first.")
    else:
        results = st.session_state.diel_001_results

        if results['status'] == 'error':
            st.error("❌ Test execution error")
            st.error(results['message'])
            for error in results.get('errors', []):
                st.error(f"• {error}")
        else:
            # Test result banner
            result_status = results['test_result']['result']
            risk_score = results['test_result']['risk_score']

            if result_status == 'PASS':
                st.markdown(f'<div class="test-status-pass">✅ TEST PASSED - Risk Score: {risk_score:.3f}</div>', unsafe_allow_html=True)
            elif result_status == 'MARGINAL':
                st.markdown(f'<div class="test-status-marginal">⚠️ TEST MARGINAL - Risk Score: {risk_score:.3f}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="test-status-fail">❌ TEST FAILED - Risk Score: {risk_score:.3f}</div>', unsafe_allow_html=True)

            st.divider()

            # Key measurements
            st.subheader("Key Measurements")

            measurements = results['test_measurements']

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                max_leakage = measurements['max_leakage_current']
                max_allowed = DIEL_001_CONFIG['electrical']['max_leakage_current']
                delta_color = "normal" if max_leakage <= max_allowed else "inverse"

                st.metric(
                    "Max Leakage Current",
                    f"{max_leakage:.2f} μA",
                    delta=f"Limit: {max_allowed} μA",
                    delta_color=delta_color
                )

            with col2:
                st.metric(
                    "Avg Leakage Current",
                    f"{measurements['avg_leakage_current']:.2f} μA",
                    delta=f"Hold: {measurements['hold_phase_avg_leakage']:.2f} μA"
                )

            with col3:
                post_insulation = measurements['post_test_insulation']
                min_insulation = DIEL_001_CONFIG['electrical']['min_insulation_resistance']
                delta_color_ins = "normal" if post_insulation >= min_insulation else "inverse"

                st.metric(
                    "Post-Test Insulation",
                    f"{post_insulation:.1f} MΩ",
                    delta=f"Min: {min_insulation} MΩ",
                    delta_color=delta_color_ins
                )

            with col4:
                breakdown = "YES" if measurements['breakdown_occurred'] else "NO"
                breakdown_delta = "❌ FAIL" if measurements['breakdown_occurred'] else "✅ OK"

                st.metric(
                    "Breakdown Occurred",
                    breakdown,
                    delta=breakdown_delta
                )

            st.divider()

            # Voltage and leakage current graph
            st.subheader("Test Data Visualization")

            df = pd.DataFrame(results['raw_data'])

            # Create subplot with two y-axes
            fig = go.Figure()

            # Voltage trace
            fig.add_trace(go.Scatter(
                x=df['time'],
                y=df['voltage'],
                name='Test Voltage',
                line=dict(color='#667eea', width=2),
                yaxis='y1'
            ))

            # Leakage current trace
            fig.add_trace(go.Scatter(
                x=df['time'],
                y=df['leakage_current'],
                name='Leakage Current',
                line=dict(color='#f093fb', width=2),
                fill='tozeroy',
                yaxis='y2'
            ))

            # Add threshold line for max leakage
            fig.add_hline(
                y=DIEL_001_CONFIG['electrical']['max_leakage_current'],
                line_dash="dash",
                line_color="red",
                annotation_text=f"Max Leakage Limit ({DIEL_001_CONFIG['electrical']['max_leakage_current']}μA)",
                annotation_position="right",
                yref='y2'
            )

            fig.update_layout(
                title="Voltage and Leakage Current vs Time",
                xaxis=dict(title="Time (seconds)"),
                yaxis=dict(
                    title="Voltage (V)",
                    side='left',
                    showgrid=True
                ),
                yaxis2=dict(
                    title="Leakage Current (μA)",
                    side='right',
                    overlaying='y',
                    showgrid=False
                ),
                hovermode='x unified',
                height=500
            )

            st.plotly_chart(fig, use_container_width=True)

            # Phase breakdown
            st.subheader("Test Phase Analysis")

            phase_stats = df.groupby('phase').agg({
                'leakage_current': ['mean', 'max', 'min'],
                'voltage': ['mean', 'max'],
                'time': 'count'
            }).round(2)

            st.dataframe(phase_stats, use_container_width=True)

            st.divider()

            # Risk analysis
            st.subheader("Risk Analysis")

            risk_level_info = DIEL_001_CONFIG['risk_levels'][results['test_result']['risk_level']]

            col1, col2 = st.columns([1, 2])

            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <h3 style="margin: 0;">Risk Score</h3>
                    <h1 style="margin: 10px 0; color: {risk_level_info['color']};">{risk_score:.3f}</h1>
                    <p style="margin: 0; color: {risk_level_info['color']}; font-weight: bold;">
                        {risk_level_info['label']}
                    </p>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown("**Pass/Fail Reasons:**")
                for reason in results['test_result']['reasons']:
                    st.write(f"• {reason}")

            st.divider()

            # Recommendations
            st.subheader("Recommendations")

            for i, rec in enumerate(results['test_result']['recommendations'], 1):
                if 'fail' in rec.lower() or 'do not' in rec.lower():
                    st.error(f"{i}. {rec}")
                elif 'warning' in rec.lower() or 'marginal' in rec.lower():
                    st.warning(f"{i}. {rec}")
                else:
                    st.success(f"{i}. {rec}")

# ============================================================================
# TAB 4: REPORTS & EXPORT
# ============================================================================
with tab4:
    st.header("Reports and Data Export")

    if not st.session_state.diel_001_results:
        st.info("ℹ️ No test results available. Please execute a test first.")
    else:
        results = st.session_state.diel_001_results

        if results['status'] == 'error':
            st.error("Cannot generate reports for failed test execution.")
        else:
            # HTML Report
            st.subheader("📄 HTML Test Report")

            html_report = protocol.generate_test_report_html(results)

            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown("Generate a comprehensive HTML report with all test details, measurements, and analysis.")

            with col2:
                if st.button("📥 Download HTML Report", use_container_width=True):
                    st.download_button(
                        label="Download Report",
                        data=html_report,
                        file_name=f"DIEL001_Report_{results['module_info']['serial_number']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                        mime="text/html",
                        use_container_width=True
                    )

            # Preview report
            with st.expander("👁️ Preview HTML Report"):
                st.components.v1.html(html_report, height=600, scrolling=True)

            st.divider()

            # CSV Data Export
            st.subheader("📊 CSV Data Export")

            csv_data = protocol.export_test_data_csv(results)

            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown("Export raw test data (voltage, leakage current, timestamps) in CSV format for further analysis.")

            with col2:
                st.download_button(
                    label="📥 Download CSV Data",
                    data=csv_data,
                    file_name=f"DIEL001_Data_{results['module_info']['serial_number']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            # Preview CSV
            with st.expander("👁️ Preview CSV Data (first 50 rows)"):
                df_preview = pd.DataFrame(results['raw_data']).head(50)
                st.dataframe(df_preview, use_container_width=True)

            st.divider()

            # JSON Export
            st.subheader("🔧 JSON Results Export")

            json_data = json.dumps(results, indent=2, default=str)

            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown("Export complete test results in JSON format for integration with other systems.")

            with col2:
                st.download_button(
                    label="📥 Download JSON",
                    data=json_data,
                    file_name=f"DIEL001_Results_{results['module_info']['serial_number']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json",
                    use_container_width=True
                )

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #666; padding: 20px;">
    <p><strong>DIEL-001 Dielectric Withstand Test Protocol</strong></p>
    <p>IEC 61215 MQT02 - Version 1.0.0</p>
    <p>© 2025 Solar PPA Financial Platform</p>
</div>
""", unsafe_allow_html=True)
