"""
Risk assessment utilities for solar PPA projects
"""
import numpy as np
from typing import Dict, List, Optional
from utils.config import RISK_WEIGHTS


def assess_technical_risk(
    system_capacity_kw: float,
    panel_age_years: float,
    installer_experience_years: float,
    equipment_warranty_years: int,
    has_monitoring: bool
) -> Dict[str, any]:
    """
    Assess technical risks for the solar project

    Returns:
        Dictionary with technical risk assessment
    """
    risk_factors = []

    # System size risk (very large or very small systems have higher risk)
    if system_capacity_kw < 10:
        size_risk = 0.3
        risk_factors.append("Small system size may have higher per-kW costs")
    elif system_capacity_kw > 5000:
        size_risk = 0.4
        risk_factors.append("Large system complexity increases technical risk")
    else:
        size_risk = 0.1

    # Equipment age risk
    age_risk = min(0.5, panel_age_years * 0.05)
    if panel_age_years > 5:
        risk_factors.append(f"Panel technology is {panel_age_years} years old")

    # Installer experience risk
    if installer_experience_years < 2:
        installer_risk = 0.5
        risk_factors.append("Installer has limited experience")
    elif installer_experience_years < 5:
        installer_risk = 0.3
        risk_factors.append("Installer has moderate experience")
    else:
        installer_risk = 0.1

    # Warranty risk
    if equipment_warranty_years < 10:
        warranty_risk = 0.4
        risk_factors.append("Limited equipment warranty period")
    elif equipment_warranty_years < 20:
        warranty_risk = 0.2
    else:
        warranty_risk = 0.1

    # Monitoring risk
    monitoring_risk = 0.1 if has_monitoring else 0.3
    if not has_monitoring:
        risk_factors.append("No real-time monitoring system")

    # Calculate overall technical risk
    technical_risk_score = (
        size_risk * 0.2 +
        age_risk * 0.2 +
        installer_risk * 0.3 +
        warranty_risk * 0.2 +
        monitoring_risk * 0.1
    )

    risk_level = "Low" if technical_risk_score < 0.2 else "Moderate" if technical_risk_score < 0.4 else "High"

    return {
        'risk_score': technical_risk_score,
        'risk_level': risk_level,
        'risk_factors': risk_factors,
        'mitigation_recommendations': [
            "Implement comprehensive monitoring system" if not has_monitoring else "Continue monitoring best practices",
            "Ensure regular maintenance schedule",
            "Maintain equipment warranty documentation",
            "Conduct annual performance assessments"
        ]
    }


def assess_financial_risk(
    project_cost: float,
    ppa_rate: float,
    market_rate: float,
    contract_term: int,
    customer_credit_rating: str,
    financing_type: str,
    debt_equity_ratio: float
) -> Dict[str, any]:
    """
    Assess financial risks for the solar PPA

    Args:
        customer_credit_rating: 'Excellent', 'Good', 'Fair', 'Poor'
        financing_type: 'Cash', 'Loan', 'Lease', 'PPA'

    Returns:
        Dictionary with financial risk assessment
    """
    risk_factors = []

    # PPA rate competitiveness
    rate_ratio = ppa_rate / market_rate
    if rate_ratio > 1.1:
        rate_risk = 0.5
        risk_factors.append("PPA rate significantly above market rate")
    elif rate_ratio > 1.0:
        rate_risk = 0.3
        risk_factors.append("PPA rate above market rate")
    elif rate_ratio > 0.9:
        rate_risk = 0.1
    else:
        rate_risk = 0.05

    # Contract term risk
    if contract_term < 10:
        term_risk = 0.4
        risk_factors.append("Short contract term may not cover investment period")
    elif contract_term < 15:
        term_risk = 0.2
    else:
        term_risk = 0.1

    # Customer credit risk
    credit_risks = {
        'Excellent': 0.05,
        'Good': 0.15,
        'Fair': 0.35,
        'Poor': 0.6
    }
    credit_risk = credit_risks.get(customer_credit_rating, 0.35)
    if credit_risk > 0.3:
        risk_factors.append(f"Customer credit rating is {customer_credit_rating}")

    # Financing structure risk
    financing_risks = {
        'Cash': 0.05,
        'Loan': 0.2,
        'Lease': 0.25,
        'PPA': 0.15
    }
    financing_risk = financing_risks.get(financing_type, 0.2)

    # Leverage risk
    if debt_equity_ratio > 3.0:
        leverage_risk = 0.5
        risk_factors.append("High debt-to-equity ratio")
    elif debt_equity_ratio > 1.5:
        leverage_risk = 0.3
        risk_factors.append("Moderate debt-to-equity ratio")
    else:
        leverage_risk = 0.1

    # Calculate overall financial risk
    financial_risk_score = (
        rate_risk * 0.25 +
        term_risk * 0.15 +
        credit_risk * 0.35 +
        financing_risk * 0.15 +
        leverage_risk * 0.10
    )

    risk_level = "Low" if financial_risk_score < 0.2 else "Moderate" if financial_risk_score < 0.4 else "High"

    return {
        'risk_score': financial_risk_score,
        'risk_level': risk_level,
        'risk_factors': risk_factors,
        'mitigation_recommendations': [
            "Consider credit enhancement mechanisms" if credit_risk > 0.3 else "Maintain strong customer relationship",
            "Negotiate rate escalation clauses",
            "Diversify financing sources" if leverage_risk > 0.3 else "Maintain balanced capital structure",
            "Include performance guarantees in contract"
        ]
    }


