"""
AMMON-001 NH3 Exposure Testing Module
IEC 62716 compliant ammonia corrosion testing for photovoltaic modules
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
sys.path.append('..')

from utils.database_manager import NH3DatabaseManager
from utils.iec_62716_testing import (
    NH3ExposureCalculator,
    NH3TestValidator,
    NH3DataAnalyzer,
    calculate_all_degradations
)
from utils.config import (
    NH3_TEST_PARAMS,
    NH3_PASS_FAIL_CRITERIA,
    MODULE_TECHNOLOGY_TYPES,
    MEASUREMENT_TYPES,
    TEST_STATUS,
    QA_LOG_TYPES,
    IEC_62716_STANDARD_VERSION
)

st.set_page_config(page_title="NH3 Module Testing", page_icon="🧪", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #9B59B6 0%, #8E44AD 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: white;
    }
    .metric-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    .pass-status {
        background-color: #2ECC71;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        font-weight: bold;
    }
    .fail-status {
        background-color: #E74C3C;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        font-weight: bold;
    }
    .pending-status {
        background-color: #F39C12;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        font-weight: bold;
    }
    .warning-box {
        background-color: #FFF3CD;
        border-left: 4px solid #FFC107;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 5px;
    }
    .info-box {
        background-color: #D1ECF1;
        border-left: 4px solid #17A2B8;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🧪 AMMON-001 NH₃ Exposure Testing</h1>
    <p>IEC 62716 Compliant Ammonia Corrosion Testing for PV Modules</p>
</div>
""", unsafe_allow_html=True)

# Initialize database manager
@st.cache_resource
def get_db_manager():
    return NH3DatabaseManager()

db = get_db_manager()

# Initialize session state
if 'current_session_id' not in st.session_state:
    st.session_state.current_session_id = None
if 'module_testing' not in st.session_state:
    st.session_state.module_testing = {}

# Sidebar - Navigation
st.sidebar.title("Navigation")
page_mode = st.sidebar.radio(
    "Select Mode",
    ["Dashboard", "New Test Session", "Active Tests", "Data Entry", "Analysis & Reports", "QA Logs"]
)

# =======================
# DASHBOARD MODE
# =======================
if page_mode == "Dashboard":
    st.markdown("## 📊 Testing Dashboard")

    # Get statistics
    stats = db.get_statistics()
    sessions = db.get_all_test_sessions()

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Test Sessions", stats.get('total_sessions', 0))

    with col2:
        st.metric("Total Modules Tested", stats.get('total_samples', 0))

    with col3:
        st.metric("Total Exposure Cycles", stats.get('total_cycles', 0))

    with col4:
        passed = stats.get('pass_fail', {}).get('pass', 0)
        total_results = sum(stats.get('pass_fail', {}).values())
        pass_rate = (passed / total_results * 100) if total_results > 0 else 0
        st.metric("Pass Rate", f"{pass_rate:.1f}%")

    st.markdown("---")

    # Recent test sessions
    st.markdown("### 📝 Recent Test Sessions")

    if sessions:
        df_sessions = pd.DataFrame(sessions)
        df_sessions_display = df_sessions[[
            'session_id', 'test_name', 'test_date', 'test_status',
            'operator_name', 'facility_location'
        ]].copy()

        st.dataframe(df_sessions_display, use_container_width=True)

        # Quick access to session
        selected_session = st.selectbox(
            "Load Test Session",
            options=[s['session_id'] for s in sessions],
            format_func=lambda x: f"Session {x}: {next(s['test_name'] for s in sessions if s['session_id'] == x)}"
        )

        if st.button("Load Selected Session"):
            st.session_state.current_session_id = selected_session
            st.success(f"Loaded Session {selected_session}")
            st.rerun()
    else:
        st.info("No test sessions found. Create a new test session to get started.")

    # Pass/Fail visualization
    if stats.get('pass_fail'):
        st.markdown("### 📈 Pass/Fail Summary")
        fig = go.Figure(data=[go.Pie(
            labels=list(stats['pass_fail'].keys()),
            values=list(stats['pass_fail'].values()),
            marker=dict(colors=['#2ECC71', '#E74C3C', '#F39C12'])
        )])
        fig.update_layout(title="Test Results Distribution")
        st.plotly_chart(fig, use_container_width=True)

