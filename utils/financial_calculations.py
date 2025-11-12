"""
Financial modeling and analysis utilities
"""
import numpy as np
import pandas as pd
from typing import Dict, List
from utils.config import (
    DEFAULT_INFLATION_RATE,
    DEFAULT_DISCOUNT_RATE,
    DEFAULT_ELECTRICITY_ESCALATION,
    DEFAULT_O_M_ESCALATION,
    DEGRADATION_RATE
)


def calculate_npv(cash_flows: List[float], discount_rate: float) -> float:
    """
    Calculate Net Present Value

    Args:
        cash_flows: List of cash flows (year 0 is initial investment)
        discount_rate: Discount rate as decimal

    Returns:
        NPV value
    """
    npv = 0
    for year, cash_flow in enumerate(cash_flows):
        npv += cash_flow / ((1 + discount_rate) ** year)
    return npv


def calculate_irr(cash_flows: List[float], initial_guess: float = 0.1) -> float:
    """
    Calculate Internal Rate of Return using Newton-Raphson method

    Args:
        cash_flows: List of cash flows
        initial_guess: Initial guess for IRR

    Returns:
        IRR as decimal
    """
    def npv_at_rate(rate):
        return sum(cf / ((1 + rate) ** i) for i, cf in enumerate(cash_flows))

    def npv_derivative(rate):
        return sum(-i * cf / ((1 + rate) ** (i + 1)) for i, cf in enumerate(cash_flows))

    rate = initial_guess
    for _ in range(100):  # Maximum iterations
        npv_val = npv_at_rate(rate)
        if abs(npv_val) < 0.01:
            return rate
        derivative = npv_derivative(rate)
        if derivative == 0:
            break
        rate = rate - npv_val / derivative

    # If Newton-Raphson fails, try numpy's solution
    try:
        return float(np.irr(cash_flows))
    except:
        return 0.0


def calculate_payback_period(cash_flows: List[float]) -> float:
    """
    Calculate payback period in years

    Args:
        cash_flows: List of cash flows

    Returns:
        Payback period in years (or -1 if never pays back)
    """
    cumulative = 0
    for year, cash_flow in enumerate(cash_flows):
        cumulative += cash_flow
        if cumulative >= 0 and year > 0:
            # Interpolate for fractional year
            prev_cumulative = cumulative - cash_flow
            fraction = -prev_cumulative / cash_flow
            return year - 1 + fraction

    return -1  # Never pays back


def calculate_lcoe(
    total_investment: float,
    annual_om_cost: float,
    annual_energy_production: float,
    project_lifetime: int,
    discount_rate: float
) -> float:
    """
    Calculate Levelized Cost of Energy

    Args:
        total_investment: Total upfront investment
        annual_om_cost: Annual O&M cost (year 1)
        annual_energy_production: Annual energy production (year 1)
        project_lifetime: Project lifetime in years
        discount_rate: Discount rate

    Returns:
        LCOE in $/kWh
    """
    # Calculate present value of costs
    pv_costs = total_investment
    for year in range(1, project_lifetime + 1):
        om_cost = annual_om_cost * ((1 + DEFAULT_O_M_ESCALATION) ** (year - 1))
        pv_costs += om_cost / ((1 + discount_rate) ** year)

    # Calculate present value of energy production
    pv_energy = 0
    for year in range(1, project_lifetime + 1):
        degraded_production = annual_energy_production * ((1 - DEGRADATION_RATE) ** (year - 1))
        pv_energy += degraded_production / ((1 + discount_rate) ** year)

    return pv_costs / pv_energy if pv_energy > 0 else 0


