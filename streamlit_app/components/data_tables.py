"""
Data table components for the Solar PPA Financial Platform
"""
import streamlit as st
import pandas as pd
from typing import List, Dict, Any, Optional


def render_sortable_table(df: pd.DataFrame, title: str = "", key: Optional[str] = None):
    """Render a sortable, filterable data table

    Args:
        df: Pandas DataFrame to display
        title: Optional table title
        key: Unique key for the table widget
    """
    if title:
        st.subheader(title)

    # Display the dataframe with sorting and filtering
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=False,
        key=key
    )


def render_editable_table(data: List[Dict[str, Any]], columns: List[str],
                         key: str = "editable_table") -> pd.DataFrame:
    """Render an editable data table

    Args:
        data: List of dictionaries representing table rows
        columns: List of column names
        key: Unique key for the editor widget

    Returns:
        Updated DataFrame from the editor
    """
    if not data:
        data = [{col: "" for col in columns}]

    df = pd.DataFrame(data)

    edited_df = st.data_editor(
        df,
        num_rows="dynamic",
        use_container_width=True,
        key=key,
        hide_index=False
    )

    return edited_df


def create_financial_summary_table(financial_data: Dict[str, Any]) -> pd.DataFrame:
    """Create financial summary table

    Args:
        financial_data: Financial model dictionary

    Returns:
        Formatted DataFrame
    """
    data = {
        'Metric': [
            'PPA Rate',
            'Escalation Rate',
            'Project Lifetime',
            'Discount Rate',
            'Net Present Value (NPV)',
            'Internal Rate of Return (IRR)',
            'Payback Period',
            'Levelized Cost of Energy (LCOE)'
        ],
        'Value': [
            f"${financial_data.get('ppa_rate', 0):.4f}/kWh",
            f"{financial_data.get('escalation_rate', 0):.2f}%",
            f"{financial_data.get('project_lifetime', 25)} years",
            f"{financial_data.get('discount_rate', 0):.2f}%",
            f"${financial_data.get('npv', 0):,.2f}",
            f"{financial_data.get('irr', 0):.2f}%",
            f"{financial_data.get('payback_period', 0):.1f} years",
            f"${financial_data.get('lcoe', 0):.4f}/kWh"
        ],
        'Status': [
            '✓',
            '✓',
            '✓',
            '✓',
            '✅' if financial_data.get('npv', 0) > 0 else '❌',
            '✅' if financial_data.get('irr', 0) > 10 else '⚠️',
            '✅' if financial_data.get('payback_period', 0) < 10 else '⚠️',
            '✓'
        ]
    }

    return pd.DataFrame(data)


def create_cost_table(cost_data: Dict[str, Any]) -> pd.DataFrame:
    """Create detailed cost breakdown table

    Args:
        cost_data: Cost data dictionary

    Returns:
        Formatted DataFrame
    """
    capex = cost_data.get('capex', {})
    opex = cost_data.get('opex', {})

    data = {
        'Category': [
            'Solar Panels',
            'Inverters',
            'Mounting System',
            'Electrical/BOS',
            'Installation Labor',
            'Soft Costs (permits, design)',
            'TOTAL CAPEX',
            '',
            'Annual Maintenance',
            'Insurance',
            'Monitoring System',
            'Repairs & Replacement',
            'TOTAL ANNUAL OPEX'
        ],
        'Amount ($)': [
            capex.get('panels', 0),
            capex.get('inverters', 0),
            capex.get('mounting', 0),
            capex.get('electrical', 0),
            capex.get('installation', 0),
            capex.get('soft_costs', 0),
            capex.get('total', 0),
            0,
            opex.get('maintenance', 0),
            opex.get('insurance', 0),
            opex.get('monitoring', 0),
            opex.get('repairs', 0),
            opex.get('total_annual', 0)
        ],
        'Notes': [
            'Equipment cost',
            'DC to AC conversion',
            'Racking & structure',
            'Balance of system',
            'Labor & commissioning',
            'Permits, design, fees',
            '',
            '',
            'Regular O&M',
            'Property & liability',
            'Remote monitoring',
            'Component replacement',
            ''
        ]
    }

    df = pd.DataFrame(data)

    # Format the amounts
    df['Amount ($)'] = df['Amount ($)'].apply(lambda x: f'${x:,.2f}' if x != 0 else '')

    return df


