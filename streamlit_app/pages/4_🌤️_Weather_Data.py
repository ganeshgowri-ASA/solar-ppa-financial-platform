"""Weather Data page."""

import streamlit as st
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from modules.weather_integration import WeatherAPI

st.set_page_config(page_title="Weather Data", page_icon="🌤️", layout="wide")

st.title("🌤️ Weather Data Integration")
st.markdown("OpenWeatherMap, Tomorrow.io, and Open-Meteo API integration")

with st.sidebar:
    st.header("Location")
    lat = st.number_input("Latitude", value=20.5937)
    lon = st.number_input("Longitude", value=78.9629)

if st.button("🌡️ Fetch Weather Data", type="primary"):
    with st.spinner("Fetching weather data..."):
        api = WeatherAPI()
        weather = api.get_current_weather(lat, lon)
        radiation = api.get_solar_radiation(lat, lon)

        st.session_state.weather_data = weather
        st.session_state.radiation_data = radiation

if 'weather_data' in st.session_state:
    st.header("Current Weather")

    weather = st.session_state.weather_data

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Temperature", f"{weather.get('temperature', 0):.1f}°C")
    col2.metric("Humidity", f"{weather.get('humidity', 0):.0f}%")
    col3.metric("Wind Speed", f"{weather.get('wind_speed', 0):.1f} m/s")
    col4.metric("Cloud Cover", f"{weather.get('clouds', 0):.0f}%")

    if 'radiation_data' in st.session_state:
        st.header("Solar Radiation")
        rad = st.session_state.radiation_data

        col1, col2, col3 = st.columns(3)
        col1.metric("GHI", f"{rad.get('ghi', 0):.2f} kWh/m²/day")
        col2.metric("DNI", f"{rad.get('dni', 0):.2f} kWh/m²/day")
        col3.metric("DHI", f"{rad.get('dhi', 0):.2f} kWh/m²/day")
else:
    st.info("Fetch weather data to see results")
    st.warning("⚠️ API keys required - configure in .env file")
