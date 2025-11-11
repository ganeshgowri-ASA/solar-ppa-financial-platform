# Solar PPA Financial Platform

Comprehensive financial analysis platform for Solar Power Purchase Agreements (PPAs) with integrated weather data, solar potential calculations, and financial modeling.

## 🌟 Features

### ✅ Session 4: Weather Parameters Integration System (COMPLETE)
- **Multi-API Support**: OpenWeatherMap, Tomorrow.io, Open-Meteo, NASA POWER
- **Automatic Failover**: Seamless switching between APIs for reliability
- **Comprehensive Parameters**: Solar irradiance (GHI, DNI, DHI), temperature, wind, humidity, rainfall
- **Advanced Analysis**: Peak sun hours, temperature impact, soiling estimation, seasonal variations
- **TMY Generation**: Typical Meteorological Year for long-term planning
- **Interactive Visualizations**: Plotly-based charts and dashboards
- **Data Export**: CSV, Excel formats with detailed analysis
- **Free APIs Available**: Open-Meteo and NASA POWER require no API keys

### 🚧 Coming Soon
- Site survey & geospatial analysis
- Shadow analysis & shading loss calculation
- Natural calamities risk assessment
- Solar potential & generation estimation
- AutoCAD layout design
- BOS component selection & electrical design

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Install dependencies
pip install -r requirements.txt
```

### Running the Weather Integration

```bash
# Launch Streamlit app
streamlit run streamlit_app/pages/4_🌤️_Weather_Parameters.py
```

### API Configuration (Optional)

While Open-Meteo and NASA POWER work without API keys, you can add keys for additional services:

1. **OpenWeatherMap**: Free API key at [openweathermap.org](https://openweathermap.org/)
2. **Tomorrow.io**: API key at [tomorrow.io](https://www.tomorrow.io/)

## 📁 Project Structure

```
solar-ppa-financial-platform/
├── modules/
│   └── weather_integration/          # Weather data APIs and analysis
│       ├── __init__.py               # Base classes
│       ├── openweather_api.py        # OpenWeatherMap integration
│       ├── tomorrow_io_api.py        # Tomorrow.io integration
│       ├── open_meteo_api.py         # Open-Meteo integration (free)
│       ├── nasa_power_api.py         # NASA POWER integration (free)
│       ├── weather_analyzer.py       # Statistical analysis
│       ├── tmy_generator.py          # TMY generation
│       └── README.md                 # Detailed documentation
├── streamlit_app/
│   ├── components/
│   │   └── weather_charts.py         # Interactive visualizations
│   └── pages/
│       └── 4_🌤️_Weather_Parameters.py  # Main UI
├── data/
│   └── weather_cache/                # Cached API responses
├── tests/
│   └── test_weather_integration.py   # Comprehensive tests
├── requirements.txt                   # Dependencies
└── README.md                         # This file
```

## 🌤️ Weather Integration

### Supported Parameters

| Parameter | Unit | Description |
|-----------|------|-------------|
| GHI | W/m² | Global Horizontal Irradiance |
| DNI | W/m² | Direct Normal Irradiance |
| DHI | W/m² | Diffuse Horizontal Irradiance |
| Temperature | °C | Ambient and module temperature |
| Wind Speed | m/s | Wind speed at 10m |
| Wind Direction | ° | Wind direction |
| Rainfall | mm | Precipitation |
| Humidity | % | Relative humidity |
| UV Index | - | UV radiation index |
| Cloud Cover | % | Cloud coverage |
| Pressure | hPa | Atmospheric pressure |
| Visibility | km | Visibility distance |

### Weather APIs

| API | Cost | API Key | Historical | Years | Solar Data |
|-----|------|---------|------------|-------|------------|
| Open-Meteo | Free | No | Yes | 1940+ | Excellent |
| NASA POWER | Free | No | Yes | 1981+ | Excellent |
| OpenWeatherMap | Free tier | Yes | Limited | Recent | Good |
| Tomorrow.io | Free tier | Yes | Yes | 5 years | Good |

### Analysis Features

- ☀️ **Sunshine Statistics**: Days, hours, peak sun hours
- 🌡️ **Temperature Impact**: Efficiency loss from heat
- 💨 **Wind Cooling**: Temperature reduction effects
- 🌧️ **Soiling Analysis**: Cleaning recommendations
- 📅 **Seasonal Trends**: Performance variations
- 📊 **TMY Generation**: Long-term typical year

## 📖 Documentation

- **Weather Module**: [modules/weather_integration/README.md](modules/weather_integration/README.md)
- **API Examples**: See Python code examples below
- **Tests**: Comprehensive test suite in `tests/`

## 💻 Usage Examples

### Python API

```python
from modules.weather_integration import WeatherAPIManager
from modules.weather_integration.open_meteo_api import OpenMeteoAPI
from modules.weather_integration.weather_analyzer import WeatherAnalyzer
from datetime import datetime

