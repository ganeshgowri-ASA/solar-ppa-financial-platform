"""
Sidebar navigation component for the Solar PPA Financial Platform
"""
import streamlit as st
from utils.session_state import get_module_status, get_completion_percentage


def render_sidebar():
    """Render the sidebar with navigation and project status"""

    with st.sidebar:
        # Logo and title
        st.markdown("# ☀️ Solar PPA")
        st.markdown("### Financial Platform")
        st.markdown("---")

        # Project info
        if st.session_state.get('project_name'):
            st.markdown(f"**Project:** {st.session_state.project_name}")
        else:
            st.markdown("**Project:** _Not set_")

        # Progress indicator
        completion = get_completion_percentage()
        st.progress(completion / 100)
        st.caption(f"Overall Progress: {completion:.0f}%")
        st.markdown("---")

        # Navigation
        st.markdown("### 📋 Navigation")

        # Home
        if st.button("🏠 Home", use_container_width=True, type="secondary"):
            st.switch_page("Home.py")

        st.markdown("#### Modules")

        # Module 1: Site Assessment
        status_1 = get_module_status(1)
        emoji_1 = "✅" if status_1 == "complete" else "⏳"
        if st.button(f"{emoji_1} Site Assessment", use_container_width=True):
            st.switch_page("pages/1_Site_Assessment.py")

        # Module 2: Energy Modeling
        status_2 = get_module_status(2)
        emoji_2 = "✅" if status_2 == "complete" else "⏳"
        if st.button(f"{emoji_2} Energy Modeling", use_container_width=True):
            st.switch_page("pages/2_Energy_Modeling.py")

        # Module 3: Cost Estimation
        status_3 = get_module_status(3)
        emoji_3 = "✅" if status_3 == "complete" else "⏳"
        if st.button(f"{emoji_3} Cost Estimation", use_container_width=True):
            st.switch_page("pages/3_Cost_Estimation.py")

        # Module 4: Financial Modeling
        status_4 = get_module_status(4)
        emoji_4 = "✅" if status_4 == "complete" else "⏳"
        if st.button(f"{emoji_4} Financial Modeling", use_container_width=True):
            st.switch_page("pages/4_Financial_Modeling.py")

        # Module 5: Risk Analysis
        status_5 = get_module_status(5)
        emoji_5 = "✅" if status_5 == "complete" else "⏳"
        if st.button(f"{emoji_5} Risk Analysis", use_container_width=True):
            st.switch_page("pages/5_Risk_Analysis.py")

        # Module 6: Contract Terms
        status_6 = get_module_status(6)
        emoji_6 = "✅" if status_6 == "complete" else "⏳"
        if st.button(f"{emoji_6} Contract Terms", use_container_width=True):
            st.switch_page("pages/6_Contract_Terms.py")

        # Module 7: Reporting
        status_7 = get_module_status(7)
        emoji_7 = "✅" if status_7 == "complete" else "⏳"
        if st.button(f"{emoji_7} Reporting", use_container_width=True):
            st.switch_page("pages/7_Reporting.py")

        # Module 8: Dashboard
        status_8 = get_module_status(8)
        emoji_8 = "✅" if status_8 == "complete" else "⏳"
        if st.button(f"{emoji_8} Dashboard", use_container_width=True):
            st.switch_page("pages/8_Dashboard.py")

        st.markdown("---")

        # Project actions
        st.markdown("### 🔧 Actions")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("💾 Save", use_container_width=True, help="Save project data"):
                st.session_state.show_save_dialog = True

        with col2:
            if st.button("📂 Load", use_container_width=True, help="Load project data"):
                st.session_state.show_load_dialog = True

        st.markdown("---")

        # Settings and help
        st.markdown("### ⚙️ Settings")

        # Dark mode toggle (placeholder - Streamlit doesn't support runtime theme switching)
        dark_mode = st.checkbox("🌙 Dark Mode", value=st.session_state.get('dark_mode', False))
        st.session_state.dark_mode = dark_mode

        # Tooltips toggle
        show_tooltips = st.checkbox("💡 Show Tooltips", value=st.session_state.get('show_tooltips', True))
        st.session_state.show_tooltips = show_tooltips

        st.markdown("---")

        # Help and support
        with st.expander("ℹ️ Help & Support"):
            st.markdown("""
            **Quick Help:**
            - Use the navigation buttons to access modules
            - Complete modules in sequence for best results
            - Save your work regularly
            - Export reports from the Reporting module

            **Support:**
            - [Documentation](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform)
            - [Report Issue](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues)
            """)

        # Version info
        st.caption("v1.0.0 | Solar PPA Platform")


def show_module_dependencies(current_module: int):
    """Show dependencies for the current module

    Args:
        current_module: Current module number (1-8)
    """
    dependencies = {
        1: [],
        2: [1],  # Energy modeling depends on site assessment
        3: [1, 2],  # Cost estimation depends on site and energy
        4: [2, 3],  # Financial modeling depends on energy and cost
        5: [4],  # Risk analysis depends on financial model
        6: [4],  # Contract terms depend on financial model
        7: [1, 2, 3, 4, 5, 6],  # Reporting depends on all previous modules
        8: [1, 2, 3, 4, 5, 6, 7]  # Dashboard depends on all modules
    }

    required_modules = dependencies.get(current_module, [])

    if required_modules:
        incomplete = [m for m in required_modules if get_module_status(m) != "complete"]

        if incomplete:
            st.sidebar.warning(f"⚠️ Recommended: Complete modules {', '.join(map(str, incomplete))} first")
