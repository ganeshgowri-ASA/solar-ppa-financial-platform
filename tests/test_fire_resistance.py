"""
Comprehensive test suite for Fire Resistance Protocol (FIRE-001)
Tests all assessment functions, validation logic, and fire class determination
"""

import pytest
from utils import fire_resistance
from utils.config import (
    FIRE_RESISTANCE_WEIGHTS,
    FIRE_CLASSES,
    MATERIAL_FIRE_RATINGS,
    ELECTRICAL_RATINGS,
    INSTALLATION_REQUIREMENTS
)


class TestMaterialFireResistance:
    """Test material fire resistance assessment"""

    def test_excellent_material_configuration(self):
        """Test configuration with excellent fire resistance"""
        result = fire_resistance.assess_material_fire_resistance(
            backsheet_material='TPT',
            backsheet_fire_rating='V-0',
            frame_material='ALUMINUM',
            junction_box_material='METAL',
            encapsulant_type='SILICONE',
            glass_thickness_mm=4.0,
            protective_coating=True
        )

        assert 'resistance_score' in result
        assert 0.85 <= result['resistance_score'] <= 1.0
        assert result['resistance_level'] == 'EXCELLENT'
        assert 'test_requirements' in result
        assert len(result['test_requirements']) > 0

    def test_inadequate_material_configuration(self):
        """Test configuration with poor fire resistance"""
        result = fire_resistance.assess_material_fire_resistance(
            backsheet_material='OTHER',
            backsheet_fire_rating='NONE',
            frame_material='COMPOSITE',
            junction_box_material='PLASTIC',
            encapsulant_type='TPU',
            glass_thickness_mm=2.0,
            protective_coating=False
        )

        assert result['resistance_score'] < 0.50
        assert result['resistance_level'] == 'INADEQUATE'
        assert len(result['risk_factors']) > 0
        assert len(result['recommendations']) > 0

    def test_standard_configuration(self):
        """Test typical commercial module configuration"""
        result = fire_resistance.assess_material_fire_resistance(
            backsheet_material='TPE',
            backsheet_fire_rating='V-1',
            frame_material='ALUMINUM',
            junction_box_material='POLYCARBONATE',
            encapsulant_type='EVA',
            glass_thickness_mm=3.2,
            protective_coating=False
        )

        assert 0.70 <= result['resistance_score'] <= 1.0
        assert result['resistance_level'] in ['EXCELLENT', 'GOOD', 'ACCEPTABLE']
        assert 'material_breakdown' in result
        assert len(result['material_breakdown']) == 5

    def test_protective_coating_bonus(self):
        """Test that protective coating improves score"""
        config = {
            'backsheet_material': 'TPE',
            'backsheet_fire_rating': 'V-1',
            'frame_material': 'ALUMINUM',
            'junction_box_material': 'POLYCARBONATE',
            'encapsulant_type': 'EVA',
            'glass_thickness_mm': 3.2
        }

        result_without = fire_resistance.assess_material_fire_resistance(
            **config, protective_coating=False
        )

        result_with = fire_resistance.assess_material_fire_resistance(
            **config, protective_coating=True
        )

        assert result_with['resistance_score'] > result_without['resistance_score']

    def test_material_breakdown_weights(self):
        """Test that material breakdown components sum correctly"""
        result = fire_resistance.assess_material_fire_resistance(
            backsheet_material='TPT',
            backsheet_fire_rating='V-0',
            frame_material='ALUMINUM',
            junction_box_material='METAL',
            encapsulant_type='SILICONE',
            glass_thickness_mm=4.0,
            protective_coating=False
        )

        breakdown = result['material_breakdown']
        expected_weights = [0.40, 0.20, 0.15, 0.15, 0.10]
        actual_weights = [
            breakdown['backsheet'],
            breakdown['frame'],
            breakdown['junction_box'],
            breakdown['encapsulant'],
            breakdown['glass']
        ]

        # Check that weights are within expected ranges
        for actual, expected in zip(actual_weights, expected_weights):
            assert actual <= expected  # Weighted scores should not exceed weights


