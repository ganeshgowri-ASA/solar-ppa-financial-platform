"""
Financial Modeling Dashboard for Solar PPA Projects

Comprehensive financial modeling interface with CAPEX/OPEX, revenue projections,
debt structuring, tax calculations, and bankability metrics.
"""

import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from modules.financial_modeling import (
    CAPEXCalculator, CAPEXComponents,
    OPEXCalculator, OPEXComponents,
    PPACalculator, PPAParameters,
    DebtEquityModel, DebtParameters,
    TaxCalculator, TaxParameters,
    CashFlowEngine,
    LCOECalculator,
    MetricsCalculator,
    SensitivityAnalysis,
    ScenarioAnalysis,
)

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


st.set_page_config(page_title="Financial Model", page_icon="💰", layout="wide")

st.title("💰 Solar PPA Financial Model")
st.markdown("**Comprehensive financial modeling engine with bankability metrics**")

# Initialize session state
if 'financial_model_calculated' not in st.session_state:
    st.session_state.financial_model_calculated = False

# Tabs for different sections
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Project Inputs",
    "💵 Financial Model",
    "📈 Metrics & Returns",
    "🔄 Sensitivity Analysis",
    "📋 Scenario Analysis"
])

with tab1:
    st.header("Project Inputs")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Project Details")
        capacity_mw = st.number_input(
            "Project Capacity (MW)",
            min_value=1.0,
            max_value=1000.0,
            value=10.0,
            step=1.0
        )
        project_lifetime = st.number_input(
            "Project Lifetime (years)",
            min_value=10,
            max_value=30,
            value=25
        )

        st.subheader("CAPEX Components (INR)")
        pv_modules = st.number_input("PV Modules (INR/Wp)", value=12.0, step=0.5)
        inverters = st.number_input("Inverters (INR/Wp)", value=1.5, step=0.1)
        mounting = st.number_input("Mounting Structures (INR/Wp)", value=2.5, step=0.1)
        cables = st.number_input("Cables & Connectors (INR/Wp)", value=1.0, step=0.1)
        civil = st.number_input("Civil & Foundation (INR/Wp)", value=2.0, step=0.1)
        land_cost_acre = st.number_input("Land Cost (INR/acre)", value=500000.0, step=10000.0)
        epc_margin = st.number_input("EPC Margin (%)", value=8.0, step=0.5)
        contingency = st.number_input("Contingency (%)", value=5.0, step=0.5)

        st.subheader("OPEX Parameters")
        om_cost = st.number_input("O&M Cost (INR/kW/year)", value=150.0, step=10.0)
        insurance_pct = st.number_input("Insurance (% of CAPEX)", value=0.5, step=0.1)
        om_escalation = st.number_input("O&M Escalation (% p.a.)", value=3.0, step=0.5)

    with col2:
        st.subheader("Revenue Parameters")
        annual_generation = st.number_input(
            "Annual Generation (kWh)",
            value=15_000_000.0,
            step=100_000.0,
            format="%.0f"
        )
        ppa_tariff = st.number_input("PPA Tariff (INR/kWh)", value=4.5, step=0.1)
        tariff_escalation = st.number_input("Tariff Escalation (% p.a.)", value=3.0, step=0.5)
        degradation = st.number_input("Degradation Rate (% p.a.)", value=0.5, step=0.1)

        include_recs = st.checkbox("Include RECs")
        if include_recs:
            rec_price = st.number_input("REC Price (INR/kWh)", value=1.0, step=0.1)

        st.subheader("Debt Parameters")
        debt_percent = st.number_input("Debt (%)", value=70.0, step=5.0)
        interest_rate = st.number_input("Interest Rate (% p.a.)", value=9.75, step=0.25)
        loan_tenor = st.number_input("Loan Tenor (years)", value=7.0, step=0.5)
        moratorium = st.number_input("Moratorium Period (years)", value=0.5, step=0.25)

        st.subheader("Tax Parameters")
        tax_rate = st.number_input("Corporate Tax Rate (%)", value=25.17, step=0.5)
        depreciation_y1 = st.number_input("Depreciation Year 1 (%)", value=40.0, step=5.0)
        depreciation_y2 = st.number_input("Depreciation Year 2+ (%)", value=20.0, step=5.0)

    # Calculate button
    if st.button("🚀 Run Financial Model", type="primary", use_container_width=True):
        with st.spinner("Calculating financial model..."):
            # Create components
            capex_comp = CAPEXComponents(
                pv_modules_inr_per_wp=pv_modules,
                inverters_inr_per_wp=inverters,
                mounting_structures_inr_per_wp=mounting,
                cables_connectors_inr_per_wp=cables,
                civil_foundation_inr_per_wp=civil,
                land_cost_inr_per_acre=land_cost_acre,
                epc_margin_percent=epc_margin,
                contingency_percent=contingency,
            )

            opex_comp = OPEXComponents(
                om_cost_inr_per_kw_year=om_cost,
                insurance_percent_capex=insurance_pct,
                om_escalation_percent=om_escalation,
            )

            ppa_params = PPAParameters(
                annual_generation_kwh=annual_generation,
                capacity_mw=capacity_mw,
                ppa_tariff_inr_per_kwh=ppa_tariff,
                tariff_escalation_percent=tariff_escalation,
                degradation_rate_percent=degradation,
                include_recs=include_recs,
                rec_price_inr_per_kwh=rec_price if include_recs else 0,
            )

            debt_params = DebtParameters(
                debt_percent=debt_percent,
                equity_percent=100-debt_percent,
                interest_rate_percent=interest_rate,
                loan_tenor_years=loan_tenor,
                moratorium_period_years=moratorium,
            )

            tax_params = TaxParameters(
                base_tax_rate_percent=tax_rate,
                depreciation_year_1_percent=depreciation_y1,
                depreciation_year_2_onwards_percent=depreciation_y2,
            )

            # Create engine
            engine = CashFlowEngine(
                capacity_mw=capacity_mw,
                project_lifetime_years=project_lifetime,
                capex_components=capex_comp,
                opex_components=opex_comp,
                ppa_parameters=ppa_params,
                debt_parameters=debt_params,
                tax_parameters=tax_params,
            )

            # Calculate
            schedules = engine.calculate_all_schedules()
            cashflow = engine.generate_cashflow_statement()

            # Calculate metrics
            metrics_calc = MetricsCalculator()
            metrics = metrics_calc.calculate_comprehensive_metrics(
                cashflow,
                engine.capex_calc._capex_breakdown['total_capex'],
                engine.debt_model._equity_amount,
                discount_rate=0.12
            )

            # Calculate LCOE
            lcoe_calc = LCOECalculator(discount_rate=0.12)
            lcoe_result = lcoe_calc.calculate_lcoe_from_cashflow(
                cashflow, schedules['revenue']
            )

            # Store in session state
            st.session_state.engine = engine
            st.session_state.cashflow = cashflow
            st.session_state.schedules = schedules
            st.session_state.metrics = metrics
            st.session_state.lcoe_result = lcoe_result
            st.session_state.financial_model_calculated = True

            st.success("✅ Financial model calculated successfully!")
            st.rerun()

