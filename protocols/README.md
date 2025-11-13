# DIEL-001 Dielectric Withstand Test Protocol

## Overview

The DIEL-001 Dielectric Withstand Test is a comprehensive implementation of the IEC 61215 MQT02 (Module Quality Test 02) standard for photovoltaic modules. This protocol verifies that PV modules can withstand specified high voltage stress without dielectric breakdown or excessive leakage current, ensuring electrical safety and insulation integrity.

## Standards Compliance

- **IEC 61215-1:2021** - Terrestrial photovoltaic (PV) modules - Design qualification and type approval - Part 1: Test requirements
- **IEC 61215-2:2021** - Part 2: Test procedures
- **IEC 60664-1** - Insulation coordination for equipment within low-voltage systems

## Protocol Information

- **Protocol ID**: DIEL-001
- **Protocol Name**: Dielectric Withstand Test
- **Standard**: IEC 61215 MQT02
- **Version**: 1.0.0
- **Status**: Production Ready

## Architecture

The protocol is implemented in a modular, reusable structure:

```
protocols/
├── __init__.py                    # Package initialization
├── diel_001_config.json          # JSON configuration
├── diel_001_dielectric.py        # Main protocol implementation
├── diel_001_validation.py        # Validation logic
└── README.md                     # This file

pages/
└── 9_DIEL-001_Withstand_Test.py  # Streamlit UI

tests/
├── conftest.py                   # Test fixtures
└── test_diel_001.py              # Comprehensive tests

utils/
└── config.py                     # DIEL_001_CONFIG constants
```

## Test Method

### Test Voltage Calculation

The test voltage is calculated using the formula:

```
Test Voltage = 1000V + (2 × Maximum System Voltage)
```

Example:
- System Voltage: 600V
- Test Voltage: 1000 + (2 × 600) = 2200V

### Test Sequence

1. **Pre-test Inspection** (5 minutes)
   - Visual inspection for damage or contamination
   - Verify proper test setup and grounding
   - Check environmental conditions

2. **Environmental Stabilization** (30 minutes)
   - Allow module to stabilize at test conditions
   - Temperature: 20-25°C
   - Humidity: 45-75% RH
   - Pressure: 86-106 kPa

3. **Voltage Ramp-Up** (≤10 seconds)
   - Gradually increase voltage to test level
   - Default ramp rate: 500 V/s
   - Continuous leakage current monitoring

4. **Voltage Hold** (60 seconds)
   - Maintain test voltage
   - Monitor leakage current
   - Record measurements at 1 Hz

5. **Voltage Ramp-Down** (≤10 seconds)
   - Gradually decrease voltage to zero
   - Monitor for anomalies

6. **Post-test Inspection** (5 minutes)
   - Visual inspection for arcing or damage
   - Verify module electrical parameters
   - Measure insulation resistance

### Pass/Fail Criteria

**PASS Conditions:**
- No dielectric breakdown during test
- Leakage current ≤ 50 μA throughout test
- No visible arcing or flashover
- Post-test insulation resistance ≥ 400 MΩ

**FAIL Conditions:**
- Dielectric breakdown occurs
- Leakage current exceeds 50 μA
- Visible arcing or flashover
- Module damage observed
- Post-test insulation resistance < 400 MΩ

**MARGINAL:**
- Risk score between 0.20 and 0.40
- Requires retest for confirmation

## Usage

### Python API

```python
from protocols import DIEL001Protocol

# Initialize protocol
protocol = DIEL001Protocol()

# Define module specifications
module_specs = {
    'serial_number': 'PV-2025-001',
    'model': 'ABC-400W-MONO',
    'manufacturer': 'Solar Tech Industries',
    'system_voltage': 600.0,
    'insulation_quality': 0.95,  # For simulation
    'operator': 'John Doe'
}

# Define environmental conditions
environmental_conditions = {
    'temperature': 22.5,  # °C
    'humidity': 60.0,     # %RH
    'pressure': 101.325   # kPa
}

# Run test simulation
results = protocol.run_test_simulation(
    module_specs=module_specs,
    environmental_conditions=environmental_conditions
)

# Generate HTML report
html_report = protocol.generate_test_report_html(results)

# Export data to CSV
csv_data = protocol.export_test_data_csv(results)
```