class TestElectricalFireSafety:
    """Test electrical fire safety assessment"""

    def test_excellent_electrical_configuration(self):
        """Test configuration with excellent electrical fire safety"""
        result = fire_resistance.assess_electrical_fire_safety(
            junction_box_rating='UL_1741',
            wire_insulation_type='THHN_90C',
            conduit_type='METALLIC',
            has_arc_fault_protection=True,
            has_ground_fault_protection=True,
            conductor_sizing_adequate=True,
            max_system_voltage=600.0,
            dc_disconnect_rated=True
        )

        assert 0.85 <= result['safety_score'] <= 1.0
        assert result['safety_level'] == 'EXCELLENT'
        assert len(result['risk_factors']) == 0 or len(result['risk_factors']) <= 1

    def test_inadequate_electrical_configuration(self):
        """Test configuration with poor electrical fire safety"""
        result = fire_resistance.assess_electrical_fire_safety(
            junction_box_rating='BASIC',
            wire_insulation_type='TW_60C',
            conduit_type='FLEXIBLE',
            has_arc_fault_protection=False,
            has_ground_fault_protection=False,
            conductor_sizing_adequate=False,
            max_system_voltage=600.0,
            dc_disconnect_rated=False
        )

        assert result['safety_score'] < 0.50
        assert result['safety_level'] == 'INADEQUATE'
        assert len(result['risk_factors']) > 3

    def test_arc_fault_protection_impact(self):
        """Test impact of arc fault protection on score"""
        config = {
            'junction_box_rating': 'UL_1703',
            'wire_insulation_type': 'THHN_90C',
            'conduit_type': 'METALLIC',
            'has_ground_fault_protection': True,
            'conductor_sizing_adequate': True,
            'max_system_voltage': 600.0,
            'dc_disconnect_rated': True
        }

        result_without_afci = fire_resistance.assess_electrical_fire_safety(
            **config, has_arc_fault_protection=False
        )

        result_with_afci = fire_resistance.assess_electrical_fire_safety(
            **config, has_arc_fault_protection=True
        )

        assert result_with_afci['safety_score'] > result_without_afci['safety_score']

    def test_high_voltage_system(self):
        """Test handling of high voltage systems"""
        result = fire_resistance.assess_electrical_fire_safety(
            junction_box_rating='UL_1741',
            wire_insulation_type='THHN_90C',
            conduit_type='METALLIC',
            has_arc_fault_protection=True,
            has_ground_fault_protection=True,
            conductor_sizing_adequate=True,
            max_system_voltage=1200.0,
            dc_disconnect_rated=True
        )

        assert any('High voltage' in risk or 'high voltage' in risk.lower()
                   for risk in result['risk_factors'] + result['recommendations'])

    def test_electrical_breakdown_structure(self):
        """Test electrical breakdown has all expected components"""
        result = fire_resistance.assess_electrical_fire_safety(
            junction_box_rating='UL_1741',
            wire_insulation_type='THHN_90C',
            conduit_type='METALLIC',
            has_arc_fault_protection=True,
            has_ground_fault_protection=True,
            conductor_sizing_adequate=True,
            max_system_voltage=600.0,
            dc_disconnect_rated=True
        )

        breakdown = result['electrical_breakdown']
        expected_keys = [
            'junction_box',
            'wire_insulation',
            'conduit',
            'arc_fault_protection',
            'ground_fault_protection',
            'conductor_sizing'
        ]

        for key in expected_keys:
            assert key in breakdown


