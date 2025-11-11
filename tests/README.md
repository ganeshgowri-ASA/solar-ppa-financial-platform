# Solar PPA Financial Platform - Test Suite

Comprehensive testing and validation suite for the solar PPA financial platform.

## Overview

This test suite provides comprehensive coverage of all platform modules including:

- **Unit Tests**: Individual function and class testing
- **Integration Tests**: Multi-module workflow testing
- **Validation Tests**: Accuracy verification against benchmarks
- **Performance Tests**: Speed and efficiency testing

## Test Structure

```
tests/
├── __init__.py                 # Test package initialization
├── conftest.py                 # Shared fixtures and configuration
├── test_data/                  # Test data files
│   └── sample_inputs.json      # Sample project data and benchmarks
├── test_site_survey.py         # Site survey module tests
├── test_shadow_analysis.py     # Shadow analysis tests
├── test_risk_assessment.py     # Risk assessment tests
├── test_weather_integration.py # Weather API integration tests
├── test_solar_potential.py     # Solar generation calculation tests
├── test_cad_integration.py     # CAD layout design tests
├── test_bos_selection.py       # BOS component selection tests
├── test_financial_model.py     # Financial modeling tests
├── test_database.py            # Database operations tests
└── test_integration.py         # End-to-end integration tests
```

## Running Tests

### Install Test Dependencies

```bash
pip install -r requirements-test.txt
```

### Run All Tests

```bash
pytest
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# Validation tests only
pytest -m validation

# Performance tests
pytest -m performance

# Exclude slow tests
pytest -m "not slow"

# Run tests for specific module
pytest tests/test_financial_model.py
```

### Run with Coverage

```bash
# Basic coverage report
pytest --cov

# Detailed coverage with HTML report
pytest --cov --cov-report=html

# Coverage with minimum threshold
pytest --cov --cov-fail-under=80
```

### Parallel Test Execution

```bash
# Run tests in parallel (faster)
pytest -n auto
```

## Test Markers

Tests are categorized using pytest markers:

- `@pytest.mark.unit` - Unit tests for individual functions
- `@pytest.mark.integration` - Integration tests for workflows
- `@pytest.mark.validation` - Validation against benchmarks
- `@pytest.mark.performance` - Performance and speed tests
- `@pytest.mark.slow` - Tests that take significant time
- `@pytest.mark.api` - Tests requiring external API access

## Test Coverage Goals

- **Overall Coverage**: > 80%
- **Critical Modules**: > 90%
  - Financial calculations
  - Solar generation estimation
  - Safety/risk calculations

## Key Test Files

### test_site_survey.py
Tests for site survey functionality:
- Location validation
- Area calculations
- Roof suitability assessment
- Obstacle analysis
- Grid connection evaluation

### test_shadow_analysis.py
Tests for shadow analysis:
- Sun position calculations
- Shadow length and direction
- Shading loss estimation
- Annual simulation accuracy

### test_risk_assessment.py
Tests for risk assessment:
- Natural calamity risk scoring
- Cyclone, earthquake, flood assessment
- Mitigation recommendations
- Compliance with Indian standards

### test_weather_integration.py
Tests for weather data integration:
- API integration (NSRDB, NASA POWER)
- Solar irradiance validation
- Temperature data processing
- Error handling and retries

### test_solar_potential.py
Tests for solar generation estimation:
- PV system capacity calculations
- Energy generation estimation
- Performance ratio calculations
- CUF (Capacity Utilization Factor)

### test_cad_integration.py
Tests for CAD layout design:
- Panel array layout generation
- Row spacing calculations
- Cable routing optimization
- DXF file handling

### test_bos_selection.py
Tests for BOS component selection:
- Cable sizing (DC and AC)
- Protection device selection
- Earthing system design
- Compliance with standards

### test_financial_model.py
Tests for financial modeling:
- LCOE calculations
- IRR and NPV calculations
- Debt service coverage ratio
- Cash flow projections
- Validation vs Excel templates

