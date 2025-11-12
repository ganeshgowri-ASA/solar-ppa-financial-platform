"""Financial modeling service for solar PPA projects."""

from typing import Dict, List, Optional
import numpy as np
import numpy_financial as npf

from backend.models.financial import FinancialModel
from backend.models.project import Project
from backend.config.settings import get_settings

settings = get_settings()


class FinancialModelingService:
    """Service for comprehensive financial modeling of solar PPA projects."""

    def __init__(self):
        """Initialize financial modeling service."""
        self.settings = settings

    def create_financial_model(
        self,
        project: Project,
        energy_production: Dict,
        financial_params: Dict
    ) -> FinancialModel:
        """
        Create comprehensive financial model.

        Args:
            project: Project instance
            energy_production: Energy production data
            financial_params: Financial parameters

        Returns:
            FinancialModel instance
        """
        # Extract parameters
        system_capacity_kw = project.system_capacity or 100
        year1_production = energy_production.get("year1_kwh", 150000)

        # Capital costs
        capex = self.calculate_capex(
            system_capacity_kw=system_capacity_kw,
            cost_params=financial_params.get("capex", {})
        )

        # Operating costs
        opex = self.calculate_opex(
            system_capacity_kw=system_capacity_kw,
            opex_params=financial_params.get("opex", {})
        )

        # Revenue calculations
        ppa_rate = financial_params.get("ppa_rate", self.settings.default_electricity_tariff)
        ppa_escalation = financial_params.get("ppa_escalation_rate", 0.02)
        project_life = financial_params.get("project_life", self.settings.default_ppa_duration_years)
        degradation_rate = financial_params.get("degradation_rate", self.settings.default_degradation_rate)

        revenue = self.calculate_revenue(
            year1_production=year1_production,
            ppa_rate=ppa_rate,
            ppa_escalation=ppa_escalation,
            degradation_rate=degradation_rate,
            project_life=project_life
        )

        # Financial metrics
        discount_rate = financial_params.get("discount_rate", self.settings.default_discount_rate)
        debt_percentage = financial_params.get("debt_percentage", 70) / 100
        interest_rate = financial_params.get("interest_rate", 0.08)
        loan_term = financial_params.get("loan_term", 15)

        metrics = self.calculate_financial_metrics(
            capex=capex,
            revenue=revenue,
            opex=opex,
            discount_rate=discount_rate,
            debt_percentage=debt_percentage,
            interest_rate=interest_rate,
            loan_term=loan_term,
            project_life=project_life
        )

        # LCOE calculation
        lcoe = self.calculate_lcoe(
            capex=capex,
            opex=opex,
            energy_production=revenue["annual_production"],
            discount_rate=discount_rate,
            project_life=project_life
        )

        # Create financial model
        financial_model = FinancialModel(
            project_id=project.id,
            model_name=financial_params.get("model_name", f"{project.name} Financial Model"),
            model_date=financial_params.get("model_date"),

            # CAPEX
            total_capex=capex["total_capex"],
            capex_per_watt=capex["capex_per_watt"],
            capex_per_kwp=capex["capex_per_kwp"],
            module_cost=capex.get("module_cost", 0),
            inverter_cost=capex.get("inverter_cost", 0),
            mounting_structure_cost=capex.get("mounting_cost", 0),
            electrical_bos_cost=capex.get("electrical_bos", 0),
            civil_works_cost=capex.get("civil_works", 0),

            # OPEX
            om_cost_annual=opex["om_cost_annual"],
            om_cost_per_kwp=opex["om_cost_per_kwp"],
            om_escalation_rate=opex.get("escalation_rate", 0.03),
            insurance_cost_annual=opex.get("insurance_annual", 0),

            # Revenue
            year1_production_kwh=year1_production,
            ppa_rate_year1=ppa_rate,
            ppa_escalation_rate=ppa_escalation,
            project_life_years=project_life,
            degradation_rate=degradation_rate,
            capacity_factor=energy_production.get("capacity_factor", 18),
            performance_ratio=self.settings.performance_ratio,
            energy_revenue_annual=revenue["annual_revenue"],

            # Financial Metrics
            discount_rate=discount_rate,
            npv=metrics["npv"],
            irr=metrics["irr"],
            equity_irr=metrics["equity_irr"],
            simple_payback_years=metrics["simple_payback"],
            discounted_payback_years=metrics["discounted_payback"],
            roi=metrics["roi"],
            lcoe=lcoe["lcoe_nominal"],
            lcoe_real=lcoe["lcoe_real"],

            # Financing
            debt_amount=metrics["debt_amount"],
            debt_percentage=debt_percentage * 100,
            interest_rate=interest_rate,
            loan_term_years=loan_term,
            equity_amount=metrics["equity_amount"],
            equity_percentage=(1 - debt_percentage) * 100,

            # Cash Flows
            cash_flow_annual=metrics["cash_flow_annual"],
            cumulative_cash_flow=metrics["cumulative_cash_flow"],

            # Assumptions
            assumptions=self.compile_assumptions(financial_params),
        )

        return financial_model

    def calculate_capex(
        self,
        system_capacity_kw: float,
        cost_params: Dict
    ) -> Dict:
        """Calculate capital expenditure."""
        # Default costs (USD per kWp)
        module_cost_per_kwp = cost_params.get("module_cost_per_kwp", 300)
        inverter_cost_per_kwp = cost_params.get("inverter_cost_per_kwp", 100)
        mounting_cost_per_kwp = cost_params.get("mounting_cost_per_kwp", 150)
        electrical_bos_per_kwp = cost_params.get("electrical_bos_per_kwp", 120)
        civil_works_per_kwp = cost_params.get("civil_works_per_kwp", 80)
        labor_per_kwp = cost_params.get("labor_per_kwp", 100)
        grid_connection_per_kwp = cost_params.get("grid_connection_per_kwp", 50)
        development_per_kwp = cost_params.get("development_per_kwp", 50)
        contingency_percentage = cost_params.get("contingency_percentage", 5)

        # Calculate component costs
        module_cost = module_cost_per_kwp * system_capacity_kw
        inverter_cost = inverter_cost_per_kwp * system_capacity_kw
        mounting_cost = mounting_cost_per_kwp * system_capacity_kw
        electrical_bos = electrical_bos_per_kwp * system_capacity_kw
        civil_works = civil_works_per_kwp * system_capacity_kw
        labor_cost = labor_per_kwp * system_capacity_kw
        grid_connection = grid_connection_per_kwp * system_capacity_kw
        development = development_per_kwp * system_capacity_kw

        subtotal = (module_cost + inverter_cost + mounting_cost + electrical_bos +
                   civil_works + labor_cost + grid_connection + development)

        contingency = subtotal * (contingency_percentage / 100)
        total_capex = subtotal + contingency

        capex_per_kwp = total_capex / system_capacity_kw
        capex_per_watt = capex_per_kwp / 1000

        return {
            "module_cost": module_cost,
            "inverter_cost": inverter_cost,
            "mounting_cost": mounting_cost,
            "electrical_bos": electrical_bos,
            "civil_works": civil_works,
            "labor_cost": labor_cost,
            "grid_connection": grid_connection,
            "development": development,
            "contingency": contingency,
            "total_capex": total_capex,
            "capex_per_kwp": capex_per_kwp,
            "capex_per_watt": capex_per_watt,
        }

    def calculate_opex(
        self,
        system_capacity_kw: float,
        opex_params: Dict
    ) -> Dict:
        """Calculate operating expenditure."""
        # Default O&M costs
        om_cost_per_kwp = opex_params.get("om_cost_per_kwp", 15)  # USD per kWp per year
        insurance_percentage = opex_params.get("insurance_percentage", 0.5)  # % of CAPEX
        property_tax_percentage = opex_params.get("property_tax_percentage", 0)
        escalation_rate = opex_params.get("escalation_rate", 0.03)

        om_cost_annual = om_cost_per_kwp * system_capacity_kw

        return {
            "om_cost_annual": om_cost_annual,
            "om_cost_per_kwp": om_cost_per_kwp,
            "insurance_annual": 0,  # Would be calculated from CAPEX
            "escalation_rate": escalation_rate
        }

    def calculate_revenue(
        self,
        year1_production: float,
        ppa_rate: float,
        ppa_escalation: float,
        degradation_rate: float,
        project_life: int
    ) -> Dict:
        """Calculate revenue streams."""
        annual_revenue = {}
        annual_production = {}

        for year in range(1, project_life + 1):
            # Apply degradation to production
            degradation_factor = (1 - degradation_rate) ** (year - 1)
            year_production = year1_production * degradation_factor

            # Apply escalation to PPA rate
            escalation_factor = (1 + ppa_escalation) ** (year - 1)
            year_ppa_rate = ppa_rate * escalation_factor

            # Calculate revenue
            year_revenue = year_production * year_ppa_rate

            annual_production[f"year_{year}"] = year_production
            annual_revenue[f"year_{year}"] = year_revenue

        return {
            "annual_revenue": annual_revenue,
            "annual_production": annual_production,
            "year1_revenue": annual_revenue["year_1"],
        }

    def calculate_financial_metrics(
        self,
        capex: Dict,
        revenue: Dict,
        opex: Dict,
        discount_rate: float,
        debt_percentage: float,
        interest_rate: float,
        loan_term: int,
        project_life: int
    ) -> Dict:
        """Calculate comprehensive financial metrics."""
        total_capex = capex["total_capex"]
        debt_amount = total_capex * debt_percentage
        equity_amount = total_capex * (1 - debt_percentage)
        om_annual = opex["om_cost_annual"]
        om_escalation = opex["escalation_rate"]

        # Calculate annual debt service
        if debt_amount > 0:
            annual_debt_service = -npf.pmt(interest_rate, loan_term, debt_amount)
        else:
            annual_debt_service = 0

        # Calculate cash flows
        cash_flows = [-equity_amount]  # Year 0: equity investment
        project_cash_flows = [-total_capex]  # Year 0: total CAPEX

        for year in range(1, project_life + 1):
            # Revenue
            year_revenue = revenue["annual_revenue"].get(f"year_{year}", 0)

            # O&M costs (escalating)
            year_om = om_annual * ((1 + om_escalation) ** (year - 1))

            # Operating cash flow (before debt service)
            operating_cf = year_revenue - year_om

            # Project cash flow (for project IRR)
            project_cash_flows.append(operating_cf)

            # Equity cash flow (after debt service)
            if year <= loan_term:
                equity_cf = operating_cf - annual_debt_service
            else:
                equity_cf = operating_cf

            cash_flows.append(equity_cf)

        # Calculate NPV
        npv = npf.npv(discount_rate, cash_flows)

        # Calculate IRRs
        try:
            equity_irr = npf.irr(cash_flows) * 100
        except:
            equity_irr = 0

        try:
            project_irr = npf.irr(project_cash_flows) * 100
        except:
            project_irr = 0

        # Calculate payback periods
        simple_payback = self._calculate_simple_payback(cash_flows)
        discounted_payback = self._calculate_discounted_payback(cash_flows, discount_rate)

        # Calculate ROI
        total_revenue = sum(revenue["annual_revenue"].values())
        total_costs = total_capex + (om_annual * project_life)
        roi = ((total_revenue - total_costs) / total_capex) * 100

        # Generate cumulative cash flow
        cumulative_cf = {}
        cumulative = -equity_amount
        for i, cf in enumerate(cash_flows[1:], 1):
            cumulative += cf
            cumulative_cf[f"year_{i}"] = cumulative

        return {
            "npv": npv,
            "irr": project_irr,
            "equity_irr": equity_irr,
            "simple_payback": simple_payback,
            "discounted_payback": discounted_payback,
            "roi": roi,
            "debt_amount": debt_amount,
            "equity_amount": equity_amount,
            "annual_debt_service": annual_debt_service,
            "cash_flow_annual": {f"year_{i}": cf for i, cf in enumerate(cash_flows)},
            "cumulative_cash_flow": cumulative_cf,
        }

    def calculate_lcoe(
        self,
        capex: Dict,
        opex: Dict,
        energy_production: Dict,
        discount_rate: float,
        project_life: int
    ) -> Dict:
        """Calculate Levelized Cost of Energy (LCOE)."""
        total_capex = capex["total_capex"]
        om_annual = opex["om_cost_annual"]
        om_escalation = opex["escalation_rate"]

        # Calculate present value of costs
        pv_costs = total_capex
        for year in range(1, project_life + 1):
            year_om = om_annual * ((1 + om_escalation) ** (year - 1))
            pv_costs += year_om / ((1 + discount_rate) ** year)

        # Calculate present value of energy
        pv_energy = 0
        for year in range(1, project_life + 1):
            year_energy = energy_production.get(f"year_{year}", 0)
            pv_energy += year_energy / ((1 + discount_rate) ** year)

        # LCOE = PV(Costs) / PV(Energy)
        lcoe_nominal = pv_costs / pv_energy if pv_energy > 0 else 0

        # Real LCOE (excluding inflation)
        inflation = 0.02  # Assume 2% inflation
        real_discount_rate = (1 + discount_rate) / (1 + inflation) - 1
        lcoe_real = lcoe_nominal * (1 - inflation)

        return {
            "lcoe_nominal": lcoe_nominal,
            "lcoe_real": lcoe_real,
            "pv_costs": pv_costs,
            "pv_energy": pv_energy,
        }

    def _calculate_simple_payback(self, cash_flows: List[float]) -> float:
        """Calculate simple payback period."""
        cumulative = 0
        for year, cf in enumerate(cash_flows):
            cumulative += cf
            if cumulative >= 0:
                return year

        return len(cash_flows)  # Never pays back

    def _calculate_discounted_payback(
        self,
        cash_flows: List[float],
        discount_rate: float
    ) -> float:
        """Calculate discounted payback period."""
        cumulative_pv = 0
        for year, cf in enumerate(cash_flows):
            pv_cf = cf / ((1 + discount_rate) ** year)
            cumulative_pv += pv_cf
            if cumulative_pv >= 0:
                return year

        return len(cash_flows)

    def compile_assumptions(self, financial_params: Dict) -> Dict:
        """Compile all financial assumptions."""
        return {
            "capex_assumptions": financial_params.get("capex", {}),
            "opex_assumptions": financial_params.get("opex", {}),
            "revenue_assumptions": {
                "ppa_rate": financial_params.get("ppa_rate"),
                "ppa_escalation": financial_params.get("ppa_escalation_rate"),
                "degradation_rate": financial_params.get("degradation_rate"),
            },
            "financing_assumptions": {
                "discount_rate": financial_params.get("discount_rate"),
                "debt_percentage": financial_params.get("debt_percentage"),
                "interest_rate": financial_params.get("interest_rate"),
                "loan_term": financial_params.get("loan_term"),
            }
        }
