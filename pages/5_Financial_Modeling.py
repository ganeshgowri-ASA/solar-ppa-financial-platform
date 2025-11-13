"""
Financial Modeling Module
Detailed financial projections and ROI analysis for Solar PPA
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime
from utils import financial_calculations

st.set_page_config(page_title="Financial Modeling", page_icon="💰", layout="wide")

# Initialize session state if not already done
if 'project_data' not in st.session_state:
    st.session_state.project_data = {}
if 'site_survey' not in st.session_state:
    st.session_state.site_survey = {}
if 'solar_potential' not in st.session_state:
    st.session_state.solar_potential = {}
if 'financial_model' not in st.session_state:
    st.session_state.financial_model = {}

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #FF6B35 0%, #FF8C61 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>💰 Financial Modeling</h1>
    <p>Comprehensive financial analysis and ROI projections for Solar PPA</p>
</div>
""", unsafe_allow_html=True)

# Check prerequisites
if not st.session_state.solar_potential.get('completed'):
    st.warning("⚠️ Please complete Solar Potential Analysis first")
    st.stop()

# Get data from previous modules
system_capacity = st.session_state.solar_potential.get('system_capacity', 100)
annual_production = st.session_state.solar_potential.get('production', {}).get('annual_kwh', 100000)
annual_consumption = st.session_state.site_survey.get('annual_consumption', 100000)
current_rate = st.session_state.site_survey.get('current_rate', 0.15)

# Financial Inputs
st.markdown("## 💵 Financial Parameters")

tab1, tab2, tab3 = st.tabs(["System Costs", "PPA Structure", "Economic Assumptions"])

with tab1:
    col1, col2 = st.columns(2)

    with col1:
        cost_per_watt = st.number_input(
            "System Cost ($/Watt)",
            min_value=0.0,
            max_value=10.0,
            value=2.50,
            step=0.10,
            format="%.2f",
            help="Installed cost per watt DC"
        )

        total_system_cost = system_capacity * 1000 * cost_per_watt

        st.metric("Total System Cost", f"${total_system_cost:,.0f}")

        annual_om_cost = st.number_input(
            "Annual O&M Cost ($/kW/year)",
            min_value=0.0,
            max_value=100.0,
            value=15.0,
            step=1.0,
            help="Operations & Maintenance cost per kW per year"
        )

    with col2:
        tax_credit = st.slider(
            "Investment Tax Credit (%)",
            min_value=0,
            max_value=50,
            value=30,
            help="Federal ITC percentage"
        )

        st.info(f"ITC Benefit: ${total_system_cost * (tax_credit/100):,.0f}")

        insurance_cost = st.number_input(
            "Annual Insurance Cost",
            min_value=0,
            max_value=100000,
            value=int(total_system_cost * 0.005),
            step=100,
            help="Annual insurance premium"
        )

with tab2:
    col1, col2 = st.columns(2)

    with col1:
        ppa_rate = st.number_input(
            "PPA Rate ($/kWh)",
            min_value=0.0,
            max_value=1.0,
            value=min(current_rate * 0.85, 0.12),
            step=0.001,
            format="%.4f",
            help="Power Purchase Agreement rate"
        )

        ppa_escalation = st.slider(
            "PPA Escalation Rate (%/year)",
            min_value=0.0,
            max_value=5.0,
            value=2.5,
            step=0.1,
            format="%.1f",
            help="Annual PPA rate increase"
        ) / 100

    with col2:
        contract_term = st.slider(
            "Contract Term (years)",
            min_value=10,
            max_value=30,
            value=25,
            help="PPA contract duration"
        )

        utility_escalation = st.slider(
            "Utility Rate Escalation (%/year)",
            min_value=0.0,
            max_value=10.0,
            value=3.0,
            step=0.1,
            format="%.1f",
            help="Expected utility rate increase"
        ) / 100

