"""
Comprehensive tests for Solar PPA Financial Modeling Engine

Tests all financial calculators for accuracy, edge cases, and integration.
"""

import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.financial_modeling import (
    CAPEXCalculator, CAPEXComponents,
    OPEXCalculator, OPEXComponents,
    PPACalculator, PPAParameters,
    DebtEquityModel, DebtParameters,
    TaxCalculator, TaxParameters,
    CashFlowEngine,
    LCOECalculator,
    MetricsCalculator,
    SensitivityAnalysis,
    ScenarioAnalysis,
)


class TestCAPEXCalculator:
    """Test CAPEX calculator"""

    def test_basic_calculation(self):
        """Test basic CAPEX calculation"""
        calc = CAPEXCalculator()
        result = calc.calculate(capacity_mw=10.0)

        assert result['total_capex'] > 0
        assert result['capacity_mw'] == 10.0
        assert result['capex_per_mw'] > 0
        assert result['hardware_subtotal'] > 0
        assert result['civil_subtotal'] > 0

    def test_component_sum(self):
        """Test that components sum correctly"""
        calc = CAPEXCalculator()
        result = calc.calculate(capacity_mw=10.0)

        # Hardware + Civil + Soft costs + Contingency should equal total
        hardware = result['hardware_subtotal']
        civil = result['civil_subtotal']
        epc = result['epc_margin']
        dev = result['development_cost']
        contingency = result['contingency']
        total = result['total_capex']

        calculated_total = hardware + civil + epc + dev + contingency
        assert abs(calculated_total - total) < 1.0  # Allow small rounding error

    def test_scaling(self):
        """Test CAPEX scales linearly with capacity"""
        calc = CAPEXCalculator()
        result_10mw = calc.calculate(capacity_mw=10.0)
        result_20mw = calc.calculate(capacity_mw=20.0)

        # Should approximately double
        ratio = result_20mw['total_capex'] / result_10mw['total_capex']
        assert 1.95 < ratio < 2.05  # Allow small variation due to land cost

    def test_variation(self):
        """Test CAPEX variation for sensitivity analysis"""
        calc = CAPEXCalculator()
        calc.calculate(capacity_mw=10.0)

        varied = calc.apply_variation(10.0)  # +10%
        base = calc._capex_breakdown['total_capex']
        varied_total = varied['total_capex']

        # Should be approximately 10% higher
        assert 1.095 < (varied_total / base) < 1.105


class TestOPEXCalculator:
    """Test OPEX calculator"""

    def test_basic_calculation(self):
        """Test basic OPEX calculation"""
        calc = OPEXCalculator(project_lifetime_years=25)
        schedule = calc.calculate_lifetime_opex(capacity_mw=10.0, total_capex=250_000_000)

        assert len(schedule) == 25
        assert schedule['total_opex'].sum() > 0
        assert schedule['year'].min() == 1
        assert schedule['year'].max() == 25

    def test_escalation(self):
        """Test OPEX escalation over time"""
        calc = OPEXCalculator(project_lifetime_years=25)
        schedule = calc.calculate_lifetime_opex(capacity_mw=10.0, total_capex=250_000_000)

        # Year 2 should be higher than Year 1 due to escalation
        year_1_opex = schedule.iloc[0]['total_opex']
        year_2_opex = schedule.iloc[1]['total_opex']

        assert year_2_opex > year_1_opex

    def test_major_maintenance(self):
        """Test major maintenance costs"""
        components = OPEXComponents(inverter_replacement_year=12)
        calc = OPEXCalculator(components, project_lifetime_years=25)
        schedule = calc.calculate_lifetime_opex(capacity_mw=10.0, total_capex=250_000_000)

        # Year 12 should have major maintenance
        year_12 = schedule[schedule['year'] == 12].iloc[0]
        assert year_12['major_maintenance'] > 0