# =======================
# NEW TEST SESSION MODE
# =======================
elif page_mode == "New Test Session":
    st.markdown("## ➕ Create New Test Session")

    st.markdown("""
    <div class="info-box">
    <strong>IEC 62716 Standard Requirements:</strong><br>
    • NH₃ Concentration: 500 ± 50 ppm<br>
    • Temperature: 50 ± 2°C<br>
    • Relative Humidity: 85 ± 5%<br>
    • Total Exposure: 768 hours (32 days)<br>
    • Maximum Power Degradation: 5%
    </div>
    """, unsafe_allow_html=True)

    with st.form("new_test_session"):
        st.markdown("### Test Session Information")

        col1, col2 = st.columns(2)

        with col1:
            test_name = st.text_input(
                "Test Name *",
                help="Unique identifier for this test session"
            )

            operator_name = st.text_input(
                "Operator Name *",
                help="Name of test operator/engineer"
            )

            test_date = st.date_input(
                "Test Start Date *",
                value=datetime.now()
            )

        with col2:
            facility_location = st.text_input(
                "Testing Facility *",
                help="Location where testing is conducted"
            )

            standard_version = st.selectbox(
                "Standard Version",
                [IEC_62716_STANDARD_VERSION],
                help="IEC standard version"
            )

            test_status = st.selectbox(
                "Initial Status",
                list(TEST_STATUS.values()),
                index=1  # Default to 'In Progress'
            )

        submitted = st.form_submit_button("Create Test Session", type="primary")

        if submitted:
            if not test_name or not operator_name or not facility_location:
                st.error("Please fill in all required fields (marked with *)")
            else:
                # Create test session
                session_data = {
                    'test_name': test_name,
                    'test_date': test_date.isoformat(),
                    'operator_name': operator_name,
                    'facility_location': facility_location,
                    'standard_version': standard_version,
                    'test_status': [k for k, v in TEST_STATUS.items() if v == test_status][0]
                }

                session_id = db.create_test_session(session_data)

                # Log QA event
                db.log_qa_event({
                    'session_id': session_id,
                    'log_type': 'data_entry',
                    'user_name': operator_name,
                    'action_description': f"Created new test session: {test_name}",
                    'data_changed': session_data,
                    'validation_status': 'valid'
                })

                st.session_state.current_session_id = session_id
                st.success(f"✅ Test session created successfully! Session ID: {session_id}")
                st.balloons()

