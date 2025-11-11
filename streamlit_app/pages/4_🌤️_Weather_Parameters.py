"""
Weather Parameters Page

Comprehensive weather data integration with multiple API support,
analysis, and visualization for solar PPA projects.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from modules.weather_integration import WeatherAPIManager, WeatherData, logger
from modules.weather_integration.openweather_api import OpenWeatherMapAPI
from modules.weather_integration.tomorrow_io_api import TomorrowIOAPI
from modules.weather_integration.open_meteo_api import OpenMeteoAPI
from modules.weather_integration.nasa_power_api import NASAPowerAPI
from modules.weather_integration.weather_analyzer import WeatherAnalyzer
from modules.weather_integration.tmy_generator import TMYGenerator

# Import chart components
try:
    from streamlit_app.components import weather_charts
except ImportError:
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "weather_charts",
        os.path.join(os.path.dirname(__file__), '../components/weather_charts.py')
    )
    weather_charts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(weather_charts)


# Page configuration
st.set_page_config(
    page_title="Weather Parameters",
    page_icon="🌤️",
    layout="wide"
)

# Initialize session state
if 'weather_data' not in st.session_state:
    st.session_state.weather_data = None
if 'weather_manager' not in st.session_state:
    st.session_state.weather_manager = None
if 'tmy_data' not in st.session_state:
    st.session_state.tmy_data = None


def initialize_weather_manager():
    """Initialize weather API manager with configured APIs"""
    manager = WeatherAPIManager()

    # Add Open-Meteo (no API key required) - always available
    try:
        open_meteo = OpenMeteoAPI()
        manager.add_api(open_meteo)
        st.success("✓ Open-Meteo API initialized")
    except Exception as e:
        st.warning(f"Failed to initialize Open-Meteo: {e}")

    # Add NASA POWER (no API key required) - always available
    try:
        nasa_power = NASAPowerAPI()
        manager.add_api(nasa_power)
        st.success("✓ NASA POWER API initialized")
    except Exception as e:
        st.warning(f"Failed to initialize NASA POWER: {e}")

    # Add OpenWeatherMap if API key is provided
    openweather_key = st.session_state.get('openweather_api_key', '')
    if openweather_key:
        try:
            openweather = OpenWeatherMapAPI(openweather_key)
            manager.add_api(openweather)
            st.success("✓ OpenWeatherMap API initialized")
        except Exception as e:
            st.warning(f"Failed to initialize OpenWeatherMap: {e}")

    # Add Tomorrow.io if API key is provided
    tomorrow_key = st.session_state.get('tomorrow_api_key', '')
    if tomorrow_key:
        try:
            tomorrow_io = TomorrowIOAPI(tomorrow_key)
            manager.add_api(tomorrow_io)
            st.success("✓ Tomorrow.io API initialized")
        except Exception as e:
            st.warning(f"Failed to initialize Tomorrow.io: {e}")

    return manager


def main():
    st.title("🌤️ Weather Parameters Integration")
    st.markdown("""
    Comprehensive weather data integration with multiple API sources, featuring automatic failover,
    historical analysis, and TMY (Typical Meteorological Year) generation for solar PPA projects.
    """)

    # Sidebar - Configuration
    with st.sidebar:
        st.header("⚙️ Configuration")

        # API Keys
        with st.expander("🔑 API Keys (Optional)", expanded=False):
            st.info("Open-Meteo and NASA POWER are free and don't require API keys.")

            openweather_key = st.text_input(
                "OpenWeatherMap API Key",
                type="password",
                help="Get your free API key at openweathermap.org"
            )
            if openweather_key:
                st.session_state.openweather_api_key = openweather_key

            tomorrow_key = st.text_input(
                "Tomorrow.io API Key",
                type="password",
                help="Get your API key at tomorrow.io"
            )
            if tomorrow_key:
                st.session_state.tomorrow_api_key = tomorrow_key

        # Location
        st.subheader("📍 Location")
        col1, col2 = st.columns(2)
        with col1:
            latitude = st.number_input(
                "Latitude",
                value=st.session_state.get('latitude', 28.6139),
                min_value=-90.0,
                max_value=90.0,
                format="%.4f",
                help="Latitude of the project site"
            )
        with col2:
            longitude = st.number_input(
                "Longitude",
                value=st.session_state.get('longitude', 77.2090),
                min_value=-180.0,
                max_value=180.0,
                format="%.4f",
                help="Longitude of the project site"
            )

        st.session_state.latitude = latitude
        st.session_state.longitude = longitude

        # Data Range
        st.subheader("📅 Data Range")
        data_type = st.radio(
            "Select Data Type",
            ["Current Weather", "Historical Data", "Forecast", "Long-term Analysis (TMY)"]
        )

        if data_type == "Historical Data":
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input(
                    "Start Date",
                    value=datetime.now() - timedelta(days=365),
                    max_value=datetime.now()
                )
            with col2:
                end_date = st.date_input(
                    "End Date",
                    value=datetime.now(),
                    max_value=datetime.now()
                )

        elif data_type == "Forecast":
            forecast_days = st.slider(
                "Forecast Days",
                min_value=1,
                max_value=16,
                value=7
            )

        elif data_type == "Long-term Analysis (TMY)":
            col1, col2 = st.columns(2)
            with col1:
                start_year = st.number_input(
                    "Start Year",
                    min_value=1980,
                    max_value=datetime.now().year - 1,
                    value=2010
                )
            with col2:
                end_year = st.number_input(
                    "End Year",
                    min_value=start_year + 1,
                    max_value=datetime.now().year,
                    value=2020
                )

        # Fetch button
        st.markdown("---")
        fetch_button = st.button("🔄 Fetch Weather Data", type="primary", use_container_width=True)

    # Main content
    tabs = st.tabs([
        "📊 Overview",
        "☀️ Solar Radiation",
        "🌡️ Temperature",
        "💨 Wind & Humidity",
        "📈 Analysis",
        "📄 Reports"
    ])

    # Tab 1: Overview
    with tabs[0]:
        st.header("Weather Data Overview")

        if fetch_button:
            with st.spinner("Initializing weather APIs..."):
                st.session_state.weather_manager = initialize_weather_manager()

            with st.spinner("Fetching weather data..."):
                manager = st.session_state.weather_manager

                if data_type == "Current Weather":
                    weather_data = manager.get_current_weather(latitude, longitude)
                    if weather_data:
                        st.session_state.weather_data = [weather_data]
                        st.success("✓ Current weather data fetched successfully!")
                    else:
                        st.error("Failed to fetch current weather data")

                elif data_type == "Historical Data":
                    weather_data = manager.get_historical_weather(
                        latitude, longitude,
                        datetime.combine(start_date, datetime.min.time()),
                        datetime.combine(end_date, datetime.min.time())
                    )
                    if weather_data:
                        st.session_state.weather_data = weather_data
                        st.success(f"✓ Fetched {len(weather_data)} historical records!")
                    else:
                        st.error("Failed to fetch historical weather data")

                elif data_type == "Forecast":
                    weather_data = manager.get_forecast(latitude, longitude, forecast_days)
                    if weather_data:
                        st.session_state.weather_data = weather_data
                        st.success(f"✓ Fetched {len(weather_data)} forecast records!")
                    else:
                        st.error("Failed to fetch forecast data")

                elif data_type == "Long-term Analysis (TMY)":
                    with st.spinner(f"Fetching {end_year - start_year + 1} years of data..."):
                        weather_data = manager.get_historical_weather(
                            latitude, longitude,
                            datetime(start_year, 1, 1),
                            datetime(end_year, 12, 31)
                        )
                        if weather_data:
                            st.session_state.weather_data = weather_data
                            st.success(f"✓ Fetched {len(weather_data)} records for TMY generation!")

                            # Generate TMY
                            with st.spinner("Generating Typical Meteorological Year..."):
                                tmy_gen = TMYGenerator()
                                tmy_data = tmy_gen.generate_tmy(weather_data)
                                if tmy_data:
                                    st.session_state.tmy_data = tmy_data
                                    st.success(f"✓ Generated TMY with {len(tmy_data)} data points!")
                        else:
                            st.error("Failed to fetch long-term weather data")

        # Display data summary
        if st.session_state.weather_data:
            analyzer = WeatherAnalyzer()
            stats = analyzer.analyze_data(st.session_state.weather_data)

            # Key metrics
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric(
                    "Avg Solar Irradiance",
                    f"{stats.avg_ghi:.1f} W/m²" if stats.avg_ghi else "N/A"
                )

            with col2:
                st.metric(
                    "Avg Temperature",
                    f"{stats.avg_temp:.1f}°C" if stats.avg_temp else "N/A"
                )

            with col3:
                st.metric(
                    "Peak Sun Hours",
                    f"{stats.peak_sun_hours:.2f} h/day" if stats.peak_sun_hours else "N/A"
                )

            with col4:
                st.metric(
                    "Data Points",
                    f"{stats.total_days:,}"
                )

            # Gauge charts
            st.plotly_chart(
                weather_charts.create_statistics_gauge_charts(vars(stats)),
                use_container_width=True
            )

            # Data quality info
            st.info(f"📊 Data Completeness: {stats.data_completeness * 100:.1f}% | "
                   f"Data Source: {st.session_state.weather_data[0].source}")

        else:
            st.info("👆 Configure your location and fetch weather data to get started.")

    # Tab 2: Solar Radiation
    with tabs[1]:
        st.header("☀️ Solar Radiation Analysis")

        if st.session_state.weather_data:
            analyzer = WeatherAnalyzer()
            df = pd.DataFrame([wd.to_dict() for wd in st.session_state.weather_data])
            df['timestamp'] = pd.to_datetime(df['timestamp'])

            # Time series chart
            st.plotly_chart(
                weather_charts.create_solar_radiation_chart(df),
                use_container_width=True
            )

            # Statistics
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Solar Statistics")
                stats = analyzer.analyze_data(st.session_state.weather_data)

                if stats.avg_ghi:
                    st.write(f"**Average GHI:** {stats.avg_ghi:.2f} W/m²")
                    st.write(f"**Maximum GHI:** {stats.max_ghi:.2f} W/m²")
                    st.write(f"**Minimum GHI:** {stats.min_ghi:.2f} W/m²")

                if stats.avg_dni:
                    st.write(f"**Average DNI:** {stats.avg_dni:.2f} W/m²")

                if stats.avg_dhi:
                    st.write(f"**Average DHI:** {stats.avg_dhi:.2f} W/m²")

                sunshine_stats = analyzer.calculate_sunshine_statistics(st.session_state.weather_data)
                st.write(f"**Sunshine Days/Year:** {sunshine_stats['sunshine_days']}")
                st.write(f"**Peak Sun Hours:** {sunshine_stats['avg_peak_sun_hours']:.2f} h/day")
                st.write(f"**Sunshine Hours/Year:** {sunshine_stats['sunshine_hours_per_year']:.0f} hours")

            with col2:
                st.subheader("Heatmap")
                st.plotly_chart(
                    weather_charts.create_heatmap_chart(df, 'ghi'),
                    use_container_width=True
                )

        else:
            st.info("No data available. Please fetch weather data first.")

    # Tab 3: Temperature
    with tabs[2]:
        st.header("🌡️ Temperature Analysis")

        if st.session_state.weather_data:
            analyzer = WeatherAnalyzer()
            df = pd.DataFrame([wd.to_dict() for wd in st.session_state.weather_data])
            df['timestamp'] = pd.to_datetime(df['timestamp'])

            # Temperature chart
            st.plotly_chart(
                weather_charts.create_temperature_chart(df),
                use_container_width=True
            )

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Temperature Statistics")
                stats = analyzer.analyze_data(st.session_state.weather_data)

                if stats.avg_temp:
                    st.write(f"**Average Ambient:** {stats.avg_temp:.1f}°C")
                    st.write(f"**Maximum:** {stats.max_temp:.1f}°C")
                    st.write(f"**Minimum:** {stats.min_temp:.1f}°C")

                if stats.avg_module_temp:
                    st.write(f"**Average Module Temp:** {stats.avg_module_temp:.1f}°C")

                # Temperature impact
                temp_impact = analyzer.calculate_temperature_impact(st.session_state.weather_data)
                if temp_impact['avg_efficiency_loss']:
                    st.write(f"**Avg Efficiency Loss:** {temp_impact['avg_efficiency_loss']:.2f}%")
                    st.write(f"**Max Efficiency Loss:** {temp_impact['max_efficiency_loss']:.2f}%")
                    st.write(f"**Min Efficiency Loss:** {temp_impact['min_efficiency_loss']:.2f}%")

            with col2:
                st.subheader("Temperature Impact")
                st.info("""
                **Temperature Effects:**
                - Higher module temperatures reduce efficiency
                - Typical coefficient: -0.4%/°C above 25°C
                - Wind cooling helps reduce temperatures
                """)

                # Wind cooling
                wind_cooling = analyzer.calculate_wind_cooling_factor(st.session_state.weather_data)
                if wind_cooling['avg_wind_cooling']:
                    st.write(f"**Avg Wind Cooling:** {wind_cooling['avg_wind_cooling']:.2f}°C")
                    st.write(f"**Avg Wind Speed:** {wind_cooling['avg_wind_speed']:.2f} m/s")

        else:
            st.info("No data available. Please fetch weather data first.")

    # Tab 4: Wind & Humidity
    with tabs[3]:
        st.header("💨 Wind and Humidity Analysis")

        if st.session_state.weather_data:
            df = pd.DataFrame([wd.to_dict() for wd in st.session_state.weather_data])
            df['timestamp'] = pd.to_datetime(df['timestamp'])

            # Wind chart
            st.plotly_chart(
                weather_charts.create_wind_chart(df),
                use_container_width=True
            )

            # Precipitation and humidity
            st.plotly_chart(
                weather_charts.create_precipitation_humidity_chart(df),
                use_container_width=True
            )

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Wind Rose")
                st.plotly_chart(
                    weather_charts.create_wind_rose(df),
                    use_container_width=True
                )

            with col2:
                st.subheader("Soiling Analysis")
                analyzer = WeatherAnalyzer()
                soiling = analyzer.estimate_soiling_factor(st.session_state.weather_data)

                st.write(f"**Estimated Soiling Loss:** {soiling['estimated_soiling_loss']:.1f}%")
                st.write(f"**Avg Days Between Rain:** {soiling['avg_days_between_rain']:.1f}")
                st.write(f"**Rainy Days/Year:** {soiling['rainy_days_per_year']}")
                st.write(f"**Recommended Cleaning:** {soiling['cleaning_frequency']}")

                st.info("""
                **Soiling Impact:**
                - Dust and debris reduce panel efficiency
                - Regular rainfall helps clean panels naturally
                - Manual cleaning may be needed in dry climates
                """)

        else:
            st.info("No data available. Please fetch weather data first.")

    # Tab 5: Analysis
    with tabs[4]:
        st.header("📈 Advanced Analysis")

        if st.session_state.weather_data:
            analyzer = WeatherAnalyzer()

            # Monthly averages
            st.subheader("Monthly Averages")
            monthly_df = analyzer.calculate_monthly_averages(st.session_state.weather_data)
            if not monthly_df.empty:
                st.plotly_chart(
                    weather_charts.create_monthly_averages_chart(monthly_df),
                    use_container_width=True
                )

            # Seasonal variation
            st.subheader("Seasonal Variation")
            seasonal_data = analyzer.analyze_seasonal_variation(st.session_state.weather_data)
            if seasonal_data:
                st.plotly_chart(
                    weather_charts.create_seasonal_comparison_chart(seasonal_data),
                    use_container_width=True
                )

                # Seasonal details
                for season, data in seasonal_data.items():
                    with st.expander(f"{season} Details"):
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            if 'avg_ghi' in data:
                                st.metric("Avg GHI", f"{data['avg_ghi']:.2f} W/m²")
                        with col2:
                            if 'avg_temp' in data:
                                st.metric("Avg Temp", f"{data['avg_temp']:.1f}°C")
                        with col3:
                            if 'total_rainfall' in data:
                                st.metric("Total Rainfall", f"{data['total_rainfall']:.1f} mm")

            # TMY Analysis
            if st.session_state.tmy_data:
                st.subheader("Typical Meteorological Year (TMY)")

                tmy_gen = TMYGenerator()
                quality = tmy_gen.analyze_tmy_quality(
                    st.session_state.tmy_data,
                    st.session_state.weather_data
                )

                st.success(f"✓ TMY generated with {len(st.session_state.tmy_data)} data points")

                st.write("**TMY Quality Metrics:**")
                for param, metrics in quality.items():
                    with st.expander(f"{param.upper()} Comparison"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write("**TMY**")
                            st.write(f"Mean: {metrics['tmy_mean']:.2f}")
                            st.write(f"Std Dev: {metrics['tmy_std']:.2f}")
                        with col2:
                            st.write("**Historical**")
                            st.write(f"Mean: {metrics['historical_mean']:.2f}")
                            st.write(f"Std Dev: {metrics['historical_std']:.2f}")

                        st.write(f"**Mean Difference:** {metrics['mean_difference_pct']:.2f}%")
                        st.write(f"**Std Dev Difference:** {metrics['std_difference_pct']:.2f}%")

        else:
            st.info("No data available. Please fetch weather data first.")

    # Tab 6: Reports
    with tabs[5]:
        st.header("📄 Reports and Export")

        if st.session_state.weather_data:
            analyzer = WeatherAnalyzer()

            # Text summary report
            st.subheader("Summary Report")
            report = analyzer.generate_summary_report(st.session_state.weather_data)
            st.text(report)

            # Export options
            st.subheader("Export Data")

            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("📥 Download CSV", use_container_width=True):
                    df = pd.DataFrame([wd.to_dict() for wd in st.session_state.weather_data])
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="Download Weather Data CSV",
                        data=csv,
                        file_name=f"weather_data_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv"
                    )

            with col2:
                if st.button("📊 Download Excel", use_container_width=True):
                    import tempfile
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
                        analyzer.export_to_excel(st.session_state.weather_data, tmp.name)
                        with open(tmp.name, 'rb') as f:
                            st.download_button(
                                label="Download Weather Data Excel",
                                data=f.read(),
                                file_name=f"weather_analysis_{datetime.now().strftime('%Y%m%d')}.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                            )

            with col3:
                if st.session_state.tmy_data and st.button("📄 Download TMY CSV", use_container_width=True):
                    import tempfile
                    tmy_gen = TMYGenerator()
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp:
                        tmy_gen.export_tmy_to_csv(st.session_state.tmy_data, tmp.name)
                        with open(tmp.name, 'r') as f:
                            st.download_button(
                                label="Download TMY CSV",
                                data=f.read(),
                                file_name=f"tmy_data_{datetime.now().strftime('%Y%m%d')}.csv",
                                mime="text/csv"
                            )

            # Data preview
            st.subheader("Data Preview")
            df = pd.DataFrame([wd.to_dict() for wd in st.session_state.weather_data[:100]])
            st.dataframe(df, use_container_width=True, height=400)

        else:
            st.info("No data available. Please fetch weather data first.")


if __name__ == "__main__":
    main()
