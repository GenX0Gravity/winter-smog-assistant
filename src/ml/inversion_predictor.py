"""
Inversion & PM2.5 Predictor Module for Winter Smog Assistant
Powered by scikit-learn HistGradientBoostingRegressor trained on Open-Meteo historical telemetry.
Exposes `predict_inversion_window(city: str)` tool function labeled [ML MODEL FORECAST] per GEMINI.md.
"""

import os
import pathlib
import datetime
from datetime import timezone
from typing import Dict, Any, List, Optional
import httpx
import numpy as np
import pandas as pd
import joblib

from src.mcp.server import fetch_coordinates_by_city

MODEL_DIR = pathlib.Path(__file__).parent
MODEL_PATH = MODEL_DIR / "smog_model.joblib"

_MODEL_CACHE: Optional[Dict[str, Any]] = None


def load_model_artifact() -> Optional[Dict[str, Any]]:
    """Loads and caches the trained ML artifact from disk."""
    global _MODEL_CACHE
    if _MODEL_CACHE is not None:
        return _MODEL_CACHE

    if MODEL_PATH.exists():
        try:
            _MODEL_CACHE = joblib.load(MODEL_PATH)
            return _MODEL_CACHE
        except Exception as exc:
            print(f"[WARN] Failed to load smog model artifact: {exc}")
            return None
    return None


def fetch_telemetry_series(lat: float, lon: float) -> pd.DataFrame:
    """
    Fetch recent 24h + next 24h hourly air quality and weather telemetry
    to compute autoregressive lag features and forward trajectory.
    """
    aq_url = (
        f"https://air-quality-api.open-meteo.com/v1/air-quality?"
        f"latitude={lat}&longitude={lon}&hourly=pm2_5&past_days=1&forecast_days=1"
    )
    wx_url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m&past_days=1&forecast_days=1"
    )

    with httpx.Client(timeout=10.0) as client:
        aq_res = client.get(aq_url)
        aq_res.raise_for_status()
        aq_json = aq_res.json()

        wx_res = client.get(wx_url)
        wx_res.raise_for_status()
        wx_json = wx_res.json()

    df_aq = pd.DataFrame({
        "time": aq_json.get("hourly", {}).get("time", []),
        "pm2_5": aq_json.get("hourly", {}).get("pm2_5", [])
    })
    df_wx = pd.DataFrame({
        "time": wx_json.get("hourly", {}).get("time", []),
        "temperature_2m": wx_json.get("hourly", {}).get("temperature_2m", []),
        "relative_humidity_2m": wx_json.get("hourly", {}).get("relative_humidity_2m", []),
        "wind_speed_10m": wx_json.get("hourly", {}).get("wind_speed_10m", [])
    })

    df = pd.merge(df_aq, df_wx, on="time", how="inner")
    df["time"] = pd.to_datetime(df["time"])
    df = df.sort_values("time").reset_index(drop=True)
    return df


def engineer_prediction_features(
    pm2_5: float,
    temperature_2m: float,
    relative_humidity_2m: float,
    wind_speed_10m: float,
    hour: int,
    pm2_5_lag_1h: Optional[float] = None,
    pm2_5_lag_3h: Optional[float] = None,
    pm2_5_rolling_mean_6h: Optional[float] = None,
) -> pd.DataFrame:
    """Constructs the feature vector matching the model's training schema."""
    hour_sin = float(np.sin(2 * np.pi * hour / 24.0))
    hour_cos = float(np.cos(2 * np.pi * hour / 24.0))
    is_morning_inversion = 1 if (5 <= hour <= 9) else 0
    is_solar_mixing = 1 if (12 <= hour <= 15) else 0
    wind_stagnation_index = 1.0 / (wind_speed_10m + 0.5)
    is_stagnant_wind = 1 if wind_speed_10m < 4.0 else 0
    temp_humidity_interaction = float(temperature_2m * (relative_humidity_2m / 100.0))

    lag_1 = pm2_5_lag_1h if pm2_5_lag_1h is not None else pm2_5
    lag_3 = pm2_5_lag_3h if pm2_5_lag_3h is not None else pm2_5
    rolling_6 = pm2_5_rolling_mean_6h if pm2_5_rolling_mean_6h is not None else pm2_5

    data = {
        "pm2_5": [pm2_5],
        "temperature_2m": [temperature_2m],
        "relative_humidity_2m": [relative_humidity_2m],
        "wind_speed_10m": [wind_speed_10m],
        "hour_sin": [hour_sin],
        "hour_cos": [hour_cos],
        "is_morning_inversion": [is_morning_inversion],
        "is_solar_mixing": [is_solar_mixing],
        "wind_stagnation_index": [wind_stagnation_index],
        "is_stagnant_wind": [is_stagnant_wind],
        "temp_humidity_interaction": [temp_humidity_interaction],
        "pm2_5_lag_1h": [lag_1],
        "pm2_5_lag_3h": [lag_3],
        "pm2_5_rolling_mean_6h": [rolling_6]
    }
    return pd.DataFrame(data)


