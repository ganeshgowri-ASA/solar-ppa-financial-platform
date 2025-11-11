# Frequently Asked Questions (FAQ)

Common questions and answers about the Solar PPA Financial Platform.

## General Questions

### What is the Solar PPA Financial Platform?

The Solar PPA Financial Platform is a comprehensive web application for solar PV project development, combining site survey, solar analysis, financial modeling, and design tools in one integrated solution.

### Who is this platform for?

- **Solar Developers**: Site assessment and feasibility studies
- **Financial Analysts**: PPA optimization and investment analysis
- **Engineering Teams**: System design and technical documentation
- **Project Managers**: Project planning and reporting

### Is it free to use?

Yes, the platform is open source and free to use under the MIT License. However, you'll need your own API keys for weather data services (some free, some paid).

### What technologies does it use?

- **Frontend**: Streamlit for interactive web interface
- **Backend**: Python 3.10+ with scientific libraries (Pandas, NumPy, PVLib)
- **Database**: PostgreSQL or SQLite
- **Deployment**: Docker, Streamlit Cloud, AWS, Google Cloud

## Installation & Setup

### What are the system requirements?

**Minimum:**
- Python 3.10+
- 4 GB RAM
- 2 GB disk space
- Internet connection for API calls

**Recommended:**
- Python 3.11+
- 16 GB RAM
- 10 GB disk space

### How do I install the platform?

```bash
# Quick install
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
streamlit run src/app.py
```

See [INSTALLATION.md](../INSTALLATION.md) for detailed instructions.

### What API keys do I need?

**Required (for solar data):**
- NREL API key (free): https://developer.nrel.gov/signup/

**Recommended (for weather data):**
- NASA POWER (no key required)
- Visual Crossing (free tier): https://www.visualcrossing.com/
- OpenWeatherMap (free tier): https://openweathermap.org/api

**Optional:**
- Solcast (solar forecasting)
- Mapbox (enhanced mapping)
- Google Maps (geocoding)

### Do I need a database?

For development, SQLite works fine (no setup required). For production, PostgreSQL is recommended for better performance and concurrent users.

## Features & Functionality

### How accurate are the energy production estimates?

Typical accuracy is ±10-15% for annual production estimates, depending on:
- Quality of weather data
- Accuracy of system parameters
- Site-specific factors (shading, soiling)
- Operating conditions

We use PVLib, the industry-standard library for solar calculations.

### Can I use this for residential projects?

Yes, though the platform is optimized for commercial and utility-scale projects (>100 kW). Residential calculations work, but some features like AutoCAD export may be less relevant.

### Does it support different module types?

Yes, the platform supports:
- Monocrystalline silicon
- Polycrystalline silicon
- Thin-film (CdTe, CIGS)
- Bifacial modules
- PERC technology

### Can I import site boundaries from CAD files?

Yes, you can import site boundaries from:
- KML (Google Earth)
- GeoJSON
- DXF/DWG (AutoCAD)
- Shapefile

### How does shadow analysis work?

The platform uses 3D shadow projection modeling:
1. Define obstructions (trees, buildings, terrain)
2. Calculate sun position for each hour of the year
3. Project shadows onto the solar array
4. Calculate shading losses for each module/string
5. Aggregate annual shading impact

## Financial Modeling

### What financial metrics are calculated?

- **LCOE** (Levelized Cost of Energy)
- **NPV** (Net Present Value)
- **IRR** (Internal Rate of Return)
- **Payback Period** (simple and discounted)
- **DSCR** (Debt Service Coverage Ratio)
- **Equity Returns**

### Can I model different PPA structures?

Yes, the platform supports:
- Fixed PPA rates
- Escalating rates
- Time-of-use rates
- Seasonal rates
- Performance-based payments

### How are tax incentives handled?

The platform models:
- Investment Tax Credit (ITC) - configurable %
- Accelerated depreciation (MACRS)
- Production Tax Credit (PTC) - alternative to ITC
- State/local incentives (custom)

### Can I do sensitivity analysis?

Yes, you can perform:
- One-way sensitivity (vary one parameter)
- Two-way sensitivity (vary two parameters)
- Monte Carlo simulation (probabilistic analysis)
- Scenario analysis (best/base/worst case)

## Technical Questions

### What weather data sources are supported?

- **NREL NSRDB**: High-quality US data, TMY files
- **NASA POWER**: Global coverage, free
- **Visual Crossing**: High-resolution historical and forecast
- **OpenWeatherMap**: Current and forecast data
- **Solcast**: Solar-specific forecasting

### How is solar irradiance calculated?

We use PVLib's decomposition and transposition models:
1. Start with GHI, DNI, DHI from weather data
2. Calculate sun position (solar zenith, azimuth)
3. Decompose irradiance components if needed
4. Transpose to plane-of-array (POA) irradiance
5. Account for reflection, shading, soiling

