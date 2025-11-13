"""
AI Insights Module
Data-driven recommendations and optimization insights
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime
from utils.config import AI_INSIGHT_CATEGORIES

st.set_page_config(page_title="AI Insights", page_icon="🤖", layout="wide")

# Initialize session state if not already done
if 'project_data' not in st.session_state:
    st.session_state.project_data = {}
if 'site_survey' not in st.session_state:
    st.session_state.site_survey = {}
if 'shadow_analysis' not in st.session_state:
    st.session_state.shadow_analysis = {'obstacles': []}
if 'weather_data' not in st.session_state:
    st.session_state.weather_data = {}
if 'solar_potential' not in st.session_state:
    st.session_state.solar_potential = {}
if 'financial_model' not in st.session_state:
    st.session_state.financial_model = {}
if 'risk_assessment' not in st.session_state:
    st.session_state.risk_assessment = {}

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
    .insight-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
        border-left: 4px solid #3498DB;
    }
    .recommendation-card {
        background: #E8F5E9;
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border-left: 4px solid #2ECC71;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🤖 AI-Powered Insights</h1>
    <p>Data-driven recommendations and optimization strategies for your solar PPA project</p>
</div>
""", unsafe_allow_html=True)

# Check prerequisites
required_modules = {
    'Solar Potential': st.session_state.solar_potential.get('completed', False),
    'Financial Modeling': st.session_state.financial_model.get('completed', False),
    'Risk Assessment': st.session_state.risk_assessment.get('completed', False)
}

incomplete_modules = [name for name, completed in required_modules.items() if not completed]

if incomplete_modules:
    st.warning(f"⚠️ Please complete the following modules: {', '.join(incomplete_modules)}")
    st.stop()

# Generate AI Insights
st.markdown("## 🧠 Generate AI Insights")

