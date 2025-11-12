# ☀️ Solar PPA Financial Platform

Professional-grade web application for comprehensive solar PV project development, combining advanced analysis modules with AI-powered insights.

## 🌟 Features

### Core Modules

1. **📍 Site Survey & Geospatial Analysis**
   - Comprehensive site assessment and terrain evaluation
   - Geospatial analysis with boundary mapping
   - Accessibility and infrastructure assessment
   - Site suitability scoring

2. **🌓 Shadow Analysis System**
   - Advanced shading loss calculations
   - 3D modeling and visualization
   - Hourly/daily/monthly/annual analysis
   - Sun path simulation
   - Energy loss estimation

3. **🌤️ Weather Parameters Integration**
   - Multi-source weather data (OpenWeatherMap, NREL, Visual Crossing)
   - Solar resource assessment (GHI, DNI, DHI)
   - TMY (Typical Meteorological Year) data
   - Climate zone classification

4. **⚠️ Natural Calamities Risk Assessment**
   - Cyclone/hurricane risk analysis
   - Earthquake and seismic zone assessment
   - Flood risk evaluation
   - Lightning and hail risk assessment
   - Comprehensive mitigation recommendations

5. **⚡ Solar Potential Analysis**
   - Detailed energy production forecasts
   - Capacity factor calculations
   - Specific yield estimation
   - Performance ratio analysis
   - 25-year degradation modeling

6. **💰 Financial Modeling Platform**
   - Complete CAPEX and OPEX calculations
   - NPV, IRR, and ROI analysis
   - LCOE (Levelized Cost of Energy) calculation
   - 25-year cash flow projections
   - Debt-equity financing modeling
   - Sensitivity and scenario analysis

7. **📑 Report Generation System**
   - Professional PDF reports
   - Executive summaries
   - Technical design documentation
   - Financial analysis reports
   - Customizable report templates

8. **🤖 AI Orchestration Layer**
   - Intelligent project insights
   - Automated recommendations
   - Risk identification and opportunities
   - System design optimization

## 🏗️ Architecture

### Backend (FastAPI + SQLAlchemy)
- **Models**: Comprehensive database models for all entities
- **Services**: Modular business logic for each analysis module
- **API**: RESTful API with full CRUD operations
- **Database**: PostgreSQL with Alembic migrations
- **Cache**: Redis for performance optimization

### Frontend (Streamlit + HTML)
- **Streamlit App**: Interactive multi-page application
- **Genspark Interface**: Modern HTML landing page
- **Real-time Analysis**: Live calculations and visualizations
- **Data Visualization**: Charts, maps, and dashboards

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- PostgreSQL 12+
- Redis (optional, for caching)
- Git

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
pip install -e .
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Initialize database:**
```bash
# Ensure PostgreSQL is running
python -c "from backend.config.database import init_db; init_db()"
```

### Running the Application

#### Option 1: Using Docker (Recommended)

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

Services will be available at:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Streamlit**: http://localhost:8501
- **Genspark**: Open `frontend/genspark/index.html`

#### Option 2: Manual Start

**Terminal 1 - API Server:**
```bash
make run-api
# Or: uvicorn backend.api.main:app --reload
```

**Terminal 2 - Streamlit Frontend:**
```bash
make run-frontend
# Or: streamlit run frontend/streamlit/app.py
```

## 📖 Usage

### Creating a New Project

1. Navigate to **New Project** page
2. Fill in project details:
   - Name, location (lat/long), system capacity
   - Project type (rooftop, ground-mount, floating, hybrid)
3. Click "Create Project"

### Running Complete Analysis

```python
# Via API
POST /api/projects/{project_id}/complete-analysis
```

Or use the Streamlit interface:
1. Select project from Dashboard
2. Navigate through each module:
   - Site Survey
   - Shadow Analysis
   - Weather Data
   - Risk Assessment
   - Solar Potential
   - Financial Model
3. Generate comprehensive report

