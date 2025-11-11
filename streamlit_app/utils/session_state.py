"""
Session state management for the Solar PPA Financial Platform
Handles data persistence across pages and sessions
"""
import streamlit as st
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional


def initialize_session_state():
    """Initialize all session state variables"""

    # Project metadata
    if 'project_name' not in st.session_state:
        st.session_state.project_name = ""

    if 'project_created' not in st.session_state:
        st.session_state.project_created = datetime.now().isoformat()

    if 'last_modified' not in st.session_state:
        st.session_state.last_modified = datetime.now().isoformat()

    # Module completion tracking
    if 'module_status' not in st.session_state:
        st.session_state.module_status = {
            1: "pending",
            2: "pending",
            3: "pending",
            4: "pending",
            5: "pending",
            6: "pending",
            7: "pending",
            8: "pending"
        }

    # Module 1: Site Assessment
    if 'site_data' not in st.session_state:
        st.session_state.site_data = {
            'location': '',
            'coordinates': {'lat': 0.0, 'lon': 0.0},
            'area_sqm': 0.0,
            'roof_type': '',
            'orientation': '',
            'tilt_angle': 0.0,
            'shading_analysis': {},
            'solar_irradiance': 0.0,
            'annual_sunshine_hours': 0.0
        }

    # Module 2: Energy Modeling
    if 'energy_model' not in st.session_state:
        st.session_state.energy_model = {
            'system_capacity_kw': 0.0,
            'panel_efficiency': 0.0,
            'degradation_rate': 0.0,
            'performance_ratio': 0.0,
            'annual_generation_kwh': 0.0,
            'monthly_generation': [],
            'lifetime_generation': 0.0
        }

    # Module 3: Cost Estimation
    if 'cost_data' not in st.session_state:
        st.session_state.cost_data = {
            'capex': {
                'panels': 0.0,
                'inverters': 0.0,
                'mounting': 0.0,
                'electrical': 0.0,
                'installation': 0.0,
                'soft_costs': 0.0,
                'total': 0.0
            },
            'opex': {
                'maintenance': 0.0,
                'insurance': 0.0,
                'monitoring': 0.0,
                'repairs': 0.0,
                'total_annual': 0.0
            }
        }

    # Module 4: Financial Modeling
    if 'financial_model' not in st.session_state:
        st.session_state.financial_model = {
            'ppa_rate': 0.0,
            'escalation_rate': 0.0,
            'project_lifetime': 25,
            'discount_rate': 0.0,
            'revenue_projections': [],
            'cash_flows': [],
            'npv': 0.0,
            'irr': 0.0,
            'payback_period': 0.0,
            'lcoe': 0.0
        }

    # Module 5: Risk Analysis
    if 'risk_analysis' not in st.session_state:
        st.session_state.risk_analysis = {
            'technical_risks': [],
            'financial_risks': [],
            'regulatory_risks': [],
            'sensitivity_analysis': {},
            'monte_carlo_results': {},
            'risk_mitigation': []
        }

    # Module 6: Contract Terms
    if 'contract_terms' not in st.session_state:
        st.session_state.contract_terms = {
            'ppa_duration': 25,
            'ppa_structure': '',
            'payment_terms': '',
            'termination_clauses': [],
            'performance_guarantees': {},
            'insurance_requirements': []
        }

    # Module 7: Reporting
    if 'reports' not in st.session_state:
        st.session_state.reports = {
            'executive_summary': '',
            'technical_report': '',
            'financial_report': '',
            'generated_reports': []
        }

    # Module 8: Dashboard
    if 'dashboard_config' not in st.session_state:
        st.session_state.dashboard_config = {
            'widgets': [],
            'layout': 'default',
            'refresh_interval': 300
        }

    # User preferences
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False

    if 'show_tooltips' not in st.session_state:
        st.session_state.show_tooltips = True


def update_module_status(module_number: int, status: str):
    """Update the status of a specific module

    Args:
        module_number: Module number (1-8)
        status: One of 'pending', 'in_progress', 'complete', 'error'
    """
    if 'module_status' not in st.session_state:
        initialize_session_state()

    st.session_state.module_status[module_number] = status
    st.session_state.last_modified = datetime.now().isoformat()


def get_module_status(module_number: int) -> str:
    """Get the status of a specific module"""
    if 'module_status' not in st.session_state:
        initialize_session_state()

    return st.session_state.module_status.get(module_number, "pending")


def get_completion_percentage() -> float:
    """Calculate overall project completion percentage"""
    if 'module_status' not in st.session_state:
        initialize_session_state()

    completed = sum(1 for status in st.session_state.module_status.values()
                   if status == "complete")
    return (completed / 8) * 100


def save_project_data(filepath: str) -> bool:
    """Save all session state data to a JSON file

    Args:
        filepath: Path to save the project data

    Returns:
        True if successful, False otherwise
    """
    try:
        data = {
            'project_name': st.session_state.project_name,
            'project_created': st.session_state.project_created,
            'last_modified': datetime.now().isoformat(),
            'module_status': st.session_state.module_status,
            'site_data': st.session_state.site_data,
            'energy_model': st.session_state.energy_model,
            'cost_data': st.session_state.cost_data,
            'financial_model': st.session_state.financial_model,
            'risk_analysis': st.session_state.risk_analysis,
            'contract_terms': st.session_state.contract_terms,
            'reports': st.session_state.reports,
            'dashboard_config': st.session_state.dashboard_config
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

        return True
    except Exception as e:
        st.error(f"Error saving project data: {str(e)}")
        return False


def load_project_data(filepath: str) -> bool:
    """Load project data from a JSON file

    Args:
        filepath: Path to load the project data from

    Returns:
        True if successful, False otherwise
    """
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)

        # Update session state with loaded data
        st.session_state.project_name = data.get('project_name', '')
        st.session_state.project_created = data.get('project_created', '')
        st.session_state.last_modified = data.get('last_modified', '')
        st.session_state.module_status = data.get('module_status', {})
        st.session_state.site_data = data.get('site_data', {})
        st.session_state.energy_model = data.get('energy_model', {})
        st.session_state.cost_data = data.get('cost_data', {})
        st.session_state.financial_model = data.get('financial_model', {})
        st.session_state.risk_analysis = data.get('risk_analysis', {})
        st.session_state.contract_terms = data.get('contract_terms', {})
        st.session_state.reports = data.get('reports', {})
        st.session_state.dashboard_config = data.get('dashboard_config', {})

        return True
    except Exception as e:
        st.error(f"Error loading project data: {str(e)}")
        return False


def clear_session_state():
    """Clear all session state data"""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    initialize_session_state()


def get_session_summary() -> Dict[str, Any]:
    """Get a summary of current session state"""
    return {
        'project_name': st.session_state.get('project_name', 'Untitled'),
        'created': st.session_state.get('project_created', 'Unknown'),
        'last_modified': st.session_state.get('last_modified', 'Unknown'),
        'completion': get_completion_percentage(),
        'modules_complete': sum(1 for status in st.session_state.module_status.values()
                               if status == "complete"),
        'total_modules': 8
    }
