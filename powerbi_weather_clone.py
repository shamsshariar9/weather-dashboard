import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import time

# =========================
# PAGE CONFIG (POWER BI STYLE)
# =========================
st.set_page_config(page_title="Power BI Weather Clone", layout="wide")

st.title("📊 POWER BI STYLE WEATHER ANALYTICS DASHBOARD")

# =========================
# CONFIG
# =========================
API_KEY = "128a14aac7432d9b47fca143c0745682"
UNITS = "metric"

CITIES = {
    "Kuala Lumpur": (3.1390, 101.6869),
    "London": (51.5072, -0.1276),
    "New York": (40.7128, -74.0060),
    "Tokyo": (35.6762, 139.6503)
}

# =========================
# SIDEBAR (POWER BI FILTER PANEL)
# =========================
city = st.sidebar.selectbox("🌍 Select City", list(CITIES.keys()))
mode = st.sidebar.radio("Mode", ["Live API", "Offline Demo"])
refresh = st.sidebar.button("🔄 Refresh Dashboard")

# =========================
# OFFLINE DATA (SAFE MODE)
# =========================
offline = {
    "Kuala Lumpur": {"temp": 30, "humidity": 80, "clouds": 90, "wind": 2.5, "desc": "cloudy"},
    "London": {"temp": 15, "humidity": 70, "clouds": 60, "wind": 4.0, "desc": "rainy"},
    "New York": {"temp": 22, "humidity": 65, "clouds": 40, "wind": 3.2, "desc": "clear"},
    "Tokyo": {"temp": 25, "humidity": 75, "clouds": 50, "wind": 2.0, "desc": "sunny"}
}

# =========================
# CACHE (PREVENT API OVERLOAD)
# =========================
cache = {}
CACHE_TIME = 120

def get_weather(city):
    if mode == "Offline Demo":
        return offline[city]

    if city in cache:
        data, t = cache[city]
        if time.time() - t < CACHE_TIME:
            return data

    lat, lon = CITIES[city]

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"lat": lat, "lon": lon, "appid": API_KEY, "units": UNITS}

    try:
        r = requests.get(url, params=params, timeout=5)
        d = r.json()

        result = {
            "temp": d["main"]["temp"],
            "humidity": d["main"]["humidity"],
            "clouds": d["clouds"]["all"],
            "wind": d["wind"]["speed"],
            "desc": d["weather"][0]["description"]
        }

        cache[city] = (result, time.time())
        return result

    except:
        return offline[city]

# =========================
# WEATHER SCORE ENGINE
# =========================
def score(temp, hum, wind):
    return max(0, 100 - (abs(temp-25)*2 + hum*0.15 + wind*4))

# =========================
# LOAD DATA
# =========================
data = get_weather(city)

# =========================
# KPI CARDS (POWER BI STYLE)
# =========================
col1, col2, col3, col4 = st.columns(4)

col1.metric("🌡️ Temperature", f"{data['temp']} °C")
col2.metric("💧 Humidity", f"{data['humidity']} %")
col3.metric("☁️ Cloud", f"{data['clouds']} %")
col4.metric("🌬️ Wind", f"{data['wind']} m/s")

st.subheader(f"🌥️ Condition: {data['desc'].title()}")
st.subheader(f"🧠 Weather Score: {score(data['temp'], data['humidity'], data['wind'])}/100")

# =========================
# BI BAR CHART
# =========================
fig, ax = plt.subplots()
ax.bar(["Temp", "Humidity", "Cloud", "Wind"],
       [data["temp"], data["humidity"], data["clouds"], data["wind"]])
ax.set_title("📊 Power BI KPI Visualization")
st.pyplot(fig)

# =========================
# MULTI-CITY COMPARISON
# =========================
cities = []
scores = []

for c in CITIES:
    d = get_weather(c)
    cities.append(c)
    scores.append(score(d["temp"], d["humidity"], d["wind"]))

fig2, ax2 = plt.subplots()
ax2.bar(cities, scores)
ax2.set_title("🌍 Multi-City Score Comparison (BI View)")
st.pyplot(fig2)

# =========================
# EXPORT DATASET
# =========================
df = pd.DataFrame({"City": cities, "Score": scores})

st.download_button(
    "📥 Download BI Dataset",
    df.to_csv(index=False),
    "bi_weather_data.csv"
)

# =========================
# FOOTER
# =========================
st.caption(f"Last Updated: {datetime.now()}")