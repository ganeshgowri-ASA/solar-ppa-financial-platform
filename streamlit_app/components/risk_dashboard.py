"""
Risk Dashboard Components

Visualization and display components for risk assessment
"""

import streamlit as st
from typing import Dict, List, Any
import plotly.graph_objects as go
import plotly.express as px


def display_risk_overview(assessment: Dict) -> None:
    """
    Display overview metrics for risk assessment

    Args:
        assessment: Risk assessment dictionary
    """
    col1, col2, col3, col4 = st.columns(4)

    # Composite score
    with col1:
        score = assessment["composite_score"]
        category = assessment["category"]

        # Color based on category
        if score < 2:
            color = "🟢"
        elif score < 4:
            color = "🟡"
        elif score < 6:
            color = "🟠"
        elif score < 8:
            color = "🔴"
        else:
            color = "⛔"

        st.metric(
            label="Composite Risk Score",
            value=f"{score:.2f}/10 {color}",
            help="Weighted average of all risk factors"
        )
        st.caption(f"**{category}**")

    # Confidence
    with col2:
        confidence = assessment["confidence_score"]
        confidence_pct = confidence * 100

        st.metric(
            label="Confidence Level",
            value=f"{confidence_pct:.1f}%",
            help="Data quality and completeness indicator"
        )

        if confidence > 0.8:
            st.caption("🟢 High Confidence")
        elif confidence > 0.6:
            st.caption("🟡 Moderate Confidence")
        else:
            st.caption("🔴 Low Confidence")

    # Insurance multiplier
    with col3:
        insurance = assessment["insurance_multiplier"]

        st.metric(
            label="Insurance Multiplier",
            value=f"{insurance:.2f}x",
            help="Expected insurance cost multiplier"
        )

        annual_premium_est = 10000 * insurance  # Placeholder base
        st.caption(f"Est. ${annual_premium_est:,.0f}/year")

    # Location
    with col4:
        location = assessment["location"]
        lat = location["latitude"]
        lon = location["longitude"]

        st.metric(
            label="Location",
            value=f"{abs(lat):.3f}°{'N' if lat >= 0 else 'S'}",
            help=f"Longitude: {abs(lon):.3f}°{'E' if lon >= 0 else 'W'}"
        )
        st.caption(f"{abs(lon):.3f}°{'E' if lon >= 0 else 'W'}")


def display_risk_factors_chart(assessment: Dict) -> None:
    """
    Display risk factors visualization

    Args:
        assessment: Risk assessment dictionary
    """
    risk_factors = assessment["risk_factors"]

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Risk Factor Scores")

        # Create bar chart
        names = [rf["name"] for rf in risk_factors]
        scores = [rf["score"] for rf in risk_factors]
        weighted_scores = [rf["weighted_score"] for rf in risk_factors]

        fig = go.Figure()

        fig.add_trace(go.Bar(
            name='Actual Score',
            x=names,
            y=scores,
            marker_color='lightblue',
            text=[f"{s:.2f}" for s in scores],
            textposition='outside'
        ))

        fig.add_trace(go.Bar(
            name='Weighted Score',
            x=names,
            y=weighted_scores,
            marker_color='darkblue',
            text=[f"{s:.2f}" for s in weighted_scores],
            textposition='outside'
        ))

        fig.update_layout(
            barmode='group',
            title="Risk Factor Comparison",
            xaxis_title="Risk Factor",
            yaxis_title="Score (0-10)",
            yaxis_range=[0, 10.5],
            height=400,
            showlegend=True
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Risk Distribution")

        # Create radar chart
        fig = go.Figure()

        fig.add_trace(go.Scatterpolar(
            r=scores,
            theta=names,
            fill='toself',
            name='Risk Score',
            line_color='darkblue',
            fillcolor='rgba(0,0,255,0.2)'
        ))

        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 10]
                )
            ),
            showlegend=False,
            title="Risk Profile (Radar)",
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

    # Risk factor table
    st.subheader("Detailed Risk Factor Breakdown")

    # Create dataframe
    import pandas as pd

    df = pd.DataFrame({
        "Risk Factor": [rf["name"] for rf in risk_factors],
        "Score": [f"{rf['score']:.2f}" for rf in risk_factors],
        "Weight (%)": [f"{rf['weight']:.1f}%" for rf in risk_factors],
        "Weighted Score": [f"{rf['weighted_score']:.2f}" for rf in risk_factors],
        "Confidence": [f"{rf['confidence']*100:.1f}%" for rf in risk_factors],
        "Data Source": [rf["data_source"] for rf in risk_factors]
    })

    st.dataframe(df, use_container_width=True, hide_index=True)


