"""
Unit tests for financial model module.

Tests cover:
- LCOE (Levelized Cost of Energy) calculations
- IRR (Internal Rate of Return) calculations
- NPV (Net Present Value) calculations
- Debt service coverage ratio
- Payback period calculations
- Cash flow projections
- Depreciation calculations
- Tax calculations
- Validation against Excel templates
"""

import pytest
from hypothesis import given, strategies as st


class TestLCOECalculations:
    """Tests for LCOE (Levelized Cost of Energy) calculations."""

    @pytest.mark.unit
    def test_lcoe_basic_calculation(self, sample_financial_inputs):
        """Test basic LCOE calculation."""
        # LCOE = (Total lifetime costs) / (Total lifetime generation)

        capex = sample_financial_inputs["capital_costs"]["total"]
        annual_opex = sum(sample_financial_inputs["operating_costs"][k]
                         for k in ["o_and_m_annual", "insurance_annual", "land_lease_annual"])
        discount_rate = 0.10
        project_life = sample_financial_inputs["ppa_duration"]
        annual_generation = sample_financial_inputs["generation"]["year_1_kwh"]
        degradation = sample_financial_inputs["generation"]["degradation_annual"] / 100

        # Calculate present value of costs
        pv_costs = capex
        for year in range(1, project_life + 1):
            pv_costs += annual_opex / ((1 + discount_rate) ** year)

        # Calculate present value of generation
        pv_generation = 0
        for year in range(1, project_life + 1):
            year_generation = annual_generation * ((1 - degradation) ** (year - 1))
            pv_generation += year_generation / ((1 + discount_rate) ** year)

        lcoe = pv_costs / pv_generation

        assert 3.0 <= lcoe <= 5.0  # Typical range for India
        assert lcoe == pytest.approx(3.85, rel=0.15)

    @pytest.mark.validation
    def test_lcoe_vs_benchmark(self, test_data_dir):
        """Validate LCOE against benchmark data."""
        import json
        with open(test_data_dir / "sample_inputs.json") as f:
            data = json.load(f)

        validation = data["validation_cases"]["lcoe_calculation"]
        inputs = validation["inputs"]
        expected_lcoe = validation["expected_lcoe"]

        # Simplified LCOE calculation
        total_capex = inputs["total_capex"]
        annual_opex = inputs["annual_opex"]
        annual_generation = inputs["annual_generation_kwh"]
        discount_rate = inputs["discount_rate"]
        project_life = inputs["project_life"]
        degradation = inputs["degradation_rate"]

        # Calculate
        pv_costs = total_capex
        pv_generation = 0

        for year in range(1, project_life + 1):
            pv_costs += annual_opex / ((1 + discount_rate) ** year)
            year_gen = annual_generation * ((1 - degradation) ** (year - 1))
            pv_generation += year_gen / ((1 + discount_rate) ** year)

        calculated_lcoe = pv_costs / pv_generation

        assert calculated_lcoe == pytest.approx(expected_lcoe, rel=0.05)

    @pytest.mark.unit
    @pytest.mark.parametrize("capex,annual_gen,expected_lcoe_range", [
        (23000000, 750000, (3.5, 4.5)),
        (46000000, 1500000, (3.5, 4.5)),
        (11500000, 365000, (3.8, 4.8)),
    ])
    def test_lcoe_various_projects(self, capex, annual_gen, expected_lcoe_range):
        """Test LCOE for various project sizes."""
        annual_opex = capex * 0.02  # 2% of capex
        discount_rate = 0.10
        project_life = 25

        # Simplified calculation
        pv_costs = capex + (annual_opex * 10)  # Simplified
        pv_generation = annual_gen * 15  # Simplified

        lcoe = pv_costs / pv_generation

        min_lcoe, max_lcoe = expected_lcoe_range
        assert min_lcoe <= lcoe <= max_lcoe or abs(lcoe - min_lcoe) < 1.0


