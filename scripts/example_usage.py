"""
Example usage of the Solar PPA Financial Platform database and backend services.

This script demonstrates:
- Database initialization
- User creation and authentication
- Project creation and management
- Adding related data (site survey, components, etc.)
- Exporting project data
"""

import json
from datetime import datetime

from core import auth, crud, schemas
from core.database import init_db, get_db_session


def main():
    """Run example usage demonstration."""

    print("=" * 80)
    print("Solar PPA Financial Platform - Example Usage")
    print("=" * 80)
    print()

    # ============================================================================
    # 1. Initialize Database
    # ============================================================================

    print("1. Initializing database...")
    init_db(database_url="sqlite:///example_solar_ppa.db", echo=False, create_tables=True)
    print("   ✓ Database initialized")
    print()

    # ============================================================================
    # 2. Create User
    # ============================================================================

    print("2. Creating user...")
    with get_db_session() as db:
        # Create user
        user_data = schemas.UserCreate(
            email="developer@solarppa.com",
            username="developer",
            full_name="Solar Developer",
            password="securepassword123",
        )

        # Check if user exists
        existing_user = crud.get_user_by_email(db, user_data.email)
        if existing_user:
            user = existing_user
            print(f"   ✓ User already exists: {user.email}")
        else:
            hashed_password = auth.hash_password(user_data.password)
            user = crud.create_user(db, user_data, hashed_password)
            print(f"   ✓ User created: {user.email}")

    print()

    # ============================================================================
    # 3. Create Project
    # ============================================================================

    print("3. Creating solar PV project...")
    with get_db_session() as db:
        project_data = schemas.ProjectCreate(
            name="Sunrise Solar Farm",
            description="1 MW ground-mounted solar PV project",
            location="Phoenix, Arizona",
            latitude=33.4484,
            longitude=-112.0740,
            client_name="Green Energy Corp",
            project_type="Ground-mounted",
            capacity_kw=1000.0,
            estimated_cost=1500000.0,
            metadata={
                "land_area_acres": 5.0,
                "grid_connection": "Available",
                "permits": "In progress",
            },
        )

        project = crud.create_project(db, project_data, user.id)
        print(f"   ✓ Project created: {project.name} (ID: {project.id})")

    print()

    # ============================================================================
    # 4. Add Site Survey
    # ============================================================================

    print("4. Adding site survey data...")
    with get_db_session() as db:
        survey_data = schemas.SiteSurveyCreate(
            project_id=project.id,
            area_sqm=20234.0,  # ~5 acres
            area_acres=5.0,
            terrain_type="flat",
            soil_type="sandy",
            slope_degrees=2.0,
            orientation=180.0,  # South-facing
            grid_connection_distance_m=500.0,
            road_access=True,
            survey_date=datetime.utcnow(),
            surveyor_name="Jane Smith",
            survey_method="GPS and drone mapping",
            notes="Ideal conditions for solar installation",
        )

        survey = crud.create_site_survey(db, survey_data)
        print(f"   ✓ Site survey added: {survey.area_acres} acres")

    print()

    # ============================================================================
    # 5. Add Shadow Analysis
    # ============================================================================

    print("5. Adding shadow analysis...")
    with get_db_session() as db:
        analysis_data = schemas.ShadowAnalysisCreate(
            project_id=project.id,
            analysis_date=datetime.utcnow(),
            total_shading_loss_percent=8.5,
            morning_shading_loss_percent=12.0,
            afternoon_shading_loss_percent=5.0,
            seasonal_variation={
                "winter": 15.0,
                "spring": 8.0,
                "summer": 4.0,
                "fall": 10.0,
            },
            simulation_tool="PVsyst",
            analysis_method="3D modeling",
            confidence_level=0.95,
        )

        analysis = crud.create_shadow_analysis(db, analysis_data)
        print(f"   ✓ Shadow analysis added: {analysis.total_shading_loss_percent}% total loss")

    print()

    # ============================================================================
    # 6. Add Risk Assessment
    # ============================================================================

    print("6. Adding risk assessment...")
    with get_db_session() as db:
        risk_data = schemas.RiskAssessmentCreate(
            project_id=project.id,
            assessment_date=datetime.utcnow(),
            overall_risk_score=25.0,
            flood_risk_score=10.0,
            earthquake_risk_score=15.0,
            cyclone_risk_score=5.0,
            lightning_risk_score=30.0,
            hail_risk_score=45.0,
            fire_risk_score=20.0,
            recommended_measures=[
                {"measure": "Lightning protection system", "cost": 50000},
                {"measure": "Hail-resistant modules", "cost": 100000},
            ],
            estimated_insurance_cost=25000.0,
        )

        risk = crud.create_risk_assessment(db, risk_data)
        print(f"   ✓ Risk assessment added: {risk.overall_risk_score} overall score")

    print()

    # ============================================================================
    # 7. Add Weather Data
    # ============================================================================

    print("7. Adding weather data...")
    with get_db_session() as db:
        weather_data = schemas.WeatherDataCreate(
            project_id=project.id,
            data_source="NREL",
            data_type="typical_year",
            avg_temperature_c=22.5,
            avg_irradiance_kwh_m2_day=6.2,
            annual_ghi_kwh_m2=2263.0,
            annual_dni_kwh_m2=2800.0,
            annual_dhi_kwh_m2=650.0,
            data_quality_score=95.0,
        )

        weather = crud.create_weather_data(db, weather_data)
        print(f"   ✓ Weather data added: {weather.annual_ghi_kwh_m2} kWh/m²/year GHI")

    print()

    # ============================================================================
    # 8. Add Solar Potential
    # ============================================================================

    print("8. Calculating solar potential...")
    with get_db_session() as db:
        potential_data = schemas.SolarPotentialCreate(
            project_id=project.id,
            calculation_date=datetime.utcnow(),
            system_capacity_kw=1000.0,
            system_capacity_kwp=1100.0,
            annual_generation_kwh=1800000.0,
            annual_generation_kwh_kwp=1636.0,
            capacity_factor_percent=20.5,
            performance_ratio_percent=82.0,
            shading_loss_percent=8.5,
            soiling_loss_percent=3.0,
            temperature_loss_percent=8.0,
            inverter_loss_percent=2.5,
            total_losses_percent=18.0,
            degradation_rate_percent_year=0.5,
            p50_generation_kwh=1800000.0,
            p90_generation_kwh=1650000.0,
        )

        potential = crud.create_solar_potential(db, potential_data)
        print(f"   ✓ Solar potential calculated: {potential.annual_generation_kwh:,.0f} kWh/year")

    print()

    # ============================================================================
    # 9. Add Components
    # ============================================================================

    print("9. Adding BOS components...")
    with get_db_session() as db:
        # Solar modules
        module_data = schemas.ComponentCreate(
            project_id=project.id,
            component_type="module",
            manufacturer="Trina Solar",
            model="TSM-550W",
            quantity=1818,
            unit_price=150.0,
            total_price=272700.0,
            module_power_wp=550.0,
            module_efficiency_percent=21.5,
            module_technology="Monocrystalline PERC",
            warranty_years=25,
        )
        module = crud.create_component(db, module_data)
        print(f"   ✓ Modules: {module.quantity}x {module.model}")

        # Inverters
        inverter_data = schemas.ComponentCreate(
            project_id=project.id,
            component_type="inverter",
            manufacturer="SMA",
            model="STP 100-US",
            quantity=10,
            unit_price=8000.0,
            total_price=80000.0,
            inverter_power_kw=100.0,
            inverter_efficiency_percent=98.5,
            inverter_type="String inverter",
            warranty_years=10,
        )
        inverter = crud.create_component(db, inverter_data)
        print(f"   ✓ Inverters: {inverter.quantity}x {inverter.model}")

    print()

    # ============================================================================
    # 10. Add Financial Model
    # ============================================================================

    print("10. Creating financial model...")
    with get_db_session() as db:
        financial_data = schemas.FinancialModelCreate(
            project_id=project.id,
            model_date=datetime.utcnow(),
            module_cost=272700.0,
            inverter_cost=80000.0,
            structure_cost=150000.0,
            electrical_bos_cost=100000.0,
            installation_cost=200000.0,
            land_cost=50000.0,
            development_cost=147300.0,
            total_capex=1000000.0,
            capex_per_watt=1.0,
            annual_om_cost=15000.0,
            annual_insurance_cost=8000.0,
            annual_land_lease=5000.0,
            total_annual_opex=28000.0,
            ppa_tariff=0.08,
            escalation_rate_percent=2.0,
            ppa_duration_years=25,
            project_irr_percent=12.5,
            equity_irr_percent=15.2,
            npv=450000.0,
            payback_period_years=8.5,
            lcoe=0.065,
            equity_percent=30.0,
            debt_percent=70.0,
            debt_interest_rate_percent=5.5,
            debt_tenure_years=15,
        )

        financial = crud.create_financial_model(db, financial_data)
        print(f"   ✓ Financial model created:")
        print(f"     - Total CAPEX: ${financial.total_capex:,.0f}")
        print(f"     - Project IRR: {financial.project_irr_percent}%")
        print(f"     - LCOE: ${financial.lcoe}/kWh")
        print(f"     - Payback: {financial.payback_period_years} years")

    print()

    # ============================================================================
    # 11. Export Project
    # ============================================================================

    print("11. Exporting project data...")
    with get_db_session() as db:
        export_data = crud.export_project(db, project.id)

        # Save to JSON file
        output_file = "project_export.json"
        with open(output_file, "w") as f:
            json.dump(export_data, f, indent=2, default=str)

        print(f"   ✓ Project exported to {output_file}")
        print(f"     - Project: {export_data['project']['name']}")
        print(f"     - Components: {len(export_data['components'])}")
        print(f"     - Shadow analyses: {len(export_data['shadow_analyses'])}")

    print()

    # ============================================================================
    # 12. Authentication Example
    # ============================================================================

    print("12. Testing authentication...")
    with get_db_session() as db:
        # Authenticate user
        authenticated = auth.authenticate_user(db, "developer", "securepassword123")

        if authenticated:
            print(f"   ✓ Authentication successful: {authenticated.email}")

            # Create access token
            token = auth.create_user_token(authenticated)
            print(f"   ✓ Access token generated (length: {len(token)} chars)")

            # Decode token
            token_data = auth.decode_access_token(token)
            print(f"   ✓ Token decoded: user_id={token_data.user_id}")
        else:
            print("   ✗ Authentication failed")

    print()

    print("=" * 80)
    print("Example completed successfully!")
    print("=" * 80)


if __name__ == "__main__":
    main()
