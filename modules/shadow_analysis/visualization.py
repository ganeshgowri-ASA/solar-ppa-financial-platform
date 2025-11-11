"""Shadow visualization using Plotly."""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from typing import Optional, Dict, Any


class ShadowVisualizer:
    """Create 3D visualizations for shadow analysis."""

    def __init__(self):
        """Initialize visualizer."""
        self.fig = None

    def create_sun_path_3d(self, sun_path_data: pd.DataFrame) -> go.Figure:
        """
        Create 3D sun path visualization.

        Args:
            sun_path_data: DataFrame with solar position data

        Returns:
            Plotly figure
        """
        fig = go.Figure()

        # Filter for daytime (elevation > 0)
        daytime = sun_path_data[sun_path_data['elevation'] > 0].copy()

        # Convert to Cartesian coordinates
        daytime['x'] = np.cos(np.radians(daytime['elevation'])) * \
                      np.sin(np.radians(daytime['azimuth']))
        daytime['y'] = np.cos(np.radians(daytime['elevation'])) * \
                      np.cos(np.radians(daytime['azimuth']))
        daytime['z'] = np.sin(np.radians(daytime['elevation']))

        # Group by date/season if available
        if 'season' in daytime.columns:
            for season in daytime['season'].unique():
                season_data = daytime[daytime['season'] == season]
                fig.add_trace(go.Scatter3d(
                    x=season_data['x'],
                    y=season_data['y'],
                    z=season_data['z'],
                    mode='lines',
                    name=season,
                    line=dict(width=3)
                ))
        else:
            fig.add_trace(go.Scatter3d(
                x=daytime['x'],
                y=daytime['y'],
                z=daytime['z'],
                mode='lines',
                name='Sun Path'
            ))

        fig.update_layout(
            title='3D Sun Path Diagram',
            scene=dict(
                xaxis_title='East-West',
                yaxis_title='North-South',
                zaxis_title='Elevation',
                aspectmode='cube'
            ),
            height=600
        )

        return fig

    def create_shadow_heatmap(
        self,
        hourly_data: pd.DataFrame
    ) -> go.Figure:
        """
        Create shadow heatmap.

        Args:
            hourly_data: Hourly shadow analysis data

        Returns:
            Plotly figure
        """
        fig = px.density_heatmap(
            hourly_data,
            x='hour',
            y='elevation',
            z='is_shaded',
            title='Shadow Pattern Heatmap',
            labels={'hour': 'Hour of Day', 'elevation': 'Sun Elevation (°)'}
        )

        return fig

    def create_polar_sun_path(
        self,
        sun_path_data: pd.DataFrame
    ) -> go.Figure:
        """Create polar sun path diagram."""
        daytime = sun_path_data[sun_path_data['elevation'] > 0]

        fig = go.Figure()

        if 'season' in daytime.columns:
            for season in daytime['season'].unique():
                season_data = daytime[daytime['season'] == season]
                fig.add_trace(go.Scatterpolar(
                    r=90 - season_data['elevation'],
                    theta=season_data['azimuth'],
                    mode='lines',
                    name=season
                ))
        else:
            fig.add_trace(go.Scatterpolar(
                r=90 - daytime['elevation'],
                theta=daytime['azimuth'],
                mode='lines'
            ))

        fig.update_layout(
            polar=dict(
                radialaxis=dict(range=[0, 90], direction='clockwise'),
                angularaxis=dict(direction='clockwise')
            ),
            title='Polar Sun Path Diagram'
        )

        return fig