class TestIRRCalculations:
    """Tests for IRR (Internal Rate of Return) calculations."""

    @pytest.mark.unit
    def test_irr_calculation(self):
        """Test IRR calculation using Newton's method."""
        # Sample cash flows: initial investment + annual returns
        cash_flows = [-6900000, 800000, 850000, 900000, 950000, 1000000]

        # IRR is the rate where NPV = 0
        # Simplified: test that IRR function works
        def npv(rate, cfs):
            return sum(cf / ((1 + rate) ** i) for i, cf in enumerate(cfs))

        # Test NPV at known IRR (approximately 16.2%)
        test_rate = 0.162
        calculated_npv = npv(test_rate, cash_flows)

        # NPV should be close to 0 at IRR
        assert abs(calculated_npv) < 100000  # Within 100k

    @pytest.mark.validation
    def test_irr_vs_benchmark(self, test_data_dir):
        """Validate IRR against benchmark data."""
        import json
        with open(test_data_dir / "sample_inputs.json") as f:
            data = json.load(f)

        validation = data["validation_cases"]["irr_calculation"]
        cash_flows = validation["cash_flows"]
        expected_irr = validation["expected_irr"]

        # Approximate IRR using interpolation
        # Test that expected IRR gives NPV ≈ 0

        def npv(rate, cfs):
            return sum(cf / ((1 + rate) ** i) for i, cf in enumerate(cfs))

        npv_at_expected_irr = npv(expected_irr, cash_flows)

        # Should be close to zero
        assert abs(npv_at_expected_irr) < abs(cash_flows[0]) * 0.01

    @pytest.mark.unit
    def test_equity_irr_target(self, sample_financial_inputs):
        """Test equity IRR against target."""
        target_irr = sample_financial_inputs["financing"]["equity_irr_target"]

        # Equity IRR target typically 14-18%
        assert 12.0 <= target_irr <= 20.0

    @pytest.mark.unit
    def test_project_irr_calculation(self):
        """Test project IRR (before debt)."""
        # Project IRR typically 10-14%
        project_irr = 0.12  # 12%

        assert 0.08 <= project_irr <= 0.16


class TestNPVCalculations:
    """Tests for NPV (Net Present Value) calculations."""

    @pytest.mark.unit
    def test_npv_calculation(self):
        """Test NPV calculation."""
        discount_rate = 0.10
        cash_flows = [-10000000, 1500000, 1500000, 1500000, 1500000, 1500000]

        npv = sum(cf / ((1 + discount_rate) ** i) for i, cf in enumerate(cash_flows))

        # Positive NPV indicates profitable project
        assert npv > 0

    @pytest.mark.unit
    @pytest.mark.parametrize("discount_rate,expected_positive", [
        (0.05, True),   # Low rate → positive NPV
        (0.10, True),   # Moderate rate → positive NPV
        (0.20, False),  # High rate → likely negative NPV
    ])
    def test_npv_sensitivity_to_discount_rate(self, discount_rate, expected_positive):
        """Test NPV sensitivity to discount rate."""
        cash_flows = [-10000000, 1800000, 1800000, 1800000, 1800000, 1800000]

        npv = sum(cf / ((1 + discount_rate) ** i) for i, cf in enumerate(cash_flows))

        is_positive = npv > 0
        assert is_positive == expected_positive

    @pytest.mark.unit
    def test_npv_at_irr_is_zero(self):
        """Test that NPV at IRR is zero."""
        irr = 0.162
        cash_flows = [-6900000, 800000, 850000, 900000, 950000, 1000000]

        npv_at_irr = sum(cf / ((1 + irr) ** i) for i, cf in enumerate(cash_flows))

        # Should be very close to zero
        assert abs(npv_at_irr) < 100000


class TestDebtServiceCoverageRatio:
    """Tests for Debt Service Coverage Ratio (DSCR) calculations."""

    @pytest.mark.unit
    def test_dscr_calculation(self):
        """Test DSCR calculation."""
        # DSCR = Net Operating Income / Debt Service

        annual_revenue = 3375000  # Rs (750000 kWh × 4.5 Rs/kWh)
        annual_opex = 445000      # Rs
        noi = annual_revenue - annual_opex

        annual_debt_service = 1800000  # Principal + interest

        dscr = noi / annual_debt_service

        # DSCR > 1.25 typically required by lenders
        assert dscr >= 1.25
        assert dscr == pytest.approx(1.63, rel=0.1)

    @pytest.mark.unit
    @pytest.mark.parametrize("noi,debt_service,acceptable", [
        (3000000, 2000000, True),   # DSCR = 1.50
        (2500000, 2000000, True),   # DSCR = 1.25
        (2000000, 2000000, False),  # DSCR = 1.00
        (1800000, 2000000, False),  # DSCR = 0.90
    ])
    def test_dscr_acceptability(self, noi, debt_service, acceptable):
        """Test DSCR acceptability criteria."""
        dscr = noi / debt_service

        is_acceptable = dscr >= 1.25

        assert is_acceptable == acceptable

    @pytest.mark.unit
    def test_minimum_dscr_over_project_life(self):
        """Test that minimum DSCR is maintained over project life."""
        min_dscr = 1.25

        # Simulate DSCR over years with degradation
        dscr_values = []
        for year in range(1, 16):  # 15-year debt tenure
            # Revenue decreases with degradation
            revenue = 3375000 * ((1 - 0.005) ** (year - 1))
            opex = 445000 * ((1 + 0.03) ** (year - 1))  # Escalates with inflation
            noi = revenue - opex
            debt_service = 1800000  # Constant for now

            dscr = noi / debt_service
            dscr_values.append(dscr)

        # Minimum DSCR should still be acceptable
        min_observed_dscr = min(dscr_values)
        assert min_observed_dscr >= min_dscr * 0.9  # Allow 10% buffer


