"""
Main FastAPI Application for Winter Smog Assistant
Serves REST API, Community Hotspot Reporting, and responsive frontend UI.
Powered by xAI Grok (default: grok-4.7 via openai SDK) and Open-Meteo telemetry.
"""

import os
from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Internal modules & Grok Multi-Agent Pipeline Runner
from src.mcp.server import fetch_coordinates_by_city, query_telemetry
from src.db import init_db, create_report, get_active_reports
from src.agent.runner import run_grok_pipeline, run_adk_pipeline, get_available_skills
from src.ml.inversion_predictor import predict_inversion_window
from src.services.impact_engine import compute_habit_impacts

# Initialize database on startup
init_db()

app = FastAPI(
    title="Winter Smog Assistant",
    description="GenAI-powered urban air quality navigation powered by xAI Grok (grok-4.7) multi-agent pipeline",
    version="2.1.0"
)

# Production CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = Path(__file__).parent / "static"


class HouseholdProfile(BaseModel):
    city: str = Field(default="Kolkata", description="Target city or neighborhood")
    has_children: bool = Field(default=True, description="Living with children under 12")
    has_elderly: bool = Field(default=True, description="Living with elderly adults (>65 yrs)")
    has_respiratory: bool = Field(default=True, description="Presence of asthma, COPD, or allergies")
    has_purifier: bool = Field(default=False, description="Presence of active air purifier/HEPA in home")
    cooking_fuel: str = Field(default="LPG / Natural Gas", description="Domestic cooking fuel/type")
    heating_fuel: str = Field(default="Electric / None", description="Winter space heating method")
    commute_mode: str = Field(default="Motorcycle / Open 2-Wheeler", description="Primary daily commute habit")
    commute_distance_km: float = Field(default=12.0, description="Daily roundtrip commute in km")


class HotspotReportCreate(BaseModel):
    city: str = Field(..., description="City name (e.g. Kolkata)")
    neighborhood: str = Field(..., description="Neighborhood or street/landmark (e.g. Park Circus, Salt Lake)")
    incident_type: str = Field(..., description="Type of pollution incident (e.g. Open Waste / Leaf Burning)")
    description: str = Field(..., description="Specific details of the smog/fire/dust event")
    severity: str = Field(default="High", description="Severity level: Moderate, High, Critical")
    latitude: Optional[float] = None
    longitude: Optional[float] = None


@app.get("/health")
@app.get("/api/health")
def health_check():
    """Production health readiness and environment verification endpoint."""
    model = os.environ.get("GROK_MODEL", "grok-4.7")
    has_api_key = bool(os.environ.get("XAI_API_KEY"))
    port = int(os.environ.get("PORT", 8000))
    return {
        "status": "ok",
        "app": "Winter Smog Assistant",
        "llm_provider": "xAI Grok",
        "llm_mode": "live_grok" if has_api_key else "deterministic_fallback",
        "grok_api_key_configured": has_api_key,
        "model": model,
        "port": port,
        "base_url": "https://api.x.ai/v1",
        "pipeline": "3-Stage Sequential Multi-Agent Pipeline",
        "telemetry_provider": "Open-Meteo Geocoding & Air Quality APIs",
        "community_hotspot_reporting": "active"
    }


@app.get("/api/agent-info")
@app.get("/api/adk-info")
def agent_info():
    """Returns multi-agent pipeline architecture, sub-agents, and loaded skills."""
    model = os.environ.get("GROK_MODEL", "grok-4.7")
    loaded_skills = get_available_skills()
    return {
        "root_agent": "WinterSmogOrchestrator",
        "description": f"3-stage sequential multi-agent system powered by xAI Grok ({model}) for winter smog navigation.",
        "llm_provider": "xAI Grok",
        "model": model,
        "base_url": "https://api.x.ai/v1",
        "sub_agents": [
            {
                "name": "TelemetryHotspotAgent",
                "description": "Gathers live atmospheric air quality, weather, and ML inversion predictions.",
                "output_key": "telemetry_and_hotspots"
            },
            {
                "name": "FamilyActionPlannerAgent",
                "description": f"Generates protective daily routines and mitigations using xAI Grok ({model}).",
                "output_key": "raw_action_plan"
            },
            {
                "name": "SafetyImpactCriticAgent",
                "description": "Audits µg/m³ units, verifies dose calculations, and enforces disclaimers.",
                "output_key": "validated_plan"
            }
        ],
        "loaded_skills": loaded_skills
    }


