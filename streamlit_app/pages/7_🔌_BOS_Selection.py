"""BOS Selection page."""

import streamlit as st
import sys
from pathlib import Path
import numpy as np

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from modules.bos_selection import ComponentSelector

st.set_page_config(page_title="BOS Selection", page_icon="🔌", layout="wide")

st.title("🔌 BOS Selection")
st.markdown("Component database and inverter sizing")

with st.sidebar:
    st.header("System Parameters")
    capacity_kw = st.number_input("DC Capacity (kW)", value=1000, min_value=1)
    dc_ac_ratio = st.slider("DC:AC Ratio", 1.1, 1.3, 1.25, 0.05)

if st.button("🔍 Select Components", type="primary"):
    with st.spinner("Selecting optimal components..."):
        selector = ComponentSelector()

        # Select module
        module_selection = selector.select_module(capacity_kw)

        # Select inverter
        inverter_selection = selector.select_inverter(capacity_kw, dc_ac_ratio)

        st.session_state.module_selection = module_selection
        st.session_state.inverter_selection = inverter_selection

if 'module_selection' in st.session_state:
    st.header("Module Selection")

    module = st.session_state.module_selection

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Selected Module")
        st.write(f"**Manufacturer**: {module['module']['manufacturer']}")
        st.write(f"**Model**: {module['module']['model']}")
        st.write(f"**Power**: {module['module']['power_wp']} Wp")
        st.write(f"**Efficiency**: {module['module']['efficiency']}%")

    with col2:
        st.metric("Quantity", f"{module['quantity']:,}")
        st.metric("Total Capacity", f"{module['total_capacity_kw']:.2f} kW")
        st.metric("Total Cost", f"₹{module['total_cost']/100000:.2f} L")

if 'inverter_selection' in st.session_state:
    st.header("Inverter Selection")

    inverter = st.session_state.inverter_selection

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Selected Inverter")
        st.write(f"**Manufacturer**: {inverter['inverter']['manufacturer']}")
        st.write(f"**Model**: {inverter['inverter']['model']}")
        st.write(f"**Power**: {inverter['inverter']['power_kw']} kW")
        st.write(f"**Efficiency**: {inverter['inverter']['efficiency']}%")

    with col2:
        st.metric("Quantity", f"{inverter['quantity']}")
        st.metric("Total AC Capacity", f"{inverter['total_capacity_kw']:.2f} kW")
        st.metric("Total Cost", f"₹{inverter['total_cost']/100000:.2f} L")

if not ('module_selection' in st.session_state):
    st.info("Configure parameters and select components")