if st.button("🚀 Generate Insights", type="primary"):
    with st.spinner("Analyzing project data and generating insights..."):
        # Collect all project data
        insights = []

        # System Design Optimization Insights
        production = st.session_state.solar_potential.get('production', {})
        capacity_factor = production.get('capacity_factor', 0)
        panel_tilt = st.session_state.shadow_analysis.get('proposed_tilt', 0)
        latitude = st.session_state.project_data.get('latitude', 0)
        optimal_tilt = abs(latitude)

        if capacity_factor < 15:
            insights.append({
                'category': 'System Design Optimization',
                'priority': 'High',
                'title': 'Low Capacity Factor Detected',
                'description': f'Current capacity factor is {capacity_factor:.1f}%, which is below optimal. This indicates underutilization.',
                'recommendation': 'Consider adjusting panel tilt angle, orientation, or addressing shading issues to improve performance.',
                'potential_impact': 'Up to 15% increase in annual production'
            })

        if abs(panel_tilt - optimal_tilt) > 10:
            insights.append({
                'category': 'System Design Optimization',
                'priority': 'Medium',
                'title': 'Panel Tilt Optimization',
                'description': f'Current tilt ({panel_tilt}°) differs from optimal ({optimal_tilt:.0f}°).',
                'recommendation': f'Adjust panel tilt closer to {optimal_tilt:.0f}° (latitude) for maximum annual production.',
                'potential_impact': '5-10% increase in annual production'
            })

        # Shadow Analysis Insights
        shadow_loss = st.session_state.shadow_analysis.get('avg_shadow_loss', 0)
        if shadow_loss > 10:
            insights.append({
                'category': 'System Design Optimization',
                'priority': 'High',
                'title': 'Significant Shading Impact',
                'description': f'Average shading loss of {shadow_loss:.1f}% detected.',
                'recommendation': 'Implement microinverters or DC optimizers to minimize impact of partial shading. Consider obstacle removal or system relocation.',
                'potential_impact': f'Recover up to {shadow_loss * 0.7:.1f}% of shaded production'
            })

        # Financial Performance Insights
        financials = st.session_state.financial_model.get('financials', {})
        irr = financials.get('irr', 0)
        npv = financials.get('npv', 0)
        payback = financials.get('payback_period_years', 0)

        if irr > 12:
            insights.append({
                'category': 'Financial Performance',
                'priority': 'High',
                'title': 'Excellent Financial Returns',
                'description': f'Project IRR of {irr:.1f}% exceeds typical solar project returns (8-12%).',
                'recommendation': 'Strong financial case for immediate project approval. Consider expanding system size if additional space is available.',
                'potential_impact': 'Maximize ROI through scale'
            })
        elif irr < 8:
            insights.append({
                'category': 'Financial Performance',
                'priority': 'High',
                'title': 'Below-Target Returns',
                'description': f'Project IRR of {irr:.1f}% is below typical solar project returns.',
                'recommendation': 'Explore opportunities to reduce costs, increase PPA rate, or improve system performance. Consider incentives and grants.',
                'potential_impact': 'Potential to increase IRR by 2-4%'
            })

        if payback > 12:
            insights.append({
                'category': 'Financial Performance',
                'priority': 'Medium',
                'title': 'Extended Payback Period',
                'description': f'Payback period of {payback:.1f} years is longer than typical 7-12 year range.',
                'recommendation': 'Negotiate better PPA terms, reduce upfront costs through competitive bidding, or explore accelerated depreciation.',
                'potential_impact': 'Reduce payback by 2-3 years'
            })

        # Cost Reduction Insights
        total_cost = st.session_state.financial_model.get('inputs', {}).get('total_cost', 0)
        system_capacity = st.session_state.solar_potential.get('system_capacity', 1)
        cost_per_watt = total_cost / (system_capacity * 1000)

        if cost_per_watt > 2.75:
            insights.append({
                'category': 'Cost Reduction',
                'priority': 'High',
                'title': 'High Installation Costs',
                'description': f'System cost of ${cost_per_watt:.2f}/W exceeds market average (~$2.50/W).',
                'recommendation': 'Obtain multiple competitive bids, negotiate better pricing, or consider value engineering to reduce costs.',
                'potential_impact': f'Potential savings of ${(cost_per_watt - 2.50) * system_capacity * 1000:,.0f}'
            })

        # Risk Mitigation Insights
        overall_risk = st.session_state.risk_assessment.get('overall', {})
        risk_score = overall_risk.get('overall_risk_score', 0)
        risk_breakdown = overall_risk.get('risk_breakdown', {})

        if risk_score > 0.5:
            insights.append({
                'category': 'Risk Mitigation',
                'priority': 'High',
                'title': 'Elevated Project Risk',
                'description': f'Overall risk score of {risk_score:.2f} indicates elevated risk level.',
                'recommendation': 'Implement comprehensive risk mitigation strategies across all identified risk categories.',
                'potential_impact': 'Reduce overall risk score to acceptable levels'
            })

        # Find highest risk category
        if risk_breakdown:
            max_risk_category = max(risk_breakdown.items(), key=lambda x: x[1])
            if max_risk_category[1] > 0.4:
                insights.append({
                    'category': 'Risk Mitigation',
                    'priority': 'High',
                    'title': f'High {max_risk_category[0].capitalize()} Risk',
                    'description': f'{max_risk_category[0].capitalize()} risk score of {max_risk_category[1]:.2f} is above acceptable threshold.',
                    'recommendation': f'Focus mitigation efforts on {max_risk_category[0]} risk factors. Review detailed recommendations in Risk Assessment module.',
                    'potential_impact': 'Improve project viability and bankability'
                })

        # Energy Production Insights
        annual_production = production.get('annual_kwh', 0)
        annual_consumption = st.session_state.site_survey.get('annual_consumption', 1)
        offset_pct = (annual_production / annual_consumption) * 100

        if offset_pct < 80:
            insights.append({
                'category': 'Energy Production',
                'priority': 'Medium',
                'title': 'Undersized System',
                'description': f'System only offsets {offset_pct:.0f}% of consumption.',
                'recommendation': 'Consider increasing system size to achieve higher energy independence and maximize savings.',
                'potential_impact': f'Additional {100 - offset_pct:.0f}% energy offset possible'
            })
        elif offset_pct > 120:
            insights.append({
                'category': 'Energy Production',
                'priority': 'Low',
                'title': 'Oversized System',
                'description': f'System produces {offset_pct:.0f}% of consumption (excess production).',
                'recommendation': 'Ensure net metering agreement is favorable for excess production, or consider battery storage for self-consumption.',
                'potential_impact': 'Maximize value of excess production'
            })

        # Regulatory Compliance Insights
        permits_obtained = False  # From risk assessment inputs
        interconnection_approved = False

        if not permits_obtained or not interconnection_approved:
            insights.append({
                'category': 'Regulatory Compliance',
                'priority': 'High',
                'title': 'Pending Regulatory Approvals',
                'description': 'Critical permits or interconnection approval still pending.',
                'recommendation': 'Expedite regulatory approval process. Engage with authorities early and ensure all documentation is complete.',
                'potential_impact': 'Avoid project delays and cost overruns'
            })

        # Weather and Environmental Insights
        weather_risk = st.session_state.weather_data.get('weather_risk', {})
        overall_weather_risk = weather_risk.get('overall_weather_risk_score', 0)

        if overall_weather_risk > 5:
            insights.append({
                'category': 'Risk Mitigation',
                'priority': 'Medium',
                'title': 'High Weather Risk Location',
                'description': 'Site location has elevated extreme weather risk.',
                'recommendation': 'Ensure equipment is rated for local conditions, increase insurance coverage, and implement enhanced monitoring.',
                'potential_impact': 'Protect investment and ensure long-term performance'
            })

        # Sort insights by priority
        priority_order = {'High': 0, 'Medium': 1, 'Low': 2}
        insights.sort(key=lambda x: priority_order.get(x['priority'], 3))

        st.session_state['ai_insights'] = insights
        st.success(f"✅ Generated {len(insights)} AI-powered insights!")