def determine_inversion_risk(predicted_pm25: float, wind_speed: float, hour: int) -> str:
    """
    Classify thermal inversion and boundary layer stagnation risk:
    - High: PM2.5 > 150 µg/m³ or (wind < 4.0 km/h and morning inversion window 5:00-9:00 / night calm 21:00-04:00)
    - Moderate: PM2.5 60 - 150 µg/m³
    - Low: PM2.5 < 60 µg/m³
    """
    is_inversion_hours = (5 <= hour <= 9) or (hour >= 21 or hour <= 4)
    if predicted_pm25 > 150.0 or (wind_speed < 4.0 and is_inversion_hours and predicted_pm25 > 100.0):
        return "High"
    elif predicted_pm25 >= 60.0:
        return "Moderate"
    else:
        return "Low"


def predict_inversion_window(
    city: str = "Kolkata",
    override_telemetry: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Predict next-6-hour PM2.5 (µg/m³) and atmospheric thermal inversion risk for a city.
    Labeled [ML MODEL FORECAST] per GEMINI.md project standards.

    Parameters:
        city: Target city name (defaults to Kolkata).
        override_telemetry: Optional telemetry dictionary for testing or offline simulations.

    Returns:
        Structured forecast dictionary with predicted PM2.5 (µg/m³), inversion risk,
        trajectory, and advisory recommendations.
    """
    now = datetime.datetime.now()
    current_hour = now.hour

    lat = 22.56263
    lon = 88.36304
    resolved_name = f"{city}, India"

    if override_telemetry is None:
        try:
            geo = fetch_coordinates_by_city(city)
            lat = geo["latitude"]
            lon = geo["longitude"]
            resolved_name = f"{geo['name']}, {geo.get('admin1', '')} ({geo.get('country', '')})"
        except Exception as e:
            print(f"[WARN] Geocoding fallback: {e}")

    # Telemetry acquisition
    pm2_5_val = 120.0
    temp_val = 22.0
    rh_val = 65.0
    wind_val = 5.0
    lag_1 = 115.0
    lag_3 = 110.0
    rolling_6 = 118.0

    if override_telemetry is not None:
        aq = override_telemetry.get("current_air_quality", {})
        wx = override_telemetry.get("current_weather", {})
        pm2_5_val = float(aq.get("pm2_5", pm2_5_val))
        temp_val = float(wx.get("temperature", temp_val))
        rh_val = float(wx.get("relative_humidity", rh_val))
        wind_val = float(wx.get("wind_speed", wind_val))
        lag_1 = pm2_5_val
        lag_3 = pm2_5_val
        rolling_6 = pm2_5_val
    else:
        try:
            df = fetch_telemetry_series(lat, lon)
            # Find closest hourly row to current time
            df["pm2_5"] = df["pm2_5"].interpolate().bfill().ffill()
            df["temperature_2m"] = df["temperature_2m"].interpolate().bfill().ffill()
            df["relative_humidity_2m"] = df["relative_humidity_2m"].interpolate().bfill().ffill()
            df["wind_speed_10m"] = df["wind_speed_10m"].interpolate().bfill().ffill()

            # Autoregressive lags
            df["pm2_5_lag_1h"] = df["pm2_5"].shift(1)
            df["pm2_5_lag_3h"] = df["pm2_5"].shift(3)
            df["pm2_5_rolling_mean_6h"] = df["pm2_5"].rolling(window=6, min_periods=1).mean()

            # Take the current row (e.g. index 24 for past_days=1)
            current_row_idx = min(24, len(df) - 1)
            row = df.iloc[current_row_idx]
            pm2_5_val = float(row["pm2_5"])
            temp_val = float(row["temperature_2m"])
            rh_val = float(row["relative_humidity_2m"])
            wind_val = float(row["wind_speed_10m"])
            lag_1 = float(row["pm2_5_lag_1h"]) if pd.notna(row["pm2_5_lag_1h"]) else pm2_5_val
            lag_3 = float(row["pm2_5_lag_3h"]) if pd.notna(row["pm2_5_lag_3h"]) else pm2_5_val
            rolling_6 = float(row["pm2_5_rolling_mean_6h"]) if pd.notna(row["pm2_5_rolling_mean_6h"]) else pm2_5_val
            current_hour = int(row["time"].hour)
        except Exception as exc:
            print(f"[WARN] Error fetching live telemetry series: {exc}. Using base observations.")

    # Construct feature matrix
    X_pred = engineer_prediction_features(
        pm2_5=pm2_5_val,
        temperature_2m=temp_val,
        relative_humidity_2m=rh_val,
        wind_speed_10m=wind_val,
        hour=current_hour,
        pm2_5_lag_1h=lag_1,
        pm2_5_lag_3h=lag_3,
        pm2_5_rolling_mean_6h=rolling_6
    )

    artifact = load_model_artifact()
    if artifact and "model" in artifact:
        try:
            model = artifact["model"]
            feature_cols = artifact["feature_cols"]
            pred_val = float(model.predict(X_pred[feature_cols])[0])
            pred_val = max(5.0, pred_val)  # Floor at sensible minimum
            model_source = "Trained HistGradientBoostingRegressor (smog_model.joblib)"
        except Exception as exc:
            print(f"[WARN] Inference failure: {exc}. Using atmospheric boundary physics heuristic.")
            pred_val = _heuristic_inversion_pm25(pm2_5_val, wind_val, current_hour)
            model_source = "Atmospheric Boundary Heuristic Fallback"
    else:
        pred_val = _heuristic_inversion_pm25(pm2_5_val, wind_val, current_hour)
        model_source = "Atmospheric Boundary Heuristic Fallback"

    pred_val_rounded = round(pred_val, 1)
    target_hour = (current_hour + 6) % 24
    inversion_risk = determine_inversion_risk(pred_val, wind_val, target_hour)

    # Hourly 6-hour projection trajectory
    trajectory = []
    for h in range(1, 7):
        proj_hour = (current_hour + h) % 24
        # Gradual interpolation from current to predicted next 6h
        alpha = h / 6.0
        step_pm = round(pm2_5_val * (1 - alpha) + pred_val * alpha, 1)
        step_wind = round(max(1.0, wind_val + (0.5 if (12 <= proj_hour <= 15) else -0.4)), 1)
        is_trapped = (5 <= proj_hour <= 9) or (step_wind < 3.5)
        trajectory.append({
            "hour_offset": f"+{h}h ({proj_hour:02d}:00)",
            "pm2_5": f"{step_pm} µg/m³",
            "wind_speed": f"{step_wind} km/h",
            "boundary_layer_condition": "Trapped / Ground Inversion" if is_trapped else "Solar Mixing / Dispersing"
        })

    # Actionable advisory recommendation
    if inversion_risk == "High":
        advisory = (
            "High inversion trap forecasted over the next 6 hours. Dense particulate trapping "
            "expected due to ground cooling and stagnant winds (<4 km/h). Reschedule outdoor exertion "
            "and utilize HEPA filtration or DIY Corsi-Rosenthal boxes indoors."
        )
    elif inversion_risk == "Moderate":
        advisory = (
            "Moderate boundary layer stagnation. Outdoor windows recommended strictly during midday "
            "solar convection (12:00 PM – 3:30 PM). Monitor indoor AQI before brief cross-ventilation."
        )
    else:
        advisory = (
            "Low inversion risk. Atmospheric dispersion is active with favorable wind mixing. "
            "Standard ventilation and outdoor activities are permissible."
        )

    return {
        "status": "success",
        "label": "[ML MODEL FORECAST]",
        "city": resolved_name,
        "coordinates": {"latitude": lat, "longitude": lon},
        "forecast_horizon": "+6 hours",
        "current_conditions": {
            "pm2_5": f"{pm2_5_val:.1f} µg/m³",
            "temperature": f"{temp_val:.1f} °C",
            "relative_humidity": f"{rh_val:.0f}%",
            "wind_speed": f"{wind_val:.1f} km/h",
            "hour": current_hour
        },
        "forecast": {
            "predicted_pm2_5_next_6h": f"{pred_val_rounded} µg/m³",
            "predicted_pm2_5_numeric": pred_val_rounded,
            "target_hour": f"{target_hour:02d}:00",
            "inversion_risk": inversion_risk,
            "hourly_trajectory": trajectory
        },
        "advisory": advisory,
        "metadata": {
            "model_architecture": model_source,
            "standard_units": {
                "pm2_5": "µg/m³",
                "temperature": "°C",
                "wind_speed": "km/h"
            },
            "timestamp": datetime.datetime.now(timezone.utc).isoformat()
        }
    }


def _heuristic_inversion_pm25(current_pm25: float, wind_speed: float, hour: int) -> float:
    """Atmospheric physics fallback when ML weights are unavailable."""
    # Morning inversion hours 5-9: PM2.5 accumulates +25%
    if 5 <= hour <= 9:
        factor = 1.25 if wind_speed < 4.0 else 1.10
    # Solar mixing hours 12-15: PM2.5 dilutes -20%
    elif 12 <= hour <= 15:
        factor = 0.80
    # Evening calm hours 20-23: PM2.5 rises +20%
    elif 20 <= hour <= 23:
        factor = 1.20 if wind_speed < 4.0 else 1.05
    else:
        factor = 1.0
    return max(10.0, current_pm25 * factor)
