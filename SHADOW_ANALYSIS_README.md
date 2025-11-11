# Shadow Analysis System - Documentation

## Overview

The Shadow Analysis System is a comprehensive module for analyzing shadows cast by buildings and obstructions on solar PV installations. It provides:

- **3D Shadow Casting**: Using pybdshadow integration for accurate shadow modeling
- **Sun Path Calculations**: Using pvlib for precise solar position calculations
- **IEC 61724 Compliance**: Shading coefficient calculations per IEC 61724 standard
- **Interactive Visualizations**: 3D graphics using Plotly
- **Generation Impact Analysis**: Estimate energy losses due to shading

## Features

### 1. Sun Path Calculation (`sun_path_calculator.py`)

Calculate solar position (azimuth and elevation) for any location and time:

```python
from modules.shadow_analysis import SunPathCalculator

# Initialize calculator
sun_calc = SunPathCalculator(
    latitude=28.6139,
    longitude=77.2090,
    altitude=216
)

# Calculate daily sun path
sun_path_df = sun_calc.calculate_sun_path_daily(
    date=datetime(2024, 6, 21),
    freq='1H'
)

# Find sunrise/sunset
sunrise_sunset = sun_calc.find_sunrise_sunset(date)
```

### 2. Shadow Polygon Calculation (`shadow_polygon.py`)

Calculate shadow polygons from building geometries:

```python
from modules.shadow_analysis import ShadowPolygonCalculator
import geopandas as gpd

# Initialize calculator
shadow_calc = ShadowPolygonCalculator(crs='EPSG:4326')

# Create shadow polygons for multiple buildings
shadow_gdf = shadow_calc.create_shadow_polygons_batch(
    buildings_gdf,
    sun_azimuth_deg=180.0,
    sun_elevation_deg=45.0,
    height_column='height'
)

# Analyze hourly shadows
hourly_results = shadow_calc.analyze_hourly_shadows(
    buildings_gdf,
    pv_area,
    sun_path_df
)
```

### 3. Shading Coefficient Calculation (`shading_coefficient.py`)

Calculate shading coefficients per IEC 61724 standard:

```python
from modules.shadow_analysis import ShadingCoefficientCalculator

# Initialize calculator
shading_calc = ShadingCoefficientCalculator()

# Calculate time-weighted shading coefficient
metrics = shading_calc.calculate_time_weighted_shading_coefficient(
    hourly_shading_df,
    irradiance_weights=irradiance_series
)

# Calculate generation losses
gen_impact = shading_calc.calculate_generation_loss_from_shading(
    expected_generation_kwh=100000.0,
    shading_coefficient=metrics['weighted_shading_coefficient']
)

# Generate IEC 61724 report
report = shading_calc.generate_shading_report_iec61724(
    hourly_shading_df,
    system_capacity_kw=100.0,
    expected_generation_kwh=100000.0
)
```

### 4. PyBDShadow Integration (`pybdshadow_integration.py`)

Advanced 3D shadow casting:

```python
from modules.shadow_analysis import PyBDShadowIntegration

# Initialize integration
pybdshadow = PyBDShadowIntegration(
    latitude=28.6139,
    longitude=77.2090,
    timezone='Asia/Kolkata'
)

# Calculate 3D shadows
shadow_gdf = pybdshadow.calculate_3d_shadow(
    buildings_gdf,
    timestamp=datetime(2024, 6, 21, 12, 0)
)

# Optimize PV layout
optimal_area = pybdshadow.optimize_pv_layout_for_shadows(
    buildings_gdf,
    available_area,
    timestamps,
    shadow_threshold=0.1
)
```

### 5. Visualization (`visualization.py`)

Create interactive 3D visualizations:

```python
from modules.shadow_analysis import ShadowVisualization

# Initialize visualization
viz = ShadowVisualization(theme='plotly_white')

# 3D buildings and shadows
fig = viz.plot_3d_buildings_and_shadows(
    buildings_gdf,
    shadow_gdf,
    pv_area
)

# Sun path diagram
fig = viz.plot_sun_path_3d(sun_path_df)

# Hourly shadow analysis
fig = viz.plot_hourly_shadow_analysis(hourly_results)

# Shadow animation
fig = viz.create_shadow_animation(
    buildings_gdf,
    shadow_series,
    pv_area
)
```

