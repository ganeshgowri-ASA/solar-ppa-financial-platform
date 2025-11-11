"""
pytest configuration and shared fixtures for the test suite.
"""

import json
import pytest
from pathlib import Path
from datetime import datetime, date
from decimal import Decimal
from typing import Dict, Any

# Test data directory
TEST_DATA_DIR = Path(__file__).parent / "test_data"


@pytest.fixture
def test_data_dir():
    """Return path to test data directory."""
    return TEST_DATA_DIR


@pytest.fixture
def sample_site_data():
    """Sample site survey data for testing."""
    return {
        "site_id": "TEST-001",
        "location": {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "address": "New Delhi, India",
            "elevation": 216.0  # meters
        },
        "site_area": 10000.0,  # square meters
        "roof_type": "flat",
        "roof_orientation": "south",
        "roof_tilt": 0.0,
        "available_area": 8000.0,  # square meters
        "obstacles": [
            {"type": "tree", "height": 10.0, "distance": 15.0},
            {"type": "building", "height": 12.0, "distance": 20.0}
        ],
        "grid_connection": {
            "available": True,
            "voltage": 11000,  # volts
            "distance": 50.0  # meters
        }
    }


@pytest.fixture
def sample_weather_data():
    """Sample weather data for testing."""
    return {
        "location": {"latitude": 28.6139, "longitude": 77.2090},
        "annual_ghi": 1800.0,  # kWh/m²/year
        "annual_dni": 1600.0,  # kWh/m²/year
        "annual_dhi": 800.0,   # kWh/m²/year
        "temperature": {
            "annual_avg": 25.0,
            "max": 45.0,
            "min": 5.0
        },
        "monthly_data": [
            {"month": i, "ghi": 150.0 + i * 10, "temperature": 20.0 + i * 2}
            for i in range(1, 13)
        ]
    }


@pytest.fixture
def sample_shadow_analysis():
    """Sample shadow analysis results."""
    return {
        "site_id": "TEST-001",
        "analysis_date": datetime.now().isoformat(),
        "shading_loss_annual": 5.2,  # percentage
        "shading_loss_monthly": [
            {"month": i, "loss_percent": 3.0 + i * 0.5}
            for i in range(1, 13)
        ],
        "critical_periods": [
            {"start_hour": 9, "end_hour": 15, "avg_loss": 8.5}
        ],
        "sun_path_data": {
            "summer_solstice": {"sunrise": "05:30", "sunset": "19:30"},
            "winter_solstice": {"sunrise": "07:00", "sunset": "17:30"}
        }
    }


@pytest.fixture
def sample_risk_assessment():
    """Sample risk assessment data."""
    return {
        "site_id": "TEST-001",
        "assessment_date": datetime.now().isoformat(),
        "overall_risk_score": 6.5,  # out of 10
        "risk_factors": {
            "cyclone": {"probability": 0.15, "severity": 8, "score": 6.0},
            "earthquake": {"probability": 0.20, "severity": 7, "score": 7.0},
            "flood": {"probability": 0.10, "severity": 6, "score": 5.0},
            "hail": {"probability": 0.05, "severity": 5, "score": 3.5},
            "lightning": {"probability": 0.25, "severity": 6, "score": 7.5}
        },
        "mitigation_measures": [
            "Wind-resistant mounting system",
            "Lightning protection system",
            "Elevated installation for flood protection"
        ],
        "insurance_recommended": True
    }


