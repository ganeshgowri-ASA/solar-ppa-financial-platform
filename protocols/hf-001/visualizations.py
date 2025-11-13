"""
HF-001 Protocol - Visualization Module
Generate interactive plots for temperature, humidity, and test results
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List
import numpy as np
from datetime import datetime


class HF001Visualizer:
    """Create visualizations for HF-001 test data"""

    # Color scheme
    COLORS = {
        'temperature': '#FF6B35',  # Orange
        'humidity': '#004E89',     # Blue
        'target': '#2ECC71',       # Green
        'tolerance': 'rgba(46, 204, 113, 0.2)',  # Light green
        'warning': '#F39C12',      # Yellow
        'error': '#E74C3C'         # Red
    }

    def __init__(self):
        """Initialize visualizer"""
        pass

    def plot_cycle_profile(self, cycle_profile: Dict, show_tolerances: bool = True) -> go.Figure:
        """
        Plot theoretical cycle profile showing temperature and humidity targets

        Args:
            cycle_profile: Cycle profile dictionary
            show_tolerances: Show tolerance bands

        Returns:
            Plotly figure
        """
        steps = cycle_profile['cycle_steps']

        # Build time series
        time_points = [0]
        temp_points = [25]  # Start at ambient
        humid_points = [50]
        step_labels = ['Start']

        current_time = 0
        for step in steps:
            duration = step['duration_minutes']
            target_temp = step['target_temperature']
            target_humid = step['target_humidity']

            current_time += duration
            time_points.append(current_time)
            temp_points.append(target_temp)
            humid_points.append(target_humid)
            step_labels.append(step['step_name'].replace('_', ' ').title())

        # Create subplots
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Temperature Profile', 'Humidity Profile'),
            vertical_spacing=0.12,
            specs=[[{"secondary_y": False}], [{"secondary_y": False}]]
        )

        # Temperature trace
        fig.add_trace(
            go.Scatter(
                x=time_points,
                y=temp_points,
                mode='lines+markers',
                name='Target Temperature',
                line=dict(color=self.COLORS['temperature'], width=3),
                marker=dict(size=8),
                hovertemplate='Time: %{x} min<br>Temp: %{y}°C<extra></extra>'
            ),
            row=1, col=1
        )

        # Humidity trace
        fig.add_trace(
            go.Scatter(
                x=time_points,
                y=humid_points,
                mode='lines+markers',
                name='Target Humidity',
                line=dict(color=self.COLORS['humidity'], width=3),
                marker=dict(size=8),
                hovertemplate='Time: %{x} min<br>Humidity: %{y}%<extra></extra>'
            ),
            row=2, col=1
        )

        # Add tolerance bands if requested
        if show_tolerances:
            temp_upper = [t + 2 for t in temp_points]
            temp_lower = [t - 2 for t in temp_points]

            fig.add_trace(
                go.Scatter(
                    x=time_points + time_points[::-1],
                    y=temp_upper + temp_lower[::-1],
                    fill='toself',
                    fillcolor=self.COLORS['tolerance'],
                    line=dict(width=0),
                    name='Temperature Tolerance (±2°C)',
                    showlegend=True,
                    hoverinfo='skip'
                ),
                row=1, col=1
            )

        # Update layout
        fig.update_xaxes(title_text="Time (minutes)", row=2, col=1)
        fig.update_xaxes(title_text="Time (minutes)", row=1, col=1)
        fig.update_yaxes(title_text="Temperature (°C)", row=1, col=1)
        fig.update_yaxes(title_text="Relative Humidity (%)", row=2, col=1)

        fig.update_layout(
            height=700,
            title_text="HF-001 Cycle Profile (IEC 61215 MQT12)",
            showlegend=True,
            hovermode='x unified',
            template='plotly_white'
        )

        return fig

    def plot_cycle_measurements(self, cycle_data: Dict) -> go.Figure:
        """
        Plot actual measurements from a test cycle

        Args:
            cycle_data: Cycle data with measurements

        Returns:
            Plotly figure
        """
        measurements = cycle_data.get('measurements', [])

        if not measurements:
            return self._create_empty_plot("No measurement data available")

        # Extract data
        df = pd.DataFrame(measurements)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['elapsed_minutes'] = (df['timestamp'] - df['timestamp'].iloc[0]).dt.total_seconds() / 60

        # Create subplots
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=(
                f'Cycle {cycle_data.get("cycle_number")} - Temperature',
                f'Cycle {cycle_data.get("cycle_number")} - Humidity'
            ),
            vertical_spacing=0.12
        )

        # Temperature trace
        fig.add_trace(
            go.Scatter(
                x=df['elapsed_minutes'],
                y=df['temperature'],
                mode='lines',
                name='Measured Temperature',
                line=dict(color=self.COLORS['temperature'], width=2),
                hovertemplate='Time: %{x:.1f} min<br>Temp: %{y:.2f}°C<extra></extra>'
            ),
            row=1, col=1
        )

        # Humidity trace
        fig.add_trace(
            go.Scatter(
                x=df['elapsed_minutes'],
                y=df['humidity'],
                mode='lines',
                name='Measured Humidity',
                line=dict(color=self.COLORS['humidity'], width=2),
                hovertemplate='Time: %{x:.1f} min<br>Humidity: %{y:.2f}%<extra></extra>'
            ),
            row=2, col=1
        )

        # Update layout
        fig.update_xaxes(title_text="Elapsed Time (minutes)", row=2, col=1)
        fig.update_xaxes(title_text="Elapsed Time (minutes)", row=1, col=1)
        fig.update_yaxes(title_text="Temperature (°C)", row=1, col=1)
        fig.update_yaxes(title_text="Relative Humidity (%)", row=2, col=1)

        fig.update_layout(
            height=700,
            showlegend=True,
            hovermode='x unified',
            template='plotly_white'
        )

        return fig

    def plot_all_cycles(self, test_data: Dict) -> go.Figure:
        """
        Plot all cycles in a single view for comparison

        Args:
            test_data: Complete test data with all cycles

        Returns:
            Plotly figure
        """
        cycles = test_data.get('cycles', [])

        if not cycles:
            return self._create_empty_plot("No cycle data available")

        # Create subplots
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Temperature - All Cycles', 'Humidity - All Cycles'),
            vertical_spacing=0.12
        )

        # Color palette for cycles
        colors = self._generate_color_palette(len(cycles))

        for idx, cycle in enumerate(cycles):
            measurements = cycle.get('measurements', [])
            if not measurements:
                continue

            df = pd.DataFrame(measurements)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['elapsed_minutes'] = (df['timestamp'] - df['timestamp'].iloc[0]).dt.total_seconds() / 60

            cycle_num = cycle.get('cycle_number', idx + 1)

            # Temperature
            fig.add_trace(
                go.Scatter(
                    x=df['elapsed_minutes'],
                    y=df['temperature'],
                    mode='lines',
                    name=f'Cycle {cycle_num}',
                    line=dict(color=colors[idx], width=2),
                    legendgroup=f'cycle{cycle_num}',
                    hovertemplate=f'Cycle {cycle_num}<br>Time: %{{x:.1f}} min<br>Temp: %{{y:.2f}}°C<extra></extra>'
                ),
                row=1, col=1
            )

            # Humidity
            fig.add_trace(
                go.Scatter(
                    x=df['elapsed_minutes'],
                    y=df['humidity'],
                    mode='lines',
                    name=f'Cycle {cycle_num}',
                    line=dict(color=colors[idx], width=2),
                    legendgroup=f'cycle{cycle_num}',
                    showlegend=False,
                    hovertemplate=f'Cycle {cycle_num}<br>Time: %{{x:.1f}} min<br>Humidity: %{{y:.2f}}%<extra></extra>'
                ),
                row=2, col=1
            )

        # Update layout
        fig.update_xaxes(title_text="Elapsed Time (minutes)", row=2, col=1)
        fig.update_xaxes(title_text="Elapsed Time (minutes)", row=1, col=1)
        fig.update_yaxes(title_text="Temperature (°C)", row=1, col=1)
        fig.update_yaxes(title_text="Relative Humidity (%)", row=2, col=1)

        fig.update_layout(
            height=700,
            title_text=f"All Cycles Overview - Test {test_data.get('test_id', 'Unknown')}",
            showlegend=True,
            hovermode='closest',
            template='plotly_white'
        )

        return fig

    def plot_power_degradation(self, test_data: Dict) -> go.Figure:
        """
        Plot power degradation over test cycles

        Args:
            test_data: Complete test data

        Returns:
            Plotly figure
        """
        pre_test = test_data.get('pre_test_inspection', {})
        post_test = test_data.get('post_test_inspection', {})

        pre_pmax = pre_test.get('electrical_parameters', {}).get('pmax', 0)
        post_pmax = post_test.get('electrical_parameters', {}).get('pmax', 0)

        if pre_pmax == 0:
            return self._create_empty_plot("No electrical parameter data available")

        degradation = ((pre_pmax - post_pmax) / pre_pmax) * 100

        # Create bar chart
        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=['Pre-Test', 'Post-Test'],
            y=[pre_pmax, post_pmax],
            marker_color=[self.COLORS['target'], self.COLORS['temperature']],
            text=[f'{pre_pmax:.2f} W', f'{post_pmax:.2f} W'],
            textposition='auto',
            hovertemplate='%{x}<br>Power: %{y:.2f} W<extra></extra>'
        ))

        # Add degradation reference line (95% of pre-test = 5% degradation limit)
        limit_power = pre_pmax * 0.95
        fig.add_hline(
            y=limit_power,
            line_dash="dash",
            line_color=self.COLORS['warning'],
            annotation_text=f"IEC 61215 Limit (5% degradation): {limit_power:.2f} W",
            annotation_position="top left"
        )

        fig.update_layout(
            title=f"Power Output Comparison<br><sub>Degradation: {degradation:.2f}%</sub>",
            yaxis_title="Maximum Power (W)",
            height=500,
            showlegend=False,
            template='plotly_white'
        )

        return fig

    def plot_electrical_parameters(self, pre_test: Dict, post_test: Dict) -> go.Figure:
        """
        Compare pre-test and post-test electrical parameters

        Args:
            pre_test: Pre-test inspection data
            post_test: Post-test inspection data

        Returns:
            Plotly figure
        """
        pre_params = pre_test.get('electrical_parameters', {})
        post_params = post_test.get('electrical_parameters', {})

        parameters = ['voc', 'isc', 'vmp', 'imp', 'pmax']
        labels = ['Voc (V)', 'Isc (A)', 'Vmp (V)', 'Imp (A)', 'Pmax (W)']

        pre_values = [pre_params.get(p, 0) for p in parameters]
        post_values = [post_params.get(p, 0) for p in parameters]

        # Calculate degradation for each parameter
        degradations = []
        for pre, post in zip(pre_values, post_values):
            if pre > 0:
                deg = ((pre - post) / pre) * 100
                degradations.append(deg)
            else:
                degradations.append(0)

        fig = go.Figure()

        # Pre-test bars
        fig.add_trace(go.Bar(
            name='Pre-Test',
            x=labels,
            y=pre_values,
            marker_color=self.COLORS['target'],
            text=[f'{v:.2f}' for v in pre_values],
            textposition='auto',
            hovertemplate='Pre-Test<br>%{x}: %{y:.2f}<extra></extra>'
        ))

        # Post-test bars
        fig.add_trace(go.Bar(
            name='Post-Test',
            x=labels,
            y=post_values,
            marker_color=self.COLORS['temperature'],
            text=[f'{v:.2f} ({d:+.2f}%)' for v, d in zip(post_values, degradations)],
            textposition='auto',
            hovertemplate='Post-Test<br>%{x}: %{y:.2f}<extra></extra>'
        ))

        fig.update_layout(
            title="Electrical Parameters: Pre-Test vs Post-Test",
            yaxis_title="Value",
            barmode='group',
            height=500,
            template='plotly_white',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )

        return fig

    def plot_test_summary_dashboard(self, test_data: Dict) -> go.Figure:
        """
        Create comprehensive dashboard with all key metrics

        Args:
            test_data: Complete test data

        Returns:
            Plotly figure with subplots
        """
        # This creates a 2x2 dashboard layout
        from plotly.subplots import make_subplots

        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=(
                'Cycles Completion Status',
                'Temperature Range by Cycle',
                'Humidity Range by Cycle',
                'Power Degradation'
            ),
            specs=[
                [{"type": "pie"}, {"type": "box"}],
                [{"type": "box"}, {"type": "indicator"}]
            ],
            vertical_spacing=0.15,
            horizontal_spacing=0.15
        )

        cycles = test_data.get('cycles', [])

        # 1. Cycle completion pie chart
        completed = sum(1 for c in cycles if c.get('status') == 'completed')
        in_progress = sum(1 for c in cycles if c.get('status') == 'in_progress')
        failed = sum(1 for c in cycles if c.get('status') in ['failed', 'aborted'])

        fig.add_trace(
            go.Pie(
                labels=['Completed', 'In Progress', 'Failed'],
                values=[completed, in_progress, failed],
                marker=dict(colors=[self.COLORS['target'], self.COLORS['warning'], self.COLORS['error']]),
                hovertemplate='%{label}: %{value}<extra></extra>'
            ),
            row=1, col=1
        )

        # 2. & 3. Temperature and humidity box plots by cycle
        for cycle in cycles:
            measurements = cycle.get('measurements', [])
            if measurements:
                df = pd.DataFrame(measurements)
                cycle_num = str(cycle.get('cycle_number', 'Unknown'))

                fig.add_trace(
                    go.Box(
                        y=df['temperature'],
                        name=f'Cycle {cycle_num}',
                        marker_color=self.COLORS['temperature'],
                        showlegend=False
                    ),
                    row=1, col=2
                )

                fig.add_trace(
                    go.Box(
                        y=df['humidity'],
                        name=f'Cycle {cycle_num}',
                        marker_color=self.COLORS['humidity'],
                        showlegend=False
                    ),
                    row=2, col=1
                )

        # 4. Power degradation indicator
        pre_test = test_data.get('pre_test_inspection', {})
        post_test = test_data.get('post_test_inspection', {})
        pre_pmax = pre_test.get('electrical_parameters', {}).get('pmax', 0)
        post_pmax = post_test.get('electrical_parameters', {}).get('pmax', 0)

        if pre_pmax > 0:
            degradation = ((pre_pmax - post_pmax) / pre_pmax) * 100
        else:
            degradation = 0

        fig.add_trace(
            go.Indicator(
                mode="gauge+number+delta",
                value=degradation,
                delta={'reference': 5, 'position': "top"},
                title={'text': "Power Degradation (%)"},
                gauge={
                    'axis': {'range': [0, 10]},
                    'bar': {'color': self.COLORS['temperature']},
                    'steps': [
                        {'range': [0, 5], 'color': self.COLORS['target']},
                        {'range': [5, 8], 'color': self.COLORS['warning']},
                        {'range': [8, 10], 'color': self.COLORS['error']}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 5
                    }
                }
            ),
            row=2, col=2
        )

        # Update layout
        fig.update_yaxes(title_text="Temperature (°C)", row=1, col=2)
        fig.update_yaxes(title_text="Humidity (%)", row=2, col=1)

        fig.update_layout(
            height=800,
            title_text=f"Test Summary Dashboard - {test_data.get('test_id', 'Unknown')}",
            showlegend=False,
            template='plotly_white'
        )

        return fig

    @staticmethod
    def _generate_color_palette(n: int) -> List[str]:
        """Generate n distinct colors"""
        import colorsys

        colors = []
        for i in range(n):
            hue = i / n
            rgb = colorsys.hsv_to_rgb(hue, 0.7, 0.9)
            colors.append(f'rgb({int(rgb[0]*255)}, {int(rgb[1]*255)}, {int(rgb[2]*255)})')
        return colors

    @staticmethod
    def _create_empty_plot(message: str) -> go.Figure:
        """Create placeholder plot with message"""
        fig = go.Figure()
        fig.add_annotation(
            text=message,
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=16)
        )
        fig.update_layout(
            xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
            yaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
            height=400,
            template='plotly_white'
        )
        return fig