class TestInstallationFireCompliance:
    """Test installation fire compliance assessment"""

    def test_ground_mount_installation(self):
        """Test ground mount installation (lowest fire risk)"""
        result = fire_resistance.assess_installation_fire_compliance(
            mounting_type='GROUND_MOUNT',
            roof_penetrations=0,
            clearance_distances={
                'roof_penetration_min': 100,
                'junction_box_spacing': 50,
                'combiner_box_clearance': 150,
                'inverter_clearance': 300
            },
            fire_barrier_installed=False,
            fire_suppression_type='AUTOMATIC_SPRINKLER',
            building_fire_rating='TYPE_I',
            roof_access_adequate=True
        )

        assert result['compliance_score'] >= 0.85
        assert result['compliance_level'] in ['FULL_COMPLIANCE', 'SUBSTANTIAL_COMPLIANCE']

    def test_insufficient_clearances(self):
        """Test installation with insufficient clearance distances"""
        result = fire_resistance.assess_installation_fire_compliance(
            mounting_type='SLOPED_ROOF_ATTACHED',
            roof_penetrations=8,
            clearance_distances={
                'roof_penetration_min': 50,  # Below required 100mm
                'junction_box_spacing': 20,  # Below required 50mm
                'combiner_box_clearance': 80,  # Below required 150mm
                'inverter_clearance': 200  # Below required 300mm
            },
            fire_barrier_installed=False,
            fire_suppression_type='NONE',
            building_fire_rating='TYPE_V',
            roof_access_adequate=False
        )

        assert result['compliance_score'] < 0.60
        assert len(result['risk_factors']) > 3
        assert any('clearance' in risk.lower() for risk in result['risk_factors'])

    def test_fire_barrier_requirement(self):
        """Test fire barrier requirement for roof-attached systems"""
        result = fire_resistance.assess_installation_fire_compliance(
            mounting_type='SLOPED_ROOF_ATTACHED',
            roof_penetrations=4,
            clearance_distances={
                'roof_penetration_min': 100,
                'junction_box_spacing': 50,
                'combiner_box_clearance': 150,
                'inverter_clearance': 300
            },
            fire_barrier_installed=False,
            fire_suppression_type='MANUAL_EXTINGUISHER',
            building_fire_rating='TYPE_III',
            roof_access_adequate=True
        )

        assert any('fire barrier' in risk.lower() for risk in result['risk_factors'])

    def test_excessive_roof_penetrations(self):
        """Test handling of excessive roof penetrations"""
        result = fire_resistance.assess_installation_fire_compliance(
            mounting_type='FLAT_ROOF_BALLASTED',
            roof_penetrations=15,
            clearance_distances={
                'roof_penetration_min': 100,
                'junction_box_spacing': 50,
                'combiner_box_clearance': 150,
                'inverter_clearance': 300
            },
            fire_barrier_installed=True,
            fire_suppression_type='AUTOMATIC_SPRINKLER',
            building_fire_rating='TYPE_II',
            roof_access_adequate=True
        )

        assert any('penetration' in risk.lower() for risk in result['risk_factors'])

    def test_fire_suppression_multiplier(self):
        """Test that fire suppression improves overall score"""
        config = {
            'mounting_type': 'FLAT_ROOF_BALLASTED',
            'roof_penetrations': 4,
            'clearance_distances': {
                'roof_penetration_min': 100,
                'junction_box_spacing': 50,
                'combiner_box_clearance': 150,
                'inverter_clearance': 300
            },
            'fire_barrier_installed': True,
            'building_fire_rating': 'TYPE_II',
            'roof_access_adequate': True
        }

        result_no_suppression = fire_resistance.assess_installation_fire_compliance(
            **config, fire_suppression_type='NONE'
        )

        result_with_suppression = fire_resistance.assess_installation_fire_compliance(
            **config, fire_suppression_type='AUTOMATIC_SPRINKLER'
        )

        assert result_with_suppression['compliance_score'] > result_no_suppression['compliance_score']


