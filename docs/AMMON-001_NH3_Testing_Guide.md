# AMMON-001 NH₃ Exposure Testing System

## Overview

The AMMON-001 NH₃ Exposure Testing System is a comprehensive quality assurance module for tracking ammonia corrosion testing of photovoltaic (PV) modules according to IEC 62716 international standards. This system provides end-to-end management of NH₃ exposure testing, from test session setup through final compliance reporting.

## Features

### Core Functionality

- **Test Session Management**: Create and manage multiple test sessions with full traceability
- **Module Sample Tracking**: Track individual PV modules through the testing process
- **NH₃ Exposure Cycle Recording**: Record detailed exposure conditions for each test cycle
- **Measurement Data Entry**: Capture electrical performance measurements at regular intervals
- **Automated Degradation Analysis**: Calculate degradation percentages for Voc, Isc, Pmax, and Fill Factor
- **Compliance Validation**: Automatic validation against IEC 62716 pass/fail criteria
- **Quality Assurance Logging**: Complete audit trail of all data entries and modifications
- **Interactive Visualizations**: Real-time graphs and charts for trend analysis
- **Compliance Reporting**: Generate comprehensive reports in JSON format

### Integration

- **Risk Assessment Integration**: Module quality risk assessment based on NH₃ test results
- **Database Persistence**: SQLite-based storage for long-term data retention
- **Modular Architecture**: Clean separation of concerns with reusable components

## IEC 62716 Standard Compliance

### Test Requirements

The system enforces the following IEC 62716:2013 requirements:

| Parameter | Target Value | Tolerance | Acceptable Range |
|-----------|--------------|-----------|------------------|
| NH₃ Concentration | 500 ppm | ±50 ppm | 450-550 ppm |
| Temperature | 50°C | ±2°C | 48-52°C |
| Relative Humidity | 85% | ±5% | 80-90% |
| Total Exposure | 768 hours (32 days) | Minimum | ≥768 hours |
| Cycle Duration | 24 hours | Typical | Variable |

### Pass/Fail Criteria

A module **passes** NH₃ corrosion testing if:

1. **Power Degradation** ≤ 5.0%
2. **Voc Degradation** ≤ 5.0%
3. **Isc Degradation** ≤ 5.0%
4. **Fill Factor Degradation** ≤ 5.0%
5. **No Critical Visual Defects**:
   - No corrosion
   - No delamination
   - No cell cracks
   - No junction box failure
   - No frame degradation

## System Architecture

### Component Structure

```
solar-ppa-financial-platform/
├── data/
│   └── nh3_tests.db                    # SQLite database
├── pages/
│   └── 9_Module_Testing.py             # Streamlit UI
├── utils/
│   ├── config.py                       # IEC 62716 constants
│   ├── database_manager.py             # Database operations
│   ├── iec_62716_testing.py           # Testing calculations
│   └── risk_assessment.py              # Risk integration
└── tests/
    ├── test_database_manager.py        # Database tests
    ├── test_iec_62716.py              # Calculation tests
    └── test_module_quality_risk.py     # Risk assessment tests
```

### Database Schema

#### Test Sessions
- `session_id`: Primary key
- `test_name`: Unique test identifier
- `test_date`: Start date
- `operator_name`: Test engineer name
- `facility_location`: Testing facility
- `standard_version`: IEC 62716 version
- `test_status`: Current status

#### Module Samples
- `sample_id`: Primary key
- `session_id`: Foreign key to test session
- `module_serial_number`: Unique module identifier
- `manufacturer`: Module manufacturer
- `technology_type`: PV technology (mono-Si, multi-Si, etc.)
- `rated_power_w`: Rated power in watts
- Initial electrical parameters (Voc, Isc, Pmax, FF)

#### NH₃ Exposure Cycles
- `cycle_id`: Primary key
- `session_id`: Foreign key to test session
- `cycle_number`: Sequential cycle number
- `nh3_concentration_ppm`: NH₃ concentration
- `temperature_c`: Chamber temperature
- `relative_humidity_percent`: RH%
- `exposure_duration_hours`: Cycle duration

#### Measurement Records
- `measurement_id`: Primary key
- `sample_id`: Foreign key to module sample
- `measurement_datetime`: Timestamp
- `measurement_type`: initial/during_exposure/post_exposure/final
- Current electrical parameters (Voc, Isc, Pmax, FF)
- `degradation_percent`: Calculated degradation

#### Test Results
- `result_id`: Primary key
- `sample_id`: Foreign key to module sample
- `session_id`: Foreign key to test session
- Final electrical parameters
- `power_degradation_percent`: Final power degradation
- `pass_fail_status`: Pass/Fail/Conditional
- `certificate_number`: Certification ID

#### QA Log
- `log_id`: Primary key
- `session_id`: Foreign key to test session
- `log_type`: Type of QA event
- `action_description`: Description of action
- `validation_status`: Valid/Warning/Error

