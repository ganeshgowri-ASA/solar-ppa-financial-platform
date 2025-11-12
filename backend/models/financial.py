"""Financial modeling models."""

from sqlalchemy import Column, String, Float, Integer, JSON, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class FinancialModel(BaseModel):
    """Financial model for solar PPA projects."""

    __tablename__ = "financial_models"

    # Foreign Keys
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)

    # Model Information
    model_name = Column(String(255))
    model_version = Column(String(50))
    model_date = Column(String(50))
    analyst_name = Column(String(255))

    # ==================== Capital Costs ====================

    # System Costs
    module_cost = Column(Float)  # USD
    inverter_cost = Column(Float)
    mounting_structure_cost = Column(Float)
    electrical_bos_cost = Column(Float)  # Balance of System
    civil_works_cost = Column(Float)
    labor_cost = Column(Float)
    grid_connection_cost = Column(Float)

    # Additional Costs
    land_lease_cost = Column(Float)  # USD total or annual
    land_lease_annual = Column(Float)  # USD per year
    development_cost = Column(Float)
    permitting_cost = Column(Float)
    engineering_cost = Column(Float)
    contingency_cost = Column(Float)

    # Total Capital Cost
    total_capex = Column(Float)  # USD
    capex_per_watt = Column(Float)  # USD/W
    capex_per_kwp = Column(Float)  # USD/kWp

    # ==================== Operating Costs ====================

    # Annual O&M Costs
    om_cost_annual = Column(Float)  # USD per year
    om_cost_per_kwp = Column(Float)  # USD per kWp per year
    om_escalation_rate = Column(Float)  # percentage per year

    # Specific O&M Components
    cleaning_cost_annual = Column(Float)
    security_cost_annual = Column(Float)
    monitoring_cost_annual = Column(Float)
    vegetation_management_annual = Column(Float)
    insurance_cost_annual = Column(Float)
    property_tax_annual = Column(Float)

    # Major Maintenance
    inverter_replacement_cost = Column(Float)
    inverter_replacement_year = Column(Integer)
    module_replacement_cost = Column(Float)
    module_replacement_schedule = Column(JSON)

    # ==================== Revenue ====================

    # Energy Production
    year1_production_kwh = Column(Float)
    annual_production_profile = Column(JSON)  # year-by-year
    capacity_factor = Column(Float)  # percentage
    performance_ratio = Column(Float)
    degradation_rate = Column(Float)  # percentage per year

    # Pricing
    ppa_rate_year1 = Column(Float)  # USD per kWh
    ppa_escalation_rate = Column(Float)  # percentage per year
    ppa_rate_schedule = Column(JSON)  # year-by-year rates
    project_life_years = Column(Integer)

    # Revenue Streams
    energy_revenue_annual = Column(JSON)  # year-by-year
    incentive_revenue = Column(JSON)  # tax credits, grants, etc.
    rec_revenue_annual = Column(JSON)  # Renewable Energy Credits
    total_revenue_annual = Column(JSON)

    # ==================== Financial Metrics ====================

    # Time Value of Money
    discount_rate = Column(Float)  # percentage
    inflation_rate = Column(Float)  # percentage
    nominal_discount_rate = Column(Float)

    # Returns
    npv = Column(Float)  # Net Present Value (USD)
    irr = Column(Float)  # Internal Rate of Return (percentage)
    equity_irr = Column(Float)  # percentage
    project_irr = Column(Float)  # percentage

    # Payback
    simple_payback_years = Column(Float)
    discounted_payback_years = Column(Float)

    # Profitability
    roi = Column(Float)  # Return on Investment (percentage)
    profit_margin = Column(Float)  # percentage
    benefit_cost_ratio = Column(Float)

    # Energy Economics
    lcoe = Column(Float)  # Levelized Cost of Energy (USD per kWh)
    lcoe_real = Column(Float)  # real LCOE
    lcoe_nominal = Column(Float)  # nominal LCOE

    # ==================== Financing ====================

    # Debt Financing
    debt_amount = Column(Float)  # USD
    debt_percentage = Column(Float)  # percentage of total cost
    interest_rate = Column(Float)  # percentage
    loan_term_years = Column(Integer)
    debt_service_coverage_ratio = Column(Float)  # DSCR

    # Equity
    equity_amount = Column(Float)  # USD
    equity_percentage = Column(Float)  # percentage of total cost

    # Debt Schedule
    debt_service_annual = Column(JSON)  # year-by-year
    interest_payment_annual = Column(JSON)
    principal_payment_annual = Column(JSON)

    # ==================== Tax Benefits ====================

    # Depreciation
    depreciation_method = Column(String(50))  # MACRS, straight-line, etc.
    depreciation_schedule = Column(JSON)
    depreciation_period_years = Column(Integer)

    # Tax Credits
    itc_percentage = Column(Float)  # Investment Tax Credit
    itc_amount = Column(Float)  # USD
    ptc_rate = Column(Float)  # Production Tax Credit (USD per kWh)
    ptc_duration_years = Column(Integer)

    # Tax Savings
    tax_rate = Column(Float)  # percentage
    annual_tax_benefit = Column(JSON)

    # ==================== Cash Flows ====================

    # Annual Cash Flows
    cash_flow_annual = Column(JSON)  # year-by-year
    cumulative_cash_flow = Column(JSON)
    operating_cash_flow_annual = Column(JSON)
    free_cash_flow_annual = Column(JSON)

    # Cash Flow to Equity
    equity_cash_flow_annual = Column(JSON)

    # ==================== Sensitivity Analysis ====================

    # Key Sensitivities
    capex_sensitivity = Column(JSON)  # NPV vs CAPEX variation
    ppa_rate_sensitivity = Column(JSON)  # NPV vs PPA rate
    production_sensitivity = Column(JSON)  # NPV vs production
    discount_rate_sensitivity = Column(JSON)

    # Scenario Analysis
    base_case_npv = Column(Float)
    optimistic_case_npv = Column(Float)
    pessimistic_case_npv = Column(Float)
    scenarios = Column(JSON)  # detailed scenarios

    # ==================== Risk Analysis ====================

    # Monte Carlo Results (if performed)
    probability_npv_positive = Column(Float)  # percentage
    npv_percentile_10 = Column(Float)
    npv_percentile_50 = Column(Float)
    npv_percentile_90 = Column(Float)
    risk_adjusted_npv = Column(Float)

    # ==================== Comparisons ====================

    # Benchmarks
    grid_electricity_cost = Column(Float)  # USD per kWh
    savings_vs_grid_annual = Column(JSON)
    cumulative_savings = Column(JSON)

    # Alternative Scenarios
    buyback_rate = Column(Float)  # USD per kWh for excess power
    net_metering_available = Column(Boolean, default=False)

    # ==================== Environmental Impact ====================

    # Carbon Metrics
    co2_avoided_annual = Column(Float)  # tons per year
    co2_avoided_lifetime = Column(Float)  # tons
    carbon_credit_value = Column(Float)  # USD

    # Social Cost of Carbon
    social_cost_carbon = Column(Float)  # USD per ton CO2
    environmental_benefit_value = Column(Float)  # USD

    # ==================== Reports & Visualizations ====================

    # Financial Statements
    pro_forma_income_statement = Column(JSON)
    pro_forma_balance_sheet = Column(JSON)
    pro_forma_cash_flow_statement = Column(JSON)

    # Charts
    cash_flow_chart_url = Column(String(500))
    npv_sensitivity_chart_url = Column(String(500))
    waterfall_chart_url = Column(String(500))

    # Documents
    financial_model_file_url = Column(String(500))
    executive_summary_url = Column(String(500))

    # ==================== Assumptions ====================

    # Key Assumptions
    assumptions = Column(JSON)  # all model assumptions
    assumptions_notes = Column(String(2000))

    # Model Validation
    is_validated = Column(Boolean, default=False)
    validator_name = Column(String(255))
    validation_notes = Column(String(1000))

    # Status
    is_complete = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=False)
    approval_notes = Column(String(1000))

    # Relationships
    project = relationship("Project", back_populates="financial_models")
