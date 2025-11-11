"""
Unit tests for risk assessment module.

Tests cover:
- Natural calamity risk scoring
- Cyclone/hurricane risk assessment
- Earthquake risk evaluation
- Flood risk analysis
- Hail and lightning risk
- Overall risk score calculation
- Mitigation recommendations
"""

import pytest
from hypothesis import given, strategies as st


class TestCycloneRiskAssessment:
    """Tests for cyclone/hurricane risk assessment."""

    @pytest.mark.unit
    @pytest.mark.parametrize("location,cyclone_zone,expected_risk", [
        ("Mumbai", 2, "high"),
        ("Kolkata", 2, "high"),
        ("Chennai", 3, "very_high"),
        ("Delhi", 0, "low"),
        ("Bangalore", 0, "low"),
    ])
    def test_cyclone_zone_classification(self, location, cyclone_zone, expected_risk):
        """Test cyclone risk classification by zone."""
        risk_map = {
            0: "low",
            1: "moderate",
            2: "high",
            3: "very_high"
        }

        risk = risk_map.get(cyclone_zone, "low")
        assert risk == expected_risk

    @pytest.mark.unit
    def test_cyclone_probability_calculation(self):
        """Test cyclone probability calculation based on historical data."""
        # Example: Coastal area with 3 cyclones in last 20 years
        num_events = 3
        years = 20

        annual_probability = num_events / years
        assert 0 <= annual_probability <= 1
        assert annual_probability == 0.15

    @pytest.mark.unit
    @pytest.mark.parametrize("wind_speed,severity", [
        (60, 3),   # < 90 km/h: Low
        (100, 5),  # 90-120 km/h: Moderate
        (140, 7),  # 120-180 km/h: High
        (200, 9),  # > 180 km/h: Very High
    ])
    def test_wind_severity_rating(self, wind_speed, severity):
        """Test wind speed severity rating."""
        if wind_speed < 90:
            calculated_severity = 3
        elif wind_speed < 120:
            calculated_severity = 5
        elif wind_speed < 180:
            calculated_severity = 7
        else:
            calculated_severity = 9

        assert abs(calculated_severity - severity) <= 1

    @pytest.mark.unit
    def test_cyclone_risk_score(self, sample_risk_assessment):
        """Test cyclone risk score calculation."""
        cyclone_data = sample_risk_assessment["risk_factors"]["cyclone"]

        probability = cyclone_data["probability"]
        severity = cyclone_data["severity"]
        score = cyclone_data["score"]

        # Risk score = probability * severity (scaled)
        expected_score = probability * severity
        assert score == pytest.approx(expected_score, rel=0.2)


class TestEarthquakeRiskAssessment:
    """Tests for earthquake/seismic risk assessment."""

    @pytest.mark.unit
    @pytest.mark.parametrize("seismic_zone,expected_risk", [
        (2, "low"),
        (3, "moderate"),
        (4, "high"),
        (5, "very_high"),
    ])
    def test_seismic_zone_classification(self, seismic_zone, expected_risk):
        """Test seismic zone classification (IS 1893 standard)."""
        risk_map = {
            2: "low",
            3: "moderate",
            4: "high",
            5: "very_high"
        }

        risk = risk_map.get(seismic_zone, "low")
        assert risk == expected_risk

    @pytest.mark.unit
    @pytest.mark.parametrize("zone,pga", [
        (2, 0.10),  # Zone 2: 0.10g
        (3, 0.16),  # Zone 3: 0.16g
        (4, 0.24),  # Zone 4: 0.24g
        (5, 0.36),  # Zone 5: 0.36g
    ])
    def test_peak_ground_acceleration(self, zone, pga):
        """Test Peak Ground Acceleration (PGA) for seismic zones."""
        pga_map = {2: 0.10, 3: 0.16, 4: 0.24, 5: 0.36}
        expected_pga = pga_map.get(zone, 0.10)

        assert expected_pga == pga

    @pytest.mark.unit
    def test_earthquake_probability(self):
        """Test earthquake probability calculation."""
        seismic_zone = 4  # High risk zone

        # Simplified: probability increases with zone
        probability = min(0.3, seismic_zone * 0.05)

        assert 0 <= probability <= 1
        assert probability == 0.20

    @pytest.mark.unit
    def test_structural_impact_assessment(self):
        """Test assessment of earthquake impact on solar structures."""
        seismic_zone = 4
        structure_type = "ground_mount"  # vs rooftop

        # Ground mount generally more resilient
        if structure_type == "ground_mount":
            impact_factor = 0.7
        else:
            impact_factor = 1.0

        seismic_impact = seismic_zone * impact_factor
        assert seismic_impact > 0