with tab3:
    col1, col2 = st.columns(2)

    with col1:
        discount_rate = st.slider(
            "Discount Rate (%)",
            min_value=0.0,
            max_value=20.0,
            value=8.0,
            step=0.5,
            format="%.1f",
            help="Discount rate for NPV calculation"
        ) / 100

        inflation_rate = st.slider(
            "Inflation Rate (%)",
            min_value=0.0,
            max_value=10.0,
            value=2.5,
            step=0.1,
            format="%.1f",
            help="General inflation rate"
        ) / 100

    with col2:
        financing_type = st.selectbox(
            "Financing Type",
            ["Cash Purchase", "Loan", "Third-Party PPA", "Lease"]
        )

        if financing_type == "Loan":
            loan_rate = st.slider(
                "Loan Interest Rate (%)",
                min_value=0.0,
                max_value=15.0,
                value=6.0,
                step=0.1,
                format="%.1f"
            ) / 100

            loan_term = st.slider(
                "Loan Term (years)",
                min_value=5,
                max_value=30,
                value=20
            )

st.markdown("---")

# Calculate Financial Model
st.markdown("## 📊 Financial Analysis")

if st.button("💰 Calculate Financial Model", type="primary"):
    # Calculate PPA financials
    financials = financial_calculations.calculate_ppa_financials(
        system_capacity,
        annual_production,
        ppa_rate,
        ppa_escalation,
        contract_term,
        total_system_cost,
        annual_om_cost * system_capacity,
        discount_rate,
        tax_credit
    )

    # Calculate customer savings
    savings = financial_calculations.calculate_customer_savings(
        annual_production,  # Use production, not consumption
        current_rate,
        ppa_rate,
        utility_escalation,
        ppa_escalation,
        contract_term
    )

    # Store results
    st.session_state.financial_model = {
        'financials': financials,
        'savings': savings,
        'inputs': {
            'system_capacity': system_capacity,
            'total_cost': total_system_cost,
            'ppa_rate': ppa_rate,
            'ppa_escalation': ppa_escalation,
            'contract_term': contract_term,
            'discount_rate': discount_rate,
            'tax_credit': tax_credit
        }
    }

    st.success("✅ Financial model calculated successfully!")

