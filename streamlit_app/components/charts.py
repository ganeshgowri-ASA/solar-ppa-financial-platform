"""
Chart components using Plotly for the Solar PPA Financial Platform
"""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import List, Dict, Any


def create_energy_generation_chart(monthly_data: List[float]) -> go.Figure:
    """Create monthly energy generation chart

    Args:
        monthly_data: List of 12 monthly generation values in kWh

    Returns:
        Plotly figure
    """
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
              'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    if not monthly_data or len(monthly_data) != 12:
        monthly_data = [0] * 12

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=months,
        y=monthly_data,
        marker_color='#FF6B35',
        text=[f'{val:,.0f}' for val in monthly_data],
        textposition='auto',
        name='Generation'
    ))

    fig.update_layout(
        title='Monthly Energy Generation (kWh)',
        xaxis_title='Month',
        yaxis_title='Energy Generated (kWh)',
        height=400,
        hovermode='x unified',
        template='plotly_white'
    )

    return fig


def create_cost_breakdown_chart(cost_data: Dict[str, float]) -> go.Figure:
    """Create CAPEX cost breakdown pie chart

    Args:
        cost_data: Dictionary of cost categories and values

    Returns:
        Plotly figure
    """
    labels = list(cost_data.keys())
    values = list(cost_data.values())

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker=dict(colors=['#FF6B35', '#FF8F6B', '#FFB399', '#FFC8B8', '#FFE0D6', '#F0F0F0']),
        textinfo='label+percent',
        textposition='auto',
        hovertemplate='%{label}<br>$%{value:,.2f}<br>%{percent}<extra></extra>'
    )])

    fig.update_layout(
        title='CAPEX Cost Breakdown',
        height=500,
        template='plotly_white'
    )

    return fig


def create_cash_flow_chart(years: int, cash_flows: List[float]) -> go.Figure:
    """Create cash flow waterfall/line chart

    Args:
        years: Number of years
        cash_flows: List of annual cash flows

    Returns:
        Plotly figure
    """
    if not cash_flows:
        cash_flows = [0] * years

    year_labels = [f'Year {i}' for i in range(len(cash_flows))]

    # Create cumulative cash flow
    cumulative = []
    total = 0
    for cf in cash_flows:
        total += cf
        cumulative.append(total)

    fig = go.Figure()

    # Annual cash flow bars
    fig.add_trace(go.Bar(
        x=year_labels,
        y=cash_flows,
        name='Annual Cash Flow',
        marker_color=['#FF6B35' if cf >= 0 else '#DC3545' for cf in cash_flows],
        text=[f'${cf:,.0f}' for cf in cash_flows],
        textposition='auto'
    ))

    # Cumulative cash flow line
    fig.add_trace(go.Scatter(
        x=year_labels,
        y=cumulative,
        name='Cumulative Cash Flow',
        mode='lines+markers',
        line=dict(color='#17A2B8', width=3),
        marker=dict(size=8)
    ))

    fig.update_layout(
        title='Project Cash Flow Analysis',
        xaxis_title='Year',
        yaxis_title='Cash Flow ($)',
        height=500,
        hovermode='x unified',
        template='plotly_white',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
    )

    return fig


def create_npv_sensitivity_chart(base_npv: float, sensitivity_data: Dict[str, List[float]]) -> go.Figure:
    """Create NPV sensitivity analysis chart

    Args:
        base_npv: Base case NPV
        sensitivity_data: Dict of parameter: [npv values] for different scenarios

    Returns:
        Plotly figure
    """
    fig = go.Figure()

    variations = [-20, -10, 0, 10, 20]  # Percentage variations

    for param, npv_values in sensitivity_data.items():
        if len(npv_values) != 5:
            npv_values = [base_npv] * 5

        fig.add_trace(go.Scatter(
            x=variations,
            y=npv_values,
            mode='lines+markers',
            name=param,
            line=dict(width=2),
            marker=dict(size=8)
        ))

    # Add horizontal line for base NPV
    fig.add_hline(y=base_npv, line_dash="dash", line_color="gray",
                  annotation_text="Base NPV")

    fig.update_layout(
        title='NPV Sensitivity Analysis',
        xaxis_title='Parameter Variation (%)',
        yaxis_title='NPV ($)',
        height=500,
        hovermode='x unified',
        template='plotly_white',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
    )

    return fig


def create_irr_comparison_chart(scenarios: Dict[str, float]) -> go.Figure:
    """Create IRR comparison chart for different scenarios

    Args:
        scenarios: Dictionary of scenario_name: irr_value

    Returns:
        Plotly figure
    """
    scenario_names = list(scenarios.keys())
    irr_values = list(scenarios.values())

    colors = ['#28A745' if irr >= 10 else '#FFC107' if irr >= 5 else '#DC3545'
              for irr in irr_values]

    fig = go.Figure(data=[go.Bar(
        x=scenario_names,
        y=irr_values,
        marker_color=colors,
        text=[f'{irr:.2f}%' for irr in irr_values],
        textposition='auto'
    )])

    # Add target IRR line
    fig.add_hline(y=10, line_dash="dash", line_color="green",
                  annotation_text="Target IRR (10%)")

    fig.update_layout(
        title='IRR Comparison Across Scenarios',
        xaxis_title='Scenario',
        yaxis_title='IRR (%)',
        height=400,
        template='plotly_white'
    )

    return fig