with tab2:
    st.header("Financial Model Results")

    if not st.session_state.financial_model_calculated:
        st.info("👈 Please configure inputs and run the financial model in the 'Project Inputs' tab")
    else:
        engine = st.session_state.engine
        cashflow = st.session_state.cashflow
        schedules = st.session_state.schedules

        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total CAPEX",
                f"₹{schedules['capex']['total_capex']/10_000_000:.2f} Cr"
            )
        with col2:
            st.metric(
                "Equity Investment",
                f"₹{engine.debt_model._equity_amount/10_000_000:.2f} Cr"
            )
        with col3:
            st.metric(
                "Debt Amount",
                f"₹{engine.debt_model._debt_amount/10_000_000:.2f} Cr"
            )
        with col4:
            st.metric(
                "Year 1 Revenue",
                f"₹{schedules['revenue'].iloc[0]['total_revenue']/10_000_000:.2f} Cr"
            )

        # Cash Flow Chart
        st.subheader("Cash Flow Projection")
        operating_cf = cashflow[cashflow['year'] > 0]

        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Revenue, OPEX & EBITDA', 'Cash Flows'),
            vertical_spacing=0.12
        )

        # Revenue chart
        fig.add_trace(
            go.Scatter(x=operating_cf['year'], y=operating_cf['revenue']/10_000_000,
                      name='Revenue', mode='lines+markers'),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(x=operating_cf['year'], y=operating_cf['opex']/10_000_000,
                      name='OPEX', mode='lines+markers'),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(x=operating_cf['year'], y=operating_cf['ebitda']/10_000_000,
                      name='EBITDA', mode='lines+markers'),
            row=1, col=1
        )

        # Cash flow chart
        fig.add_trace(
            go.Scatter(x=operating_cf['year'], y=operating_cf['operating_cash_flow']/10_000_000,
                      name='Operating CF', mode='lines+markers'),
            row=2, col=1
        )
        fig.add_trace(
            go.Scatter(x=operating_cf['year'], y=operating_cf['fcfe']/10_000_000,
                      name='FCFE', mode='lines+markers'),
            row=2, col=1
        )
        fig.add_trace(
            go.Scatter(x=operating_cf['year'], y=operating_cf['cumulative_fcfe']/10_000_000,
                      name='Cumulative FCFE', mode='lines+markers'),
            row=2, col=1
        )

        fig.update_yaxes(title_text="INR Crore", row=1, col=1)
        fig.update_yaxes(title_text="INR Crore", row=2, col=1)
        fig.update_xaxes(title_text="Year", row=2, col=1)
        fig.update_layout(height=700, showlegend=True)

        st.plotly_chart(fig, use_container_width=True)

        # Data tables
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("CAPEX Breakdown")
            capex_df = engine.capex_calc.get_breakdown_dataframe()
            st.dataframe(capex_df, hide_index=True, use_container_width=True)

        with col2:
            st.subheader("First 5 Years Cash Flow")
            display_cols = ['year', 'revenue', 'opex', 'ebitda', 'pat', 'fcfe']
            st.dataframe(
                cashflow[display_cols].head(6).style.format({
                    'revenue': '₹{:,.0f}',
                    'opex': '₹{:,.0f}',
                    'ebitda': '₹{:,.0f}',
                    'pat': '₹{:,.0f}',
                    'fcfe': '₹{:,.0f}',
                }),
                hide_index=True,
                use_container_width=True
            )