if 'financials' in st.session_state.financial_model:
    financials = st.session_state.financial_model['financials']
    savings = st.session_state.financial_model['savings']

    # Key Financial Metrics
    st.markdown("### 🎯 Key Financial Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        npv_color = "normal" if financials['npv'] > 0 else "inverse"
        st.metric(
            "Net Present Value (NPV)",
            f"${financials['npv']:,.0f}",
            delta="Positive" if financials['npv'] > 0 else "Negative",
            delta_color=npv_color
        )

    with col2:
        st.metric(
            "Internal Rate of Return (IRR)",
            f"{financials['irr']:.2f}%",
            delta=f"{financials['irr'] - discount_rate*100:.1f}% vs discount rate"
        )

    with col3:
        st.metric(
            "Payback Period",
            f"{financials['payback_period_years']:.1f} years",
            help="Simple payback period"
        )

    with col4:
        st.metric(
            "Levelized Cost of Energy",
            f"${financials['lcoe']:.4f}/kWh",
            delta=f"${current_rate - financials['lcoe']:.4f} vs utility" if financials['lcoe'] < current_rate else f"${financials['lcoe'] - current_rate:.4f} vs utility",
            delta_color="normal" if financials['lcoe'] < current_rate else "inverse"
        )

    # Project Returns
    st.markdown("### 💵 Project Returns")

    col1, col2 = st.columns(2)

    with col1:
        returns_data = {
            'Metric': [
                f'Total Revenue ({contract_term} years)',
                f'Total Costs ({contract_term} years)',
                'Net Profit',
                'ROI'
            ],
            'Value': [
                f"${financials['total_revenue']:,.0f}",
                f"${financials['total_costs']:,.0f}",
                f"${financials['total_savings']:,.0f}",
                f"{financials['roi_percent']:.1f}%"
            ]
        }

        returns_df = pd.DataFrame(returns_data)
        st.dataframe(returns_df, use_container_width=True, hide_index=True)

    with col2:
        # ROI visualization
        fig_roi = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=financials['roi_percent'],
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Return on Investment (%)"},
            delta={'reference': 100},
            gauge={
                'axis': {'range': [0, 300]},
                'bar': {'color': "#2ECC71"},
                'steps': [
                    {'range': [0, 100], 'color': "#FFE5E5"},
                    {'range': [100, 200], 'color': "#E8F5E9"},
                    {'range': [200, 300], 'color': "#C8E6C9"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 100
                }
            }
        ))

        fig_roi.update_layout(height=300)
        st.plotly_chart(fig_roi, use_container_width=True)

    # Cash Flow Analysis
    st.markdown("### 💸 Cash Flow Projection")

    # Prepare cash flow data
    years = list(range(1, contract_term + 1))
    annual_details = financials['annual_details']

    revenues = [detail['revenue'] for detail in annual_details]
    costs = [detail['om_cost'] for detail in annual_details]
    cash_flows = [detail['net_cash_flow'] for detail in annual_details]
    cumulative_cf = np.cumsum([-total_system_cost + (total_system_cost * tax_credit/100)] + cash_flows)

    fig_cf = go.Figure()

    fig_cf.add_trace(go.Bar(
        x=years,
        y=revenues,
        name='Revenue',
        marker_color='#2ECC71'
    ))

    fig_cf.add_trace(go.Bar(
        x=years,
        y=[-c for c in costs],
        name='Costs',
        marker_color='#E74C3C'
    ))

    fig_cf.add_trace(go.Scatter(
        x=years,
        y=cumulative_cf.tolist(),
        name='Cumulative Cash Flow',
        line=dict(color='#FF6B35', width=3),
        yaxis='y2'
    ))

    fig_cf.update_layout(
        barmode='relative',
        xaxis_title="Year",
        yaxis_title="Annual Cash Flow ($)",
        yaxis2=dict(
            title="Cumulative Cash Flow ($)",
            overlaying='y',
            side='right'
        ),
        height=500,
        hovermode='x unified'
    )

    st.plotly_chart(fig_cf, use_container_width=True)

    # Customer Savings Analysis
    st.markdown("### 🏆 Customer Savings vs. Utility")

    col1, col2 = st.columns([2, 1])

    with col1:
        # Savings chart
        savings_years = [s['year'] for s in savings['annual_savings']]
        utility_costs = [s['utility_cost'] for s in savings['annual_savings']]
        ppa_costs = [s['ppa_cost'] for s in savings['annual_savings']]
        annual_savings_vals = [s['annual_saving'] for s in savings['annual_savings']]

        fig_savings = go.Figure()

        fig_savings.add_trace(go.Scatter(
            x=savings_years,
            y=utility_costs,
            name='Utility Cost',
            line=dict(color='#E74C3C', width=3),
            fill='tonexty'
        ))

        fig_savings.add_trace(go.Scatter(
            x=savings_years,
            y=ppa_costs,
            name='PPA Cost',
            line=dict(color='#2ECC71', width=3),
            fill='tozeroy'
        ))

        fig_savings.update_layout(
            title="Cost Comparison: PPA vs. Utility",
            xaxis_title="Year",
            yaxis_title="Annual Cost ($)",
            height=400,
            hovermode='x unified'
        )

        st.plotly_chart(fig_savings, use_container_width=True)

    with col2:
        st.metric(
            f"Total Savings ({contract_term} years)",
            f"${savings['total_savings']:,.0f}",
            help="Total savings vs. utility over contract term"
        )

        st.metric(
            "Savings Percentage",
            f"{savings['savings_percent']:.1f}%",
            help="Percentage saved vs. utility costs"
        )

        st.metric(
            "First Year Savings",
            f"${annual_savings_vals[0]:,.0f}",
            help="Savings in year 1"
        )

        st.metric(
            f"Year {contract_term} Savings",
            f"${annual_savings_vals[-1]:,.0f}",
            help=f"Savings in final year"
        )

    # Detailed annual breakdown
    with st.expander("📋 View Detailed Annual Breakdown"):
        annual_df = pd.DataFrame(annual_details)
        annual_df = annual_df.round(2)
        st.dataframe(annual_df, use_container_width=True)

        # Download option
        csv = annual_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Annual Details (CSV)",
            data=csv,
            file_name=f"solar_ppa_annual_details_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

else:
    st.info("👆 Click 'Calculate Financial Model' to run the analysis")

st.markdown("---")

# Save financial model
col1, col2, col3 = st.columns([2, 1, 2])

with col2:
    if st.button("💾 Save Financial Model", type="primary", use_container_width=True):
        if 'financials' in st.session_state.financial_model:
            st.session_state.financial_model.update({
                'completed': True,
                'completed_date': datetime.now().isoformat()
            })

            st.success("✅ Financial model saved successfully!")
            st.info("👉 Continue to **Risk Assessment** for comprehensive risk analysis")
        else:
            st.error("Please calculate the financial model first")