# =======================
# ACTIVE TESTS MODE
# =======================
elif page_mode == "Active Tests":
    st.markdown("## 🔬 Active Test Management")

    if st.session_state.current_session_id is None:
        st.warning("No test session selected. Please select a session from the dashboard or create a new one.")
    else:
        session_id = st.session_state.current_session_id
        session_info = db.get_test_session(session_id)

        if session_info:
            # Display session info
            st.markdown(f"### Session: {session_info['test_name']}")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Session ID", session_id)
            with col2:
                st.metric("Test Date", session_info['test_date'])
            with col3:
                st.metric("Operator", session_info['operator_name'])
            with col4:
                status = TEST_STATUS.get(session_info['test_status'], session_info['test_status'])
                st.metric("Status", status)

            st.markdown("---")

            # Tabs for different operations
            tab1, tab2, tab3 = st.tabs(["📦 Module Samples", "🌡️ Exposure Cycles", "📊 Quick View"])

            # TAB 1: Module Samples
            with tab1:
                st.markdown("### Add Module Sample")

                with st.form("add_module_sample"):
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        module_serial = st.text_input("Serial Number *")
                        manufacturer = st.text_input("Manufacturer *")
                        model_number = st.text_input("Model Number *")

                    with col2:
                        technology_type = st.selectbox("Technology Type", MODULE_TECHNOLOGY_TYPES)
                        rated_power = st.number_input("Rated Power (W)", min_value=0.0, value=400.0)
                        mfg_date = st.date_input("Manufacturing Date")

                    with col3:
                        initial_voc = st.number_input("Initial Voc (V)", min_value=0.0, format="%.2f")
                        initial_isc = st.number_input("Initial Isc (A)", min_value=0.0, format="%.2f")
                        initial_pmax = st.number_input("Initial Pmax (W)", min_value=0.0, format="%.2f")

                    visual_inspection = st.text_area("Pre-test Visual Inspection", height=100)

                    submit_sample = st.form_submit_button("Add Sample", type="primary")

                    if submit_sample:
                        if not module_serial or not manufacturer or not model_number:
                            st.error("Please fill in required fields")
                        else:
                            # Calculate initial fill factor
                            calc = NH3ExposureCalculator()
                            initial_ff = calc.calculate_fill_factor(initial_voc, initial_isc, initial_pmax)

                            sample_data = {
                                'session_id': session_id,
                                'module_serial_number': module_serial,
                                'manufacturer': manufacturer,
                                'model_number': model_number,
                                'technology_type': technology_type,
                                'rated_power_w': rated_power,
                                'manufacturing_date': mfg_date.isoformat(),
                                'initial_voc': initial_voc,
                                'initial_isc': initial_isc,
                                'initial_pmax': initial_pmax,
                                'initial_fill_factor': initial_ff,
                                'visual_inspection_pre': visual_inspection
                            }

                            sample_id = db.add_module_sample(sample_data)

                            # Log QA event
                            db.log_qa_event({
                                'session_id': session_id,
                                'log_type': 'data_entry',
                                'user_name': session_info['operator_name'],
                                'action_description': f"Added module sample: {module_serial}",
                                'data_changed': sample_data,
                                'validation_status': 'valid'
                            })

                            st.success(f"✅ Sample added! Sample ID: {sample_id}, Fill Factor: {initial_ff:.4f}")

                st.markdown("---")

                # Display existing samples
                samples = db.get_session_samples(session_id)
                if samples:
                    st.markdown("### Registered Module Samples")
                    df_samples = pd.DataFrame(samples)
                    st.dataframe(df_samples, use_container_width=True)
                else:
                    st.info("No module samples registered yet.")

            # TAB 2: Exposure Cycles
            with tab2:
                st.markdown("### Record NH₃ Exposure Cycle")

                # Get existing cycles to determine next cycle number
                existing_cycles = db.get_exposure_cycles(session_id)
                next_cycle = len(existing_cycles) + 1

                with st.form("add_exposure_cycle"):
                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown(f"**Cycle Number:** {next_cycle}")

                        start_datetime = st.date_input("Start Date", value=datetime.now())
                        start_time = st.time_input("Start Time", value=datetime.now().time())

                        nh3_concentration = st.number_input(
                            "NH₃ Concentration (ppm) *",
                            min_value=0.0,
                            value=NH3_TEST_PARAMS['standard_concentration_ppm'],
                            help=f"Target: {NH3_TEST_PARAMS['standard_concentration_ppm']} ppm"
                        )

                        temperature = st.number_input(
                            "Temperature (°C) *",
                            min_value=0.0,
                            value=NH3_TEST_PARAMS['test_temperature_c'],
                            format="%.1f",
                            help=f"Target: {NH3_TEST_PARAMS['test_temperature_c']}°C"
                        )

                    with col2:
                        end_datetime = st.date_input("End Date", value=datetime.now() + timedelta(hours=24))
                        end_time = st.time_input("End Time", value=datetime.now().time())

                        humidity = st.number_input(
                            "Relative Humidity (%)",
                            min_value=0.0,
                            max_value=100.0,
                            value=NH3_TEST_PARAMS['relative_humidity_percent'],
                            format="%.1f",
                            help=f"Target: {NH3_TEST_PARAMS['relative_humidity_percent']}%"
                        )

                        pressure = st.number_input(
                            "Chamber Pressure (kPa)",
                            min_value=0.0,
                            value=NH3_TEST_PARAMS['chamber_pressure_kpa'],
                            format="%.2f"
                        )

                    notes = st.text_area("Cycle Notes", height=100)

                    submit_cycle = st.form_submit_button("Record Cycle", type="primary")

                    if submit_cycle:
                        # Combine date and time
                        start_dt = datetime.combine(start_datetime, start_time)
                        end_dt = datetime.combine(end_datetime, end_time)

                        # Calculate duration
                        duration = (end_dt - start_dt).total_seconds() / 3600

                        # Validate conditions
                        validator = NH3TestValidator()
                        val_conc = validator.validate_nh3_concentration(nh3_concentration)
                        val_temp = validator.validate_temperature(temperature)
                        val_hum = validator.validate_humidity(humidity)

                        # Show validation results
                        all_valid = val_conc[0] and val_temp[0] and val_hum[0]

                        if not all_valid:
                            st.warning("⚠️ Test conditions outside specification:")
                            if not val_conc[0]:
                                st.error(val_conc[1])
                            if not val_temp[0]:
                                st.error(val_temp[1])
                            if not val_hum[0]:
                                st.error(val_hum[1])
                            st.info("You can still record this cycle, but it may affect compliance.")

                        cycle_data = {
                            'session_id': session_id,
                            'cycle_number': next_cycle,
                            'start_datetime': start_dt.isoformat(),
                            'end_datetime': end_dt.isoformat(),
                            'nh3_concentration_ppm': nh3_concentration,
                            'temperature_c': temperature,
                            'relative_humidity_percent': humidity,
                            'chamber_pressure_kpa': pressure,
                            'exposure_duration_hours': duration,
                            'cycle_status': 'completed',
                            'notes': notes
                        }

                        cycle_id = db.add_exposure_cycle(cycle_data)

                        # Log QA event
                        db.log_qa_event({
                            'session_id': session_id,
                            'log_type': 'data_entry',
                            'user_name': session_info['operator_name'],
                            'action_description': f"Recorded exposure cycle {next_cycle}",
                            'data_changed': cycle_data,
                            'validation_status': 'valid' if all_valid else 'warning'
                        })

                        st.success(f"✅ Cycle {next_cycle} recorded! Duration: {duration:.1f} hours")

                st.markdown("---")

                # Display existing cycles
                if existing_cycles:
                    st.markdown("### Exposure Cycle History")
                    df_cycles = pd.DataFrame(existing_cycles)

                    # Summary metrics
                    total_hours = sum(c['exposure_duration_hours'] for c in existing_cycles)
                    target_hours = NH3_TEST_PARAMS['total_exposure_hours']
                    progress = (total_hours / target_hours * 100) if target_hours > 0 else 0

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Cycles", len(existing_cycles))
                    with col2:
                        st.metric("Total Exposure Hours", f"{total_hours:.1f}")
                    with col3:
                        st.metric("Progress", f"{progress:.1f}%")

                    st.progress(min(progress / 100, 1.0))

                    st.dataframe(df_cycles, use_container_width=True)
                else:
                    st.info("No exposure cycles recorded yet.")

            # TAB 3: Quick View
            with tab3:
                samples = db.get_session_samples(session_id)
                cycles = db.get_exposure_cycles(session_id)

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("### 📦 Samples")
                    st.metric("Total Samples", len(samples))

                    if samples:
                        for sample in samples[:5]:  # Show first 5
                            st.text(f"• {sample['module_serial_number']} ({sample['manufacturer']})")

                with col2:
                    st.markdown("### 🌡️ Exposure Progress")
                    st.metric("Total Cycles", len(cycles))

                    if cycles:
                        total_hours = sum(c['exposure_duration_hours'] for c in cycles)
                        target_hours = NH3_TEST_PARAMS['total_exposure_hours']
                        st.metric("Exposure Hours", f"{total_hours:.1f} / {target_hours}")

                        calc = NH3ExposureCalculator()
                        remaining = calc.estimate_remaining_cycles(len(cycles), total_hours)
                        st.metric("Estimated Remaining Cycles", remaining)

        else:
            st.error("Session not found!")