## Usage Guide

### 1. Creating a New Test Session

Navigate to **Module Testing** → **New Test Session**

1. Enter test session information:
   - Test Name: Unique identifier
   - Operator Name: Your name
   - Testing Facility: Location
   - Test Start Date: When testing begins

2. Click **Create Test Session**

3. Session ID is assigned automatically

### 2. Adding Module Samples

Navigate to **Active Tests** → **Module Samples** tab

1. Enter module information:
   - Serial Number (required)
   - Manufacturer (required)
   - Model Number (required)
   - Technology Type (dropdown)
   - Rated Power (W)
   - Manufacturing Date

2. Enter initial electrical measurements:
   - Initial Voc (V)
   - Initial Isc (A)
   - Initial Pmax (W)
   - Fill Factor is calculated automatically

3. Perform pre-test visual inspection

4. Click **Add Sample**

### 3. Recording NH₃ Exposure Cycles

Navigate to **Active Tests** → **Exposure Cycles** tab

1. Set cycle parameters:
   - Start Date/Time
   - End Date/Time (duration calculated automatically)
   - NH₃ Concentration (ppm) - Target: 500 ppm
   - Temperature (°C) - Target: 50°C
   - Relative Humidity (%) - Target: 85%
   - Chamber Pressure (kPa)

2. Add any cycle notes

3. Click **Record Cycle**

4. System validates parameters against IEC 62716 tolerances

5. Warnings shown if out of specification

### 4. Recording Measurements

Navigate to **Data Entry** mode

1. Select module sample from dropdown

2. Enter measurement details:
   - Measurement Type (initial/during/post/final)
   - Measurement Date/Time
   - Current Voc, Isc, Pmax values

3. System automatically:
   - Calculates current fill factor
   - Computes degradation percentages
   - Compares to initial values

4. Add visual defects if observed

5. Click **Record Measurement**

### 5. Analyzing Results

Navigate to **Analysis & Reports** mode

#### Overview Tab
- View session statistics
- Monitor exposure progress
- See parameter trends across cycles

#### Degradation Analysis Tab
- Select sample for detailed analysis
- View multi-parameter degradation trends
- See projected final degradation
- Identify anomalous measurements

#### Compliance Report Tab
- View overall compliance status
- Check exposure duration compliance
- Verify test condition compliance
- See pass/fail summary
- Export report as JSON

### 6. Quality Assurance

Navigate to **QA Logs** mode

- View complete audit trail
- Filter by session
- See validation status for each entry
- Review data entry history

## API Reference

### NH3ExposureCalculator

```python
from utils.iec_62716_testing import NH3ExposureCalculator

calc = NH3ExposureCalculator()

# Calculate degradation percentage
degradation = calc.calculate_degradation_percent(
    initial_value=400.0,
    current_value=385.0
)  # Returns: 3.75

# Calculate fill factor
ff = calc.calculate_fill_factor(
    voc=40.0,
    isc=10.0,
    pmax=350.0
)  # Returns: 0.875

# Calculate total exposure hours
total_hours = calc.calculate_total_exposure_hours(cycles)

# Project final degradation
projected = calc.project_final_degradation(
    current_degradation=2.5,
    current_hours=400.0,
    target_hours=768.0
)
```

### NH3TestValidator

```python
from utils.iec_62716_testing import NH3TestValidator

validator = NH3TestValidator()

# Validate NH₃ concentration
is_valid, message = validator.validate_nh3_concentration(500.0)

# Validate temperature
is_valid, message = validator.validate_temperature(50.0)

# Validate humidity
is_valid, message = validator.validate_humidity(85.0)

# Check pass/fail criteria
status, reasons = validator.check_pass_fail_criteria(result_data)
# Returns: ('pass', []) or ('fail', ['reason1', 'reason2'])
```

### NH3DataAnalyzer

```python
from utils.iec_62716_testing import NH3DataAnalyzer

analyzer = NH3DataAnalyzer()

# Analyze degradation trend
trend = analyzer.analyze_degradation_trend(measurements)
# Returns: {'trend': 'increasing', 'slope': 0.005, 'r_squared': 0.98, ...}

# Identify anomalies
anomalies = analyzer.identify_anomalies(measurements, threshold_std_dev=2.0)

# Generate compliance report
report = analyzer.generate_compliance_report(
    session_data, cycles, samples, results
)
```

### NH3DatabaseManager

```python
from utils.database_manager import NH3DatabaseManager

db = NH3DatabaseManager()

# Create test session
session_id = db.create_test_session(session_data)

# Add module sample
sample_id = db.add_module_sample(sample_data)

# Record exposure cycle
cycle_id = db.add_exposure_cycle(cycle_data)

# Add measurement
measurement_id = db.add_measurement(measurement_data)

# Finalize test result
result_id = db.finalize_test_result(result_data)

# Log QA event
log_id = db.log_qa_event(log_data)

# Get statistics
stats = db.get_statistics()

db.close()
```