class TestPPACalculator:
    """Test PPA and revenue calculator"""

    def test_basic_calculation(self):
        """Test basic revenue calculation"""
        calc = PPACalculator(project_lifetime_years=25)
        schedule = calc.calculate_lifetime_revenue()

        assert len(schedule) == 25
        assert schedule['total_revenue'].sum() > 0
        assert schedule['generation_kwh'].iloc[0] > 0

    def test_degradation(self):
        """Test generation degradation"""
        params = PPAParameters(degradation_rate_percent=0.5)
        calc = PPACalculator(params, project_lifetime_years=25)
        schedule = calc.calculate_lifetime_revenue()

        # Generation should decrease over time
        year_1_gen = schedule.iloc[0]['generation_kwh']
        year_25_gen = schedule.iloc[24]['generation_kwh']

        assert year_25_gen < year_1_gen

    def test_tariff_escalation(self):
        """Test tariff escalation"""
        params = PPAParameters(tariff_escalation_percent=3.0)
        calc = PPACalculator(params, project_lifetime_years=25)
        schedule = calc.calculate_lifetime_revenue()

        # Tariff should increase over time
        year_1_tariff = schedule.iloc[0]['ppa_tariff']
        year_2_tariff = schedule.iloc[1]['ppa_tariff']

        assert year_2_tariff > year_1_tariff

    def test_capacity_factor(self):
        """Test capacity factor calculation"""
        calc = PPACalculator(project_lifetime_years=25)
        calc.calculate_lifetime_revenue()
        cf = calc.calculate_capacity_factor()

        assert 0 < cf['year_1_capacity_factor_percent'] < 100
        assert cf['lifetime_avg_capacity_factor_percent'] > 0


class TestDebtEquityModel:
    """Test debt-equity model"""

    def test_debt_equity_split(self):
        """Test debt-equity calculation"""
        params = DebtParameters(debt_percent=70.0, equity_percent=30.0)
        model = DebtEquityModel(params)
        result = model.calculate_debt_equity(total_project_cost=250_000_000)

        assert result['debt_amount'] == 175_000_000
        assert result['equity_amount'] == 75_000_000
        assert result['debt_percent'] == 70.0

    def test_repayment_schedule(self):
        """Test loan repayment schedule"""
        params = DebtParameters(
            debt_percent=70.0,
            interest_rate_percent=9.75,
            loan_tenor_years=7.0,
            repayment_frequency='quarterly'
        )
        model = DebtEquityModel(params)
        model.calculate_debt_equity(250_000_000)
        schedule = model.calculate_repayment_schedule()

        # Should have 7*4 = 28 periods
        assert len(schedule) == 28
        assert schedule['closing_principal'].iloc[-1] < 1000  # Nearly zero

    def test_interest_calculation(self):
        """Test interest calculations"""
        params = DebtParameters(debt_percent=70.0, interest_rate_percent=10.0)
        model = DebtEquityModel(params)
        model.calculate_debt_equity(250_000_000)
        schedule = model.calculate_repayment_schedule()

        # Total interest should be positive
        assert schedule['interest'].sum() > 0


class TestTaxCalculator:
    """Test tax calculator"""

    def test_depreciation_schedule(self):
        """Test accelerated depreciation"""
        calc = TaxCalculator(project_lifetime_years=25)
        schedule = calc.calculate_depreciation_schedule(depreciable_base=250_000_000)

        assert len(schedule) == 25
        # Year 1 should be 40% of base
        assert schedule.iloc[0]['depreciation'] == 100_000_000

    def test_effective_tax_rate(self):
        """Test effective tax rate calculation"""
        params = TaxParameters(
            base_tax_rate_percent=25.17,
            surcharge_percent=7.0,
            cess_percent=4.0
        )
        calc = TaxCalculator(params)
        effective_rate = calc.calculate_effective_tax_rate()

        # Should be around 33-34%
        assert 33 < effective_rate < 35

    def test_tax_shields(self):
        """Test tax shield calculations"""
        calc = TaxCalculator(project_lifetime_years=5)

        # Create dummy schedules
        revenue = pd.DataFrame({'year': [1, 2, 3, 4, 5], 'total_revenue': [70_000_000] * 5})
        opex = pd.DataFrame({'year': [1, 2, 3, 4, 5], 'total_opex': [2_000_000] * 5})
        interest = pd.DataFrame({'year': [1, 2, 3, 4, 5], 'interest_paid': [15_000_000] * 5})

        calc.calculate_lifetime_taxes(revenue, opex, interest, 250_000_000)
        shields = calc.get_tax_shields()

        assert len(shields) == 5
        assert shields['depreciation_shield'].sum() > 0
        assert shields['interest_shield'].sum() > 0