def calculate_ppa_financials(
    system_capacity_kw: float,
    annual_production_kwh: float,
    ppa_rate: float,
    escalation_rate: float,
    contract_term: int,
    upfront_cost: float,
    annual_om_cost: float,
    discount_rate: float,
    tax_credit_percent: float = 30.0,
    depreciation_schedule: List[float] = None,
    tax_rate: float = 0.21
) -> Dict[str, any]:
    """
    Calculate comprehensive PPA financial model

    Args:
        system_capacity_kw: System capacity in kW
        annual_production_kwh: First year production
        ppa_rate: PPA rate in $/kWh
        escalation_rate: Annual PPA escalation rate
        contract_term: Contract term in years
        upfront_cost: Total upfront cost
        annual_om_cost: Annual O&M cost (year 1)
        discount_rate: Discount rate
        tax_credit_percent: Investment tax credit percentage
        depreciation_schedule: MACRS depreciation schedule
        tax_rate: Corporate tax rate

    Returns:
        Dictionary with financial metrics and cash flow projections
    """
    if depreciation_schedule is None:
        # 5-year MACRS schedule
        depreciation_schedule = [0.20, 0.32, 0.192, 0.1152, 0.1152, 0.0576]

    cash_flows = []
    annual_details = []

    # Year 0: Initial investment
    itc = upfront_cost * (tax_credit_percent / 100)
    initial_cash_flow = -upfront_cost + itc
    cash_flows.append(initial_cash_flow)

    # Operating years
    for year in range(1, contract_term + 1):
        # Revenue
        degraded_production = annual_production_kwh * ((1 - DEGRADATION_RATE) ** (year - 1))
        ppa_rate_year = ppa_rate * ((1 + escalation_rate) ** (year - 1))
        revenue = degraded_production * ppa_rate_year

        # Operating costs
        om_cost = annual_om_cost * ((1 + DEFAULT_O_M_ESCALATION) ** (year - 1))

        # Depreciation tax benefit (if within depreciation period)
        depreciation_benefit = 0
        if year <= len(depreciation_schedule):
            depreciation = upfront_cost * depreciation_schedule[year - 1]
            depreciation_benefit = depreciation * tax_rate

        # Net cash flow (simplified - not including debt service)
        net_cash_flow = revenue - om_cost + depreciation_benefit

        cash_flows.append(net_cash_flow)

        annual_details.append({
            'year': year,
            'production_kwh': degraded_production,
            'ppa_rate': ppa_rate_year,
            'revenue': revenue,
            'om_cost': om_cost,
            'depreciation_benefit': depreciation_benefit,
            'net_cash_flow': net_cash_flow
        })

    # Calculate metrics
    npv = calculate_npv(cash_flows, discount_rate)
    irr = calculate_irr(cash_flows)
    payback = calculate_payback_period(cash_flows)
    lcoe = calculate_lcoe(
        upfront_cost - itc,
        annual_om_cost,
        annual_production_kwh,
        contract_term,
        discount_rate
    )

    total_revenue = sum(detail['revenue'] for detail in annual_details)
    total_costs = sum(detail['om_cost'] for detail in annual_details) + (upfront_cost - itc)
    total_savings = total_revenue - total_costs

    return {
        'npv': npv,
        'irr': irr * 100,  # Convert to percentage
        'payback_period_years': payback,
        'lcoe': lcoe,
        'total_revenue': total_revenue,
        'total_costs': total_costs,
        'total_savings': total_savings,
        'cash_flows': cash_flows,
        'annual_details': annual_details,
        'roi_percent': (total_savings / (upfront_cost - itc)) * 100
    }


