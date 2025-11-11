# ☀️ Solar PPA Financial Platform

A comprehensive, production-ready Streamlit application for analyzing and modeling solar Power Purchase Agreement (PPA) projects. This platform provides professional financial analysis tools with an intuitive UI/UX for developers, investors, and energy professionals.

## 🌟 Features

### Multi-Module Analysis System
- **Module 1: Site Assessment** - Evaluate location, solar potential, and technical feasibility
- **Module 2: Energy Modeling** - Model energy production and system performance
- **Module 3: Cost Estimation** - Calculate CAPEX, OPEX, and lifecycle costs
- **Module 4: Financial Modeling** - Analyze NPV, IRR, payback period, and LCOE
- **Module 5: Risk Analysis** - Identify risks and perform sensitivity analysis
- **Module 6: Contract Terms** - Define PPA structure and conditions
- **Module 7: Reporting** - Generate comprehensive reports
- **Module 8: Dashboard** - Interactive visualizations and KPIs

### Professional UI/UX
- 🎨 Custom CSS styling with responsive design
- 📱 Mobile-friendly layout
- 🌙 Dark mode support
- 📊 Interactive Plotly charts
- 📋 Sortable and filterable data tables
- 💾 Project save/load functionality
- 📥 Export to Excel, CSV, and Markdown
- 🔔 Toast notifications and loading indicators
- ♿ Accessibility-compliant design

### Data Management
- Session state persistence across pages
- Project data import/export (JSON)
- Real-time validation and error handling
- Comprehensive data flow between modules
- Automatic calculations and updates

## 🚀 Quick Start

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

### Running the Application

**Launch the Streamlit app:**
```bash
cd streamlit_app
streamlit run Home.py
```

The application will open in your default browser at `http://localhost:8501`

## 📖 User Guide

### Getting Started

1. **Set Project Name** - On the Home page, enter a descriptive name for your project
2. **Complete Modules Sequentially** - Navigate through modules 1-8 for best results
3. **Input Data** - Fill in required fields with your project-specific data
4. **Review Results** - View calculations, charts, and tables in real-time
5. **Generate Reports** - Export comprehensive documentation from Module 7
6. **Monitor Dashboard** - Track overall project health in Module 8

### Data Flow

The modules are designed to flow logically:

```
Site Assessment → Energy Modeling → Cost Estimation →
Financial Modeling → Risk Analysis → Contract Terms →
Reporting → Dashboard
```

Each module uses data from previous modules, creating a comprehensive analysis pipeline.

### Key Features by Module

#### Module 1: Site Assessment
- Location coordinates and mapping
- Solar irradiance data input
- Shading analysis
- Installation specifications
- Site feasibility evaluation

#### Module 2: Energy Modeling
- System capacity configuration
- Performance ratio and degradation
- Monthly and annual generation forecasts
- Lifetime energy projections
- Loss factor analysis

#### Module 3: Cost Estimation
- Detailed CAPEX breakdown (equipment, installation, soft costs)
- Annual OPEX calculation (O&M, insurance, monitoring)
- Cost per watt and cost per kW metrics
- Interactive cost breakdown visualization

#### Module 4: Financial Modeling
- NPV and IRR calculations
- Payback period analysis
- LCOE computation
- Cash flow projections
- Sensitivity analysis
- Revenue modeling with escalation

#### Module 5: Risk Analysis
- Risk register (technical, financial, regulatory)
- Risk probability vs. impact matrix
- Sensitivity analysis on key variables
- Scenario modeling (best/base/worst case)
- Mitigation strategy documentation

#### Module 6: Contract Terms
- PPA structure selection
- Payment terms and escalation
- Performance guarantees
- Termination clauses
- Insurance requirements
- O&M responsibility definition

#### Module 7: Reporting
- Executive summary generation
- Technical report
- Financial report
- Full data export (Excel with multiple sheets)
- Markdown and PDF export capabilities

#### Module 8: Dashboard
- Real-time KPI tracking
- Interactive charts and visualizations
- Module completion status
- Financial performance overview
- Risk summary
- Quick navigation to other modules

## 🛠️ Technical Architecture

### Directory Structure

```
solar-ppa-financial-platform/
├── streamlit_app/
│   ├── Home.py                      # Main entry point
│   ├── pages/                       # Module pages
│   │   ├── 1_Site_Assessment.py
│   │   ├── 2_Energy_Modeling.py
│   │   ├── 3_Cost_Estimation.py
│   │   ├── 4_Financial_Modeling.py
│   │   ├── 5_Risk_Analysis.py
│   │   ├── 6_Contract_Terms.py
│   │   ├── 7_Reporting.py
│   │   └── 8_Dashboard.py
│   ├── components/                  # Reusable UI components
│   │   ├── sidebar.py
│   │   ├── footer.py
│   │   ├── charts.py
│   │   ├── data_tables.py
│   │   └── file_handlers.py
│   ├── utils/                       # Utility modules
│   │   ├── session_state.py
│   │   ├── styling.py
│   │   ├── validators.py
│   │   └── data_export.py
│   └── assets/                      # Static assets
│       ├── custom.css
│       └── logo.png
├── .streamlit/
│   └── config.toml                  # Streamlit configuration
├── requirements.txt                 # Python dependencies
├── README.md                        # This file
└── LICENSE                          # License file
```

### Key Technologies

- **Streamlit** - Web framework
- **Pandas** - Data manipulation
- **NumPy** - Numerical calculations
- **Plotly** - Interactive visualizations
- **OpenPyXL** - Excel export
- **Folium** - Map visualizations (optional)

## 📊 Default Values and Assumptions

### Typical Cost Ranges (2024)
- Solar panels: $0.40-0.70/W
- Total installed cost: $1.50-2.50/W
- Annual O&M: $15-25/kW/year

### Financial Targets
- NPV: Positive (>$0)
- IRR: >10-12%
- Payback period: <10 years
- LCOE: <$0.10/kWh

### Performance Parameters
- Panel efficiency: 18-22%
- Performance ratio: 75-85%
- Degradation rate: 0.4-0.8% annually
- Inverter efficiency: 95-98%

## 🔒 Data Security

- All data is stored locally in session state
- No external data transmission (unless explicitly exported)
- Project files saved in JSON format
- User-controlled data export and import

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For questions, issues, or feature requests:
- **Issues**: [GitHub Issues](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues)
- **Documentation**: See inline help text in each module
- **Discussions**: [GitHub Discussions](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/discussions)

## 🙏 Acknowledgments

- NREL PVWatts for solar resource data methodology
- Streamlit community for excellent documentation
- Contributors and users providing feedback

## 🔄 Version History

### v1.0.0 (2024)
- Initial release
- All 8 core modules implemented
- Professional UI/UX with custom styling
- Comprehensive reporting and export features
- Interactive dashboard
- Full session state management

## 📚 Additional Resources

- [NREL PVWatts Calculator](https://pvwatts.nrel.gov/)
- [Solargis Solar Resource Data](https://solargis.com/)
- [SEIA Solar Market Reports](https://www.seia.org/research-resources/solar-market-insight-report)
- [IEA Renewable Energy Resources](https://www.iea.org/topics/renewables)

---

**Built with ❤️ for the solar energy community**
