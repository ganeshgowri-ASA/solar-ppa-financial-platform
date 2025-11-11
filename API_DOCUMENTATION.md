# API Documentation

Complete API reference for the Solar PPA Financial Platform modules and functions.

## Table of Contents

1. [Overview](#overview)
2. [Core Modules](#core-modules)
3. [Geospatial Module](#geospatial-module)
4. [Solar Module](#solar-module)
5. [Financial Module](#financial-module)
6. [Weather Module](#weather-module)
7. [CAD Module](#cad-module)
8. [Database Module](#database-module)
9. [Utilities](#utilities)
10. [REST API](#rest-api)

## Overview

The Solar PPA Financial Platform is organized into modular components, each handling specific aspects of solar project analysis. All modules follow consistent patterns for initialization, data processing, and error handling.

### Module Structure

```
src/
├── modules/
│   ├── geospatial/      # Geographic analysis
│   ├── solar/           # Solar calculations
│   ├── financial/       # Financial modeling
│   ├── weather/         # Weather data
│   └── cad/            # CAD operations
├── database/           # Data persistence
├── utils/             # Helper functions
└── config/            # Configuration
```

### Common Patterns

All modules follow these conventions:

```python
from typing import Dict, List, Optional
from pydantic import BaseModel, Field

# All inputs/outputs use Pydantic models for validation
class InputModel(BaseModel):
    """Input parameters with validation."""
    parameter: float = Field(..., gt=0, description="Parameter description")

class OutputModel(BaseModel):
    """Output results with metadata."""
    result: float
    metadata: Dict[str, str]

# Functions include comprehensive docstrings
def process_data(
    input_data: InputModel,
    options: Optional[Dict] = None
) -> OutputModel:
    """
    Process input data and return results.

    Args:
        input_data: Validated input parameters
        options: Optional processing options

    Returns:
        OutputModel: Processing results with metadata

    Raises:
        ValueError: If input data is invalid
        ProcessingError: If processing fails

    Example:
        >>> input_data = InputModel(parameter=100)
        >>> result = process_data(input_data)
        >>> print(result.result)
        123.45
    """
    pass
```

## Core Modules

### Application Entry Point

**File**: `src/app.py`

```python
"""Main Streamlit application entry point."""

import streamlit as st
from src.modules import geospatial, solar, financial
from src.config import settings

def main() -> None:
    """
    Main application function.

    Initializes the Streamlit app and sets up navigation.
    """
    st.set_page_config(
        page_title="Solar PPA Financial Platform",
        page_icon="☀️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Initialize session state
    if 'project' not in st.session_state:
        st.session_state.project = {}

    # Navigation
    page = st.sidebar.selectbox(
        "Navigation",
        ["Home", "Site Survey", "Solar Analysis", "Financial Analysis"]
    )

    # Route to appropriate page
    if page == "Home":
        show_home_page()
    elif page == "Site Survey":
        geospatial.show_site_survey()
    # ... etc

if __name__ == "__main__":
    main()
```

### Configuration Module

**File**: `src/config/settings.py`

```python
"""Application configuration using Pydantic Settings."""

from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Attributes:
        app_name: Application name
        debug: Debug mode flag
        database_url: Database connection string
        nrel_api_key: NREL API key
        openweather_api_key: OpenWeather API key
    """

    app_name: str = "Solar PPA Platform"
    debug: bool = False
    environment: str = "production"

    # Database
    database_url: str = "sqlite:///./solar_ppa.db"

    # API Keys
    nrel_api_key: Optional[str] = None
    openweather_api_key: Optional[str] = None
    visual_crossing_api_key: Optional[str] = None
    solcast_api_key: Optional[str] = None
    mapbox_api_key: Optional[str] = None

    # Solar defaults
    default_panel_efficiency: float = 0.20
    default_system_losses: float = 0.14
    default_degradation_rate: float = 0.005

    # Financial defaults
    default_discount_rate: float = 0.08
    default_ppa_duration_years: int = 25

    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
settings = Settings()
```

## Geospatial Module

### Location Handler

**File**: `src/modules/geospatial/location.py`

```python
"""Location and geocoding operations."""

from typing import Tuple, Optional, Dict
from pydantic import BaseModel, Field, validator
import geopandas as gpd
from shapely.geometry import Point, Polygon

class Location(BaseModel):
    """
    Geographic location representation.

    Attributes:
        latitude: Latitude in decimal degrees (-90 to 90)
        longitude: Longitude in decimal degrees (-180 to 180)
        address: Optional human-readable address
        elevation: Elevation in meters (optional)
    """

    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    address: Optional[str] = None
    elevation: Optional[float] = None

    @validator('latitude')
    def validate_latitude(cls, v: float) -> float:
        """Validate latitude is in valid range."""
        if not -90 <= v <= 90:
            raise ValueError("Latitude must be between -90 and 90")
        return v

def geocode_address(address: str) -> Location:
    """
    Convert address to coordinates using geocoding service.

    Args:
        address: Human-readable address string

    Returns:
        Location: Geographic coordinates and metadata

    Raises:
        GeocodeError: If address cannot be geocoded

    Example:
        >>> location = geocode_address("Phoenix, AZ")
        >>> print(f"{location.latitude}, {location.longitude}")
        33.4484, -112.0740
    """
    pass

def reverse_geocode(latitude: float, longitude: float) -> str:
    """
    Convert coordinates to human-readable address.

    Args:
        latitude: Latitude in decimal degrees
        longitude: Longitude in decimal degrees

    Returns:
        str: Human-readable address

    Example:
        >>> address = reverse_geocode(33.4484, -112.0740)
        >>> print(address)
        "Phoenix, Maricopa County, Arizona, USA"
    """
    pass

def calculate_distance(
    point1: Tuple[float, float],
    point2: Tuple[float, float],
    unit: str = "km"
) -> float:
    """
    Calculate great circle distance between two points.

    Args:
        point1: (latitude, longitude) tuple
        point2: (latitude, longitude) tuple
        unit: Distance unit ('km', 'mi', 'm')

    Returns:
        float: Distance in specified units

    Example:
        >>> dist = calculate_distance((33.4484, -112.0740), (34.0522, -118.2437))
        >>> print(f"{dist:.2f} km")
        478.52 km
    """
    pass
```

### Site Boundary

**File**: `src/modules/geospatial/boundary.py`

```python
"""Site boundary definition and analysis."""

from typing import List, Tuple, Dict
from pydantic import BaseModel
from shapely.geometry import Polygon
import geopandas as gpd

class SiteBoundary(BaseModel):
    """
    Site boundary polygon with analysis methods.

    Attributes:
        coordinates: List of (lat, lon) tuples defining boundary
        area_m2: Area in square meters
        perimeter_m: Perimeter in meters
        centroid: Center point (lat, lon)
    """

    coordinates: List[Tuple[float, float]]
    area_m2: float
    perimeter_m: float
    centroid: Tuple[float, float]

    class Config:
        arbitrary_types_allowed = True

def create_boundary_from_points(
    points: List[Tuple[float, float]]
) -> SiteBoundary:
    """
    Create site boundary from list of coordinate points.

    Args:
        points: List of (latitude, longitude) tuples

    Returns:
        SiteBoundary: Analyzed boundary object

    Raises:
        ValueError: If fewer than 3 points provided
        GeometryError: If points don't form valid polygon

    Example:
        >>> points = [(33.0, -112.0), (33.0, -112.1), (33.1, -112.1)]
        >>> boundary = create_boundary_from_points(points)
        >>> print(f"Area: {boundary.area_m2:.2f} m²")
        Area: 123456.78 m²
    """
    pass

def calculate_usable_area(
    boundary: SiteBoundary,
    setback_m: float = 15.0,
    exclude_zones: Optional[List[Polygon]] = None
) -> float:
    """
    Calculate usable area accounting for setbacks and exclusions.

    Args:
        boundary: Site boundary object
        setback_m: Setback distance from boundary in meters
        exclude_zones: List of polygons to exclude (optional)

    Returns:
        float: Usable area in square meters

    Example:
        >>> usable = calculate_usable_area(boundary, setback_m=20)
        >>> print(f"Usable: {usable:.2f} m² ({usable/boundary.area_m2*100:.1f}%)")
        Usable: 110000.00 m² (89.2%)
    """
    pass
```

### Terrain Analysis

**File**: `src/modules/geospatial/terrain.py`

```python
"""Terrain analysis and elevation processing."""

from typing import Dict, List
import numpy as np
from pydantic import BaseModel

class TerrainAnalysis(BaseModel):
    """
    Terrain analysis results.

    Attributes:
        elevation_min: Minimum elevation (m)
        elevation_max: Maximum elevation (m)
        elevation_mean: Mean elevation (m)
        slope_mean: Average slope (degrees)
        slope_max: Maximum slope (degrees)
        aspect_predominant: Predominant aspect direction
        roughness: Terrain roughness index
    """

    elevation_min: float
    elevation_max: float
    elevation_mean: float
    slope_mean: float
    slope_max: float
    aspect_predominant: str
    roughness: float

def analyze_terrain(
    boundary: 'SiteBoundary',
    resolution_m: float = 10.0
) -> TerrainAnalysis:
    """
    Perform comprehensive terrain analysis for site.

    Args:
        boundary: Site boundary object
        resolution_m: DEM resolution in meters

    Returns:
        TerrainAnalysis: Complete terrain analysis results

    Example:
        >>> terrain = analyze_terrain(boundary)
        >>> print(f"Slope: {terrain.slope_mean:.1f}°")
        Slope: 2.3°
    """
    pass

def calculate_grading_volume(
    terrain: TerrainAnalysis,
    target_elevation: float
) -> Dict[str, float]:
    """
    Calculate cut and fill volumes for site grading.

    Args:
        terrain: Terrain analysis results
        target_elevation: Desired final elevation

    Returns:
        dict: {'cut_m3': float, 'fill_m3': float, 'net_m3': float}

    Example:
        >>> volumes = calculate_grading_volume(terrain, target_elevation=100.0)
        >>> print(f"Net volume: {volumes['net_m3']:.0f} m³")
        Net volume: 1234 m³
    """
    pass
```

## Solar Module

### Solar Resource

**File**: `src/modules/solar/resource.py`

```python
"""Solar resource assessment and calculations."""

from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd
from pydantic import BaseModel
import pvlib

class SolarResource(BaseModel):
    """
    Solar resource data for a location.

    Attributes:
        ghi: Global Horizontal Irradiance (W/m²)
        dni: Direct Normal Irradiance (W/m²)
        dhi: Diffuse Horizontal Irradiance (W/m²)
        temperature: Ambient temperature (°C)
        wind_speed: Wind speed (m/s)
        timestamps: Datetime index for data
    """

    ghi: List[float]
    dni: List[float]
    dhi: List[float]
    temperature: List[float]
    wind_speed: List[float]

    class Config:
        arbitrary_types_allowed = True

def fetch_solar_resource(
    latitude: float,
    longitude: float,
    year: Optional[int] = None,
    source: str = "nrel"
) -> SolarResource:
    """
    Fetch solar resource data from specified source.

    Args:
        latitude: Site latitude
        longitude: Site longitude
        year: Specific year or None for TMY
        source: Data source ('nrel', 'nasa', 'visual_crossing')

    Returns:
        SolarResource: Hourly solar resource data

    Raises:
        APIError: If API request fails
        DataError: If data is incomplete

    Example:
        >>> resource = fetch_solar_resource(33.4484, -112.0740)
        >>> annual_ghi = sum(resource.ghi)
        >>> print(f"Annual GHI: {annual_ghi:.0f} Wh/m²")
        Annual GHI: 2150000 Wh/m²
    """
    pass

def calculate_poa_irradiance(
    resource: SolarResource,
    latitude: float,
    tilt: float,
    azimuth: float,
    albedo: float = 0.2
) -> pd.Series:
    """
    Calculate plane-of-array irradiance from GHI/DNI/DHI.

    Args:
        resource: Solar resource data
        latitude: Site latitude
        tilt: Array tilt angle (degrees from horizontal)
        azimuth: Array azimuth (degrees, 180=south)
        albedo: Ground reflectance (0-1)

    Returns:
        pd.Series: Plane-of-array irradiance (W/m²)

    Example:
        >>> poa = calculate_poa_irradiance(resource, 33.4, 30, 180)
        >>> print(f"Annual POA: {poa.sum():.0f} Wh/m²")
        Annual POA: 2350000 Wh/m²
    """
    pass
```

### Energy Production

**File**: `src/modules/solar/production.py`

```python
"""Solar energy production modeling."""

from typing import Dict
from pydantic import BaseModel, Field
import pandas as pd

class SystemParameters(BaseModel):
    """
    PV system parameters.

    Attributes:
        capacity_kw: System DC capacity (kWp)
        module_power_w: Module rated power (W)
        module_efficiency: Module efficiency (0-1)
        inverter_efficiency: Inverter efficiency (0-1)
        system_losses: Total system losses (0-1)
        tilt: Array tilt angle (degrees)
        azimuth: Array azimuth (degrees)
        temperature_coefficient: Power temperature coefficient (%/°C)
        degradation_rate: Annual degradation rate (0-1)
    """

    capacity_kw: float = Field(..., gt=0)
    module_power_w: float = Field(default=450, gt=0)
    module_efficiency: float = Field(default=0.20, gt=0, le=1)
    inverter_efficiency: float = Field(default=0.98, gt=0, le=1)
    system_losses: float = Field(default=0.14, ge=0, le=1)
    tilt: float = Field(default=30, ge=0, le=90)
    azimuth: float = Field(default=180, ge=0, le=360)
    temperature_coefficient: float = Field(default=-0.0035)
    degradation_rate: float = Field(default=0.005, ge=0, le=0.02)

class ProductionResults(BaseModel):
    """
    Energy production modeling results.

    Attributes:
        annual_kwh: First year annual production (kWh)
        specific_yield: Specific yield (kWh/kWp)
        capacity_factor: Capacity factor (0-1)
        performance_ratio: Performance ratio (0-1)
        monthly_kwh: Monthly production values
        hourly_kw: Hourly power output
        lifetime_kwh: 25-year production with degradation
    """

    annual_kwh: float
    specific_yield: float
    capacity_factor: float
    performance_ratio: float
    monthly_kwh: Dict[int, float]

    class Config:
        arbitrary_types_allowed = True

def calculate_energy_production(
    system: SystemParameters,
    resource: 'SolarResource',
    latitude: float,
    longitude: float
) -> ProductionResults:
    """
    Calculate detailed energy production for PV system.

    Args:
        system: PV system parameters
        resource: Solar resource data
        latitude: Site latitude
        longitude: Site longitude

    Returns:
        ProductionResults: Complete production analysis

    Example:
        >>> system = SystemParameters(capacity_kw=1000)
        >>> results = calculate_energy_production(system, resource, 33.4, -112.0)
        >>> print(f"Annual: {results.annual_kwh:.0f} kWh")
        >>> print(f"Specific Yield: {results.specific_yield:.0f} kWh/kWp")
        Annual: 1650000 kWh
        Specific Yield: 1650 kWh/kWp
    """
    pass

def calculate_lifetime_production(
    annual_year1_kwh: float,
    degradation_rate: float,
    years: int = 25
) -> Dict[int, float]:
    """
    Calculate production for each year accounting for degradation.

    Args:
        annual_year1_kwh: First year annual production
        degradation_rate: Annual degradation rate (e.g., 0.005 for 0.5%)
        years: Project lifetime in years

    Returns:
        dict: {year: production_kwh}

    Example:
        >>> lifetime = calculate_lifetime_production(1650000, 0.005, 25)
        >>> total = sum(lifetime.values())
        >>> print(f"25-year total: {total/1e6:.1f} GWh")
        25-year total: 38.5 GWh
    """
    pass
```

### Shadow Analysis

**File**: `src/modules/solar/shadow.py`

```python
"""Shadow analysis and shading loss calculations."""

from typing import List, Dict, Tuple
from pydantic import BaseModel
import numpy as np

class Obstruction(BaseModel):
    """
    Obstruction object for shadow analysis.

    Attributes:
        location: (latitude, longitude) of obstruction
        height_m: Height in meters
        width_m: Width in meters (for buildings)
        depth_m: Depth in meters (for buildings)
        type: Obstruction type ('tree', 'building', 'terrain')
    """

    location: Tuple[float, float]
    height_m: float
    width_m: float
    depth_m: float = 0
    type: str

class ShadingAnalysis(BaseModel):
    """
    Shading analysis results.

    Attributes:
        annual_shading_loss_pct: Annual shading loss percentage
        monthly_shading_pct: Monthly shading percentages
        shading_matrix: Hourly shading impact matrix
        worst_affected_areas: Areas with highest shading
        mitigation_recommendations: Suggested mitigations
    """

    annual_shading_loss_pct: float
    monthly_shading_pct: Dict[int, float]
    worst_affected_areas: List[Dict]
    mitigation_recommendations: List[str]

def analyze_shading(
    site_boundary: 'SiteBoundary',
    obstructions: List[Obstruction],
    latitude: float,
    longitude: float,
    array_height_m: float = 2.0
) -> ShadingAnalysis:
    """
    Perform comprehensive shading analysis.

    Args:
        site_boundary: Site boundary definition
        obstructions: List of obstructions
        latitude: Site latitude
        longitude: Site longitude
        array_height_m: Height of solar arrays

    Returns:
        ShadingAnalysis: Complete shading analysis results

    Example:
        >>> obstructions = [
        ...     Obstruction(location=(33.0, -112.0), height_m=15,
        ...                 width_m=10, type='tree')
        ... ]
        >>> shading = analyze_shading(boundary, obstructions, 33.4, -112.0)
        >>> print(f"Annual shading loss: {shading.annual_shading_loss_pct:.1f}%")
        Annual shading loss: 3.2%
    """
    pass
```

## Financial Module

### CAPEX/OPEX

**File**: `src/modules/financial/costs.py`

```python
"""Capital and operating expenditure calculations."""

from typing import Dict, Optional
from pydantic import BaseModel, Field

class CAPEXBreakdown(BaseModel):
    """
    Capital expenditure breakdown.

    Attributes:
        modules_usd: Solar module costs
        inverters_usd: Inverter costs
        mounting_usd: Mounting structure costs
        electrical_bos_usd: Electrical balance of system
        installation_usd: Installation labor
        soft_costs_usd: Soft costs (engineering, permitting, etc.)
        total_usd: Total CAPEX
        usd_per_wp: Cost per watt
    """

    modules_usd: float = Field(..., ge=0)
    inverters_usd: float = Field(..., ge=0)
    mounting_usd: float = Field(..., ge=0)
    electrical_bos_usd: float = Field(..., ge=0)
    installation_usd: float = Field(..., ge=0)
    soft_costs_usd: float = Field(..., ge=0)
    total_usd: float = Field(..., ge=0)
    usd_per_wp: float = Field(..., ge=0)

class OPEXBreakdown(BaseModel):
    """
    Annual operating expenditure breakdown.

    Attributes:
        om_labor_usd: O&M labor costs
        insurance_usd: Insurance premiums
        land_lease_usd: Land lease payments (if applicable)
        asset_management_usd: Asset management fees
        inverter_replacement_reserve_usd: Inverter replacement reserve
        total_annual_usd: Total annual OPEX
        usd_per_kw_year: Cost per kW per year
    """

    om_labor_usd: float
    insurance_usd: float
    land_lease_usd: float = 0
    asset_management_usd: float
    inverter_replacement_reserve_usd: float
    total_annual_usd: float
    usd_per_kw_year: float

def calculate_capex(
    capacity_kw: float,
    module_cost_per_w: float = 0.35,
    inverter_cost_per_kw: float = 80,
    **kwargs
) -> CAPEXBreakdown:
    """
    Calculate detailed CAPEX breakdown.

    Args:
        capacity_kw: System DC capacity (kWp)
        module_cost_per_w: Module cost ($/W)
        inverter_cost_per_kw: Inverter cost ($/kW)
        **kwargs: Additional cost overrides

    Returns:
        CAPEXBreakdown: Detailed CAPEX breakdown

    Example:
        >>> capex = calculate_capex(1000)
        >>> print(f"Total CAPEX: ${capex.total_usd:,.0f}")
        >>> print(f"Cost per watt: ${capex.usd_per_wp:.2f}/Wp")
        Total CAPEX: $950,000
        Cost per watt: $0.95/Wp
    """
    pass

def calculate_opex(
    capacity_kw: float,
    capex_total: float,
    annual_production_kwh: float,
    **kwargs
) -> OPEXBreakdown:
    """
    Calculate annual OPEX breakdown.

    Args:
        capacity_kw: System capacity (kW)
        capex_total: Total CAPEX for insurance calculation
        annual_production_kwh: Annual production for inverter reserve
        **kwargs: Additional cost overrides

    Returns:
        OPEXBreakdown: Detailed annual OPEX

    Example:
        >>> opex = calculate_opex(1000, 950000, 1650000)
        >>> print(f"Annual OPEX: ${opex.total_annual_usd:,.0f}")
        >>> print(f"O&M: ${opex.usd_per_kw_year:.2f}/kW/year")
        Annual OPEX: $18,000
        O&M: $18.00/kW/year
    """
    pass
```

### PPA Modeling

**File**: `src/modules/financial/ppa.py`

```python
"""Power Purchase Agreement financial modeling."""

from typing import Dict, List
from pydantic import BaseModel, Field
import numpy as np

class PPAParameters(BaseModel):
    """
    PPA contract parameters.

    Attributes:
        rate_year1_usd_per_kwh: Year 1 PPA rate ($/kWh)
        escalation_rate: Annual rate escalation (0-1)
        contract_years: Contract duration
        availability_guarantee: Guaranteed availability (0-1)
        performance_guarantee_pct: Performance guarantee (% of P50)
    """

    rate_year1_usd_per_kwh: float = Field(..., gt=0)
    escalation_rate: float = Field(default=0.025, ge=0, le=0.1)
    contract_years: int = Field(default=25, ge=10, le=30)
    availability_guarantee: float = Field(default=0.97, ge=0.9, le=1.0)
    performance_guarantee_pct: float = Field(default=0.95, ge=0.8, le=1.0)

class FinancialResults(BaseModel):
    """
    Complete financial analysis results.

    Attributes:
        lcoe_usd_per_kwh: Levelized cost of energy
        npv_usd: Net present value
        irr: Internal rate of return
        payback_years: Simple payback period
        dscr_min: Minimum debt service coverage ratio
        revenue_year1_usd: First year revenue
        cash_flows: Annual cash flows
    """

    lcoe_usd_per_kwh: float
    npv_usd: float
    irr: float
    payback_years: float
    dscr_min: float
    revenue_year1_usd: float

def calculate_ppa_revenue(
    ppa: PPAParameters,
    production_kwh: List[float]
) -> List[float]:
    """
    Calculate annual revenue from PPA.

    Args:
        ppa: PPA parameters
        production_kwh: Annual production for each year

    Returns:
        list: Annual revenue for each year

    Example:
        >>> ppa = PPAParameters(rate_year1_usd_per_kwh=0.08)
        >>> production = [1650000] * 25  # Simplified
        >>> revenue = calculate_ppa_revenue(ppa, production)
        >>> print(f"Year 1: ${revenue[0]:,.0f}")
        >>> print(f"Year 25: ${revenue[24]:,.0f}")
        Year 1: $132,000
        Year 25: $245,000
    """
    pass

def calculate_project_financials(
    capex: CAPEXBreakdown,
    opex: OPEXBreakdown,
    ppa: PPAParameters,
    production_kwh: List[float],
    discount_rate: float = 0.08,
    debt_fraction: float = 0.70,
    debt_interest_rate: float = 0.05,
    debt_term_years: int = 18
) -> FinancialResults:
    """
    Calculate complete project financial metrics.

    Args:
        capex: CAPEX breakdown
        opex: Annual OPEX breakdown
        ppa: PPA parameters
        production_kwh: Annual production forecast
        discount_rate: Discount rate for NPV
        debt_fraction: Debt as fraction of CAPEX
        debt_interest_rate: Interest rate on debt
        debt_term_years: Debt term in years

    Returns:
        FinancialResults: Complete financial analysis

    Example:
        >>> results = calculate_project_financials(
        ...     capex, opex, ppa, production
        ... )
        >>> print(f"NPV: ${results.npv_usd:,.0f}")
        >>> print(f"IRR: {results.irr:.1%}")
        >>> print(f"LCOE: ${results.lcoe_usd_per_kwh:.3f}/kWh")
        NPV: $234,567
        IRR: 9.2%
        LCOE: $0.056/kWh
    """
    pass
```

## Weather Module

**File**: `src/modules/weather/api_client.py`

```python
"""Weather API client for multiple data sources."""

from typing import Dict, Optional
from enum import Enum
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

class WeatherSource(str, Enum):
    """Supported weather data sources."""
    NREL = "nrel"
    NASA_POWER = "nasa"
    VISUAL_CROSSING = "visual_crossing"
    OPENWEATHER = "openweather"
    SOLCAST = "solcast"

class WeatherAPIClient:
    """
    Universal weather API client.

    Supports multiple weather data providers with consistent interface.
    """

    def __init__(
        self,
        source: WeatherSource,
        api_key: Optional[str] = None,
        timeout: int = 30
    ):
        """
        Initialize weather API client.

        Args:
            source: Weather data source
            api_key: API key (if required by source)
            timeout: Request timeout in seconds
        """
        self.source = source
        self.api_key = api_key
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def fetch_data(
        self,
        latitude: float,
        longitude: float,
        year: Optional[int] = None
    ) -> Dict:
        """
        Fetch weather data from API.

        Implements retry logic and error handling.

        Args:
            latitude: Location latitude
            longitude: Location longitude
            year: Specific year or None for TMY

        Returns:
            dict: Weather data in standardized format

        Raises:
            APIError: If API request fails
            RateLimitError: If rate limit exceeded
        """
        pass
```

## CAD Module

**File**: `src/modules/cad/layout.py`

```python
"""AutoCAD layout generation."""

from typing import List, Dict, Tuple
import ezdxf
from pydantic import BaseModel

class LayoutParameters(BaseModel):
    """
    Solar array layout parameters.

    Attributes:
        module_width_m: Module width in meters
        module_height_m: Module height in meters
        modules_per_string: Modules in series per string
        row_spacing_m: Row-to-row spacing
        setback_m: Boundary setback distance
        orientation: 'portrait' or 'landscape'
    """

    module_width_m: float
    module_height_m: float
    modules_per_string: int
    row_spacing_m: float
    setback_m: float = 15.0
    orientation: str = "portrait"

def generate_layout(
    boundary: 'SiteBoundary',
    params: LayoutParameters,
    system_capacity_kw: float,
    module_power_w: float
) -> Dict:
    """
    Generate optimized solar array layout.

    Args:
        boundary: Site boundary
        params: Layout parameters
        system_capacity_kw: Target system capacity
        module_power_w: Module rated power

    Returns:
        dict: Layout with module positions, string assignments

    Example:
        >>> params = LayoutParameters(
        ...     module_width_m=1.1,
        ...     module_height_m=1.8,
        ...     modules_per_string=25,
        ...     row_spacing_m=5.0
        ... )
        >>> layout = generate_layout(boundary, params, 1000, 450)
        >>> print(f"Modules placed: {layout['module_count']}")
        Modules placed: 2222
    """
    pass

def export_to_dxf(
    layout: Dict,
    filepath: str,
    include_labels: bool = True
) -> None:
    """
    Export layout to DXF file for AutoCAD.

    Args:
        layout: Layout dictionary from generate_layout()
        filepath: Output file path
        include_labels: Include string and module labels

    Example:
        >>> export_to_dxf(layout, "solar_layout.dxf")
    """
    pass
```

## Database Module

**File**: `src/database/models.py`

```python
"""Database models using SQLAlchemy ORM."""

from sqlalchemy import Column, Integer, Float, String, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Project(Base):
    """
    Project database model.

    Stores all project information and analysis results.
    """

    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    location_lat = Column(Float)
    location_lon = Column(Float)
    capacity_kw = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # JSON fields for complex data
    site_boundary = Column(JSON)
    solar_resource = Column(JSON)
    production_results = Column(JSON)
    financial_results = Column(JSON)

    def __repr__(self) -> str:
        return f"<Project(name='{self.name}', capacity={self.capacity_kw}kW)>"
```

## Utilities

**File**: `src/utils/validators.py`

```python
"""Data validation utilities."""

from typing import Any
from pydantic import validator

def validate_coordinates(lat: float, lon: float) -> bool:
    """Validate geographic coordinates."""
    return -90 <= lat <= 90 and -180 <= lon <= 180

def validate_api_key(key: str, source: str) -> bool:
    """Validate API key format."""
    pass

def validate_system_parameters(params: Dict) -> Dict:
    """Validate and sanitize system parameters."""
    pass
```

**File**: `src/utils/converters.py`

```python
"""Unit conversion utilities."""

def kw_to_mw(kw: float) -> float:
    """Convert kilowatts to megawatts."""
    return kw / 1000

def kwh_to_mwh(kwh: float) -> float:
    """Convert kilowatt-hours to megawatt-hours."""
    return kwh / 1000

def meters_to_feet(meters: float) -> float:
    """Convert meters to feet."""
    return meters * 3.28084

def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    return celsius * 9/5 + 32
```

## REST API

For programmatic access, see [REST API Documentation](docs/api/rest_api.md).

### Example Usage

```python
import requests

# API endpoint
BASE_URL = "http://localhost:8000/api/v1"

# Analyze site
response = requests.post(
    f"{BASE_URL}/site/analyze",
    json={
        "latitude": 33.4484,
        "longitude": -112.0740,
        "capacity_kw": 1000
    }
)

result = response.json()
print(f"Annual production: {result['annual_kwh']:.0f} kWh")
```

## Error Handling

All modules use consistent error handling:

```python
from src.utils.exceptions import (
    APIError,
    DataError,
    ValidationError,
    CalculationError
)

try:
    result = calculate_production(params)
except ValidationError as e:
    print(f"Invalid parameters: {e}")
except CalculationError as e:
    print(f"Calculation failed: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Logging

All modules use structured logging:

```python
from loguru import logger

logger.info("Starting calculation", extra={"capacity": 1000})
logger.error("API request failed", extra={"source": "NREL", "error": str(e)})
```

## Testing

Example test:

```python
import pytest
from src.modules.solar import calculate_energy_production

def test_energy_production():
    """Test energy production calculation."""
    system = SystemParameters(capacity_kw=1000)
    result = calculate_energy_production(system, resource, 33.4, -112.0)

    assert result.annual_kwh > 0
    assert 1400 <= result.specific_yield <= 1800  # Reasonable range
    assert 0.15 <= result.capacity_factor <= 0.25
```

## See Also

- [Architecture Documentation](ARCHITECTURE.md)
- [User Guide](USER_GUIDE.md)
- [Contributing Guide](CONTRIBUTING.md)

---

For questions or issues, please visit our [GitHub repository](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform).