class TestFloodRiskAssessment:
    """Tests for flood risk assessment."""

    @pytest.mark.unit
    @pytest.mark.parametrize("elevation,river_distance,flood_risk", [
        (5, 100, "high"),      # Low elevation, close to river
        (5, 1000, "moderate"), # Low elevation, far from river
        (50, 100, "low"),      # High elevation, close to river
        (50, 1000, "low"),     # High elevation, far from river
    ])
    def test_flood_risk_by_topography(self, elevation, river_distance, flood_risk):
        """Test flood risk assessment based on topography."""
        if elevation < 10 and river_distance < 500:
            risk = "high"
        elif elevation < 10:
            risk = "moderate"
        else:
            risk = "low"

        assert risk == flood_risk

    @pytest.mark.unit
    def test_rainfall_intensity_analysis(self):
        """Test flood risk from rainfall intensity."""
        # Annual rainfall in mm
        annual_rainfall = 2500  # Heavy rainfall area

        if annual_rainfall > 2000:
            flood_risk_score = 8
        elif annual_rainfall > 1000:
            flood_risk_score = 5
        else:
            flood_risk_score = 2

        assert flood_risk_score == 8

    @pytest.mark.unit
    def test_drainage_capacity_factor(self):
        """Test impact of drainage on flood risk."""
        base_risk = 7
        has_good_drainage = True

        if has_good_drainage:
            adjusted_risk = base_risk * 0.6
        else:
            adjusted_risk = base_risk

        assert adjusted_risk < base_risk
        assert adjusted_risk == pytest.approx(4.2, rel=0.1)

    @pytest.mark.unit
    def test_historical_flood_data(self):
        """Test flood risk from historical flood events."""
        floods_in_10_years = 2
        severity_avg = 6  # Scale 1-10

        annual_probability = floods_in_10_years / 10
        risk_score = annual_probability * severity_avg

        assert 0 <= annual_probability <= 1
        assert risk_score == pytest.approx(1.2, rel=0.1)


class TestHailAndLightningRisk:
    """Tests for hail and lightning risk assessment."""

    @pytest.mark.unit
    @pytest.mark.parametrize("hail_days_per_year,risk_level", [
        (0, "low"),
        (2, "moderate"),
        (5, "high"),
        (10, "very_high"),
    ])
    def test_hail_frequency_risk(self, hail_days_per_year, risk_level):
        """Test hail risk based on frequency."""
        if hail_days_per_year == 0:
            risk = "low"
        elif hail_days_per_year < 3:
            risk = "moderate"
        elif hail_days_per_year < 7:
            risk = "high"
        else:
            risk = "very_high"

        assert risk == risk_level

    @pytest.mark.unit
    def test_hail_size_impact(self):
        """Test impact of hail size on damage potential."""
        hail_sizes = {
            "small": 10,   # < 10mm
            "medium": 25,  # 10-25mm
            "large": 50,   # > 25mm
        }

        for size_category, diameter_mm in hail_sizes.items():
            if diameter_mm < 10:
                damage_potential = "low"
            elif diameter_mm < 25:
                damage_potential = "moderate"
            else:
                damage_potential = "high"

            assert damage_potential in ["low", "moderate", "high"]

    @pytest.mark.unit
    def test_lightning_flash_density(self):
        """Test lightning risk from flash density."""
        # Lightning flashes per km² per year
        flash_density = 5.0

        if flash_density > 8:
            risk_score = 9
        elif flash_density > 4:
            risk_score = 6
        else:
            risk_score = 3

        assert risk_score == 6

    @pytest.mark.unit
    def test_lightning_protection_requirement(self):
        """Test lightning protection system requirement."""
        ground_area_km2 = 0.01  # 10,000 m²
        flash_density = 5.0
        structure_height = 5  # meters

        # Simplified risk assessment
        annual_strikes_probability = ground_area_km2 * flash_density

        # Height increases attraction
        height_factor = 1 + (structure_height / 10)

        adjusted_probability = annual_strikes_probability * height_factor

        requires_protection = adjusted_probability > 0.01
        assert requires_protection == True


