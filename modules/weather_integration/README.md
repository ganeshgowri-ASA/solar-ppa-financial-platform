# Weather Integration Module

Comprehensive weather data integration system with multiple API support for solar PPA financial analysis.

## Features

### 🌐 Multi-API Support with Automatic Failover
- **OpenWeatherMap API** - Current weather and forecasts
- **Tomorrow.io API** - Advanced weather data with solar radiation
- **Open-Meteo API** - Free historical data (no API key required)
- **NASA POWER API** - Long-term solar radiation and meteorological data (no API key required)

### 📊 Weather Parameters
- **Solar Radiation**: GHI, DNI, DHI (W/m²)
- **Temperature**: Ambient and calculated module temperature (°C)
- **Wind**: Speed (m/s) and direction (degrees)
- **Precipitation**: Rainfall (mm)
- **Humidity**: Relative humidity (%)
- **Other**: UV index, cloud cover, pressure, visibility

### 📈 Advanced Analysis
- **Sunshine Statistics**: Sunshine days, peak sun hours, annual sunshine hours
- **Temperature Impact**: Efficiency loss calculations based on module temperature
- **Wind Cooling**: Impact of wind on module temperature
- **Soiling Estimation**: Based on rainfall patterns
- **Seasonal Variation**: Analysis across different seasons
- **TMY Generation**: Typical Meteorological Year for long-term planning

### 💾 Caching System
- Automatic caching with configurable TTL
- Reduces API calls and improves performance
- Separate cache for current, historical, and forecast data

## Quick Start

### Basic Usage

```python
from modules.weather_integration import WeatherAPIManager
from modules.weather_integration.open_meteo_api import OpenMeteoAPI
from modules.weather_integration.nasa_power_api import NASAPowerAPI

# Initialize manager
manager = WeatherAPIManager()

# Add APIs (no keys required for these)
manager.add_api(OpenMeteoAPI())
manager.add_api(NASAPowerAPI())

# Get current weather
weather = manager.get_current_weather(latitude=28.6139, longitude=77.2090)
print(f"Current GHI: {weather.ghi} W/m²")
print(f"Temperature: {weather.ambient_temp}°C")
```

### Historical Data Analysis

```python
from datetime import datetime, timedelta
from modules.weather_integration.weather_analyzer import WeatherAnalyzer

# Fetch historical data
start_date = datetime(2020, 1, 1)
end_date = datetime(2023, 12, 31)

historical_data = manager.get_historical_weather(
    latitude=28.6139,
    longitude=77.2090,
    start_date=start_date,
    end_date=end_date
)

# Analyze data
analyzer = WeatherAnalyzer()
stats = analyzer.analyze_data(historical_data)

print(f"Average GHI: {stats.avg_ghi} W/m²")
print(f"Peak Sun Hours: {stats.peak_sun_hours} hours/day")
print(f"Sunshine Days: {stats.sunshine_days} days/year")

# Generate report
report = analyzer.generate_summary_report(historical_data)
print(report)
```

### TMY Generation

```python
from modules.weather_integration.tmy_generator import TMYGenerator

# Generate TMY from multi-year data
tmy_gen = TMYGenerator()
tmy_data = tmy_gen.generate_tmy(historical_data, method='sandia')

# Analyze quality
quality = tmy_gen.analyze_tmy_quality(tmy_data, historical_data)

# Export TMY
tmy_gen.export_tmy_to_csv(tmy_data, 'tmy_data.csv')
```

### Export Data

```python
# Export to CSV
analyzer.export_to_csv(historical_data, 'weather_data.csv')

# Export to Excel with analysis
analyzer.export_to_excel(historical_data, 'weather_analysis.xlsx')
```

## API Configuration

### APIs Requiring Keys