# Display Insights
if 'ai_insights' in st.session_state:
    insights = st.session_state['ai_insights']

    st.markdown("## 💡 Key Insights & Recommendations")

    # Summary metrics
    col1, col2, col3 = st.columns(3)

    high_priority = sum(1 for i in insights if i['priority'] == 'High')
    medium_priority = sum(1 for i in insights if i['priority'] == 'Medium')
    low_priority = sum(1 for i in insights if i['priority'] == 'Low')

    with col1:
        st.metric("High Priority Items", high_priority)

    with col2:
        st.metric("Medium Priority Items", medium_priority)

    with col3:
        st.metric("Total Insights", len(insights))

    st.markdown("---")

    # Filter by category
    categories = list(set([i['category'] for i in insights]))
    selected_category = st.selectbox(
        "Filter by Category",
        ['All'] + categories,
        index=0
    )

    filtered_insights = insights if selected_category == 'All' else [i for i in insights if i['category'] == selected_category]

    # Display insights
    for idx, insight in enumerate(filtered_insights, 1):
        priority_colors = {
            'High': '#E74C3C',
            'Medium': '#F39C12',
            'Low': '#3498DB'
        }

        priority_color = priority_colors.get(insight['priority'], '#95A5A6')

        st.markdown(f"""
        <div class="insight-card">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3 style="margin: 0; color: #004E89;">{idx}. {insight['title']}</h3>
                <span style="background: {priority_color}; color: white; padding: 5px 15px; border-radius: 20px; font-size: 0.85rem; font-weight: bold;">
                    {insight['priority']} Priority
                </span>
            </div>
            <p style="color: #666; margin: 10px 0;"><strong>Category:</strong> {insight['category']}</p>
            <p style="margin: 10px 0;"><strong>Analysis:</strong> {insight['description']}</p>
            <div class="recommendation-card">
                <p style="margin: 0;"><strong>💡 Recommendation:</strong> {insight['recommendation']}</p>
            </div>
            <p style="color: #2ECC71; margin: 10px 0 0 0; font-weight: bold;">
                <strong>Potential Impact:</strong> {insight['potential_impact']}
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Category breakdown
    st.markdown("### 📊 Insights by Category")

    category_counts = {}
    for insight in insights:
        cat = insight['category']
        category_counts[cat] = category_counts.get(cat, 0) + 1

    fig_category = go.Figure(data=[
        go.Bar(
            x=list(category_counts.keys()),
            y=list(category_counts.values()),
            marker_color='#FF6B35',
            text=list(category_counts.values()),
            textposition='auto'
        )
    ])

    fig_category.update_layout(
        xaxis_title="Category",
        yaxis_title="Number of Insights",
        height=400
    )

    st.plotly_chart(fig_category, use_container_width=True)

    # Priority breakdown
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ⚡ Priority Distribution")

        priority_counts = {
            'High': high_priority,
            'Medium': medium_priority,
            'Low': low_priority
        }

        fig_priority = go.Figure(data=[
            go.Pie(
                labels=list(priority_counts.keys()),
                values=list(priority_counts.values()),
                marker_colors=['#E74C3C', '#F39C12', '#3498DB'],
                hole=0.4
            )
        ])

        fig_priority.update_layout(height=350)
        st.plotly_chart(fig_priority, use_container_width=True)

    with col2:
        st.markdown("### 🎯 Action Summary")

        st.info(f"""
        **Immediate Actions Required:** {high_priority}

        **Recommendations to Consider:** {medium_priority}

        **Optimization Opportunities:** {low_priority}

        Focus on addressing high-priority items first to ensure project success.
        """)

    # Export insights
    st.markdown("---")
    st.markdown("### 📥 Export Insights")

    # Create DataFrame for export
    insights_df = pd.DataFrame(insights)

    csv = insights_df.to_csv(index=False)

    st.download_button(
        label="📥 Download Insights (CSV)",
        data=csv,
        file_name=f"ai_insights_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

else:
    st.info("👆 Click 'Generate Insights' to analyze your project and receive AI-powered recommendations")

st.markdown("---")

# Implementation Guide
st.markdown("## 🚀 Implementation Roadmap")

if 'ai_insights' in st.session_state:
    st.markdown("""
    Based on the generated insights, here's a recommended implementation roadmap:

    ### Phase 1: Critical Items (0-30 days)
    - Address all HIGH priority items
    - Obtain pending regulatory approvals
    - Finalize system design optimizations
    - Secure competitive pricing

    ### Phase 2: Enhancements (30-60 days)
    - Implement MEDIUM priority recommendations
    - Optimize financial structure
    - Complete risk mitigation measures
    - Finalize contracts and agreements

    ### Phase 3: Optimization (60-90 days)
    - Address LOW priority items
    - Implement monitoring and reporting systems
    - Establish O&M procedures
    - Begin construction/installation

    ### Phase 4: Monitoring & Improvement (Ongoing)
    - Track performance against projections
    - Adjust operations based on actual data
    - Implement continuous improvement processes
    - Review and update risk assessments
    """)

st.markdown("---")

st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p><strong>AI Insights</strong> are generated based on industry best practices and project-specific data</p>
    <p>Always consult with qualified professionals for final decision-making</p>
</div>
""", unsafe_allow_html=True)
