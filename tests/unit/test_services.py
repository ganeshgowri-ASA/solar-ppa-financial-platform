"""Unit tests for service modules."""

import pytest
from unittest.mock import Mock, patch
from backend.models.project import Project, ProjectType, ProjectStatus
from backend.services.site_survey_service import SiteSurveyService
from backend.services.shadow_service import ShadowAnalysisService
from backend.services.weather_service import WeatherService
from backend.services.risk_service import RiskAssessmentService
from backend.services.solar_analysis_service import SolarAnalysisService
from backend.services.financial_service import FinancialModelingService


@pytest.fixture
def sample_project():
    """Create a sample project for testing."""
    return Project(
        id=1,
        name="Test Solar Project",
        project_type=ProjectType.GROUND_MOUNT,
        status=ProjectStatus.PLANNING,
        latitude=28.6139,
        longitude=77.2090,
        city="New Delhi",
        state="Delhi",
        country="India",
        system_capacity=100.0,
        site_area=2000.0
    )


class TestSiteSurveyService:
    """Test site survey service."""

    def test_create_site_survey(self, sample_project):
        """Test site survey creation."""
        service = SiteSurveyService()
        survey_data = {
            "surveyor_name": "John Doe",
            "survey_type": "preliminary",
            "site_length": 50.0,
            "site_width": 40.0,
            "terrain_type": "flat"
        }

        survey = service.create_site_survey(sample_project, survey_data)

        assert survey is not None
        assert survey.surveyor_name == "John Doe"
        assert survey.terrain_type == "flat"

    def test_calculate_usable_area(self):
        """Test usable area calculation."""
        service = SiteSurveyService()

        terrain_analysis = {"terrain_type": "flat", "slope_percentage": 0}
        shading_sources = {"total_shaded_area": 100}

        usable = service.calculate_usable_area(1000, terrain_analysis, shading_sources)

        assert usable > 0
        assert usable < 1000  # Should be less due to safety margin


class TestShadowAnalysisService:
    """Test shadow analysis service."""

    def test_perform_shadow_analysis(self, sample_project):
        """Test shadow analysis."""
        service = ShadowAnalysisService()
        params = {
            "panel_tilt": 25,
            "panel_azimuth": 180,
            "obstructions": []
        }

        analysis = service.perform_shadow_analysis(sample_project, params)

        assert analysis is not None
        assert analysis.panel_tilt == 25
        assert analysis.panel_azimuth == 180

    def test_calculate_annual_shading(self):
        """Test annual shading calculation."""
        service = ShadowAnalysisService()

        result = service.calculate_annual_shading(
            latitude=28.6,
            longitude=77.2,
            panel_tilt=25,
            panel_azimuth=180,
            obstructions=[]
        )

        assert "total_shading_loss" in result
        assert result["total_shading_loss"] >= 0


class TestWeatherService:
    """Test weather service."""

    def test_fetch_weather_data(self, sample_project):
        """Test weather data fetching."""
        service = WeatherService()

        weather_data = service.fetch_weather_data(sample_project, "simulated")

        assert weather_data is not None
        assert weather_data.ghi_annual > 0
        assert weather_data.data_source == "simulated"

    def test_generate_simulated_data(self):
        """Test simulated data generation."""
        service = WeatherService()

        data = service._generate_simulated_data(28.6, 77.2)

        assert "ghi_annual" in data
        assert data["ghi_annual"] > 0
        assert "peak_sun_hours" in data


class TestRiskAssessmentService:
    """Test risk assessment service."""

    def test_perform_risk_assessment(self, sample_project):
        """Test risk assessment."""
        service = RiskAssessmentService()
        assessment_data = {
            "distance_from_coast": 1000,
            "seismic_zone": "Zone 2",
            "flood_zone": "X"
        }

        assessment = service.perform_risk_assessment(sample_project, assessment_data)

        assert assessment is not None
        assert assessment.overall_risk_level is not None
        assert assessment.overall_risk_score >= 0

    def test_assess_cyclone_risk(self):
        """Test cyclone risk assessment."""
        service = RiskAssessmentService()

        risk = service.assess_cyclone_risk(28.6, 77.2, {"distance_from_coast": 1000})

        assert "risk_level" in risk
        assert "risk_score" in risk


class TestSolarAnalysisService:
    """Test solar analysis service."""

    def test_calculate_annual_energy_production(self):
        """Test annual energy production calculation."""
        service = SolarAnalysisService()

        production = service.calculate_annual_energy_production(
            system_capacity_kw=100,
            ghi_annual=1800,
            peak_sun_hours=5.0,
            performance_ratio=0.85,
            panel_efficiency=0.20
        )

        assert "year1_kwh" in production
        assert production["year1_kwh"] > 0

    def test_calculate_environmental_impact(self):
        """Test environmental impact calculation."""
        service = SolarAnalysisService()

        impact = service.calculate_environmental_impact(150000)

        assert "annual_co2_avoided_kg" in impact
        assert impact["annual_co2_avoided_kg"] > 0
        assert "trees_planted_equivalent" in impact


class TestFinancialModelingService:
    """Test financial modeling service."""

    def test_calculate_capex(self):
        """Test CAPEX calculation."""
        service = FinancialModelingService()

        capex = service.calculate_capex(
            system_capacity_kw=100,
            cost_params={}
        )

        assert "total_capex" in capex
        assert capex["total_capex"] > 0
        assert "capex_per_kwp" in capex

    def test_calculate_lcoe(self):
        """Test LCOE calculation."""
        service = FinancialModelingService()

        capex = {"total_capex": 100000}
        opex = {"om_cost_annual": 1500, "escalation_rate": 0.03}
        energy_production = {f"year_{i}": 150000 * (0.995 ** (i-1)) for i in range(1, 26)}

        lcoe = service.calculate_lcoe(capex, opex, energy_production, 0.08, 25)

        assert "lcoe_nominal" in lcoe
        assert lcoe["lcoe_nominal"] > 0


@pytest.mark.integration
class TestIntegration:
    """Integration tests."""

    def test_complete_project_workflow(self, sample_project):
        """Test complete project analysis workflow."""
        # Weather service
        weather_service = WeatherService()
        weather_data = weather_service.fetch_weather_data(sample_project, "simulated")
        assert weather_data is not None

        # Solar analysis
        solar_service = SolarAnalysisService()
        solar_analysis = solar_service.calculate_solar_potential(
            sample_project,
            weather_data
        )
        assert "annual_production" in solar_analysis

        # Financial model
        financial_service = FinancialModelingService()
        financial_model = financial_service.create_financial_model(
            sample_project,
            solar_analysis,
            {"ppa_rate": 0.08}
        )
        assert financial_model.npv is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
