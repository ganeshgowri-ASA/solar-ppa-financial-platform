# Solar PPA Financial Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red.svg)](https://streamlit.io/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

Professional-grade web application for comprehensive solar PV project development, financial analysis, and power purchase agreement (PPA) structuring.

## Overview

The Solar PPA Financial Platform is an integrated solution designed to streamline the entire solar project development lifecycle, from initial site assessment to financial modeling and PPA contract structuring. Built with modern Python technologies and powered by Streamlit, this platform combines geospatial analysis, solar engineering calculations, and financial modeling in one comprehensive tool.

## Key Features

### 🌍 Site Survey & Geospatial Analysis
- Interactive mapping with multiple basemap options
- Site boundary definition and area calculations
- Terrain analysis and elevation profiling
- Proximity analysis to grid connection points
- Land use classification and suitability assessment

### 🌤️ Shadow Analysis & Shading Loss
- Advanced 3D shadow modeling
- Hourly and seasonal shading analysis
- Near-shading factor calculations
- Far-shading (horizon) analysis
- Shading loss impact on energy production

### 🌪️ Natural Calamities Risk Assessment
- Historical climate data analysis
- Extreme weather event probability
- Wind load calculations
- Seismic risk assessment
- Flood risk mapping
- Hail damage risk evaluation

### ☀️ Weather Data Integration
- Multi-source weather data aggregation
- Integration with leading APIs:
  - NREL (National Renewable Energy Laboratory)
  - NASA POWER
  - Visual Crossing Weather
  - OpenWeatherMap
  - Solcast
- Historical weather pattern analysis
- TMY (Typical Meteorological Year) data processing

### ⚡ Solar Potential & Generation Estimation
- PVLib-based solar calculations
- Hour-by-hour energy production modeling
- Performance ratio calculations
- Temperature coefficient adjustments
- System loss analysis
- Degradation modeling over project lifetime
- Module selection and optimization

### 📐 AutoCAD Layout Design
- Automated solar array layout generation
- Setback and spacing calculations
- Module string configuration
- Inverter placement optimization
- Cable routing design
- Export to DXF/DWG formats

### 🔌 BOS Component Selection & Electrical Design
- Module database and selection
- Inverter sizing and selection
- String configuration optimization
- Combiner box and junction box design
- Transformer sizing
- AC/DC cable sizing
- Protection equipment specification
- Lightning protection system design

### 💰 Financial Analysis & PPA Modeling
- LCOE (Levelized Cost of Energy) calculations
- NPV and IRR analysis
- PPA rate optimization
- Cash flow projections (25+ years)
- Tax incentive modeling
- Debt service coverage ratios
- Sensitivity analysis
- Risk-adjusted returns

### 📊 Comprehensive Reporting
- Executive summary reports
- Technical feasibility reports
- Financial model outputs
- Energy production forecasts
- Risk assessment reports
- Export to PDF, Excel, and PowerPoint

## Technology Stack

- **Frontend**: Streamlit (Interactive web interface)
- **Backend**: Python 3.10+
- **Data Processing**: Pandas, NumPy, SciPy
- **Geospatial**: GeoPandas, Shapely, Folium, PyProj
- **Solar Calculations**: PVLib, PySolar
- **Visualization**: Plotly, Matplotlib, Seaborn
- **Database**: SQLAlchemy (PostgreSQL/SQLite)
- **API Integration**: HTTPX, Requests
- **Deployment**: Docker, Streamlit Cloud, AWS

## Quick Start

### Prerequisites

- Python 3.10 or higher
- pip or uv package manager
- Git
- (Optional) PostgreSQL database
- (Optional) Docker for containerized deployment

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform
```

2. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

5. **Run the application**
```bash
streamlit run src/app.py
```

The application will be available at `http://localhost:8501`

## Documentation

