"""
Pytest Configuration and Fixtures

Provides common fixtures and configuration for test suite.
"""

import pytest
from datetime import datetime


@pytest.fixture
def sample_module_specs():
    """Sample PV module specifications for testing."""
    return {
        'serial_number': 'TEST-PV-001',
        'model': 'TEST-400W-MONO',
        'manufacturer': 'Test Solar Inc',
        'system_voltage': 600.0,
        'insulation_quality': 0.95,
        'operator': 'Test Operator'
    }


@pytest.fixture
def sample_environmental_conditions():
    """Sample environmental conditions for testing."""
    return {
        'temperature': 22.5,
        'humidity': 60.0,
        'pressure': 101.325
    }


@pytest.fixture
def sample_test_parameters():
    """Sample test parameters for testing."""
    return {
        'test_voltage': 2200.0,
        'test_duration': 60,
        'frequency': 60,
        'ramp_rate': 500
    }


@pytest.fixture
def optimal_test_conditions(sample_module_specs, sample_environmental_conditions, sample_test_parameters):
    """Complete set of optimal test conditions."""
    return {
        'module_specs': sample_module_specs,
        'environmental_conditions': sample_environmental_conditions,
        'test_parameters': sample_test_parameters
    }


@pytest.fixture
def poor_insulation_module():
    """Module with poor insulation quality (expected to fail)."""
    return {
        'serial_number': 'TEST-PV-FAIL-001',
        'model': 'TEST-400W-MONO',
        'manufacturer': 'Test Solar Inc',
        'system_voltage': 600.0,
        'insulation_quality': 0.60,  # Poor quality
        'operator': 'Test Operator'
    }


@pytest.fixture
def marginal_insulation_module():
    """Module with marginal insulation quality."""
    return {
        'serial_number': 'TEST-PV-MARG-001',
        'model': 'TEST-400W-MONO',
        'manufacturer': 'Test Solar Inc',
        'system_voltage': 600.0,
        'insulation_quality': 0.85,  # Marginal quality
        'operator': 'Test Operator'
    }


@pytest.fixture
def out_of_spec_environment():
    """Environmental conditions out of specification."""
    return {
        'temperature': 35.0,  # Too high
        'humidity': 85.0,     # Too high
        'pressure': 101.325
    }


@pytest.fixture
def invalid_test_parameters():
    """Invalid test parameters."""
    return {
        'system_voltage': -100,  # Invalid
        'test_voltage': 100,     # Too low
        'test_duration': 30,     # Too short
        'frequency': 75          # Invalid frequency
    }