### Can I export results?

Yes, export options include:
- **PDF**: Professional reports
- **Excel**: Data and charts
- **PowerPoint**: Presentations
- **CSV**: Raw data
- **DXF/DWG**: CAD drawings
- **GeoJSON/KML**: Site maps

### Is there an API?

Yes, a REST API is available for programmatic access:

```python
import requests

response = requests.post(
    'http://localhost:8000/api/v1/solar/production',
    json={'latitude': 33.4, 'longitude': -112.0, 'capacity_kw': 1000}
)
result = response.json()
```

See [API Documentation](api/rest_api.md) for details.

## Deployment

### How do I deploy to production?

Multiple options:

**Streamlit Cloud** (easiest):
- Free hosting
- Auto-deploy from GitHub
- See [Streamlit Cloud guide](deployment/streamlit_cloud.md)

**Docker** (recommended):
- Consistent environment
- Easy scaling
- See [Docker guide](deployment/docker.md)

**AWS/GCP/Azure** (enterprise):
- Full control
- Auto-scaling
- See deployment guides

### Can I use a custom domain?

Yes, with:
- Streamlit Cloud: Configure in app settings
- Docker/AWS: Use reverse proxy (Nginx) with SSL
- See deployment guides for specific instructions

### How do I secure my deployment?

Best practices:
- Use HTTPS/TLS (Let's Encrypt certificates)
- Store secrets in environment variables or secrets manager
- Implement authentication (if needed)
- Configure firewall rules
- Keep dependencies updated
- See [SECURITY.md](../SECURITY.md)

## Troubleshooting

### The app won't start

**Check:**
1. Python version (3.10+ required)
2. All dependencies installed: `pip install -r requirements.txt`
3. Environment variables configured in `.env`
4. Port 8501 not already in use

**View errors:**
```bash
streamlit run src/app.py --logger.level=debug
```

### API calls are failing

**Check:**
1. API keys are correctly set in `.env`
2. Internet connection is working
3. API rate limits not exceeded
4. API service is operational

**Test API key:**
```bash
curl "https://developer.nrel.gov/api/solar/solar_resource/v1.json?api_key=YOUR_KEY&lat=40&lon=-105"
```

### Energy production seems incorrect

**Verify:**
1. Weather data is loading correctly
2. System parameters are reasonable
3. Shading losses are configured properly
4. Module efficiency is correct
5. System losses are realistic (10-20% typical)

### Docker build fails

**Common issues:**
1. Docker daemon not running: `sudo systemctl start docker`
2. Insufficient disk space: `docker system prune`
3. Network issues: Check firewall/proxy settings
4. Base image pull failures: Try different registry

See [Troubleshooting Guide](troubleshooting.md) for more solutions.

## Contributing

### How can I contribute?

We welcome contributions! See [CONTRIBUTING.md](../CONTRIBUTING.md) for:
- Code contributions
- Bug reports
- Feature requests
- Documentation improvements
- Testing

### Where do I report bugs?

Please report bugs on GitHub: https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues

Include:
- Description of the issue
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Python version)
- Error messages/logs

### Can I request new features?

Yes! Feature requests are welcome. Please open an issue with:
- Clear description of the feature
- Use case and benefits
- Example implementation (if applicable)

## Data & Privacy

### Is my data stored?

By default:
- Projects saved to local database (SQLite or PostgreSQL)
- No data sent to external servers except API calls
- You control all data storage

### Can I use this for commercial projects?

Yes, the MIT License allows commercial use. You're free to:
- Use for commercial projects
- Modify and customize
- Include in commercial products

**Note**: Some weather APIs have usage restrictions - check their terms.

### Is this GDPR compliant?

The platform itself doesn't collect personal data. If you add user authentication or collect user data, you're responsible for GDPR compliance. See [SECURITY.md](../SECURITY.md) for guidelines.

## Support

### Where can I get help?

- **Documentation**: https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/docs
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: Questions and community support
- **Email**: support@example.com (for security issues)

### Is commercial support available?

Currently, the project is community-supported. For commercial support inquiries, please open a discussion on GitHub.

## Roadmap

### What features are planned?

See [Roadmap](about/roadmap.md) for planned features:
- Machine learning-based predictions
- Real-time monitoring integration
- Multi-site portfolio management
- Mobile application
- Advanced 3D visualization
- Multi-language support

### Can I suggest priorities?

Yes! We prioritize features based on:
- Community feedback
- Use case importance
- Technical feasibility

Vote on features or suggest new ones in GitHub Discussions.

---

**Didn't find your answer?**

- Check [Troubleshooting Guide](troubleshooting.md)
- Search [GitHub Issues](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues)
- Ask in [GitHub Discussions](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/discussions)