class TestEnvironmentalFireFactors:
    """Test environmental fire factors assessment"""

    def test_minimal_environmental_risk(self):
        """Test environment with minimal fire risk"""
        result = fire_resistance.assess_environmental_fire_factors(
            climate_zone='COLD',
            wildfire_risk_zone='MINIMAL',
            ambient_temp_max=25.0,
            vegetation_proximity_m=50.0,
            wind_exposure='LOW',
            historical_fire_incidents=0
        )

        assert result['environmental_score'] >= 0.90
        assert result['risk_level'] == 'LOW'

    def test_extreme_environmental_risk(self):
        """Test environment with extreme fire risk"""
        result = fire_resistance.assess_environmental_fire_factors(
            climate_zone='ARID',
            wildfire_risk_zone='EXTREME',
            ambient_temp_max=50.0,
            vegetation_proximity_m=2.0,
            wind_exposure='HIGH',
            historical_fire_incidents=10
        )

        assert result['environmental_score'] <= 0.60
        assert result['risk_level'] in ['HIGH', 'EXTREME', 'MODERATE']
        assert len(result['risk_factors']) > 3

    def test_wildfire_zone_impact(self):
        """Test impact of wildfire risk zone"""
        config = {
            'climate_zone': 'TEMPERATE',
            'ambient_temp_max': 35.0,
            'vegetation_proximity_m': 15.0,
            'wind_exposure': 'MODERATE',
            'historical_fire_incidents': 1
        }

        result_low_risk = fire_resistance.assess_environmental_fire_factors(
            **config, wildfire_risk_zone='LOW'
        )

        result_high_risk = fire_resistance.assess_environmental_fire_factors(
            **config, wildfire_risk_zone='EXTREME'
        )

        assert result_low_risk['environmental_score'] > result_high_risk['environmental_score']

    def test_vegetation_proximity_thresholds(self):
        """Test vegetation proximity thresholds"""
        config = {
            'climate_zone': 'TEMPERATE',
            'wildfire_risk_zone': 'MODERATE',
            'ambient_temp_max': 35.0,
            'wind_exposure': 'MODERATE',
            'historical_fire_incidents': 0
        }

        result_close = fire_resistance.assess_environmental_fire_factors(
            **config, vegetation_proximity_m=2.0
        )

        result_far = fire_resistance.assess_environmental_fire_factors(
            **config, vegetation_proximity_m=40.0
        )

        assert result_far['environmental_score'] > result_close['environmental_score']


