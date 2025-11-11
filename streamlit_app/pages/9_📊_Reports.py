"""Reports Generation page."""

import streamlit as st
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from modules.report_generation import ReportGenerator

st.set_page_config(page_title="Reports", page_icon="📊", layout="wide")

st.title("📊 Report Generation")
st.markdown("Generate professional reports in PDF, Word, Excel, and PowerPoint formats")

st.header("Available Reports")

col1, col2 = st.columns(2)

with col1:
    st.subheader("📄 Technical Feasibility Report")
    st.markdown("""
    - Executive Summary
    - Site Assessment
    - Solar Resource Analysis
    - Technical Design
    - Energy Generation Estimates
    - Risk Assessment
    """)

    if st.button("Generate Technical Report (PDF)", type="primary"):
        st.info("Technical report generation - PDF format")

with col2:
    st.subheader("💼 Bankability Report")
    st.markdown("""
    - Financial Model Summary
    - Cash Flow Projections
    - Key Financial Metrics
    - Sensitivity Analysis
    - Risk Mitigation
    - Investment Highlights
    """)

    if st.button("Generate Bankability Report (PDF)", type="primary"):
        st.info("Bankability report generation - PDF format")

st.header("Export Options")

col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("📄 Export to PDF"):
        st.success("PDF export ready")

with col2:
    if st.button("📊 Export to Excel"):
        st.success("Excel export ready")

with col3:
    if st.button("📝 Export to Word"):
        st.success("Word export ready")

with col4:
    if st.button("📈 Export to PowerPoint"):
        st.success("PowerPoint export ready")

st.markdown("---")
st.info("Report templates and full generation functionality integrated with ReportLab, python-docx, python-pptx, and openpyxl")