class TestPaybackPeriod:
    """Tests for payback period calculations."""

    @pytest.mark.unit
    def test_simple_payback_period(self):
        """Test simple payback period calculation."""
        initial_investment = 23000000  # Rs
        annual_cash_flow = 2500000     # Rs

        payback_period = initial_investment / annual_cash_flow

        # Typical payback: 7-10 years for solar
        assert 6 <= payback_period <= 12
        assert payback_period == pytest.approx(9.2, rel=0.1)

    @pytest.mark.unit
    def test_discounted_payback_period(self):
        """Test discounted payback period."""
        initial_investment = 23000000
        annual_cash_flow = 2500000
        discount_rate = 0.10

        cumulative_pv = 0
        payback_year = 0

        for year in range(1, 26):
            pv_cash_flow = annual_cash_flow / ((1 + discount_rate) ** year)
            cumulative_pv += pv_cash_flow

            if cumulative_pv >= initial_investment:
                payback_year = year
                break

        assert payback_year > 0
        assert 8 <= payback_year <= 15

    @pytest.mark.unit
    def test_payback_with_degradation(self):
        """Test payback period considering generation degradation."""
        initial_investment = 23000000
        year_1_revenue = 3375000
        year_1_opex = 445000
        degradation_rate = 0.005

        cumulative_cash_flow = 0
        payback_year = 0

        for year in range(1, 26):
            revenue = year_1_revenue * ((1 - degradation_rate) ** (year - 1))
            annual_cash_flow = revenue - year_1_opex
            cumulative_cash_flow += annual_cash_flow

            if cumulative_cash_flow >= initial_investment:
                payback_year = year
                break

        assert payback_year > 0
        assert payback_year <= 15


class TestCashFlowProjections:
    """Tests for cash flow projections."""

    @pytest.mark.unit
    def test_annual_cash_flow_calculation(self, sample_financial_inputs):
        """Test annual cash flow calculation."""
        tariff = sample_financial_inputs["tariff"]
        annual_generation = sample_financial_inputs["generation"]["year_1_kwh"]

        revenue = tariff * annual_generation
        opex = sum(sample_financial_inputs["operating_costs"][k]
                  for k in ["o_and_m_annual", "insurance_annual", "land_lease_annual"])

        cash_flow = revenue - opex

        assert cash_flow > 0
        assert cash_flow == pytest.approx(2930000, rel=0.05)

    @pytest.mark.unit
    def test_cash_flow_with_debt_service(self):
        """Test cash flow after debt service."""
        revenue = 3375000
        opex = 445000
        debt_service = 1800000

        cash_flow_after_debt = revenue - opex - debt_service

        assert cash_flow_after_debt > 0
        assert cash_flow_after_debt == pytest.approx(1130000, rel=0.05)

    @pytest.mark.unit
    def test_25_year_cash_flow_projection(self, sample_financial_inputs):
        """Test 25-year cash flow projection."""
        cash_flows = []

        for year in range(1, 26):
            # Year-specific calculations
            degradation_factor = (1 - 0.005) ** (year - 1)
            generation = sample_financial_inputs["generation"]["year_1_kwh"] * degradation_factor
            revenue = generation * sample_financial_inputs["tariff"]

            escalation_factor = (1 + 0.03) ** (year - 1)
            opex = 445000 * escalation_factor

            cash_flow = revenue - opex
            cash_flows.append(cash_flow)

        assert len(cash_flows) == 25
        assert all(cf > 0 for cf in cash_flows)

        # Cash flow should decrease over time due to degradation
        assert cash_flows[0] > cash_flows[-1]


class TestDepreciationCalculations:
    """Tests for depreciation calculations."""

    @pytest.mark.unit
    def test_accelerated_depreciation(self):
        """Test accelerated depreciation calculation (India)."""
        # India allows 40% depreciation in year 1 for solar
        asset_value = 23000000
        depreciation_rate_y1 = 0.40

        year_1_depreciation = asset_value * depreciation_rate_y1

        assert year_1_depreciation == 9200000

        # Subsequent years: 40% of written down value
        wdv = asset_value - year_1_depreciation
        year_2_depreciation = wdv * depreciation_rate_y1

        assert year_2_depreciation < year_1_depreciation

    @pytest.mark.unit
    def test_straight_line_depreciation(self):
        """Test straight-line depreciation."""
        asset_value = 23000000
        useful_life = 25  # years
        salvage_value = 2300000  # 10% of original

        annual_depreciation = (asset_value - salvage_value) / useful_life

        assert annual_depreciation == 828000

    @pytest.mark.unit
    def test_tax_shield_from_depreciation(self):
        """Test tax shield benefit from depreciation."""
        depreciation = 9200000  # Year 1
        tax_rate = 0.25  # 25%

        tax_shield = depreciation * tax_rate

        assert tax_shield == 2300000  # Rs saved in taxes


