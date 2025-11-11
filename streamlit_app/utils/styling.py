"""
Styling utilities for the Solar PPA Financial Platform
"""
import streamlit as st
from pathlib import Path


def load_css():
    """Load custom CSS styles"""
    css_file = Path(__file__).parent.parent / "assets" / "custom.css"

    if css_file.exists():
        with open(css_file) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def apply_page_config(page_title: str = "Solar PPA Financial Platform", layout: str = "wide"):
    """Apply page configuration with branding"""
    st.set_page_config(
        page_title=page_title,
        page_icon="☀️",
        layout=layout,
        initial_sidebar_state="expanded",
        menu_items={
            'Get Help': 'https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform',
            'Report a bug': 'https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues',
            'About': "# Solar PPA Financial Platform\nProfessional financial analysis tool for solar PPA projects"
        }
    )


def display_header(title: str, subtitle: str = ""):
    """Display styled header"""
    st.markdown(f'<h1 class="header-title">{title}</h1>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<p class="header-subtitle">{subtitle}</p>', unsafe_allow_html=True)


def display_metric_card(label: str, value: str, delta: str = ""):
    """Display a styled metric card"""
    html = f"""
    <div class="metric-container">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {f'<div class="metric-delta">{delta}</div>' if delta else ''}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def display_alert(message: str, alert_type: str = "info"):
    """Display styled alert message

    Args:
        message: Alert message text
        alert_type: One of 'success', 'warning', 'error', 'info'
    """
    html = f'<div class="alert-{alert_type}">{message}</div>'
    st.markdown(html, unsafe_allow_html=True)


def create_card(content: str):
    """Create a styled card container"""
    html = f'<div class="card">{content}</div>'
    st.markdown(html, unsafe_allow_html=True)


def display_module_card(module_number: int, title: str, description: str, status: str = "pending"):
    """Display a module card with status indicator"""
    status_class = f"status-{status.lower()}"
    status_emoji = {
        "complete": "✅",
        "pending": "⏳",
        "in_progress": "🔄",
        "error": "❌"
    }.get(status.lower(), "⏳")

    html = f"""
    <div class="module-card">
        <h3>{status_emoji} Module {module_number}: {title}</h3>
        <p>{description}</p>
        <span class="{status_class}">{status.upper()}</span>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def create_progress_bar(current_step: int, total_steps: int = 8):
    """Create a progress bar showing completion status"""
    progress = current_step / total_steps
    st.progress(progress)
    st.caption(f"Progress: {current_step}/{total_steps} modules completed ({progress*100:.0f}%)")


def display_status_indicator(status: str):
    """Display a status indicator"""
    status_map = {
        "complete": ("✅", "Complete", "success"),
        "pending": ("⏳", "Pending", "warning"),
        "in_progress": ("🔄", "In Progress", "info"),
        "error": ("❌", "Error", "error")
    }

    emoji, text, alert_type = status_map.get(status.lower(), ("⏳", "Unknown", "info"))
    st.markdown(f"{emoji} **{text}**")


def style_dataframe(df):
    """Apply styling to a pandas DataFrame"""
    return df.style.set_properties(**{
        'background-color': '#f9f9f9',
        'border-color': '#e0e0e0',
        'border-width': '1px',
        'border-style': 'solid',
        'padding': '10px'
    }).set_table_styles([
        {'selector': 'th', 'props': [
            ('background-color', '#FF6B35'),
            ('color', 'white'),
            ('font-weight', 'bold'),
            ('text-align', 'center'),
            ('padding', '10px')
        ]},
        {'selector': 'td', 'props': [
            ('text-align', 'center'),
            ('padding', '8px')
        ]},
        {'selector': 'tr:hover', 'props': [
            ('background-color', '#f5f5f5')
        ]}
    ])


def add_spacing(n: int = 1):
    """Add vertical spacing"""
    for _ in range(n):
        st.write("")


def create_tooltip(text: str, tooltip_text: str):
    """Create text with tooltip"""
    html = f"""
    <div class="tooltip">{text}
        <span class="tooltiptext">{tooltip_text}</span>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
