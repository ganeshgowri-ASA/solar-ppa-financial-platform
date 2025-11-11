"""
Module 7: Reporting
Generate comprehensive reports and documentation
"""
import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

from utils.styling import load_css, display_header
from utils.session_state import initialize_session_state, update_module_status, get_session_summary
from components.sidebar import render_sidebar
from components.footer import render_compact_footer
from components.file_handlers import export_executive_summary, export_financial_summary, export_full_report
from utils.data_export import create_executive_summary

st.set_page_config(page_title="Reporting - Solar PPA Platform", page_icon="📄", layout="wide")

initialize_session_state()
load_css()
render_sidebar()

display_header("Module 7: Reporting", "Generate comprehensive reports and documentation")

with st.expander("ℹ️ Module Instructions", expanded=False):
    st.markdown("""
    ### Objective
    Generate professional reports summarizing the project analysis.

    ### Available Reports
    - **Executive Summary**: High-level overview for decision-makers
    - **Technical Report**: Detailed site and energy analysis
    - **Financial Report**: Complete financial modeling results
    - **Full Export**: All data in Excel format

    ### Report Formats
    - Markdown (.md)
    - PDF (via print/export)
    - Excel (.xlsx)
    - JSON (raw data)
    """)

if st.session_state.module_status.get(7) == "pending":
    update_module_status(7, "in_progress")

# Project summary
st.markdown("---")
st.markdown("### 📊 Project Overview")

summary = get_session_summary()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Project", summary['project_name'])
    st.metric("Created", summary['created'][:10] if len(summary['created']) > 10 else summary['created'])

with col2:
    st.metric("Modules Complete", f"{summary['modules_complete']}/{summary['total_modules']}")
    st.metric("Completion", f"{summary['completion']:.0f}%")

with col3:
    system_capacity = st.session_state.energy_model.get('system_capacity_kw', 0)
    st.metric("System Capacity", f"{system_capacity:,.0f} kW")

    npv = st.session_state.financial_model.get('npv', 0)
    st.metric("NPV", f"${npv:,.0f}")

with col4:
    irr = st.session_state.financial_model.get('irr', 0)
    st.metric("IRR", f"{irr:.2f}%")

    lcoe = st.session_state.financial_model.get('lcoe', 0)
    st.metric("LCOE", f"${lcoe:.4f}/kWh")

# Report Generation
st.markdown("---")
st.markdown("### 📄 Generate Reports")

tab1, tab2, tab3, tab4 = st.tabs(["📋 Executive Summary", "🔧 Technical Report",
                                  "💰 Financial Report", "📦 Full Export"])

with tab1:
    st.markdown("#### Executive Summary")

    st.info("High-level overview suitable for executives and decision-makers")

    # Generate and display executive summary
    exec_summary = create_executive_summary(st.session_state)

    with st.expander("📄 Preview Executive Summary", expanded=True):
        st.markdown(exec_summary)

    # Download button
    if st.button("📥 Download Executive Summary (.md)", key="download_exec"):
        filename = f"executive_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

        st.download_button(
            label="📥 Download Markdown File",
            data=exec_summary,
            file_name=filename,
            mime="text/markdown",
            use_container_width=True
        )