def assess_regulatory_risk(
    state: str,
    has_net_metering: bool,
    policy_stability_score: float,
    interconnection_approved: bool,
    permits_obtained: bool
) -> Dict[str, any]:
    """
    Assess regulatory and policy risks

    Args:
        policy_stability_score: 0-1 score of policy stability (1 = very stable)

    Returns:
        Dictionary with regulatory risk assessment
    """
    risk_factors = []

    # Net metering risk
    if not has_net_metering:
        net_metering_risk = 0.5
        risk_factors.append("No net metering policy in place")
    else:
        net_metering_risk = 0.1

    # Policy stability risk
    policy_risk = 1.0 - policy_stability_score
    if policy_risk > 0.5:
        risk_factors.append("Uncertain regulatory environment")

    # Interconnection risk
    if not interconnection_approved:
        interconnection_risk = 0.6
        risk_factors.append("Interconnection not yet approved")
    else:
        interconnection_risk = 0.05

    # Permitting risk
    if not permits_obtained:
        permitting_risk = 0.4
        risk_factors.append("Required permits not yet obtained")
    else:
        permitting_risk = 0.05

    # Calculate overall regulatory risk
    regulatory_risk_score = (
        net_metering_risk * 0.3 +
        policy_risk * 0.3 +
        interconnection_risk * 0.25 +
        permitting_risk * 0.15
    )

    risk_level = "Low" if regulatory_risk_score < 0.2 else "Moderate" if regulatory_risk_score < 0.4 else "High"

    return {
        'risk_score': regulatory_risk_score,
        'risk_level': risk_level,
        'risk_factors': risk_factors,
        'mitigation_recommendations': [
            "Expedite interconnection approval process" if not interconnection_approved else "Maintain utility relationship",
            "Obtain all required permits" if not permits_obtained else "Keep permits current",
            "Monitor policy changes and engage with regulators",
            "Consider policy risk insurance" if policy_risk > 0.5 else "Stay informed on regulatory developments"
        ]
    }


def assess_environmental_risk(
    latitude: float,
    longitude: float,
    weather_risk_score: float,
    flood_zone: bool,
    seismic_zone: int
) -> Dict[str, any]:
    """
    Assess environmental and natural disaster risks

    Args:
        seismic_zone: 0-4 (0 = minimal, 4 = very high)

    Returns:
        Dictionary with environmental risk assessment
    """
    risk_factors = []

    # Weather risk (from weather module)
    weather_risk = min(1.0, weather_risk_score / 10)
    if weather_risk > 0.3:
        risk_factors.append("High extreme weather risk in location")

    # Flood risk
    if flood_zone:
        flood_risk = 0.4
        risk_factors.append("Located in flood zone")
    else:
        flood_risk = 0.05

    # Seismic risk
    seismic_risk_values = {
        0: 0.05,
        1: 0.1,
        2: 0.2,
        3: 0.35,
        4: 0.5
    }
    seismic_risk = seismic_risk_values.get(seismic_zone, 0.1)
    if seismic_zone >= 3:
        risk_factors.append(f"High seismic activity zone (level {seismic_zone})")

    # Calculate overall environmental risk
    environmental_risk_score = (
        weather_risk * 0.5 +
        flood_risk * 0.3 +
        seismic_risk * 0.2
    )

    risk_level = "Low" if environmental_risk_score < 0.2 else "Moderate" if environmental_risk_score < 0.4 else "High"

    return {
        'risk_score': environmental_risk_score,
        'risk_level': risk_level,
        'risk_factors': risk_factors,
        'mitigation_recommendations': [
            "Ensure adequate insurance coverage",
            "Design for local weather conditions" if weather_risk > 0.3 else "Follow standard design practices",
            "Implement elevated mounting" if flood_zone else "Ensure proper drainage",
            "Use seismic-rated mounting systems" if seismic_zone >= 3 else "Follow standard mounting practices"
        ]
    }