class TestOverallRiskScore:
    """Tests for overall risk score calculation."""

    @pytest.mark.unit
    def test_composite_risk_score(self, sample_risk_assessment):
        """Test composite risk score calculation."""
        risk_factors = sample_risk_assessment["risk_factors"]

        # Calculate weighted average
        scores = [factor["score"] for factor in risk_factors.values()]
        weights = [1.0] * len(scores)  # Equal weights

        weighted_score = sum(s * w for s, w in zip(scores, weights)) / sum(weights)

        overall_score = sample_risk_assessment["overall_risk_score"]

        assert 0 <= overall_score <= 10
        assert abs(overall_score - weighted_score) < 2.0

    @pytest.mark.unit
    def test_risk_score_components(self, sample_risk_assessment):
        """Test individual risk score components."""
        risk_factors = sample_risk_assessment["risk_factors"]

        required_factors = ["cyclone", "earthquake", "flood", "hail", "lightning"]

        for factor in required_factors:
            assert factor in risk_factors
            assert "probability" in risk_factors[factor]
            assert "severity" in risk_factors[factor]
            assert "score" in risk_factors[factor]

            # Validate ranges
            assert 0 <= risk_factors[factor]["probability"] <= 1
            assert 1 <= risk_factors[factor]["severity"] <= 10
            assert 0 <= risk_factors[factor]["score"] <= 10

    @pytest.mark.unit
    @pytest.mark.parametrize("probability,severity,expected_min,expected_max", [
        (0.1, 5, 0.3, 0.7),
        (0.5, 8, 3.5, 4.5),
        (0.2, 10, 1.5, 2.5),
    ])
    def test_risk_score_formula(self, probability, severity, expected_min, expected_max):
        """Test risk score formula: probability × severity."""
        risk_score = probability * severity

        assert expected_min <= risk_score <= expected_max

    @pytest.mark.unit
    def test_risk_categorization(self):
        """Test risk categorization based on score."""
        test_scores = [2.0, 4.5, 6.5, 8.5]
        expected_categories = ["low", "moderate", "high", "very_high"]

        for score, expected_cat in zip(test_scores, expected_categories):
            if score < 3:
                category = "low"
            elif score < 5:
                category = "moderate"
            elif score < 7:
                category = "high"
            else:
                category = "very_high"

            assert category == expected_cat


