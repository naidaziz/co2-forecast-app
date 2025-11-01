# 🌍 CO₂ Forecast & Regional Intensity Comparison App

This is a **Streamlit app** for forecasting CO₂ emissions and comparing CO₂ intensity between regions in Germany. The app allows users to explore energy generation and emissions interactively, based on weather and historical energy data from **[SMARD.de](https://www.smard.de/)**.



## App Overview

The app has **two main functionalities**, displayed in two wide columns for better user experience:

### 1. CO₂ Forecast
- Select **date**, **hour**, **region** (50Hertz, Amprion, TenneT, TransnetBW), and **energy source** (biomass, lignite, coal, gas, other, or total).  
- The app predicts CO₂ emissions for the selected parameters using trained ML models:
  1. **Renewable Energy Model** – predicts solar, wind, hydro, and other renewable generation based on weather.
  2. **Fossil Energy Model** – predicts fossil generation; CO₂ emissions are then calculated using emission factors.  
- The forecast is displayed immediately in the app.  
- **Historical Forecasts** from the current session are stored and shown below the input panel.

### 2. Regional CO₂ Intensity Comparison
- Compares CO₂ intensity (g/kWh) between the four transmission regions.  
- Takes weather and generation predictions into account to calculate total energy production and intensity.  
- Interactive bar chart allows visual comparison between regions.


## How the Forecast Works

To generate reliable predictions, the app uses:

- **Weather Data**: temperature, solar radiation, wind speed, cloud cover, and precipitation via **Open-Meteo API**.  
- **Regional Allocation**: four German transmission system operators for regional differences.  

**Model Flow:**

1. **Renewable Model** → predicts renewable energy generation.  
2. **Fossil Model** → predicts fossil energy generation.  
3. **CO₂ Calculation** → applies emission factors to fossil generation to produce CO₂ forecasts.