with tab2:
    st.markdown("#### Technical Report")

    st.info("Detailed technical analysis including site assessment and energy modeling")

    # Generate technical report
    technical_report = f"""
# Technical Report
## {st.session_state.get('project_name', 'Solar PPA Project')}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 1. Site Assessment

### Location
- **Site Name:** {st.session_state.site_data.get('location', 'N/A')}
- **Coordinates:** {st.session_state.site_data.get('coordinates', {}).get('lat', 0):.6f}, {st.session_state.site_data.get('coordinates', {}).get('lon', 0):.6f}
- **Available Area:** {st.session_state.site_data.get('area_sqm', 0):,.2f} m²

### Installation Specifications
- **Type:** {st.session_state.site_data.get('roof_type', 'N/A')}
- **Orientation:** {st.session_state.site_data.get('orientation', 'N/A')}
- **Tilt Angle:** {st.session_state.site_data.get('tilt_angle', 0):.1f}°

### Solar Resource
- **Annual Irradiance:** {st.session_state.site_data.get('solar_irradiance', 0):,.0f} kWh/m²/year
- **Annual Sunshine Hours:** {st.session_state.site_data.get('annual_sunshine_hours', 0):,.0f} hours

---

## 2. Energy Modeling

### System Specifications
- **System Capacity:** {st.session_state.energy_model.get('system_capacity_kw', 0):,.2f} kW DC
- **Panel Efficiency:** {st.session_state.energy_model.get('panel_efficiency', 0):.2f}%
- **Performance Ratio:** {st.session_state.energy_model.get('performance_ratio', 0):.2f}%
- **Inverter Efficiency:** {st.session_state.energy_model.get('inverter_efficiency', 0):.2f}%

### Energy Production
- **Year 1 Generation:** {st.session_state.energy_model.get('annual_generation_kwh', 0):,.0f} kWh
- **Lifetime Generation:** {st.session_state.energy_model.get('lifetime_generation', 0):,.0f} kWh
- **Annual Degradation:** {st.session_state.energy_model.get('degradation_rate', 0):.3f}%

---

## 3. Performance Metrics

- **Capacity Factor:** {(st.session_state.energy_model.get('annual_generation_kwh', 0) / (st.session_state.energy_model.get('system_capacity_kw', 1) * 8760) * 100):.1f}%
- **Specific Yield:** {(st.session_state.energy_model.get('annual_generation_kwh', 0) / st.session_state.energy_model.get('system_capacity_kw', 1)):.0f} kWh/kW

---

## Conclusions

This technical analysis provides a comprehensive assessment of the solar PPA project's technical feasibility
and expected performance characteristics.

"""

    with st.expander("📄 Preview Technical Report", expanded=True):
        st.markdown(technical_report)

    # Download button
    if st.button("📥 Download Technical Report (.md)", key="download_tech"):
        filename = f"technical_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

        st.download_button(
            label="📥 Download Markdown File",
            data=technical_report,
            file_name=filename,
            mime="text/markdown",
            use_container_width=True
        )

