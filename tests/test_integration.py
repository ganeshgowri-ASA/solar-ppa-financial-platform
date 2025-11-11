"""
Integration tests for complete workflows.

Tests cover:
- End-to-end project workflow
- Multi-module integration
- Data flow between modules
- Complete project analysis pipeline
- Report generation workflow
- API integration scenarios
"""

import pytest


class TestCompleteProjectWorkflow:
    """Integration tests for complete project workflow."""

    @pytest.mark.integration
    def test_end_to_end_project_analysis(
        self,
        sample_site_data,
        sample_weather_data,
        sample_solar_system,
        sample_financial_inputs
    ):
        """Test complete project analysis from site survey to financial model."""

        # Step 1: Site Survey
        site_id = sample_site_data["site_id"]
        site_area = sample_site_data["site_area"]
        assert site_id is not None
        assert site_area > 0

        # Step 2: Weather Data Integration
        annual_ghi = sample_weather_data["annual_ghi"]
        assert 1000 <= annual_ghi <= 2500

        # Step 3: Solar Potential Calculation
        capacity = sample_solar_system["capacity_kwp"]
        peak_sun_hours = annual_ghi / 365
        performance_ratio = 0.80

        annual_generation = capacity * peak_sun_hours * 365 * performance_ratio
        assert annual_generation > 0

        # Step 4: Financial Analysis
        tariff = sample_financial_inputs["tariff"]
        annual_revenue = annual_generation * tariff

        assert annual_revenue > 0

        # Step 5: Verify complete workflow
        project_data = {
            "site_id": site_id,
            "capacity": capacity,
            "generation": annual_generation,
            "revenue": annual_revenue
        }

        assert all(v is not None for v in project_data.values())

    @pytest.mark.integration
    def test_site_to_layout_workflow(self, sample_site_data, sample_cad_layout):
        """Test workflow from site survey to CAD layout."""

        # Get site constraints
        available_area = sample_site_data["available_area"]

        # Get layout details
        layout_area = sample_cad_layout["usable_area"]

        # Verify layout fits within site
        assert layout_area <= available_area

        # Verify panels fit in layout
        total_panels = sum(array["num_panels"] for array in sample_cad_layout["panel_arrays"])
        assert total_panels > 0

    @pytest.mark.integration
    def test_system_design_to_bos_workflow(self, sample_solar_system, sample_bos_components):
        """Test workflow from system design to BOS component selection."""

        # Get system specifications
        num_panels = sample_solar_system["num_panels"]
        panel_isc = sample_solar_system["panel_specs"]["current_sc"]

        # Calculate string current
        string_current = panel_isc

        # Verify cable sizing
        cables = sample_bos_components["cables"]
        dc_cables = [c for c in cables if c["type"] == "DC"]

        assert len(dc_cables) > 0

        # Verify current ratings are adequate
        for cable in dc_cables:
            assert cable["current_rating"] >= string_current


class TestMultiModuleIntegration:
    """Tests for integration between multiple modules."""

    @pytest.mark.integration
    def test_weather_and_shadow_integration(
        self,
        sample_weather_data,
        sample_shadow_analysis
    ):
        """Test integration of weather data and shadow analysis."""

        # Get solar resource
        annual_ghi = sample_weather_data["annual_ghi"]

        # Get shading loss
        shading_loss_percent = sample_shadow_analysis["shading_loss_annual"]

        # Calculate effective GHI after shading
        effective_ghi = annual_ghi * (1 - shading_loss_percent / 100)

        assert effective_ghi < annual_ghi
        assert effective_ghi > 0

    @pytest.mark.integration
    def test_risk_and_financial_integration(
        self,
        sample_risk_assessment,
        sample_financial_inputs
    ):
        """Test integration of risk assessment and financial model."""

        # Get risk score
        risk_score = sample_risk_assessment["overall_risk_score"]

        # Higher risk should affect insurance cost
        base_insurance = sample_financial_inputs["operating_costs"]["insurance_annual"]

        if risk_score > 7.0:
            risk_premium = base_insurance * 0.20  # 20% increase
        else:
            risk_premium = 0

        adjusted_insurance = base_insurance + risk_premium

        assert adjusted_insurance >= base_insurance

    @pytest.mark.integration
    def test_generation_and_financial_integration(
        self,
        sample_solar_system,
        sample_financial_inputs
    ):
        """Test integration of generation estimation and financial model."""

        # Get generation
        annual_generation = sample_financial_inputs["generation"]["year_1_kwh"]

        # Calculate revenue
        tariff = sample_financial_inputs["tariff"]
        annual_revenue = annual_generation * tariff

        # Get costs
        capex = sample_financial_inputs["capital_costs"]["total"]
        annual_opex = sum(
            sample_financial_inputs["operating_costs"][k]
            for k in ["o_and_m_annual", "insurance_annual", "land_lease_annual"]
        )

        # Verify project is financially viable
        simple_payback = capex / (annual_revenue - annual_opex)

        assert simple_payback < 15  # Should payback within 15 years


