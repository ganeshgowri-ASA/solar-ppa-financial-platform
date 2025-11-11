# API Modules Overview

Comprehensive reference for all Solar PPA Financial Platform modules.

## Module Structure

The platform is organized into the following main modules:

```
src/
├── modules/
│   ├── geospatial/      # Geographic analysis and mapping
│   ├── solar/           # Solar resource and production calculations
│   ├── financial/       # Financial modeling and analysis
│   ├── weather/         # Weather data integration
│   ├── cad/            # CAD and layout design
│   └── risk/           # Risk assessment
├── database/           # Database models and operations
├── utils/             # Utility functions
└── config/            # Configuration management
```

## Core Modules

### Geospatial Module

Location-based analysis and mapping functionality.

**Key Components:**
- `location.py` - Geocoding and coordinate handling
- `boundary.py` - Site boundary definition and analysis
- `terrain.py` - Terrain analysis and elevation processing
- `mapping.py` - Interactive map generation

[View Geospatial API →](geospatial.md)

### Solar Module

Solar resource assessment and energy production modeling.

**Key Components:**
- `resource.py` - Solar resource data fetching
- `production.py` - Energy production calculations
- `shadow.py` - Shadow analysis and shading losses
- `optimization.py` - System optimization algorithms

[View Solar API →](solar.md)

### Financial Module

Complete financial analysis and PPA modeling.

**Key Components:**
- `costs.py` - CAPEX and OPEX calculations
- `ppa.py` - PPA contract modeling
- `cashflow.py` - Cash flow analysis
- `metrics.py` - Financial metrics (NPV, IRR, LCOE)

[View Financial API →](financial.md)

### Weather Module

Multi-source weather data integration.

**Key Components:**
- `api_client.py` - Universal weather API client
- `nrel.py` - NREL API integration
- `nasa.py` - NASA POWER API integration
- `processors.py` - Weather data processing

[View Weather API →](weather.md)

### CAD Module

AutoCAD integration and layout design.

**Key Components:**
- `layout.py` - Automated layout generation
- `string_config.py` - String configuration optimization
- `export.py` - Export to CAD formats

[View CAD API →](cad.md)

## Database Module

Data persistence and ORM models.

**Key Components:**
- `models.py` - SQLAlchemy ORM models
- `repository.py` - Data access layer
- `migrations/` - Alembic database migrations

[View Database API →](database.md)

## Utilities Module

Helper functions and common utilities.

**Key Components:**
- `validators.py` - Input validation functions
- `converters.py` - Unit conversion utilities
- `exceptions.py` - Custom exception classes
- `logging.py` - Logging configuration

[View Utilities API →](utilities.md)

## REST API

Programmatic access to platform functionality.

**Endpoints:**
- `/api/v1/projects` - Project management
- `/api/v1/site` - Site analysis
- `/api/v1/solar` - Solar calculations
- `/api/v1/financial` - Financial modeling

[View REST API Documentation →](rest_api.md)

## Usage Examples

### Basic Solar Analysis

```python
from src.modules.solar import calculate_energy_production
from src.modules.weather import fetch_solar_resource

# Fetch weather data
resource = fetch_solar_resource(
    latitude=33.4484,
    longitude=-112.0740,
    source="nrel"
)

# Calculate production
from src.modules.solar.models import SystemParameters

system = SystemParameters(
    capacity_kw=1000,
    tilt=30,
    azimuth=180
)

results = calculate_energy_production(
    system=system,
    resource=resource,
    latitude=33.4484,
    longitude=-112.0740
)

print(f"Annual Production: {results.annual_kwh:,.0f} kWh")
print(f"Specific Yield: {results.specific_yield:.0f} kWh/kWp")
```

### Financial Analysis

```python
from src.modules.financial import calculate_project_financials
from src.modules.financial.models import PPAParameters

# Define PPA terms
ppa = PPAParameters(
    rate_year1_usd_per_kwh=0.08,
    escalation_rate=0.025,
    contract_years=25
)

# Calculate financials
financial_results = calculate_project_financials(
    capex=capex_breakdown,
    opex=opex_breakdown,
    ppa=ppa,
    production_kwh=annual_production
)

print(f"NPV: ${financial_results.npv_usd:,.0f}")
print(f"IRR: {financial_results.irr:.2%}")
```

## Type Hints

All modules use Python type hints for better IDE support and type checking:

```python
from typing import List, Dict, Optional
from pydantic import BaseModel

def analyze_site(
    latitude: float,
    longitude: float,
    capacity_kw: float
) -> Dict[str, Any]:
    """Type-hinted function signature."""
    pass
```

## Pydantic Models

All data structures use Pydantic for validation:

```python
from pydantic import BaseModel, Field

class Location(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    address: Optional[str] = None
```

## Error Handling

Consistent error handling across all modules:

```python
from src.utils.exceptions import (
    ValidationError,
    APIError,
    CalculationError
)

try:
    result = calculation()
except ValidationError as e:
    # Handle validation errors
    pass
except APIError as e:
    # Handle API errors
    pass
```

## Testing

All modules include comprehensive test coverage:

```python
import pytest
from src.modules.solar import calculate_production

def test_production_calculation():
    """Test energy production calculation."""
    result = calculate_production(...)
    assert result.annual_kwh > 0
```

## Documentation Standards

All public functions include Google-style docstrings:

```python
def calculate_irradiance(ghi: float, dni: float, dhi: float) -> float:
    """
    Calculate plane-of-array irradiance.

    Args:
        ghi: Global Horizontal Irradiance (W/m²)
        dni: Direct Normal Irradiance (W/m²)
        dhi: Diffuse Horizontal Irradiance (W/m²)

    Returns:
        float: Plane-of-array irradiance (W/m²)

    Raises:
        ValueError: If input values are negative

    Example:
        >>> poa = calculate_irradiance(800, 900, 100)
        >>> print(poa)
        850.5
    """
    pass
```

## See Also

- [Complete API Documentation](../API_DOCUMENTATION.md)
- [Architecture Documentation](../ARCHITECTURE.md)
- [User Guide](../USER_GUIDE.md)

---

For detailed API reference for each module, see the individual module documentation pages.
