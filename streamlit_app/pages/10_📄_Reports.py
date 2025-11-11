"""
Report Generation Page
======================

Streamlit page for generating comprehensive bankability reports.
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime
import tempfile

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from modules.report_generation.data_models import (
    ReportData, ReportType, ReportFormat, create_sample_data, BrandingConfig
)
from modules.report_generation.pdf_generator import PDFReportGenerator
from modules.report_generation.docx_generator import DOCXReportGenerator
from modules.report_generation.pptx_generator import PPTXReportGenerator
from modules.report_generation.excel_exporter import ExcelExporter
from modules.report_generation.template_manager import TemplateManager


# Page configuration
st.set_page_config(
    page_title="Report Generation",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Report Generation System")
st.markdown("Generate comprehensive bankability reports for solar PV projects")

# Sidebar for report configuration
with st.sidebar:
    st.header("Report Configuration")

    # Report Type Selection
    report_type_options = {
        "Executive Summary": ReportType.EXECUTIVE_SUMMARY,
        "Technical Feasibility Report": ReportType.TECHNICAL_FEASIBILITY,
        "Financial Bankability Report": ReportType.FINANCIAL_BANKABILITY,
        "Risk Assessment Report": ReportType.RISK_ASSESSMENT,
        "Investor Presentation": ReportType.INVESTOR_PRESENTATION,
        "Detailed Project Report (DPR)": ReportType.DETAILED_PROJECT_REPORT
    }

    selected_report_type = st.selectbox(
        "Report Type",
        options=list(report_type_options.keys()),
        help="Select the type of report to generate"
    )

    # Format Selection
    format_options = {
        "PDF": ReportFormat.PDF,
        "Microsoft Word (DOCX)": ReportFormat.DOCX,
        "PowerPoint (PPTX)": ReportFormat.PPTX,
        "Excel (XLSX)": ReportFormat.XLSX,
        "HTML": ReportFormat.HTML
    }

    selected_formats = st.multiselect(
        "Export Formats",
        options=list(format_options.keys()),
        default=["PDF"],
        help="Select one or more export formats"
    )

    st.divider()

    # Branding Options
    st.subheader("Branding")

    company_name = st.text_input("Company Name", value="Solar PPA Platform")

    show_watermark = st.checkbox("Show Watermark", value=True)
    watermark_text = st.text_input("Watermark Text", value="DRAFT", disabled=not show_watermark)

    primary_color = st.color_picker("Primary Color", value="#1f77b4")

    st.divider()

    # Data Source
    st.subheader("Data Source")
    data_source = st.radio(
        "Use:",
        options=["Sample Data", "Project Data (Not Available)"],
        help="Sample data is used for demonstration"
    )

# Main content area
tab1, tab2, tab3 = st.tabs(["Generate Reports", "Preview", "History"])

with tab1:
    st.header("Generate Reports")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("""
        ### Report Description

        Generate professional bankability reports for solar PV projects including:

        - **Executive Summary**: High-level overview of project metrics and viability
        - **Technical Feasibility**: Site assessment, system design, and generation estimates
        - **Financial Bankability**: CAPEX/OPEX, cash flows, IRR, NPV, LCOE, and DSCR analysis
        - **Risk Assessment**: Risk identification, scoring, and mitigation strategies
        - **Investor Presentation**: Professional PowerPoint for stakeholder presentations
        - **Detailed Project Report**: Comprehensive report combining all sections
        """)

    with col2:
        st.info("""
        **Features:**
        - Professional formatting
        - Auto-populated data
        - Charts and graphs
        - Multiple export formats
        - Custom branding
        - Digital signatures (optional)
        """)

    st.divider()

    # Generate button
    if st.button("🚀 Generate Reports", type="primary", use_container_width=True):
        if not selected_formats:
            st.error("Please select at least one export format")
        else:
            # Create progress bar
            progress_bar = st.progress(0)
            status_text = st.empty()

            # Load data
            status_text.text("Loading project data...")
            progress_bar.progress(10)

            # Create report data with custom branding
            report_data = create_sample_data()
            report_data.branding = BrandingConfig(
                company_name=company_name,
                primary_color=primary_color,
                show_watermark=show_watermark,
                watermark_text=watermark_text if show_watermark else ""
            )

            report_type = report_type_options[selected_report_type]

            # Generate reports
            generated_files = []
            total_formats = len(selected_formats)

            for idx, format_name in enumerate(selected_formats):
                format_type = format_options[format_name]
                progress = 20 + int((idx / total_formats) * 70)
                status_text.text(f"Generating {format_name} report...")
                progress_bar.progress(progress)

                try:
                    if format_type == ReportFormat.PDF:
                        generator = PDFReportGenerator(report_data)
                        file_bytes = generator.generate_report(report_type)
                        file_ext = "pdf"
                        mime_type = "application/pdf"

                    elif format_type == ReportFormat.DOCX:
                        generator = DOCXReportGenerator(report_data)
                        file_bytes = generator.generate_report(report_type)
                        file_ext = "docx"
                        mime_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

                    elif format_type == ReportFormat.PPTX:
                        generator = PPTXReportGenerator(report_data)
                        file_bytes = generator.generate_report(report_type)
                        file_ext = "pptx"
                        mime_type = "application/vnd.openxmlformats-officedocument.presentationml.presentation"

                    elif format_type == ReportFormat.XLSX:
                        exporter = ExcelExporter(report_data)
                        file_bytes = exporter.generate_export()
                        file_ext = "xlsx"
                        mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

                    elif format_type == ReportFormat.HTML:
                        template_manager = TemplateManager()
                        html_content = template_manager.render_html_report(report_data, report_type)
                        file_bytes = html_content.encode('utf-8')
                        file_ext = "html"
                        mime_type = "text/html"

                    # Store generated file
                    filename = f"{report_data.project_info.project_id}_{report_type.value}.{file_ext}"
                    generated_files.append({
                        'name': filename,
                        'bytes': file_bytes,
                        'mime': mime_type,
                        'format': format_name
                    })

                except Exception as e:
                    st.error(f"Error generating {format_name} report: {str(e)}")

            progress_bar.progress(100)
            status_text.text("✅ Reports generated successfully!")

            # Display download buttons
            st.success(f"Successfully generated {len(generated_files)} report(s)")

            st.subheader("Download Reports")

            cols = st.columns(len(generated_files))
            for idx, (col, file_info) in enumerate(zip(cols, generated_files)):
                with col:
                    st.download_button(
                        label=f"📥 {file_info['format']}",
                        data=file_info['bytes'],
                        file_name=file_info['name'],
                        mime=file_info['mime'],
                        use_container_width=True
                    )

            # Show report details
            with st.expander("📊 Report Details"):
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Report Type", selected_report_type)
                    st.metric("Project", report_data.project_info.project_name)

                with col2:
                    st.metric("Formats Generated", len(generated_files))
                    st.metric("Status", report_data.project_info.status)

                with col3:
                    st.metric("Generated", datetime.now().strftime("%Y-%m-%d %H:%M"))
                    st.metric("Revision", report_data.project_info.revision)

with tab2:
    st.header("Report Preview")

    st.info("🚧 Report preview feature coming soon!")

    st.markdown("""
    The preview feature will allow you to:
    - View report structure and layout
    - Check data accuracy
    - Preview charts and tables
    - Validate formatting before generation
    """)

with tab3:
    st.header("Report History")

    st.info("🚧 Report history feature coming soon!")

    st.markdown("""
    Track previously generated reports:
    - View generation history
    - Re-download past reports
    - Compare report versions
    - Track revisions
    """)

# Footer
st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("System Capacity", "5.0 MWp")

with col2:
    st.metric("Annual Generation", "8.2 GWh")

with col3:
    st.metric("Project IRR", "12.5%")

# Help section
with st.expander("ℹ️ Help & Documentation"):
    st.markdown("""
    ### How to Use

    1. **Select Report Type**: Choose the type of report you want to generate
    2. **Select Formats**: Pick one or more export formats (PDF, DOCX, PPTX, XLSX, HTML)
    3. **Configure Branding**: Customize company name, colors, and watermark
    4. **Generate**: Click the generate button to create reports
    5. **Download**: Download the generated reports using the download buttons

    ### Report Types Explained

    - **Executive Summary**: 2-3 page overview with key metrics and highlights
    - **Technical Feasibility**: Detailed technical analysis including site data, solar resource, system design
    - **Financial Bankability**: Comprehensive financial analysis with 25-year projections
    - **Risk Assessment**: Risk matrix, scoring, and mitigation strategies
    - **Investor Presentation**: Professional PowerPoint for investor meetings
    - **Detailed Project Report**: Complete report with all sections combined

    ### Export Formats

    - **PDF**: Professional, print-ready format with consistent formatting
    - **DOCX**: Editable Microsoft Word document
    - **PPTX**: PowerPoint presentation for investor pitches
    - **XLSX**: Excel workbook with detailed financial model
    - **HTML**: Web-viewable format

    ### Tips

    - Use **PDF** for final, non-editable reports
    - Use **DOCX** when you need to make edits
    - Use **PPTX** for investor presentations
    - Use **XLSX** for detailed financial analysis
    - Enable watermark for draft versions
    """)
