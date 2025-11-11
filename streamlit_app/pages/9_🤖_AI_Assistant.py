"""
AI Assistant Page

Interactive AI-powered assistant for solar PPA project analysis,
recommendations, and natural language queries.
"""

import streamlit as st
import asyncio
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any
import json

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from genspark_integration.chat_interface import ChatInterface, ChatResponse
from genspark_integration.report_generator import ReportGenerator, ReportFormat
from genspark_integration.context_manager import get_context_manager
from genspark_integration.prompt_templates import PromptType


# Page config
st.set_page_config(
    page_title="AI Assistant - Solar PPA Platform",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: 20%;
    }
    .assistant-message {
        background-color: #f5f5f5;
        margin-right: 20%;
    }
    .message-header {
        font-weight: bold;
        margin-bottom: 0.5rem;
        color: #1976d2;
    }
    .suggestion-chip {
        display: inline-block;
        padding: 0.5rem 1rem;
        margin: 0.25rem;
        background-color: #fff;
        border: 1px solid #1976d2;
        border-radius: 1rem;
        cursor: pointer;
        transition: all 0.3s;
    }
    .suggestion-chip:hover {
        background-color: #1976d2;
        color: white;
    }
    .source-tag {
        display: inline-block;
        padding: 0.25rem 0.5rem;
        margin: 0.25rem;
        background-color: #4caf50;
        color: white;
        border-radius: 0.25rem;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
def init_session_state():
    """Initialize session state variables"""
    if 'chat_interface' not in st.session_state:
        st.session_state.chat_interface = ChatInterface()

    if 'report_generator' not in st.session_state:
        st.session_state.report_generator = ReportGenerator()

    if 'context_manager' not in st.session_state:
        st.session_state.context_manager = get_context_manager()

    if 'messages' not in st.session_state:
        st.session_state.messages = []

    if 'current_conversation' not in st.session_state:
        st.session_state.current_conversation = None

    if 'project_context' not in st.session_state:
        st.session_state.project_context = None


def display_message(role: str, content: str, sources: list = None, suggestions: list = None):
    """Display chat message"""
    css_class = "user-message" if role == "user" else "assistant-message"
    role_label = "You" if role == "user" else "AI Assistant"

    st.markdown(f"""
    <div class="chat-message {css_class}">
        <div class="message-header">{role_label}</div>
        <div>{content}</div>
    </div>
    """, unsafe_allow_html=True)

    if sources:
        st.markdown("**Sources:**")
        for source in sources:
            st.markdown(f'<span class="source-tag">{source}</span>', unsafe_allow_html=True)

    if suggestions:
        st.markdown("**Suggested follow-ups:**")
        cols = st.columns(len(suggestions))
        for i, suggestion in enumerate(suggestions):
            with cols[i]:
                if st.button(suggestion, key=f"suggestion_{i}_{datetime.now().timestamp()}"):
                    return suggestion
    return None


def run_async(coro):
    """Run async function in sync context"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


def main():
    """Main application"""
    init_session_state()

    st.title("🤖 AI Assistant")
    st.markdown("Ask questions, get insights, and generate reports for your solar PPA project.")

    # Sidebar
    with st.sidebar:
        st.header("Configuration")

        # API Key input
        api_key = st.text_input(
            "GenSpark API Key",
            type="password",
            help="Enter your GenSpark API key. Get one at https://genspark.ai"
        )

        if api_key:
            import os
            os.environ["GENSPARK_API_KEY"] = api_key
            st.success("API key configured")

        st.divider()

        # Mode selection
        mode = st.radio(
            "Mode",
            ["💬 Chat", "📊 Reports", "⚙️ Settings"],
            index=0
        )

        st.divider()

        # Project context
        st.subheader("Project Context")

        projects = st.session_state.context_manager.list_projects()

        if projects:
            project_options = {p['name']: p['id'] for p in projects}
            selected_project = st.selectbox(
                "Active Project",
                options=list(project_options.keys())
            )

            if selected_project:
                project_id = project_options[selected_project]
                st.session_state.context_manager.set_active_project(project_id)
                st.session_state.project_context = st.session_state.context_manager.get_active_project()
                st.success(f"Using project: {selected_project}")
        else:
            st.info("No projects loaded. Create a project to enable context-aware responses.")

            with st.expander("Create Sample Project"):
                if st.button("Create Sample Project"):
                    # Create sample project
                    project = st.session_state.context_manager.create_project(
                        project_id="sample_001",
                        project_name="Sample Solar PPA Project",
                        site_info={
                            "location": "California",
                            "area": "10,000 sq ft",
                            "orientation": "South-facing"
                        },
                        system_design={
                            "capacity": "500 kW",
                            "panel_count": 1250,
                            "inverter_type": "String inverters"
                        },
                        financial_metrics={
                            "npv": "$1,250,000",
                            "irr": "12.5%",
                            "payback": "7.2 years",
                            "lcoe": "$0.08/kWh"
                        }
                    )
                    st.success("Sample project created!")
                    st.rerun()

    # Main content
    if mode == "💬 Chat":
        render_chat_mode()
    elif mode == "📊 Reports":
        render_reports_mode()
    elif mode == "⚙️ Settings":
        render_settings_mode()


def render_chat_mode():
    """Render chat interface"""
    st.header("Chat with AI Assistant")

    # Conversation management
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        conversations = st.session_state.chat_interface.list_conversations()
        if conversations:
            conv_options = {c['title']: c['id'] for c in conversations}
            selected_conv = st.selectbox(
                "Conversation",
                options=["New Conversation"] + list(conv_options.keys())
            )

            if selected_conv != "New Conversation":
                conv_id = conv_options[selected_conv]
                st.session_state.current_conversation = conv_id
                st.session_state.chat_interface.set_conversation(conv_id)

                # Load messages
                messages = st.session_state.chat_interface.get_conversation_history(conv_id)
                st.session_state.messages = [
                    {"role": msg.role, "content": msg.content}
                    for msg in messages
                ]

    with col2:
        if st.button("New Conversation", use_container_width=True):
            conv_id = st.session_state.chat_interface.start_conversation()
            st.session_state.current_conversation = conv_id
            st.session_state.messages = []
            st.success("New conversation started")
            st.rerun()

    with col3:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            if st.session_state.current_conversation:
                st.session_state.chat_interface.clear_conversation(
                    st.session_state.current_conversation
                )
            st.rerun()

    st.divider()

    # Quick actions
    st.subheader("Quick Actions")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("📊 Financial Overview", use_container_width=True):
            st.session_state.messages.append({
                "role": "user",
                "content": "What are the key financial metrics for this project?"
            })

    with col2:
        if st.button("⚙️ Technical Details", use_container_width=True):
            st.session_state.messages.append({
                "role": "user",
                "content": "Explain the technical specifications of this system."
            })

    with col3:
        if st.button("⚠️ Risk Analysis", use_container_width=True):
            st.session_state.messages.append({
                "role": "user",
                "content": "What are the main risks for this project?"
            })

    with col4:
        if st.button("💡 Recommendations", use_container_width=True):
            st.session_state.messages.append({
                "role": "user",
                "content": "What optimizations do you recommend?"
            })

    st.divider()

    # Chat messages container
    chat_container = st.container()

    with chat_container:
        # Display messages
        for i, message in enumerate(st.session_state.messages):
            suggestion_clicked = display_message(
                message["role"],
                message["content"],
                message.get("sources"),
                message.get("suggestions")
            )

            if suggestion_clicked:
                st.session_state.messages.append({
                    "role": "user",
                    "content": suggestion_clicked
                })
                st.rerun()

    # Chat input
    user_input = st.chat_input("Ask a question about your solar PPA project...")

    if user_input or (st.session_state.messages and st.session_state.messages[-1]["role"] == "user"):
        # Get the query
        if user_input:
            query = user_input
            st.session_state.messages.append({
                "role": "user",
                "content": query
            })
        else:
            query = st.session_state.messages[-1]["content"]

        # Generate response
        with st.spinner("Thinking..."):
            try:
                response: ChatResponse = run_async(
                    st.session_state.chat_interface.chat(
                        query,
                        conversation_id=st.session_state.current_conversation
                    )
                )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response.content,
                    "sources": response.sources,
                    "suggestions": response.suggestions
                })

                st.rerun()

            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.info("Make sure you've configured your API key in the sidebar.")


def render_reports_mode():
    """Render reports interface"""
    st.header("Generate Reports")

    # Report type selection
    report_type = st.selectbox(
        "Report Type",
        [
            "Executive Summary",
            "Technical Feasibility",
            "Financial Analysis",
            "Risk Assessment",
            "Component Selection Rationale",
            "Optimization Recommendations",
            "Sensitivity Analysis Interpretation",
            "Investment Pitch",
            "Comprehensive Report"
        ]
    )

    st.divider()

    # Report parameters
    with st.expander("Report Configuration", expanded=True):
        col1, col2 = st.columns(2)

        with col1:
            include_charts = st.checkbox("Include Charts", value=True)
            include_tables = st.checkbox("Include Tables", value=True)

        with col2:
            export_format = st.selectbox(
                "Export Format",
                ["Markdown", "HTML", "JSON"]
            )

        # Project data input
        st.subheader("Project Data")

        # Check if we have project context
        if st.session_state.project_context:
            st.success("Using active project context")
            use_context = True
        else:
            st.warning("No active project. Using manual input.")
            use_context = False

        # Manual data input (simplified)
        with st.expander("Manual Data Input" if use_context else "Project Data", expanded=not use_context):
            project_data = {}

            if report_type in ["Executive Summary", "Comprehensive Report"]:
                project_data["project_details"] = st.text_area(
                    "Project Details",
                    value=json.dumps(st.session_state.project_context.to_dict() if use_context else {}, indent=2)
                )

            if report_type in ["Financial Analysis", "Executive Summary", "Comprehensive Report"]:
                col1, col2 = st.columns(2)
                with col1:
                    project_data["npv"] = st.text_input("NPV", value="$1,250,000")
                    project_data["irr"] = st.text_input("IRR", value="12.5%")
                with col2:
                    project_data["payback"] = st.text_input("Payback Period", value="7.2 years")
                    project_data["lcoe"] = st.text_input("LCOE", value="$0.08/kWh")

    # Generate button
    if st.button("Generate Report", type="primary", use_container_width=True):
        with st.spinner(f"Generating {report_type}..."):
            try:
                # Prepare project data
                if use_context:
                    data = st.session_state.project_context.to_dict()
                else:
                    data = project_data

                # Generate report based on type
                if report_type == "Executive Summary":
                    result = run_async(
                        st.session_state.report_generator.generate_executive_summary(data)
                    )
                elif report_type == "Technical Feasibility":
                    result = run_async(
                        st.session_state.report_generator.generate_technical_feasibility(data)
                    )
                elif report_type == "Financial Analysis":
                    result = run_async(
                        st.session_state.report_generator.generate_financial_analysis(data)
                    )
                elif report_type == "Risk Assessment":
                    result = run_async(
                        st.session_state.report_generator.generate_risk_assessment(data)
                    )
                elif report_type == "Comprehensive Report":
                    results = run_async(
                        st.session_state.report_generator.generate_comprehensive_report(data)
                    )
                    # Display all sections
                    for section_name, section_result in results.items():
                        if section_result:
                            st.subheader(section_name.replace("_", " ").title())
                            st.markdown(section_result.raw_text)
                            st.divider()
                    st.success("Comprehensive report generated!")
                    return

                else:
                    st.error("Report type not yet implemented")
                    return

                # Display result
                st.success(f"{report_type} generated successfully!")
                st.divider()

                st.markdown(result.raw_text)

                # Export options
                st.divider()
                col1, col2 = st.columns([3, 1])

                with col1:
                    filename = st.text_input(
                        "Filename",
                        value=f"{report_type.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}"
                    )

                with col2:
                    if st.button("Export", use_container_width=True):
                        # Export report
                        format_map = {
                            "Markdown": ReportFormat.MARKDOWN,
                            "HTML": ReportFormat.HTML,
                            "JSON": ReportFormat.JSON
                        }

                        output_path = f"./reports/{filename}.{export_format.lower()}"

                        run_async(
                            st.session_state.report_generator.export_report(
                                result,
                                output_path,
                                format_map[export_format],
                                title=report_type
                            )
                        )

                        st.success(f"Report exported to {output_path}")

            except Exception as e:
                st.error(f"Error generating report: {str(e)}")
                st.info("Make sure you've configured your API key in the sidebar.")


def render_settings_mode():
    """Render settings interface"""
    st.header("Settings")

    # Context management
    st.subheader("Context Management")

    with st.expander("Project Context", expanded=True):
        projects = st.session_state.context_manager.list_projects()

        if projects:
            st.write("**Available Projects:**")
            for project in projects:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"• {project['name']} (ID: {project['id']})")
                with col2:
                    if st.button("Delete", key=f"del_{project['id']}"):
                        # Delete project logic would go here
                        st.warning("Delete functionality not implemented")

        st.divider()

        # Create new project
        st.write("**Create New Project:**")

        with st.form("new_project_form"):
            project_id = st.text_input("Project ID")
            project_name = st.text_input("Project Name")

            if st.form_submit_button("Create Project"):
                if project_id and project_name:
                    st.session_state.context_manager.create_project(
                        project_id=project_id,
                        project_name=project_name
                    )
                    st.success(f"Project '{project_name}' created!")
                    st.rerun()
                else:
                    st.error("Please provide both ID and name")

    # Cache management
    st.subheader("Cache Management")

    with st.expander("Response Cache"):
        if hasattr(st.session_state.chat_interface.client, 'get_cache_stats'):
            stats = st.session_state.chat_interface.client.get_cache_stats()
            st.write(f"**Cache Size:** {stats.get('size', 0)} entries")
            st.write(f"**Cache Enabled:** {stats.get('enabled', False)}")

            if st.button("Clear Cache"):
                st.session_state.chat_interface.client.clear_cache()
                st.success("Cache cleared!")
                st.rerun()

    # Export/Import
    st.subheader("Data Management")

    with st.expander("Export/Import"):
        col1, col2 = st.columns(2)

        with col1:
            st.write("**Export Project:**")
            if st.session_state.project_context:
                if st.button("Export Current Project"):
                    output_path = f"./exports/project_{st.session_state.project_context.project_id}.json"
                    st.session_state.context_manager.export_project(
                        st.session_state.project_context.project_id,
                        output_path
                    )
                    st.success(f"Exported to {output_path}")

        with col2:
            st.write("**Import Project:**")
            uploaded_file = st.file_uploader("Choose JSON file", type="json")
            if uploaded_file:
                import tempfile
                with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmp:
                    tmp.write(uploaded_file.getvalue())
                    tmp_path = tmp.name

                project = st.session_state.context_manager.import_project(tmp_path)
                if project:
                    st.success(f"Imported project: {project.project_name}")
                else:
                    st.error("Import failed")

    # About
    st.subheader("About")
    st.markdown("""
    **GenSpark AI Orchestration Layer v1.0.0**

    This AI assistant provides:
    - Natural language queries about your project
    - Automated report generation
    - Financial and technical analysis
    - Risk assessment and recommendations
    - Multi-agent coordination

    Powered by GenSpark AI.
    """)


if __name__ == "__main__":
    main()
