"""
Test Suite for Risk Assessment Modules

Comprehensive tests for:
- Risk Score Engine
- Individual risk assessors (Earthquake, Flood, Cyclone, Lightning)
- GIS Analysis
- Mitigation Recommender
"""

import unittest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.risk_assessment import (
    RiskScoreEngine,
    RiskCategory,
    EarthquakeRiskAssessor,
    FloodRiskAssessor,
    CycloneRiskAssessor,
    LightningRiskAssessor,
    GISAnalyzer,
    MitigationRecommender
)


class TestRiskScoreEngine(unittest.TestCase):
    """Test cases for Risk Score Engine"""

    def setUp(self):
        """Set up test fixtures"""
        self.engine = RiskScoreEngine()

    def test_default_weights(self):
        """Test default weight configuration"""
        total_weight = sum(self.engine.weights.values())
        self.assertAlmostEqual(total_weight, 1.0, places=5)

    def test_custom_weights(self):
        """Test custom weight configuration"""
        custom_weights = {"earthquake": 0.3, "flood": 0.7}
        engine = RiskScoreEngine(custom_weights)

        # Should normalize to 1.0
        total_weight = sum(engine.weights.values())
        self.assertAlmostEqual(total_weight, 1.0, places=5)

    def test_risk_categorization(self):
        """Test risk category assignment"""
        self.assertEqual(
            self.engine.categorize_risk(1.0),
            RiskCategory.VERY_LOW
        )
        self.assertEqual(
            self.engine.categorize_risk(3.0),
            RiskCategory.LOW
        )
        self.assertEqual(
            self.engine.categorize_risk(5.0),
            RiskCategory.MODERATE
        )
        self.assertEqual(
            self.engine.categorize_risk(7.0),
            RiskCategory.HIGH
        )
        self.assertEqual(
            self.engine.categorize_risk(9.0),
            RiskCategory.VERY_HIGH
        )

    def test_composite_assessment(self):
        """Test complete risk assessment"""
        risk_scores = {
            "earthquake": 5.0,
            "flood": 3.0,
            "cyclone": 7.0,
            "lightning": 4.0
        }

        assessment = self.engine.assess_risk(
            latitude=28.6139,
            longitude=77.2090,
            risk_scores=risk_scores
        )

        self.assertIsNotNone(assessment)
        self.assertGreaterEqual(assessment.composite_score, 0.0)
        self.assertLessEqual(assessment.composite_score, 10.0)
        self.assertIsInstance(assessment.category, RiskCategory)

    def test_insurance_multiplier(self):
        """Test insurance cost multiplier calculation"""
        multiplier_vl = self.engine.get_insurance_multiplier(RiskCategory.VERY_LOW)
        multiplier_vh = self.engine.get_insurance_multiplier(RiskCategory.VERY_HIGH)

        self.assertLess(multiplier_vl, multiplier_vh)
        self.assertEqual(multiplier_vl, 1.0)
        self.assertEqual(multiplier_vh, 3.0)


class TestEarthquakeRiskAssessor(unittest.TestCase):
    """Test cases for Earthquake Risk Assessor"""

    def setUp(self):
        """Set up test fixtures"""
        self.assessor = EarthquakeRiskAssessor()

    def test_seismic_zone_detection(self):
        """Test seismic zone identification"""
        # Delhi - Zone IV
        zone_delhi = self.assessor.get_seismic_zone(28.6139, 77.2090)
        self.assertIsNotNone(zone_delhi)

        # Kashmir - Zone V
        zone_kashmir = self.assessor.get_seismic_zone(34.0, 75.0)
        self.assertIsNotNone(zone_kashmir)

    def test_pga_estimation(self):
        """Test Peak Ground Acceleration estimation"""
        from modules.risk_assessment.earthquake_risk import SeismicZone

        pga_low = self.assessor.estimate_pga(SeismicZone.ZONE_II)
        pga_high = self.assessor.estimate_pga(SeismicZone.ZONE_V)

        self.assertLess(pga_low, pga_high)
        self.assertGreater(pga_low, 0.0)
        self.assertGreater(pga_high, 0.0)

    def test_risk_score_calculation(self):
        """Test earthquake risk score calculation"""
        # Low risk area
        score_low, data_low = self.assessor.calculate_risk_score(
            latitude=12.0,
            longitude=77.0
        )

        # High risk area (Kashmir)
        score_high, data_high = self.assessor.calculate_risk_score(
            latitude=34.0,
            longitude=75.0
        )

        self.assertGreaterEqual(score_low, 0.0)
        self.assertLessEqual(score_low, 10.0)
        self.assertGreater(score_high, score_low)

    def test_soil_amplification(self):
        """Test soil amplification factor effect"""
        score_rock, _ = self.assessor.calculate_risk_score(
            latitude=28.6139,
            longitude=77.2090,
            soil_type="rock"
        )

        score_soft, _ = self.assessor.calculate_risk_score(
            latitude=28.6139,
            longitude=77.2090,
            soil_type="soft_soil"
        )

        self.assertLess(score_rock, score_soft)