def assess_operational_risk(
    distance_to_site_miles: float,
    local_labor_available: bool,
    spare_parts_inventory: bool,
    maintenance_plan_defined: bool,
    insurance_coverage_percent: float
) -> Dict[str, any]:
    """
    Assess operational and maintenance risks

    Returns:
        Dictionary with operational risk assessment
    """
    risk_factors = []

    # Site accessibility risk
    if distance_to_site_miles > 100:
        accessibility_risk = 0.4
        risk_factors.append("Site is remote, limiting access for maintenance")
    elif distance_to_site_miles > 50:
        accessibility_risk = 0.2
    else:
        accessibility_risk = 0.1

    # Labor availability risk
    labor_risk = 0.1 if local_labor_available else 0.4
    if not local_labor_available:
        risk_factors.append("Limited local labor availability")

    # Parts availability risk
    parts_risk = 0.1 if spare_parts_inventory else 0.3
    if not spare_parts_inventory:
        risk_factors.append("No spare parts inventory maintained")

    # Maintenance planning risk
    maintenance_risk = 0.1 if maintenance_plan_defined else 0.4
    if not maintenance_plan_defined:
        risk_factors.append("No formal maintenance plan defined")

    # Insurance coverage risk
    if insurance_coverage_percent < 80:
        insurance_risk = 0.5
        risk_factors.append(f"Limited insurance coverage ({insurance_coverage_percent}%)")
    elif insurance_coverage_percent < 100:
        insurance_risk = 0.2
    else:
        insurance_risk = 0.05

    # Calculate overall operational risk
    operational_risk_score = (
        accessibility_risk * 0.2 +
        labor_risk * 0.25 +
        parts_risk * 0.15 +
        maintenance_risk * 0.25 +
        insurance_risk * 0.15
    )

    risk_level = "Low" if operational_risk_score < 0.2 else "Moderate" if operational_risk_score < 0.4 else "High"

    return {
        'risk_score': operational_risk_score,
        'risk_level': risk_level,
        'risk_factors': risk_factors,
        'mitigation_recommendations': [
            "Establish local service partnerships" if not local_labor_available else "Maintain service relationships",
            "Create spare parts inventory" if not spare_parts_inventory else "Review and update spare parts",
            "Develop comprehensive maintenance plan" if not maintenance_plan_defined else "Execute maintenance plan",
            "Increase insurance coverage" if insurance_coverage_percent < 100 else "Review insurance annually"
        ]
    }


