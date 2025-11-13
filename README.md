# ☀️ Solar PPA Financial Platform

A comprehensive, standalone Streamlit application for analyzing and modeling Solar Power Purchase Agreement (PPA) projects. This platform provides end-to-end analysis from initial site survey through financial modeling, risk assessment, and AI-powered insights.

## 🚀 Features

### Complete Analysis Workflow

1. **📍 Site Survey** - Capture detailed site information and specifications
2. **🌤️ Shadow Analysis** - Evaluate shading impacts and optimal panel placement
3. **🌦️ Weather Integration** - Access location-specific weather data and solar radiation
4. **⚡ Solar Potential** - Calculate energy production estimates and system sizing
5. **💰 Financial Modeling** - Detailed financial projections with NPV, IRR, LCOE, and ROI
6. **⚠️ Risk Assessment** - Comprehensive risk analysis across all project dimensions
7. **📄 Report Generation** - Professional HTML/PDF reports with all findings
8. **🤖 AI Insights** - Data-driven recommendations for project optimization
9. **🧪 Module Testing (AMMON-001)** - NH₃ exposure testing per IEC 62716 standards

### Key Capabilities

- **Standalone Operation** - All calculations embedded, no external APIs required
- **Interactive Visualizations** - Beautiful charts and graphs using Plotly
- **Session State Management** - Seamless data flow across modules
- **Data Export** - CSV and HTML export for further analysis
- **Production-Ready** - Optimized for Streamlit Cloud deployment

## 📁 Project Structure

```
solar-ppa-financial-platform/
├── app.py                          # Main application entry point
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── pages/                          # Streamlit multipage structure
│   ├── 1_Site_Survey.py
│   ├── 2_Shadow_Analysis.py
│   ├── 3_Weather_Integration.py
│   ├── 4_Solar_Potential.py
│   ├── 5_Financial_Modeling.py
│   ├── 6_Risk_Assessment.py
│   ├── 7_Report_Generation.py
│   └── 8_AI_Insights.py
├── utils/                          # Utility modules
│   ├── __init__.py
│   ├── config.py                   # Configuration constants
│   ├── solar_calculations.py       # Solar energy calculations
│   ├── financial_calculations.py   # Financial modeling
│   ├── weather_data.py            # Weather data generation
│   ├── risk_assessment.py         # Risk analysis
│   ├── report_generator.py        # Report generation
│   ├── database_manager.py        # NH3 test database
│   └── iec_62716_testing.py       # NH3 testing calculations
├── tests/                          # Unit tests
│   ├── test_iec_62716.py
│   ├── test_database_manager.py
│   └── test_module_quality_risk.py
├── data/                           # Data storage
│   └── nh3_tests.db               # NH3 test database
└── docs/                           # Documentation
    └── AMMON-001_NH3_Testing_Guide.md
```

## 🛠️ Installation

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd solar-ppa-financial-platform
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Access the application**
   - Open your browser to `http://localhost:8501`

## ☁️ Streamlit Cloud Deployment

### Quick Deploy

1. **Fork/Clone this repository** to your GitHub account

