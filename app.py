import streamlit as st
import requests
import pandas as pd
import joblib
from datetime import datetime
import plotly.express as px


#  Load Models and Constants

renewable_model = joblib.load("Erneuerbare_model_1.pkl")
fossil_model = joblib.load("Erzeugung_model_1.pkl")

co2_factors = {
    "biomasse": 250,
    "Braunkohle": 1000,
    "Steinkohle": 820,
    "Erdgas": 560,
    "sonstige_konventionelle": 700
}

regions = ["50hertz", "amprion", "tennet", "transnetbw"]
region_coords = {
    "50hertz": (52.52, 13.405),
    "amprion": (51.48, 7.22),
    "tennet": (49.45, 11.08),
    "transnetbw": (48.78, 9.18)
}


# Weather Data Function

def get_weather_data(date, hour, region):
    """Fetch weather data from Open-Meteo API"""
    date_str = date.strftime("%Y-%m-%d")
    lat, lon = region_coords[region]
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
        f"&start_date={date_str}&end_date={date_str}"
        f"&hourly=temperature_2m,shortwave_radiation,windspeed_10m,cloudcover,precipitation"
    )
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return [
            data["hourly"]["temperature_2m"][hour],
            data["hourly"]["shortwave_radiation"][hour],
            data["hourly"]["windspeed_10m"][hour],
            data["hourly"]["cloudcover"][hour],
            data["hourly"]["precipitation"][hour],
            hour
        ]
    except Exception as e:
        st.error(f"Error fetching weather data: {e}")
        return None


# Generation Prediction

def predict_generation(weather, region):
    """Predict renewable and fossil generation for a given weather and region"""
    input_renewable = pd.DataFrame([{
        "temperature_2m_°C": weather[0],
        "Sonnenstrahlung_W/m²": weather[1],
        "wind_speed_10m_m/s": weather[2],
        "cloud_cover_%": weather[3],
        "precipitation_mm": weather[4],
        **{f"region_{r}": 1 if r == region else 0 for r in regions},
        "stunde": weather[5]
    }])
    renewable_pred = renewable_model.predict(input_renewable)[0]

    input_fossil = pd.DataFrame([{
        "Wasserkraft MWh Originalauflösungen": renewable_pred[0],
        "Wind Onshore MWh Originalauflösungen": renewable_pred[1],
        "Photovoltaik MWh Originalauflösungen": renewable_pred[2],
        "Sonstige Erneuerbare MWh Originalauflösungen": renewable_pred[3],
        "temperature_2m_°C": weather[0],
        "Sonnenstrahlung_W/m²": weather[1],
        "wind_speed_10m_m/s": weather[2],
        "cloud_cover_%": weather[3],
        "precipitation_mm": weather[4],
        **{f"region_{r}": 1 if r == region else 0 for r in regions},
        "stunde": weather[5]
    }])
    fossil_pred = fossil_model.predict(input_fossil)[0]

    return renewable_pred, fossil_pred

# CO₂ Forecast

def run_forecast(date, hour, region, energy_source):
    """Predict CO₂ emissions"""
    weather = get_weather_data(date, hour, region)
    if not weather:
        return None

    renewable_pred, fossil_pred = predict_generation(weather, region)

    if energy_source == "all_sources":
        emission = sum(
            fossil_pred[i] * list(co2_factors.values())[i]
            for i in range(len(co2_factors))
        )
    else:
        idx = list(co2_factors.keys()).index(energy_source)
        emission = fossil_pred[idx] * co2_factors[energy_source]

    total_generation = sum(renewable_pred) + sum(fossil_pred)
    return emission, total_generation

# CO₂ Intensity Comparison

def compare_co2_intensity(date, hour):
    """Compare CO₂ intensity between all regions"""
    intensity_data = []
    for region in regions:
        result = run_forecast(date, hour, region, "all_sources")
        if result:
            emission, total_generation = result
            co2_intensity = emission / total_generation
            intensity_data.append({"Region": region, "CO2_Intensity (g/kWh)": co2_intensity})
    return pd.DataFrame(intensity_data)


# Streamlit UI

st.title("🌍 CO₂ Forecast & Regional Intensity")

# Session state for forecast history
if "forecast_history" not in st.session_state:
    st.session_state.forecast_history = []

# Columns layout
st.set_page_config(layout="wide") 
col1, col2 = st.columns([1,1])

# Left Column: CO₂ Forecast

with col1:
    st.subheader("🔮 CO₂ Forecast")
    date = st.date_input("Select Date", value=datetime.today())
    hour = st.selectbox("Select Hour (0–23)", list(range(24)))
    region = st.selectbox("Select Region", regions)
    energy_source = st.selectbox("Select Energy Source", list(co2_factors.keys()) + ["all_sources"])

    if st.button("Generate CO₂ Forecast"):
        result = run_forecast(date, hour, region, energy_source)
        if result:
            emission, _ = result
            msg = f"{date.strftime('%d.%m.%Y')} {hour:02d}:00 - {energy_source} in {region}: {emission:.2f} kg CO₂"
            st.success(msg)
            st.session_state.forecast_history.append(msg)

    # Show forecast history
    if st.session_state.forecast_history:
        st.subheader("📜 Forecast History")
        for entry in reversed(st.session_state.forecast_history):
            st.markdown(f"- {entry}")


# Right Column: CO₂ Intensity Comparison

with col2:
    st.subheader("📊 CO₂ Intensity Comparison Between Regions")
    if st.button("Compare Regions"):
        with st.spinner("Calculating intensities..."):
            df_intensity = compare_co2_intensity(date, hour)
            fig = px.bar(
                df_intensity,
                x="Region",
                y="CO2_Intensity (g/kWh)",
                color="CO2_Intensity (g/kWh)",
                color_continuous_scale="RdYlGn_r",
                labels={"CO2_Intensity (g/kWh)": "CO₂ Intensity (g/kWh)"},
                title="Regional CO₂ Intensity Comparison"
            )
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(df_intensity)
