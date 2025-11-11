"""
Data export utilities for the Solar PPA Financial Platform
"""
import json
import pandas as pd
from datetime import datetime
from io import BytesIO
from typing import Dict, Any, Optional


def export_to_json(data: Dict[str, Any], filename: Optional[str] = None) -> str:
    """Export data to JSON format

    Args:
        data: Dictionary of data to export
        filename: Optional filename (without extension)

    Returns:
        JSON string
    """
    if filename is None:
        filename = f"solar_ppa_project_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    return json.dumps(data, indent=2)


def export_to_csv(df: pd.DataFrame) -> str:
    """Export DataFrame to CSV format

    Args:
        df: Pandas DataFrame to export

    Returns:
        CSV string
    """
    return df.to_csv(index=False)


def export_to_excel(data_frames: Dict[str, pd.DataFrame]) -> BytesIO:
    """Export multiple DataFrames to Excel with multiple sheets

    Args:
        data_frames: Dictionary of sheet_name: DataFrame pairs

    Returns:
        BytesIO object containing Excel file
    """
    output = BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for sheet_name, df in data_frames.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False)

    output.seek(0)
    return output


def create_financial_summary_df(financial_data: Dict[str, Any]) -> pd.DataFrame:
    """Create a DataFrame from financial model data

    Args:
        financial_data: Financial model dictionary

    Returns:
        Pandas DataFrame
    """
    summary = {
        'Metric': [
            'PPA Rate ($/kWh)',
            'Escalation Rate (%)',
            'Project Lifetime (years)',
            'Discount Rate (%)',
            'NPV ($)',
            'IRR (%)',
            'Payback Period (years)',
            'LCOE ($/kWh)'
        ],
        'Value': [
            f"${financial_data.get('ppa_rate', 0):.4f}",
            f"{financial_data.get('escalation_rate', 0):.2f}",
            financial_data.get('project_lifetime', 25),
            f"{financial_data.get('discount_rate', 0):.2f}",
            f"${financial_data.get('npv', 0):,.2f}",
            f"{financial_data.get('irr', 0):.2f}",
            f"{financial_data.get('payback_period', 0):.1f}",
            f"${financial_data.get('lcoe', 0):.4f}"
        ]
    }

    return pd.DataFrame(summary)


def create_cost_breakdown_df(cost_data: Dict[str, Any]) -> pd.DataFrame:
    """Create a DataFrame from cost data

    Args:
        cost_data: Cost data dictionary

    Returns:
        Pandas DataFrame
    """
    capex = cost_data.get('capex', {})
    opex = cost_data.get('opex', {})

    cost_breakdown = {
        'Category': [
            'CAPEX - Panels',
            'CAPEX - Inverters',
            'CAPEX - Mounting',
            'CAPEX - Electrical',
            'CAPEX - Installation',
            'CAPEX - Soft Costs',
            'CAPEX Total',
            '',
            'OPEX - Maintenance',
            'OPEX - Insurance',
            'OPEX - Monitoring',
            'OPEX - Repairs',
            'OPEX Annual Total'
        ],
        'Amount ($)': [
            f"{capex.get('panels', 0):,.2f}",
            f"{capex.get('inverters', 0):,.2f}",
            f"{capex.get('mounting', 0):,.2f}",
            f"{capex.get('electrical', 0):,.2f}",
            f"{capex.get('installation', 0):,.2f}",
            f"{capex.get('soft_costs', 0):,.2f}",
            f"{capex.get('total', 0):,.2f}",
            '',
            f"{opex.get('maintenance', 0):,.2f}",
            f"{opex.get('insurance', 0):,.2f}",
            f"{opex.get('monitoring', 0):,.2f}",
            f"{opex.get('repairs', 0):,.2f}",
            f"{opex.get('total_annual', 0):,.2f}"
        ]
    }

    return pd.DataFrame(cost_breakdown)


