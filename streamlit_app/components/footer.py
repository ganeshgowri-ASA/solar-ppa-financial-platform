"""
Footer component for the Solar PPA Financial Platform
"""
import streamlit as st
from datetime import datetime


def render_footer():
    """Render the page footer"""

    st.markdown("---")

    # Footer content
    footer_html = f"""
    <div class="footer">
        <p>
            <strong>Solar PPA Financial Platform</strong> |
            Professional Financial Analysis for Solar Power Purchase Agreements
        </p>
        <p>
            © {datetime.now().year} | Built with Streamlit |
            <a href="https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform" target="_blank">GitHub</a>
        </p>
        <p style="font-size: 0.8rem; color: #999;">
            This tool provides financial modeling for solar PPA projects.
            Consult with qualified professionals for final decisions.
        </p>
    </div>
    """

    st.markdown(footer_html, unsafe_allow_html=True)


def render_compact_footer():
    """Render a compact version of the footer for pages with limited space"""

    st.markdown("---")

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.caption(f"© {datetime.now().year} Solar PPA Financial Platform | v1.0.0")
