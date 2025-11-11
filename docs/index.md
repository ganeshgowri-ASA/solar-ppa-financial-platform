# Solar PPA Financial Platform

Welcome to the comprehensive documentation for the Solar PPA Financial Platform - a professional-grade web application for solar PV project development and financial analysis.

## Overview

The Solar PPA Financial Platform is an integrated solution designed to streamline the entire solar project development lifecycle, from initial site assessment to financial modeling and Power Purchase Agreement (PPA) structuring.

### Key Capabilities

=== "Site Analysis"

    **Geospatial Assessment**

    - Interactive mapping and site selection
    - Terrain analysis and elevation profiling
    - Boundary definition and area calculations
    - Natural calamities risk assessment
    - Environmental impact analysis

=== "Solar Engineering"

    **Energy Production Modeling**

    - Multi-source weather data integration
    - PVLib-based solar calculations
    - Advanced shadow analysis
    - Hour-by-hour energy production
    - 25-year degradation modeling

=== "Financial Analysis"

    **PPA Optimization**

    - CAPEX/OPEX breakdown
    - LCOE calculations
    - NPV and IRR analysis
    - Cash flow projections
    - Sensitivity and scenario analysis

=== "Design Tools"

    **AutoCAD Integration**

    - Automated layout generation
    - String configuration optimization
    - BOS component selection
    - Electrical design tools
    - Export to DXF/DWG formats

## Features

### 🌍 Geospatial Analysis

Comprehensive site analysis with interactive mapping, terrain modeling, and risk assessment capabilities.

[Learn more about Site Survey →](user_guide/site_survey.md){ .md-button }

### ☀️ Solar Calculations

Industry-standard solar calculations using PVLib, with support for multiple weather data sources and advanced shading analysis.

[Learn more about Solar Analysis →](user_guide/solar_analysis.md){ .md-button }

### 💰 Financial Modeling

Complete financial analysis toolkit including PPA modeling, cash flow analysis, and risk assessment.

[Learn more about Financial Modeling →](user_guide/financial_modeling.md){ .md-button }

### 📐 Design Tools

Automated solar array layout design with AutoCAD integration and electrical design capabilities.

[Learn more about Design Tools →](user_guide/design_tools.md){ .md-button }

## Quick Links

<div class="grid cards" markdown>

-   :material-rocket-launch:{ .lg .middle } __Getting Started__

    ---

    Install and configure the platform in minutes

    [:octicons-arrow-right-24: Installation Guide](installation.md)

-   :material-book-open-variant:{ .lg .middle } __User Guide__

    ---

    Learn how to use all features of the platform

    [:octicons-arrow-right-24: User Guide](user_guide/index.md)

-   :material-api:{ .lg .middle } __API Reference__

    ---

    Complete API documentation for developers

    [:octicons-arrow-right-24: API Docs](api/index.md)

-   :material-cloud-upload:{ .lg .middle } __Deployment__

    ---

    Deploy to cloud platforms (AWS, GCP, Streamlit Cloud)

    [:octicons-arrow-right-24: Deployment Guide](deployment/index.md)

</div>

## Quick Start

Get up and running in 5 minutes:

```bash
# Clone the repository
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run the application
streamlit run src/app.py
```

Visit `http://localhost:8501` in your browser!

[Detailed Installation Guide →](installation.md){ .md-button .md-button--primary }

## Technology Stack

<div class="grid" markdown>

=== "Frontend"

    - **Streamlit** - Interactive web interface
    - **Plotly** - Interactive visualizations
    - **Folium** - Mapping and geospatial display

=== "Backend"

    - **Python 3.10+** - Core language
    - **Pandas** - Data processing
    - **NumPy** - Numerical computations
    - **PVLib** - Solar calculations

=== "Data"

    - **PostgreSQL** - Primary database
    - **SQLAlchemy** - ORM
    - **Redis** - Caching layer
    - **GeoPandas** - Geospatial data

=== "DevOps"

    - **Docker** - Containerization
    - **GitHub Actions** - CI/CD
    - **pytest** - Testing framework
    - **Black** - Code formatting

</div>

## Use Cases

### For Solar Developers

- **Rapid Feasibility Assessment**: Evaluate site suitability in minutes
- **Accurate Energy Forecasting**: Industry-standard solar calculations
- **Optimized System Design**: Maximize energy production and ROI
- **Professional Reports**: Generate investor-ready documentation

### For Financial Analysts

- **PPA Optimization**: Find optimal contract terms
- **Risk Assessment**: Comprehensive sensitivity analysis
- **Due Diligence**: Validate project assumptions
- **Investment Analysis**: NPV, IRR, and payback calculations

### For Engineering Teams

- **Detailed Design**: Complete electrical and structural design
- **Component Selection**: Optimize equipment choices
- **Shadow Analysis**: Identify and mitigate shading losses
- **Technical Documentation**: Auto-generated design documents

## Why Choose This Platform?

!!! success "Industry-Standard Calculations"
    Uses PVLib and validated algorithms used by leading solar companies worldwide.

!!! success "Open Source & Extensible"
    MIT licensed with modular architecture for easy customization and integration.

!!! success "Multi-Source Data"
    Integrates with NREL, NASA POWER, and commercial weather APIs for maximum accuracy.

!!! success "Production-Ready"
    Docker deployment, API access, and enterprise-grade security features.

## Community & Support

<div class="grid cards" markdown>

-   :material-github:{ .lg .middle } __GitHub Repository__

    ---

    Source code, issues, and discussions

    [:octicons-arrow-right-24: GitHub](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform)

-   :material-chat:{ .lg .middle } __Discussions__

    ---

    Ask questions and share ideas

    [:octicons-arrow-right-24: Discussions](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/discussions)

-   :material-bug:{ .lg .middle } __Issue Tracker__

    ---

    Report bugs and request features

    [:octicons-arrow-right-24: Issues](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues)

-   :material-security:{ .lg .middle } __Security__

    ---

    Security policies and vulnerability reporting

    [:octicons-arrow-right-24: Security Policy](security.md)

</div>

## What's New

Check out the latest updates and features in [Version 0.1.0](changelog.md#010-2025-01-15).

## License

This project is licensed under the MIT License - see the [LICENSE](about/license.md) page for details.

## Acknowledgments

Built with support from:

- **PVLib Python** - Solar calculations library
- **NREL** - Renewable energy data and APIs
- **NASA POWER** - Global weather data
- **Open Source Community** - Excellent tools and libraries

---

**Ready to get started?**

[Install Now →](installation.md){ .md-button .md-button--primary } [View on GitHub →](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform){ .md-button }