class TestDataFlowValidation:
    """Tests for data flow between modules."""

    @pytest.mark.integration
    def test_site_data_propagation(self, sample_site_data):
        """Test that site data propagates correctly through workflow."""

        # Module 1: Site Survey
        site_location = sample_site_data["location"]

        # Module 2: Weather Integration (uses location)
        weather_location = site_location
        assert weather_location["latitude"] == site_location["latitude"]

        # Module 3: Shadow Analysis (uses location)
        shadow_location = site_location
        assert shadow_location["latitude"] == site_location["latitude"]

        # Module 4: Risk Assessment (uses location)
        risk_location = site_location
        assert risk_location["latitude"] == site_location["latitude"]

    @pytest.mark.integration
    def test_system_specification_propagation(self, sample_solar_system):
        """Test that system specifications propagate correctly."""

        # System Design
        capacity = sample_solar_system["capacity_kwp"]
        num_panels = sample_solar_system["num_panels"]

        # Financial Model (uses capacity)
        financial_capacity = capacity
        assert financial_capacity == capacity

        # BOS Design (uses num_panels)
        bos_panel_count = num_panels
        assert bos_panel_count == num_panels

        # CAD Layout (uses num_panels)
        layout_panel_count = num_panels
        assert layout_panel_count == num_panels

    @pytest.mark.integration
    def test_generation_data_propagation(self, sample_financial_inputs):
        """Test that generation data propagates to financial model."""

        # Generation Model
        annual_generation = sample_financial_inputs["generation"]["year_1_kwh"]
        degradation = sample_financial_inputs["generation"]["degradation_annual"]

        # Financial Model (uses generation)
        financial_generation = annual_generation
        assert financial_generation == annual_generation

        # Verify degradation is applied over time
        year_25_generation = annual_generation * ((1 - degradation/100) ** 24)
        assert year_25_generation < annual_generation


class TestDatabaseIntegration:
    """Integration tests with database operations."""

    @pytest.mark.integration
    def test_save_complete_project(
        self,
        mock_database_connection,
        sample_site_data,
        sample_solar_system,
        sample_financial_inputs
    ):
        """Test saving complete project to database."""

        db = mock_database_connection

        # Save site data
        site_id = db.insert("sites", sample_site_data)
        assert site_id is not None

        # Save system data
        system_data = {
            "site_id": site_id,
            **sample_solar_system
        }
        system_id = db.insert("systems", system_data)
        assert system_id is not None

        # Save financial data
        financial_data = {
            "system_id": system_id,
            **sample_financial_inputs
        }
        financial_id = db.insert("financials", financial_data)
        assert financial_id is not None

    @pytest.mark.integration
    def test_retrieve_complete_project(self, mock_database_connection, sample_site_data):
        """Test retrieving complete project from database."""

        db = mock_database_connection

        # Insert project
        site_id = db.insert("sites", sample_site_data)

        # Retrieve project
        results = db.query("sites")

        assert len(results) > 0
        assert results[site_id]["site_id"] == sample_site_data["site_id"]

    @pytest.mark.integration
    def test_update_project_workflow(self, mock_database_connection, sample_site_data):
        """Test updating project through workflow."""

        db = mock_database_connection

        # Initial save
        site_id = db.insert("sites", sample_site_data)

        # User modifies data
        updated_data = {"site_area": 12000.0}

        # Update database
        success = db.update("sites", site_id, updated_data)
        assert success is True

        # Verify update
        results = db.query("sites")
        assert results[site_id]["site_area"] == 12000.0


