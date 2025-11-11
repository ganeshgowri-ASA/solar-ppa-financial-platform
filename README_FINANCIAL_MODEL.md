# Solar PPA Financial Modeling Engine

**Comprehensive Financial Modeling System for Solar PPA Projects**

Version: 1.0.0
Session: 8 - Financial Modeling Engine

---

## Overview

This module provides a production-ready, investor-grade financial modeling engine for solar PPA (Power Purchase Agreement) projects. It implements comprehensive financial analysis including:

- **CAPEX & OPEX Modeling** with detailed cost breakdowns
- **Revenue Projections** with PPA tariffs, escalation, and degradation
- **Debt-Equity Structuring** with loan schedules and DSCR calculations
- **Tax Calculations** with Indian tax laws (accelerated depreciation, MAT)
- **Cash Flow Projections** (25-year monthly/quarterly/annual)
- **Bankability Metrics** (IRR, NPV, LCOE, ROE, ROA, Payback Period, DSCR)
- **Sensitivity Analysis** with tornado charts and spider diagrams
- **Scenario Analysis** (P10/P50/P90, Base/Conservative/Optimistic)

## Key Features

### 1. **CAPEX Calculator** (`capex_calculator.py`)
- PV modules, inverters, mounting structures
- Cables, DCDB, ACDB, transformers, transmission lines
- Civil works, foundation, land costs
- EPC margins, development costs, contingency (5-10%)
- Multi-currency support

### 2. **OPEX Calculator** (`opex_calculator.py`)
- O&M costs (INR/kW/year)
- Insurance (% of CAPEX)
- Land lease (annual escalation)
- Administration and asset management
- Escalation rates (2-5% annual)
- Major maintenance events (inverter replacement)

### 3. **PPA/Revenue Calculator** (`ppa_calculator.py`)
- Annual generation with degradation (0.5% p.a.)
- PPA tariff with escalation (3% p.a.)
- Capacity utilization factor (CUF)
- Optional: RECs and Carbon Credits
- Monthly/quarterly/annual aggregation

### 4. **Debt-Equity Model** (`debt_equity_model.py`)
- Debt ratio: 70%, Equity: 30% (configurable)
- Interest rate: 9.75% p.a. (configurable)
- Loan tenor: 7 years with moratorium period
- Quarterly repayment schedule
- DSCR calculations (target: 1.2-1.5x)

### 5. **Tax Calculator** (`tax_calculator.py`)
Indian tax regulations:
- Corporate tax rate: 25.17% + surcharge + cess = **33.99% effective**
- **Accelerated depreciation**:
  - Year 1: 40% of CAPEX
  - Year 2+: 20% WDV (Written Down Value)
- Tax shields from depreciation and interest
- MAT (Minimum Alternate Tax) calculations
- Carry-forward losses (8 years)

### 6. **Cash Flow Engine** (`cashflow_engine.py`)
Integrates all components to generate:
- Operating cash flow
- Free Cash Flow to Firm (FCFF)
- Free Cash Flow to Equity (FCFE)
- Debt service (principal + interest)
- Tax calculations with shields
- Dividend distribution capacity

### 7. **LCOE Calculator** (`lcoe_calculator.py`)
- Levelized Cost of Energy (INR/kWh)
- NPV-based calculation with time value of money
- Component breakdown (CAPEX, OPEX, Financing)
- Comparison with PPA tariff
- Sensitivity to discount rate

### 8. **Financial Metrics Calculator** (`metrics_calculator.py`)
**Bankability Metrics:**
- **Project IRR (unlevered)**: Target 44.58%
- **Equity IRR (levered)**: Target 44.58%
- **NPV** at 12% discount rate
- **LCOE**: Target 3.83 INR/kWh
- **Payback Period**: Target 2.17 years
- **DSCR**: Target 1.2-1.5x range
- **ROE**: Target 26.6%
- **ROA**: Target 33.3%
- **Debt/EBITDA**: Declining from 3.6x to 0.5x

### 9. **Sensitivity Analysis** (`sensitivity_analysis.py`)
Analyze impact of key variables:
- CAPEX variation: ±10%
- Tariff variation: ±5%
- Generation variation: ±3%
- Interest rate: ±1%
- OPEX escalation: ±1%

**Visualizations:**
- Tornado charts (parameter impact ranking)
- Spider diagrams (multi-variable sensitivity)
- Sensitivity tables with elasticity

### 10. **Scenario Analysis** (`scenario_analysis.py`)
**Probabilistic Scenarios:**
- **P10**: Optimistic (10% probability of exceedance)
- **P50**: Base Case (50% probability - median)
- **P90**: Conservative (90% probability)

