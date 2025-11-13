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
9. **🏜️ Desert Climate Analysis (DESERT-001)** - Specialized analysis for desert environments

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
│   └── 9_Desert_Climate_Analysis.py # DESERT-001 Protocol
├── utils/                          # Utility modules
│   ├── __init__.py
│   ├── config.py                   # Configuration constants
│   ├── solar_calculations.py       # Solar energy calculations
│   ├── financial_calculations.py   # Financial modeling
│   ├── weather_data.py            # Weather data generation
│   ├── risk_assessment.py         # Risk analysis
│   ├── report_generator.py        # Report generation
│   └── desert_climate.py          # DESERT-001: Desert climate analysis
└── tests/                          # Test suite
    ├── __init__.py
    ├── conftest.py                # Test configuration and fixtures
    └── test_desert_climate.py     # Desert climate module tests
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

6. **Run tests** (optional)
   ```bash
   pytest tests/ -v
   ```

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

9. **Analyze Desert Climate (DESERT-001)**
   - Identify desert climate zone
   - Calculate desert-adjusted solar potential
   - Assess desert-specific environmental risks
   - Optimize cleaning frequency and costs
   - Generate desert weather profiles

## 🏜️ DESERT-001 Protocol: Desert Climate Analysis

### Overview

The DESERT-001 protocol provides specialized analysis for solar PPA projects in desert environments. This module addresses unique challenges including dust soiling, extreme temperatures, water scarcity, and infrastructure limitations.

### Features

#### 1. **Desert Zone Identification**
- Automatic classification into four desert climate zones:
  - **Hot Dry Desert** (e.g., Sahara, Arabian)
  - **Hot Semi-Arid** (e.g., Southwestern USA)
  - **Cold Desert** (e.g., Gobi, Great Basin)
  - **Coastal Desert** (e.g., Atacama, Namib)

#### 2. **Desert-Adjusted Solar Potential**
- Zone-specific solar radiation profiles
- Dust soiling impact calculations
- Temperature coefficient adjustments
- Monthly production with desert multipliers
- 25-year degradation modeling

#### 3. **Environmental Risk Assessment**
- **Sandstorm Risk**: Frequency and severity analysis
- **Extreme Heat Risk**: Temperature impact on performance
- **Water Scarcity Risk**: Cleaning and maintenance constraints
- **Infrastructure Risk**: Grid reliability and road access
- **Labor Availability Risk**: Skilled workforce challenges

#### 4. **Desert O&M Cost Analysis**
- Desert-specific cost multipliers (15-40% higher)
- 25-year cost projections with escalation
- Comparison with baseline O&M costs
- Zone-based maintenance planning

#### 5. **Cleaning Frequency Optimization**
- Cost-benefit analysis for different cleaning schedules
- Revenue impact from dust soiling
- Optimal frequency recommendations
- ROI calculations for cleaning investments

#### 6. **Desert Weather Profiling**
- Monthly temperature, radiation, and humidity
- Seasonal variation modeling
- Dust risk assessment by month
- Zone-specific weather patterns

### Desert Climate Zones

| Zone | Temp Range (°C) | Dust Risk | Avg Radiation (kWh/m²/day) | Cleaning Frequency |
|------|----------------|-----------|----------------------------|-------------------|
| Hot Dry Desert | 25-50 | High | 7.5 | Every 14 days |
| Hot Semi-Arid | 20-45 | Moderate | 6.8 | Every 21 days |
| Cold Desert | -10 to 35 | Moderate | 6.2 | Every 28 days |
| Coastal Desert | 15-35 | Low | 6.0 | Every 30 days |

### Key Calculations

#### Dust Soiling Impact
```
dust_factor = base_soiling_factor × cleaning_frequency_adjustment
```
- Base factors: 0.92-0.97 (3-8% loss)
- Adjusted based on cleaning frequency vs. recommended

#### Temperature Impact
```
temp_factor = 1 + (temp_coefficient × (temp - 25°C))
```
- Temperature coefficients: -0.0038 to -0.0045
- Minimum threshold: 70% efficiency

#### Desert O&M Multiplier
- Hot Dry Desert: 1.4× (40% higher)
- Hot Semi-Arid: 1.25× (25% higher)
- Cold Desert: 1.2× (20% higher)
- Coastal Desert: 1.15× (15% higher)

### Risk Mitigation Recommendations

The module provides targeted recommendations based on risk assessment:

1. **High Dust Soiling Risk**
   - Automated cleaning systems
   - Anti-soiling coatings
   - Optimized cleaning schedules

2. **Extreme Temperature Risk**
   - High-temperature rated panels
   - Enhanced ventilation systems
   - Temperature monitoring

3. **Water Scarcity**
   - Waterless cleaning technologies
   - Water recycling systems
   - Dry cleaning methods

4. **Infrastructure Challenges**
   - Battery energy storage systems (BESS)
   - Local spare parts inventory
   - Redundant systems

5. **Labor Availability**
   - Remote monitoring systems
   - Local training partnerships
   - Automated maintenance

### Testing

The DESERT-001 protocol includes comprehensive test coverage:
- 85+ test cases across all functions
- Unit tests for individual calculations
- Integration tests for complete workflows
- Validation of edge cases and boundary conditions

Run tests with:
```bash
pytest tests/test_desert_climate.py -v
```

### Traceability

All analyses include:
- Protocol version (DESERT-001 v1.0)
- Input parameters and timestamps
- Calculation methodology references
- Validation checkpoints
- Session state tracking

### Validation & QA

The module implements:
- Input validation for all parameters
- Prerequisite checks before calculations
- Result range validation
- Consistency checks across modules
- Error handling and user feedback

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

Completed:
- [x] **DESERT-001 Protocol**: Desert climate analysis with specialized calculations
- [x] **Test Suite**: Comprehensive test coverage for all modules
- [x] **QA Framework**: Validation and traceability systems

Future enhancements:
- [ ] Integration with weather APIs (NREL, NASA POWER)
- [ ] Battery storage analysis
- [ ] Multi-site portfolio analysis
- [ ] Advanced optimization algorithms
- [ ] Real-time monitoring integration
- [ ] Enhanced PDF generation
- [ ] Mobile-responsive design improvements
- [ ] Additional climate protocols (coastal, tropical, extreme cold)

---

**Built with ❤️ using Streamlit**

Version 1.0 | Last Updated: 2024