class TestLCOECalculator:
    """Test LCOE calculator"""

    def test_basic_lcoe(self):
        """Test basic LCOE calculation"""
        calc = LCOECalculator(discount_rate=0.12)

        capex = 250_000_000
        generation = pd.Series([15_000_000 * (0.995 ** i) for i in range(25)])
        opex = pd.Series([1_500_000 * (1.03 ** i) for i in range(25)])

        result = calc.calculate_lcoe(capex, generation, opex)

        assert result['lcoe_inr_per_kwh'] > 0
        assert result['lcoe_inr_per_kwh'] < 10  # Should be reasonable
        assert result['npv_total_costs'] > 0
        assert result['npv_generation_kwh'] > 0

    def test_lcoe_breakdown(self):
        """Test LCOE breakdown by component"""
        calc = LCOECalculator(discount_rate=0.12)

        capex = 250_000_000
        generation = pd.Series([15_000_000] * 25)
        opex = pd.Series([1_500_000] * 25)

        breakdown = calc.calculate_lcoe_breakdown(capex, generation, opex)

        assert len(breakdown) == 4  # CAPEX, OPEX, Financing, Total
        assert breakdown['LCOE (INR/kWh)'].sum() > 0


class TestMetricsCalculator:
    """Test financial metrics calculator"""

    def test_irr_calculation(self):
        """Test IRR calculation"""
        calc = MetricsCalculator()

        # Simple cash flows
        fcff = pd.Series([-100_000_000] + [20_000_000] * 10)
        irr = calc.calculate_project_irr(fcff)

        assert irr > 0
        assert irr < 100  # Should be reasonable

    def test_npv_calculation(self):
        """Test NPV calculation"""
        calc = MetricsCalculator()

        fcff = pd.Series([-100_000_000] + [20_000_000] * 10)
        npv = calc.calculate_npv(fcff, discount_rate=0.12)

        assert npv != 0  # Should have some value

    def test_payback_period(self):
        """Test payback period calculation"""
        calc = MetricsCalculator()

        fcff = pd.Series([-100_000_000] + [20_000_000] * 10)
        payback = calc.calculate_payback_period(fcff)

        assert 0 < payback < 10

    def test_comprehensive_metrics(self):
        """Test comprehensive metrics calculation"""
        calc = MetricsCalculator()

        # Create dummy cashflow
        years = list(range(0, 26))
        cashflow = pd.DataFrame({
            'year': years,
            'fcff': [-250_000_000] + [30_000_000] * 25,
            'fcfe': [-75_000_000] + [20_000_000] * 25,
            'revenue': [0] + [70_000_000] * 25,
            'ebitda': [0] + [50_000_000] * 25,
            'pat': [0] + [25_000_000] * 25,
            'operating_cash_flow': [0] + [40_000_000] * 25,
            'principal_repayment': [0] * 26,
            'total_debt_service': [0] * 26,
        })

        metrics = calc.calculate_comprehensive_metrics(
            cashflow, 250_000_000, 75_000_000, 0.12
        )

        assert 'project_irr_percent' in metrics
        assert 'equity_irr_percent' in metrics
        assert 'project_npv' in metrics
        assert 'equity_payback_years' in metrics
        assert metrics['project_irr_percent'] > 0