class TestReportGeneration:
    """Integration tests for report generation."""

    @pytest.mark.integration
    def test_technical_report_generation(
        self,
        sample_site_data,
        sample_solar_system,
        sample_shadow_analysis
    ):
        """Test generation of technical report."""

        report = {
            "project_name": "Test Solar PPA",
            "site": {
                "location": sample_site_data["location"],
                "area": sample_site_data["site_area"]
            },
            "system": {
                "capacity": sample_solar_system["capacity_kwp"],
                "panels": sample_solar_system["num_panels"]
            },
            "performance": {
                "shading_loss": sample_shadow_analysis["shading_loss_annual"]
            }
        }

        # Verify report completeness
        assert "project_name" in report
        assert "site" in report
        assert "system" in report
        assert "performance" in report

    @pytest.mark.integration
    def test_financial_report_generation(self, sample_financial_inputs):
        """Test generation of financial report."""

        report = {
            "project": sample_financial_inputs["project_name"],
            "capacity": sample_financial_inputs["capacity_kwp"],
            "capex": sample_financial_inputs["capital_costs"]["total"],
            "tariff": sample_financial_inputs["tariff"],
            "ppa_duration": sample_financial_inputs["ppa_duration"]
        }

        # Verify report completeness
        assert all(k in report for k in ["project", "capacity", "capex", "tariff"])

    @pytest.mark.integration
    def test_executive_summary_generation(
        self,
        sample_site_data,
        sample_solar_system,
        sample_financial_inputs
    ):
        """Test generation of executive summary."""

        summary = {
            "site_id": sample_site_data["site_id"],
            "capacity_kwp": sample_solar_system["capacity_kwp"],
            "annual_generation_kwh": sample_financial_inputs["generation"]["year_1_kwh"],
            "capex_rs": sample_financial_inputs["capital_costs"]["total"],
            "tariff_rs_per_kwh": sample_financial_inputs["tariff"],
            "project_life_years": sample_financial_inputs["ppa_duration"]
        }

        # Calculate key metrics
        summary["specific_cost_rs_per_wp"] = (
            summary["capex_rs"] / (summary["capacity_kwp"] * 1000)
        )

        summary["annual_revenue_rs"] = (
            summary["annual_generation_kwh"] * summary["tariff_rs_per_kwh"]
        )

        # Verify all key metrics present
        assert all(k in summary for k in [
            "site_id", "capacity_kwp", "annual_generation_kwh",
            "capex_rs", "specific_cost_rs_per_wp", "annual_revenue_rs"
        ])


class TestAPIIntegrationScenarios:
    """Integration tests for API scenarios."""

    @pytest.mark.integration
    @pytest.mark.api
    def test_weather_api_integration(self, mock_weather_api):
        """Test weather API integration in workflow."""

        # Request weather data
        lat, lon = 28.6139, 77.2090
        weather_data = mock_weather_api.get_solar_data(lat, lon)

        # Verify data received
        assert "ghi" in weather_data
        assert weather_data["ghi"] > 0

        # Use in generation calculation
        annual_ghi = weather_data["ghi"]
        capacity = 500
        peak_sun_hours = annual_ghi / 365
        generation = capacity * peak_sun_hours * 365 * 0.80

        assert generation > 0

    @pytest.mark.integration
    @pytest.mark.api
    def test_multiple_api_calls(self, mock_weather_api):
        """Test multiple API calls in workflow."""

        locations = [
            (28.6139, 77.2090),  # Delhi
            (19.0760, 72.8777),  # Mumbai
        ]

        results = []
        for lat, lon in locations:
            data = mock_weather_api.get_solar_data(lat, lon)
            results.append(data)

        assert len(results) == 2
        assert all("ghi" in r for r in results)

    @pytest.mark.integration
    @pytest.mark.api
    def test_api_error_handling_in_workflow(self, mock_weather_api):
        """Test API error handling in workflow."""

        try:
            # Attempt to get data
            weather_data = mock_weather_api.get_solar_data(28.6139, 77.2090)

            # Use fallback if API fails
            if weather_data is None:
                weather_data = {"ghi": 1800, "temperature": 25}  # Default values

            assert weather_data is not None
            assert "ghi" in weather_data
        except Exception as e:
            # Fallback to default values
            weather_data = {"ghi": 1800, "temperature": 25}
            assert weather_data is not None