@pytest.fixture
def sample_solar_system():
    """Sample solar system configuration."""
    return {
        "system_id": "SYS-001",
        "capacity_kwp": 500.0,
        "panel_specs": {
            "manufacturer": "Longi",
            "model": "LR5-72HPH-540M",
            "power_rating": 540,  # watts
            "efficiency": 20.8,  # percentage
            "voltage_mpp": 41.8,
            "current_mpp": 12.92,
            "voltage_oc": 49.9,
            "current_sc": 13.72,
            "temp_coeff_power": -0.34,  # %/°C
            "area": 2.59,  # m²
            "warranty_years": 25
        },
        "inverter_specs": {
            "manufacturer": "Sungrow",
            "model": "SG110CX",
            "power_rating": 110000,  # watts
            "efficiency": 98.5,  # percentage
            "input_voltage_range": [200, 1000],
            "mppt_channels": 9
        },
        "num_panels": 926,  # 500 kWp / 0.54 kW
        "num_inverters": 5,
        "dc_ac_ratio": 1.15,
        "mounting_type": "fixed_tilt",
        "tilt_angle": 20.0,
        "azimuth": 180.0  # south-facing
    }


@pytest.fixture
def sample_financial_inputs():
    """Sample financial model inputs."""
    return {
        "project_name": "Test Solar PPA",
        "capacity_kwp": 500.0,
        "tariff": 4.5,  # Rs/kWh
        "ppa_duration": 25,  # years
        "capital_costs": {
            "panels": 12500000,  # Rs
            "inverters": 2500000,
            "mounting_structure": 3000000,
            "cables_wiring": 1000000,
            "civil_works": 1500000,
            "grid_connection": 500000,
            "design_engineering": 500000,
            "installation": 1500000,
            "total": 23000000
        },
        "operating_costs": {
            "o_and_m_annual": 230000,  # Rs/year (1% of capex)
            "insurance_annual": 115000,  # Rs/year (0.5% of capex)
            "land_lease_annual": 100000,
            "escalation_rate": 3.0  # percentage
        },
        "financing": {
            "debt_percentage": 70.0,
            "equity_percentage": 30.0,
            "debt_interest_rate": 10.5,  # percentage
            "debt_tenure": 15,  # years
            "equity_irr_target": 16.0  # percentage
        },
        "generation": {
            "year_1_kwh": 750000,
            "degradation_annual": 0.5  # percentage
        },
        "tax_assumptions": {
            "corporate_tax_rate": 25.0,  # percentage
            "depreciation_rate": 40.0,  # percentage (first year)
            "gst_rate": 18.0  # percentage
        }
    }


@pytest.fixture
def sample_bos_components():
    """Sample BOS (Balance of System) components."""
    return {
        "cables": [
            {
                "type": "DC",
                "size": "4 sq mm",
                "length": 5000,  # meters
                "current_rating": 32,  # amps
                "voltage_rating": 1000,  # volts
                "cost_per_meter": 45.0
            },
            {
                "type": "AC",
                "size": "185 sq mm",
                "length": 1000,
                "current_rating": 400,
                "voltage_rating": 1000,
                "cost_per_meter": 850.0
            }
        ],
        "protection_devices": [
            {
                "type": "DC_MCB",
                "rating": "32A",
                "quantity": 50,
                "unit_cost": 450.0
            },
            {
                "type": "Surge_Protector",
                "rating": "Type 2",
                "quantity": 10,
                "unit_cost": 3500.0
            },
            {
                "type": "ACDB",
                "rating": "110kW",
                "quantity": 5,
                "unit_cost": 25000.0
            }
        ],
        "earthing": {
            "electrode_type": "GI",
            "quantity": 100,
            "unit_cost": 500.0,
            "conductor_size": "50 sq mm",
            "conductor_length": 3000
        },
        "monitoring": {
            "type": "SCADA",
            "features": ["Real-time monitoring", "Data logging", "Alerts"],
            "cost": 150000
        }
    }


