"""
Training Pipeline for Next-6-Hour PM2.5 & Thermal Inversion Predictor
Fetches 90 days of historical hourly telemetry for Kolkata from Open-Meteo,
engineers atmospheric boundary layer features, trains a regressor, and saves
the artifact to src/ml/smog_model.joblib.
"""

import sys
import os
import pathlib
import datetime
from datetime import timezone
import httpx
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

KOLKATA_LAT = 22.56263
KOLKATA_LON = 88.36304

AIR_QUALITY_HIST_URL = (
    f"https://air-quality-api.open-meteo.com/v1/air-quality?"
    f"latitude={KOLKATA_LAT}&longitude={KOLKATA_LON}&hourly=pm2_5&past_days=90"
)
WEATHER_HIST_URL = (
    f"https://api.open-meteo.com/v1/forecast?"
    f"latitude={KOLKATA_LAT}&longitude={KOLKATA_LON}&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m&past_days=90"
)

MODEL_DIR = pathlib.Path(__file__).parent
MODEL_PATH = MODEL_DIR / "smog_model.joblib"


def fetch_historical_dataset() -> pd.DataFrame:
    """Fetch 90 days of historical hourly air quality and weather data from Open-Meteo."""
    print("Fetching past 90 days of hourly data from Open-Meteo for Kolkata...")
    with httpx.Client(timeout=20.0) as client:
        aq_res = client.get(AIR_QUALITY_HIST_URL)
        aq_res.raise_for_status()
        aq_json = aq_res.json()

        wx_res = client.get(WEATHER_HIST_URL)
        wx_res.raise_for_status()
        wx_json = wx_res.json()

    aq_hourly = aq_json.get("hourly", {})
    wx_hourly = wx_json.get("hourly", {})

    df_aq = pd.DataFrame({
        "time": aq_hourly.get("time", []),
        "pm2_5": aq_hourly.get("pm2_5", [])
    })

    df_wx = pd.DataFrame({
        "time": wx_hourly.get("time", []),
        "temperature_2m": wx_hourly.get("temperature_2m", []),
        "relative_humidity_2m": wx_hourly.get("relative_humidity_2m", []),
        "wind_speed_10m": wx_hourly.get("wind_speed_10m", [])
    })

    df = pd.merge(df_aq, df_wx, on="time", how="inner")
    df["time"] = pd.to_datetime(df["time"])
    df = df.sort_values("time").reset_index(drop=True)
    print(f"Dataset successfully compiled: {len(df)} hourly records.")
    return df


def engineer_features(df: pd.DataFrame) -> (pd.DataFrame, list):
    """Engineer diurnal atmospheric, inversion, and stagnation features."""
    df = df.copy()
    # Forward-fill and interpolate any transient sensor nulls
    df["pm2_5"] = df["pm2_5"].interpolate().bfill().ffill()
    df["temperature_2m"] = df["temperature_2m"].interpolate().bfill().ffill()
    df["relative_humidity_2m"] = df["relative_humidity_2m"].interpolate().bfill().ffill()
    df["wind_speed_10m"] = df["wind_speed_10m"].interpolate().bfill().ffill()

    # Time & Diurnal cyclical features
    df["hour"] = df["time"].dt.hour
    df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24.0)
    df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24.0)

    # Specific diurnal boundary layer windows
    df["is_morning_inversion"] = ((df["hour"] >= 5) & (df["hour"] <= 9)).astype(int)
    df["is_solar_mixing"] = ((df["hour"] >= 12) & (df["hour"] <= 15)).astype(int)

    # Wind stagnation indicator (inversion traps happen under calm winds < 4 km/h)
    df["wind_stagnation_index"] = 1.0 / (df["wind_speed_10m"] + 0.5)
    df["is_stagnant_wind"] = (df["wind_speed_10m"] < 4.0).astype(int)

    # Thermodynamic interaction: cold + humid air condenses particulates
    df["temp_humidity_interaction"] = df["temperature_2m"] * (df["relative_humidity_2m"] / 100.0)

    # Autoregressive lags
    df["pm2_5_lag_1h"] = df["pm2_5"].shift(1)
    df["pm2_5_lag_3h"] = df["pm2_5"].shift(3)
    df["pm2_5_rolling_mean_6h"] = df["pm2_5"].rolling(window=6, min_periods=1).mean()

    # Target: PM2.5 6 hours into the future
    df["target_next_6h_pm25"] = df["pm2_5"].shift(-6)

    # Drop edge rows with NaN target or lags
    df_clean = df.dropna().reset_index(drop=True)

    feature_cols = [
        "pm2_5",
        "temperature_2m",
        "relative_humidity_2m",
        "wind_speed_10m",
        "hour_sin",
        "hour_cos",
        "is_morning_inversion",
        "is_solar_mixing",
        "wind_stagnation_index",
        "is_stagnant_wind",
        "temp_humidity_interaction",
        "pm2_5_lag_1h",
        "pm2_5_lag_3h",
        "pm2_5_rolling_mean_6h"
    ]

    return df_clean, feature_cols


def train_and_save_model():
    """Execute training pipeline and save serialized artifact."""
    df_raw = fetch_historical_dataset()
    df, feature_cols = engineer_features(df_raw)

    # Chronological temporal split (80% train, 20% test)
    split_idx = int(len(df) * 0.8)
    train_df = df.iloc[:split_idx]
    test_df = df.iloc[split_idx:]

    X_train = train_df[feature_cols]
    y_train = train_df["target_next_6h_pm25"]
    X_test = test_df[feature_cols]
    y_test = test_df["target_next_6h_pm25"]

    print(f"Training on {len(X_train)} samples, testing on {len(X_test)} samples...")

    model = HistGradientBoostingRegressor(
        max_iter=150,
        learning_rate=0.08,
        max_depth=6,
        random_state=42
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae = float(mean_absolute_error(y_test, preds))
    rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
    r2 = float(r2_score(y_test, preds))

    print("\n--- Model Evaluation Results ---")
    print(f"Target: Next-6-Hour PM2.5 (µg/m³)")
    print(f"Mean Absolute Error (MAE): {mae:.2f} µg/m³")
    print(f"Root Mean Squared Error (RMSE): {rmse:.2f} µg/m³")
    print(f"R² Score: {r2:.3f}")

    # Package model metadata
    artifact = {
        "model": model,
        "feature_cols": feature_cols,
        "trained_at": datetime.datetime.now(timezone.utc).isoformat(),
        "city": "Kolkata, West Bengal (India)",
        "coordinates": {"latitude": KOLKATA_LAT, "longitude": KOLKATA_LON},
        "target_horizon": "6 hours",
        "target_unit": "µg/m³",
        "metrics": {
            "mae": mae,
            "rmse": rmse,
            "r2": r2
        }
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, MODEL_PATH)
    print(f"\nModel artifact successfully saved to: {MODEL_PATH}")
    return artifact


if __name__ == "__main__":
    train_and_save_model()