def calculate_customer_savings(
    annual_consumption_kwh: float,
    current_utility_rate: float,
    ppa_rate: float,
    utility_escalation: float,
    ppa_escalation: float,
    contract_term: int
) -> Dict[str, any]:
    """
    Calculate customer savings under PPA vs utility

    Args:
        annual_consumption_kwh: Annual consumption
        current_utility_rate: Current utility rate ($/kWh)
        ppa_rate: PPA rate ($/kWh)
        utility_escalation: Utility rate escalation
        ppa_escalation: PPA rate escalation
        contract_term: Contract term in years

    Returns:
        Dictionary with savings analysis
    """
    annual_savings = []
    cumulative_savings = 0

    for year in range(1, contract_term + 1):
        # Calculate rates
        utility_rate_year = current_utility_rate * ((1 + utility_escalation) ** (year - 1))
        ppa_rate_year = ppa_rate * ((1 + ppa_escalation) ** (year - 1))

        # Calculate costs
        utility_cost = annual_consumption_kwh * utility_rate_year
        ppa_cost = annual_consumption_kwh * ppa_rate_year

        # Calculate savings
        annual_saving = utility_cost - ppa_cost
        cumulative_savings += annual_saving

        annual_savings.append({
            'year': year,
            'utility_rate': utility_rate_year,
            'ppa_rate': ppa_rate_year,
            'utility_cost': utility_cost,
            'ppa_cost': ppa_cost,
            'annual_saving': annual_saving,
            'cumulative_saving': cumulative_savings
        })

    total_utility_cost = sum(s['utility_cost'] for s in annual_savings)
    total_ppa_cost = sum(s['ppa_cost'] for s in annual_savings)

    return {
        'total_savings': cumulative_savings,
        'total_utility_cost': total_utility_cost,
        'total_ppa_cost': total_ppa_cost,
        'savings_percent': (cumulative_savings / total_utility_cost) * 100,
        'annual_savings': annual_savings
    }


def calculate_debt_service(
    loan_amount: float,
    interest_rate: float,
    loan_term_years: int
) -> Dict[str, any]:
    """
    Calculate debt service schedule

    Args:
        loan_amount: Loan amount
        interest_rate: Annual interest rate (decimal)
        loan_term_years: Loan term in years

    Returns:
        Dictionary with debt service schedule
    """
    # Calculate monthly payment
    monthly_rate = interest_rate / 12
    num_payments = loan_term_years * 12

    if monthly_rate > 0:
        monthly_payment = loan_amount * (
            monthly_rate * (1 + monthly_rate) ** num_payments
        ) / ((1 + monthly_rate) ** num_payments - 1)
    else:
        monthly_payment = loan_amount / num_payments

    annual_payment = monthly_payment * 12

    # Create amortization schedule
    balance = loan_amount
    schedule = []

    for year in range(1, loan_term_years + 1):
        annual_interest = 0
        annual_principal = 0

        for month in range(12):
            if balance <= 0:
                break

            interest_payment = balance * monthly_rate
            principal_payment = monthly_payment - interest_payment

            balance -= principal_payment
            annual_interest += interest_payment
            annual_principal += principal_payment

        schedule.append({
            'year': year,
            'payment': annual_payment,
            'principal': annual_principal,
            'interest': annual_interest,
            'balance': max(0, balance)
        })

    return {
        'annual_payment': annual_payment,
        'total_interest': sum(s['interest'] for s in schedule),
        'schedule': schedule
    }


def calculate_project_returns(
    revenue_stream: List[float],
    cost_stream: List[float],
    initial_investment: float,
    discount_rate: float
) -> Dict[str, any]:
    """
    Calculate comprehensive project returns

    Returns:
        Dictionary with various return metrics
    """
    # Build cash flows
    cash_flows = [-initial_investment]
    for rev, cost in zip(revenue_stream, cost_stream):
        cash_flows.append(rev - cost)

    npv = calculate_npv(cash_flows, discount_rate)
    irr = calculate_irr(cash_flows)
    payback = calculate_payback_period(cash_flows)

    total_revenue = sum(revenue_stream)
    total_costs = sum(cost_stream) + initial_investment

    return {
        'npv': npv,
        'irr': irr * 100,
        'payback_period': payback,
        'total_revenue': total_revenue,
        'total_costs': total_costs,
        'net_profit': total_revenue - total_costs,
        'roi_percent': ((total_revenue - total_costs) / initial_investment) * 100
    }