class TestFloodRiskAssessor(unittest.TestCase):
    """Test cases for Flood Risk Assessor"""

    def setUp(self):
        """Set up test fixtures"""
        self.assessor = FloodRiskAssessor()

    def test_elevation_retrieval(self):
        """Test elevation data retrieval"""
        elevation = self.assessor.get_elevation(28.6139, 77.2090)
        self.assertIsNotNone(elevation)
        self.assertGreater(elevation, 0.0)

    def test_risk_score_by_elevation(self):
        """Test that lower elevations have higher flood risk"""
        score_low, _ = self.assessor.calculate_risk_score(
            latitude=28.6139,
            longitude=77.2090,
            elevation_m=5.0  # Very low elevation
        )

        score_high, _ = self.assessor.calculate_risk_score(
            latitude=28.6139,
            longitude=77.2090,
            elevation_m=200.0  # High elevation
        )

        self.assertGreater(score_low, score_high)

    def test_water_proximity_effect(self):
        """Test distance to water body effect"""
        score_near, _ = self.assessor.calculate_risk_score(
            latitude=28.6139,
            longitude=77.2090,
            distance_to_water_km=0.5  # Very close
        )

        score_far, _ = self.assessor.calculate_risk_score(
            latitude=28.6139,
            longitude=77.2090,
            distance_to_water_km=50.0  # Far away
        )

        self.assertGreater(score_near, score_far)

    def test_historical_events_impact(self):
        """Test historical flood events impact on score"""
        score_no_history, _ = self.assessor.calculate_risk_score(
            latitude=28.6139,
            longitude=77.2090,
            historical_flood_events=0
        )

        score_with_history, _ = self.assessor.calculate_risk_score(
            latitude=28.6139,
            longitude=77.2090,
            historical_flood_events=5
        )

        self.assertGreater(score_with_history, score_no_history)


class TestCycloneRiskAssessor(unittest.TestCase):
    """Test cases for Cyclone Risk Assessor"""

    def setUp(self):
        """Set up test fixtures"""
        self.assessor = CycloneRiskAssessor()

    def test_coastal_distance_calculation(self):
        """Test distance to coast calculation"""
        # Coastal location
        dist_coastal = self.assessor.calculate_distance_to_coast(19.0, 73.0)

        # Inland location
        dist_inland = self.assessor.calculate_distance_to_coast(23.0, 80.0)

        self.assertGreater(dist_inland, 0.0)
        self.assertLessEqual(dist_coastal, dist_inland)

    def test_risk_by_coastal_proximity(self):
        """Test that coastal areas have higher cyclone risk"""
        score_coastal, _ = self.assessor.calculate_risk_score(
            latitude=19.0,
            longitude=73.0,
            distance_to_coast_km=5.0
        )

        score_inland, _ = self.assessor.calculate_risk_score(
            latitude=23.0,
            longitude=80.0,
            distance_to_coast_km=200.0
        )

        self.assertGreater(score_coastal, score_inland)

    def test_design_wind_speed_calculation(self):
        """Test design wind speed calculation"""
        score = 7.0
        from modules.risk_assessment.cyclone_risk import CycloneData, CycloneZone

        data = CycloneData(
            distance_to_coast_km=10.0,
            zone=CycloneZone.HIGH,
            max_wind_speed_kmh=180.0,
            historical_events_50yr=25,
            average_frequency_per_year=2.0,
            primary_season_months=["Aug", "Sep"]
        )

        wind_params = self.assessor.calculate_design_wind_speed(score, data)

        self.assertIn("design_wind_speed_ms", wind_params)
        self.assertGreater(wind_params["design_wind_speed_ms"], 0)


