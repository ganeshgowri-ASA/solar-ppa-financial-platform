# ☀️ Solar PPA Financial Platform

Comprehensive Solar PPA Financial Modeling and Analysis Platform for renewable energy project development.

## 🌟 Overview

A complete end-to-end platform for solar project development, from initial site survey to detailed bankability analysis. Built with production-ready code, comprehensive testing, and professional UI.

### Key Features

- **📍 Site Survey**: Interactive Folium maps with polygon/rectangle/freehand drawing, Google Maps geocoding, area calculations
- **☁️ Shadow Analysis**: 3D shadow casting with pybdshadow, pvlib sun path analysis, IEC 61724 shading coefficients
- **⚠️ Risk Assessment**: Earthquake/flood/cyclone/lightning/hailstorm/landslide scoring with mitigation recommendations
- **🌤️ Weather Integration**: OpenWeatherMap, Tomorrow.io, Open-Meteo APIs for GHI/DNI/DHI and weather data
- **⚡ Solar Potential**: PVLIB-based calculations, P50/P90 analysis, 8760-hour simulation, optimal tilt/azimuth
- **📐 CAD Layout**: DXF import/export with ezdxf, automatic array layout, row spacing optimization
- **🔌 BOS Selection**: Module/inverter/cable databases, inverter sizing (DC:AC 1.1-1.3), string configuration
- **💰 Financial Modeling**: 25-year cash flows matching exact targets, IRR/NPV/LCOE/DSCR/ROE/ROA metrics
- **📊 Report Generation**: Multi-format export (PDF/Word/PowerPoint/Excel) for technical and bankability reports

## 📊 Reference Financial Targets

| Parameter | Target Value |
|-----------|-------------|
| CAPEX | ₹48,000/kW |
| OPEX | 1.25% of CAPEX annually |
| Debt | 70% @ 9.75% for 7 years |
| PPA Tariff | ₹7.00/kWh |
| PPA Escalation | 3% annually |
| Target IRR | 44.58% |
| Target LCOE | ₹3.83/kWh |
| Target Payback | 2.17 years |

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run application
cd streamlit_app
streamlit run Home.py
```

## 📚 Module Documentation

### Financial Modeling

```python
from modules.financial_modeling import FinancialModel
from modules.financial_modeling.financial_model import FinancialParameters

params = FinancialParameters(
    capacity_kw=1000,
    annual_generation_kwh=1500000,
    capex_per_kw=48000,
    opex_percentage=1.25,
    debt_percentage=70.0,
    debt_interest_rate=9.75,
    ppa_tariff=7.0
)

model = FinancialModel(params)
results = model.run_complete_analysis()
```

### Site Survey

```python
from modules.site_survey import SiteSurvey

survey = SiteSurvey()
survey.set_coordinates([(lat1, lon1), (lat2, lon2), ...])
area = survey.get_area("sqm")
```

### Risk Assessment

```python
from modules.risk_assessment import RiskAnalyzer

analyzer = RiskAnalyzer()
results = analyzer.assess_all_risks(latitude, longitude, elevation)
```

## 🔧 Technical Stack

- **Backend**: Python, NumPy, Pandas, SciPy
- **Solar**: pvlib, pybdshadow
- **GIS**: Folium, GeoPandas, Shapely, googlemaps
- **Visualization**: Plotly, Matplotlib
- **Database**: SQLAlchemy, SQLite
- **Reports**: ReportLab, python-docx, python-pptx, openpyxl
- **UI**: Streamlit

## 📋 Standards Compliance

- **IEC 61724**: Photovoltaic system performance
- **IEC 62305**: Lightning protection
- **IS 875**: Wind load design
- **IS 1893**: Seismic zones
- **NEC/IEC**: Electrical codes

## 📝 License

MIT License - see LICENSE file for details.

---

**Built with ❤️ for the renewable energy industry**