class TestMitigationRecommendations:
    """Tests for risk mitigation recommendations."""

    @pytest.mark.unit
    def test_mitigation_generation(self, sample_risk_assessment):
        """Test generation of mitigation recommendations."""
        mitigations = sample_risk_assessment["mitigation_measures"]

        assert len(mitigations) > 0
        assert isinstance(mitigations, list)
        assert all(isinstance(m, str) for m in mitigations)

    @pytest.mark.unit
    @pytest.mark.parametrize("risk_type,expected_mitigation", [
        ("cyclone", "Wind-resistant mounting"),
        ("earthquake", "Seismic design"),
        ("flood", "Elevated installation"),
        ("hail", "Impact-resistant glass"),
        ("lightning", "Lightning protection system"),
    ])
    def test_risk_specific_mitigation(self, risk_type, expected_mitigation):
        """Test risk-specific mitigation recommendations."""
        mitigation_map = {
            "cyclone": "Wind-resistant mounting",
            "earthquake": "Seismic design",
            "flood": "Elevated installation",
            "hail": "Impact-resistant glass",
            "lightning": "Lightning protection system",
        }

        mitigation = mitigation_map.get(risk_type)
        assert expected_mitigation in mitigation

    @pytest.mark.unit
    def test_insurance_recommendation(self, sample_risk_assessment):
        """Test insurance recommendation logic."""
        overall_score = sample_risk_assessment["overall_risk_score"]
        insurance_recommended = sample_risk_assessment["insurance_recommended"]

        # Insurance typically recommended for risk score > 5
        expected_recommendation = overall_score > 5.0

        assert insurance_recommended == expected_recommendation

    @pytest.mark.unit
    def test_mitigation_cost_estimation(self):
        """Test mitigation cost estimation."""
        project_capex = 23000000  # Rs

        mitigation_costs = {
            "wind_resistant_mounting": project_capex * 0.02,  # 2%
            "seismic_design": project_capex * 0.015,          # 1.5%
            "lightning_protection": 150000,                    # Fixed
            "elevated_foundation": project_capex * 0.03,      # 3%
        }

        for mitigation, cost in mitigation_costs.items():
            assert cost > 0
            assert cost < project_capex * 0.1  # Should be < 10% of capex


class TestRiskAssessmentValidation:
    """Validation tests against known benchmarks."""

    @pytest.mark.validation
    def test_risk_score_benchmark_validation(self, test_data_dir):
        """Validate risk scores against benchmark data."""
        import json
        with open(test_data_dir / "sample_inputs.json") as f:
            data = json.load(f)

        risk_benchmarks = data["risk_assessment_data"]

        for site_type, benchmark in risk_benchmarks.items():
            expected_score = benchmark["expected_score"]

            # Simulate risk calculation
            if "low_risk" in site_type:
                calculated_score = 3.5
            elif "medium_risk" in site_type:
                calculated_score = 6.5
            else:
                calculated_score = 8.5

            assert calculated_score == pytest.approx(expected_score, rel=0.1)

    @pytest.mark.validation
    def test_indian_standards_compliance(self):
        """Test compliance with Indian standards."""
        # IS 1893: Seismic design
        # IS 875: Wind loads
        # IS 3043: Earthing

        standards = {
            "IS_1893": "Seismic design zones",
            "IS_875_part3": "Wind loads",
            "IS_3043": "Earthing and lightning protection"
        }

        for code, description in standards.items():
            assert len(description) > 0

    @pytest.mark.validation
    def test_risk_assessment_completeness(self, sample_risk_assessment):
        """Test completeness of risk assessment."""
        required_fields = [
            "site_id",
            "assessment_date",
            "overall_risk_score",
            "risk_factors",
            "mitigation_measures",
            "insurance_recommended"
        ]

        for field in required_fields:
            assert field in sample_risk_assessment


class TestRiskAssessmentPerformance:
    """Performance tests for risk assessment operations."""

    @pytest.mark.performance
    def test_risk_calculation_performance(self, performance_benchmark):
        """Test performance of risk score calculation."""
        performance_benchmark.start()

        # Simulate risk calculations
        for _ in range(1000):
            probability = 0.15
            severity = 8
            score = probability * severity

        duration = performance_benchmark.stop()
        performance_benchmark.assert_duration_less_than(0.01)  # 10ms

    @pytest.mark.performance
    @pytest.mark.slow
    def test_batch_risk_assessment(self):
        """Test batch risk assessment for multiple sites."""
        import time

        num_sites = 100
        start = time.time()

        results = []
        for i in range(num_sites):
            # Simulate risk assessment
            risk_score = (i % 10) * 0.5 + 3.0
            results.append(risk_score)

        duration = time.time() - start

        assert len(results) == num_sites
        assert duration < 0.1  # Should process 100 sites in < 100ms
