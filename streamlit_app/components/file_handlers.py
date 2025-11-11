"""
File upload/download handlers for the Solar PPA Financial Platform
"""
import streamlit as st
import json
import pandas as pd
from datetime import datetime
from typing import Optional
from utils.session_state import save_project_data, load_project_data
from utils.data_export import (
    export_to_json,
    export_to_csv,
    export_to_excel,
    create_executive_summary,
    prepare_full_export
)


def handle_project_save():
    """Handle saving project data to JSON file"""

    st.subheader("💾 Save Project")

    project_name = st.session_state.get('project_name', 'untitled_project')

    if not project_name or project_name == '':
        st.warning("Please set a project name in the Home page before saving.")
        return

    # Generate filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    default_filename = f"{project_name.replace(' ', '_')}_{timestamp}.json"

    filename = st.text_input("Filename:", value=default_filename)

    if st.button("💾 Save Project Data", type="primary"):
        try:
            # Prepare data for export
            data = {
                'project_name': st.session_state.project_name,
                'project_created': st.session_state.get('project_created', ''),
                'last_modified': datetime.now().isoformat(),
                'module_status': st.session_state.module_status,
                'site_data': st.session_state.site_data,
                'energy_model': st.session_state.energy_model,
                'cost_data': st.session_state.cost_data,
                'financial_model': st.session_state.financial_model,
                'risk_analysis': st.session_state.risk_analysis,
                'contract_terms': st.session_state.contract_terms,
                'reports': st.session_state.reports,
                'dashboard_config': st.session_state.dashboard_config
            }

            # Convert to JSON
            json_data = export_to_json(data, filename)

            # Provide download button
            st.download_button(
                label="📥 Download Project File",
                data=json_data,
                file_name=filename,
                mime="application/json",
                help="Download your project data as a JSON file"
            )

            st.success("✅ Project data ready for download!")

        except Exception as e:
            st.error(f"❌ Error preparing project data: {str(e)}")


def handle_project_load():
    """Handle loading project data from JSON file"""

    st.subheader("📂 Load Project")

    uploaded_file = st.file_uploader(
        "Choose a project file",
        type=['json'],
        help="Upload a previously saved project JSON file"
    )

    if uploaded_file is not None:
        try:
            # Read and parse JSON
            data = json.load(uploaded_file)

            # Show preview of project info
            st.info(f"""
            **Project:** {data.get('project_name', 'Unknown')}
            **Created:** {data.get('project_created', 'Unknown')}
            **Last Modified:** {data.get('last_modified', 'Unknown')}
            """)

            if st.button("✅ Load This Project", type="primary"):
                # Update session state with loaded data
                st.session_state.project_name = data.get('project_name', '')
                st.session_state.project_created = data.get('project_created', '')
                st.session_state.last_modified = data.get('last_modified', '')
                st.session_state.module_status = data.get('module_status', {})
                st.session_state.site_data = data.get('site_data', {})
                st.session_state.energy_model = data.get('energy_model', {})
                st.session_state.cost_data = data.get('cost_data', {})
                st.session_state.financial_model = data.get('financial_model', {})
                st.session_state.risk_analysis = data.get('risk_analysis', {})
                st.session_state.contract_terms = data.get('contract_terms', {})
                st.session_state.reports = data.get('reports', {})
                st.session_state.dashboard_config = data.get('dashboard_config', {})

                st.success("✅ Project loaded successfully!")
                st.balloons()
                st.rerun()

        except json.JSONDecodeError:
            st.error("❌ Invalid JSON file. Please upload a valid project file.")
        except Exception as e:
            st.error(f"❌ Error loading project: {str(e)}")


def export_financial_summary():
    """Export financial summary as CSV"""

    st.subheader("📊 Export Financial Summary")

    if st.button("📥 Download Financial Summary (CSV)"):
        try:
            from utils.data_export import create_financial_summary_df

            df = create_financial_summary_df(st.session_state.financial_model)
            csv_data = export_to_csv(df)

            filename = f"financial_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=filename,
                mime="text/csv"
            )

            st.success("✅ Financial summary ready for download!")

        except Exception as e:
            st.error(f"❌ Error exporting financial summary: {str(e)}")


def export_full_report():
    """Export complete project report as Excel"""

    st.subheader("📑 Export Full Report")

    if st.button("📥 Download Full Report (Excel)", type="primary"):
        try:
            # Prepare all data sheets
            data_frames = prepare_full_export(st.session_state)

            # Create Excel file
            excel_data = export_to_excel(data_frames)

            filename = f"solar_ppa_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

            st.download_button(
                label="📥 Download Excel Report",
                data=excel_data,
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

            st.success("✅ Full report ready for download!")

        except Exception as e:
            st.error(f"❌ Error exporting full report: {str(e)}")


def export_executive_summary():
    """Export executive summary as text/markdown"""

    st.subheader("📄 Export Executive Summary")

    if st.button("📥 Download Executive Summary"):
        try:
            summary_text = create_executive_summary(st.session_state)

            filename = f"executive_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

            st.download_button(
                label="📥 Download Markdown",
                data=summary_text,
                file_name=filename,
                mime="text/markdown"
            )

            # Also show preview
            with st.expander("📄 Preview"):
                st.markdown(summary_text)

            st.success("✅ Executive summary ready for download!")

        except Exception as e:
            st.error(f"❌ Error exporting executive summary: {str(e)}")


def handle_csv_import(file_type: str = "general") -> Optional[pd.DataFrame]:
    """Handle CSV file import

    Args:
        file_type: Type of CSV file being imported

    Returns:
        DataFrame if successful, None otherwise
    """

    uploaded_file = st.file_uploader(
        f"Upload {file_type} data (CSV)",
        type=['csv'],
        help=f"Upload a CSV file containing {file_type} data"
    )

    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)

            st.success(f"✅ File loaded successfully! {len(df)} rows found.")

            # Show preview
            with st.expander("📊 Preview Data"):
                st.dataframe(df.head())

            return df

        except Exception as e:
            st.error(f"❌ Error reading CSV file: {str(e)}")
            return None

    return None


def handle_excel_import(file_type: str = "general") -> Optional[Dict[str, pd.DataFrame]]:
    """Handle Excel file import with multiple sheets

    Args:
        file_type: Type of Excel file being imported

    Returns:
        Dictionary of DataFrames if successful, None otherwise
    """

    uploaded_file = st.file_uploader(
        f"Upload {file_type} data (Excel)",
        type=['xlsx', 'xls'],
        help=f"Upload an Excel file containing {file_type} data"
    )

    if uploaded_file is not None:
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(uploaded_file)
            sheet_names = excel_file.sheet_names

            st.success(f"✅ File loaded successfully! {len(sheet_names)} sheets found.")

            # Let user select sheet
            selected_sheet = st.selectbox("Select sheet to import:", sheet_names)

            df = pd.read_excel(uploaded_file, sheet_name=selected_sheet)

            # Show preview
            with st.expander("📊 Preview Data"):
                st.dataframe(df.head())

            return {selected_sheet: df}

        except Exception as e:
            st.error(f"❌ Error reading Excel file: {str(e)}")
            return None

    return None


def render_file_operations():
    """Render file operation UI with tabs"""

    tab1, tab2, tab3 = st.tabs(["💾 Save", "📂 Load", "📥 Export"])

    with tab1:
        handle_project_save()

    with tab2:
        handle_project_load()

    with tab3:
        st.markdown("### Export Options")

        col1, col2 = st.columns(2)

        with col1:
            export_executive_summary()

        with col2:
            export_financial_summary()

        st.markdown("---")

        export_full_report()