def display_mitigation_recommendations(
    recommendations: Dict,
    recommender: Any
) -> None:
    """
    Display mitigation recommendations

    Args:
        recommendations: Dictionary of mitigation measures
        recommender: MitigationRecommender instance
    """
    if not recommendations:
        st.warning("No recommendations generated. This may indicate very low risk.")
        return

    # Display cost summary
    total_cost_factor = recommender.calculate_total_cost_factor(recommendations)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Total Cost Factor",
            value=f"{total_cost_factor:.2f}x",
            help="Multiplier on baseline project cost"
        )

    with col2:
        total_measures = sum(len(measures) for measures in recommendations.values())
        st.metric(
            label="Total Measures",
            value=total_measures,
            help="Number of recommended mitigation measures"
        )

    with col3:
        num_risk_factors = len(recommendations)
        st.metric(
            label="Risk Factors",
            value=num_risk_factors,
            help="Number of risk factors requiring mitigation"
        )

    st.divider()

    # Display recommendations by risk factor
    for risk_factor, measures in recommendations.items():
        if not measures:
            continue

        with st.expander(f"🛡️ {risk_factor.title()} Mitigation Measures ({len(measures)})", expanded=True):
            for i, measure in enumerate(measures, 1):
                # Priority badge
                if measure.priority == "Critical":
                    priority_badge = "🔴 Critical"
                    priority_color = "#ff4b4b"
                elif measure.priority == "High":
                    priority_badge = "🟠 High"
                    priority_color = "#ffa500"
                elif measure.priority == "Medium":
                    priority_badge = "🟡 Medium"
                    priority_color = "#ffdd00"
                else:
                    priority_badge = "🟢 Low"
                    priority_color = "#00cc00"

                st.markdown(f"""
                <div style='background-color: #f0f2f6; padding: 15px; border-radius: 5px; margin-bottom: 10px; border-left: 4px solid {priority_color};'>
                    <h4 style='margin-top: 0;'>{i}. {measure.measure} <span style='color: {priority_color};'>[{priority_badge}]</span></h4>
                    <p><strong>Category:</strong> {measure.category.value}</p>
                    <p><strong>Description:</strong> {measure.description}</p>
                    <p><strong>Cost Factor:</strong> {measure.estimated_cost_factor:.2f}x |
                       <strong>Effectiveness:</strong> {measure.effectiveness} |
                       <strong>Implementation:</strong> {measure.implementation_time}</p>
                    {f"<p><strong>Standards:</strong> {', '.join(measure.compliance_standards)}</p>" if measure.compliance_standards else ""}
                </div>
                """, unsafe_allow_html=True)

    st.divider()

    # Priority distribution chart
    st.subheader("Mitigation Priority Distribution")

    priority_counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
    for measures in recommendations.values():
        for measure in measures:
            priority_counts[measure.priority] = priority_counts.get(measure.priority, 0) + 1

    fig = go.Figure(data=[
        go.Pie(
            labels=list(priority_counts.keys()),
            values=list(priority_counts.values()),
            hole=0.4,
            marker=dict(colors=['#ff4b4b', '#ffa500', '#ffdd00', '#00cc00'])
        )
    ])

    fig.update_layout(
        title="Measures by Priority",
        height=350
    )

    st.plotly_chart(fig, use_container_width=True)


def display_risk_map(latitude: float, longitude: float) -> None:
    """
    Display risk location on map

    Args:
        latitude: Site latitude
        longitude: Site longitude
    """
    import pandas as pd

    st.subheader("Site Location")

    # Create map data
    df = pd.DataFrame({
        'lat': [latitude],
        'lon': [longitude]
    })

    st.map(df, zoom=8)


def display_risk_comparison(assessments: List[Dict], labels: List[str]) -> None:
    """
    Display comparison of multiple risk assessments

    Args:
        assessments: List of risk assessment dictionaries
        labels: List of labels for each assessment
    """
    st.subheader("Risk Assessment Comparison")

    if not assessments or len(assessments) < 2:
        st.warning("Need at least 2 assessments to compare")
        return

    # Create comparison dataframe
    import pandas as pd

    comparison_data = {
        "Scenario": labels,
        "Composite Score": [a["composite_score"] for a in assessments],
        "Category": [a["category"] for a in assessments],
        "Insurance Multiplier": [a["insurance_multiplier"] for a in assessments],
        "Confidence": [f"{a['confidence_score']*100:.1f}%" for a in assessments]
    }

    df = pd.DataFrame(comparison_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Comparison chart
    fig = go.Figure()

    fig.add_trace(go.Bar(
        name='Composite Score',
        x=labels,
        y=[a["composite_score"] for a in assessments],
        marker_color='darkblue',
        text=[f"{a['composite_score']:.2f}" for a in assessments],
        textposition='outside'
    ))

    fig.update_layout(
        title="Composite Risk Score Comparison",
        xaxis_title="Scenario",
        yaxis_title="Risk Score (0-10)",
        yaxis_range=[0, 10.5],
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)


def display_risk_heatmap(risk_grid: List[List[float]], bbox: Dict) -> None:
    """
    Display risk heatmap for a geographic area

    Args:
        risk_grid: 2D array of risk scores
        bbox: Bounding box dictionary with min/max lat/lon
    """
    st.subheader("Geographic Risk Heatmap")

    # Create heatmap
    fig = go.Figure(data=go.Heatmap(
        z=risk_grid,
        colorscale='RdYlGn_r',  # Red (high) to Green (low)
        zmin=0,
        zmax=10,
        colorbar=dict(title="Risk Score")
    ))

    fig.update_layout(
        title="Risk Distribution Heatmap",
        xaxis_title="Longitude",
        yaxis_title="Latitude",
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)


def display_risk_timeline(historical_events: List[Dict]) -> None:
    """
    Display timeline of historical risk events

    Args:
        historical_events: List of historical event dictionaries
    """
    st.subheader("Historical Risk Events")

    if not historical_events:
        st.info("No historical events data available")
        return

    import pandas as pd

    df = pd.DataFrame(historical_events)

    # Create timeline chart
    fig = px.scatter(
        df,
        x='date',
        y='severity',
        color='type',
        size='impact',
        hover_data=['description'],
        title="Historical Natural Calamity Events"
    )

    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Severity",
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)


def create_risk_gauge(score: float, title: str) -> go.Figure:
    """
    Create a gauge chart for risk score

    Args:
        score: Risk score (0-10)
        title: Chart title

    Returns:
        Plotly figure object
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title},
        gauge={
            'axis': {'range': [None, 10]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 2], 'color': "lightgreen"},
                {'range': [2, 4], 'color': "yellow"},
                {'range': [4, 6], 'color': "orange"},
                {'range': [6, 8], 'color': "orangered"},
                {'range': [8, 10], 'color': "red"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 8
            }
        }
    ))

    fig.update_layout(height=250)

    return fig