### Module Quality Risk Assessment

```python
from utils.risk_assessment import assess_module_quality_risk

risk_result = assess_module_quality_risk(
    has_nh3_testing=True,
    nh3_test_passed=True,
    power_degradation_percent=3.5,
    visual_defects_detected=False,
    module_certification_level='Premium',
    manufacturer_tier=1,
    module_age_years=2
)

print(risk_result['risk_level'])  # 'Low', 'Moderate', or 'High'
print(risk_result['risk_score'])  # 0.0 to 1.0
print(risk_result['mitigation_recommendations'])
```

## Configuration

### Customizing Test Parameters

Edit `utils/config.py` to modify default test parameters:

```python
NH3_TEST_PARAMS = {
    'standard_concentration_ppm': 500,
    'test_temperature_c': 50,
    'relative_humidity_percent': 85,
    'total_exposure_hours': 768,
    'cycle_duration_hours': 24,
    # ... more parameters
}

NH3_PASS_FAIL_CRITERIA = {
    'max_power_degradation_percent': 5.0,
    'max_voc_degradation_percent': 5.0,
    # ... more criteria
}
```

### Database Configuration

By default, the database is created at `data/nh3_tests.db`. To use a different location:

```python
db = NH3DatabaseManager(db_path="/custom/path/nh3_tests.db")
```

## Testing

### Running Unit Tests

```bash
# Run all tests
python -m unittest discover tests -v

# Run specific test module
python -m unittest tests.test_iec_62716 -v
python -m unittest tests.test_database_manager -v
python -m unittest tests.test_module_quality_risk -v
```

### Test Coverage

- **43 unit tests** covering:
  - Calculation functions (21 tests)
  - Database operations (11 tests)
  - Risk assessment (11 tests)

## Troubleshooting

### Common Issues

#### Database Locked Error
**Problem**: `sqlite3.OperationalError: database is locked`

**Solution**: Close any other connections to the database. Only one write operation at a time is allowed.

#### Validation Warnings
**Problem**: Test conditions outside IEC 62716 specification

**Solution**: Adjust chamber settings to bring parameters within tolerance. The system will flag but still record out-of-spec data.

#### Missing Dependencies
**Problem**: `ModuleNotFoundError: No module named 'numpy'`

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

## Best Practices

### Test Execution

1. **Pre-Test Preparation**:
   - Calibrate test chamber
   - Verify NH₃ gas supply
   - Perform initial module inspection
   - Record baseline measurements

2. **During Testing**:
   - Monitor chamber conditions continuously
   - Record measurements at regular intervals
   - Document any anomalies in cycle notes
   - Perform visual inspections weekly

3. **Post-Test**:
   - Complete final measurements
   - Perform thorough visual inspection
   - Generate compliance report
   - Archive test data and images

### Data Quality

- **Consistency**: Use same measurement equipment throughout test
- **Precision**: Record values to appropriate decimal places
- **Completeness**: Fill all required fields
- **Validation**: Review validation warnings promptly
- **Documentation**: Add detailed notes for any unusual observations

### Traceability

- Use unique, descriptive test names
- Include date codes in serial numbers
- Document equipment calibration dates
- Link measurement records to specific cycles
- Maintain QA log entries for all significant actions

## Reporting

### Compliance Report Structure

```json
{
  "standard": "IEC 62716:2013",
  "test_name": "Batch-2024-001",
  "overall_compliance": "compliant",
  "compliance_summary": {
    "exposure_duration": {
      "valid": true,
      "total_hours": 768.0
    },
    "test_conditions": {
      "valid": true,
      "cycles_with_issues": 0
    }
  },
  "pass_fail_summary": {
    "total_tested": 10,
    "passed": 9,
    "failed": 1,
    "pass_rate": 90.0
  }
}
```

## Support and Maintenance

### Data Backup

Regularly backup the database:

```bash
cp data/nh3_tests.db backups/nh3_tests_$(date +%Y%m%d).db
```

### Database Maintenance

```python
# Get statistics
stats = db.get_statistics()
print(f"Total sessions: {stats['total_sessions']}")
print(f"Total samples: {stats['total_samples']}")
print(f"Average degradation: {stats['avg_degradation']:.2f}%")
```

## References

- **IEC 62716:2013**: Photovoltaic (PV) modules - Ammonia (NH₃) corrosion testing
- **IEC 61215**: Terrestrial photovoltaic (PV) modules - Design qualification and type approval
- **IEC 61730**: Photovoltaic (PV) module safety qualification

## Version History

- **v1.0.0** (2024): Initial release
  - Complete IEC 62716 compliance tracking
  - Database persistence
  - Risk assessment integration
  - Comprehensive test coverage