class TestCashFlowEngine:
    """Test integrated cash flow engine"""

    def test_full_integration(self):
        """Test full cash flow engine integration"""
        engine = CashFlowEngine(
            capacity_mw=10.0,
            project_lifetime_years=25,
        )

        schedules = engine.calculate_all_schedules()

        assert 'capex' in schedules
        assert 'revenue' in schedules
        assert 'opex' in schedules
        assert 'debt' in schedules
        assert 'tax' in schedules

    def test_cashflow_statement(self):
        """Test cash flow statement generation"""
        engine = CashFlowEngine(capacity_mw=10.0, project_lifetime_years=25)
        cashflow = engine.generate_cashflow_statement()

        assert len(cashflow) == 26  # Year 0 + 25 operating years
        assert cashflow.iloc[0]['year'] == 0
        assert cashflow.iloc[0]['capex'] < 0  # Initial investment
        assert cashflow.iloc[1]['year'] == 1

    def test_summary_metrics(self):
        """Test summary metrics generation"""
        engine = CashFlowEngine(capacity_mw=10.0, project_lifetime_years=25)
        engine.generate_cashflow_statement()
        summary = engine.get_summary_metrics()

        assert 'total_capex' in summary
        assert 'total_revenue' in summary
        assert 'total_pat' in summary
        assert summary['total_capex'] > 0


class TestSensitivityAnalysis:
    """Test sensitivity analysis"""

    def test_single_variable(self):
        """Test single variable sensitivity"""
        analyzer = SensitivityAnalysis()

        def calc_func(value):
            return {'irr': 14.0 * (value / 250_000_000)}

        results = analyzer.analyze_single_variable(
            'CAPEX',
            250_000_000,
            [-10, -5, 0, 5, 10],
            calc_func,
            ['irr']
        )

        assert len(results) == 5
        assert 'variation_percent' in results.columns
        assert 'irr' in results.columns

    def test_sensitivity_metrics(self):
        """Test sensitivity metrics calculation"""
        analyzer = SensitivityAnalysis()

        # Create mock results
        results = {
            'CAPEX': pd.DataFrame({
                'parameter': ['CAPEX'] * 5,
                'variation_percent': [-10, -5, 0, 5, 10],
                'value': [225_000_000, 237_500_000, 250_000_000, 262_500_000, 275_000_000],
                'equity_irr_percent': [16, 15, 14, 13, 12],
            })
        }

        metrics = analyzer.calculate_sensitivity_metrics(results, 'equity_irr_percent', 14.0)

        assert len(metrics) == 1
        assert 'Elasticity' in metrics.columns
        assert 'Range' in metrics.columns


class TestScenarioAnalysis:
    """Test scenario analysis"""

    def test_standard_scenarios(self):
        """Test standard scenario definitions"""
        analyzer = ScenarioAnalysis()
        scenarios = analyzer.define_standard_scenarios()

        assert 'Base' in scenarios
        assert 'Conservative' in scenarios
        assert 'Optimistic' in scenarios
        assert 'Stress' in scenarios

    def test_p_scenarios(self):
        """Test P10/P50/P90 scenarios"""
        analyzer = ScenarioAnalysis()
        scenarios = analyzer.define_p_scenarios(
            base_generation=15_000_000,
            generation_p10=16_000_000,
            generation_p50=15_000_000,
            generation_p90=14_000_000
        )

        assert 'P10' in scenarios
        assert 'P50' in scenarios
        assert 'P90' in scenarios

    def test_scenario_comparison(self):
        """Test scenario comparison"""
        analyzer = ScenarioAnalysis()
        analyzer.define_standard_scenarios()

        def calc_func(params, base_inputs):
            return {'irr': 14.0 * params.generation_factor}

        results = analyzer.run_scenarios(calc_func, {})
        comparison = analyzer.compare_scenarios(['irr'])

        assert len(comparison) == 4  # 4 standard scenarios
        assert 'Scenario' in comparison.columns
        assert 'irr' in comparison.columns


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