### test_database.py
Tests for database operations:
- CRUD operations
- Query functionality
- Transaction management
- Connection pooling
- Data integrity

### test_integration.py
End-to-end integration tests:
- Complete project workflows
- Multi-module integration
- Data flow validation
- Report generation

## Fixtures

Common test fixtures are defined in `conftest.py`:

- `sample_site_data` - Sample site survey data
- `sample_weather_data` - Sample weather/irradiance data
- `sample_solar_system` - Sample PV system configuration
- `sample_financial_inputs` - Sample financial parameters
- `mock_database_connection` - Mock database for testing
- `mock_weather_api` - Mock weather API responses
- `performance_benchmark` - Performance timing utility

## Continuous Integration

Tests run automatically on:
- Every push to main/develop branches
- Every pull request
- Daily scheduled runs (2 AM UTC)

GitHub Actions workflow: `.github/workflows/tests.yml`

## Writing New Tests

### Test Template

```python
import pytest

class TestMyFeature:
    """Tests for my feature."""

    @pytest.mark.unit
    def test_basic_functionality(self):
        """Test basic functionality."""
        result = my_function(input_data)
        assert result == expected_output

    @pytest.mark.parametrize("input,expected", [
        (1, 2),
        (2, 4),
        (3, 6),
    ])
    def test_multiple_inputs(self, input, expected):
        """Test with multiple inputs."""
        result = my_function(input)
        assert result == expected
```

### Best Practices

1. **Use descriptive test names**: `test_cable_sizing_with_voltage_drop`
2. **Use fixtures**: Leverage shared fixtures from conftest.py
3. **Parametrize tests**: Use `@pytest.mark.parametrize` for multiple cases
4. **Add docstrings**: Document what each test validates
5. **Use appropriate markers**: Mark tests with unit/integration/etc.
6. **Mock external dependencies**: Use fixtures to mock APIs, databases
7. **Test edge cases**: Include boundary conditions and error cases
8. **Keep tests independent**: Tests should not depend on each other

## Validation Benchmarks

The test suite includes validation against:

- **LCOE benchmarks**: Industry standard ranges (3-5 Rs/kWh)
- **CUF benchmarks**: Regional averages (15-19%)
- **Solar irradiance**: Location-specific GHI/DNI data
- **Cable sizing**: IEC/NEC standard calculations
- **Financial metrics**: Excel template comparisons

## Performance Benchmarks

Performance tests ensure:

- Site survey processing: < 100ms
- Shadow analysis (annual): < 500ms
- Financial calculations (25 years): < 1ms
- Database queries: < 100ms
- Complete workflow: < 1 second

## Troubleshooting

### Tests Failing

1. Check dependencies: `pip install -r requirements-test.txt`
2. Clear pytest cache: `pytest --cache-clear`
3. Run with verbose output: `pytest -vv`
4. Check specific test: `pytest tests/test_file.py::TestClass::test_method -vv`

### Coverage Too Low

1. Run coverage report: `pytest --cov --cov-report=term-missing`
2. Identify uncovered lines
3. Add tests for missing coverage

### Slow Tests

1. Profile tests: `pytest --durations=10`
2. Run only fast tests: `pytest -m "not slow"`
3. Use parallel execution: `pytest -n auto`

## Resources

- [pytest documentation](https://docs.pytest.org/)
- [pytest-cov documentation](https://pytest-cov.readthedocs.io/)
- [hypothesis documentation](https://hypothesis.readthedocs.io/)

## Contributing

When adding new features:

1. Write tests first (TDD approach)
2. Ensure tests pass: `pytest`
3. Check coverage: `pytest --cov --cov-fail-under=80`
4. Run code quality checks: `flake8`, `black`, `isort`
5. Update this README if adding new test categories

## Contact

For questions about the test suite, please contact the development team.