class TestLightningRiskAssessor(unittest.TestCase):
    """Test cases for Lightning Risk Assessor"""

    def setUp(self):
        """Set up test fixtures"""
        self.assessor = LightningRiskAssessor()

    def test_keraunic_level_retrieval(self):
        """Test keraunic level data retrieval"""
        kl, gfd, months, desc = self.assessor.get_keraunic_level(28.6139, 77.2090)

        self.assertGreater(kl, 0.0)
        self.assertGreater(gfd, 0.0)
        self.assertIsInstance(months, list)

    def test_flash_density_calculation(self):
        """Test ground flash density calculation"""
        gfd = self.assessor.calculate_ground_flash_density(50.0)
        self.assertGreater(gfd, 0.0)

    def test_risk_by_keraunic_level(self):
        """Test that higher keraunic level increases risk"""
        score_low, _ = self.assessor.calculate_risk_score(
            latitude=60.0,  # High latitude, low activity
            longitude=10.0,
            keraunic_level=10.0
        )

        score_high, _ = self.assessor.calculate_risk_score(
            latitude=10.0,  # Tropical, high activity
            longitude=80.0,
            keraunic_level=100.0
        )

        self.assertGreater(score_high, score_low)

    def test_exposure_factor_effect(self):
        """Test topographic exposure effect"""
        score_sheltered, _ = self.assessor.calculate_risk_score(
            latitude=28.6139,
            longitude=77.2090,
            exposure_type="sheltered"
        )

        score_exposed, _ = self.assessor.calculate_risk_score(
            latitude=28.6139,
            longitude=77.2090,
            exposure_type="isolated_structure"
        )

        self.assertGreater(score_exposed, score_sheltered)


class TestGISAnalyzer(unittest.TestCase):
    """Test cases for GIS Analyzer"""

    def setUp(self):
        """Set up test fixtures"""
        self.gis = GISAnalyzer()

    def test_haversine_distance(self):
        """Test Haversine distance calculation"""
        # Delhi to Mumbai (approx 1150 km)
        dist = self.gis.haversine_distance(28.6139, 77.2090, 19.0760, 72.8777)

        self.assertGreater(dist, 1000)
        self.assertLess(dist, 1300)

    def test_bearing_calculation(self):
        """Test bearing calculation"""
        # Delhi to Mumbai (roughly southwest)
        bearing = self.gis.calculate_bearing(28.6139, 77.2090, 19.0760, 72.8777)

        self.assertGreaterEqual(bearing, 0.0)
        self.assertLessEqual(bearing, 360.0)

    def test_destination_point(self):
        """Test destination point calculation"""
        # Start from Delhi, go 100km north
        dest_lat, dest_lon = self.gis.destination_point(28.6139, 77.2090, 100.0, 0.0)

        # Should be roughly 0.9 degrees north
        self.assertGreater(dest_lat, 28.6139)
        self.assertAlmostEqual(dest_lon, 77.2090, places=2)

    def test_point_in_polygon(self):
        """Test point-in-polygon detection"""
        # Square polygon around (0, 0)
        polygon = [(-1, -1), (-1, 1), (1, 1), (1, -1)]

        self.assertTrue(self.gis.point_in_polygon(0, 0, polygon))
        self.assertFalse(self.gis.point_in_polygon(2, 2, polygon))

    def test_bounding_box_creation(self):
        """Test bounding box creation"""
        bbox = self.gis.get_bounding_box(28.6139, 77.2090, 10.0)

        self.assertLess(bbox.min_lat, 28.6139)
        self.assertGreater(bbox.max_lat, 28.6139)
        self.assertTrue(bbox.contains(28.6139, 77.2090))

    def test_area_calculation(self):
        """Test polygon area calculation"""
        # 1 degree square polygon
        polygon = [(0, 0), (0, 1), (1, 1), (1, 0)]
        area = self.gis.calculate_area_polygon(polygon)

        self.assertGreater(area, 0.0)