### API Documentation

Interactive API documentation available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Testing

### Run All Tests
```bash
make test
```

### Run Specific Test Categories
```bash
make test-unit           # Unit tests only
make test-integration    # Integration tests
make test-e2e           # End-to-end tests
```

### Generate Coverage Report
```bash
make coverage
```

## 🛠️ Development

### Code Quality

```bash
# Format code
make format

# Lint code
make lint

# Type check
make type-check
```

### Project Structure

```
solar-ppa-financial-platform/
├── backend/
│   ├── api/                 # FastAPI application
│   │   ├── main.py         # Main API app
│   │   └── schemas.py      # Pydantic schemas
│   ├── config/             # Configuration
│   │   ├── database.py     # Database setup
│   │   └── settings.py     # App settings
│   ├── models/             # SQLAlchemy models
│   │   ├── project.py
│   │   ├── site_survey.py
│   │   ├── shadow_analysis.py
│   │   ├── weather.py
│   │   ├── risk_assessment.py
│   │   ├── financial.py
│   │   └── report.py
│   ├── services/           # Business logic
│   │   ├── site_survey_service.py
│   │   ├── shadow_service.py
│   │   ├── weather_service.py
│   │   ├── risk_service.py
│   │   ├── solar_analysis_service.py
│   │   ├── financial_service.py
│   │   ├── report_service.py
│   │   └── ai_service.py
│   └── utils/              # Utility functions
├── frontend/
│   ├── streamlit/          # Streamlit app
│   │   └── app.py
│   └── genspark/           # HTML interface
│       └── index.html
├── tests/
│   ├── unit/               # Unit tests
│   ├── integration/        # Integration tests
│   └── e2e/               # End-to-end tests
├── data/                   # Data storage
│   ├── uploads/
│   ├── reports/
│   └── cache/
├── deployment/             # Deployment configs
│   ├── docker/
│   └── kubernetes/
├── docs/                   # Documentation
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── setup.py
├── Makefile
└── README.md
```

## 📊 Key Technologies

- **Backend**: FastAPI, SQLAlchemy, Pydantic
- **Frontend**: Streamlit, HTML/CSS/JavaScript
- **Database**: PostgreSQL
- **Cache**: Redis
- **Solar Analysis**: pvlib, pysolar, sunpy
- **Geospatial**: geopandas, shapely, folium
- **Financial**: numpy-financial
- **Visualization**: plotly, matplotlib
- **Reports**: reportlab, weasyprint
- **AI**: OpenAI, Anthropic

## 🌍 Environment Variables

See `.env.example` for all configuration options:

- **API Keys**: Weather APIs, Google Maps, AI services
- **Database**: Connection strings
- **Analysis Parameters**: Default values for calculations
- **Feature Flags**: Enable/disable modules

## 📈 Performance

- **Concurrent Requests**: Handled via FastAPI async
- **Caching**: Redis for weather data and calculations
- **Database**: Connection pooling with SQLAlchemy
- **Optimization**: Vectorized calculations with NumPy

## 🔒 Security

- **API Authentication**: JWT tokens (configurable)
- **Database**: Parameterized queries (SQL injection protection)
- **CORS**: Configurable origins
- **Environment Variables**: Sensitive data in .env
- **Input Validation**: Pydantic schemas

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Solar PPA Development Team**

## 🙏 Acknowledgments

- NREL for solar resource data APIs
- pvlib community for solar calculations
- OpenWeatherMap for weather data
- All open-source contributors

## 📞 Support

For support, email support@solarppa.com or open an issue on GitHub.

## 🗺️ Roadmap

- [ ] Advanced AutoCAD/DXF export
- [ ] 3D visualization with Three.js
- [ ] Mobile app (React Native)
- [ ] Real-time monitoring integration
- [ ] Multi-language support
- [ ] Advanced ML models for predictions
- [ ] Blockchain for PPA contracts

---

**Made with ☀️ for a sustainable future**
