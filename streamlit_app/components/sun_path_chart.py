"""
Sun Path Chart Component

Reusable component for displaying sun path diagrams in various formats.
Can be used across different pages of the Streamlit application.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from typing import Dict, List, Optional, Tuple
from datetime import datetime


class SunPathChart:
    """
    Component for creating various sun path visualizations.
    """

    def __init__(self, theme: str = 'plotly_white'):
        """
        Initialize sun path chart component.

        Args:
            theme: Plotly theme for charts
        """
        self.theme = theme

    def create_polar_chart(
        self,
        sun_path_data: pd.DataFrame,
        title: str = "Sun Path Diagram",
        show_markers: bool = True,
        marker_size: int = 4
    ) -> go.Figure:
        """
        Create polar sun path chart.

        Args:
            sun_path_data: DataFrame with 'azimuth' and 'elevation' columns
            title: Chart title
            show_markers: Whether to show markers on the path
            marker_size: Size of markers

        Returns:
            Plotly Figure object
        """
        # Convert elevation to zenith angle for polar plot
        zenith_angle = 90 - sun_path_data['elevation']

        # Create figure
        fig = go.Figure()

        # Determine mode
        mode = 'lines+markers' if show_markers else 'lines'

        # Add sun path
        fig.add_trace(go.Scatterpolar(
            r=zenith_angle,
            theta=sun_path_data['azimuth'],
            mode=mode,
            line=dict(color='orange', width=3),
            marker=dict(size=marker_size, color='gold'),
            name='Sun Path',
            hovertemplate='<b>Azimuth:</b> %{theta:.1f}°<br>' +
                         '<b>Elevation:</b> %{customdata:.1f}°<br>' +
                         '<extra></extra>',
            customdata=sun_path_data['elevation']
        ))

        # Update layout
        fig.update_layout(
            title=title,
            polar=dict(
                radialaxis=dict(
                    title='Zenith Angle (°)',
                    range=[0, 90],
                    tickmode='linear',
                    tick0=0,
                    dtick=15,
                    gridcolor='lightgray'
                ),
                angularaxis=dict(
                    title='Azimuth',
                    direction='clockwise',
                    rotation=90,  # Start from North
                    gridcolor='lightgray'
                )
            ),
            template=self.theme,
            showlegend=True
        )

        return fig

    def create_analemma_chart(
        self,
        seasonal_data: Dict[str, pd.DataFrame],
        title: str = "Analemma - Seasonal Sun Paths"
    ) -> go.Figure:
        """
        Create analemma chart showing seasonal sun paths.

        Args:
            seasonal_data: Dictionary mapping season/month name to sun path DataFrame
            title: Chart title

        Returns:
            Plotly Figure object
        """
        import plotly.express as px

        fig = go.Figure()

        colors = px.colors.qualitative.Set2

        for idx, (season, df) in enumerate(seasonal_data.items()):
            zenith_angle = 90 - df['elevation']

            fig.add_trace(go.Scatterpolar(
                r=zenith_angle,
                theta=df['azimuth'],
                mode='lines+markers',
                line=dict(color=colors[idx % len(colors)], width=2),
                marker=dict(size=3),
                name=season
            ))

        fig.update_layout(
            title=title,
            polar=dict(
                radialaxis=dict(
                    title='Zenith Angle (°)',
                    range=[0, 90],
                    tickmode='linear',
                    tick0=0,
                    dtick=15
                ),
                angularaxis=dict(
                    direction='clockwise',
                    rotation=90
                )
            ),
            template=self.theme
        )

        return fig

    def create_elevation_vs_time_chart(
        self,
        sun_path_data: pd.DataFrame,
        title: str = "Sun Elevation vs Time"
    ) -> go.Figure:
        """
        Create chart showing sun elevation over time.

        Args:
            sun_path_data: DataFrame with 'timestamp' and 'elevation' columns
            title: Chart title

        Returns:
            Plotly Figure object
        """
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=sun_path_data['timestamp'],
            y=sun_path_data['elevation'],
            mode='lines',
            line=dict(color='orange', width=2),
            fill='tozeroy',
            fillcolor='rgba(255, 165, 0, 0.2)',
            name='Sun Elevation'
        ))

        # Add horizontal line at 0
        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color="gray",
            annotation_text="Horizon"
        )

        fig.update_layout(
            title=title,
            xaxis_title='Time',
            yaxis_title='Elevation (°)',
            template=self.theme,
            hovermode='x unified'
        )

        return fig

    def create_azimuth_vs_time_chart(
        self,
        sun_path_data: pd.DataFrame,
        title: str = "Sun Azimuth vs Time"
    ) -> go.Figure:
        """
        Create chart showing sun azimuth over time.

        Args:
            sun_path_data: DataFrame with 'timestamp' and 'azimuth' columns
            title: Chart title

        Returns:
            Plotly Figure object
        """
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=sun_path_data['timestamp'],
            y=sun_path_data['azimuth'],
            mode='lines+markers',
            line=dict(color='blue', width=2),
            marker=dict(size=4),
            name='Sun Azimuth'
        ))

        # Add reference lines for cardinal directions
        directions = {
            0: 'North',
            90: 'East',
            180: 'South',
            270: 'West'
        }

        for angle, direction in directions.items():
            fig.add_hline(
                y=angle,
                line_dash="dash",
                line_color="lightgray",
                annotation_text=direction,
                annotation_position="right"
            )

        fig.update_layout(
            title=title,
            xaxis_title='Time',
            yaxis_title='Azimuth (°)',
            yaxis=dict(range=[0, 360]),
            template=self.theme,
            hovermode='x unified'
        )

        return fig

    def create_sun_position_heatmap(
        self,
        sun_path_data: pd.DataFrame,
        title: str = "Sun Position Heatmap (Hour x Day)"
    ) -> go.Figure:
        """
        Create heatmap showing sun elevation by hour and day.

        Args:
            sun_path_data: DataFrame with 'timestamp' and 'elevation' columns
            title: Chart title

        Returns:
            Plotly Figure object
        """
        # Extract hour and date
        df = sun_path_data.copy()
        df['hour'] = pd.to_datetime(df['timestamp']).dt.hour
        df['date'] = pd.to_datetime(df['timestamp']).dt.date

        # Create pivot table
        pivot = df.pivot_table(
            values='elevation',
            index='date',
            columns='hour',
            aggfunc='mean'
        )

        fig = go.Figure(data=go.Heatmap(
            z=pivot.values,
            x=pivot.columns,
            y=[str(d) for d in pivot.index],
            colorscale='YlOrRd',
            colorbar=dict(title='Elevation (°)')
        ))

        fig.update_layout(
            title=title,
            xaxis_title='Hour of Day',
            yaxis_title='Date',
            template=self.theme
        )

        return fig

    def create_3d_sun_path(
        self,
        sun_path_data: pd.DataFrame,
        title: str = "3D Sun Path"
    ) -> go.Figure:
        """
        Create 3D sun path visualization on unit sphere.

        Args:
            sun_path_data: DataFrame with 'azimuth' and 'elevation' columns
            title: Chart title

        Returns:
            Plotly Figure object
        """
        # Convert to Cartesian coordinates
        azimuth_rad = np.radians(sun_path_data['azimuth'])
        elevation_rad = np.radians(sun_path_data['elevation'])

        x = np.cos(elevation_rad) * np.sin(azimuth_rad)
        y = np.cos(elevation_rad) * np.cos(azimuth_rad)
        z = np.sin(elevation_rad)

        # Color by time if timestamp available
        if 'timestamp' in sun_path_data.columns:
            hours = pd.to_datetime(sun_path_data['timestamp']).dt.hour
            color = hours
            colorbar_title = 'Hour'
        else:
            color = sun_path_data['elevation']
            colorbar_title = 'Elevation (°)'

        fig = go.Figure()

        # Add sun path
        fig.add_trace(go.Scatter3d(
            x=x,
            y=y,
            z=z,
            mode='lines+markers',
            marker=dict(
                size=5,
                color=color,
                colorscale='Viridis',
                colorbar=dict(title=colorbar_title),
                showscale=True
            ),
            line=dict(color='orange', width=3),
            name='Sun Path'
        ))

        # Add horizon plane
        theta = np.linspace(0, 2*np.pi, 100)
        horizon_x = np.cos(theta)
        horizon_y = np.sin(theta)
        horizon_z = np.zeros_like(theta)

        fig.add_trace(go.Scatter3d(
            x=horizon_x,
            y=horizon_y,
            z=horizon_z,
            mode='lines',
            line=dict(color='gray', width=2, dash='dash'),
            name='Horizon'
        ))

        # Add cardinal direction markers
        directions = {
            'N': (0, 1, 0),
            'E': (1, 0, 0),
            'S': (0, -1, 0),
            'W': (-1, 0, 0)
        }

        for dir_name, (dx, dy, dz) in directions.items():
            fig.add_trace(go.Scatter3d(
                x=[dx * 1.2],
                y=[dy * 1.2],
                z=[dz],
                mode='markers+text',
                marker=dict(size=8, color='red'),
                text=[dir_name],
                textposition='top center',
                showlegend=False
            ))

        fig.update_layout(
            title=title,
            scene=dict(
                xaxis_title='East-West',
                yaxis_title='North-South',
                zaxis_title='Elevation',
                aspectmode='cube',
                camera=dict(
                    eye=dict(x=1.5, y=1.5, z=1.5)
                )
            ),
            template=self.theme
        )

        return fig

    def create_solar_window_chart(
        self,
        sun_path_data: pd.DataFrame,
        obstruction_angles: Optional[List[Tuple[float, float]]] = None,
        title: str = "Solar Window Analysis"
    ) -> go.Figure:
        """
        Create solar window chart showing available sunlight vs obstructions.

        Args:
            sun_path_data: DataFrame with 'azimuth' and 'elevation' columns
            obstruction_angles: List of (azimuth, elevation) tuples for obstructions
            title: Chart title

        Returns:
            Plotly Figure object
        """
        zenith_angle = 90 - sun_path_data['elevation']

        fig = go.Figure()

        # Add sun path
        fig.add_trace(go.Scatterpolar(
            r=zenith_angle,
            theta=sun_path_data['azimuth'],
            mode='lines',
            line=dict(color='orange', width=3),
            name='Sun Path',
            fill='toself',
            fillcolor='rgba(255, 165, 0, 0.2)'
        ))

        # Add obstructions if provided
        if obstruction_angles:
            obs_azimuths = [obs[0] for obs in obstruction_angles]
            obs_elevations = [obs[1] for obs in obstruction_angles]
            obs_zenith = [90 - e for e in obs_elevations]

            fig.add_trace(go.Scatterpolar(
                r=obs_zenith,
                theta=obs_azimuths,
                mode='lines',
                line=dict(color='red', width=2),
                name='Obstructions',
                fill='tonext',
                fillcolor='rgba(255, 0, 0, 0.3)'
            ))

        fig.update_layout(
            title=title,
            polar=dict(
                radialaxis=dict(
                    title='Zenith Angle (°)',
                    range=[0, 90],
                    gridcolor='lightgray'
                ),
                angularaxis=dict(
                    direction='clockwise',
                    rotation=90,
                    gridcolor='lightgray'
                )
            ),
            template=self.theme
        )

        return fig

    def display_sun_position_metrics(
        self,
        sun_path_data: pd.DataFrame
    ) -> Dict[str, any]:
        """
        Calculate and return key metrics from sun path data.

        Args:
            sun_path_data: DataFrame with sun path data

        Returns:
            Dictionary with metrics
        """
        metrics = {
            'max_elevation': sun_path_data['elevation'].max(),
            'min_elevation': sun_path_data['elevation'].min(),
            'avg_elevation': sun_path_data['elevation'].mean(),
            'total_daylight_hours': len(sun_path_data) * (
                pd.to_datetime(sun_path_data['timestamp']).diff().dt.total_seconds().median() / 3600
                if len(sun_path_data) > 1 else 0
            ),
            'azimuth_range': (
                sun_path_data['azimuth'].min(),
                sun_path_data['azimuth'].max()
            )
        }

        return metrics


def render_sun_path_widget(
    sun_path_data: pd.DataFrame,
    chart_type: str = 'polar',
    seasonal_data: Optional[Dict[str, pd.DataFrame]] = None
):
    """
    Streamlit widget for rendering sun path charts.

    Args:
        sun_path_data: DataFrame with sun path data
        chart_type: Type of chart ('polar', '3d', 'elevation', 'azimuth', 'heatmap')
        seasonal_data: Optional seasonal data for analemma chart
    """
    chart_component = SunPathChart()

    if chart_type == 'polar':
        fig = chart_component.create_polar_chart(sun_path_data)
    elif chart_type == '3d':
        fig = chart_component.create_3d_sun_path(sun_path_data)
    elif chart_type == 'elevation':
        fig = chart_component.create_elevation_vs_time_chart(sun_path_data)
    elif chart_type == 'azimuth':
        fig = chart_component.create_azimuth_vs_time_chart(sun_path_data)
    elif chart_type == 'heatmap':
        fig = chart_component.create_sun_position_heatmap(sun_path_data)
    elif chart_type == 'analemma' and seasonal_data:
        fig = chart_component.create_analemma_chart(seasonal_data)
    else:
        st.error(f"Unknown chart type: {chart_type}")
        return

    st.plotly_chart(fig, use_container_width=True)

    # Display metrics
    metrics = chart_component.display_sun_position_metrics(sun_path_data)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Max Elevation", f"{metrics['max_elevation']:.1f}°")
    with col2:
        st.metric("Min Elevation", f"{metrics['min_elevation']:.1f}°")
    with col3:
        st.metric("Avg Elevation", f"{metrics['avg_elevation']:.1f}°")
    with col4:
        st.metric("Daylight Hours", f"{metrics['total_daylight_hours']:.1f}h")