@pytest.fixture
def sample_cad_layout():
    """Sample CAD layout data."""
    return {
        "site_id": "TEST-001",
        "layout_version": "1.0",
        "total_area": 10000.0,  # m²
        "usable_area": 8000.0,  # m²
        "panel_arrays": [
            {
                "array_id": "A1",
                "num_panels": 300,
                "rows": 15,
                "columns": 20,
                "row_spacing": 2.0,  # meters
                "tilt_angle": 20.0,
                "azimuth": 180.0,
                "area": 777.0  # m²
            },
            {
                "array_id": "A2",
                "num_panels": 300,
                "rows": 15,
                "columns": 20,
                "row_spacing": 2.0,
                "tilt_angle": 20.0,
                "azimuth": 180.0,
                "area": 777.0
            }
        ],
        "inverter_locations": [
            {"inverter_id": "INV1", "x": 50.0, "y": 50.0},
            {"inverter_id": "INV2", "x": 150.0, "y": 50.0}
        ],
        "cable_routes": [
            {
                "from": "A1",
                "to": "INV1",
                "length": 120.0,
                "type": "DC"
            }
        ]
    }


@pytest.fixture
def mock_database_connection(monkeypatch):
    """Mock database connection for testing."""
    class MockDB:
        def __init__(self):
            self.data = {}
            self.connected = True

        def connect(self):
            self.connected = True
            return self

        def disconnect(self):
            self.connected = False

        def insert(self, table, data):
            if table not in self.data:
                self.data[table] = []
            self.data[table].append(data)
            return len(self.data[table]) - 1

        def query(self, table, conditions=None):
            if table not in self.data:
                return []
            return self.data[table]

        def update(self, table, id, data):
            if table in self.data and id < len(self.data[table]):
                self.data[table][id].update(data)
                return True
            return False

        def delete(self, table, id):
            if table in self.data and id < len(self.data[table]):
                self.data[table].pop(id)
                return True
            return False

    return MockDB()


@pytest.fixture
def mock_weather_api(monkeypatch):
    """Mock weather API responses."""
    class MockWeatherAPI:
        def __init__(self):
            self.api_calls = []

        def get_solar_data(self, lat, lon, start_date=None, end_date=None):
            self.api_calls.append({
                "method": "get_solar_data",
                "lat": lat,
                "lon": lon,
                "start_date": start_date,
                "end_date": end_date
            })
            return {
                "ghi": 1800.0,
                "dni": 1600.0,
                "dhi": 800.0,
                "temperature": 25.0
            }

        def get_weather_forecast(self, lat, lon, days=7):
            self.api_calls.append({
                "method": "get_weather_forecast",
                "lat": lat,
                "lon": lon,
                "days": days
            })
            return {
                "forecast": [
                    {"date": f"2024-01-{i:02d}", "ghi": 5.0 + i * 0.1}
                    for i in range(1, days + 1)
                ]
            }

    return MockWeatherAPI()


@pytest.fixture
def performance_benchmark():
    """Performance benchmarking fixture."""
    import time

    class PerformanceBenchmark:
        def __init__(self):
            self.start_time = None
            self.end_time = None
            self.duration = None

        def start(self):
            self.start_time = time.time()

        def stop(self):
            self.end_time = time.time()
            self.duration = self.end_time - self.start_time
            return self.duration

        def assert_duration_less_than(self, max_duration):
            assert self.duration is not None, "Benchmark not stopped"
            assert self.duration < max_duration, \
                f"Duration {self.duration:.3f}s exceeds max {max_duration}s"

    return PerformanceBenchmark()


# Pytest configuration hooks
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "unit: Unit tests for individual functions/classes"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests for multiple modules"
    )
    config.addinivalue_line(
        "markers", "validation: Validation tests against benchmarks"
    )
    config.addinivalue_line(
        "markers", "performance: Performance and load tests"
    )
    config.addinivalue_line(
        "markers", "slow: Tests that take significant time to run"
    )
    config.addinivalue_line(
        "markers", "api: Tests requiring external API access"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test items during collection."""
    for item in items:
        # Auto-mark tests based on file location
        if "test_integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "performance" in str(item.fspath):
            item.add_marker(pytest.mark.performance)

        # Auto-mark slow tests
        if "slow" in item.keywords or "performance" in item.keywords:
            item.add_marker(pytest.mark.slow)