def create_degradation_chart(years: int, initial_capacity: float, degradation_rate: float) -> go.Figure:
    """Create system degradation chart over project lifetime

    Args:
        years: Project lifetime
        initial_capacity: Initial system capacity in kW
        degradation_rate: Annual degradation rate as percentage

    Returns:
        Plotly figure
    """
    year_labels = list(range(years + 1))
    capacities = [initial_capacity * ((1 - degradation_rate / 100) ** year)
                  for year in year_labels]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=year_labels,
        y=capacities,
        mode='lines',
        fill='tozeroy',
        line=dict(color='#FF6B35', width=3),
        fillcolor='rgba(255, 107, 53, 0.3)',
        name='System Capacity'
    ))

    fig.update_layout(
        title=f'System Degradation Over {years} Years ({degradation_rate}% annual)',
        xaxis_title='Year',
        yaxis_title='Capacity (kW)',
        height=400,
        template='plotly_white',
        hovermode='x unified'
    )

    return fig


def create_revenue_chart(years: int, revenue_data: List[float]) -> go.Figure:
    """Create annual revenue projection chart

    Args:
        years: Number of years
        revenue_data: List of annual revenue values

    Returns:
        Plotly figure
    """
    if not revenue_data:
        revenue_data = [0] * years

    year_labels = [f'Year {i+1}' for i in range(len(revenue_data))]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=year_labels,
        y=revenue_data,
        marker_color='#28A745',
        text=[f'${rev:,.0f}' for rev in revenue_data],
        textposition='auto',
        name='Revenue'
    ))

    fig.update_layout(
        title='Annual Revenue Projections',
        xaxis_title='Year',
        yaxis_title='Revenue ($)',
        height=500,
        template='plotly_white'
    )

    return fig


def create_payback_period_chart(years: int, cumulative_cash_flow: List[float]) -> go.Figure:
    """Create payback period visualization

    Args:
        years: Number of years
        cumulative_cash_flow: List of cumulative cash flows

    Returns:
        Plotly figure
    """
    if not cumulative_cash_flow:
        cumulative_cash_flow = [0] * years

    year_labels = list(range(len(cumulative_cash_flow)))

    # Find payback period (when cumulative becomes positive)
    payback_year = None
    for i, cf in enumerate(cumulative_cash_flow):
        if cf >= 0:
            payback_year = i
            break

    fig = go.Figure()

    colors = ['#DC3545' if cf < 0 else '#28A745' for cf in cumulative_cash_flow]

    fig.add_trace(go.Scatter(
        x=year_labels,
        y=cumulative_cash_flow,
        mode='lines+markers',
        line=dict(color='#FF6B35', width=3),
        marker=dict(size=8, color=colors),
        fill='tozeroy',
        fillcolor='rgba(255, 107, 53, 0.2)',
        name='Cumulative Cash Flow'
    ))

    # Add zero line
    fig.add_hline(y=0, line_dash="dash", line_color="gray")

    # Mark payback period
    if payback_year is not None:
        fig.add_vline(x=payback_year, line_dash="dash", line_color="green",
                      annotation_text=f"Payback: Year {payback_year}")

    fig.update_layout(
        title='Payback Period Analysis',
        xaxis_title='Year',
        yaxis_title='Cumulative Cash Flow ($)',
        height=500,
        template='plotly_white',
        hovermode='x unified'
    )

    return fig


def create_risk_probability_chart(risks: List[Dict[str, Any]]) -> go.Figure:
    """Create risk probability vs impact matrix

    Args:
        risks: List of risk dictionaries with 'name', 'probability', 'impact'

    Returns:
        Plotly figure
    """
    if not risks:
        risks = [{'name': 'No risks defined', 'probability': 0, 'impact': 0}]

    df = pd.DataFrame(risks)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df.get('probability', [0]),
        y=df.get('impact', [0]),
        mode='markers+text',
        marker=dict(
            size=[20] * len(df),
            color=df.get('probability', [0]) * df.get('impact', [0]),
            colorscale='RdYlGn_r',
            showscale=True,
            colorbar=dict(title="Risk Score")
        ),
        text=df.get('name', ['Unknown']),
        textposition='top center',
        name='Risks'
    ))

    fig.update_layout(
        title='Risk Matrix: Probability vs Impact',
        xaxis_title='Probability (%)',
        yaxis_title='Impact (1-10)',
        height=500,
        template='plotly_white',
        xaxis=dict(range=[0, 100]),
        yaxis=dict(range=[0, 10])
    )

    return fig
