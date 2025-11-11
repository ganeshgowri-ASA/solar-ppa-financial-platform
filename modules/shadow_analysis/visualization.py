"""
Shadow Analysis Visualization with Plotly

Provides interactive 3D visualizations for shadow analysis including:
- 3D building and shadow models
- Sun path diagrams
- Shadow animation
- Heatmaps and time series charts
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, List, Optional, Tuple, Union
from datetime import datetime
import geopandas as gpd
from shapely.geometry import Polygon


class ShadowVisualization:
    """
    Create interactive visualizations for shadow analysis using Plotly.
    """

    def __init__(self, theme: str = 'plotly_white'):
        """
        Initialize visualization settings.

        Args:
            theme: Plotly theme ('plotly', 'plotly_white', 'plotly_dark', etc.)
        """
        self.theme = theme

    def plot_3d_buildings_and_shadows(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        shadow_gdf: Optional[gpd.GeoDataFrame] = None,
        pv_area: Optional[Polygon] = None,
        height_column: str = 'height',
        title: str = '3D Buildings and Shadows'
    ) -> go.Figure:
        """
        Create 3D visualization of buildings and their shadows.

        Args:
            buildings_gdf: GeoDataFrame with building footprints and heights
            shadow_gdf: Optional GeoDataFrame with shadow polygons
            pv_area: Optional PV area polygon
            height_column: Column name containing building heights
            title: Plot title

        Returns:
            Plotly Figure object
        """
        fig = go.Figure()

        # Add buildings
        for idx, row in buildings_gdf.iterrows():
            coords = list(row.geometry.exterior.coords)
            x_coords = [c[0] for c in coords]
            y_coords = [c[1] for c in coords]
            height = row[height_column]

            # Building footprint (base)
            fig.add_trace(go.Scatter3d(
                x=x_coords,
                y=y_coords,
                z=[0] * len(x_coords),
                mode='lines',
                line=dict(color='gray', width=2),
                name=f'Building {idx}',
                showlegend=False
            ))

            # Building top
            fig.add_trace(go.Scatter3d(
                x=x_coords,
                y=y_coords,
                z=[height] * len(x_coords),
                mode='lines',
                line=dict(color='darkgray', width=2),
                name=f'Building {idx} top',
                showlegend=False
            ))

            # Building walls (connect base to top)
            for i in range(len(x_coords) - 1):
                fig.add_trace(go.Scatter3d(
                    x=[x_coords[i], x_coords[i]],
                    y=[y_coords[i], y_coords[i]],
                    z=[0, height],
                    mode='lines',
                    line=dict(color='lightgray', width=1),
                    showlegend=False
                ))

        # Add shadows if provided
        if shadow_gdf is not None and len(shadow_gdf) > 0:
            for idx, row in shadow_gdf.iterrows():
                if row.geometry is not None and not row.geometry.is_empty:
                    coords = list(row.geometry.exterior.coords)
                    x_coords = [c[0] for c in coords]
                    y_coords = [c[1] for c in coords]

                    fig.add_trace(go.Scatter3d(
                        x=x_coords,
                        y=y_coords,
                        z=[0.01] * len(x_coords),  # Slightly above ground
                        mode='lines',
                        fill='toself',
                        line=dict(color='rgba(0,0,0,0.3)', width=1),
                        name='Shadow',
                        showlegend=False
                    ))

        # Add PV area if provided
        if pv_area is not None:
            coords = list(pv_area.exterior.coords)
            x_coords = [c[0] for c in coords]
            y_coords = [c[1] for c in coords]

            fig.add_trace(go.Scatter3d(
                x=x_coords,
                y=y_coords,
                z=[0] * len(x_coords),
                mode='lines',
                fill='toself',
                line=dict(color='yellow', width=3),
                name='PV Area',
                fillcolor='rgba(255, 215, 0, 0.2)'
            ))

        # Update layout
        fig.update_layout(
            title=title,
            scene=dict(
                xaxis_title='X (m)',
                yaxis_title='Y (m)',
                zaxis_title='Height (m)',
                aspectmode='data'
            ),
            template=self.theme,
            showlegend=True
        )

        return fig

    def plot_sun_path_3d(
        self,
        sun_path_df: pd.DataFrame,
        title: str = 'Sun Path Diagram (3D)'
    ) -> go.Figure:
        """
        Create 3D sun path visualization.

        Args:
            sun_path_df: DataFrame with sun path data
            title: Plot title

        Returns:
            Plotly Figure object
        """
        # Convert to Cartesian coordinates for 3D plotting
        azimuth_rad = np.radians(sun_path_df['azimuth'])
        elevation_rad = np.radians(sun_path_df['elevation'])

        # Convert to Cartesian (using unit sphere)
        x = np.cos(elevation_rad) * np.sin(azimuth_rad)
        y = np.cos(elevation_rad) * np.cos(azimuth_rad)
        z = np.sin(elevation_rad)

        # Extract hour for coloring
        hours = pd.to_datetime(sun_path_df['timestamp']).dt.hour

        fig = go.Figure()

        # Add sun path
        fig.add_trace(go.Scatter3d(
            x=x,
            y=y,
            z=z,
            mode='lines+markers',
            marker=dict(
                size=5,
                color=hours,
                colorscale='Viridis',
                colorbar=dict(title='Hour of Day'),
                showscale=True
            ),
            line=dict(color='orange', width=3),
            name='Sun Path',
            text=[t.strftime('%H:%M') for t in pd.to_datetime(sun_path_df['timestamp'])],
            hovertemplate='<b>Time:</b> %{text}<br><b>Elevation:</b> %{customdata[0]:.1f}°<br><b>Azimuth:</b> %{customdata[1]:.1f}°',
            customdata=np.column_stack((sun_path_df['elevation'], sun_path_df['azimuth']))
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
            name='Horizon',
            showlegend=True
        ))

        # Update layout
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

    def plot_sun_path_polar(
        self,
        seasonal_sun_paths: Dict[str, pd.DataFrame],
        title: str = 'Seasonal Sun Paths (Polar)'
    ) -> go.Figure:
        """
        Create polar sun path diagram for multiple seasons.

        Args:
            seasonal_sun_paths: Dictionary mapping season name to sun path DataFrame
            title: Plot title

        Returns:
            Plotly Figure object
        """
        fig = go.Figure()

        colors = px.colors.qualitative.Set2

        for idx, (season, df) in enumerate(seasonal_sun_paths.items()):
            # Convert azimuth to radians (0° = North)
            azimuth_rad = np.radians(df['azimuth'])

            fig.add_trace(go.Scatterpolar(
                r=90 - df['elevation'],  # Convert elevation to zenith angle
                theta=df['azimuth'],
                mode='lines+markers',
                name=season,
                line=dict(color=colors[idx % len(colors)], width=2),
                marker=dict(size=4)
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
                    dtick=15
                ),
                angularaxis=dict(
                    title='Azimuth',
                    direction='clockwise',
                    rotation=90  # Start from North
                )
            ),
            template=self.theme,
            showlegend=True
        )

        return fig

    def plot_hourly_shadow_analysis(
        self,
        hourly_analysis_df: pd.DataFrame,
        title: str = 'Hourly Shadow Analysis'
    ) -> go.Figure:
        """
        Plot hourly shadow percentage over time.

        Args:
            hourly_analysis_df: DataFrame from analyze_hourly_shadows()
            title: Plot title

        Returns:
            Plotly Figure object
        """
        fig = go.Figure()

        # Add shaded percentage
        fig.add_trace(go.Scatter(
            x=hourly_analysis_df['timestamp'],
            y=hourly_analysis_df['shaded_percentage'],
            mode='lines+markers',
            name='Shaded %',
            line=dict(color='darkblue', width=2),
            fill='tozeroy',
            fillcolor='rgba(0, 0, 139, 0.2)'
        ))

        # Add shadow-free percentage
        fig.add_trace(go.Scatter(
            x=hourly_analysis_df['timestamp'],
            y=hourly_analysis_df['shadow_free_percentage'],
            mode='lines',
            name='Shadow-Free %',
            line=dict(color='orange', width=2, dash='dash')
        ))

        # Update layout
        fig.update_layout(
            title=title,
            xaxis_title='Time',
            yaxis_title='Percentage (%)',
            template=self.theme,
            hovermode='x unified',
            yaxis=dict(range=[0, 100])
        )

        return fig

    def plot_shadow_heatmap(
        self,
        shadow_matrix: pd.DataFrame,
        title: str = 'Shadow Heatmap (Hour x Day)'
    ) -> go.Figure:
        """
        Create heatmap showing shadow patterns by hour and day.

        Args:
            shadow_matrix: Pivot table with hours as columns, days as rows
            title: Plot title

        Returns:
            Plotly Figure object
        """
        fig = go.Figure(data=go.Heatmap(
            z=shadow_matrix.values,
            x=shadow_matrix.columns,
            y=[str(d) for d in shadow_matrix.index],
            colorscale='YlOrRd',
            colorbar=dict(title='Shading %')
        ))

        fig.update_layout(
            title=title,
            xaxis_title='Hour of Day',
            yaxis_title='Date',
            template=self.theme
        )

        return fig

    def plot_shadow_gradient_map(
        self,
        grid_gdf: gpd.GeoDataFrame,
        title: str = 'Shadow Frequency Gradient Map'
    ) -> go.Figure:
        """
        Visualize shadow frequency gradient across PV area.

        Args:
            grid_gdf: GeoDataFrame with grid cells and shadow frequency
            title: Plot title

        Returns:
            Plotly Figure object
        """
        fig = go.Figure()

        # Plot each grid cell with color based on shadow frequency
        for idx, row in grid_gdf.iterrows():
            coords = list(row.geometry.exterior.coords)
            x_coords = [c[0] for c in coords]
            y_coords = [c[1] for c in coords]

            fig.add_trace(go.Scatter(
                x=x_coords,
                y=y_coords,
                fill='toself',
                fillcolor=f'rgba({int(255 * row["shadow_frequency_pct"] / 100)}, 0, 0, 0.5)',
                line=dict(width=0),
                showlegend=False,
                hovertemplate=f'Shadow Frequency: {row["shadow_frequency_pct"]:.1f}%<extra></extra>'
            ))

        fig.update_layout(
            title=title,
            xaxis_title='X (m)',
            yaxis_title='Y (m)',
            template=self.theme,
            yaxis=dict(scaleanchor="x", scaleratio=1)
        )

        return fig

    def plot_seasonal_comparison(
        self,
        seasonal_stats: pd.DataFrame,
        title: str = 'Seasonal Shadow Comparison'
    ) -> go.Figure:
        """
        Compare shadow statistics across seasons.

        Args:
            seasonal_stats: DataFrame from calculate_seasonal_shading_pattern()
            title: Plot title

        Returns:
            Plotly Figure object
        """
        fig = go.Figure()

        # Average shading
        fig.add_trace(go.Bar(
            x=seasonal_stats['season'],
            y=seasonal_stats['avg_shading_pct'],
            name='Average Shading',
            marker_color='steelblue'
        ))

        # Add error bars for min/max
        fig.add_trace(go.Scatter(
            x=seasonal_stats['season'],
            y=seasonal_stats['max_shading_pct'],
            mode='markers',
            name='Max Shading',
            marker=dict(color='red', size=10, symbol='triangle-up')
        ))

        fig.add_trace(go.Scatter(
            x=seasonal_stats['season'],
            y=seasonal_stats['min_shading_pct'],
            mode='markers',
            name='Min Shading',
            marker=dict(color='green', size=10, symbol='triangle-down')
        ))

        fig.update_layout(
            title=title,
            xaxis_title='Season',
            yaxis_title='Shading Percentage (%)',
            template=self.theme,
            barmode='group'
        )

        return fig

    def create_shadow_animation(
        self,
        buildings_gdf: gpd.GeoDataFrame,
        shadow_series: Dict[datetime, gpd.GeoDataFrame],
        pv_area: Optional[Polygon] = None,
        height_column: str = 'height'
    ) -> go.Figure:
        """
        Create animated visualization of shadows throughout the day.

        Args:
            buildings_gdf: GeoDataFrame with building footprints
            shadow_series: Dictionary mapping timestamp to shadow GeoDataFrame
            pv_area: Optional PV area polygon
            height_column: Column name containing building heights

        Returns:
            Plotly Figure with animation
        """
        frames = []
        timestamps = sorted(shadow_series.keys())

        for timestamp in timestamps:
            shadow_gdf = shadow_series[timestamp]
            frame_data = []

            # Add buildings
            for idx, row in buildings_gdf.iterrows():
                coords = list(row.geometry.exterior.coords)
                x_coords = [c[0] for c in coords]
                y_coords = [c[1] for c in coords]

                frame_data.append(go.Scatter(
                    x=x_coords,
                    y=y_coords,
                    fill='toself',
                    fillcolor='rgba(128, 128, 128, 0.5)',
                    line=dict(color='black', width=1),
                    name='Buildings',
                    showlegend=False
                ))

            # Add shadows
            if len(shadow_gdf) > 0:
                for idx, row in shadow_gdf.iterrows():
                    if row.geometry is not None and not row.geometry.is_empty:
                        coords = list(row.geometry.exterior.coords)
                        x_coords = [c[0] for c in coords]
                        y_coords = [c[1] for c in coords]

                        frame_data.append(go.Scatter(
                            x=x_coords,
                            y=y_coords,
                            fill='toself',
                            fillcolor='rgba(0, 0, 0, 0.3)',
                            line=dict(width=0),
                            name='Shadow',
                            showlegend=False
                        ))

            # Add PV area
            if pv_area is not None:
                coords = list(pv_area.exterior.coords)
                x_coords = [c[0] for c in coords]
                y_coords = [c[1] for c in coords]

                frame_data.append(go.Scatter(
                    x=x_coords,
                    y=y_coords,
                    fill='toself',
                    fillcolor='rgba(255, 215, 0, 0.3)',
                    line=dict(color='orange', width=2),
                    name='PV Area',
                    showlegend=False
                ))

            frames.append(go.Frame(
                data=frame_data,
                name=timestamp.strftime('%Y-%m-%d %H:%M')
            ))

        # Create figure with first frame
        fig = go.Figure(data=frames[0].data, frames=frames)

        # Add animation controls
        fig.update_layout(
            title='Shadow Animation',
            xaxis_title='X (m)',
            yaxis_title='Y (m)',
            updatemenus=[
                dict(
                    type='buttons',
                    showactive=False,
                    buttons=[
                        dict(label='Play',
                             method='animate',
                             args=[None, dict(frame=dict(duration=500, redraw=True),
                                            fromcurrent=True)]),
                        dict(label='Pause',
                             method='animate',
                             args=[[None], dict(frame=dict(duration=0, redraw=False),
                                              mode='immediate')])
                    ]
                )
            ],
            sliders=[
                dict(
                    steps=[
                        dict(
                            method='animate',
                            args=[[f.name], dict(mode='immediate', frame=dict(duration=0, redraw=True))],
                            label=f.name
                        ) for f in frames
                    ],
                    active=0,
                    y=0,
                    len=0.9,
                    x=0.1
                )
            ],
            template=self.theme,
            yaxis=dict(scaleanchor="x", scaleratio=1)
        )

        return fig

    def plot_generation_impact(
        self,
        generation_data: Dict[str, float],
        title: str = 'Shadow Impact on Generation'
    ) -> go.Figure:
        """
        Visualize shadow impact on energy generation.

        Args:
            generation_data: Dictionary from calculate_generation_loss_from_shading()
            title: Plot title

        Returns:
            Plotly Figure object
        """
        categories = ['Expected', 'After Shading', 'After All Losses']
        values = [
            generation_data['expected_generation_kwh'],
            generation_data['generation_after_shading_kwh'],
            generation_data['generation_after_all_losses_kwh']
        ]

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=categories,
            y=values,
            text=[f'{v:.0f} kWh' for v in values],
            textposition='auto',
            marker_color=['green', 'orange', 'red']
        ))

        fig.update_layout(
            title=title,
            yaxis_title='Generation (kWh)',
            template=self.theme,
            showlegend=False
        )

        return fig
