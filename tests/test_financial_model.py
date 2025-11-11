"""Tests for financial modeling module."""

import pytest
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from modules.financial_modeling import FinancialModel
from modules.financial_modeling.financial_model import FinancialParameters


def test_financial_parameters_creation():
    """Test financial parameters creation."""
    params = FinancialParameters(
        capacity_kw=1000,
        annual_generation_kwh=1500000
    )
    assert params.capacity_kw == 1000
    assert params.capex_per_kw == 48000


def test_capex_calculation():
    """Test CAPEX calculation."""
    params = FinancialParameters(
        capacity_kw=1000,
        annual_generation_kwh=1500000
    )
    model = FinancialModel(params)
    capex = model.calculate_capex()

    assert capex['total'] == 48000000  # 1000 kW * 48000/kW
    assert 'modules' in capex
    assert 'inverters' in capex


def test_financing_calculation():
    """Test financing calculation."""
    params = FinancialParameters(
        capacity_kw=1000,
        annual_generation_kwh=1500000
    )
    model = FinancialModel(params)
    capex = model.calculate_capex()
    financing = model.calculate_financing(capex['total'])

    assert financing['debt_percentage'] == 70.0
    assert financing['debt'] == capex['total'] * 0.7
    assert financing['equity'] == capex['total'] * 0.3


def test_cash_flow_generation():
    """Test cash flow generation."""
    params = FinancialParameters(
        capacity_kw=1000,
        annual_generation_kwh=1500000
    )
    model = FinancialModel(params)
    cash_flows = model.generate_cash_flows()

    assert len(cash_flows) == 26  # Year 0 + 25 years
    assert cash_flows['year'].max() == 25
    assert 'revenue' in cash_flows.columns
    assert 'free_cash_flow' in cash_flows.columns


def test_irr_calculation():
    """Test IRR calculation."""
    params = FinancialParameters(
        capacity_kw=1000,
        annual_generation_kwh=1500000
    )
    model = FinancialModel(params)
    model.generate_cash_flows()
    irr = model.calculate_irr()

    assert isinstance(irr, float)
    assert irr > 0


def test_lcoe_calculation():
    """Test LCOE calculation."""
    params = FinancialParameters(
        capacity_kw=1000,
        annual_generation_kwh=1500000
    )
    model = FinancialModel(params)
    model.generate_cash_flows()
    lcoe = model.calculate_lcoe()

    assert isinstance(lcoe, float)
    assert lcoe > 0


def test_complete_analysis():
    """Test complete financial analysis."""
    params = FinancialParameters(
        capacity_kw=1000,
        annual_generation_kwh=1500000
    )
    model = FinancialModel(params)
    results = model.run_complete_analysis()

    assert 'irr' in results
    assert 'npv' in results
    assert 'lcoe' in results
    assert 'payback_period' in results
    assert 'min_dscr' in results
    assert 'roe' in results