# =======================
# DATA ENTRY MODE
# =======================
elif page_mode == "Data Entry":
    st.markdown("## 📝 Measurement Data Entry")

    if st.session_state.current_session_id is None:
        st.warning("No test session selected.")
    else:
        session_id = st.session_state.current_session_id
        samples = db.get_session_samples(session_id)

        if not samples:
            st.warning("No module samples found. Please add samples first.")
        else:
            st.markdown("### Record Module Measurement")

            # Select sample
            sample_options = {s['sample_id']: f"{s['module_serial_number']} - {s['manufacturer']}"
                            for s in samples}
            selected_sample_id = st.selectbox("Select Module Sample", options=list(sample_options.keys()),
                                             format_func=lambda x: sample_options[x])

            # Get sample initial values
            selected_sample = next(s for s in samples if s['sample_id'] == selected_sample_id)

            with st.form("add_measurement"):
                col1, col2 = st.columns(2)

                with col1:
                    measurement_type = st.selectbox("Measurement Type", MEASUREMENT_TYPES)
                    measurement_datetime = st.date_input("Measurement Date", value=datetime.now())
                    measurement_time = st.time_input("Measurement Time", value=datetime.now().time())

                    voc = st.number_input("Voc (V)", min_value=0.0, format="%.2f",
                                         help=f"Initial: {selected_sample['initial_voc']:.2f}V")
                    isc = st.number_input("Isc (A)", min_value=0.0, format="%.2f",
                                         help=f"Initial: {selected_sample['initial_isc']:.2f}A")

                with col2:
                    pmax = st.number_input("Pmax (W)", min_value=0.0, format="%.2f",
                                          help=f"Initial: {selected_sample['initial_pmax']:.2f}W")

                    # Calculate current fill factor and degradation
                    calc = NH3ExposureCalculator()
                    current_ff = calc.calculate_fill_factor(voc, isc, pmax)
                    st.info(f"Calculated Fill Factor: {current_ff:.4f} (Initial: {selected_sample['initial_fill_factor']:.4f})")

                    visual_defects = st.text_area("Visual Defects", height=100)

                notes = st.text_area("Measurement Notes", height=80)

                submit_measurement = st.form_submit_button("Record Measurement", type="primary")

                if submit_measurement:
                    # Calculate degradations
                    degradations = calculate_all_degradations(
                        {
                            'voc': selected_sample['initial_voc'],
                            'isc': selected_sample['initial_isc'],
                            'pmax': selected_sample['initial_pmax'],
                            'fill_factor': selected_sample['initial_fill_factor']
                        },
                        {
                            'voc': voc,
                            'isc': isc,
                            'pmax': pmax,
                            'fill_factor': current_ff
                        }
                    )

                    measurement_dt = datetime.combine(measurement_datetime, measurement_time)

                    measurement_data = {
                        'sample_id': selected_sample_id,
                        'cycle_id': None,  # Can be linked later
                        'measurement_datetime': measurement_dt.isoformat(),
                        'measurement_type': measurement_type,
                        'voc_v': voc,
                        'isc_a': isc,
                        'pmax_w': pmax,
                        'fill_factor': current_ff,
                        'degradation_percent': degradations.get('pmax_degradation', 0),
                        'visual_defects': visual_defects,
                        'ir_image_path': None,
                        'el_image_path': None,
                        'notes': notes
                    }

                    measurement_id = db.add_measurement(measurement_data)

                    # Log QA event
                    session_info = db.get_test_session(session_id)
                    db.log_qa_event({
                        'session_id': session_id,
                        'log_type': 'data_entry',
                        'user_name': session_info['operator_name'],
                        'action_description': f"Recorded measurement for sample {selected_sample['module_serial_number']}",
                        'data_changed': measurement_data,
                        'validation_status': 'valid'
                    })

                    st.success(f"✅ Measurement recorded! ID: {measurement_id}")
                    st.info(f"**Degradations:** Voc: {degradations.get('voc_degradation', 0):.2f}%, "
                           f"Isc: {degradations.get('isc_degradation', 0):.2f}%, "
                           f"Pmax: {degradations.get('pmax_degradation', 0):.2f}%, "
                           f"FF: {degradations.get('ff_degradation', 0):.2f}%")

            st.markdown("---")

            # Show existing measurements
            st.markdown("### Recent Measurements")
            measurements = db.get_sample_measurements(selected_sample_id)

            if measurements:
                df_meas = pd.DataFrame(measurements)
                st.dataframe(df_meas, use_container_width=True)

                # Degradation trend chart
                if len(measurements) > 1:
                    st.markdown("### Degradation Trend")
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=list(range(len(measurements))),
                        y=[m['degradation_percent'] for m in measurements],
                        mode='lines+markers',
                        name='Power Degradation',
                        line=dict(color='#E74C3C', width=2)
                    ))
                    fig.add_hline(y=NH3_PASS_FAIL_CRITERIA['max_power_degradation_percent'],
                                line_dash="dash", line_color="red",
                                annotation_text="Failure Threshold (5%)")
                    fig.update_layout(
                        xaxis_title="Measurement Number",
                        yaxis_title="Degradation (%)",
                        hovermode='x unified'
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No measurements recorded yet.")

# =======================
# ANALYSIS & REPORTS MODE
# =======================
elif page_mode == "Analysis & Reports":
    st.markdown("## 📈 Analysis & Compliance Reports")

    if st.session_state.current_session_id is None:
        st.warning("No test session selected.")
    else:
        session_id = st.session_state.current_session_id
        session_info = db.get_test_session(session_id)
        samples = db.get_session_samples(session_id)
        cycles = db.get_exposure_cycles(session_id)

        st.markdown(f"### Session: {session_info['test_name']}")

        tab1, tab2, tab3 = st.tabs(["📊 Overview", "📉 Degradation Analysis", "✅ Compliance Report"])

        # TAB 1: Overview
        with tab1:
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Samples", len(samples))
                st.metric("Total Cycles", len(cycles))

            with col2:
                if cycles:
                    total_hours = sum(c['exposure_duration_hours'] for c in cycles)
                    st.metric("Total Exposure Hours", f"{total_hours:.1f}")
                    target = NH3_TEST_PARAMS['total_exposure_hours']
                    progress = (total_hours / target * 100) if target > 0 else 0
                    st.metric("Progress to Target", f"{progress:.1f}%")

            with col3:
                if cycles:
                    avg_conc = sum(c['nh3_concentration_ppm'] for c in cycles) / len(cycles)
                    avg_temp = sum(c['temperature_c'] for c in cycles) / len(cycles)
                    st.metric("Avg NH₃ Conc.", f"{avg_conc:.1f} ppm")
                    st.metric("Avg Temperature", f"{avg_temp:.1f}°C")

            # Exposure cycle visualization
            if cycles:
                st.markdown("### Exposure Cycle Parameters")
                df_cycles = pd.DataFrame(cycles)

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df_cycles['cycle_number'],
                    y=df_cycles['nh3_concentration_ppm'],
                    name='NH₃ Concentration',
                    yaxis='y',
                    line=dict(color='#FF6B35')
                ))
                fig.add_trace(go.Scatter(
                    x=df_cycles['cycle_number'],
                    y=df_cycles['temperature_c'],
                    name='Temperature',
                    yaxis='y2',
                    line=dict(color='#004E89')
                ))

                fig.update_layout(
                    xaxis=dict(title='Cycle Number'),
                    yaxis=dict(title='NH₃ Concentration (ppm)', side='left'),
                    yaxis2=dict(title='Temperature (°C)', side='right', overlaying='y'),
                    hovermode='x unified'
                )
                st.plotly_chart(fig, use_container_width=True)

        # TAB 2: Degradation Analysis
        with tab2:
            if samples:
                selected_sample_for_analysis = st.selectbox(
                    "Select Sample for Analysis",
                    options=[s['sample_id'] for s in samples],
                    format_func=lambda x: next(s['module_serial_number'] for s in samples if s['sample_id'] == x)
                )

                measurements = db.get_sample_measurements(selected_sample_for_analysis)

                if measurements and len(measurements) > 1:
                    analyzer = NH3DataAnalyzer()
                    trend = analyzer.analyze_degradation_trend(measurements)

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Trend", trend['trend'].upper())
                    with col2:
                        st.metric("R² Value", f"{trend['r_squared']:.4f}")
                    with col3:
                        st.metric("Projected Final Deg.", f"{trend.get('projected_final_degradation', 0):.2f}%")

                    # Multi-parameter degradation chart
                    df_meas = pd.DataFrame(measurements)

                    fig = go.Figure()
                    if 'voc_v' in df_meas.columns:
                        voc_deg = [(selected_sample['initial_voc'] - v) / selected_sample['initial_voc'] * 100
                                  for v in df_meas['voc_v'] if selected_sample['initial_voc'] > 0]
                        if voc_deg:
                            fig.add_trace(go.Scatter(y=voc_deg, name='Voc Degradation', mode='lines+markers'))

                    if 'isc_a' in df_meas.columns:
                        isc_deg = [(selected_sample['initial_isc'] - i) / selected_sample['initial_isc'] * 100
                                  for i in df_meas['isc_a'] if selected_sample['initial_isc'] > 0]
                        if isc_deg:
                            fig.add_trace(go.Scatter(y=isc_deg, name='Isc Degradation', mode='lines+markers'))

                    if 'pmax_w' in df_meas.columns:
                        pmax_deg = [(selected_sample['initial_pmax'] - p) / selected_sample['initial_pmax'] * 100
                                   for p in df_meas['pmax_w'] if selected_sample['initial_pmax'] > 0]
                        if pmax_deg:
                            fig.add_trace(go.Scatter(y=pmax_deg, name='Pmax Degradation', mode='lines+markers'))

                    fig.add_hline(y=5, line_dash="dash", line_color="red",
                                annotation_text="Failure Threshold")
                    fig.update_layout(
                        title="Multi-Parameter Degradation Analysis",
                        xaxis_title="Measurement Number",
                        yaxis_title="Degradation (%)",
                        hovermode='x unified'
                    )
                    st.plotly_chart(fig, use_container_width=True)

                    # Anomaly detection
                    anomalies = analyzer.identify_anomalies(measurements)
                    if anomalies:
                        st.warning(f"⚠️ {len(anomalies)} anomalous measurement(s) detected!")
                        for anom in anomalies:
                            st.error(f"Measurement at {anom['measurement']['measurement_datetime']}: "
                                   f"Z-score: {anom['z_score']}, Deviation: {anom['deviation']:.2f}%")
                else:
                    st.info("Insufficient measurements for trend analysis (minimum 2 required)")
            else:
                st.info("No samples available for analysis")

        # TAB 3: Compliance Report
        with tab3:
            if samples and cycles:
                analyzer = NH3DataAnalyzer()

                # Get all results for samples
                results = []
                for sample in samples:
                    result = db.get_test_result(sample['sample_id'])
                    if result:
                        results.append(result)

                compliance_report = analyzer.generate_compliance_report(
                    session_info, cycles, samples, results
                )

                # Display compliance status
                status = compliance_report['overall_compliance']
                if status == 'compliant':
                    st.success("✅ TEST SESSION IS COMPLIANT WITH IEC 62716")
                else:
                    st.error("❌ TEST SESSION IS NON-COMPLIANT")

                # Display details
                st.markdown("### Compliance Details")

                # Exposure duration
                dur_comp = compliance_report['compliance_summary']['exposure_duration']
                st.markdown(f"**Exposure Duration:** {'✅' if dur_comp['valid'] else '❌'} {dur_comp['message']}")

                # Test conditions
                cond_comp = compliance_report['compliance_summary']['test_conditions']
                if cond_comp['valid']:
                    st.markdown(f"**Test Conditions:** ✅ All {cond_comp['total_cycles_checked']} cycles within specification")
                else:
                    st.markdown(f"**Test Conditions:** ❌ {cond_comp['cycles_with_issues']} cycle(s) out of specification")
                    for issue in cond_comp['issues']:
                        st.error(f"Cycle {issue['cycle']}: {', '.join(issue['issues'])}")

                # Pass/fail summary
                st.markdown("### Test Results Summary")
                pf_summary = compliance_report['pass_fail_summary']

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Tested", pf_summary['total_tested'])
                with col2:
                    st.metric("Passed", pf_summary['passed'], delta=None)
                with col3:
                    st.metric("Failed", pf_summary['failed'], delta=None)
                with col4:
                    st.metric("Pass Rate", f"{pf_summary['pass_rate']:.1f}%")

                # Export report
                if st.button("📄 Export Compliance Report (JSON)"):
                    import json
                    report_json = json.dumps(compliance_report, indent=2, default=str)
                    st.download_button(
                        label="Download JSON",
                        data=report_json,
                        file_name=f"compliance_report_session_{session_id}.json",
                        mime="application/json"
                    )
            else:
                st.info("Complete test samples and exposure cycles to generate compliance report")

# =======================
# QA LOGS MODE
# =======================
elif page_mode == "QA Logs":
    st.markdown("## 📋 Quality Assurance Logs")

    if st.session_state.current_session_id:
        session_id = st.session_state.current_session_id
        qa_logs = db.get_qa_log(session_id)

        st.markdown(f"### QA Logs for Session {session_id}")

        if qa_logs:
            df_logs = pd.DataFrame(qa_logs)
            df_logs_display = df_logs[['log_id', 'log_datetime', 'log_type', 'user_name',
                                       'action_description', 'validation_status']].copy()

            # Color code by validation status
            st.dataframe(df_logs_display, use_container_width=True)

            # Log type distribution
            log_type_counts = df_logs['log_type'].value_counts()
            fig = px.bar(
                x=log_type_counts.index,
                y=log_type_counts.values,
                labels={'x': 'Log Type', 'y': 'Count'},
                title='QA Activity Distribution'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No QA logs found for this session")
    else:
        st.warning("No test session selected")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
<p>AMMON-001 NH₃ Exposure Testing System | IEC 62716:2013 Compliant</p>
<p>Solar PPA Financial Platform | Module Quality Assurance</p>
</div>
""", unsafe_allow_html=True)