### Streamlit UI

Access the test protocol through the web interface:

1. Navigate to the "DIEL-001 Withstand Test" page
2. Complete the test setup form
3. Execute the test
4. View results and analysis
5. Download reports (HTML, CSV, JSON)

## Configuration

Configuration is managed in two locations:

### 1. JSON Configuration (`diel_001_config.json`)

Complete test protocol specification including:
- Test parameters
- Environmental conditions
- Test sequence steps
- Pass/fail criteria
- Safety requirements
- Traceability requirements
- Quality assurance rules

### 2. Python Configuration (`utils/config.py`)

Runtime configuration constants:

```python
DIEL_001_CONFIG = {
    'voltage': {
        'base_voltage': 1000,  # V
        'multiplier': 2,
        'ramp_rate': 500,  # V/s
    },
    'electrical': {
        'max_leakage_current': 50,  # μA
        'min_insulation_resistance': 400,  # MΩ
    },
    # ... additional configuration
}
```

## Validation

The protocol includes comprehensive validation at multiple levels:

### Parameter Validation

```python
from protocols.diel_001_validation import validate_test_parameters

validation_result = validate_test_parameters({
    'system_voltage': 600.0,
    'test_voltage': 2200.0,
    'test_duration': 60,
    'frequency': 60
})

if validation_result['valid']:
    print("Parameters OK")
else:
    print("Errors:", validation_result['errors'])
```

### Environmental Validation

```python
from protocols.diel_001_validation import validate_environment

env_result = validate_environment({
    'temperature': 22.5,
    'humidity': 60.0,
    'pressure': 101.325
})

print("Status:", env_result['status'])  # 'optimal', 'acceptable', or 'out_of_spec'
```

### Results Validation

```python
from protocols.diel_001_validation import validate_test_results

result = validate_test_results({
    'max_leakage_current': 20.0,
    'avg_leakage_current': 15.0,
    'breakdown_occurred': False,
    'post_test_insulation': 500.0
})

print("Test Result:", result['test_result'])  # 'PASS', 'MARGINAL', or 'FAIL'
print("Risk Score:", result['risk_score'])
print("Recommendations:", result['recommendations'])
```

## Data Traceability

The protocol ensures complete traceability by recording:

- Test date and time (ISO 8601 format)
- Module identification (serial number, model, manufacturer)
- Test equipment calibration records
- Environmental conditions
- Test parameters (voltage, duration, frequency)
- Time-series measurements (voltage, leakage current)
- Test operator identification
- Test result (PASS/FAIL/MARGINAL)
- Post-test inspection results
- Risk analysis and recommendations

All data is stored in structured JSON format with:
- Complete audit trail
- Timestamp for each measurement
- Validation status for all inputs
- QA verification flags

## Quality Assurance

### Equipment Requirements

- Calibrated high voltage test equipment (±2% accuracy)
- NIST traceable calibration
- Annual calibration frequency
- Ground fault protection
- Emergency shutdown capability

### Test Repeatability

- Minimum 3 tests required for QA verification
- Maximum variance: 5% between tests
- Statistical analysis of results
- Automatic outlier detection

### Safety Requirements

**Personnel:**
- Qualified electrical personnel only
- High voltage safety training required
- PPE: Insulated gloves, safety glasses, non-conductive footwear

**Equipment:**
- Proper grounding of test setup
- Ground fault protection active
- Emergency shutdown accessible

**Area:**
- Restricted access during test
- High voltage warning signs posted
- Adequate clearances maintained
- Fire extinguisher accessible

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest tests/test_diel_001.py -v

