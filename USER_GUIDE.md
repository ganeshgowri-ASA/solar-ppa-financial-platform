# User Guide

Comprehensive guide to using the Solar PPA Financial Platform.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Dashboard Overview](#dashboard-overview)
3. [Site Survey & Analysis](#site-survey--analysis)
4. [Solar Analysis](#solar-analysis)
5. [Financial Modeling](#financial-modeling)
6. [Report Generation](#report-generation)
7. [Advanced Features](#advanced-features)
8. [Best Practices](#best-practices)
9. [Keyboard Shortcuts](#keyboard-shortcuts)
10. [FAQ](#faq)

## Getting Started

### First Login

1. Launch the application:
   ```bash
   streamlit run src/app.py
   ```

2. Navigate to `http://localhost:8501` in your web browser

3. You'll see the main dashboard with navigation menu on the left

### User Interface Overview

The platform uses a sidebar navigation system with the following main sections:

- **Home**: Overview and quick actions
- **Site Survey**: Geospatial analysis and site assessment
- **Solar Analysis**: Solar potential and generation modeling
- **Financial Analysis**: PPA modeling and financial projections
- **Design Tools**: AutoCAD layouts and electrical design
- **Reports**: Generate comprehensive project reports
- **Settings**: Configuration and preferences

## Dashboard Overview

### Home Page

The home page provides:

- **Quick Stats**: Summary of saved projects
- **Recent Projects**: Access your most recent work
- **Quick Actions**:
  - New Project
  - Import Data
  - View Templates
- **System Status**: API connectivity and service health

### Navigation

Use the sidebar to navigate between modules:

```
☀️ Solar PPA Platform
├── 🏠 Home
├── 🗺️ Site Survey
│   ├── Location Selection
│   ├── Mapping & Boundaries
│   ├── Terrain Analysis
│   └── Risk Assessment
├── ☀️ Solar Analysis
│   ├── Weather Data
│   ├── Solar Irradiance
│   ├── Shadow Analysis
│   └── Energy Modeling
├── 💰 Financial Analysis
│   ├── CAPEX/OPEX
│   ├── PPA Modeling
│   ├── Cash Flow Analysis
│   └── Sensitivity Analysis
├── 🔧 Design Tools
│   ├── Layout Design
│   ├── String Configuration
│   └── BOS Selection
├── 📊 Reports
└── ⚙️ Settings
```

## Site Survey & Analysis

### Step 1: Location Selection

1. Navigate to **Site Survey** > **Location Selection**

2. **Option A: Search by Address**
   - Enter address in search box
   - Click "Search"
   - Verify location on map

3. **Option B: Manual Coordinates**
   - Enter latitude and longitude
   - Click "Set Location"

4. **Option C: Click on Map**
   - Click "Enable Map Selection"
   - Click desired location on map
   - Confirm selection

**Example:**
```
Address: "123 Solar Street, Phoenix, AZ 85001"
Or
Latitude: 33.4484
Longitude: -112.0740
```

### Step 2: Define Site Boundaries

1. Click **"Draw Boundary"** button

2. **Drawing Options:**
   - **Polygon**: Click points around site perimeter
   - **Rectangle**: Click two opposite corners
   - **Upload**: Import KML/GeoJSON file

3. Review site area and perimeter calculations

4. Adjust boundaries if needed using edit mode

5. Save boundary definition

**Tips:**
- Double-click to finish polygon
- Right-click to undo last point
- Use satellite view for accuracy

### Step 3: Terrain Analysis

The system automatically analyzes:

- **Elevation Profile**: Height variations across site
- **Slope Analysis**: Grade calculations
- **Aspect**: Cardinal direction of slopes
- **Terrain Roughness**: Surface irregularities

**Interpreting Results:**

| Slope (%) | Suitability | Notes |
|-----------|-------------|-------|
| 0-2% | Excellent | Minimal grading needed |
| 2-5% | Good | May require minimal grading |
| 5-10% | Fair | Consider terracing |
| >10% | Poor | Significant site work required |

### Step 4: Risk Assessment

Navigate to **Risk Assessment** tab:

#### Natural Calamities Analysis

**Wind Load Assessment**
- Reviews historical wind data
- Calculates design wind speeds
- Provides structural recommendations

**Seismic Risk**
- Analyzes earthquake probability
- Reviews historical seismic activity
- Provides foundation recommendations

**Flood Risk**
- Checks FEMA flood zones
- Reviews drainage patterns
- Elevation recommendations

**Hail Risk**
- Historical hail event analysis
- Module durability recommendations
- Insurance considerations

**Results Interpretation:**
- 🟢 Low Risk: Standard design sufficient
- 🟡 Medium Risk: Enhanced precautions recommended
- 🔴 High Risk: Specialized design required

## Solar Analysis

### Step 1: Weather Data Collection

1. Navigate to **Solar Analysis** > **Weather Data**

2. **Select Data Source:**
   - NREL (Recommended for US locations)
   - NASA POWER (Global coverage)
   - Visual Crossing (High resolution)
   - Solcast (Real-time forecasting)

3. **Select Time Period:**
   - TMY (Typical Meteorological Year) - Recommended
   - Specific Year (e.g., 2023)
   - Multi-year Average
   - Custom Date Range

4. Click **"Fetch Weather Data"**

5. Review data quality metrics:
   - Completeness (aim for >95%)
   - Data source reliability
   - Measurement uncertainty

**Data Retrieved:**
- Global Horizontal Irradiance (GHI)
- Direct Normal Irradiance (DNI)
- Diffuse Horizontal Irradiance (DHI)
- Temperature (ambient)
- Wind speed
- Relative humidity
- Atmospheric pressure

### Step 2: Solar Irradiance Analysis

View automatically calculated:

- **Annual GHI**: Total solar energy available
- **Monthly Variation**: Seasonal patterns
- **Daily Profiles**: Hour-by-hour irradiance
- **Sun Path Diagram**: Solar position throughout year

**Key Metrics:**
- Average daily GHI: 4.5 kWh/m²/day (example)
- Peak sun hours: 5.2 hours/day
- Seasonal variation: ±30%

### Step 3: Shadow Analysis

1. Navigate to **Shadow Analysis** tab

2. **Define Obstructions:**
   - Trees: Mark position and height
   - Buildings: Draw footprint and height
   - Terrain features: Use elevation data
   - Other obstacles: Custom definitions

3. **Analysis Options:**
   - Hourly shadow projection
   - Daily shadow paths
   - Seasonal shadow impact
   - Annual shading losses

4. **Review Results:**
   - Shading loss percentage
   - Most affected areas
   - Time-of-day impacts
   - Mitigation recommendations

**Typical Shading Loss Categories:**
- Minimal (<2%): Negligible impact
- Low (2-5%): Acceptable for most projects
- Moderate (5-10%): Consider mitigation
- High (>10%): Redesign recommended

### Step 4: Energy Production Modeling

1. Navigate to **Energy Modeling** tab

2. **System Parameters:**

   **Module Selection:**
   - Module type: Monocrystalline/Polycrystalline/Thin-film
   - Rated power: 400-600 W (typical)
   - Efficiency: 18-22%
   - Temperature coefficient: -0.35%/°C (typical)

   **Array Configuration:**
   - System size: Enter in kWp or MW
   - Tilt angle: Latitude ±15° (default) or custom
   - Azimuth: 180° (south) in Northern Hemisphere
   - Row spacing: Based on latitude for minimal shading

   **System Losses:**
   - Soiling: 2-5% (typical)
   - Mismatch: 1-2%
   - Wiring: 1-2%
   - Inverter: 2-3%
   - Transformer: 1-2%
   - Availability: 98-99%

3. Click **"Calculate Energy Production"**

4. **Review Results:**
   - Annual production (kWh/year)
   - Specific yield (kWh/kWp/year)
   - Performance ratio (PR)
   - Capacity factor
   - Monthly generation profile
   - 25-year production projection with degradation

**Example Output:**
```
System Size: 1 MWp
Annual Production: 1,650,000 kWh
Specific Yield: 1,650 kWh/kWp/year
Performance Ratio: 82%
Capacity Factor: 19%
Year 1 Degradation: 2.5%
Annual Degradation: 0.5%
25-Year Total: 38,500,000 kWh
```

### Advanced Solar Calculations

**Optimization Tools:**
- Tilt angle optimizer: Find optimal tilt for maximum production
- Bifacial modeling: Account for rear-side irradiance
- Tracker simulation: Compare fixed vs tracking systems
- Seasonal optimization: Adjust for specific load profiles

## Financial Modeling

### Step 1: CAPEX (Capital Expenditure)

1. Navigate to **Financial Analysis** > **CAPEX/OPEX**

2. **Equipment Costs:**
   - Solar modules: $/Wp
   - Inverters: $/kW
   - Mounting structures: $/kW
   - Electrical BOS: $/kW
   - Monitoring system: Lump sum

3. **Installation Costs:**
   - Labor: $/kW
   - Equipment rental: $/day
   - Site preparation: $/acre
   - Grid connection: $/kW

4. **Soft Costs:**
   - Engineering & design: 3-5% of CAPEX
   - Permitting & approval: 1-2%
   - Insurance: 1-2%
   - Contingency: 5-10%
   - Developer fee: 3-5%

**Typical CAPEX Breakdown (Utility-scale):**
```
Modules: 35-40%
Inverters: 8-12%
Mounting: 10-12%
Electrical BOS: 8-10%
Installation: 15-20%
Soft costs: 15-20%
Total: $900-1,100/kWp (typical range)
```

### Step 2: OPEX (Operating Expenditure)

1. **Annual Operating Costs:**
   - O&M labor: $10-15/kW/year
   - Insurance: 0.25-0.5% of CAPEX/year
   - Land lease: $/acre/year (if applicable)
   - Asset management: 0.15-0.25% of CAPEX/year
   - Inverter replacement reserve: $0.01/kWh

2. **Maintenance Schedule:**
   - Cleaning: 2-4 times/year
   - Inspections: Quarterly
   - Preventive maintenance: Annual
   - Module replacement: <0.1%/year

### Step 3: PPA Modeling

1. Navigate to **PPA Modeling** tab

2. **Revenue Structure:**

   **PPA Rate Options:**
   - Fixed rate: Constant $/kWh
   - Escalating rate: Annual escalation %
   - Time-of-use: Different rates by hour
   - Seasonal rates: Summer/winter pricing

3. **PPA Parameters:**
   ```
   PPA Rate Year 1: $0.08/kWh (example)
   Escalation Rate: 2.5%/year
   Contract Duration: 25 years
   Revenue Certainty: 95-99%
   ```

4. **Revenue Calculation:**
   - Annual Revenue = Production × PPA Rate
   - Adjust for:
     - Degradation
     - Availability
     - Curtailment (if applicable)
     - Ancillary services

### Step 4: Cash Flow Analysis

1. Navigate to **Cash Flow Analysis** tab

2. **Review Annual Cash Flows:**

   **Year 1 Example:**
   ```
   Revenue: $132,000
   Operating Costs: -$18,000
   Debt Service: -$65,000
   Net Cash Flow: $49,000
   ```

3. **Key Financial Metrics:**

   **Levelized Cost of Energy (LCOE):**
   ```
   LCOE = NPV(Total Costs) / NPV(Total Energy)
   Typical range: $0.04-0.08/kWh
   ```

   **Net Present Value (NPV):**
   ```
   NPV = Sum of discounted cash flows
   Positive NPV = Profitable project
   ```

   **Internal Rate of Return (IRR):**
   ```
   IRR = Discount rate where NPV = 0
   Typical target: 8-12% (unlevered)
   ```

   **Payback Period:**
   ```
   Simple: Years to recover initial investment
   Discounted: Accounting for time value of money
   Typical range: 6-10 years
   ```

   **Debt Service Coverage Ratio (DSCR):**
   ```
   DSCR = Net Operating Income / Debt Service
   Minimum acceptable: 1.20-1.35
   ```

4. **Debt Financing:**
   - Loan amount: 60-80% of CAPEX (typical)
   - Interest rate: 4-7% (varies by market)
   - Tenure: 15-20 years
   - Debt service: Principal + Interest

5. **Tax Benefits:**
   - Investment Tax Credit (ITC): 30% (US, varies)
   - Accelerated depreciation: MACRS (US)
   - Production Tax Credit (PTC): Alternative to ITC
   - State/local incentives

### Step 5: Sensitivity Analysis

1. Navigate to **Sensitivity Analysis** tab

2. **Variable Selection:**
   - PPA rate: ±10-20%
   - CAPEX: ±15-25%
   - Energy production: ±10-15%
   - O&M costs: ±20-30%
   - Discount rate: ±2-3%
   - Degradation rate: ±0.2-0.3%/year

3. **Analysis Types:**

   **One-Way Sensitivity:**
   - Vary one parameter at a time
   - Shows impact on IRR or NPV
   - Identifies most critical variables

   **Two-Way Sensitivity:**
   - Vary two parameters simultaneously
   - Heat map visualization
   - Example: CAPEX vs PPA rate

   **Monte Carlo Simulation:**
   - Probabilistic analysis
   - Accounts for uncertainty in all variables
   - Provides probability distributions of outcomes
   - P50/P90/P99 confidence levels

4. **Risk Assessment:**
   - Best case scenario
   - Base case scenario
   - Worst case scenario
   - Probability-weighted expected value

**Interpreting Results:**
- Positive NPV in worst case: Low risk
- Negative NPV possible: High risk, may need restructuring
- IRR sensitivity: Higher sensitivity = higher risk

## Design Tools

### Layout Design

1. Navigate to **Design Tools** > **Layout Design**

2. **Define Constraints:**
   - Setbacks from boundaries: 10-20 ft typical
   - Access roads: 15-20 ft width
   - Substation area: Reserve space
   - Drainage corridors: Maintain
   - Environmentally sensitive areas: Exclude

3. **Array Configuration:**
   - Module orientation: Portrait/Landscape
   - Row-to-row spacing: Based on GCR
   - Inter-row spacing: Minimize shading
   - String length: Based on inverter MPPT range

4. **Automatic Layout:**
   - Click "Generate Layout"
   - System optimizes placement
   - Maximizes capacity utilization
   - Respects all constraints

5. **Manual Adjustments:**
   - Move individual rows
   - Adjust spacing
   - Add/remove tables
   - Optimize for aesthetics

6. **Export Options:**
   - DXF for AutoCAD
   - KML for Google Earth
   - PDF for documentation
   - Excel for BOM

### String Configuration

1. Navigate to **String Configuration** tab

2. **Electrical Parameters:**
   - Modules per string: 15-30 typical
   - Strings per MPPT input: 1-2
   - DC/AC ratio: 1.20-1.30 recommended

3. **Voltage Calculations:**
   - Open circuit voltage (Voc): Check vs inverter max
   - Maximum power voltage (Vmp): Check vs MPPT range
   - Temperature coefficients: Account for extreme temps

4. **String Sizing Tool:**
   - Enter module specifications
   - Enter inverter specifications
   - System calculates optimal string length
   - Verifies compliance with all constraints

### BOS Selection

1. Navigate to **BOS Selection** tab

2. **Component Databases:**
   - Modules: 1000+ models
   - Inverters: 200+ models
   - Combiners: Pre-sized options
   - Transformers: Based on capacity

3. **Selection Criteria:**
   - Performance specifications
   - Cost optimization
   - Warranty terms
   - Manufacturer reputation
   - Lead times

4. **Automated Recommendations:**
   - System suggests optimal components
   - Based on project parameters
   - Cost-performance trade-offs
   - Compatibility verified

## Report Generation

### Step 1: Select Report Type

Navigate to **Reports** and choose:

1. **Executive Summary**
   - High-level overview
   - Key metrics and findings
   - Recommendations
   - 5-10 pages

2. **Technical Feasibility Report**
   - Detailed site analysis
   - Engineering design
   - Energy production modeling
   - 20-40 pages

3. **Financial Analysis Report**
   - Complete financial model
   - Cash flow projections
   - Sensitivity analysis
   - 15-25 pages

4. **Comprehensive Project Report**
   - All sections combined
   - Complete documentation
   - Appendices
   - 50-100 pages

### Step 2: Customize Report

1. **Select Sections:**
   - Check/uncheck sections to include
   - Reorder sections as needed
   - Add custom sections

2. **Branding:**
   - Upload company logo
   - Set color scheme
   - Add company information
   - Confidentiality statement

3. **Data Selection:**
   - Choose scenarios to include
   - Select charts and visualizations
   - Include/exclude raw data tables

### Step 3: Generate and Export

1. Click **"Generate Report"**

2. **Export Formats:**
   - PDF (recommended for distribution)
   - Word (for editing)
   - Excel (data-focused)
   - PowerPoint (presentations)
   - HTML (interactive)

3. **Report Contents:**
   - Executive summary
   - Methodology
   - Site analysis
   - Solar resource assessment
   - Energy production modeling
   - Financial analysis
   - Risk assessment
   - Conclusions and recommendations
   - Appendices

## Advanced Features

### Batch Analysis

Process multiple sites simultaneously:

1. Navigate to **Settings** > **Batch Processing**
2. Upload CSV with site locations
3. Configure analysis parameters
4. Run batch analysis
5. Download consolidated results

### API Integration

Access platform programmatically:

```python
from solar_ppa import SolarPPAClient

client = SolarPPAClient(api_key="your_key")

# Site analysis
site = client.analyze_site(latitude=33.4484, longitude=-112.0740)

# Energy modeling
production = client.calculate_production(
    site=site,
    system_size=1000,  # kWp
    module_type="mono"
)

# Financial modeling
financials = client.model_financials(
    capex=1000000,
    production=production,
    ppa_rate=0.08
)
```

### Data Export

Export data for external analysis:

1. Navigate to any analysis page
2. Click **"Export Data"** button
3. Choose format: CSV, JSON, Excel
4. Download file

### Project Templates

Save time with templates:

1. Complete a full project analysis
2. Click **"Save as Template"**
3. Name template
4. Use for future similar projects

## Best Practices

### Site Survey

- ✅ Use high-resolution satellite imagery
- ✅ Verify boundaries with site visit if possible
- ✅ Check for overhead power lines
- ✅ Identify all potential obstructions
- ✅ Document site access and conditions

### Solar Analysis

- ✅ Use TMY data for long-term analysis
- ✅ Validate with multiple data sources if possible
- ✅ Include all loss factors conservatively
- ✅ Model degradation realistically (0.5-0.7%/year)
- ✅ Account for soiling based on local conditions

### Financial Modeling

- ✅ Use conservative estimates
- ✅ Include contingency (5-10% of CAPEX)
- ✅ Model realistic O&M costs
- ✅ Perform sensitivity analysis
- ✅ Verify assumptions with market data

### Reporting

- ✅ Clearly state all assumptions
- ✅ Include uncertainty ranges
- ✅ Provide context for metrics
- ✅ Use professional formatting
- ✅ Proofread before distribution

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl + N` | New project |
| `Ctrl + O` | Open project |
| `Ctrl + S` | Save project |
| `Ctrl + R` | Run analysis |
| `Ctrl + E` | Export data |
| `Ctrl + P` | Generate report |
| `F11` | Fullscreen mode |
| `Esc` | Cancel operation |

## FAQ

### General Questions

**Q: How accurate are the energy production estimates?**
A: Typical accuracy is ±10-15% for annual production, depending on data quality and modeling assumptions.

**Q: Can I use the platform for residential projects?**
A: Yes, though it's optimized for commercial and utility-scale projects (>100 kW).

**Q: Do I need all the API keys?**
A: No, but more data sources provide better validation and accuracy.

### Technical Questions

**Q: What module technologies are supported?**
A: Monocrystalline, polycrystalline, thin-film, bifacial, and PERC modules.

**Q: Can I import existing CAD drawings?**
A: Yes, DXF and DWG formats are supported.

**Q: How is shading modeled?**
A: Using 3D shadow projection with hourly timesteps.

### Financial Questions

**Q: What discount rate should I use?**
A: Typical range is 6-10%, depending on project risk and investor requirements.

**Q: Are tax incentives included?**
A: Yes, ITC, depreciation, and other common incentives are modeled.

**Q: Can I model different financing structures?**
A: Yes, including project finance, corporate finance, and leasing structures.

## Getting Help

- **Documentation**: Review full documentation in `docs/`
- **Tutorials**: Video tutorials available at [link]
- **Support**: Email support@example.com
- **Community**: Join discussions on GitHub

## Next Steps

- Explore **[API Documentation](API_DOCUMENTATION.md)** for integration
- Read **[Architecture Guide](ARCHITECTURE.md)** for technical details
- Check **[Troubleshooting](docs/troubleshooting.md)** for common issues

---

**Need more help?** Contact support or create an issue on GitHub.