class TestMitigationRecommender(unittest.TestCase):
    """Test cases for Mitigation Recommender"""

    def setUp(self):
        """Set up test fixtures"""
        self.recommender = MitigationRecommender()

    def test_recommendation_generation(self):
        """Test mitigation recommendation generation"""
        # Mock risk assessment
        risk_assessment = {
            "risk_factors": [
                {"name": "earthquake", "score": 7.0, "weight": 20},
                {"name": "flood", "score": 5.0, "weight": 25}
            ]
        }

        recommendations = self.recommender.get_recommendations(risk_assessment)

        self.assertIn("earthquake", recommendations)
        self.assertIn("flood", recommendations)
        self.assertGreater(len(recommendations["earthquake"]), 0)

    def test_cost_factor_calculation(self):
        """Test total cost factor calculation"""
        risk_assessment = {
            "risk_factors": [
                {"name": "earthquake", "score": 5.0, "weight": 20}
            ]
        }

        recommendations = self.recommender.get_recommendations(risk_assessment)
        cost_factor = self.recommender.calculate_total_cost_factor(recommendations)

        self.assertGreaterEqual(cost_factor, 1.0)

    def test_priority_filtering(self):
        """Test recommendation filtering by priority"""
        risk_assessment = {
            "risk_factors": [
                {"name": "earthquake", "score": 8.0, "weight": 20}
            ]
        }

        recs_all = self.recommender.get_recommendations(risk_assessment, "comprehensive")
        recs_critical = self.recommender.get_recommendations(risk_assessment, "minimal")

        # Critical-only should have fewer or equal recommendations
        total_all = sum(len(m) for m in recs_all.values())
        total_critical = sum(len(m) for m in recs_critical.values())

        self.assertLessEqual(total_critical, total_all)


class TestIntegration(unittest.TestCase):
    """Integration tests for complete workflow"""

    def test_complete_assessment_workflow(self):
        """Test complete risk assessment workflow"""
        # Initialize components
        earthquake = EarthquakeRiskAssessor()
        flood = FloodRiskAssessor()
        cyclone = CycloneRiskAssessor()
        lightning = LightningRiskAssessor()
        engine = RiskScoreEngine()
        recommender = MitigationRecommender()

        # Location: Delhi
        lat, lon = 28.6139, 77.2090

        # Perform individual assessments
        eq_result = earthquake.assess_risk(lat, lon)
        fl_result = flood.assess_risk(lat, lon)
        cy_result = cyclone.assess_risk(lat, lon)
        li_result = lightning.assess_risk(lat, lon)

        # Compile scores
        risk_scores = {
            "earthquake": eq_result["risk_score"],
            "flood": fl_result["risk_score"],
            "cyclone": cy_result["risk_score"],
            "lightning": li_result["risk_score"],
            "hailstorm": 3.0,
            "landslide": 2.0,
            "extreme_wind": 2.0
        }

        # Composite assessment
        assessment = engine.assess_risk(lat, lon, risk_scores)

        # Verify results
        self.assertIsNotNone(assessment)
        self.assertGreaterEqual(assessment.composite_score, 0.0)
        self.assertLessEqual(assessment.composite_score, 10.0)

        # Generate recommendations
        recommendations = recommender.get_recommendations(assessment.to_dict())

        # Verify recommendations
        self.assertIsInstance(recommendations, dict)


def run_tests():
    """Run all tests"""
    unittest.main(argv=[''], exit=False, verbosity=2)


if __name__ == "__main__":
    run_tests()
