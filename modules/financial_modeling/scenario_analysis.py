"""
Scenario Analysis for Solar PPA Projects

Performs scenario analysis including P10/P50/P90 probabilistic cases,
base/conservative/optimistic scenarios, and stress testing.
"""

from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


@dataclass
class ScenarioParameters:
    """Parameters for a specific scenario"""
    name: str
    capex_factor: float = 1.0  # Multiplier on base CAPEX
    opex_factor: float = 1.0  # Multiplier on base OPEX
    generation_factor: float = 1.0  # Multiplier on generation
    tariff_factor: float = 1.0  # Multiplier on tariff
    interest_rate_adjustment: float = 0.0  # Basis points adjustment (e.g., 50 = +0.5%)
    degradation_adjustment: float = 0.0  # Adjustment to degradation rate
    description: str = ""


class ScenarioAnalysis:
    """
    Comprehensive scenario analysis for solar PPA projects

    Analyzes different scenarios (P10/P50/P90, base/conservative/optimistic,
    stress cases) and compares outcomes.
    """

    def __init__(self):
        """Initialize scenario analysis"""
        self._scenarios = {}
        self._results = {}

    def define_p_scenarios(
        self,
        base_generation: float,
        generation_p10: float,
        generation_p50: float,
        generation_p90: float
    ) -> Dict[str, ScenarioParameters]:
        """
        Define P10/P50/P90 scenarios based on generation probabilities

        Args:
            base_generation: Base generation assumption
            generation_p10: P10 generation (10% probability of exceedance - optimistic)
            generation_p50: P50 generation (50% probability - median)
            generation_p90: P90 generation (90% probability - conservative)

        Returns:
            Dictionary of scenario parameters
        """
        scenarios = {
            'P10': ScenarioParameters(
                name='P10 - Optimistic',
                generation_factor=generation_p10 / base_generation,
                description='10% probability of exceedance - optimistic case'
            ),
            'P50': ScenarioParameters(
                name='P50 - Base Case',
                generation_factor=generation_p50 / base_generation,
                description='50% probability of exceedance - base case'
            ),
            'P90': ScenarioParameters(
                name='P90 - Conservative',
                generation_factor=generation_p90 / base_generation,
                description='90% probability of exceedance - conservative case'
            ),
        }

        self._scenarios.update(scenarios)
        return scenarios

    def define_standard_scenarios(self) -> Dict[str, ScenarioParameters]:
        """
        Define standard scenarios (Base, Conservative, Optimistic, Stress)

        Returns:
            Dictionary of scenario parameters
        """
        scenarios = {
            'Base': ScenarioParameters(
                name='Base Case',
                description='Expected base case scenario'
            ),
            'Conservative': ScenarioParameters(
                name='Conservative',
                capex_factor=1.10,  # 10% higher CAPEX
                opex_factor=1.10,  # 10% higher OPEX
                generation_factor=0.95,  # 5% lower generation
                tariff_factor=1.0,
                interest_rate_adjustment=50,  # +0.5% interest rate
                degradation_adjustment=0.1,  # Higher degradation
                description='Conservative assumptions across all parameters'
            ),
            'Optimistic': ScenarioParameters(
                name='Optimistic',
                capex_factor=0.95,  # 5% lower CAPEX
                opex_factor=0.95,  # 5% lower OPEX
                generation_factor=1.05,  # 5% higher generation
                tariff_factor=1.0,
                interest_rate_adjustment=-25,  # -0.25% interest rate
                degradation_adjustment=-0.1,  # Lower degradation
                description='Optimistic assumptions across all parameters'
            ),
            'Stress': ScenarioParameters(
                name='Stress Test',
                capex_factor=1.20,  # 20% higher CAPEX
                opex_factor=1.15,  # 15% higher OPEX
                generation_factor=0.90,  # 10% lower generation
                tariff_factor=0.95,  # 5% lower tariff
                interest_rate_adjustment=100,  # +1% interest rate
                degradation_adjustment=0.2,  # Much higher degradation
                description='Stress test with adverse conditions'
            ),
        }

        self._scenarios.update(scenarios)
        return scenarios

    def add_custom_scenario(
        self,
        scenario_name: str,
        parameters: ScenarioParameters
    ):
        """
        Add a custom scenario

        Args:
            scenario_name: Name/key for the scenario
            parameters: ScenarioParameters object
        """
        self._scenarios[scenario_name] = parameters

    def run_scenarios(
        self,
        calculation_function: Callable,
        base_inputs: Dict
    ) -> Dict[str, Dict]:
        """
        Run all defined scenarios

        Args:
            calculation_function: Function that takes scenario params and base inputs,
                                 returns metrics dictionary
            base_inputs: Dictionary of base input values

        Returns:
            Dictionary mapping scenario names to results
        """
        results = {}

        for scenario_name, params in self._scenarios.items():
            # Run calculation for this scenario
            scenario_results = calculation_function(params, base_inputs)
            results[scenario_name] = scenario_results

        self._results = results
        return results

    def compare_scenarios(
        self,
        metric_names: List[str] = None
    ) -> pd.DataFrame:
        """
        Create comparison table of scenarios

        Args:
            metric_names: List of metrics to compare

        Returns:
            DataFrame with scenario comparison
        """
        if not self._results:
            raise ValueError("Run scenarios first using run_scenarios()")

        if metric_names is None:
            # Use all metrics from first result
            first_result = list(self._results.values())[0]
            metric_names = list(first_result.keys())

        comparison_data = []

        for scenario_name, results in self._results.items():
            row = {'Scenario': scenario_name}

            for metric_name in metric_names:
                row[metric_name] = results.get(metric_name, 0)

            comparison_data.append(row)

        return pd.DataFrame(comparison_data)

    def calculate_scenario_statistics(
        self,
        metric_name: str
    ) -> Dict[str, float]:
        """
        Calculate statistics across scenarios for a specific metric

        Args:
            metric_name: Name of metric to analyze

        Returns:
            Dictionary with statistics
        """
        if not self._results:
            raise ValueError("Run scenarios first using run_scenarios()")

        values = []
        for results in self._results.values():
            if metric_name in results:
                values.append(results[metric_name])

        if not values:
            return {}

        return {
            'min': min(values),
            'max': max(values),
            'mean': np.mean(values),
            'median': np.median(values),
            'std_dev': np.std(values),
            'range': max(values) - min(values),
        }

    def create_scenario_comparison_chart(
        self,
        metric_name: str,
        title: str = None,
        figsize: tuple = (12, 6)
    ) -> plt.Figure:
        """
        Create bar chart comparing scenarios

        Args:
            metric_name: Metric to plot
            title: Chart title
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        if not self._results:
            raise ValueError("Run scenarios first using run_scenarios()")

        # Extract data
        scenarios = []
        values = []

        for scenario_name, results in self._results.items():
            if metric_name in results:
                scenarios.append(scenario_name)
                values.append(results[metric_name])

        # Create chart
        fig, ax = plt.subplots(figsize=figsize)

        colors = ['#2ca02c' if 'Optimistic' in s or 'P10' in s
                 else '#d62728' if 'Stress' in s or 'P90' in s
                 else '#1f77b4'
                 for s in scenarios]

        bars = ax.bar(scenarios, values, color=colors, alpha=0.7)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}',
                   ha='center', va='bottom')

        # Customize
        if title is None:
            title = f'Scenario Comparison: {metric_name}'
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_ylabel(metric_name)
        ax.set_xlabel('Scenario')
        ax.grid(axis='y', alpha=0.3)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        return fig

    def create_waterfall_chart(
        self,
        base_scenario: str,
        comparison_scenarios: List[str],
        metric_name: str,
        figsize: tuple = (12, 6)
    ) -> plt.Figure:
        """
        Create waterfall chart showing progression from base to other scenarios

        Args:
            base_scenario: Name of base scenario
            comparison_scenarios: List of scenarios to compare
            metric_name: Metric to plot
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        if not self._results:
            raise ValueError("Run scenarios first using run_scenarios()")

        if base_scenario not in self._results:
            raise ValueError(f"Base scenario '{base_scenario}' not found")

        base_value = self._results[base_scenario].get(metric_name, 0)

        # Calculate incremental changes
        data = [{'scenario': base_scenario, 'value': base_value, 'cumulative': base_value}]

        cumulative = base_value
        for scenario in comparison_scenarios:
            if scenario in self._results:
                scenario_value = self._results[scenario].get(metric_name, 0)
                change = scenario_value - base_value
                cumulative = scenario_value

                data.append({
                    'scenario': scenario,
                    'value': change,
                    'cumulative': cumulative
                })

        # Create chart
        fig, ax = plt.subplots(figsize=figsize)

        x = np.arange(len(data))
        colors = ['#1f77b4' if i == 0 else ('#2ca02c' if data[i]['value'] >= 0 else '#d62728')
                 for i in range(len(data))]

        # Plot bars
        for i, item in enumerate(data):
            if i == 0:
                ax.bar(i, item['value'], color=colors[i], alpha=0.7)
            else:
                start = data[i-1]['cumulative']
                ax.bar(i, item['value'], bottom=min(start, item['cumulative']),
                      color=colors[i], alpha=0.7)

        # Add value labels
        for i, item in enumerate(data):
            ax.text(i, item['cumulative'], f"{item['cumulative']:.2f}",
                   ha='center', va='bottom' if item['cumulative'] >= 0 else 'top')

        # Customize
        ax.set_xticks(x)
        ax.set_xticklabels([item['scenario'] for item in data], rotation=45, ha='right')
        ax.set_ylabel(metric_name)
        ax.set_title(f'Waterfall Chart: {metric_name}', fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()

        return fig

    def export_to_excel(
        self,
        filepath: str,
        metric_names: List[str] = None
    ):
        """
        Export scenario analysis to Excel

        Args:
            filepath: Path to save Excel file
            metric_names: List of metrics to include
        """
        if not self._results:
            raise ValueError("Run scenarios first using run_scenarios()")

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Comparison table
            comparison_df = self.compare_scenarios(metric_names)
            comparison_df.to_excel(writer, sheet_name='Scenario Comparison', index=False)

            # Statistics for each metric
            if metric_names is None:
                metric_names = [col for col in comparison_df.columns if col != 'Scenario']

            stats_data = []
            for metric_name in metric_names:
                stats = self.calculate_scenario_statistics(metric_name)
                stats['Metric'] = metric_name
                stats_data.append(stats)

            if stats_data:
                stats_df = pd.DataFrame(stats_data)
                cols = ['Metric'] + [col for col in stats_df.columns if col != 'Metric']
                stats_df = stats_df[cols]
                stats_df.to_excel(writer, sheet_name='Statistics', index=False)

            # Individual scenario details
            for scenario_name, results in self._results.items():
                df = pd.DataFrame([results])
                sheet_name = scenario_name[:31]  # Excel sheet name limit
                df.to_excel(writer, sheet_name=sheet_name, index=False)


if __name__ == "__main__":
    # Example usage
    print("Scenario Analysis Demo")
    print("=" * 60)

    analyzer = ScenarioAnalysis()

    # Define standard scenarios
    scenarios = analyzer.define_standard_scenarios()

    print("\nDefined Scenarios:")
    print("-" * 60)
    for name, params in scenarios.items():
        print(f"\n{name}:")
        print(f"  CAPEX Factor: {params.capex_factor:.2f}")
        print(f"  OPEX Factor: {params.opex_factor:.2f}")
        print(f"  Generation Factor: {params.generation_factor:.2f}")
        print(f"  Description: {params.description}")

    # Mock calculation function
    def mock_calc(scenario_params, base_inputs):
        """Mock calculation for demonstration"""
        base_irr = 14.0
        base_npv = 50_000_000

        # Simple impact calculation
        irr_impact = (
            (scenario_params.capex_factor - 1) * -20 +
            (scenario_params.generation_factor - 1) * 15 +
            (scenario_params.tariff_factor - 1) * 10 +
            (scenario_params.opex_factor - 1) * -5
        )

        npv_impact = (
            (scenario_params.capex_factor - 1) * -30_000_000 +
            (scenario_params.generation_factor - 1) * 20_000_000 +
            (scenario_params.tariff_factor - 1) * 15_000_000
        )

        return {
            'equity_irr_percent': base_irr + irr_impact,
            'project_npv': base_npv + npv_impact,
            'lcoe': 3.8 * scenario_params.capex_factor / scenario_params.generation_factor,
            'payback_years': 7.0 * scenario_params.capex_factor / scenario_params.generation_factor,
        }

    # Run scenarios
    base_inputs = {'capacity_mw': 10.0}
    results = analyzer.run_scenarios(mock_calc, base_inputs)

    print("\n\nScenario Results:")
    print("-" * 60)
    comparison = analyzer.compare_scenarios()
    print(comparison.to_string(index=False))

    print("\n\nStatistics (Equity IRR):")
    print("-" * 60)
    stats = analyzer.calculate_scenario_statistics('equity_irr_percent')
    for key, value in stats.items():
        print(f"{key}: {value:.2f}")

    print("\n✓ Scenario Analysis demonstration complete!")