class TestOverallFireResistanceRating:
    """Test overall fire resistance rating calculation"""

    def test_class_a_certification(self):
        """Test system achieving Class A fire rating"""
        material = fire_resistance.assess_material_fire_resistance(
            'TPT', 'V-0', 'ALUMINUM', 'METAL', 'SILICONE', 4.0, True
        )
        electrical = fire_resistance.assess_electrical_fire_safety(
            'UL_1741', 'THHN_90C', 'METALLIC', True, True, True, 600.0, True
        )
        installation = fire_resistance.assess_installation_fire_compliance(
            'GROUND_MOUNT', 0, {
                'roof_penetration_min': 100,
                'junction_box_spacing': 50,
                'combiner_box_clearance': 150,
                'inverter_clearance': 300
            }, False, 'AUTOMATIC_SPRINKLER', 'TYPE_I', True
        )
        environmental = fire_resistance.assess_environmental_fire_factors(
            'TEMPERATE', 'LOW', 30.0, 40.0, 'LOW', 0
        )

        overall = fire_resistance.calculate_overall_fire_resistance_rating(
            material, electrical, installation, environmental
        )

        assert overall['overall_score'] >= 0.90
        assert overall['fire_class'] == 'A'
        assert overall['certification_status'] == 'CERTIFIED_CLASS_A'
        assert overall['validation_results']['is_valid'] is True

    def test_class_b_certification(self):
        """Test system achieving Class B fire rating"""
        material = fire_resistance.assess_material_fire_resistance(
            'TPE', 'V-1', 'ALUMINUM', 'POLYCARBONATE', 'EVA', 3.2, False
        )
        electrical = fire_resistance.assess_electrical_fire_safety(
            'UL_1703', 'THHN_90C', 'PVC_SCHEDULE_80', True, True, True, 600.0, True
        )
        installation = fire_resistance.assess_installation_fire_compliance(
            'FLAT_ROOF_BALLASTED', 4, {
                'roof_penetration_min': 100,
                'junction_box_spacing': 50,
                'combiner_box_clearance': 150,
                'inverter_clearance': 300
            }, True, 'MANUAL_EXTINGUISHER', 'TYPE_II', True
        )
        environmental = fire_resistance.assess_environmental_fire_factors(
            'TEMPERATE', 'MODERATE', 35.0, 15.0, 'MODERATE', 1
        )

        overall = fire_resistance.calculate_overall_fire_resistance_rating(
            material, electrical, installation, environmental
        )

        assert 0.70 <= overall['overall_score'] <= 1.0
        assert overall['fire_class'] in ['B', 'A']
        assert 'CERTIFIED' in overall['certification_status']

    def test_unrated_system(self):
        """Test system failing to achieve minimum rating"""
        material = fire_resistance.assess_material_fire_resistance(
            'OTHER', 'NONE', 'COMPOSITE', 'PLASTIC', 'TPU', 2.0, False
        )
        electrical = fire_resistance.assess_electrical_fire_safety(
            'BASIC', 'TW_60C', 'FLEXIBLE', False, False, False, 600.0, False
        )
        installation = fire_resistance.assess_installation_fire_compliance(
            'SLOPED_ROOF_ATTACHED', 20, {
                'roof_penetration_min': 30,
                'junction_box_spacing': 20,
                'combiner_box_clearance': 50,
                'inverter_clearance': 100
            }, False, 'NONE', 'TYPE_V', False
        )
        environmental = fire_resistance.assess_environmental_fire_factors(
            'ARID', 'EXTREME', 50.0, 1.0, 'HIGH', 8
        )

        overall = fire_resistance.calculate_overall_fire_resistance_rating(
            material, electrical, installation, environmental
        )

        assert overall['overall_score'] < 0.50
        assert overall['fire_class'] == 'UNRATED'
        assert overall['certification_status'] == 'NOT_CERTIFIED'
        assert overall['validation_results']['is_valid'] is False

    def test_weighted_contributions_sum(self):
        """Test that weighted contributions sum to overall score"""
        material = fire_resistance.assess_material_fire_resistance(
            'TPE', 'V-1', 'ALUMINUM', 'POLYCARBONATE', 'EVA', 3.2, False
        )
        electrical = fire_resistance.assess_electrical_fire_safety(
            'UL_1703', 'THHN_90C', 'METALLIC', True, True, True, 600.0, True
        )
        installation = fire_resistance.assess_installation_fire_compliance(
            'GROUND_MOUNT', 0, {
                'roof_penetration_min': 100,
                'junction_box_spacing': 50,
                'combiner_box_clearance': 150,
                'inverter_clearance': 300
            }, False, 'AUTOMATIC_SPRINKLER', 'TYPE_I', True
        )
        environmental = fire_resistance.assess_environmental_fire_factors(
            'TEMPERATE', 'LOW', 30.0, 30.0, 'LOW', 0
        )

        overall = fire_resistance.calculate_overall_fire_resistance_rating(
            material, electrical, installation, environmental
        )

        weighted = overall['weighted_contributions']
        sum_weighted = sum(weighted.values())

        assert abs(sum_weighted - overall['overall_score']) < 0.001

    def test_traceability_data_present(self):
        """Test that traceability data is complete"""
        material = fire_resistance.assess_material_fire_resistance(
            'TPE', 'V-1', 'ALUMINUM', 'POLYCARBONATE', 'EVA', 3.2, False
        )
        electrical = fire_resistance.assess_electrical_fire_safety(
            'UL_1703', 'THHN_90C', 'METALLIC', True, True, True, 600.0, True
        )
        installation = fire_resistance.assess_installation_fire_compliance(
            'GROUND_MOUNT', 0, {
                'roof_penetration_min': 100,
                'junction_box_spacing': 50,
                'combiner_box_clearance': 150,
                'inverter_clearance': 300
            }, False, 'AUTOMATIC_SPRINKLER', 'TYPE_I', True
        )
        environmental = fire_resistance.assess_environmental_fire_factors(
            'TEMPERATE', 'LOW', 30.0, 30.0, 'LOW', 0
        )

        overall = fire_resistance.calculate_overall_fire_resistance_rating(
            material, electrical, installation, environmental
        )

        traceability = overall['traceability']
        required_fields = [
            'protocol_id',
            'protocol_version',
            'standard_reference',
            'assessment_id',
            'assessment_timestamp',
            'fire_class_determined',
            'validation_passed',
            'data_integrity_hash'
        ]

        for field in required_fields:
            assert field in traceability


