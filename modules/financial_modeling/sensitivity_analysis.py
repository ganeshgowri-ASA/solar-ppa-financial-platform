"""
Sensitivity Analysis for Solar PPA Projects

Performs sensitivity analysis on key variables including CAPEX, tariff, generation,
interest rates, and OPEX escalation. Generates tornado charts and spider diagrams.
"""

from typing import Dict, List, Optional, Tuple, Callable
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass


@dataclass
class SensitivityParameter:
    """Definition of a parameter for sensitivity analysis"""
    name: str
    base_value: float
    variation_range: List[float]  # Percentage variations, e.g., [-10, -5, 0, 5, 10]
    unit: str = ""


class SensitivityAnalysis:
    """
    Comprehensive sensitivity analysis for solar PPA projects

    Tests impact of key variables on project metrics (IRR, NPV, DSCR, etc.)
    and generates visualization including tornado charts and spider diagrams.
    """

    def __init__(self):
        """Initialize sensitivity analysis"""
        self._results = None
        self._base_metrics = None

    def analyze_single_variable(
        self,
        parameter_name: str,
        base_value: float,
        variation_range: List[float],
        calculation_function: Callable,
        metric_names: List[str] = None
    ) -> pd.DataFrame:
        """
        Analyze sensitivity for a single variable

        Args:
            parameter_name: Name of parameter being varied
            base_value: Base/reference value
            variation_range: List of percentage variations (e.g., [-10, -5, 0, 5, 10])
            calculation_function: Function that takes varied value and returns metrics dict
            metric_names: List of metric names to extract from results

        Returns:
            DataFrame with variation results
        """
        if metric_names is None:
            metric_names = ['equity_irr_percent', 'project_npv', 'lcoe']

        results = []

        for variation_pct in variation_range:
            # Calculate varied value
            factor = 1 + (variation_pct / 100)
            varied_value = base_value * factor

            # Run calculation with varied parameter
            metrics = calculation_function(varied_value)

            # Extract specified metrics
            result_row = {
                'parameter': parameter_name,
                'variation_percent': variation_pct,
                'value': varied_value,
            }

            for metric_name in metric_names:
                result_row[metric_name] = metrics.get(metric_name, 0)

            results.append(result_row)

        return pd.DataFrame(results)

    def analyze_multiple_variables(
        self,
        parameters: List[SensitivityParameter],
        calculation_function: Callable,
        metric_names: List[str] = None
    ) -> Dict[str, pd.DataFrame]:
        """
        Analyze sensitivity for multiple variables

        Args:
            parameters: List of SensitivityParameter objects
            calculation_function: Function that takes (param_name, varied_value) and returns metrics
            metric_names: List of metric names to extract

        Returns:
            Dictionary mapping parameter names to result DataFrames
        """
        if metric_names is None:
            metric_names = ['equity_irr_percent', 'project_npv', 'lcoe']

        results = {}

        for param in parameters:
            param_results = []

            for variation_pct in param.variation_range:
                factor = 1 + (variation_pct / 100)
                varied_value = param.base_value * factor

                # Run calculation
                metrics = calculation_function(param.name, varied_value)

                result_row = {
                    'parameter': param.name,
                    'variation_percent': variation_pct,
                    'value': varied_value,
                }

                for metric_name in metric_names:
                    result_row[metric_name] = metrics.get(metric_name, 0)

                param_results.append(result_row)

            results[param.name] = pd.DataFrame(param_results)

        self._results = results
        return results

    def create_tornado_chart(
        self,
        results: Dict[str, pd.DataFrame],
        metric_name: str,
        base_value: float,
        title: str = "Tornado Chart",
        figsize: Tuple[int, int] = (12, 8)
    ) -> plt.Figure:
        """
        Create tornado chart showing impact of variables

        Args:
            results: Dictionary of sensitivity results by parameter
            metric_name: Name of metric to plot (e.g., 'equity_irr_percent')
            base_value: Base value of the metric
            title: Chart title
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        # Calculate ranges for each parameter
        ranges = []

        for param_name, df in results.items():
            if metric_name not in df.columns:
                continue

            min_val = df[metric_name].min()
            max_val = df[metric_name].max()

            # Calculate deviations from base
            low_impact = min_val - base_value
            high_impact = max_val - base_value

            # Get the variation percentages
            min_row = df.loc[df[metric_name].idxmin()]
            max_row = df.loc[df[metric_name].idxmax()]

            ranges.append({
                'parameter': param_name,
                'low_impact': low_impact,
                'high_impact': high_impact,
                'total_range': abs(high_impact - low_impact),
                'low_variation': min_row['variation_percent'],
                'high_variation': max_row['variation_percent'],
            })

        # Sort by total range (impact)
        ranges_df = pd.DataFrame(ranges).sort_values('total_range', ascending=True)

        # Create tornado chart
        fig, ax = plt.subplots(figsize=figsize)

        y_pos = np.arange(len(ranges_df))

        # Plot bars
        ax.barh(y_pos, ranges_df['low_impact'], left=0,
               color='#d62728', alpha=0.7, label='Downside')
        ax.barh(y_pos, ranges_df['high_impact'], left=0,
               color='#2ca02c', alpha=0.7, label='Upside')

        # Customize
        ax.set_yticks(y_pos)
        ax.set_yticklabels(ranges_df['parameter'])
        ax.set_xlabel(f'{metric_name} Impact')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.axvline(x=0, color='black', linestyle='-', linewidth=1)
        ax.legend()
        ax.grid(axis='x', alpha=0.3)

        plt.tight_layout()
        return fig

    def create_spider_diagram(
        self,
        results: Dict[str, pd.DataFrame],
        metric_name: str,
        base_value: float,
        variation_levels: List[float] = None,
        title: str = "Spider Diagram",
        figsize: Tuple[int, int] = (12, 8)
    ) -> plt.Figure:
        """
        Create spider diagram showing sensitivity curves

        Args:
            results: Dictionary of sensitivity results by parameter
            metric_name: Name of metric to plot
            base_value: Base value of the metric
            variation_levels: List of variation percentages to plot
            title: Chart title
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        if variation_levels is None:
            variation_levels = [-20, -10, -5, 0, 5, 10, 20]

        fig, ax = plt.subplots(figsize=figsize)

        colors = plt.cm.tab10(np.linspace(0, 1, len(results)))

        for (param_name, df), color in zip(results.items(), colors):
            if metric_name not in df.columns:
                continue

            # Filter to specified variation levels
            plot_df = df[df['variation_percent'].isin(variation_levels)].sort_values('variation_percent')

            if len(plot_df) > 0:
                # Calculate percentage change from base
                metric_change = ((plot_df[metric_name] - base_value) / base_value * 100)

                ax.plot(plot_df['variation_percent'], metric_change,
                       marker='o', linewidth=2, label=param_name, color=color)

        # Customize
        ax.set_xlabel('Input Variable Change (%)', fontsize=12)
        ax.set_ylabel(f'{metric_name} Change (%)', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
        ax.axvline(x=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        return fig

    def create_sensitivity_table(
        self,
        results: Dict[str, pd.DataFrame],
        metric_name: str,
        base_value: float
    ) -> pd.DataFrame:
        """
        Create formatted sensitivity table

        Args:
            results: Dictionary of sensitivity results
            metric_name: Name of metric
            base_value: Base value of metric

        Returns:
            DataFrame with sensitivity table
        """
        table_data = []

        for param_name, df in results.items():
            if metric_name not in df.columns:
                continue

            # Get base case
            base_row = df[df['variation_percent'] == 0]
            if len(base_row) > 0:
                base_metric = base_row[metric_name].iloc[0]
            else:
                base_metric = base_value

            # Get variations
            for _, row in df.iterrows():
                var_pct = row['variation_percent']
                metric_val = row[metric_name]
                change = metric_val - base_metric
                change_pct = (change / base_metric * 100) if base_metric != 0 else 0

                table_data.append({
                    'Parameter': param_name,
                    'Variation (%)': var_pct,
                    f'{metric_name}': metric_val,
                    'Change': change,
                    'Change (%)': change_pct,
                })

        return pd.DataFrame(table_data)

    def calculate_sensitivity_metrics(
        self,
        results: Dict[str, pd.DataFrame],
        metric_name: str,
        base_value: float
    ) -> pd.DataFrame:
        """
        Calculate sensitivity metrics (elasticity, etc.)

        Args:
            results: Dictionary of sensitivity results
            metric_name: Name of metric
            base_value: Base value of metric

        Returns:
            DataFrame with sensitivity metrics
        """
        metrics_data = []

        for param_name, df in results.items():
            if metric_name not in df.columns:
                continue

            # Calculate elasticity around base case
            # Elasticity = (% change in output) / (% change in input)

            base_row = df[df['variation_percent'] == 0]
            if len(base_row) == 0:
                continue

            base_metric = base_row[metric_name].iloc[0]

            # Get a positive and negative variation for elasticity calculation
            pos_var = df[df['variation_percent'] > 0].head(1)
            neg_var = df[df['variation_percent'] < 0].tail(1)

            if len(pos_var) > 0:
                pct_change_output = ((pos_var[metric_name].iloc[0] - base_metric) / base_metric * 100)
                pct_change_input = pos_var['variation_percent'].iloc[0]
                elasticity = pct_change_output / pct_change_input if pct_change_input != 0 else 0
            else:
                elasticity = 0

            # Calculate range
            min_val = df[metric_name].min()
            max_val = df[metric_name].max()
            value_range = max_val - min_val

            metrics_data.append({
                'Parameter': param_name,
                'Base Value': base_metric,
                'Min Value': min_val,
                'Max Value': max_val,
                'Range': value_range,
                'Elasticity': elasticity,
                'Sensitivity Rank': 0,  # Will be filled after sorting
            })

        metrics_df = pd.DataFrame(metrics_data)

        # Rank by range (absolute impact)
        metrics_df = metrics_df.sort_values('Range', ascending=False)
        metrics_df['Sensitivity Rank'] = range(1, len(metrics_df) + 1)

        return metrics_df

    def export_to_excel(
        self,
        results: Dict[str, pd.DataFrame],
        filepath: str,
        metric_names: List[str] = None
    ):
        """
        Export sensitivity analysis to Excel

        Args:
            results: Dictionary of sensitivity results
            filepath: Path to save Excel file
            metric_names: List of metrics to include
        """
        if metric_names is None:
            # Try to detect metric names from first result
            first_df = list(results.values())[0]
            metric_names = [col for col in first_df.columns
                          if col not in ['parameter', 'variation_percent', 'value']]

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Write each parameter's results
            for param_name, df in results.items():
                sheet_name = param_name[:31]  # Excel sheet name limit
                df.to_excel(writer, sheet_name=sheet_name, index=False)

            # Write summary tables for each metric
            for metric_name in metric_names:
                base_row = list(results.values())[0]
                base_row = base_row[base_row['variation_percent'] == 0]
                if len(base_row) > 0 and metric_name in base_row.columns:
                    base_value = base_row[metric_name].iloc[0]

                    # Sensitivity metrics
                    sensitivity_metrics = self.calculate_sensitivity_metrics(
                        results, metric_name, base_value
                    )
                    sheet_name = f'{metric_name}_summary'[:31]
                    sensitivity_metrics.to_excel(writer, sheet_name=sheet_name, index=False)


if __name__ == "__main__":
    # Example usage
    print("Sensitivity Analysis Demo")
    print("=" * 60)

    # Define parameters
    parameters = [
        SensitivityParameter('CAPEX', 250_000_000, [-10, -5, 0, 5, 10], 'INR'),
        SensitivityParameter('Tariff', 4.5, [-10, -5, 0, 5, 10], 'INR/kWh'),
        SensitivityParameter('Generation', 15_000_000, [-10, -5, 0, 5, 10], 'kWh'),
        SensitivityParameter('Interest Rate', 9.75, [-10, -5, 0, 5, 10], '%'),
        SensitivityParameter('OPEX', 150, [-10, -5, 0, 5, 10], 'INR/kW'),
    ]

    # Mock calculation function
    def mock_calc(param_name, value):
        """Mock calculation for demonstration"""
        # Simplified impact calculation
        impacts = {
            'CAPEX': -0.3,
            'Tariff': 0.5,
            'Generation': 0.4,
            'Interest Rate': -0.2,
            'OPEX': -0.1,
        }

        base_irr = 14.0
        impact = impacts.get(param_name, 0)

        # Get base parameter value
        base_param = next(p for p in parameters if p.name == param_name)
        variation = (value / base_param.base_value - 1) * 100

        # Calculate varied IRR
        varied_irr = base_irr + (variation * impact)

        return {
            'equity_irr_percent': varied_irr,
            'project_npv': 50_000_000 * (1 + variation/100 * impact),
            'lcoe': 3.8 * (1 - variation/100 * impact * 0.5),
        }

    # Run analysis
    analyzer = SensitivityAnalysis()
    results = analyzer.analyze_multiple_variables(
        parameters,
        mock_calc,
        ['equity_irr_percent', 'project_npv', 'lcoe']
    )

    print("\nSensitivity Analysis Results:")
    print("-" * 60)
    for param_name, df in results.items():
        print(f"\n{param_name}:")
        print(df.head().to_string(index=False))

    print("\n\nSensitivity Metrics (Equity IRR):")
    print("-" * 60)
    metrics = analyzer.calculate_sensitivity_metrics(results, 'equity_irr_percent', 14.0)
    print(metrics.to_string(index=False))

    print("\n✓ Sensitivity Analysis demonstration complete!")