## Streamlit Application

Launch the Streamlit interface:

```bash
streamlit run streamlit_app/pages/2_☀️_Shadow_Analysis.py
```

### Application Features:

1. **Input Data Tab**:
   - Upload building heights (GeoJSON)
   - Define PV installation area
   - Use sample data for testing

2. **Sun Path Tab**:
   - Calculate sun paths for various time periods
   - Visualize 3D and polar sun path diagrams
   - Identify worst-case shadow hours

3. **Shadow Analysis Tab**:
   - Run comprehensive shadow analysis
   - View 3D visualizations
   - Analyze hourly shadow patterns

4. **Results & Metrics Tab**:
   - IEC 61724 shading coefficients
   - Generation impact estimates
   - Statistical analysis

5. **Reports Tab**:
   - Export JSON reports
   - Download CSV data
   - View comprehensive analysis

## Data Format

### Building Heights GeoJSON

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "building_id": "B001",
        "height": 15.0,
        "name": "Building A"
      },
      "geometry": {
        "type": "Polygon",
        "coordinates": [[[0, 0], [20, 0], [20, 30], [0, 30], [0, 0]]]
      }
    }
  ]
}
```

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Required Libraries

- **pvlib >= 0.10.3**: Solar position calculations
- **pybdshadow >= 0.3.4**: 3D shadow casting
- **geopandas >= 0.14.0**: Geospatial data handling
- **plotly >= 5.18.0**: Interactive visualizations
- **streamlit >= 1.28.0**: Web interface

## Testing

Run the test suite:

```bash
# Run all tests
pytest tests/test_shadow_analysis.py -v

# Run with coverage
pytest tests/test_shadow_analysis.py --cov=modules.shadow_analysis --cov-report=html

# Run specific test class
pytest tests/test_shadow_analysis.py::TestSunPathCalculator -v
```

## Calculation Methodology

### Shadow Length Calculation

```
shadow_length = building_height / tan(sun_elevation)
```

### Shadow Direction

```
shadow_direction = (sun_azimuth + 180) % 360
```

### Shading Coefficient (IEC 61724)

```
shading_coefficient = 1 - (shaded_area / total_area)
```

### Time-Weighted Shading

```
weighted_shading = Σ(shading_i × irradiance_i) / Σ(irradiance_i)
```

## Performance Optimization

### 1. Caching

Sun position calculations are cached to improve performance:

```python
sun_calc.clear_cache()  # Clear cache if needed
cache_info = sun_calc.get_cache_info()  # Get cache statistics
```

### 2. Parallel Processing

Enable parallel processing for multiple timestamps:

```python
shadow_series = pybdshadow.calculate_3d_shadow_series(
    buildings_gdf,
    timestamps,
    parallel=True
)
```

### 3. Grid Resolution

Adjust grid resolution for shadow gradient analysis:

```python
grid_gdf = shadow_calc.calculate_shadow_gradient(
    buildings_gdf,
    pv_area,
    sun_path_df,
    grid_resolution=1.0  # 1 meter resolution
)
```

## Example: Complete Workflow

```python
from datetime import datetime
from modules.shadow_analysis import (
    SunPathCalculator,
    ShadowPolygonCalculator,
    ShadingCoefficientCalculator,
    ShadowVisualization
)
import geopandas as gpd
from shapely.geometry import box

# 1. Setup
latitude, longitude = 28.6139, 77.2090
buildings_gdf = gpd.read_file('data/sample_data/building_heights.geojson')
pv_area = box(50, -10, 90, 20)

# 2. Calculate sun path
sun_calc = SunPathCalculator(latitude, longitude)
sun_path_df = sun_calc.calculate_sun_path_daily(
    datetime(2024, 6, 21),
    freq='1H'
)

