"""
Lightweight Open-Meteo Air Quality & Weather MCP Server
Fetches real-time and hourly air quality (us_aqi, pm2_5, pm10, nitrogen_dioxide, carbon_monoxide)
and weather data (temperature, humidity, wind speed) for any city name or latitude/longitude.

Zero API key required. Adheres to GEMINI.md standards (µg/m³, telemetry attribution).
"""

import sys
import json
import httpx
from typing import Optional, Dict, Any
from mcp.server.mcpserver import MCPServer

# Initialize MCP server
mcp = MCPServer(
    name="open-meteo-air-quality-weather",
    description="Fetches real-time and hourly air quality and weather telemetry via Open-Meteo APIs."
)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def get_aqi_category(us_aqi: Optional[int]) -> str:
    """Classify US AQI into standard EPA / GEMINI.md health bands."""
    if us_aqi is None:
        return "Unknown"
    if us_aqi <= 50:
        return "Good (0-50)"
    elif us_aqi <= 100:
        return "Moderate (51-100)"
    elif us_aqi <= 150:
        return "Unhealthy for Sensitive Groups (101-150)"
    elif us_aqi <= 200:
        return "Unhealthy (151-200)"
    elif us_aqi <= 300:
        return "Very Unhealthy (201-300)"
    else:
        return "Hazardous (301+)"


def fetch_coordinates_by_city(city: str) -> Dict[str, Any]:
    """Resolve city name to coordinates via Open-Meteo Geocoding API."""
    params = {"name": city, "count": 1, "language": "en", "format": "json"}
    with httpx.Client(timeout=10.0) as client:
        resp = client.get(GEOCODING_URL, params=params)
        resp.raise_for_status()
        data = resp.json()

    results = data.get("results")
    if not results or len(results) == 0:
        raise ValueError(f"Location not found for city: '{city}'")

    top = results[0]
    return {
        "name": top.get("name"),
        "latitude": top.get("latitude"),
        "longitude": top.get("longitude"),
        "country": top.get("country"),
        "admin1": top.get("admin1"),
        "timezone": top.get("timezone", "UTC")
    }


def query_telemetry(
    latitude: float,
    longitude: float,
    location_name: str,
    hourly: bool = False
) -> Dict[str, Any]:
    """Fetch air quality and weather from Open-Meteo APIs."""
    aq_params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "us_aqi,pm2_5,pm10,nitrogen_dioxide,carbon_monoxide",
        "timezone": "auto"
    }
    if hourly:
        aq_params["hourly"] = "us_aqi,pm2_5,pm10,nitrogen_dioxide,carbon_monoxide"

    wx_params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "timezone": "auto"
    }
    if hourly:
        wx_params["hourly"] = "temperature_2m,relative_humidity_2m,wind_speed_10m"

    with httpx.Client(timeout=10.0) as client:
        aq_resp = client.get(AIR_QUALITY_URL, params=aq_params)
        aq_resp.raise_for_status()
        aq_data = aq_resp.json()

        wx_resp = client.get(WEATHER_URL, params=wx_params)
        wx_resp.raise_for_status()
        wx_data = wx_resp.json()

    current_aq = aq_data.get("current", {})
    current_wx = wx_data.get("current", {})
    us_aqi_val = current_aq.get("us_aqi")

    result: Dict[str, Any] = {
        "location": {
            "query_name": location_name,
            "latitude": latitude,
            "longitude": longitude,
            "timezone": aq_data.get("timezone")
        },
        "telemetry_metadata": {
            "source_type": "[MODEL ESTIMATE / FORECAST]",
            "provider": "Open-Meteo (European CAMS & ECMWF atmospheric dispersion models)",
            "observation_time": current_aq.get("time"),
            "standard_units": {
                "pm2_5": "µg/m³",
                "pm10": "µg/m³",
                "nitrogen_dioxide": "µg/m³",
                "carbon_monoxide": "µg/m³",
                "temperature_2m": "°C",
                "relative_humidity_2m": "%",
                "wind_speed_10m": "km/h"
            }
        },
        "current_air_quality": {
            "us_aqi": us_aqi_val,
            "category": get_aqi_category(us_aqi_val),
            "pm2_5": current_aq.get("pm2_5"),
            "pm2_5_unit": "µg/m³",
            "pm10": current_aq.get("pm10"),
            "pm10_unit": "µg/m³",
            "nitrogen_dioxide": current_aq.get("nitrogen_dioxide"),
            "nitrogen_dioxide_unit": "µg/m³",
            "carbon_monoxide": current_aq.get("carbon_monoxide"),
            "carbon_monoxide_unit": "µg/m³"
        },
        "current_weather": {
            "temperature": current_wx.get("temperature_2m"),
            "temperature_unit": "°C",
            "relative_humidity": current_wx.get("relative_humidity_2m"),
            "humidity_unit": "%",
            "wind_speed": current_wx.get("wind_speed_10m"),
            "wind_speed_unit": "km/h"
        }
    }

    if hourly:
        result["hourly_air_quality"] = aq_data.get("hourly", {})
        result["hourly_weather"] = wx_data.get("hourly", {})

    return result


@mcp.tool()
def get_air_quality_and_weather(
    city: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    hourly: bool = False
) -> str:
    """
    Fetches real-time air quality (us_aqi, pm2_5, pm10, nitrogen_dioxide, carbon_monoxide)
    and weather data (temperature, humidity, wind speed) for a city name or coordinates.
    All particulate metrics are formatted in µg/m³.
    
    Args:
        city: City name (e.g. 'Kolkata', 'Delhi', 'London')
        latitude: Latitude coordinate if city is not provided
        longitude: Longitude coordinate if city is not provided
        hourly: If True, includes next 24-48 hours forecast series
    """
    if not city and (latitude is None or longitude is None):
        return json.dumps({
            "error": "Either 'city' or both 'latitude' and 'longitude' must be provided."
        })

    try:
        resolved_name = city or f"{latitude},{longitude}"
        lat = latitude
        lon = longitude

        if city:
            geo = fetch_coordinates_by_city(city)
            lat = geo["latitude"]
            lon = geo["longitude"]
            resolved_name = f"{geo['name']}, {geo.get('admin1', '')} ({geo.get('country', '')})"

        telemetry = query_telemetry(lat, lon, resolved_name, hourly=hourly)
        return json.dumps(telemetry, indent=2)

    except Exception as exc:
        return json.dumps({"error": str(exc)})


@mcp.tool()
def geocode_location(city: str) -> str:
    """
    Resolves a city name to its latitude, longitude, country, and admin division.
    
    Args:
        city: Name of the city (e.g. 'Kolkata')
    """
    try:
        geo = fetch_coordinates_by_city(city)
        return json.dumps(geo, indent=2)
    except Exception as exc:
        return json.dumps({"error": str(exc)})


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        target_city = sys.argv[2] if len(sys.argv) > 2 else "Kolkata"
        print(f"Testing Open-Meteo MCP server tool for: '{target_city}'...")
        output = get_air_quality_and_weather(city=target_city, hourly=False)
        print(output)
    else:
        # Run standard MCP server over stdio
        mcp.run(transport="stdio")