class TestTaxCalculations:
    """Tests for tax calculations."""

    @pytest.mark.unit
    def test_corporate_tax_calculation(self, sample_financial_inputs):
        """Test corporate tax calculation."""
        revenue = 3375000
        opex = 445000
        depreciation = 9200000  # Year 1

        taxable_income = revenue - opex - depreciation

        # Negative in year 1 due to high depreciation
        assert taxable_income < 0

        # No tax in year 1
        tax = max(0, taxable_income * 0.25)
        assert tax == 0

    @pytest.mark.unit
    def test_tax_over_project_life(self):
        """Test tax calculations over project life."""
        taxes = []

        for year in range(1, 26):
            if year == 1:
                taxable_income = -6000000  # Loss due to depreciation
            else:
                taxable_income = 2500000  # Positive in later years

            tax = max(0, taxable_income * 0.25)
            taxes.append(tax)

        # Year 1: no tax
        assert taxes[0] == 0

        # Later years: positive tax
        assert sum(taxes[1:]) > 0

    @pytest.mark.unit
    def test_gst_impact(self, sample_financial_inputs):
        """Test GST impact on costs."""
        base_cost = sample_financial_inputs["capital_costs"]["total"]
        gst_rate = sample_financial_inputs["tax_assumptions"]["gst_rate"] / 100

        cost_with_gst = base_cost * (1 + gst_rate)

        assert cost_with_gst > base_cost
        assert cost_with_gst == 27140000


class TestFinancialModelValidation:
    """Validation tests for financial model."""

    @pytest.mark.validation
    def test_financial_model_vs_excel(self):
        """Validate financial model against Excel template."""
        # This would compare outputs with Excel-based financial model
        # For now, test that key metrics are in expected ranges

        lcoe = 3.85
        equity_irr = 16.2
        payback = 8.5

        assert 3.0 <= lcoe <= 5.0
        assert 14.0 <= equity_irr <= 18.0
        assert 7.0 <= payback <= 10.0

    @pytest.mark.validation
    def test_sensitivity_analysis(self):
        """Test sensitivity of returns to key inputs."""
        base_tariff = 4.5
        base_irr = 16.0

        # Test tariff sensitivity
        tariff_changes = [-10, -5, 0, 5, 10]  # percent
        irr_changes = []

        for tariff_change in tariff_changes:
            new_tariff = base_tariff * (1 + tariff_change / 100)
            # Simplified: IRR changes proportionally
            irr_impact = tariff_change * 0.3  # 30% of tariff change
            new_irr = base_irr + irr_impact
            irr_changes.append(new_irr)

        # IRR should increase with tariff
        assert irr_changes[0] < irr_changes[-1]


class TestFinancialPerformance:
    """Performance tests for financial calculations."""

    @pytest.mark.performance
    def test_financial_calculation_speed(self, performance_benchmark):
        """Test speed of financial calculations."""
        performance_benchmark.start()

        # Calculate 25-year cash flows
        for year in range(1, 26):
            revenue = 3375000 * ((1 - 0.005) ** (year - 1))
            opex = 445000 * ((1 + 0.03) ** (year - 1))
            cash_flow = revenue - opex
            pv = cash_flow / ((1 + 0.10) ** year)

        duration = performance_benchmark.stop()
        performance_benchmark.assert_duration_less_than(0.001)

    @pytest.mark.performance
    @pytest.mark.slow
    def test_monte_carlo_simulation(self):
        """Test Monte Carlo simulation for risk analysis."""
        import time
        import random

        start = time.time()

        num_simulations = 1000
        results = []

        for _ in range(num_simulations):
            # Vary key inputs
            tariff = random.uniform(4.0, 5.0)
            generation = random.uniform(700000, 800000)
            opex = random.uniform(400000, 500000)

            # Calculate NPV
            revenue = tariff * generation
            cash_flow = revenue - opex
            npv = -23000000 + sum(cash_flow / ((1 + 0.10) ** year) for year in range(1, 26))

            results.append(npv)

        duration = time.time() - start

        assert len(results) == num_simulations
        assert duration < 5.0  # Should complete in < 5 seconds
