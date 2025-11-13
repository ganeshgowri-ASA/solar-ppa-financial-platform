"""
Test configuration and fixtures for solar-ppa-financial-platform tests
"""
import pytest
import sys
from pathlib import Path

# Add the parent directory to the path so we can import utils
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def desert_zone_hot_dry():
    """Fixture for Hot Dry Desert zone data"""
    return {
        'name': 'Hot Dry Desert',
        'latitude': 25.0,
        'longitude': -110.0,
        'expected_temp_range': (25, 50),
        'expected_dust_risk': 'High'
    }


@pytest.fixture
def desert_zone_semi_arid():
    """Fixture for Hot Semi-Arid zone data"""
    return {
        'name': 'Hot Semi-Arid',
        'latitude': 35.0,
        'longitude': -111.0,
        'expected_temp_range': (20, 45),
        'expected_dust_risk': 'Moderate'
    }


@pytest.fixture
def desert_zone_cold():
    """Fixture for Cold Desert zone data"""
    return {
        'name': 'Cold Desert',
        'latitude': 40.0,
        'longitude': -105.0,
        'expected_temp_range': (-10, 35),
        'expected_dust_risk': 'Moderate'
    }


@pytest.fixture
def desert_zone_coastal():
    """Fixture for Coastal Desert zone data"""
    return {
        'name': 'Coastal Desert',
        'latitude': 25.0,
        'longitude': -120.0,
        'expected_temp_range': (15, 35),
        'expected_dust_risk': 'Low'
    }


@pytest.fixture
def sample_solar_system():
    """Fixture for a sample solar system configuration"""
    return {
        'capacity_kw': 100.0,
        'panel_tilt': 30.0,
        'cleaning_frequency_days': 14,
        'latitude': 30.0,
        'longitude': -110.0,
        'base_om_cost_per_kw': 15.0,
        'electricity_rate': 0.12
    }


@pytest.fixture
def sample_project_data():
    """Fixture for sample project data"""
    return {
        'name': 'Test Desert Solar Project',
        'location': 'Arizona, USA',
        'latitude': 33.4484,
        'longitude': -112.0740,
        'system_capacity_kw': 250.0
    }