- **[Installation Guide](INSTALLATION.md)** - Detailed setup instructions
- **[User Guide](USER_GUIDE.md)** - How to use the platform
- **[API Documentation](API_DOCUMENTATION.md)** - Module and API reference
- **[Architecture](ARCHITECTURE.md)** - System design and architecture
- **[Contributing](CONTRIBUTING.md)** - Contribution guidelines
- **[Security](SECURITY.md)** - Security policies and reporting
- **[Changelog](CHANGELOG.md)** - Version history and updates

## Project Structure

```
solar-ppa-financial-platform/
├── src/                          # Source code
│   ├── app.py                   # Main Streamlit application
│   ├── components/              # UI components
│   ├── modules/                 # Core functionality modules
│   │   ├── geospatial/         # Geospatial analysis
│   │   ├── solar/              # Solar calculations
│   │   ├── financial/          # Financial modeling
│   │   ├── weather/            # Weather data integration
│   │   └── cad/                # CAD design tools
│   ├── database/               # Database models and migrations
│   ├── utils/                  # Utility functions
│   └── config/                 # Configuration files
├── tests/                       # Unit and integration tests
├── docs/                        # Documentation source
├── scripts/                     # Deployment and utility scripts
├── data/                        # Sample data and resources
├── docker/                      # Docker configuration
├── requirements.txt            # Python dependencies
├── pyproject.toml             # Project configuration
├── Dockerfile                  # Docker image definition
└── README.md                   # This file
```

## Use Cases

### For Solar Developers
- Rapid site feasibility assessment
- Accurate energy production forecasting
- Optimized system design
- Financial viability analysis

### For Financial Analysts
- PPA rate optimization
- Risk-adjusted return calculations
- Sensitivity and scenario analysis
- Investment decision support

### For Engineering Teams
- Detailed electrical design
- Component selection and optimization
- Shadow analysis and mitigation
- Technical documentation generation

### For Project Managers
- Comprehensive project reporting
- Timeline and milestone tracking
- Risk assessment and mitigation
- Stakeholder communication tools

## API Keys Required

To fully utilize the platform, you'll need API keys from:

- **NREL Developer Network** (Free): https://developer.nrel.gov/signup/
- **NASA POWER** (No key required, rate limited)
- **Visual Crossing Weather** (Free tier available): https://www.visualcrossing.com/
- **OpenWeatherMap** (Free tier available): https://openweathermap.org/api
- **Solcast** (Free tier available): https://solcast.com/
- **Mapbox** (Free tier available): https://www.mapbox.com/
- (Optional) **Google Maps API**: https://developers.google.com/maps

Configure these keys in your `.env` file (see `.env.example` for reference).

## Deployment

The platform can be deployed in multiple ways:

### Streamlit Cloud (Recommended for Quick Start)
```bash
# See docs/deployment/streamlit_cloud.md
```

### Docker
```bash
docker build -t solar-ppa-platform .
docker run -p 8501:8501 solar-ppa-platform
```

### AWS, Google Cloud, or Azure
See detailed deployment guides in the `docs/deployment/` directory.

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details on:

- Code of conduct
- Development workflow
- Coding standards
- Testing requirements
- Pull request process

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_solar_calculations.py
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Documentation**: https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/docs
- **Issues**: https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues
- **Discussions**: https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/discussions

## Acknowledgments

- PVLib Python library for solar calculations
- NREL for renewable energy data and APIs
- NASA POWER for global weather data
- The open-source community for excellent tools and libraries

## Roadmap

- [ ] Machine learning-based energy prediction
- [ ] Real-time monitoring integration
- [ ] Multi-site portfolio management
- [ ] Advanced optimization algorithms
- [ ] Mobile application
- [ ] API for third-party integrations
- [ ] Multi-language support
- [ ] Advanced 3D visualization

## Citation

If you use this platform in your research or project, please cite:

```bibtex
@software{solar_ppa_platform_2025,
  author = {ganeshgowri-ASA},
  title = {Solar PPA Financial Platform},
  year = {2025},
  url = {https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform}
}
```

---

**Made with ☀️ for a sustainable future**