#### OpenWeatherMap
1. Sign up at [openweathermap.org](https://openweathermap.org/)
2. Get your free API key
3. Initialize API:

```python
from modules.weather_integration.openweather_api import OpenWeatherMapAPI

api = OpenWeatherMapAPI(api_key='your_api_key_here')
manager.add_api(api)
```

#### Tomorrow.io
1. Sign up at [tomorrow.io](https://www.tomorrow.io/)
2. Get your API key
3. Initialize API:

```python
from modules.weather_integration.tomorrow_io_api import TomorrowIOAPI

api = TomorrowIOAPI(api_key='your_api_key_here')
manager.add_api(api)
```

### Free APIs (No Keys Required)

#### Open-Meteo
- Completely free
- No registration required
- Historical data from 1940 onwards
- Excellent for solar radiation data

#### NASA POWER
- Free NASA service
- No registration required
- Historical data from 1981 onwards
- High-quality solar radiation data
- Monthly climatology data

## Architecture

### Class Hierarchy

```
WeatherAPIBase (Abstract)
├── OpenWeatherMapAPI
├── TomorrowIOAPI
├── OpenMeteoAPI
└── NASAPowerAPI

WeatherAPIManager
├── Manages multiple APIs
├── Automatic failover
└── Unified interface

WeatherAnalyzer
├── Statistical analysis
├── Sunshine calculations
├── Temperature impact
├── Soiling estimation
└── Report generation

TMYGenerator
├── Sandia method
├── Simple averaging
├── Quality analysis
└── Export functions
```

### Data Flow

1. **Request** → WeatherAPIManager
2. **Try APIs** → Sequential with failover
3. **Cache Check** → Return cached if valid
4. **API Call** → Fetch from external API
5. **Cache Write** → Store for future use
6. **Return Data** → WeatherData objects
7. **Analysis** → WeatherAnalyzer
8. **Visualization** → Plotly charts

## Testing

Run the comprehensive test suite:

```bash
python tests/test_weather_integration.py
```

Or with pytest:

```bash
pytest tests/test_weather_integration.py -v
```

## Performance

### Caching
- **Current Weather**: 30 minutes TTL
- **Historical Data**: 24 hours TTL
- **Forecast**: 3 hours TTL
- **Long-term Data**: 7 days TTL

### Rate Limiting
- Automatic rate limiting per API
- Configurable delay between requests
- Respects API quotas

### Optimization Tips
1. Use Open-Meteo and NASA POWER for historical data (no quotas)
2. Cache aggressively for repeated queries
3. Fetch daily/monthly aggregates instead of hourly for long periods
4. Use TMY for multi-year analysis instead of full historical data

## Integration with Other Modules

### Session 1: Project Setup
- Uses location (lat/lon) from project configuration

### Session 5: Solar Potential
- Exports GHI, DNI, DHI data
- Provides peak sun hours
- Temperature derating factors

### Session 7: BOS Components
- Provides temperature data for component selection
- Wind speed for structural calculations
- Environmental conditions for rating

### Financial Model
- Sunshine hours for energy estimation
- Seasonal variations for cash flow
- Long-term trends for projections

## Troubleshooting

### API Key Issues
- Verify API key is correct
- Check API quota/limits
- Ensure API subscription is active

### No Data Returned
- Check internet connection
- Verify latitude/longitude are valid
- Try different date ranges
- Check API status pages

### Cache Issues
- Clear cache directory: `data/weather_cache/`
- Check disk space
- Verify write permissions

### Data Quality
- Use multiple APIs for cross-validation
- Check data completeness metric
- Verify reasonable value ranges
- Review quality_score in WeatherData

## Best Practices

1. **Always use multiple APIs** for critical applications
2. **Validate data ranges** before using in calculations
3. **Monitor API quotas** to avoid service interruptions
4. **Cache aggressively** to reduce API calls
5. **Use TMY** for long-term planning instead of single-year data
6. **Cross-validate** solar radiation data across sources
7. **Document assumptions** in temperature and soiling calculations

## Contributing

When adding new weather APIs:

1. Inherit from `WeatherAPIBase`
2. Implement required methods:
   - `get_current_weather()`
   - `get_historical_weather()`
   - `get_forecast()`
3. Add caching support
4. Implement rate limiting
5. Add comprehensive tests
6. Update documentation

## License

Part of the Solar PPA Financial Platform.

## Support

For issues or questions:
- Check documentation
- Review test cases for examples
- Open an issue on GitHub
