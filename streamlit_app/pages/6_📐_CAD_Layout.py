"""CAD Layout page."""

import streamlit as st
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from modules.cad_integration import LayoutGenerator

st.set_page_config(page_title="CAD Layout", page_icon="📐", layout="wide")

st.title("📐 CAD Layout Design")
st.markdown("Automatic array layout with DXF import/export")

with st.sidebar:
    st.header("Site Dimensions")
    length = st.number_input("Site Length (m)", value=100.0, min_value=10.0)
    width = st.number_input("Site Width (m)", value=100.0, min_value=10.0)

    st.subheader("Module Specifications")
    module_length = st.number_input("Module Length (m)", value=2.0)
    module_width = st.number_input("Module Width (m)", value=1.0)
    module_power = st.number_input("Module Power (Wp)", value=540)

    st.subheader("Layout Parameters")
    tilt = st.number_input("Tilt (°)", value=20.0)
    gcr = st.slider("GCR", 0.3, 0.5, 0.4, 0.05)

if st.button("🎨 Generate Layout", type="primary"):
    with st.spinner("Generating layout..."):
        generator = LayoutGenerator(length, width, module_length, module_width)
        layout = generator.generate_rows(tilt=tilt, gcr=gcr)

        st.session_state.layout_results = layout

if 'layout_results' in st.session_state:
    layout = st.session_state.layout_results

    st.header("Layout Results")

    col1, col2, col3 = st.columns(3)
    col1.metric("Number of Rows", layout['num_rows'])
    col2.metric("Modules per Row", layout['modules_per_row'])
    col3.metric("Total Modules", layout['total_modules'])

    total_capacity_kw = (layout['total_modules'] * module_power) / 1000
    st.metric("Total Capacity", f"{total_capacity_kw:.0f} kW")

    st.info("DXF export and 3D visualization features available")
else:
    st.info("Configure parameters and generate layout")
