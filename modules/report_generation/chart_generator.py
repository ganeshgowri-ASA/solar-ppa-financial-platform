"""
Chart Generator for Reports
============================

Generates professional charts and visualizations for reports using matplotlib and plotly.
"""

import io
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import calendar

from .data_models import ReportData, FinancialData, GenerationEstimate


class ChartGenerator:
    """Generate charts and visualizations for reports"""

    def __init__(self, report_data: ReportData):
        """
        Initialize chart generator

        Args:
            report_data: Complete report data
        """
        self.report_data = report_data
        self.branding = report_data.branding

        # Set default style
        plt.style.use('seaborn-v0_8-darkgrid')
        self.colors = {
            'primary': self.branding.primary_color,
            'secondary': self.branding.secondary_color,
            'accent': self.branding.accent_color,
            'grid': '#cccccc'
        }

    def _create_figure(self, figsize: Tuple[float, float] = (10, 6)) -> Figure:
        """Create a new matplotlib figure with consistent styling"""
        fig = Figure(figsize=figsize, dpi=150)
        return fig

    def _save_to_bytes(self, fig: Figure) -> io.BytesIO:
        """Save figure to bytes buffer"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', dpi=150)
        buf.seek(0)
        plt.close(fig)
        return buf

    def generate_monthly_generation_chart(self) -> io.BytesIO:
        """Generate monthly generation bar chart"""
        fig = self._create_figure(figsize=(12, 6))
        ax = fig.add_subplot(111)

        gen_data = self.report_data.generation_estimate
        months = list(range(1, 13))
        generation = [gen_data.monthly_generation.get(m, 0) / 1000 for m in months]  # Convert to MWh
        month_names = [calendar.month_abbr[m] for m in months]

        bars = ax.bar(month_names, generation, color=self.colors['primary'], alpha=0.8)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                   f'{height:.1f}',
                   ha='center', va='bottom', fontsize=9)

        ax.set_xlabel('Month', fontsize=12, fontweight='bold')
        ax.set_ylabel('Generation (MWh)', fontsize=12, fontweight='bold')
        ax.set_title('Monthly Energy Generation', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3)

        fig.tight_layout()
        return self._save_to_bytes(fig)

    def generate_yearly_generation_chart(self, years: int = 25) -> io.BytesIO:
        """Generate 25-year generation projection chart"""
        fig = self._create_figure(figsize=(14, 6))
        ax = fig.add_subplot(111)

        gen_data = self.report_data.generation_estimate
        years_list = list(range(1, years + 1))
        generation = [gen_data.yearly_generation.get(y, 0) / 1000000 for y in years_list]  # Convert to GWh

        ax.plot(years_list, generation, color=self.colors['primary'], linewidth=2, marker='o', markersize=4)
        ax.fill_between(years_list, generation, alpha=0.3, color=self.colors['primary'])

        ax.set_xlabel('Year', fontsize=12, fontweight='bold')
        ax.set_ylabel('Generation (GWh)', fontsize=12, fontweight='bold')
        ax.set_title(f'{years}-Year Energy Generation Projection (with {gen_data.degradation_rate}% annual degradation)',
                    fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3)

        fig.tight_layout()
        return self._save_to_bytes(fig)

    def generate_system_losses_chart(self) -> io.BytesIO:
        """Generate system losses waterfall chart"""
        fig = self._create_figure(figsize=(12, 6))
        ax = fig.add_subplot(111)

        gen_data = self.report_data.generation_estimate
        losses = gen_data.losses

        # Create waterfall chart
        categories = ['Ideal'] + list(losses.keys()) + ['Final']
        values = [100] + [-v for v in losses.values()]
        final_value = 100 - sum(losses.values())
        values.append(final_value - values[-1])

        # Calculate cumulative values
        cumsum = np.cumsum([0] + values)
        starts = cumsum[:-1]
        changes = values

        colors_list = [self.colors['accent']] + [self.colors['secondary']] * len(losses) + [self.colors['primary']]

        # Create bars
        for i, (start, change, color) in enumerate(zip(starts, changes, colors_list)):
            if i == 0 or i == len(starts) - 1:
                # Ideal and Final bars start from 0
                ax.bar(i, start + change, color=color, alpha=0.8, width=0.6)
            else:
                # Loss bars
                ax.bar(i, abs(change), bottom=start + change if change < 0 else start,
                      color=color, alpha=0.8, width=0.6)

            # Add value labels
            if i == 0:
                label_y = start + change
                label_text = f'{start + change:.1f}%'
            elif i == len(starts) - 1:
                label_y = start + change
                label_text = f'{start + change:.1f}%'
            else:
                label_y = start + change / 2
                label_text = f'{abs(change):.1f}%'

            ax.text(i, label_y, label_text, ha='center', va='center' if i != 0 and i != len(starts) - 1 else 'bottom',
                   fontsize=9, fontweight='bold')

        ax.set_xticks(range(len(categories)))
        ax.set_xticklabels(categories, rotation=45, ha='right')
        ax.set_ylabel('Performance (%)', fontsize=12, fontweight='bold')
        ax.set_title('System Losses Analysis', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, axis='y', alpha=0.3)

        fig.tight_layout()
        return self._save_to_bytes(fig)

    def generate_capex_breakdown_chart(self) -> io.BytesIO:
        """Generate CAPEX breakdown pie chart"""
        fig = self._create_figure(figsize=(10, 8))
        ax = fig.add_subplot(111)

        fin_data = self.report_data.financial_data

        components = {
            'Modules': fin_data.module_cost,
            'Inverters': fin_data.inverter_cost,
            'BOS': fin_data.bos_cost,
            'Installation': fin_data.installation_cost,
            'Engineering': fin_data.engineering_cost,
            'Land': fin_data.land_cost,
            'Grid Connection': fin_data.grid_connection_cost,
            'Other': fin_data.other_capex
        }

        # Filter out zero values
        components = {k: v for k, v in components.items() if v > 0}

        colors_palette = plt.cm.Set3(np.linspace(0, 1, len(components)))

        wedges, texts, autotexts = ax.pie(
            components.values(),
            labels=components.keys(),
            autopct='%1.1f%%',
            colors=colors_palette,
            startangle=90,
            pctdistance=0.85
        )

        # Style the text
        for text in texts:
            text.set_fontsize(11)
            text.set_fontweight('bold')

        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(10)
            autotext.set_fontweight('bold')

        ax.set_title(f'CAPEX Breakdown (Total: ${fin_data.total_capex:,.0f})',
                    fontsize=14, fontweight='bold', pad=20)

        fig.tight_layout()
        return self._save_to_bytes(fig)

    def generate_opex_breakdown_chart(self) -> io.BytesIO:
        """Generate annual OPEX breakdown chart"""
        fig = self._create_figure(figsize=(10, 8))
        ax = fig.add_subplot(111)

        fin_data = self.report_data.financial_data

        components = {
            'O&M': fin_data.om_cost,
            'Insurance': fin_data.insurance_cost,
            'Land Lease': fin_data.land_lease_cost,
            'Monitoring': fin_data.monitoring_cost,
            'Administration': fin_data.admin_cost
        }

        # Filter out zero values
        components = {k: v for k, v in components.items() if v > 0}

        colors_palette = plt.cm.Pastel1(np.linspace(0, 1, len(components)))

        wedges, texts, autotexts = ax.pie(
            components.values(),
            labels=components.keys(),
            autopct='%1.1f%%',
            colors=colors_palette,
            startangle=90,
            pctdistance=0.85
        )

        for text in texts:
            text.set_fontsize(11)
            text.set_fontweight('bold')

        for autotext in autotexts:
            autotext.set_color('black')
            autotext.set_fontsize(10)
            autotext.set_fontweight('bold')

        ax.set_title(f'Annual OPEX Breakdown (Total: ${fin_data.total_opex:,.0f})',
                    fontsize=14, fontweight='bold', pad=20)

        fig.tight_layout()
        return self._save_to_bytes(fig)

    def generate_cashflow_chart(self, years: int = 25) -> io.BytesIO:
        """Generate cumulative cash flow chart"""
        fig = self._create_figure(figsize=(14, 6))
        ax = fig.add_subplot(111)

        fin_data = self.report_data.financial_data

        # Generate sample cash flows if not available
        if not fin_data.cashflows:
            fin_data.cashflows = self._generate_sample_cashflows(years)

        years_list = sorted(fin_data.cashflows.keys())[:years]
        cumulative_cashflow = []
        cumsum = 0

        for year in years_list:
            yearly_cf = fin_data.cashflows[year].get('net_cashflow', 0)
            cumsum += yearly_cf
            cumulative_cashflow.append(cumsum)

        # Plot
        ax.plot(years_list, [cf / 1000000 for cf in cumulative_cashflow],
               color=self.colors['primary'], linewidth=2.5, marker='o', markersize=4)
        ax.fill_between(years_list, [cf / 1000000 for cf in cumulative_cashflow],
                       alpha=0.3, color=self.colors['primary'])
        ax.axhline(y=0, color='red', linestyle='--', linewidth=1.5, alpha=0.7)

        ax.set_xlabel('Year', fontsize=12, fontweight='bold')
        ax.set_ylabel('Cumulative Cash Flow ($M)', fontsize=12, fontweight='bold')
        ax.set_title('Project Cumulative Cash Flow', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3)

        fig.tight_layout()
        return self._save_to_bytes(fig)

    def generate_dscr_chart(self, years: int = 15) -> io.BytesIO:
        """Generate DSCR chart"""
        fig = self._create_figure(figsize=(14, 6))
        ax = fig.add_subplot(111)

        fin_data = self.report_data.financial_data

        # Generate sample DSCR if not available
        if not fin_data.dscr:
            fin_data.dscr = self._generate_sample_dscr(years)

        years_list = sorted(fin_data.dscr.keys())[:years]
        dscr_values = [fin_data.dscr[y] for y in years_list]

        # Bar chart
        colors_list = [self.colors['accent'] if dscr >= 1.2 else self.colors['secondary'] for dscr in dscr_values]
        bars = ax.bar(years_list, dscr_values, color=colors_list, alpha=0.8)

        # Add threshold line
        ax.axhline(y=1.2, color='green', linestyle='--', linewidth=2, label='Minimum DSCR (1.2x)', alpha=0.7)
        ax.axhline(y=1.0, color='red', linestyle='--', linewidth=2, label='Break-even (1.0x)', alpha=0.7)

        # Add value labels
        for i, (year, bar) in enumerate(zip(years_list, bars)):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                   f'{height:.2f}x',
                   ha='center', va='bottom', fontsize=8)

        ax.set_xlabel('Year', fontsize=12, fontweight='bold')
        ax.set_ylabel('DSCR', fontsize=12, fontweight='bold')
        ax.set_title('Debt Service Coverage Ratio (DSCR)', fontsize=14, fontweight='bold', pad=20)
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3)

        fig.tight_layout()
        return self._save_to_bytes(fig)

    def generate_risk_matrix_chart(self) -> io.BytesIO:
        """Generate risk assessment matrix"""
        fig = self._create_figure(figsize=(10, 8))
        ax = fig.add_subplot(111)

        risk_data = self.report_data.risk_data

        # Define probability and impact mappings
        prob_map = {'Low': 1, 'Medium': 2, 'High': 3}
        impact_map = {'Low': 1, 'Medium': 2, 'High': 3}

        # Plot risks
        for risk in risk_data.risks:
            prob = prob_map.get(risk.get('probability', 'Low'), 1)
            impact = impact_map.get(risk.get('impact', 'Low'), 1)
            score = prob * impact

            # Color based on score
            if score <= 3:
                color = 'green'
            elif score <= 6:
                color = 'yellow'
            else:
                color = 'red'

            ax.scatter(impact, prob, s=500, c=color, alpha=0.6, edgecolors='black', linewidth=2)
            ax.text(impact, prob, risk.get('risk', '')[:20], ha='center', va='center',
                   fontsize=8, fontweight='bold')

        # Style the matrix
        ax.set_xlim(0.5, 3.5)
        ax.set_ylim(0.5, 3.5)
        ax.set_xticks([1, 2, 3])
        ax.set_yticks([1, 2, 3])
        ax.set_xticklabels(['Low', 'Medium', 'High'], fontsize=11, fontweight='bold')
        ax.set_yticklabels(['Low', 'Medium', 'High'], fontsize=11, fontweight='bold')
        ax.set_xlabel('Impact', fontsize=12, fontweight='bold')
        ax.set_ylabel('Probability', fontsize=12, fontweight='bold')
        ax.set_title('Risk Assessment Matrix', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3)

        # Add background colors
        from matplotlib.patches import Rectangle
        for i in range(1, 4):
            for j in range(1, 4):
                score = i * j
                if score <= 3:
                    bgcolor = 'green'
                elif score <= 6:
                    bgcolor = 'yellow'
                else:
                    bgcolor = 'red'
                rect = Rectangle((j - 0.4, i - 0.4), 0.8, 0.8, linewidth=1,
                               edgecolor='black', facecolor=bgcolor, alpha=0.1)
                ax.add_patch(rect)

        fig.tight_layout()
        return self._save_to_bytes(fig)

    def generate_financial_metrics_chart(self) -> io.BytesIO:
        """Generate key financial metrics comparison chart"""
        fig = self._create_figure(figsize=(10, 6))
        ax = fig.add_subplot(111)

        fin_data = self.report_data.financial_data

        metrics = {
            'Project IRR': fin_data.project_irr,
            'Equity IRR': fin_data.equity_irr,
            'LCOE': fin_data.lcoe * 100,  # Convert to cents/kWh
            'Payback\n(years)': fin_data.payback_period
        }

        x_pos = np.arange(len(metrics))
        values = list(metrics.values())
        colors_list = [self.colors['primary'], self.colors['accent'],
                      self.colors['secondary'], self.colors['primary']]

        bars = ax.bar(x_pos, values, color=colors_list, alpha=0.8, width=0.6)

        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                   f'{height:.2f}',
                   ha='center', va='bottom', fontsize=11, fontweight='bold')

        ax.set_xticks(x_pos)
        ax.set_xticklabels(metrics.keys(), fontsize=11, fontweight='bold')
        ax.set_ylabel('Value', fontsize=12, fontweight='bold')
        ax.set_title('Key Financial Metrics', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, axis='y', alpha=0.3)

        fig.tight_layout()
        return self._save_to_bytes(fig)

    def _generate_sample_cashflows(self, years: int) -> Dict[int, Dict[str, float]]:
        """Generate sample cash flows for demonstration"""
        gen_data = self.report_data.generation_estimate
        fin_data = self.report_data.financial_data

        cashflows = {}
        for year in range(1, years + 1):
            generation = gen_data.yearly_generation.get(year, 0)
            revenue = generation * fin_data.ppa_rate * (1 + fin_data.escalation_rate / 100) ** (year - 1)
            opex = fin_data.total_opex * (1.02 ** (year - 1))  # 2% escalation

            # Debt service (simple calculation)
            if year <= fin_data.loan_tenure:
                debt_service = (fin_data.total_capex * fin_data.debt_percentage / 100) * \
                             (fin_data.interest_rate / 100) / (1 - (1 + fin_data.interest_rate / 100) ** -fin_data.loan_tenure)
            else:
                debt_service = 0

            net_cashflow = revenue - opex - debt_service

            cashflows[year] = {
                'revenue': revenue,
                'opex': opex,
                'debt_service': debt_service,
                'net_cashflow': net_cashflow
            }

        return cashflows

    def _generate_sample_dscr(self, years: int) -> Dict[int, float]:
        """Generate sample DSCR values"""
        dscr = {}
        for year in range(1, years + 1):
            # Sample DSCR values (should be > 1.2 for bankability)
            base_dscr = 1.5
            variation = 0.2 * np.sin(year / 3)  # Add some variation
            dscr[year] = base_dscr + variation

        return dscr

    def generate_all_charts(self) -> Dict[str, io.BytesIO]:
        """Generate all charts and return as dictionary"""
        charts = {
            'monthly_generation': self.generate_monthly_generation_chart(),
            'yearly_generation': self.generate_yearly_generation_chart(),
            'system_losses': self.generate_system_losses_chart(),
            'capex_breakdown': self.generate_capex_breakdown_chart(),
            'opex_breakdown': self.generate_opex_breakdown_chart(),
            'cashflow': self.generate_cashflow_chart(),
            'dscr': self.generate_dscr_chart(),
            'risk_matrix': self.generate_risk_matrix_chart(),
            'financial_metrics': self.generate_financial_metrics_chart()
        }

        return charts
