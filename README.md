# Solar PPA Financial Platform

Professional-grade web application for solar PV project development combining:
- 🗺️ Site survey & geospatial analysis
- 🌤️ Shadow analysis & shading loss calculation
- 🌪️ Natural calamities risk assessment
- 📊 Weather data integration (multiple APIs)
- ☀️ Solar potential & generation estimation
- 📐 **AutoCAD Layout Designer Module** (Session 6)
- ⚡ BOS component selection & electrical design

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Install dependencies
pip install -r requirements.txt
```

### Run the Application

```bash
# Start the Streamlit app
streamlit run streamlit_app/pages/6_📐_CAD_Layout.py
```

## 📐 AutoCAD Layout Designer Module

The AutoCAD Layout Designer Module provides comprehensive CAD integration for designing and optimizing solar PV array layouts with professional DXF export capability.

### Features

#### 1. CAD Integration
- ✅ DXF file import/export (AutoCAD compatible)
- ✅ Automated PV array layout generation
- ✅ Module placement optimization
- ✅ Row-to-row spacing calculation
- ✅ String design and electrical grouping
- ✅ Array orientation (portrait/landscape/tilted)
- ✅ Access pathway planning
- ✅ Setback compliance verification
- ✅ Tilt angle implementation
- ✅ Foundation point marking
- ✅ Cable routing visualization
- ✅ Single line diagram generation
- ✅ Elevation and section drawings

#### 2. Layout Optimization
- Maximum utilization of available area
- Minimize inter-row shading
- Optimize for electrical configuration
- Consider access requirements
- Ground coverage ratio (GCR) calculation
- Terrain-aware placement

#### 3. Electrical Design
- Automated string configuration
- Inverter placement optimization
- Combiner box positioning
- DC/AC cable routing
- Voltage and current calculations
- Bill of Materials (BOM) generation
- System efficiency analysis

#### 4. Compliance & Safety
- Fire code compliance (NFPA 1 / IFC)
- Building code setbacks
- Perimeter and internal pathways
- Equipment access clearances
- Emergency vehicle access
- Maintenance pathway planning

#### 5. Technical Drawings
- Site layout plan
- Front and side elevations
- Section views with details
- Single line electrical diagram
- Foundation and mounting details
- Cable routing diagrams
- Dimension annotations

### Module Structure

```
modules/cad_integration/
├── __init__.py                 # Main CAD Integration interface
├── dxf_handler.py             # DXF import/export functionality
├── layout_generator.py        # Automated layout generation
├── array_optimizer.py         # Layout optimization algorithms
├── string_designer.py         # Electrical string design
├── pathway_planner.py         # Access pathway planning
└── elevation_generator.py     # Technical drawing generation

streamlit_app/
├── pages/
│   └── 6_📐_CAD_Layout.py    # Streamlit UI for CAD designer
└── components/
    └── cad_viewer.py          # Layout visualization component

tests/
└── test_cad_integration.py    # Comprehensive test suite

data/templates/
├── create_template.py         # Template generation script
└── layout_template.dxf        # DXF template file
```

### Usage Example

```python
from modules.cad_integration import CADIntegration

# Configure system parameters
config = {
    'module_dimensions': {
        'length': 2.0,  # meters
        'width': 1.0,   # meters
        'thickness': 0.04
    },
    'tilt_angle': 15.0,  # degrees
    'row_spacing_gcr': 0.4,  # Ground Coverage Ratio
    'orientation': 'landscape',
    'string_configuration': {
        'modules_per_string': 20,
        'strings_per_inverter': 10
    },
    'setback_distances': {
        'perimeter': 5.0,  # meters
        'internal_pathway': 3.0
    }
}

# Initialize CAD Integration
cad = CADIntegration(config)

# Define site boundary
site_boundary = [
    (0, 0),
    (100, 0),
    (100, 150),
    (0, 150)
]

# Generate optimized layout
layout = cad.generate_layout(
    site_boundary=site_boundary,
    obstacles=None,
    target_capacity=None
)

# Export to DXF
cad.export_to_dxf(
    layout,
    'solar_layout.dxf',
    include_elevations=True,
    include_sld=True
)

# View statistics
print(f"Module Count: {layout['statistics']['module_count']}")
print(f"Total Capacity: {layout['statistics']['total_dc_capacity_kw']:.1f} kW")
print(f"GCR: {layout['statistics']['ground_coverage_ratio']:.2f}")
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Run all tests
python -m pytest tests/test_cad_integration.py -v

# Run with coverage
python -m pytest tests/test_cad_integration.py --cov=modules/cad_integration
```

## 📦 Dependencies

Core dependencies:
- `ezdxf>=1.1.0` - DXF file handling
- `shapely>=2.0.0` - Geometric operations
- `numpy>=1.24.0` - Numerical computing
- `matplotlib>=3.7.0` - Visualization
- `streamlit>=1.28.0` - Web interface

See `requirements.txt` for complete list.

## 🏗️ Design Parameters

### Module Specifications
- Module dimensions: 0.5m - 3.0m (length), 0.5m - 2.0m (width)
- Module power: 0.1kW - 1.0kW
- Orientations: Portrait, Landscape, Tilted

### Array Configuration
- Tilt angle: 0° - 30°
- Ground Coverage Ratio (GCR): 0.3 - 0.5
- Row spacing: Optimized based on tilt and GCR
- Array types: Fixed-tilt, Single-axis tracker

### Electrical Configuration
- Modules per string: 1 - 30
- Strings per inverter: 1 - 20
- Inverter types: String inverters, Central inverters
- Voltage ranges: Calculated based on configuration

### Compliance Requirements
- Perimeter setback: Configurable (default 5m)
- Interior pathway width: 3m - 6m (fire code)
- Maximum array dimension: 45m (without pathway)
- Equipment clearance: 3m minimum

## 📊 Key Features

### 1. Automated Layout Generation
- Intelligent module placement considering site constraints
- Automatic row organization and spacing
- Obstacle avoidance
- Boundary compliance

### 2. Optimization Algorithms
- Maximum capacity utilization
- Minimal inter-row shading
- Efficient electrical configuration
- Optimal cable routing

### 3. Professional CAD Output
- AutoCAD-compatible DXF files
- Standard layer organization
- Proper scaling and units
- Complete drawing packages

### 4. Comprehensive Analytics
- Site utilization metrics
- Shading analysis
- Performance predictions
- Cost estimates

## 🔧 Configuration

The system supports extensive configuration through the config dictionary:

```python
config = {
    'module_dimensions': {...},
    'tilt_angle': float,
    'row_spacing_gcr': float,
    'orientation': str,
    'string_configuration': {...},
    'setback_distances': {...},
    'optimization_target': str,
    'array_type': str
}
```

See module documentation for complete configuration options.

## 📝 License

See LICENSE file for details.

## 👥 Contributors

Developed as part of the Solar PPA Financial Platform project.

## 🤝 Contributing

Contributions are welcome! Please read the contributing guidelines before submitting pull requests.

## 📧 Support

For issues, questions, or support, please open an issue on GitHub.
