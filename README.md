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
9. **🧪 HF-001 Protocol Testing** - IEC 61215 MQT12 Humidity-Freeze qualification testing for PV modules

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
│   ├── 8_AI_Insights.py
│   └── 9_HF001_Protocol_Testing.py  # HF-001 testing protocol
├── utils/                          # Utility modules
│   ├── __init__.py
│   ├── config.py                   # Configuration constants
│   ├── solar_calculations.py       # Solar energy calculations
│   ├── financial_calculations.py   # Financial modeling
│   ├── weather_data.py            # Weather data generation
│   ├── risk_assessment.py         # Risk analysis
│   └── report_generator.py        # Report generation
├── protocols/                      # Testing protocols (IEC standards)
│   └── hf-001/                     # Humidity-Freeze Protocol
│       ├── __init__.py
│       ├── protocol.py             # Protocol implementation
│       ├── database.py             # Test data persistence
│       ├── visualizations.py       # Plotly charts
│       ├── schemas/                # JSON schemas
│       ├── data/                   # SQLite database
│       └── docs/                   # Protocol documentation
└── tests/                          # Unit tests
    ├── __init__.py
    ├── test_hf001_protocol.py
    └── test_hf001_database.py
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

9. **HF-001 Protocol Testing** (Optional - for module qualification)
   - Create new test with module information
   - Run IEC 61215 MQT12 humidity-freeze cycles
   - Monitor temperature/humidity data
   - Analyze pre/post electrical parameters
   - Generate QA reports and export test data

### HF-001 Humidity-Freeze Testing

The platform includes a comprehensive **IEC 61215 MQT12** testing module for PV module qualification:

**Test Conditions:**
- Temperature range: -40°C to +85°C
- Humidity: 85% RH at high temperature
- Standard: 10 cycles minimum
- Pass criteria: ≤5% power degradation

**Features:**
- ✅ JSON schema validation for data integrity
- ✅ SQLite database with complete traceability
- ✅ Interactive temperature/humidity visualizations
- ✅ Automated pass/fail evaluation
- ✅ Pre/post electrical parameter comparison
- ✅ QA report generation
- ✅ Test data export (JSON/CSV)
- ✅ Module test history tracking

**Documentation:** See `protocols/hf-001/docs/README.md` for detailed protocol documentation.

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

### Adding New Features

1. Create new utility function in appropriate `utils/` file
2. Import in page file
3. Add UI components in page
4. Store results in `st.session_state`
5. Update README

### Code Style

- Follow PEP 8 guidelines
- Use type hints where applicable
- Add docstrings to functions
- Keep functions focused and modular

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

Future enhancements:
- [ ] Integration with weather APIs (NREL, NASA POWER)
- [ ] Battery storage analysis
- [ ] Multi-site portfolio analysis
- [ ] Advanced optimization algorithms
- [ ] Real-time monitoring integration
- [ ] Enhanced PDF generation
- [ ] Mobile-responsive design improvements

---

**Built with ❤️ using Streamlit**

Version 1.0 | Last Updated: 2024