def create_energy_production_table(energy_data: Dict[str, Any],
                                   monthly_generation: List[float]) -> pd.DataFrame:
    """Create energy production summary table

    Args:
        energy_data: Energy model dictionary
        monthly_generation: List of 12 monthly generation values

    Returns:
        Formatted DataFrame
    """
    months = ['January', 'February', 'March', 'April', 'May', 'June',
              'July', 'August', 'September', 'October', 'November', 'December']

    if not monthly_generation or len(monthly_generation) != 12:
        monthly_generation = [0] * 12

    # Calculate percentage of annual
    annual_total = sum(monthly_generation)
    percentages = [(val / annual_total * 100) if annual_total > 0 else 0
                   for val in monthly_generation]

    data = {
        'Month': months,
        'Generation (kWh)': [f'{val:,.0f}' for val in monthly_generation],
        '% of Annual': [f'{pct:.1f}%' for pct in percentages]
    }

    df = pd.DataFrame(data)

    # Add totals row
    totals = pd.DataFrame({
        'Month': ['ANNUAL TOTAL'],
        'Generation (kWh)': [f'{annual_total:,.0f}'],
        '% of Annual': ['100.0%']
    })

    return pd.concat([df, totals], ignore_index=True)


def create_cash_flow_table(years: int, cash_flows: List[float],
                           revenue: List[float], opex: List[float]) -> pd.DataFrame:
    """Create detailed cash flow table

    Args:
        years: Number of years
        cash_flows: List of net cash flows
        revenue: List of annual revenues
        opex: List of annual operating expenses

    Returns:
        Formatted DataFrame
    """
    if not cash_flows:
        cash_flows = [0] * years
    if not revenue:
        revenue = [0] * years
    if not opex:
        opex = [0] * years

    # Calculate cumulative
    cumulative = []
    total = 0
    for cf in cash_flows:
        total += cf
        cumulative.append(total)

    data = {
        'Year': list(range(len(cash_flows))),
        'Revenue ($)': [f'${r:,.2f}' for r in revenue],
        'OPEX ($)': [f'${o:,.2f}' for o in opex],
        'Net Cash Flow ($)': [f'${cf:,.2f}' for cf in cash_flows],
        'Cumulative ($)': [f'${cum:,.2f}' for cum in cumulative]
    }

    return pd.DataFrame(data)


def create_risk_register_table(risks: List[Dict[str, Any]]) -> pd.DataFrame:
    """Create risk register table

    Args:
        risks: List of risk dictionaries

    Returns:
        Formatted DataFrame
    """
    if not risks:
        risks = [{
            'category': 'Technical',
            'description': 'No risks defined',
            'probability': 0,
            'impact': 0,
            'mitigation': 'N/A'
        }]

    df = pd.DataFrame(risks)

    # Add risk score column
    if 'probability' in df.columns and 'impact' in df.columns:
        df['Risk Score'] = df['probability'] * df['impact']

        # Add severity classification
        df['Severity'] = df['Risk Score'].apply(
            lambda x: 'High' if x > 50 else 'Medium' if x > 20 else 'Low'
        )

    # Capitalize column names
    df.columns = [col.replace('_', ' ').title() for col in df.columns]

    return df


def create_comparison_table(scenarios: Dict[str, Dict[str, float]]) -> pd.DataFrame:
    """Create scenario comparison table

    Args:
        scenarios: Dictionary of scenario_name: {metric: value}

    Returns:
        Formatted DataFrame
    """
    if not scenarios:
        return pd.DataFrame()

    df = pd.DataFrame(scenarios).T

    # Format numeric columns
    for col in df.columns:
        if df[col].dtype in ['float64', 'int64']:
            if 'rate' in col.lower() or 'irr' in col.lower():
                df[col] = df[col].apply(lambda x: f'{x:.2f}%')
            elif 'npv' in col.lower() or 'cost' in col.lower():
                df[col] = df[col].apply(lambda x: f'${x:,.2f}')
            else:
                df[col] = df[col].apply(lambda x: f'{x:,.2f}')

    return df


def create_module_status_table(module_status: Dict[int, str]) -> pd.DataFrame:
    """Create module completion status table

    Args:
        module_status: Dictionary of module_number: status

    Returns:
        Formatted DataFrame
    """
    module_names = {
        1: 'Site Assessment',
        2: 'Energy Modeling',
        3: 'Cost Estimation',
        4: 'Financial Modeling',
        5: 'Risk Analysis',
        6: 'Contract Terms',
        7: 'Reporting',
        8: 'Dashboard'
    }

    status_emoji = {
        'complete': '✅',
        'in_progress': '🔄',
        'pending': '⏳',
        'error': '❌'
    }

    data = {
        'Module': [f"{num}. {name}" for num, name in module_names.items()],
        'Status': [status_emoji.get(module_status.get(num, 'pending'), '⏳')
                   for num in range(1, 9)],
        'Status Text': [module_status.get(num, 'pending').title()
                        for num in range(1, 9)]
    }

    return pd.DataFrame(data)