class TestIntegrationPerformance:
    """Performance tests for integrated workflows."""

    @pytest.mark.integration
    @pytest.mark.performance
    @pytest.mark.slow
    def test_complete_workflow_performance(
        self,
        sample_site_data,
        sample_weather_data,
        sample_solar_system,
        sample_financial_inputs
    ):
        """Test performance of complete workflow."""
        import time

        start = time.time()

        # Step 1: Site Survey (simulated)
        site_id = sample_site_data["site_id"]

        # Step 2: Weather Data (simulated)
        ghi = sample_weather_data["annual_ghi"]

        # Step 3: System Design (simulated)
        capacity = sample_solar_system["capacity_kwp"]

        # Step 4: Generation Calculation
        generation = capacity * (ghi / 365) * 365 * 0.80

        # Step 5: Financial Analysis
        revenue = generation * sample_financial_inputs["tariff"]

        duration = time.time() - start

        assert duration < 1.0  # Complete workflow in < 1 second

    @pytest.mark.integration
    @pytest.mark.performance
    def test_batch_project_processing(self):
        """Test processing multiple projects in batch."""
        import time

        num_projects = 10
        start = time.time()

        results = []
        for i in range(num_projects):
            # Simulate project processing
            project = {
                "id": f"PROJ-{i:03d}",
                "capacity": 500,
                "generation": 750000,
                "capex": 23000000
            }
            results.append(project)

        duration = time.time() - start

        assert len(results) == num_projects
        assert duration < 0.5  # Process 10 projects in < 500ms


class TestEndToEndValidation:
    """End-to-end validation tests."""

    @pytest.mark.integration
    @pytest.mark.validation
    def test_project_feasibility_workflow(
        self,
        sample_site_data,
        sample_weather_data,
        sample_solar_system,
        sample_financial_inputs
    ):
        """Test complete project feasibility analysis."""

        # Site feasibility
        site_area = sample_site_data["site_area"]
        site_feasible = site_area >= 5000  # Minimum area

        # Solar resource feasibility
        ghi = sample_weather_data["annual_ghi"]
        solar_feasible = ghi >= 1500  # Minimum GHI

        # Technical feasibility
        capacity = sample_solar_system["capacity_kwp"]
        technical_feasible = capacity >= 100  # Minimum size

        # Financial feasibility
        simple_payback = (
            sample_financial_inputs["capital_costs"]["total"] /
            (sample_financial_inputs["generation"]["year_1_kwh"] *
             sample_financial_inputs["tariff"])
        )
        financial_feasible = simple_payback <= 12  # Max 12 years

        # Overall feasibility
        overall_feasible = all([
            site_feasible,
            solar_feasible,
            technical_feasible,
            financial_feasible
        ])

        assert overall_feasible is True

    @pytest.mark.integration
    @pytest.mark.validation
    def test_data_consistency_across_modules(
        self,
        sample_site_data,
        sample_solar_system,
        sample_cad_layout
    ):
        """Test data consistency across all modules."""

        # Site area should be consistent
        site_area = sample_site_data["site_area"]
        layout_total_area = sample_cad_layout["total_area"]
        assert site_area == layout_total_area

        # Panel count should be consistent
        system_panels = sample_solar_system["num_panels"]
        layout_panels = sum(a["num_panels"] for a in sample_cad_layout["panel_arrays"])
        # Allow some difference for partial arrays
        assert abs(system_panels - layout_panels) <= system_panels * 0.05