with tab3:
    st.header("Financial Metrics & Returns")

    if not st.session_state.financial_model_calculated:
        st.info("👈 Please run the financial model first")
    else:
        metrics = st.session_state.metrics
        lcoe_result = st.session_state.lcoe_result

        # Key metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Project IRR", f"{metrics['project_irr_percent']:.2f}%")
            st.metric("Equity IRR", f"{metrics['equity_irr_percent']:.2f}%")
        with col2:
            st.metric("Project NPV", f"₹{metrics['project_npv']/10_000_000:.2f} Cr")
            st.metric("Equity NPV", f"₹{metrics['equity_npv']/10_000_000:.2f} Cr")
        with col3:
            st.metric("Payback Period", f"{metrics['equity_payback_years']:.2f} years")
            st.metric("ROE", f"{metrics['roe_percent']:.2f}%")
        with col4:
            st.metric("LCOE", f"₹{lcoe_result['lcoe_inr_per_kwh']:.2f}/kWh")
            st.metric("ROA", f"{metrics['roa_percent']:.2f}%")

        # Bankability check
        st.subheader("Bankability Assessment")
        metrics_calc = MetricsCalculator()
        bankability = metrics_calc.check_bankability(metrics)

        cols = st.columns(5)
        for idx, (criterion, passed) in enumerate(bankability.items()):
            with cols[idx % 5]:
                status = "✅" if passed else "❌"
                st.metric(criterion.replace('_', ' ').title(), status)

        # Detailed metrics table
        st.subheader("Detailed Metrics")
        metrics_table = metrics_calc.create_metrics_summary_table(metrics)
        st.dataframe(metrics_table, hide_index=True, use_container_width=True)

with tab4:
    st.header("Sensitivity Analysis")

    if not st.session_state.financial_model_calculated:
        st.info("👈 Please run the financial model first")
    else:
        st.write("**Analyze impact of key variables on project returns**")

        # TODO: Implement sensitivity analysis UI
        st.info("🚧 Sensitivity analysis visualization coming soon")

with tab5:
    st.header("Scenario Analysis")

    if not st.session_state.financial_model_calculated:
        st.info("👈 Please run the financial model first")
    else:
        st.write("**Compare different scenarios (P10/P50/P90, Base/Conservative/Optimistic)**")

        # TODO: Implement scenario analysis UI
        st.info("🚧 Scenario analysis comparison coming soon")

# Export options
if st.session_state.financial_model_calculated:
    st.sidebar.header("📥 Export Options")

    if st.sidebar.button("Export to Excel"):
        engine = st.session_state.engine
        filepath = "/tmp/financial_model.xlsx"
        engine.export_to_excel(filepath)

        with open(filepath, 'rb') as f:
            st.sidebar.download_button(
                label="Download Excel File",
                data=f,
                file_name="solar_ppa_financial_model.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