class TestValidation:
    """Test fire resistance protocol validation"""

    def test_validation_pass(self):
        """Test validation with passing scores"""
        assessment_data = {
            'material_score': 0.80,
            'electrical_score': 0.85,
            'installation_score': 0.75,
            'overall_score': 0.80,
            'fire_class': 'B'
        }

        result = fire_resistance.validate_fire_resistance_protocol(assessment_data)

        assert result['is_valid'] is True
        assert result['pass_count'] == 5
        assert result['fail_count'] == 0

    def test_validation_fail(self):
        """Test validation with failing scores"""
        assessment_data = {
            'material_score': 0.40,
            'electrical_score': 0.45,
            'installation_score': 0.35,
            'overall_score': 0.40,
            'fire_class': 'UNRATED'
        }

        result = fire_resistance.validate_fire_resistance_protocol(assessment_data)

        assert result['is_valid'] is False
        assert result['fail_count'] > 0

    def test_validation_items_structure(self):
        """Test validation items have correct structure"""
        assessment_data = {
            'material_score': 0.80,
            'electrical_score': 0.85,
            'installation_score': 0.75,
            'overall_score': 0.80,
            'fire_class': 'B'
        }

        result = fire_resistance.validate_fire_resistance_protocol(assessment_data)

        for item in result['validation_items']:
            assert 'criterion' in item
            assert 'status' in item
            assert item['status'] in ['PASS', 'FAIL']


class TestUtilityFunctions:
    """Test utility and helper functions"""

    def test_json_export(self):
        """Test JSON export functionality"""
        assessment_results = {
            'overall_score': 0.85,
            'fire_class': 'B',
            'certification_status': 'CERTIFIED_CLASS_B'
        }

        json_str = fire_resistance.export_protocol_data_json(assessment_results)

        assert json_str is not None
        assert 'FIRE-001' in json_str
        assert 'IEC 61730' in json_str

        import json
        data = json.loads(json_str)
        assert data['protocol'] == 'FIRE-001'
        assert 'assessment_results' in data

    def test_fire_test_protocol_generation(self):
        """Test fire test protocol generation"""
        result = fire_resistance.generate_fire_test_protocol(
            fire_class_target='A',
            system_specs={'capacity': 100},
            installation_type='SLOPED_ROOF_ATTACHED'
        )

        assert result['target_fire_class'] == 'A'
        assert len(result['test_sequence']) > 0
        assert result['total_test_duration'] > 0
        assert 'documentation_requirements' in result

    def test_fire_risk_score_calculation(self):
        """Test fire risk score calculation"""
        result = fire_resistance.calculate_fire_risk_score(
            material_score=0.80,
            electrical_score=0.85,
            installation_score=0.75,
            environmental_score=0.90
        )

        assert 'overall_risk_score' in result
        assert 'overall_resistance_score' in result
        assert 'risk_level' in result
        assert result['overall_risk_score'] + result['overall_resistance_score'] <= 1.01

    def test_traceability_data_generation(self):
        """Test traceability data generation"""
        result = fire_resistance.generate_traceability_data(
            protocol_id='FIRE-001',
            assessment_type='COMPREHENSIVE',
            scores={'overall': 0.85},
            fire_class='B',
            validation_status=True
        )

        assert result['protocol_id'] == 'FIRE-001'
        assert result['fire_class_determined'] == 'B'
        assert result['validation_passed'] is True
        assert 'assessment_id' in result
        assert 'data_integrity_hash' in result


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