def create_energy_model_df(energy_data: Dict[str, Any]) -> pd.DataFrame:
    """Create a DataFrame from energy model data

    Args:
        energy_data: Energy model dictionary

    Returns:
        Pandas DataFrame
    """
    summary = {
        'Parameter': [
            'System Capacity (kW)',
            'Panel Efficiency (%)',
            'Degradation Rate (%/year)',
            'Performance Ratio (%)',
            'Annual Generation (kWh)',
            'Lifetime Generation (kWh)'
        ],
        'Value': [
            f"{energy_data.get('system_capacity_kw', 0):,.2f}",
            f"{energy_data.get('panel_efficiency', 0):.2f}",
            f"{energy_data.get('degradation_rate', 0):.2f}",
            f"{energy_data.get('performance_ratio', 0):.2f}",
            f"{energy_data.get('annual_generation_kwh', 0):,.0f}",
            f"{energy_data.get('lifetime_generation', 0):,.0f}"
        ]
    }

    return pd.DataFrame(summary)


def create_cash_flow_df(cash_flows: list, years: int = 25) -> pd.DataFrame:
    """Create a DataFrame from cash flow projections

    Args:
        cash_flows: List of annual cash flows
        years: Number of years

    Returns:
        Pandas DataFrame
    """
    if not cash_flows:
        cash_flows = [0] * years

    data = {
        'Year': list(range(len(cash_flows))),
        'Cash Flow ($)': [f"${cf:,.2f}" for cf in cash_flows]
    }

    return pd.DataFrame(data)


def create_executive_summary(session_state) -> str:
    """Create executive summary report

    Args:
        session_state: Streamlit session state object

    Returns:
        Formatted text summary
    """
    summary = f"""
# Executive Summary - {session_state.get('project_name', 'Solar PPA Project')}

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Project Overview
- **Location**: {session_state.site_data.get('location', 'N/A')}
- **System Capacity**: {session_state.energy_model.get('system_capacity_kw', 0):,.2f} kW
- **Annual Generation**: {session_state.energy_model.get('annual_generation_kwh', 0):,.0f} kWh

## Financial Highlights
- **Total CAPEX**: ${session_state.cost_data.get('capex', {}).get('total', 0):,.2f}
- **Annual OPEX**: ${session_state.cost_data.get('opex', {}).get('total_annual', 0):,.2f}
- **PPA Rate**: ${session_state.financial_model.get('ppa_rate', 0):.4f}/kWh
- **NPV**: ${session_state.financial_model.get('npv', 0):,.2f}
- **IRR**: {session_state.financial_model.get('irr', 0):.2f}%
- **Payback Period**: {session_state.financial_model.get('payback_period', 0):.1f} years
- **LCOE**: ${session_state.financial_model.get('lcoe', 0):.4f}/kWh

## Project Status
- **Completion**: {sum(1 for s in session_state.module_status.values() if s == 'complete')}/8 modules complete
- **Last Modified**: {session_state.get('last_modified', 'N/A')}

## Recommendations
This project requires detailed review of all modules before proceeding with contract negotiations.
"""

    return summary


def prepare_full_export(session_state) -> Dict[str, pd.DataFrame]:
    """Prepare all data for full Excel export

    Args:
        session_state: Streamlit session state object

    Returns:
        Dictionary of DataFrames for Excel export
    """
    export_data = {}

    # Financial Summary
    export_data['Financial Summary'] = create_financial_summary_df(
        session_state.financial_model
    )

    # Cost Breakdown
    export_data['Cost Breakdown'] = create_cost_breakdown_df(
        session_state.cost_data
    )

    # Energy Model
    export_data['Energy Model'] = create_energy_model_df(
        session_state.energy_model
    )

    # Cash Flow Projections
    if session_state.financial_model.get('cash_flows'):
        export_data['Cash Flow'] = create_cash_flow_df(
            session_state.financial_model['cash_flows']
        )

    return export_data