# 3. Calculate shadows
shadow_calc = ShadowPolygonCalculator()
hourly_results = shadow_calc.analyze_hourly_shadows(
    buildings_gdf,
    pv_area,
    sun_path_df
)

# 4. Calculate shading coefficient
shading_calc = ShadingCoefficientCalculator()
metrics = shading_calc.calculate_time_weighted_shading_coefficient(
    hourly_results
)

# 5. Calculate generation impact
gen_impact = shading_calc.calculate_generation_loss_from_shading(
    expected_generation_kwh=100000.0,
    shading_coefficient=metrics['weighted_shading_coefficient']
)

# 6. Visualize results
viz = ShadowVisualization()
fig = viz.plot_hourly_shadow_analysis(hourly_results)
fig.show()

# 7. Generate report
report = shading_calc.generate_shading_report_iec61724(
    hourly_results,
    system_capacity_kw=100.0,
    expected_generation_kwh=100000.0
)

print(f"Shading Coefficient: {metrics['weighted_shading_coefficient']:.3f}")
print(f"Generation Loss: {gen_impact['shading_loss_kwh']:,.0f} kWh")
```

## API Reference

### SunPathCalculator

- `calculate_sun_position(timestamp)`: Calculate sun position for a timestamp
- `calculate_sun_path_daily(date, freq)`: Calculate daily sun path
- `calculate_sun_path_seasonal(year, months)`: Calculate seasonal sun paths
- `find_sunrise_sunset(date)`: Find sunrise and sunset times
- `find_worst_case_shadow_hours(date_range, top_n)`: Identify worst-case hours

### ShadowPolygonCalculator

- `calculate_shadow_length(height, elevation)`: Calculate shadow length
- `create_shadow_polygon(footprint, height, azimuth, elevation)`: Create shadow polygon
- `create_shadow_polygons_batch(buildings_gdf, azimuth, elevation)`: Batch shadow creation
- `calculate_shadow_intersection(shadow_gdf, pv_area)`: Calculate intersection
- `analyze_hourly_shadows(buildings_gdf, pv_area, sun_path_df)`: Hourly analysis

### ShadingCoefficientCalculator

- `calculate_shading_factor(shaded_percentage)`: Calculate shading factor
- `calculate_time_weighted_shading_coefficient(hourly_df, irradiance)`: Time-weighted coefficient
- `calculate_generation_loss_from_shading(expected_gen, coefficient)`: Generation loss
- `generate_shading_report_iec61724(hourly_df, capacity, expected_gen)`: IEC 61724 report

### ShadowVisualization

- `plot_3d_buildings_and_shadows(buildings_gdf, shadow_gdf, pv_area)`: 3D visualization
- `plot_sun_path_3d(sun_path_df)`: 3D sun path
- `plot_sun_path_polar(seasonal_data)`: Polar sun path
- `plot_hourly_shadow_analysis(hourly_df)`: Hourly analysis chart
- `create_shadow_animation(buildings_gdf, shadow_series, pv_area)`: Animation

## Troubleshooting

### Issue: pybdshadow not installed

If pybdshadow is not available, the system automatically falls back to geometric shadow calculation.

```bash
pip install pybdshadow>=0.3.4
```

### Issue: Coordinate Reference System (CRS) mismatch

Ensure all geometries use the same CRS:

```python
buildings_gdf = buildings_gdf.to_crs('EPSG:4326')
```

### Issue: Memory errors with large datasets

Reduce time resolution or use parallel processing:

```python
sun_path_df = sun_calc.calculate_sun_path_daily(date, freq='2H')  # Lower resolution
```

## Contributing

This module is part of the Solar PPA Financial Platform. For contributions:

1. Follow the project coding standards
2. Add tests for new features
3. Update documentation
4. Submit pull request

## License

Part of the Solar PPA Financial Platform
© 2024

## References

- IEC 61724: Photovoltaic system performance monitoring
- pvlib documentation: https://pvlib-python.readthedocs.io/
- pybdshadow documentation: https://github.com/ni1o1/pybdshadow
- Plotly documentation: https://plotly.com/python/
