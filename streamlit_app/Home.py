"""
Home Page - Solar PPA Financial Platform
Main landing page with project overview and quick start guide
"""
import streamlit as st
from datetime import datetime
import sys
from pathlib import Path

# Add the streamlit_app directory to path
app_dir = Path(__file__).parent
sys.path.insert(0, str(app_dir))

from utils.styling import load_css, display_header, display_alert
from utils.session_state import initialize_session_state, get_completion_percentage, get_session_summary
from components.sidebar import render_sidebar
from components.footer import render_footer
from components.file_handlers import render_file_operations

# Page configuration
st.set_page_config(
    page_title="Solar PPA Financial Platform",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
initialize_session_state()

# Load custom CSS
load_css()

# Render sidebar
render_sidebar()

# Main content
display_header(
    "Solar PPA Financial Platform",
    "Professional Financial Analysis for Solar Power Purchase Agreements"
)

# Welcome message
st.markdown("""
Welcome to the **Solar PPA Financial Platform** - a comprehensive tool for analyzing and modeling
solar Power Purchase Agreement (PPA) projects. This platform guides you through all critical aspects
of solar PPA development, from initial site assessment to final dashboard presentation.
""")

# Project setup section
st.markdown("---")
st.markdown("## 🚀 Project Setup")

col1, col2 = st.columns([2, 1])

with col1:
    # Project name input
    project_name = st.text_input(
        "Project Name",
        value=st.session_state.get('project_name', ''),
        placeholder="Enter your project name...",
        help="Give your solar PPA project a descriptive name"
    )

    if project_name and project_name != st.session_state.get('project_name', ''):
        st.session_state.project_name = project_name
        st.session_state.last_modified = datetime.now().isoformat()
        st.success("✅ Project name updated!")

with col2:
    # Project summary stats
    summary = get_session_summary()

    st.metric(
        label="Project Progress",
        value=f"{summary['completion']:.0f}%",
        delta=f"{summary['modules_complete']}/8 modules"
    )

# Quick stats
st.markdown("---")
st.markdown("## 📊 Project Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "System Capacity",
        f"{st.session_state.energy_model.get('system_capacity_kw', 0):,.0f} kW",
        help="Total solar system capacity"
    )

with col2:
    st.metric(
        "Annual Generation",
        f"{st.session_state.energy_model.get('annual_generation_kwh', 0):,.0f} kWh",
        help="Expected annual energy production"
    )

with col3:
    npv = st.session_state.financial_model.get('npv', 0)
    st.metric(
        "Net Present Value",
        f"${npv:,.0f}",
        delta="Positive" if npv > 0 else "Negative",
        delta_color="normal" if npv > 0 else "inverse",
        help="Project NPV"
    )

with col4:
    irr = st.session_state.financial_model.get('irr', 0)
    st.metric(
        "Internal Rate of Return",
        f"{irr:.2f}%",
        help="Project IRR"
    )

# Module overview
st.markdown("---")
st.markdown("## 🎯 Analysis Modules")

st.markdown("""
The platform consists of 8 integrated modules that guide you through the complete PPA analysis process.
Click on any module below to get started or continue your work.
""")

# Module cards in a grid
col1, col2 = st.columns(2)

modules = [
    {
        "number": 1,
        "title": "Site Assessment",
        "icon": "🗺️",
        "description": "Evaluate site location, solar potential, and technical feasibility",
        "page": "pages/1_Site_Assessment.py"
    },
    {
        "number": 2,
        "title": "Energy Modeling",
        "icon": "⚡",
        "description": "Model energy production, system performance, and degradation",
        "page": "pages/2_Energy_Modeling.py"
    },
    {
        "number": 3,
        "title": "Cost Estimation",
        "icon": "💰",
        "description": "Calculate CAPEX, OPEX, and lifecycle costs",
        "page": "pages/3_Cost_Estimation.py"
    },
    {
        "number": 4,
        "title": "Financial Modeling",
        "icon": "📈",
        "description": "Analyze NPV, IRR, payback period, and LCOE",
        "page": "pages/4_Financial_Modeling.py"
    },
    {
        "number": 5,
        "title": "Risk Analysis",
        "icon": "⚠️",
        "description": "Identify risks and perform sensitivity analysis",
        "page": "pages/5_Risk_Analysis.py"
    },
    {
        "number": 6,
        "title": "Contract Terms",
        "icon": "📜",
        "description": "Define PPA structure, terms, and conditions",
        "page": "pages/6_Contract_Terms.py"
    },
    {
        "number": 7,
        "title": "Reporting",
        "icon": "📄",
        "description": "Generate comprehensive reports and documentation",
        "page": "pages/7_Reporting.py"
    },
    {
        "number": 8,
        "title": "Dashboard",
        "icon": "📊",
        "description": "Interactive dashboard with key metrics and visualizations",
        "page": "pages/8_Dashboard.py"
    }
]

for i, module in enumerate(modules):
    col = col1 if i % 2 == 0 else col2

    with col:
        with st.container():
            # Module card
            status = st.session_state.module_status.get(module["number"], "pending")
            status_emoji = "✅" if status == "complete" else "🔄" if status == "in_progress" else "⏳"

            st.markdown(f"""
            <div class="module-card">
                <h3>{module['icon']} {status_emoji} Module {module['number']}: {module['title']}</h3>
                <p>{module['description']}</p>
            </div>
            """, unsafe_allow_html=True)

            # Navigation button
            if st.button(f"Open {module['title']}", key=f"btn_module_{module['number']}", use_container_width=True):
                st.switch_page(module['page'])

# File operations
st.markdown("---")
st.markdown("## 💾 Project Management")

with st.expander("📁 Save, Load, or Export Project Data", expanded=False):
    render_file_operations()

# Getting started guide
st.markdown("---")
st.markdown("## 📚 Getting Started")

with st.expander("ℹ️ How to Use This Platform"):
    st.markdown("""
    ### Step-by-Step Guide

    **1. Set Up Your Project**
    - Enter a descriptive project name above
    - This helps organize your work and exported files

    **2. Complete the Modules in Sequence**
    - Start with Module 1 (Site Assessment) to gather basic project information
    - Progress through each module sequentially for best results
    - You can skip modules if you have existing data

    **3. Input Your Data**
    - Each module has input forms for relevant parameters
    - Validation ensures data quality
    - Tooltips provide guidance on expected values

    **4. Review Results**
    - Each module displays calculated results and visualizations
    - Charts and tables update in real-time
    - Export data at any point

    **5. Generate Reports**
    - Module 7 (Reporting) creates comprehensive documentation
    - Export to PDF, Excel, or JSON formats
    - Share reports with stakeholders

    **6. Monitor via Dashboard**
    - Module 8 (Dashboard) provides an executive overview
    - Track key metrics and project health
    - Visualize financial performance

    ### Tips for Best Results

    - **Save Regularly**: Use the Save button in the sidebar to preserve your work
    - **Data Validation**: Pay attention to warning messages about unrealistic values
    - **Incremental Approach**: Complete one module at a time rather than rushing through
    - **Sensitivity Analysis**: Use Module 5 to understand project risks and sensitivities
    - **Documentation**: Keep notes and assumptions in the reporting module

    ### Data Flow

    The modules are designed to flow logically:

    ```
    Site Assessment → Energy Modeling → Cost Estimation →
    Financial Modeling → Risk Analysis → Contract Terms →
    Reporting → Dashboard
    ```

    Each module uses data from previous modules, creating a comprehensive analysis.

    ### Support

    - **Documentation**: Check module help text and tooltips
    - **Issues**: Report bugs on [GitHub](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues)
    - **Questions**: Refer to the inline help in each module
    """)

with st.expander("🎯 Best Practices for PPA Analysis"):
    st.markdown("""
    ### Financial Modeling Best Practices

    1. **Conservative Assumptions**: Use conservative estimates for revenue and aggressive estimates for costs
    2. **Market Rates**: Research current PPA rates in your region (typically $0.05-$0.15/kWh)
    3. **Discount Rate**: Use a discount rate appropriate for your risk profile (8-12% typical)
    4. **Degradation**: Account for panel degradation (0.5-0.8% annually)
    5. **Escalation**: Consider realistic escalation rates (2-3% typical)

    ### Data Quality

    - Verify solar irradiance data from reputable sources (NREL, Solargis)
    - Use actual utility rates and tariff structures
    - Obtain multiple quotes for equipment and installation costs
    - Review local incentives and tax credits

    ### Risk Management

    - Identify all major risks early in the process
    - Perform sensitivity analysis on key variables
    - Consider worst-case scenarios
    - Plan mitigation strategies

    ### Stakeholder Communication

    - Generate clear, professional reports
    - Use visualizations to communicate complex data
    - Provide executive summaries for decision-makers
    - Document all assumptions and sources
    """)

# Footer
render_footer()

# Handle dialogs
if st.session_state.get('show_save_dialog'):
    st.session_state.show_save_dialog = False
    st.rerun()

if st.session_state.get('show_load_dialog'):
    st.session_state.show_load_dialog = False
    st.rerun()
