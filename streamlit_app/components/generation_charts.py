"""
Generation Charts Component

Reusable chart components for solar generation visualization.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, List, Optional


class GenerationCharts:
    """
    Chart components for generation analysis visualization.
    """

    @staticmethod
    def plot_monthly_generation(
        monthly_data: pd.DataFrame,
        title: str = "Monthly Generation Profile"
    ) -> go.Figure:
        """
        Plot monthly generation bar chart.

        Args:
            monthly_data: DataFrame with 'month' and energy columns
            title: Chart title

        Returns:
            Plotly figure
        """
        fig = go.Figure()

        # Add DC generation if available
        if 'dc_energy_kwh' in monthly_data.columns:
            fig.add_trace(go.Bar(
                x=monthly_data['month'],
                y=monthly_data['dc_energy_kwh'],
                name='DC Energy',
                marker_color='#FFA500'
            ))

        # Add AC generation
        if 'ac_energy_kwh' in monthly_data.columns:
            fig.add_trace(go.Bar(
                x=monthly_data['month'],
                y=monthly_data['ac_energy_kwh'],
                name='AC Energy',
                marker_color='#1f77b4'
            ))

        fig.update_layout(
            title=title,
            xaxis_title="Month",
            yaxis_title="Energy (kWh)",
            hovermode='x unified',
            barmode='group',
            height=400
        )

        return fig

    @staticmethod
    def plot_daily_profile(
        hourly_data: pd.DataFrame,
        date: Optional[str] = None,
        title: str = "Daily Generation Profile"
    ) -> go.Figure:
        """
        Plot daily generation profile for a specific date.

        Args:
            hourly_data: DataFrame with hourly generation data
            date: Date to plot (YYYY-MM-DD), uses first day if None
            title: Chart title

        Returns:
            Plotly figure
        """
        if date:
            day_data = hourly_data[hourly_data['timestamp'].dt.date == pd.to_datetime(date).date()]
        else:
            day_data = hourly_data.iloc[:24]

        fig = go.Figure()

        # Add irradiance
        if 'poa_global' in day_data.columns:
            fig.add_trace(go.Scatter(
                x=day_data['timestamp'].dt.hour,
                y=day_data['poa_global'],
                name='POA Irradiance',
                yaxis='y2',
                line=dict(color='#FFD700', width=2, dash='dash')
            ))

        # Add AC power
        if 'ac_power_kw' in day_data.columns:
            fig.add_trace(go.Scatter(
                x=day_data['timestamp'].dt.hour,
                y=day_data['ac_power_kw'],
                name='AC Power',
                fill='tozeroy',
                line=dict(color='#1f77b4', width=2)
            ))

        fig.update_layout(
            title=title,
            xaxis_title="Hour of Day",
            yaxis_title="Power (kW)",
            yaxis2=dict(
                title="Irradiance (W/m²)",
                overlaying='y',
                side='right'
            ),
            hovermode='x unified',
            height=400
        )

        return fig

    @staticmethod
    def plot_heatmap(
        hourly_data: pd.DataFrame,
        value_column: str = 'ac_power_kw',
        title: str = "Generation Heatmap"
    ) -> go.Figure:
        """
        Plot annual generation heatmap (hour vs day).

        Args:
            hourly_data: DataFrame with hourly data
            value_column: Column to plot
            title: Chart title

        Returns:
            Plotly figure
        """
        # Create pivot table
        hourly_data['hour'] = pd.to_datetime(hourly_data['timestamp']).dt.hour
        hourly_data['day'] = pd.to_datetime(hourly_data['timestamp']).dt.dayofyear

        pivot = hourly_data.pivot_table(
            values=value_column,
            index='hour',
            columns='day',
            aggfunc='mean'
        )

        fig = go.Figure(data=go.Heatmap(
            z=pivot.values,
            x=pivot.columns,
            y=pivot.index,
            colorscale='YlOrRd',
            colorbar=dict(title=value_column)
        ))

        fig.update_layout(
            title=title,
            xaxis_title="Day of Year",
            yaxis_title="Hour of Day",
            height=500
        )

        return fig

    @staticmethod
    def plot_loss_waterfall(
        loss_data: Dict[str, float],
        title: str = "Loss Waterfall Analysis"
    ) -> go.Figure:
        """
        Plot loss waterfall chart.

        Args:
            loss_data: Dictionary with loss components
            title: Chart title

        Returns:
            Plotly figure
        """
        # Prepare data for waterfall
        steps = [
            ('Theoretical Max', loss_data.get('theoretical_max_kwh', 0)),
            ('Soiling', -loss_data.get('soiling_loss_kwh', 0)),
            ('Shading', -loss_data.get('shading_loss_kwh', 0)),
            ('Mismatch', -loss_data.get('mismatch_loss_kwh', 0)),
            ('DC Wiring', -loss_data.get('dc_wiring_loss_kwh', 0)),
            ('LID', -loss_data.get('lid_loss_kwh', 0)),
            ('DC Subtotal', loss_data.get('dc_subtotal_kwh', 0)),
            ('Inverter', -loss_data.get('inverter_loss_kwh', 0)),
            ('Clipping', -loss_data.get('clipping_loss_kwh', 0)),
            ('AC Wiring', -loss_data.get('ac_wiring_loss_kwh', 0)),
            ('Transformer', -loss_data.get('transformer_loss_kwh', 0)),
            ('Availability', -loss_data.get('availability_loss_kwh', 0)),
            ('Final AC', loss_data.get('final_ac_kwh', 0))
        ]

        # Create waterfall chart
        labels = [s[0] for s in steps]
        values = [s[1] for s in steps]

        # Determine measure types
        measure = ['absolute'] + ['relative'] * (len(steps) - 3) + ['total', 'relative'] * 5 + ['total']

        fig = go.Figure(go.Waterfall(
            name="Energy",
            orientation="v",
            measure=measure[:len(labels)],
            x=labels,
            y=values,
            connector={"line": {"color": "rgb(63, 63, 63)"}},
            decreasing={"marker": {"color": "#FF6B6B"}},
            increasing={"marker": {"color": "#4ECDC4"}},
            totals={"marker": {"color": "#1f77b4"}}
        ))

        fig.update_layout(
            title=title,
            yaxis_title="Energy (kWh)",
            height=500,
            showlegend=False
        )

        return fig

    @staticmethod
    def plot_degradation_curve(
        degradation_df: pd.DataFrame,
        title: str = "25-Year Degradation & Energy Projection"
    ) -> go.Figure:
        """
        Plot degradation and energy projection over system lifetime.

        Args:
            degradation_df: DataFrame with degradation data
            title: Chart title

        Returns:
            Plotly figure
        """
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=("Annual Energy Generation", "System Capacity"),
            specs=[[{"secondary_y": False}, {"secondary_y": False}]]
        )

        # Energy generation
        fig.add_trace(
            go.Scatter(
                x=degradation_df['year'],
                y=degradation_df['annual_energy_kwh'],
                mode='lines+markers',
                name='Annual Energy',
                line=dict(color='#1f77b4', width=2),
                marker=dict(size=4)
            ),
            row=1, col=1
        )

        # Capacity degradation
        fig.add_trace(
            go.Scatter(
                x=degradation_df['year'],
                y=degradation_df['capacity_pct'],
                mode='lines+markers',
                name='Capacity %',
                line=dict(color='#ff7f0e', width=2),
                marker=dict(size=4),
                fill='tozeroy'
            ),
            row=1, col=2
        )

        fig.update_xaxes(title_text="Year", row=1, col=1)
        fig.update_xaxes(title_text="Year", row=1, col=2)
        fig.update_yaxes(title_text="Energy (kWh)", row=1, col=1)
        fig.update_yaxes(title_text="Capacity (%)", row=1, col=2)

        fig.update_layout(
            title_text=title,
            height=400,
            showlegend=False
        )

        return fig

    @staticmethod
    def plot_uncertainty_ranges(
        p_values: Dict[str, float],
        title: str = "Generation Uncertainty (P-Values)"
    ) -> go.Figure:
        """
        Plot uncertainty ranges (P99, P90, P50, P10).

        Args:
            p_values: Dictionary with P-value keys
            title: Chart title

        Returns:
            Plotly figure
        """
        # Prepare data
        labels = ['P99\n(Very Conservative)', 'P90\n(Conservative)',
                 'P50\n(Expected)', 'P10\n(Optimistic)']
        values = [
            p_values.get('P99', 0),
            p_values.get('P90', 0),
            p_values.get('P50', 0),
            p_values.get('P10', 0)
        ]

        colors = ['#FF6B6B', '#FFA500', '#4ECDC4', '#95E1D3']

        fig = go.Figure(data=[
            go.Bar(
                x=labels,
                y=values,
                marker_color=colors,
                text=[f"{v:,.0f} kWh" for v in values],
                textposition='outside'
            )
        ])

        fig.update_layout(
            title=title,
            yaxis_title="Annual Energy (kWh)",
            height=400,
            showlegend=False
        )

        return fig

    @staticmethod
    def plot_performance_metrics(
        metrics: Dict[str, float],
        title: str = "Performance Metrics"
    ) -> go.Figure:
        """
        Plot key performance metrics as gauge charts.

        Args:
            metrics: Dictionary with performance metrics
            title: Chart title

        Returns:
            Plotly figure
        """
        fig = make_subplots(
            rows=1, cols=3,
            specs=[[{'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}]],
            subplot_titles=("Capacity Factor", "Performance Ratio", "Specific Yield")
        )

        # Capacity Factor
        fig.add_trace(
            go.Indicator(
                mode="gauge+number+delta",
                value=metrics.get('capacity_factor', 0),
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "%"},
                gauge={
                    'axis': {'range': [None, 30]},
                    'bar': {'color': "#1f77b4"},
                    'steps': [
                        {'range': [0, 15], 'color': "#FFE5E5"},
                        {'range': [15, 25], 'color': "#E5F5FF"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 20
                    }
                }
            ),
            row=1, col=1
        )

        # Performance Ratio
        fig.add_trace(
            go.Indicator(
                mode="gauge+number+delta",
                value=metrics.get('performance_ratio', 0),
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "%"},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "#2ca02c"},
                    'steps': [
                        {'range': [0, 70], 'color': "#FFE5E5"},
                        {'range': [70, 85], 'color': "#FFFACD"},
                        {'range': [85, 100], 'color': "#E5F5E5"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 75
                    }
                }
            ),
            row=1, col=2
        )

        # Specific Yield
        fig.add_trace(
            go.Indicator(
                mode="number+delta",
                value=metrics.get('specific_yield_kwh_kwp', 0),
                title={'text': "kWh/kWp"},
                domain={'x': [0, 1], 'y': [0, 1]}
            ),
            row=1, col=3
        )

        fig.update_layout(
            title_text=title,
            height=300
        )

        return fig

    @staticmethod
    def plot_irradiance_components(
        hourly_data: pd.DataFrame,
        sample_days: int = 7,
        title: str = "Irradiance Components (Sample Week)"
    ) -> go.Figure:
        """
        Plot irradiance components over time.

        Args:
            hourly_data: DataFrame with irradiance data
            sample_days: Number of days to plot
            title: Chart title

        Returns:
            Plotly figure
        """
        # Sample data
        sample_data = hourly_data.iloc[:sample_days * 24]

        fig = go.Figure()

        # GHI
        if 'ghi' in sample_data.columns:
            fig.add_trace(go.Scatter(
                x=sample_data.index if isinstance(sample_data.index, pd.DatetimeIndex) else sample_data['timestamp'],
                y=sample_data['ghi'],
                name='GHI',
                line=dict(color='#FFD700', width=1.5)
            ))

        # DNI
        if 'dni' in sample_data.columns:
            fig.add_trace(go.Scatter(
                x=sample_data.index if isinstance(sample_data.index, pd.DatetimeIndex) else sample_data['timestamp'],
                y=sample_data['dni'],
                name='DNI',
                line=dict(color='#FF6347', width=1.5)
            ))

        # DHI
        if 'dhi' in sample_data.columns:
            fig.add_trace(go.Scatter(
                x=sample_data.index if isinstance(sample_data.index, pd.DatetimeIndex) else sample_data['timestamp'],
                y=sample_data['dhi'],
                name='DHI',
                line=dict(color='#87CEEB', width=1.5)
            ))

        # POA
        if 'poa_global' in sample_data.columns:
            fig.add_trace(go.Scatter(
                x=sample_data.index if isinstance(sample_data.index, pd.DatetimeIndex) else sample_data['timestamp'],
                y=sample_data['poa_global'],
                name='POA',
                line=dict(color='#32CD32', width=2, dash='dash')
            ))

        fig.update_layout(
            title=title,
            xaxis_title="Time",
            yaxis_title="Irradiance (W/m²)",
            hovermode='x unified',
            height=400,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )

        return fig

    @staticmethod
    def plot_temperature_impact(
        hourly_data: pd.DataFrame,
        sample_days: int = 7,
        title: str = "Temperature Impact on Generation"
    ) -> go.Figure:
        """
        Plot cell temperature and its impact on generation.

        Args:
            hourly_data: DataFrame with temperature and power data
            sample_days: Number of days to plot
            title: Chart title

        Returns:
            Plotly figure
        """
        sample_data = hourly_data.iloc[:sample_days * 24]

        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=("Cell Temperature", "Power Output"),
            vertical_spacing=0.15
        )

        # Temperature
        if 'temp_cell' in sample_data.columns:
            fig.add_trace(
                go.Scatter(
                    x=sample_data.index if isinstance(sample_data.index, pd.DatetimeIndex) else sample_data['timestamp'],
                    y=sample_data['temp_cell'],
                    name='Cell Temp',
                    line=dict(color='#FF6347', width=2),
                    fill='tozeroy'
                ),
                row=1, col=1
            )

        if 'temp_air' in sample_data.columns:
            fig.add_trace(
                go.Scatter(
                    x=sample_data.index if isinstance(sample_data.index, pd.DatetimeIndex) else sample_data['timestamp'],
                    y=sample_data['temp_air'],
                    name='Air Temp',
                    line=dict(color='#87CEEB', width=1.5, dash='dash')
                ),
                row=1, col=1
            )

        # Power
        if 'ac_power_kw' in sample_data.columns:
            fig.add_trace(
                go.Scatter(
                    x=sample_data.index if isinstance(sample_data.index, pd.DatetimeIndex) else sample_data['timestamp'],
                    y=sample_data['ac_power_kw'],
                    name='AC Power',
                    line=dict(color='#1f77b4', width=2),
                    fill='tozeroy'
                ),
                row=2, col=1
            )

        fig.update_xaxes(title_text="Time", row=2, col=1)
        fig.update_yaxes(title_text="Temperature (°C)", row=1, col=1)
        fig.update_yaxes(title_text="Power (kW)", row=2, col=1)

        fig.update_layout(
            title_text=title,
            height=600,
            hovermode='x unified'
        )

        return fig