def calculate_overall_project_risk(
    technical_risk: Dict,
    financial_risk: Dict,
    regulatory_risk: Dict,
    environmental_risk: Dict,
    operational_risk: Dict
) -> Dict[str, any]:
    """
    Calculate overall project risk score and rating

    Returns:
        Dictionary with comprehensive risk assessment
    """
    # Calculate weighted overall risk
    overall_risk_score = (
        technical_risk['risk_score'] * RISK_WEIGHTS['technical'] +
        financial_risk['risk_score'] * RISK_WEIGHTS['financial'] +
        regulatory_risk['risk_score'] * RISK_WEIGHTS['regulatory'] +
        environmental_risk['risk_score'] * RISK_WEIGHTS['environmental'] +
        operational_risk['risk_score'] * RISK_WEIGHTS['operational']
    )

    # Determine overall risk level
    if overall_risk_score < 0.2:
        overall_risk_level = "Low"
        risk_rating = "A"
        recommendation = "Project has low risk profile and is highly recommended"
    elif overall_risk_score < 0.35:
        overall_risk_level = "Moderate-Low"
        risk_rating = "B"
        recommendation = "Project has acceptable risk profile with minor mitigation needed"
    elif overall_risk_score < 0.5:
        overall_risk_level = "Moderate"
        risk_rating = "C"
        recommendation = "Project has moderate risk; implement recommended mitigations"
    elif overall_risk_score < 0.65:
        overall_risk_level = "Moderate-High"
        risk_rating = "D"
        recommendation = "Project has elevated risk; significant mitigation required"
    else:
        overall_risk_level = "High"
        risk_rating = "F"
        recommendation = "Project has high risk; reconsider or restructure significantly"

    # Collect all risk factors
    all_risk_factors = []
    all_recommendations = []

    for risk_cat, risk_data in [
        ('Technical', technical_risk),
        ('Financial', financial_risk),
        ('Regulatory', regulatory_risk),
        ('Environmental', environmental_risk),
        ('Operational', operational_risk)
    ]:
        if risk_data['risk_factors']:
            all_risk_factors.extend([f"{risk_cat}: {f}" for f in risk_data['risk_factors']])
        all_recommendations.extend(risk_data['mitigation_recommendations'])

    return {
        'overall_risk_score': overall_risk_score,
        'overall_risk_level': overall_risk_level,
        'risk_rating': risk_rating,
        'recommendation': recommendation,
        'risk_breakdown': {
            'technical': technical_risk['risk_score'],
            'financial': financial_risk['risk_score'],
            'regulatory': regulatory_risk['risk_score'],
            'environmental': environmental_risk['risk_score'],
            'operational': operational_risk['risk_score']
        },
        'all_risk_factors': all_risk_factors,
        'all_recommendations': list(set(all_recommendations))  # Remove duplicates
    }


def monte_carlo_risk_simulation(
    base_annual_production: float,
    base_annual_revenue: float,
    num_simulations: int = 1000,
    production_std_dev: float = 0.08,
    price_std_dev: float = 0.05
) -> Dict[str, any]:
    """
    Run Monte Carlo simulation for risk analysis

    Args:
        base_annual_production: Expected annual production (kWh)
        base_annual_revenue: Expected annual revenue ($)
        num_simulations: Number of simulation runs
        production_std_dev: Standard deviation for production variation
        price_std_dev: Standard deviation for price variation

    Returns:
        Dictionary with simulation results
    """
    production_results = []
    revenue_results = []

    for _ in range(num_simulations):
        # Simulate production variation
        production = np.random.normal(base_annual_production, base_annual_production * production_std_dev)
        production = max(0, production)  # Can't be negative

        # Simulate price variation
        price_factor = np.random.normal(1.0, price_std_dev)
        price_factor = max(0.5, min(1.5, price_factor))  # Clamp to reasonable range

        revenue = production * (base_annual_revenue / base_annual_production) * price_factor

        production_results.append(production)
        revenue_results.append(revenue)

    production_results = np.array(production_results)
    revenue_results = np.array(revenue_results)

    return {
        'production': {
            'mean': np.mean(production_results),
            'median': np.median(production_results),
            'std_dev': np.std(production_results),
            'p10': np.percentile(production_results, 10),
            'p50': np.percentile(production_results, 50),
            'p90': np.percentile(production_results, 90),
            'min': np.min(production_results),
            'max': np.max(production_results)
        },
        'revenue': {
            'mean': np.mean(revenue_results),
            'median': np.median(revenue_results),
            'std_dev': np.std(revenue_results),
            'p10': np.percentile(revenue_results, 10),
            'p50': np.percentile(revenue_results, 50),
            'p90': np.percentile(revenue_results, 90),
            'min': np.min(revenue_results),
            'max': np.max(revenue_results)
        }
    }