# Run with coverage
pytest tests/test_diel_001.py --cov=protocols --cov-report=html

# Run specific test class
pytest tests/test_diel_001.py::TestDIEL001Protocol -v

# Run specific test
pytest tests/test_diel_001.py::TestDIEL001Protocol::test_calculate_test_voltage_standard -v
```

Test coverage includes:
- Protocol initialization
- Voltage calculation
- Voltage profile generation
- Leakage current simulation
- Complete test execution
- Result validation
- Report generation
- Edge cases and boundary conditions

## Integration

### Adding New Test Protocols

To add additional test protocols (e.g., DIEL-002, THERM-001):

1. Create protocol module: `protocols/new_protocol.py`
2. Add validation: `protocols/new_protocol_validation.py`
3. Create configuration: `protocols/new_protocol_config.json`
4. Update `utils/config.py` with constants
5. Create UI page: `pages/N_New_Protocol.py`
6. Add tests: `tests/test_new_protocol.py`
7. Update documentation

### API Integration

Results can be exported for integration with other systems:

```python
# JSON export (complete results)
import json
json_data = json.dumps(results, indent=2, default=str)

# CSV export (time-series data)
csv_data = protocol.export_test_data_csv(results)

# HTML report (human-readable)
html_report = protocol.generate_test_report_html(results)
```

## Risk Scoring

Risk scores are calculated based on:

- **Leakage Current Ratio** (60% weight)
  - Ratio of measured to maximum allowed leakage current

- **Insulation Resistance Ratio** (40% weight)
  - Ratio of minimum required to measured insulation resistance

**Risk Levels:**
- **0.0 - 0.2**: Pass - Excellent (Green)
- **0.2 - 0.4**: Pass - Marginal (Yellow)
- **0.4 - 0.6**: Warning - Retest (Orange)
- **0.6 - 1.0**: Fail (Red)

## Limitations

### Simulation Mode

This implementation includes a simulation mode for demonstration and development:

- Simulates voltage application and leakage current measurement
- Uses configurable insulation quality parameter (0-1)
- Adds realistic noise and transient effects
- **NOT suitable for actual safety certification**

### Real Implementation Requirements

For actual module testing, replace simulation with:

1. Interface to real high voltage test equipment
2. Actual voltage measurement system
3. Real leakage current measurement (μA precision)
4. Hardware interlock systems
5. Calibrated measurement devices
6. Data acquisition hardware

## Maintenance

### Configuration Updates

Update test parameters in `utils/config.py`:

```python
DIEL_001_CONFIG['electrical']['max_leakage_current'] = 45  # New limit
```

### Adding Test Variants

Create configuration variants for different module types:

```python
DIEL_001_CONFIG_VARIANTS = {
    'standard': DIEL_001_CONFIG,
    'high_voltage': {
        **DIEL_001_CONFIG,
        'voltage': {
            **DIEL_001_CONFIG['voltage'],
            'multiplier': 3  # Higher multiplier for HV modules
        }
    }
}
```

## Support

For questions, issues, or contributions:

- Review test results and validation messages
- Check configuration in `diel_001_config.json`
- Run test suite to verify functionality
- Consult IEC 61215 standard documentation

## Version History

**Version 1.0.0** (2025-01-13)
- Initial implementation
- IEC 61215 MQT02 compliance
- Complete test sequence
- Validation framework
- Streamlit UI
- HTML/CSV/JSON export
- Comprehensive test suite
- Full documentation

## License

Copyright © 2025 Solar PPA Financial Platform

## References

1. IEC 61215-1:2021 - Terrestrial photovoltaic (PV) modules - Design qualification and type approval - Part 1: Test requirements
2. IEC 61215-2:2021 - Part 2: Test procedures
3. IEC 60664-1 - Insulation coordination for equipment within low-voltage systems
4. IEEE 1547 - Standard for Interconnection and Interoperability of Distributed Energy Resources
