# Solar PPA Financial Platform

A comprehensive financial analysis and site assessment platform for Solar Power Purchase Agreements (PPAs), enabling end-to-end evaluation of commercial and industrial solar installations.

## Overview

The Solar PPA Financial Platform provides integrated tools for:
- **Site Survey & Geospatial Mapping**: Interactive mapping, boundary definition, and area calculations
- **Financial Modeling**: Revenue projections, cost analysis, and ROI calculations
- **Performance Analysis**: Energy yield estimation and system optimization
- **Regulatory Compliance**: Permitting requirements and compliance tracking

## Features

### 🗺️ Site Survey & Geospatial Mapping
- **Interactive Mapping**: Folium-based map interface with satellite imagery
- **Drawing Tools**: Polygon, rectangle, square, and freehand boundary drawing
- **Location Services**: Google Maps API integration for geocoding and reverse geocoding
- **Area Calculation**: Support for multiple units (sqm, sqft, acres, hectares)
- **Coordinate Capture**: Precise latitude/longitude coordinate tracking
- **Boundary Validation**: Geometry validation and error checking
- **Setback Calculation**: Automatic setback boundary generation
- **Multi-Sector Splitting**: Divide sites into multiple sectors for analysis
- **Export Capabilities**: GeoJSON, KML, and CSV export formats

### 🔧 Core Infrastructure
- **Modular Architecture**: Independent, reusable modules
- **Database Support**: SQLite for development, PostgreSQL for production
- **Session Management**: Persistent state across user sessions
- **Configuration Management**: YAML-based configuration system
- **Comprehensive Logging**: Detailed application logging
- **Error Handling**: Robust error handling and validation

## Tech Stack

- **Python 3.10+**: Core programming language
- **Streamlit 1.29+**: Web application framework
- **Folium 0.15+**: Interactive mapping library
- **GeoPandas 0.14+**: Geospatial data manipulation
- **Shapely 2.0+**: Geometric operations
- **Google Maps API**: Geocoding and location services
- **SQLite/PostgreSQL**: Database backends
- **PyYAML**: Configuration management

## Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager
- Google Maps API key (for geocoding features)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure API keys**
```bash
cp config/api_keys.yaml.template config/api_keys.yaml
# Edit config/api_keys.yaml and add your Google Maps API key
```

5. **Run the application**
```bash
streamlit run streamlit_app/Home.py
```

## Project Structure

```
solar-ppa-financial-platform/
├── config/                          # Configuration files
│   ├── api_keys.yaml.template      # API keys template
│   └── app_settings.yaml           # Application settings
├── core/                           # Core utilities
│   ├── __init__.py
│   ├── database.py                 # Database operations
│   ├── utils.py                    # Shared utilities
│   └── constants.py                # Project constants
├── modules/                        # Feature modules
│   └── site_survey/               # Site survey module
│       ├── __init__.py
│       ├── location_selector.py   # Location selection
│       ├── boundary_tools.py      # Boundary drawing tools
│       └── area_calculator.py     # Area calculations
├── streamlit_app/                 # Streamlit application
│   ├── Home.py                    # Landing page
│   ├── pages/                     # App pages
│   │   └── 1_🗺️_Site_Survey.py  # Site survey page
│   ├── components/                # Reusable components
│   │   └── __init__.py
│   └── utils/                     # App utilities
│       └── session_state.py       # Session state management
├── tests/                         # Test suite
│   └── test_site_survey.py       # Site survey tests
├── data/                          # Data storage (gitignored)
├── logs/                          # Application logs (gitignored)
├── .gitignore                     # Git ignore rules
├── LICENSE                        # MIT License
├── README.md                      # This file
└── requirements.txt               # Python dependencies
```

## Usage

### Site Survey Module

1. **Access the Site Survey page** from the sidebar navigation
2. **Search for a location** using the address search or enter coordinates
3. **Draw site boundaries** using the drawing tools:
   - Polygon tool for irregular shapes
   - Rectangle tool for regular rectangular sites
   - Square tool for square sites
   - Freehand tool for custom boundaries
4. **View area calculations** in multiple units
5. **Calculate setbacks** with configurable distances
6. **Split into sectors** for multi-zone analysis
7. **Export data** in GeoJSON, KML, or CSV formats

### Configuration

Edit `config/app_settings.yaml` to customize:
- Default map center and zoom level
- Measurement units
- Setback distances
- Database connection settings
- Logging levels

## API Keys

The platform requires a Google Maps API key for geocoding features. To obtain one:

1. Visit [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable the Geocoding API
4. Create credentials (API Key)
5. Add the key to `config/api_keys.yaml`

## Development

### Code Style

This project follows PEP 8 style guidelines:
- Maximum line length: 88 characters (Black formatter)
- Type hints for all functions
- Comprehensive docstrings (Google style)
- Modular, reusable components

### Running Tests

```bash
pytest tests/
```

### Adding New Modules

1. Create module directory under `modules/`
2. Add `__init__.py` with module exports
3. Create corresponding Streamlit page under `streamlit_app/pages/`
4. Update navigation in `Home.py`
5. Add tests under `tests/`

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Roadmap

### Phase 1 (Current)
- ✅ Site Survey & Geospatial Mapping Module

### Phase 2 (Planned)
- 📋 Financial Modeling Module
- 📋 Energy Yield Estimation
- 📋 Equipment Selection & Specifications

### Phase 3 (Future)
- 📋 Regulatory Compliance Tracking
- 📋 Project Timeline Management
- 📋 Document Generation & Reporting
- 📋 Multi-user Collaboration

## Support

For issues, questions, or contributions:
- **Issues**: [GitHub Issues](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues)

## Acknowledgments

Built with modern Python tools and libraries for geospatial analysis and financial modeling in the renewable energy sector.

---

**Version**: 1.0.0
**Last Updated**: November 2025
**Maintained by**: ganeshgowri-ASA