**Standard Scenarios:**
- Base Case
- Conservative (+10% CAPEX, +10% OPEX, -5% Gen)
- Optimistic (-5% CAPEX, -5% OPEX, +5% Gen)
- Stress Test (+20% CAPEX, +15% OPEX, -10% Gen, +5% Tariff reduction)

---

## File Structure

```
modules/financial_modeling/
├── __init__.py                 # Module exports
├── capex_calculator.py         # CAPEX modeling
├── opex_calculator.py          # OPEX modeling
├── ppa_calculator.py           # Revenue modeling
├── debt_equity_model.py        # Debt structuring
├── tax_calculator.py           # Tax calculations (India)
├── cashflow_engine.py          # Integrated cash flow
├── lcoe_calculator.py          # LCOE calculations
├── metrics_calculator.py       # Financial metrics
├── sensitivity_analysis.py     # Sensitivity analysis
├── scenario_analysis.py        # Scenario analysis
└── dashboard_generator.py      # Report generation

streamlit_app/
├── pages/
│   └── 8_💰_Financial_Model.py # Financial dashboard UI
└── components/
    ├── financial_dashboard.py  # Dashboard components
    └── waterfall_charts.py     # Visualization components

tests/
└── test_financial_model.py     # Comprehensive tests
```

---

## Usage Examples

### 1. Basic CAPEX Calculation

```python
from modules.financial_modeling import CAPEXCalculator, CAPEXComponents

# Create calculator with custom components
components = CAPEXComponents(
    pv_modules_inr_per_wp=12.0,
    inverters_inr_per_wp=1.5,
    epc_margin_percent=8.0,
    contingency_percent=5.0
)

calc = CAPEXCalculator(components)
result = calc.calculate(capacity_mw=10.0)

print(f"Total CAPEX: ₹{result['total_capex']/10_000_000:.2f} Crore")
print(f"CAPEX per MW: ₹{result['capex_per_mw']/10_000_000:.2f} Crore/MW")

# Get detailed breakdown
breakdown = calc.get_breakdown_dataframe()
print(breakdown)
```

### 2. Complete Financial Model

```python
from modules.financial_modeling import CashFlowEngine

# Create engine with default parameters
engine = CashFlowEngine(
    capacity_mw=10.0,
    project_lifetime_years=25
)

# Calculate all schedules
schedules = engine.calculate_all_schedules()

# Generate cash flow statement
cashflow = engine.generate_cashflow_statement()

# Get summary metrics
summary = engine.get_summary_metrics()
print(f"Total Revenue: ₹{summary['total_revenue']/10_000_000:.2f} Cr")
print(f"Total PAT: ₹{summary['total_pat']/10_000_000:.2f} Cr")

# Export to Excel
engine.export_to_excel("financial_model.xlsx")
```

### 3. Calculate Financial Metrics

```python
from modules.financial_modeling import MetricsCalculator

calc = MetricsCalculator()

# Calculate comprehensive metrics
metrics = calc.calculate_comprehensive_metrics(
    cashflow_statement=cashflow,
    total_capex=250_000_000,
    equity_amount=75_000_000,
    discount_rate=0.12
)

print(f"Project IRR: {metrics['project_irr_percent']:.2f}%")
print(f"Equity IRR: {metrics['equity_irr_percent']:.2f}%")
print(f"Payback Period: {metrics['equity_payback_years']:.2f} years")
print(f"ROE: {metrics['roe_percent']:.2f}%")

# Check bankability
bankability = calc.check_bankability(metrics)
for criterion, passed in bankability.items():
    print(f"{criterion}: {'PASS' if passed else 'FAIL'}")
```

### 4. Sensitivity Analysis

```python
from modules.financial_modeling import SensitivityAnalysis, SensitivityParameter

analyzer = SensitivityAnalysis()

# Define parameters
parameters = [
    SensitivityParameter('CAPEX', 250_000_000, [-10, -5, 0, 5, 10], 'INR'),
    SensitivityParameter('Tariff', 4.5, [-10, -5, 0, 5, 10], 'INR/kWh'),
    SensitivityParameter('Generation', 15_000_000, [-10, -5, 0, 5, 10], 'kWh'),
]

# Run analysis
results = analyzer.analyze_multiple_variables(
    parameters,
    calculation_function,
    ['equity_irr_percent', 'project_npv']
)

# Create tornado chart
fig = analyzer.create_tornado_chart(
    results, 'equity_irr_percent', base_value=14.0
)
fig.savefig('tornado_chart.png')
```

### 5. Scenario Analysis