2. **Go to Streamlit Cloud**
   - Visit [share.streamlit.io](https://share.streamlit.io)
   - Sign in with your GitHub account

3. **Deploy the app**
   - Click "New app"
   - Select your repository
   - Set main file path: `app.py`
   - Click "Deploy"

### Configuration

The app is configured with:
- Python 3.8+
- All dependencies in `requirements.txt`
- No environment variables required
- No secrets needed (fully standalone)

## 📊 Usage Guide

### Getting Started

1. **Start with Site Survey**
   - Enter project name and location
   - Provide latitude/longitude
   - Fill in site characteristics
   - Enter electrical infrastructure details
   - Set system preferences

2. **Complete Shadow Analysis**
   - Add obstacles (buildings, trees, etc.)
   - View shadow impact visualization
   - Optimize panel placement

3. **Generate Weather Data**
   - Automatic climate zone analysis
   - Monthly weather patterns
   - Extreme weather risk assessment

4. **Calculate Solar Potential**
   - System sizing recommendations
   - Energy production estimates
   - Environmental impact analysis

5. **Run Financial Modeling**
   - Enter cost parameters
   - Define PPA structure
   - Calculate NPV, IRR, LCOE
   - Analyze customer savings

6. **Assess Risks**
   - Technical risk evaluation
   - Financial risk analysis
   - Regulatory compliance check
   - Environmental factors
   - Operational risks

7. **Generate Reports**
   - Professional HTML reports
   - Export data to CSV
   - Share with stakeholders

8. **Review AI Insights**
   - Get optimization recommendations
   - Prioritized action items
   - Implementation roadmap

9. **Module Quality Testing (AMMON-001)**
   - Create NH₃ exposure test sessions
   - Track module samples through testing
   - Record exposure cycles and measurements
   - Analyze degradation trends
   - Generate IEC 62716 compliance reports
   - Integrate with risk assessment

   See [AMMON-001 NH3 Testing Guide](docs/AMMON-001_NH3_Testing_Guide.md) for detailed documentation.

## 🧮 Calculation Methodology

### Solar Calculations
- Solar position algorithms (altitude/azimuth)
- Panel orientation optimization
- Shadow loss analysis
- Monthly/annual production modeling
- System degradation (0.5%/year)

### Financial Modeling
- Net Present Value (NPV)
- Internal Rate of Return (IRR)
- Levelized Cost of Energy (LCOE)
- Payback period analysis
- 5-year MACRS depreciation
- Federal Investment Tax Credit (ITC)

### Risk Assessment
- Multi-dimensional risk scoring
- Monte Carlo simulation (1,000 runs)
- Risk-weighted analysis
- Mitigation recommendations
- Module quality risk based on NH₃ testing

### NH₃ Exposure Testing (IEC 62716)
- Exposure cycle tracking (500 ppm NH₃, 50°C, 85% RH)
- Automated degradation calculations (Voc, Isc, Pmax, FF)
- Pass/fail criteria validation (≤5% power degradation)
- Trend analysis and anomaly detection
- Compliance reporting and certification
- QA audit trail

## 📈 Key Metrics

The platform calculates and displays:

- **Technical Metrics**
  - Annual energy production (kWh)
  - Capacity factor (%)
  - Performance ratio
  - CO₂ offset (metric tons)

- **Financial Metrics**
  - Total system cost
  - Net Present Value (NPV)
  - Internal Rate of Return (IRR)
  - Payback period
  - LCOE ($/kWh)
  - 25-year savings

- **Risk Metrics**
  - Overall risk score (0-1)
  - Risk rating (A-F)
  - Category breakdown
  - P10/P50/P90 scenarios

## 🎨 Customization

### Modify Constants

Edit `utils/config.py` to adjust:
- Panel specifications
- System losses
- Financial assumptions
- Risk weights

### Add Custom Calculations

Create new functions in:
- `utils/solar_calculations.py`
- `utils/financial_calculations.py`
- Other utility modules

### Customize Styling

Modify CSS in individual page files or `app.py`

## 🐛 Troubleshooting

### Common Issues

**Issue: "ModuleNotFoundError"**
- Solution: Ensure all dependencies are installed: `pip install -r requirements.txt`

**Issue: "Page not found"**
- Solution: Check that all files in `pages/` directory are named correctly (must start with number_)

**Issue: "Data not persisting between pages"**
- Solution: All data is stored in `st.session_state` - ensure you're accessing the correct keys

**Issue: "Charts not displaying"**
- Solution: Ensure Plotly is installed and up-to-date

## 📝 Development

### Running Tests

The platform includes comprehensive unit tests for the NH₃ testing system:

```bash
# Run all tests
python -m unittest discover tests -v

# Run specific test modules
python -m unittest tests.test_iec_62716 -v
python -m unittest tests.test_database_manager -v
python -m unittest tests.test_module_quality_risk -v
```

Test coverage:
- 21 tests for IEC 62716 calculations
- 11 tests for database operations
- 11 tests for risk assessment
- Total: 43 unit tests

### Adding New Features

1. Create new utility function in appropriate `utils/` file
2. Import in page file
3. Add UI components in page
4. Store results in `st.session_state`
5. Add unit tests in `tests/`
6. Update README

### Code Style

- Follow PEP 8 guidelines
- Use type hints where applicable
- Add docstrings to functions
- Keep functions focused and modular
- Maintain test coverage

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is provided as-is for educational and commercial use.

## ⚠️ Disclaimer

This platform provides estimates based on industry-standard models and assumptions. All calculations should be verified by qualified professionals before making investment decisions. The platform does not constitute financial, legal, or engineering advice.

## 🔗 Resources

- [Streamlit Documentation](https://docs.streamlit.io)
- [Plotly Documentation](https://plotly.com/python/)
- [Solar Energy Industries Association (SEIA)](https://www.seia.org/)
- [National Renewable Energy Laboratory (NREL)](https://www.nrel.gov/)

## 📧 Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Contact the development team

## 🎯 Roadmap

Completed:
- [x] NH₃ exposure testing (IEC 62716 AMMON-001)
- [x] Module quality risk assessment
- [x] Comprehensive unit tests
- [x] Database persistence for test data

Future enhancements:
- [ ] Integration with weather APIs (NREL, NASA POWER)
- [ ] Battery storage analysis
- [ ] Multi-site portfolio analysis
- [ ] Advanced optimization algorithms
- [ ] Real-time monitoring integration
- [ ] Enhanced PDF generation
- [ ] Mobile-responsive design improvements
- [ ] Additional IEC testing protocols (salt mist, damp heat, etc.)
- [ ] Module certification management system

---

**Built with ❤️ using Streamlit**

Version 1.0 | Last Updated: 2024