# Initialize with free API (no key needed)
manager = WeatherAPIManager()
manager.add_api(OpenMeteoAPI())

# Fetch historical weather data
data = manager.get_historical_weather(
    latitude=28.6139,  # New Delhi
    longitude=77.2090,
    start_date=datetime(2020, 1, 1),
    end_date=datetime(2023, 12, 31)
)

# Analyze the data
analyzer = WeatherAnalyzer()
stats = analyzer.analyze_data(data)

# Print key metrics
print(f"Average Solar Irradiance: {stats.avg_ghi:.2f} W/m²")
print(f"Peak Sun Hours: {stats.peak_sun_hours:.2f} hours/day")
print(f"Sunshine Days/Year: {stats.sunshine_days}")
print(f"Average Temperature: {stats.avg_temp:.1f}°C")

# Generate detailed report
report = analyzer.generate_summary_report(data)
print(report)

# Export to Excel
analyzer.export_to_excel(data, 'weather_analysis.xlsx')
```

### Streamlit Web Interface

1. Launch: `streamlit run streamlit_app/pages/4_🌤️_Weather_Parameters.py`
2. Enter location coordinates
3. Select data type (Current/Historical/Forecast/TMY)
4. Fetch and analyze weather data
5. View interactive charts
6. Export results

## 🧪 Testing

```bash
# Run all tests
python tests/test_weather_integration.py

# With pytest
pytest tests/ -v --cov=modules
```

**Test Coverage:**
- API integration and failover
- Data structures and conversions
- Statistical analysis
- TMY generation
- Temperature calculations
- Caching system

## ⚡ Performance

**Caching:**
- Current weather: 30 min
- Historical: 24 hours
- Forecasts: 3 hours
- Long-term: 7 days

**Optimization Tips:**
- Use Open-Meteo for unlimited historical data
- Use NASA POWER for solar radiation
- Cache aggressively
- Fetch daily/monthly aggregates for large date ranges

## 🔧 Configuration

### Environment Variables

```bash
# Optional API keys
export OPENWEATHER_API_KEY="your_key"
export TOMORROW_API_KEY="your_key"

# Cache settings
export WEATHER_CACHE_DIR="data/weather_cache"
```

## 🐛 Troubleshooting

**No data returned:**
- Check internet connection
- Verify coordinates are valid
- Try different date ranges

**API errors:**
- Verify API keys
- Check rate limits
- Review API documentation

**Cache issues:**
- Clear cache: `rm -rf data/weather_cache/*.json`
- Check permissions

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests
4. Submit pull request

## 📄 License

See [LICENSE](LICENSE) file.

## 🙏 Acknowledgments

- Open-Meteo for free weather data
- NASA POWER for solar radiation database
- OpenWeatherMap and Tomorrow.io for API services

---

**Project Status**: Session 4 Complete ✅ | Next: Session 5 (Solar Potential)