@app.get("/api/telemetry")
def get_telemetry(city: str = Query(default="Kolkata", description="City name"), hourly: bool = Query(default=False)):
    """Fetch current Open-Meteo telemetry for any city."""
    try:
        geo = fetch_coordinates_by_city(city)
        lat = geo["latitude"]
        lon = geo["longitude"]
        resolved_name = f"{geo['name']}, {geo.get('admin1', '')} ({geo.get('country', '')})"
        data = query_telemetry(lat, lon, resolved_name, hourly=hourly)
        return data
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/ml/predict-inversion")
def predict_inversion(city: str = Query(default="Kolkata", description="Target city for ML inversion prediction")):
    """
    Predict next-6-hour PM2.5 (µg/m³) and atmospheric thermal inversion risk using trained ML regressor.
    Labeled [ML MODEL FORECAST] per GEMINI.md standards.
    """
    try:
        prediction = predict_inversion_window(city=city)
        return prediction
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"ML Inversion prediction failed: {str(exc)}")


@app.get("/api/reports")
def list_reports(city: Optional[str] = Query(default=None, description="Optional city filter")):
    """List active, unexpired hyperlocal pollution reports (4-hour dynamic window)."""
    try:
        reports = get_active_reports(city)
        return {
            "success": True,
            "count": len(reports),
            "reports": reports
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch reports: {str(exc)}")


@app.post("/api/reports")
def submit_report(report: HotspotReportCreate):
    """Submit a community hyperlocal pollution incident report (expires in 4 hours)."""
    try:
        new_report = create_report(
            city=report.city,
            neighborhood=report.neighborhood,
            incident_type=report.incident_type,
            description=report.description,
            severity=report.severity,
            latitude=report.latitude,
            longitude=report.longitude
        )
        return {
            "success": True,
            "message": f"Hotspot reported successfully for {report.neighborhood}. Active for 4 hours.",
            "report": new_report
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to record report: {str(exc)}")


@app.post("/api/generate-plan")
def create_plan(profile: HouseholdProfile):
    """
    Generates a personalized 4-section Winter Smog Action Plan by invoking the
    xAI Grok Sequential Pipeline (Telemetry & Hotspots -> Family Planner -> Safety Critic).
    """
    try:
        result = run_grok_pipeline(profile.model_dump())
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to generate plan via Grok pipeline: {str(exc)}")


class HabitImpactRequest(BaseModel):
    pm25: float = Field(default=142.0, description="Ambient outdoor PM2.5 in µg/m³")
    commute_mode: str = Field(default="Motorcycle / Open 2-Wheeler", description="Commute habit")
    commute_distance_km: float = Field(default=12.0, description="Commute distance in km")
    has_children: bool = Field(default=True, description="Living with children under 12")
    has_elderly: bool = Field(default=True, description="Living with elderly adults")
    has_respiratory: bool = Field(default=True, description="Living with respiratory conditions")
    toggles: Optional[dict] = Field(default=None, description="Active habit toggles")


@app.post("/api/compute-impact")
def calculate_habit_impact(req: HabitImpactRequest):
    """
    Computes deterministic PM2.5 dose saved (µg), cigarette-equivalents avoided,
    and CO2e emissions avoided for custom active toggles.
    """
    try:
        impacts = compute_habit_impacts(
            pm25=req.pm25,
            commute_mode=req.commute_mode,
            commute_dist_km=req.commute_distance_km,
            has_children=req.has_children,
            has_elderly=req.has_elderly,
            has_respiratory=req.has_respiratory,
            toggles=req.toggles
        )
        return {"success": True, "impacts": impacts}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to compute impact: {str(exc)}")


# Serve static web frontend
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/")
def serve_index():
    """Serve single-page frontend application."""
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "Winter Smog Assistant API is online. Place static assets in src/static/"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("src.main:app", host="0.0.0.0", port=port, reload=False)
