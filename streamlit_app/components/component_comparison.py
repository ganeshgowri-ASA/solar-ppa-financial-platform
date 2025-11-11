"""
Component Comparison Streamlit Component

Provides interactive comparison views for PV modules, inverters, and other components.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from typing import List, Optional


def compare_modules(modules_df: pd.DataFrame, selected_models: List[str]) -> None:
    """
    Display side-by-side comparison of PV modules

    Args:
        modules_df: DataFrame with module data
        selected_models: List of module models to compare
    """
    comparison = modules_df[modules_df['model'].isin(selected_models)].copy()

    if len(comparison) == 0:
        st.warning("No modules selected for comparison")
        return

    st.subheader(f"Comparing {len(comparison)} Modules")

    # Key metrics comparison table
    cols_to_show = [
        'manufacturer', 'model', 'wattage_w', 'efficiency_pct',
        'cost_inr_per_wp', 'technology', 'degradation_rate_pct',
        'warranty_years', 'bifacial'
    ]

    st.dataframe(
        comparison[cols_to_show].T,
        use_container_width=True
    )

    # Radar chart for multi-dimensional comparison
    if len(comparison) <= 5:
        fig = create_module_radar_chart(comparison)
        st.plotly_chart(fig, use_container_width=True)

    # Bar charts for key metrics
    col1, col2 = st.columns(2)

    with col1:
        # Efficiency comparison
        fig_eff = px.bar(
            comparison,
            x='model',
            y='efficiency_pct',
            title='Module Efficiency Comparison',
            color='efficiency_pct',
            color_continuous_scale='Greens'
        )
        fig_eff.update_layout(showlegend=False)
        st.plotly_chart(fig_eff, use_container_width=True)

    with col2:
        # Cost comparison
        fig_cost = px.bar(
            comparison,
            x='model',
            y='cost_inr_per_wp',
            title='Cost per Wp Comparison',
            color='cost_inr_per_wp',
            color_continuous_scale='Reds'
        )
        fig_cost.update_layout(showlegend=False)
        st.plotly_chart(fig_cost, use_container_width=True)

    # Lifetime performance comparison
    col1, col2 = st.columns(2)

    with col1:
        # Power at year 25
        comparison['power_year_25_w'] = (
            comparison['wattage_w'] *
            (1 - comparison['degradation_rate_pct'] / 100) ** 25
        )

        fig_deg = px.bar(
            comparison,
            x='model',
            y='power_year_25_w',
            title='Power Output at Year 25',
            color='degradation_rate_pct',
            color_continuous_scale='RdYlGn_r'
        )
        st.plotly_chart(fig_deg, use_container_width=True)

    with col2:
        # Warranty comparison
        fig_war = px.bar(
            comparison,
            x='model',
            y='warranty_years',
            title='Warranty Period',
            color='warranty_years',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig_war, use_container_width=True)


def compare_inverters(inverters_df: pd.DataFrame, selected_models: List[str]) -> None:
    """
    Display side-by-side comparison of inverters

    Args:
        inverters_df: DataFrame with inverter data
        selected_models: List of inverter models to compare
    """
    comparison = inverters_df[inverters_df['model'].isin(selected_models)].copy()

    if len(comparison) == 0:
        st.warning("No inverters selected for comparison")
        return

    st.subheader(f"Comparing {len(comparison)} Inverters")

    # Key metrics comparison table
    cols_to_show = [
        'manufacturer', 'model', 'type', 'capacity_kw',
        'efficiency_pct', 'num_mppt', 'cost_inr_per_kw',
        'input_voltage_max_v', 'mppt_voltage_min_v', 'mppt_voltage_max_v'
    ]

    st.dataframe(
        comparison[cols_to_show].T,
        use_container_width=True
    )

    # Bar charts for key metrics
    col1, col2 = st.columns(2)

    with col1:
        # Capacity comparison
        fig_cap = px.bar(
            comparison,
            x='model',
            y='capacity_kw',
            title='Inverter Capacity Comparison',
            color='capacity_kw',
            color_continuous_scale='Blues'
        )
        fig_cap.update_layout(showlegend=False)
        st.plotly_chart(fig_cap, use_container_width=True)

    with col2:
        # Efficiency comparison
        fig_eff = px.bar(
            comparison,
            x='model',
            y='efficiency_pct',
            title='Efficiency Comparison',
            color='efficiency_pct',
            color_continuous_scale='Greens'
        )
        fig_eff.update_layout(showlegend=False)
        st.plotly_chart(fig_eff, use_container_width=True)

    # MPPT and cost comparison
    col1, col2 = st.columns(2)

    with col1:
        # MPPT comparison
        fig_mppt = px.bar(
            comparison,
            x='model',
            y='num_mppt',
            title='Number of MPPTs',
            color='num_mppt',
            color_continuous_scale='Purples'
        )
        st.plotly_chart(fig_mppt, use_container_width=True)

    with col2:
        # Cost comparison
        fig_cost = px.bar(
            comparison,
            x='model',
            y='cost_inr_per_kw',
            title='Cost per kW',
            color='cost_inr_per_kw',
            color_continuous_scale='Reds'
        )
        st.plotly_chart(fig_cost, use_container_width=True)

    # Voltage range visualization
    st.subheader("MPPT Voltage Ranges")

    fig_voltage = go.Figure()

    for idx, inv in comparison.iterrows():
        fig_voltage.add_trace(go.Scatter(
            x=[inv['mppt_voltage_min_v'], inv['mppt_voltage_max_v']],
            y=[inv['model'], inv['model']],
            mode='lines+markers',
            name=inv['model'],
            line=dict(width=10),
            marker=dict(size=12)
        ))

    fig_voltage.update_layout(
        title='MPPT Voltage Operating Ranges',
        xaxis_title='Voltage (V)',
        yaxis_title='Inverter Model',
        hovermode='closest'
    )

    st.plotly_chart(fig_voltage, use_container_width=True)


def create_module_radar_chart(modules_df: pd.DataFrame) -> go.Figure:
    """
    Create radar chart for module comparison

    Args:
        modules_df: DataFrame with module data

    Returns:
        Plotly Figure object
    """
    # Normalize metrics to 0-100 scale for radar chart
    normalized = modules_df.copy()

    metrics = {
        'Efficiency': 'efficiency_pct',
        'Warranty': 'warranty_years',
        'Degradation': 'degradation_rate_pct',
        'Cost': 'cost_inr_per_wp'
    }

    # Normalize each metric
    for display_name, col_name in metrics.items():
        if col_name == 'degradation_rate_pct' or col_name == 'cost_inr_per_wp':
            # Lower is better - invert the scale
            max_val = normalized[col_name].max()
            min_val = normalized[col_name].min()
            normalized[f'{display_name}_norm'] = (
                100 - ((normalized[col_name] - min_val) / (max_val - min_val + 0.001) * 100)
            )
        else:
            # Higher is better
            max_val = normalized[col_name].max()
            min_val = normalized[col_name].min()
            normalized[f'{display_name}_norm'] = (
                (normalized[col_name] - min_val) / (max_val - min_val + 0.001) * 100
            )

    fig = go.Figure()

    for idx, module in normalized.iterrows():
        fig.add_trace(go.Scatterpolar(
            r=[
                module['Efficiency_norm'],
                module['Warranty_norm'],
                module['Degradation_norm'],
                module['Cost_norm']
            ],
            theta=['Efficiency', 'Warranty', 'Degradation', 'Cost'],
            fill='toself',
            name=f"{module['manufacturer']} {module['model']}"
        ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )
        ),
        showlegend=True,
        title='Multi-Dimensional Module Comparison'
    )

    return fig


def display_cost_breakdown_chart(bom_summary: dict) -> None:
    """
    Display cost breakdown pie chart

    Args:
        bom_summary: BOM cost summary dictionary
    """
    category_costs = bom_summary['category_costs']

    fig = px.pie(
        values=list(category_costs.values()),
        names=list(category_costs.keys()),
        title='Project Cost Breakdown by Category'
    )

    fig.update_traces(textposition='inside', textinfo='percent+label')

    st.plotly_chart(fig, use_container_width=True)


def display_system_performance_waterfall(losses: dict) -> None:
    """
    Display waterfall chart of system losses

    Args:
        losses: Dictionary with loss breakdown
    """
    # Create waterfall data
    categories = ['DC Power']
    values = [100]  # Start at 100%

    loss_items = losses['loss_breakdown']

    for loss_name, loss_pct in loss_items.items():
        categories.append(loss_name.replace('_', ' ').title())
        values.append(-loss_pct)

    categories.append('Final AC Output')
    values.append(sum(values))

    # Create waterfall chart
    fig = go.Figure(go.Waterfall(
        name="System Losses",
        orientation="v",
        measure=["absolute"] + ["relative"] * (len(values) - 2) + ["total"],
        x=categories,
        textposition="outside",
        y=values,
        connector={"line": {"color": "rgb(63, 63, 63)"}},
    ))

    fig.update_layout(
        title="System Performance Waterfall",
        showlegend=False,
        yaxis_title="Power (%)"
    )

    st.plotly_chart(fig, use_container_width=True)


def display_energy_degradation_chart(yearly_energy: List[float], years: int = 25) -> None:
    """
    Display energy production degradation over time

    Args:
        yearly_energy: List of yearly energy production values
        years: Number of years
    """
    year_list = list(range(1, years + 1))

    fig = go.Figure()

    # Area chart
    fig.add_trace(go.Scatter(
        x=year_list,
        y=yearly_energy,
        fill='tozeroy',
        name='Annual Energy',
        line=dict(color='orange', width=2)
    ))

    # Add trend line
    z = np.polyfit(year_list, yearly_energy, 1)
    p = np.poly1d(z)

    fig.add_trace(go.Scatter(
        x=year_list,
        y=p(year_list),
        name='Trend Line',
        line=dict(color='red', width=2, dash='dash')
    ))

    fig.update_layout(
        title='25-Year Energy Production with Degradation',
        xaxis_title='Year',
        yaxis_title='Energy Production (kWh)',
        hovermode='x unified'
    )

    st.plotly_chart(fig, use_container_width=True)


def display_string_configuration_diagram(
    modules_per_string: int,
    strings_per_inverter: int,
    num_inverters: int
) -> None:
    """
    Display text-based string configuration diagram

    Args:
        modules_per_string: Number of modules in series
        strings_per_inverter: Number of strings per inverter
        num_inverters: Number of inverters
    """
    st.subheader("String Configuration Diagram")

    st.write(f"""
    **Configuration Summary:**
    - **{modules_per_string}** modules in series per string
    - **{strings_per_inverter}** strings per inverter
    - **{num_inverters}** inverter(s) total
    - **{modules_per_string * strings_per_inverter}** modules per inverter
    - **{modules_per_string * strings_per_inverter * num_inverters}** total modules
    """)

    # Simple text diagram
    st.code(f"""
    String Configuration:

    Module 1 ─┬─ Module 2 ─┬─ ... ─┬─ Module {modules_per_string}  → String 1 ─┐
              │            │        │                                            │
    Module 1 ─┴─ Module 2 ─┴─ ... ─┴─ Module {modules_per_string}  → String 2 ─┤
                                                                                 ├─→ Inverter 1
                       ...                                                       │
                                                                                 │
    Module 1 ─── Module 2 ─── ... ─── Module {modules_per_string}  → String {strings_per_inverter} ─┘

    Total Inverters: {num_inverters}
    Total Strings: {strings_per_inverter * num_inverters}
    Total Modules: {modules_per_string * strings_per_inverter * num_inverters}
    """, language="text")


def display_cable_sizing_summary(cable_data: pd.DataFrame) -> None:
    """
    Display cable sizing summary table

    Args:
        cable_data: DataFrame with cable sizing information
    """
    st.subheader("Cable Sizing Summary")

    summary_cols = [
        'cable_type', 'size_sq_mm', 'length_m',
        'current_capacity_a', 'voltage_drop_pct', 'total_cost_inr'
    ]

    if all(col in cable_data.columns for col in summary_cols):
        st.dataframe(
            cable_data[summary_cols],
            use_container_width=True
        )
    else:
        st.dataframe(cable_data, use_container_width=True)