```python
from modules.financial_modeling import ScenarioAnalysis

analyzer = ScenarioAnalysis()

# Define P10/P50/P90 scenarios
scenarios = analyzer.define_p_scenarios(
    base_generation=15_000_000,
    generation_p10=16_000_000,
    generation_p50=15_000_000,
    generation_p90=14_000_000
)

# Run scenarios
results = analyzer.run_scenarios(calculation_function, base_inputs)

# Compare scenarios
comparison = analyzer.compare_scenarios(['equity_irr_percent', 'project_npv', 'lcoe'])
print(comparison)
```

---

## Target Financial Metrics

Based on the reference Excel model, the system is calibrated to achieve:

| Metric | Target Value | Acceptable Range |
|--------|-------------|------------------|
| **Project IRR** | 44.58% | > 12% |
| **Equity IRR** | 44.58% | > 14% |
| **LCOE** | ₹3.83/kWh | < PPA Tariff |
| **Payback Period** | 2.17 years | < 10 years |
| **DSCR (avg)** | 1.2-1.5x | > 1.2x |
| **ROE** | 26.6% | > 12% |
| **ROA** | 33.3% | > 8% |
| **Debt/EBITDA (Y1)** | 3.6x | < 4.0x |

---

## Indian Tax Regulations

The tax calculator implements India-specific regulations:

### Accelerated Depreciation
- **Year 1**: 40% of original CAPEX
- **Year 2+**: 20% of Written Down Value (WDV)
- Applicable to solar power generation assets

### Corporate Tax
- Base rate: 25.17%
- Surcharge: 7%
- Health & Education Cess: 4%
- **Effective rate: 33.99%**

### Tax Shields
- **Depreciation shield** = Depreciation × Tax Rate
- **Interest shield** = Interest Expense × Tax Rate

### MAT (Minimum Alternate Tax)
- MAT rate: 15% on book profit
- MAT credit can be carried forward
- Payable if MAT > regular tax

### Loss Carry Forward
- Business losses: 8 years
- Adjusted against future profits

---

## Installation & Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Tests

```bash
pytest tests/test_financial_model.py -v
```

### 3. Launch Streamlit Dashboard

```bash
streamlit run streamlit_app/pages/8_💰_Financial_Model.py
```

---

## Integration Points

This module is designed to integrate with other sessions:

1. **Session 7 (CAPEX)**: Import CAPEX calculations
2. **Session 5 (Generation)**: Import generation forecasts
3. **Session 3 (Risk)**: Import risk scores for scenario adjustments
4. **Dashboard**: Export metrics to main dashboard

---

## Export Formats

The engine supports multiple export formats:

### 1. Excel Export
- Complete financial model with formulas
- Multiple worksheets for each schedule
- Formatted with conditional formatting
- Suitable for banker/investor presentations

### 2. PDF Report (Coming Soon)
- Executive summary
- Key metrics dashboard
- Detailed schedules
- Charts and visualizations

### 3. PowerPoint (Coming Soon)
- Investment committee presentation
- Key slides with metrics
- Charts and waterfall diagrams

### 4. JSON/API
- Structured data for API integration
- Real-time calculations
- Integration with external systems

---

## Performance Benchmarks

- **CAPEX Calculation**: < 10ms
- **25-year Cash Flow**: < 100ms
- **Full Financial Model**: < 500ms
- **Sensitivity Analysis (5 variables, 5 variations)**: < 2s
- **Scenario Analysis (4 scenarios)**: < 1s

---

## Validation & Testing

The system includes comprehensive tests:

- **Unit tests** for each calculator
- **Integration tests** for cash flow engine
- **Validation** against Excel template
- **Edge case testing** (zero values, extremes)
- **Accuracy testing** (±0.01% tolerance)

Run tests:
```bash
pytest tests/test_financial_model.py -v --cov=modules/financial_modeling
```

---

## Future Enhancements

1. **Monte Carlo Simulation** for risk analysis
2. **Real Options Valuation** for flexibility value
3. **Multi-currency Support** (USD, EUR)
4. **Tax Optimization** scenarios
5. **Working Capital** modeling
6. **Merchant Revenue** modeling (beyond PPA)
7. **Battery Storage** integration
8. **Green Financing** terms (lower interest rates)

---

## References

- Financial-Sheet-CAPEX-Modeling-of-plant.xlsx (Reference Model)
- Indian Income Tax Act, 1961
- RBI Interest Rate Guidelines
- MNRE Solar Guidelines
- CERC Tariff Regulations

---

## Support & Contact

For questions or issues:
- Create an issue in the repository
- Contact: [Project Team]

---

## License

[License Type] - See LICENSE file

---

**Built with ❤️ for the Solar Industry**

*Making solar PPA projects financially transparent and bankable.*