with tab3:
    st.markdown("#### Financial Report")

    st.info("Complete financial analysis including costs, revenues, and key metrics")

    # Generate financial report
    financial_report = f"""
# Financial Report
## {st.session_state.get('project_name', 'Solar PPA Project')}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 1. Cost Summary

### Capital Expenditure (CAPEX)
- **Total CAPEX:** ${st.session_state.cost_data.get('capex', {}).get('total', 0):,.2f}
- **Cost per Watt:** ${st.session_state.cost_data.get('capex', {}).get('total', 0) / (st.session_state.energy_model.get('system_capacity_kw', 1) * 1000):.2f}/W
- **Cost per kW:** ${st.session_state.cost_data.get('capex', {}).get('total', 0) / st.session_state.energy_model.get('system_capacity_kw', 1):,.0f}/kW

#### CAPEX Breakdown:
- Solar Panels: ${st.session_state.cost_data.get('capex', {}).get('panels', 0):,.2f}
- Inverters: ${st.session_state.cost_data.get('capex', {}).get('inverters', 0):,.2f}
- Mounting: ${st.session_state.cost_data.get('capex', {}).get('mounting', 0):,.2f}
- Electrical/BOS: ${st.session_state.cost_data.get('capex', {}).get('electrical', 0):,.2f}
- Installation: ${st.session_state.cost_data.get('capex', {}).get('installation', 0):,.2f}
- Soft Costs: ${st.session_state.cost_data.get('capex', {}).get('soft_costs', 0):,.2f}

### Operating Expenditure (OPEX)
- **Annual OPEX:** ${st.session_state.cost_data.get('opex', {}).get('total_annual', 0):,.2f}
- **OPEX per kW:** ${st.session_state.cost_data.get('opex', {}).get('total_annual', 0) / st.session_state.energy_model.get('system_capacity_kw', 1):.2f}/kW/year

#### OPEX Breakdown:
- Maintenance: ${st.session_state.cost_data.get('opex', {}).get('maintenance', 0):,.2f}
- Insurance: ${st.session_state.cost_data.get('opex', {}).get('insurance', 0):,.2f}
- Monitoring: ${st.session_state.cost_data.get('opex', {}).get('monitoring', 0):,.2f}
- Repairs: ${st.session_state.cost_data.get('opex', {}).get('repairs', 0):,.2f}

---

## 2. Revenue Model

### PPA Terms
- **PPA Rate (Year 1):** ${st.session_state.financial_model.get('ppa_rate', 0):.4f}/kWh
- **Annual Escalation:** {st.session_state.financial_model.get('escalation_rate', 0):.2f}%
- **Contract Duration:** {st.session_state.financial_model.get('project_lifetime', 25)} years

### Revenue Projections
- **Year 1 Revenue:** ${st.session_state.energy_model.get('annual_generation_kwh', 0) * st.session_state.financial_model.get('ppa_rate', 0):,.2f}
- **Total Lifetime Revenue (nominal):** ${sum(st.session_state.financial_model.get('revenue_projections', [0])):,.2f}

---

## 3. Financial Performance Metrics

### Return Metrics
- **Net Present Value (NPV):** ${st.session_state.financial_model.get('npv', 0):,.2f}
- **Internal Rate of Return (IRR):** {st.session_state.financial_model.get('irr', 0):.2f}%
- **Payback Period:** {st.session_state.financial_model.get('payback_period', 0):.1f} years

### Cost Metrics
- **Levelized Cost of Energy (LCOE):** ${st.session_state.financial_model.get('lcoe', 0):.4f}/kWh

### Assessment
- NPV Status: {'✅ Positive - Project is financially viable' if st.session_state.financial_model.get('npv', 0) > 0 else '❌ Negative - Project needs optimization'}
- IRR Status: {'✅ Above typical hurdle rate (10%)' if st.session_state.financial_model.get('irr', 0) > 10 else '⚠️ Below typical hurdle rate'}
- Payback Status: {'✅ Acceptable payback period' if st.session_state.financial_model.get('payback_period', 0) < 10 else '⚠️ Long payback period'}

---

## 4. Recommendations

Based on the financial analysis:

1. **Project Viability:** {'This project shows strong financial returns and is recommended for proceeding.' if st.session_state.financial_model.get('npv', 0) > 0 and st.session_state.financial_model.get('irr', 0) > 10 else 'This project requires optimization to improve financial returns.'}

2. **Risk Considerations:** Review Module 5 (Risk Analysis) for detailed risk assessment and mitigation strategies.

3. **Next Steps:**
   - Finalize contract terms (Module 6)
   - Obtain stakeholder approvals
   - Proceed with detailed engineering
   - Initiate permitting process

---

## Disclaimer

This financial analysis is based on assumptions and projections. Actual results may vary. Consult with
qualified financial professionals before making investment decisions.

"""

    with st.expander("📄 Preview Financial Report", expanded=True):
        st.markdown(financial_report)

    # Download button
    if st.button("📥 Download Financial Report (.md)", key="download_fin"):
        filename = f"financial_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

        st.download_button(
            label="📥 Download Markdown File",
            data=financial_report,
            file_name=filename,
            mime="text/markdown",
            use_container_width=True
        )

with tab4:
    st.markdown("#### Full Data Export")

    st.info("Export all project data in Excel format with multiple sheets")

    export_full_report()

# Store report generation status
st.markdown("---")

# Save button
col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    if st.button("💾 Mark Reporting Complete", type="primary", use_container_width=True):
        st.session_state.reports['generated_reports'] = [
            'executive_summary',
            'technical_report',
            'financial_report'
        ]

        update_module_status(7, "complete")
        st.success("✅ Reporting module completed!")
        st.balloons()
        st.info("👉 Next: Proceed to Module 8 (Dashboard) for interactive visualizations.")

render_compact_footer()
