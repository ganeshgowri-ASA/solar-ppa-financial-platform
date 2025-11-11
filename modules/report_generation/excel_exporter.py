"""
Excel Exporter for Financial Models
====================================

Exports financial data and models to Excel using openpyxl.
"""

import io
from typing import Optional
from datetime import datetime
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, LineChart, PieChart, Reference

from .data_models import ReportData


class ExcelExporter:
    """Export financial models and data to Excel"""

    def __init__(self, report_data: ReportData):
        """
        Initialize Excel exporter

        Args:
            report_data: Complete report data
        """
        self.report_data = report_data
        self.wb = Workbook()
        self._setup_styles()

    def _setup_styles(self):
        """Setup common styles"""
        self.header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        self.header_font = Font(bold=True, color="FFFFFF", size=11)
        self.title_font = Font(bold=True, size=14, color="4472C4")
        self.currency_format = '"$"#,##0.00'
        self.number_format = '#,##0'
        self.percentage_format = '0.0%'

        self.thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    def _style_header_row(self, ws, row, start_col=1, end_col=10):
        """Apply header styling to a row"""
        for col in range(start_col, end_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.fill = self.header_fill
            cell.font = self.header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.thin_border

    def _add_summary_sheet(self):
        """Add project summary sheet"""
        ws = self.wb.active
        ws.title = "Summary"

        # Title
        ws['A1'] = "Project Summary"
        ws['A1'].font = Font(bold=True, size=16, color="4472C4")
        ws.merge_cells('A1:D1')

        row = 3

        # Project Information
        ws[f'A{row}'] = "Project Information"
        ws[f'A{row}'].font = self.title_font
        row += 1

        project_info = [
            ('Project Name', self.report_data.project_info.project_name),
            ('Project ID', self.report_data.project_info.project_id),
            ('Location', self.report_data.project_info.location),
            ('Client', self.report_data.project_info.client_name),
            ('Developer', self.report_data.project_info.developer_name),
            ('Date', self.report_data.project_info.date_prepared.strftime("%Y-%m-%d")),
            ('Status', self.report_data.project_info.status)
        ]

        for label, value in project_info:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            row += 1

        row += 2

        # Technical Summary
        ws[f'A{row}'] = "Technical Summary"
        ws[f'A{row}'].font = self.title_font
        row += 1

        tech_info = [
            ('System Capacity (kWp)', self.report_data.system_design.system_capacity),
            ('Module Type', self.report_data.system_design.module_type),
            ('Module Count', self.report_data.system_design.module_count),
            ('Annual Generation (kWh)', self.report_data.generation_estimate.annual_generation),
            ('Specific Yield (kWh/kWp)', self.report_data.generation_estimate.specific_yield),
            ('Performance Ratio (%)', self.report_data.generation_estimate.performance_ratio)
        ]

        for label, value in tech_info:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            if isinstance(value, (int, float)):
                ws[f'B{row}'].number_format = self.number_format
            row += 1

        row += 2

        # Financial Summary
        ws[f'A{row}'] = "Financial Summary"
        ws[f'A{row}'].font = self.title_font
        row += 1

        fin_info = [
            ('Total CAPEX ($)', self.report_data.financial_data.total_capex),
            ('Annual OPEX ($)', self.report_data.financial_data.total_opex),
            ('PPA Rate ($/kWh)', self.report_data.financial_data.ppa_rate),
            ('Project IRR (%)', self.report_data.financial_data.project_irr / 100),
            ('Equity IRR (%)', self.report_data.financial_data.equity_irr / 100),
            ('NPV ($)', self.report_data.financial_data.npv),
            ('LCOE ($/kWh)', self.report_data.financial_data.lcoe),
            ('Payback Period (years)', self.report_data.financial_data.payback_period)
        ]

        for label, value in fin_info:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            if 'IRR' in label or '%' in label:
                ws[f'B{row}'].number_format = self.percentage_format
            elif '$' in label and 'kWh' not in label:
                ws[f'B{row}'].number_format = self.currency_format
            elif isinstance(value, (int, float)):
                ws[f'B{row}'].number_format = '#,##0.00'
            row += 1

        # Adjust column widths
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20

    def _add_capex_sheet(self):
        """Add CAPEX breakdown sheet"""
        ws = self.wb.create_sheet("CAPEX")

        # Title
        ws['A1'] = "Capital Expenditure (CAPEX) Breakdown"
        ws['A1'].font = Font(bold=True, size=14, color="4472C4")
        ws.merge_cells('A1:D1')

        # Headers
        row = 3
        headers = ['Component', 'Cost ($)', 'Percentage (%)', 'Cost per Wp ($/Wp)']
        for col, header in enumerate(headers, start=1):
            ws.cell(row=row, column=col, value=header)

        self._style_header_row(ws, row, 1, 4)
        row += 1

        # Data
        fin = self.report_data.financial_data
        capacity = self.report_data.system_design.system_capacity

        capex_items = [
            ('Solar Modules', fin.module_cost),
            ('Inverters', fin.inverter_cost),
            ('Balance of System', fin.bos_cost),
            ('Installation', fin.installation_cost),
            ('Engineering', fin.engineering_cost),
            ('Land', fin.land_cost),
            ('Grid Connection', fin.grid_connection_cost),
            ('Other', fin.other_capex)
        ]

        start_data_row = row
        for component, cost in capex_items:
            ws[f'A{row}'] = component
            ws[f'B{row}'] = cost
            ws[f'C{row}'] = cost / fin.total_capex
            ws[f'D{row}'] = cost / capacity

            ws[f'B{row}'].number_format = self.currency_format
            ws[f'C{row}'].number_format = self.percentage_format
            ws[f'D{row}'].number_format = '"$"0.000'

            row += 1

        # Total row
        ws[f'A{row}'] = "TOTAL CAPEX"
        ws[f'B{row}'] = fin.total_capex
        ws[f'C{row}'] = 1.0
        ws[f'D{row}'] = fin.total_capex / capacity

        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'].font = Font(bold=True)
        ws[f'B{row}'].number_format = self.currency_format
        ws[f'C{row}'].number_format = self.percentage_format
        ws[f'D{row}'].number_format = '"$"0.000'
        ws[f'D{row}'].font = Font(bold=True)

        # Add pie chart
        pie = PieChart()
        labels = Reference(ws, min_col=1, min_row=start_data_row, max_row=row - 1)
        data = Reference(ws, min_col=2, min_row=start_data_row - 1, max_row=row - 1)
        pie.add_data(data, titles_from_data=True)
        pie.set_categories(labels)
        pie.title = "CAPEX Breakdown"
        pie.height = 10
        pie.width = 15
        ws.add_chart(pie, "F3")

        # Adjust column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 18

    def _add_opex_sheet(self):
        """Add OPEX breakdown sheet"""
        ws = self.wb.create_sheet("OPEX")

        # Title
        ws['A1'] = "Operating Expenditure (OPEX) Breakdown"
        ws['A1'].font = Font(bold=True, size=14, color="4472C4")
        ws.merge_cells('A1:C1')

        # Headers
        row = 3
        headers = ['Component', 'Annual Cost ($)', 'Percentage (%)']
        for col, header in enumerate(headers, start=1):
            ws.cell(row=row, column=col, value=header)

        self._style_header_row(ws, row, 1, 3)
        row += 1

        # Data
        fin = self.report_data.financial_data

        opex_items = [
            ('Operation & Maintenance', fin.om_cost),
            ('Insurance', fin.insurance_cost),
            ('Land Lease', fin.land_lease_cost),
            ('Monitoring', fin.monitoring_cost),
            ('Administration', fin.admin_cost)
        ]

        for component, cost in opex_items:
            ws[f'A{row}'] = component
            ws[f'B{row}'] = cost
            ws[f'C{row}'] = cost / fin.total_opex

            ws[f'B{row}'].number_format = self.currency_format
            ws[f'C{row}'].number_format = self.percentage_format

            row += 1

        # Total row
        ws[f'A{row}'] = "TOTAL ANNUAL OPEX"
        ws[f'B{row}'] = fin.total_opex
        ws[f'C{row}'] = 1.0

        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'].font = Font(bold=True)
        ws[f'B{row}'].number_format = self.currency_format
        ws[f'C{row}'].number_format = self.percentage_format

        # Adjust column widths
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 18
        ws.column_dimensions['C'].width = 15

    def _add_generation_sheet(self):
        """Add energy generation sheet"""
        ws = self.wb.create_sheet("Generation")

        # Title
        ws['A1'] = "Energy Generation Analysis"
        ws['A1'].font = Font(bold=True, size=14, color="4472C4")

        # Monthly generation
        ws['A3'] = "Monthly Generation"
        ws['A3'].font = self.title_font

        row = 4
        headers = ['Month', 'Generation (kWh)']
        for col, header in enumerate(headers, start=1):
            ws.cell(row=row, column=col, value=header)
        self._style_header_row(ws, row, 1, 2)

        row += 1
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

        for i, month in enumerate(months, start=1):
            ws[f'A{row}'] = month
            ws[f'B{row}'] = self.report_data.generation_estimate.monthly_generation.get(i, 0)
            ws[f'B{row}'].number_format = self.number_format
            row += 1

        # Add chart
        chart = BarChart()
        chart.type = "col"
        chart.title = "Monthly Generation"
        chart.y_axis.title = "Generation (kWh)"
        data = Reference(ws, min_col=2, min_row=4, max_row=16)
        cats = Reference(ws, min_col=1, min_row=5, max_row=16)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        chart.height = 10
        chart.width = 15
        ws.add_chart(chart, "D4")

        # 25-Year generation
        ws['A20'] = "25-Year Generation Projection"
        ws['A20'].font = self.title_font

        row = 21
        headers = ['Year', 'Generation (kWh)', 'Degradation (%)']
        for col, header in enumerate(headers, start=1):
            ws.cell(row=row, column=col, value=header)
        self._style_header_row(ws, row, 1, 3)

        row += 1
        for year in range(1, 26):
            ws[f'A{row}'] = year
            ws[f'B{row}'] = self.report_data.generation_estimate.yearly_generation.get(year, 0)
            ws[f'C{row}'] = (year - 1) * self.report_data.generation_estimate.degradation_rate / 100

            ws[f'B{row}'].number_format = self.number_format
            ws[f'C{row}'].number_format = self.percentage_format
            row += 1

        # Adjust column widths
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 18
        ws.column_dimensions['C'].width = 15

    def _add_financial_model_sheet(self):
        """Add detailed financial model sheet"""
        ws = self.wb.create_sheet("Financial Model")

        # Title
        ws['A1'] = "25-Year Financial Model"
        ws['A1'].font = Font(bold=True, size=14, color="4472C4")

        # Headers
        row = 3
        headers = ['Year', 'Generation (kWh)', 'Revenue ($)', 'OPEX ($)', 'Debt Service ($)', 'Net Cash Flow ($)', 'Cumulative CF ($)']
        for col, header in enumerate(headers, start=1):
            ws.cell(row=row, column=col, value=header)
        self._style_header_row(ws, row, 1, 7)

        # Generate or get cash flows
        if not self.report_data.financial_data.cashflows:
            self.report_data.financial_data.cashflows = self._generate_cashflows()

        row += 1
        cumulative_cf = 0

        for year in range(1, 26):
            generation = self.report_data.generation_estimate.yearly_generation.get(year, 0)
            ppa_rate = self.report_data.financial_data.ppa_rate * \
                      (1 + self.report_data.financial_data.escalation_rate / 100) ** (year - 1)
            revenue = generation * ppa_rate

            opex = self.report_data.financial_data.total_opex * (1.02 ** (year - 1))

            # Debt service
            if year <= self.report_data.financial_data.loan_tenure:
                debt_amount = self.report_data.financial_data.total_capex * \
                            self.report_data.financial_data.debt_percentage / 100
                interest_rate = self.report_data.financial_data.interest_rate / 100
                debt_service = debt_amount * interest_rate / \
                             (1 - (1 + interest_rate) ** -self.report_data.financial_data.loan_tenure)
            else:
                debt_service = 0

            net_cf = revenue - opex - debt_service
            cumulative_cf += net_cf

            ws[f'A{row}'] = year
            ws[f'B{row}'] = generation
            ws[f'C{row}'] = revenue
            ws[f'D{row}'] = opex
            ws[f'E{row}'] = debt_service
            ws[f'F{row}'] = net_cf
            ws[f'G{row}'] = cumulative_cf

            ws[f'B{row}'].number_format = self.number_format
            for col in ['C', 'D', 'E', 'F', 'G']:
                ws[f'{col}{row}'].number_format = self.currency_format

            row += 1

        # Add line chart for cumulative cash flow
        chart = LineChart()
        chart.title = "Cumulative Cash Flow"
        chart.y_axis.title = "Cash Flow ($)"
        chart.x_axis.title = "Year"
        data = Reference(ws, min_col=7, min_row=3, max_row=28)
        cats = Reference(ws, min_col=1, min_row=4, max_row=28)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        chart.height = 12
        chart.width = 20
        ws.add_chart(chart, "I3")

        # Adjust column widths
        for col in ['A', 'B', 'C', 'D', 'E', 'F', 'G']:
            ws.column_dimensions[col].width = 16

    def _generate_cashflows(self):
        """Generate cash flows if not provided"""
        cashflows = {}
        for year in range(1, 26):
            generation = self.report_data.generation_estimate.yearly_generation.get(year, 0)
            ppa_rate = self.report_data.financial_data.ppa_rate * \
                      (1 + self.report_data.financial_data.escalation_rate / 100) ** (year - 1)
            revenue = generation * ppa_rate
            opex = self.report_data.financial_data.total_opex * (1.02 ** (year - 1))

            if year <= self.report_data.financial_data.loan_tenure:
                debt_amount = self.report_data.financial_data.total_capex * \
                            self.report_data.financial_data.debt_percentage / 100
                interest_rate = self.report_data.financial_data.interest_rate / 100
                debt_service = debt_amount * interest_rate / \
                             (1 - (1 + interest_rate) ** -self.report_data.financial_data.loan_tenure)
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

    def generate_export(self, output_path: Optional[str] = None) -> bytes:
        """
        Generate complete Excel export

        Args:
            output_path: Optional path to save Excel file

        Returns:
            Excel file as bytes
        """
        # Create all sheets
        self._add_summary_sheet()
        self._add_capex_sheet()
        self._add_opex_sheet()
        self._add_generation_sheet()
        self._add_financial_model_sheet()

        # Save to bytes
        buffer = io.BytesIO()
        self.wb.save(buffer)
        excel_bytes = buffer.getvalue()
        buffer.close()

        # Save to file if path provided
        if output_path:
            self.wb.save(output_path)

        return excel_bytes