def assess_module_quality_risk(
    has_nh3_testing: bool = False,
    nh3_test_passed: Optional[bool] = None,
    power_degradation_percent: Optional[float] = None,
    visual_defects_detected: bool = False,
    module_certification_level: str = 'Standard',
    manufacturer_tier: int = 2,
    module_age_years: float = 0
) -> Dict[str, any]:
    """
    Assess module quality risk based on NH3 testing and certifications
    Integrates with AMMON-001 NH3 exposure testing system (IEC 62716)

    Args:
        has_nh3_testing: Whether NH3 corrosion testing has been performed
        nh3_test_passed: Result of NH3 test (True/False/None if not tested)
        power_degradation_percent: Power degradation from NH3 testing
        visual_defects_detected: Whether critical visual defects were found
        module_certification_level: 'Premium', 'Standard', 'Economy'
        manufacturer_tier: 1 (Tier 1), 2, or 3
        module_age_years: Age of module technology

    Returns:
        Dictionary with module quality risk assessment
    """
    risk_factors = []

    # NH3 testing risk (most significant for ammonia-prone environments)
    if not has_nh3_testing:
        nh3_risk = 0.5
        risk_factors.append("No NH3 corrosion testing performed (IEC 62716)")
    elif nh3_test_passed is False:
        nh3_risk = 0.8
        risk_factors.append("Failed NH3 corrosion testing - high degradation risk")
    elif nh3_test_passed is True:
        nh3_risk = 0.05
        # Passed test - low risk
    else:
        nh3_risk = 0.3
        risk_factors.append("NH3 testing incomplete")

    # Power degradation risk (from NH3 testing results)
    if power_degradation_percent is not None:
        if power_degradation_percent > 5.0:
            degradation_risk = 0.7
            risk_factors.append(f"High power degradation detected: {power_degradation_percent:.1f}%")
        elif power_degradation_percent > 3.0:
            degradation_risk = 0.4
            risk_factors.append(f"Moderate power degradation: {power_degradation_percent:.1f}%")
        elif power_degradation_percent > 1.0:
            degradation_risk = 0.2
        else:
            degradation_risk = 0.05
    else:
        degradation_risk = 0.3
        risk_factors.append("No degradation data available")

    # Visual defects risk
    if visual_defects_detected:
        visual_risk = 0.6
        risk_factors.append("Critical visual defects detected (corrosion, delamination, etc.)")
    else:
        visual_risk = 0.1

    # Certification level risk
    cert_risks = {
        'Premium': 0.05,
        'Standard': 0.15,
        'Economy': 0.35
    }
    cert_risk = cert_risks.get(module_certification_level, 0.2)
    if module_certification_level == 'Economy':
        risk_factors.append("Economy-grade module certification")

    # Manufacturer tier risk
    if manufacturer_tier == 1:
        mfr_risk = 0.05
    elif manufacturer_tier == 2:
        mfr_risk = 0.2
    else:
        mfr_risk = 0.4
        risk_factors.append("Tier 3 manufacturer - higher quality variability")

    # Module technology age risk
    age_risk = min(0.4, module_age_years * 0.04)
    if module_age_years > 8:
        risk_factors.append(f"Older module technology ({module_age_years} years)")

    # Calculate overall module quality risk
    module_quality_risk_score = (
        nh3_risk * 0.30 +           # NH3 testing is critical for corrosion resistance
        degradation_risk * 0.25 +   # Degradation performance
        visual_risk * 0.15 +        # Visual defects
        cert_risk * 0.15 +          # Certification level
        mfr_risk * 0.10 +           # Manufacturer quality
        age_risk * 0.05             # Technology age
    )

    risk_level = "Low" if module_quality_risk_score < 0.25 else \
                 "Moderate" if module_quality_risk_score < 0.50 else "High"

    mitigation_recommendations = []

    if not has_nh3_testing or nh3_test_passed is None:
        mitigation_recommendations.append(
            "Conduct IEC 62716 NH3 corrosion testing via AMMON-001 protocol"
        )

    if nh3_test_passed is False or (power_degradation_percent and power_degradation_percent > 3.0):
        mitigation_recommendations.append(
            "Consider alternative module selection with proven NH3 resistance"
        )
        mitigation_recommendations.append(
            "Implement enhanced monitoring for early degradation detection"
        )

    if visual_defects_detected:
        mitigation_recommendations.append(
            "Conduct thorough pre-installation inspection"
        )
        mitigation_recommendations.append(
            "Negotiate enhanced warranty terms with supplier"
        )

    if manufacturer_tier > 1:
        mitigation_recommendations.append(
            "Request additional quality certifications and test reports"
        )

    mitigation_recommendations.append(
        "Implement regular visual inspections during O&M phase"
    )

    return {
        'risk_score': module_quality_risk_score,
        'risk_level': risk_level,
        'risk_factors': risk_factors,
        'mitigation_recommendations': mitigation_recommendations,
        'nh3_testing_status': 'passed' if nh3_test_passed is True else
                             'failed' if nh3_test_passed is False else
                             'not_tested' if not has_nh3_testing else 'pending'
    }
