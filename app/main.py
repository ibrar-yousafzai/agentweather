import streamlit as st
import sys
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent
sys.path.append(str(root_dir))

from src.config import DEFAULT_CITY, CITY_COORDINATES
from src.agents.weather_agent import WeatherAgent

st.set_page_config(page_title="AgentWeather Dashboard", page_icon="🌤️", layout="wide")

st.title("🌤️ AgentWeather Dashboard")
st.markdown("AI-driven weather insights, ML forecasting, and autonomous advisories.")

# Sidebar
st.sidebar.header("Location & Settings")
selected_city = st.sidebar.selectbox("Choose City", list(CITY_COORDINATES.keys()), index=0)

coords = CITY_COORDINATES[selected_city]
st.sidebar.write(f"**Coordinates:** Lat {coords['lat']}, Lon {coords['lon']}")

# Main Content
col1, col2 = st.columns(2)

with col1:
    st.subheader("Current Weather Overview")
    st.metric(label="Temperature", value="28 °C", delta="1.2 °C")
    st.metric(label="Humidity", value="65%")
    st.metric(label="Wind Speed", value="15 km/h")

with col2:
    st.subheader("🤖 AI Agent Advisory")
    agent = WeatherAgent()
    advisory = agent.generate_advisory(
        current_weather={"temp": 28, "condition": "Sunny"},
        forecast={"rain_prob": 10}
    )
    st.info(advisory)

st.divider()
st.subheader("Forecast & Trends")
st.line_chart({"Day 1": 27, "Day 2": 28, "Day 3": 29, "Day 4": 26, "Day 5": 25})
