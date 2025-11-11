"""
Weather Charts Component

Interactive charts for weather data visualization using Plotly.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Dict, Optional
from datetime import datetime


def create_solar_radiation_chart(df: pd.DataFrame) -> go.Figure:
    """Create interactive solar radiation chart with GHI, DNI, and DHI"""
    fig = go.Figure()

    if 'ghi' in df.columns and df['ghi'].notna().any():
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['ghi'],
            mode='lines',
            name='GHI (Global Horizontal)',
            line=dict(color='#FFA500', width=2),
            hovertemplate='%{y:.2f} W/m²<extra></extra>'
        ))

    if 'dni' in df.columns and df['dni'].notna().any():
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['dni'],
            mode='lines',
            name='DNI (Direct Normal)',
            line=dict(color='#FF4500', width=2),
            hovertemplate='%{y:.2f} W/m²<extra></extra>'
        ))

    if 'dhi' in df.columns and df['dhi'].notna().any():
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['dhi'],
            mode='lines',
            name='DHI (Diffuse Horizontal)',
            line=dict(color='#FFD700', width=2),
            hovertemplate='%{y:.2f} W/m²<extra></extra>'
        ))

    fig.update_layout(
        title='Solar Irradiance Over Time',
        xaxis_title='Date',
        yaxis_title='Irradiance (W/m²)',
        hovermode='x unified',
        template='plotly_white',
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


def create_temperature_chart(df: pd.DataFrame) -> go.Figure:
    """Create temperature chart showing ambient and module temperatures"""
    fig = go.Figure()

    if 'ambient_temp' in df.columns and df['ambient_temp'].notna().any():
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['ambient_temp'],
            mode='lines',
            name='Ambient Temperature',
            line=dict(color='#2E86AB', width=2),
            hovertemplate='%{y:.1f}°C<extra></extra>'
        ))

    if 'module_temp' in df.columns and df['module_temp'].notna().any():
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['module_temp'],
            mode='lines',
            name='Module Temperature',
            line=dict(color='#A23B72', width=2),
            hovertemplate='%{y:.1f}°C<extra></extra>'
        ))

    fig.update_layout(
        title='Temperature Over Time',
        xaxis_title='Date',
        yaxis_title='Temperature (°C)',
        hovermode='x unified',
        template='plotly_white',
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


def create_wind_chart(df: pd.DataFrame) -> go.Figure:
    """Create wind speed and direction chart"""
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Wind Speed', 'Wind Direction'),
        vertical_spacing=0.12,
        row_heights=[0.5, 0.5]
    )

    if 'wind_speed' in df.columns and df['wind_speed'].notna().any():
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=df['wind_speed'],
                mode='lines',
                name='Wind Speed',
                line=dict(color='#06A77D', width=2),
                hovertemplate='%{y:.2f} m/s<extra></extra>'
            ),
            row=1, col=1
        )

    if 'wind_direction' in df.columns and df['wind_direction'].notna().any():
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=df['wind_direction'],
                mode='markers',
                name='Wind Direction',
                marker=dict(color='#005F73', size=4),
                hovertemplate='%{y:.0f}°<extra></extra>'
            ),
            row=2, col=1
        )

    fig.update_xaxes(title_text="Date", row=2, col=1)
    fig.update_yaxes(title_text="Speed (m/s)", row=1, col=1)
    fig.update_yaxes(title_text="Direction (°)", row=2, col=1)

    fig.update_layout(
        title_text='Wind Parameters Over Time',
        hovermode='x unified',
        template='plotly_white',
        height=500,
        showlegend=False
    )

    return fig


def create_precipitation_humidity_chart(df: pd.DataFrame) -> go.Figure:
    """Create precipitation and humidity chart"""
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Daily Rainfall', 'Relative Humidity'),
        vertical_spacing=0.12,
        row_heights=[0.5, 0.5]
    )

    if 'rainfall' in df.columns and df['rainfall'].notna().any():
        fig.add_trace(
            go.Bar(
                x=df['timestamp'],
                y=df['rainfall'],
                name='Rainfall',
                marker=dict(color='#0077B6'),
                hovertemplate='%{y:.2f} mm<extra></extra>'
            ),
            row=1, col=1
        )

    if 'humidity' in df.columns and df['humidity'].notna().any():
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=df['humidity'],
                mode='lines',
                name='Humidity',
                line=dict(color='#023E8A', width=2),
                fill='tozeroy',
                hovertemplate='%{y:.1f}%<extra></extra>'
            ),
            row=2, col=1
        )

    fig.update_xaxes(title_text="Date", row=2, col=1)
    fig.update_yaxes(title_text="Rainfall (mm)", row=1, col=1)
    fig.update_yaxes(title_text="Humidity (%)", row=2, col=1)

    fig.update_layout(
        title_text='Precipitation and Humidity Over Time',
        hovermode='x unified',
        template='plotly_white',
        height=500,
        showlegend=False
    )

    return fig


def create_monthly_averages_chart(monthly_df: pd.DataFrame) -> go.Figure:
    """Create monthly averages comparison chart"""
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Solar Irradiance', 'Temperature', 'Wind Speed', 'Rainfall'),
        vertical_spacing=0.12,
        horizontal_spacing=0.1
    )

    months = monthly_df.index.strftime('%b')

    # Solar irradiance
    if 'ghi' in monthly_df.columns and monthly_df['ghi'].notna().any():
        fig.add_trace(
            go.Bar(
                x=months,
                y=monthly_df['ghi'],
                name='GHI',
                marker=dict(color='#FFA500'),
                hovertemplate='%{y:.2f} W/m²<extra></extra>'
            ),
            row=1, col=1
        )

    # Temperature
    if 'ambient_temp' in monthly_df.columns and monthly_df['ambient_temp'].notna().any():
        fig.add_trace(
            go.Bar(
                x=months,
                y=monthly_df['ambient_temp'],
                name='Temperature',
                marker=dict(color='#2E86AB'),
                hovertemplate='%{y:.1f}°C<extra></extra>'
            ),
            row=1, col=2
        )

    # Wind speed
    if 'wind_speed' in monthly_df.columns and monthly_df['wind_speed'].notna().any():
        fig.add_trace(
            go.Bar(
                x=months,
                y=monthly_df['wind_speed'],
                name='Wind',
                marker=dict(color='#06A77D'),
                hovertemplate='%{y:.2f} m/s<extra></extra>'
            ),
            row=2, col=1
        )

    # Rainfall
    if 'rainfall' in monthly_df.columns and monthly_df['rainfall'].notna().any():
        fig.add_trace(
            go.Bar(
                x=months,
                y=monthly_df['rainfall'],
                name='Rainfall',
                marker=dict(color='#0077B6'),
                hovertemplate='%{y:.2f} mm<extra></extra>'
            ),
            row=2, col=2
        )

    fig.update_yaxes(title_text="W/m²", row=1, col=1)
    fig.update_yaxes(title_text="°C", row=1, col=2)
    fig.update_yaxes(title_text="m/s", row=2, col=1)
    fig.update_yaxes(title_text="mm", row=2, col=2)

    fig.update_layout(
        title_text='Monthly Weather Averages',
        template='plotly_white',
        height=600,
        showlegend=False
    )

    return fig


def create_seasonal_comparison_chart(seasonal_data: Dict) -> go.Figure:
    """Create seasonal comparison chart"""
    seasons = list(seasonal_data.keys())

    # Extract data for each parameter
    ghi_values = [seasonal_data[s].get('avg_ghi', 0) for s in seasons]
    temp_values = [seasonal_data[s].get('avg_temp', 0) for s in seasons]
    wind_values = [seasonal_data[s].get('avg_wind_speed', 0) for s in seasons]
    rain_values = [seasonal_data[s].get('total_rainfall', 0) for s in seasons]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name='Solar Irradiance',
        x=seasons,
        y=ghi_values,
        marker=dict(color='#FFA500'),
        yaxis='y',
        hovertemplate='%{y:.2f} W/m²<extra></extra>'
    ))

    fig.add_trace(go.Bar(
        name='Temperature',
        x=seasons,
        y=temp_values,
        marker=dict(color='#2E86AB'),
        yaxis='y2',
        hovertemplate='%{y:.1f}°C<extra></extra>'
    ))

    fig.update_layout(
        title='Seasonal Weather Comparison',
        xaxis=dict(title='Season'),
        yaxis=dict(
            title='Solar Irradiance (W/m²)',
            side='left',
            showgrid=False
        ),
        yaxis2=dict(
            title='Temperature (°C)',
            side='right',
            overlaying='y',
            showgrid=False
        ),
        barmode='group',
        template='plotly_white',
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


def create_wind_rose(df: pd.DataFrame) -> go.Figure:
    """Create wind rose diagram"""
    if 'wind_direction' not in df.columns or 'wind_speed' not in df.columns:
        return go.Figure()

    # Remove NaN values
    wind_data = df[['wind_direction', 'wind_speed']].dropna()

    if len(wind_data) == 0:
        return go.Figure()

    # Bin wind directions into 16 sectors (22.5° each)
    bins = np.arange(0, 360, 22.5)
    labels = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
              'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']

    wind_data['direction_bin'] = pd.cut(
        wind_data['wind_direction'],
        bins=np.append(bins, 360),
        labels=labels + ['N'],
        include_lowest=True
    )

    # Bin wind speeds
    speed_bins = [0, 2, 4, 6, 8, 100]
    speed_labels = ['0-2 m/s', '2-4 m/s', '4-6 m/s', '6-8 m/s', '>8 m/s']
    wind_data['speed_bin'] = pd.cut(
        wind_data['wind_speed'],
        bins=speed_bins,
        labels=speed_labels
    )

    # Count occurrences
    wind_counts = wind_data.groupby(['direction_bin', 'speed_bin']).size().unstack(fill_value=0)

    # Create polar bar chart
    fig = go.Figure()

    colors = ['#d4e4f7', '#8ab8e6', '#4a8dd6', '#1f5ea8', '#0d3d6e']

    for i, speed_range in enumerate(speed_labels):
        if speed_range in wind_counts.columns:
            fig.add_trace(go.Barpolar(
                r=wind_counts[speed_range],
                theta=labels,
                name=speed_range,
                marker=dict(color=colors[i])
            ))

    fig.update_layout(
        title='Wind Rose Diagram',
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, wind_counts.sum(axis=1).max()]
            ),
            angularaxis=dict(
                direction='clockwise',
                rotation=90
            )
        ),
        template='plotly_white',
        height=500,
        legend=dict(
            title='Wind Speed',
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.1
        )
    )

    return fig


def create_heatmap_chart(df: pd.DataFrame, parameter: str = 'ghi') -> go.Figure:
    """Create heatmap showing parameter variation by month and hour"""
    if parameter not in df.columns:
        return go.Figure()

    df = df.copy()
    df['month'] = pd.to_datetime(df['timestamp']).dt.month
    df['hour'] = pd.to_datetime(df['timestamp']).dt.hour

    # Create pivot table
    pivot = df.pivot_table(
        values=parameter,
        index='hour',
        columns='month',
        aggfunc='mean'
    )

    month_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=[month_labels[i-1] for i in pivot.columns],
        y=pivot.index,
        colorscale='YlOrRd',
        hovertemplate='Month: %{x}<br>Hour: %{y}<br>Value: %{z:.2f}<extra></extra>'
    ))

    param_titles = {
        'ghi': 'Solar Irradiance (W/m²)',
        'ambient_temp': 'Temperature (°C)',
        'wind_speed': 'Wind Speed (m/s)',
        'humidity': 'Humidity (%)'
    }

    fig.update_layout(
        title=f'{param_titles.get(parameter, parameter)} - Monthly/Hourly Heatmap',
        xaxis_title='Month',
        yaxis_title='Hour of Day',
        template='plotly_white',
        height=500
    )

    return fig


def create_statistics_gauge_charts(stats: Dict) -> go.Figure:
    """Create gauge charts for key statistics"""
    fig = make_subplots(
        rows=1, cols=3,
        specs=[[{'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}]],
        subplot_titles=('Peak Sun Hours', 'Avg Temperature', 'Data Quality')
    )

    # Peak sun hours gauge
    peak_sun_hours = stats.get('peak_sun_hours', 0)
    fig.add_trace(go.Indicator(
        mode="gauge+number",
        value=peak_sun_hours,
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={
            'axis': {'range': [None, 8]},
            'bar': {'color': "#FFA500"},
            'steps': [
                {'range': [0, 3], 'color': "#FFE5CC"},
                {'range': [3, 5], 'color': "#FFD199"},
                {'range': [5, 8], 'color': "#FFBD66"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 6
            }
        },
        title={'text': "hours/day"}
    ), row=1, col=1)

    # Temperature gauge
    avg_temp = stats.get('avg_temp', 0)
    fig.add_trace(go.Indicator(
        mode="gauge+number",
        value=avg_temp,
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={
            'axis': {'range': [-10, 50]},
            'bar': {'color': "#2E86AB"},
            'steps': [
                {'range': [-10, 10], 'color': "#E0F0FF"},
                {'range': [10, 25], 'color': "#B3D9FF"},
                {'range': [25, 50], 'color': "#86C2FF"}
            ]
        },
        title={'text': "°C"}
    ), row=1, col=2)

    # Data quality gauge
    data_quality = stats.get('data_completeness', 0) * 100
    fig.add_trace(go.Indicator(
        mode="gauge+number",
        value=data_quality,
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "#06A77D"},
            'steps': [
                {'range': [0, 50], 'color': "#FFE0E0"},
                {'range': [50, 80], 'color': "#FFFFCC"},
                {'range': [80, 100], 'color': "#CCFFCC"}
            ]
        },
        title={'text': "%"}
    ), row=1, col=3)

    fig.update_layout(
        template='plotly_white',
        height=300,
        margin=dict(l=20, r=20, t=60, b=20)
    )

    return fig


__all__ = [
    'create_solar_radiation_chart',
    'create_temperature_chart',
    'create_wind_chart',
    'create_precipitation_humidity_chart',
    'create_monthly_averages_chart',
    'create_seasonal_comparison_chart',
    'create_wind_rose',
    'create_heatmap_chart',
    'create_statistics_gauge_charts'
]
