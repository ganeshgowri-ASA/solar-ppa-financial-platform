"""Financial Modeling page."""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from modules.financial_modeling import FinancialModel
from modules.financial_modeling.financial_model import FinancialParameters

st.set_page_config(page_title="Financial Model", page_icon="💰", layout="wide")

st.title("💰 Financial Model")
st.markdown("Comprehensive 25-year financial modeling with IRR, NPV, LCOE, DSCR analysis")

# Sidebar inputs
with st.sidebar:
    st.header("Project Parameters")

    capacity_kw = st.number_input("Capacity (kW)", value=1000, min_value=1)
    annual_gen = st.number_input(
        "Annual Generation (kWh)",
        value=1500000,
        min_value=1000
    )

    st.subheader("CAPEX")
    capex_per_kw = st.number_input("CAPEX (₹/kW)", value=48000, min_value=1000)

    st.subheader("OPEX")
    opex_pct = st.number_input("OPEX (% of CAPEX)", value=1.25, min_value=0.1, max_value=5.0)

    st.subheader("Financing")
    debt_pct = st.number_input("Debt (%)", value=70.0, min_value=0.0, max_value=100.0)
    interest_rate = st.number_input("Interest Rate (%)", value=9.75, min_value=0.1)
    debt_tenure = st.number_input("Debt Tenure (years)", value=7, min_value=1, max_value=25)

    st.subheader("Revenue")
    ppa_tariff = st.number_input("PPA Tariff (₹/kWh)", value=7.0, min_value=0.1)
    ppa_escalation = st.number_input("Escalation (%)", value=3.0, min_value=0.0)

    st.subheader("Other")
    degradation = st.number_input("Degradation (%/year)", value=0.8, min_value=0.0, max_value=2.0)
    project_life = st.number_input("Project Life (years)", value=25, min_value=10, max_value=30)

# Create financial parameters
params = FinancialParameters(
    capacity_kw=capacity_kw,
    annual_generation_kwh=annual_gen,
    degradation_rate=degradation / 100,
    capex_per_kw=capex_per_kw,
    opex_percentage=opex_pct,
    debt_percentage=debt_pct,
    debt_interest_rate=interest_rate,
    debt_tenure_years=debt_tenure,
    ppa_tariff=ppa_tariff,
    ppa_escalation=ppa_escalation,
    project_life=project_life
)

# Run analysis button
if st.button("🚀 Run Financial Analysis", type="primary"):
    with st.spinner("Running financial analysis..."):
        model = FinancialModel(params)
        results = model.run_complete_analysis()

        st.session_state.financial_results = results
        st.session_state.cash_flows = model.cash_flows

# Display results if available
if 'financial_results' in st.session_state:
    results = st.session_state.financial_results

    # Key metrics
    st.header("Key Financial Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "IRR (Equity)",
            f"{results['irr']:.2f}%",
            delta=f"{results['irr'] - 44.58:.2f}% vs target"
        )

    with col2:
        st.metric(
            "LCOE",
            f"₹{results['lcoe']:.2f}/kWh",
            delta=f"₹{results['lcoe'] - 3.83:.2f} vs target"
        )

    with col3:
        st.metric(
            "Payback Period",
            f"{results['payback_period']:.2f} years",
            delta=f"{results['payback_period'] - 2.17:.2f} vs target"
        )

    with col4:
        st.metric(
            "NPV",
            f"₹{results['npv']/10000000:.2f} Cr",
        )

    # Additional metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Min DSCR", f"{results['min_dscr']:.2f}x")

    with col2:
        st.metric("Avg DSCR", f"{results['avg_dscr']:.2f}x")

    with col3:
        st.metric("ROE", f"{results['roe']:.2f}%")

    with col4:
        st.metric("ROA", f"{results['roa']:.2f}%")

    # CAPEX breakdown
    st.header("CAPEX Breakdown")

    capex_data = results['capex']
    capex_df = pd.DataFrame([
        {'Component': k.title(), 'Amount (₹ Cr)': v/10000000}
        for k, v in capex_data.items() if k != 'total'
    ])

    col1, col2 = st.columns([1, 2])

    with col1:
        st.dataframe(capex_df, hide_index=True)
        st.metric("Total CAPEX", f"₹{capex_data['total']/10000000:.2f} Cr")

    with col2:
        fig = px.pie(
            capex_df,
            values='Amount (₹ Cr)',
            names='Component',
            title='CAPEX Distribution'
        )
        st.plotly_chart(fig, use_container_width=True)

    # Cash flows
    st.header("25-Year Cash Flow Projections")

    if 'cash_flows' in st.session_state:
        cf_df = st.session_state.cash_flows

        # Select metrics to display
        metrics = st.multiselect(
            "Select metrics to display",
            ['revenue', 'opex', 'ebitda', 'net_income', 'free_cash_flow'],
            default=['revenue', 'ebitda', 'free_cash_flow']
        )

        if metrics:
            fig = go.Figure()
            for metric in metrics:
                if metric in cf_df.columns:
                    fig.add_trace(go.Scatter(
                        x=cf_df['year'],
                        y=cf_df[metric] / 10000000,
                        mode='lines+markers',
                        name=metric.replace('_', ' ').title()
                    ))

            fig.update_layout(
                title='Cash Flow Projections',
                xaxis_title='Year',
                yaxis_title='Amount (₹ Crores)',
                hovermode='x unified',
                height=500
            )
            st.plotly_chart(fig, use_container_width=True)

        # Cash flow table
        with st.expander("View Detailed Cash Flows"):
            display_df = cf_df.copy()
            # Convert to crores for display
            numeric_cols = ['revenue', 'opex', 'ebitda', 'ebit', 'net_income', 'free_cash_flow']
            for col in numeric_cols:
                if col in display_df.columns:
                    display_df[col] = display_df[col] / 10000000

            st.dataframe(display_df, use_container_width=True)

    # Waterfall chart for Year 1
    st.header("Year 1 Cash Flow Waterfall")

    if len(cf_df) > 1:
        year1 = cf_df[cf_df['year'] == 1].iloc[0]

        waterfall_data = [
            ('Revenue', year1['revenue']/10000000),
            ('OPEX', -year1['opex']/10000000),
            ('EBITDA', year1['ebitda']/10000000),
            ('Interest', -year1['interest']/10000000),
            ('Tax', -year1['tax']/10000000),
            ('Net Income', year1['net_income']/10000000),
        ]

        fig = go.Figure(go.Waterfall(
            orientation="v",
            measure=["relative", "relative", "total", "relative", "relative", "total"],
            x=[x[0] for x in waterfall_data],
            y=[x[1] for x in waterfall_data],
            connector={"line": {"color": "rgb(63, 63, 63)"}},
        ))

        fig.update_layout(
            title="Year 1 P&L Waterfall (₹ Crores)",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)

    # Export options
    st.header("Export Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📄 Export to PDF"):
            st.info("PDF export functionality - integrate ReportLab")

    with col2:
        if st.button("📊 Export to Excel"):
            st.info("Excel export functionality")

    with col3:
        if st.button("📈 Export to PowerPoint"):
            st.info("PowerPoint export functionality")

else:
    st.info("👈 Configure parameters in the sidebar and click 'Run Financial Analysis'")

# Target comparison
st.sidebar.markdown("---")
st.sidebar.markdown("### Reference Targets")
st.sidebar.markdown("""
- **IRR**: 44.58%
- **LCOE**: ₹3.83/kWh
- **Payback**: 2.17 years
- **CAPEX**: ₹48,000/kW
""")
