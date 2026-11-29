"""
Agent Definition for Winter Smog Assistant
Constructs the 3-stage Sequential Agent architecture:
1. TelemetryHotspotAgent (Open-Meteo telemetry & active community reports + ML boundary forecast)
2. FamilyActionPlannerAgent (xAI Grok + 4 domain skills from .agents/skills/)
3. SafetyImpactCriticAgent (Audits µg/m³ units, verifies dose calculations, enforces disclaimers)

Fully decoupled from hard runtime dependencies on Google ADK.
"""

import os
from pathlib import Path
from typing import Dict, Any, List, Optional

from src.mcp.server import fetch_coordinates_by_city, query_telemetry
from src.db import get_active_reports
from src.ml.inversion_predictor import predict_inversion_window

BASE_DIR = Path(__file__).resolve().parent.parent.parent
SKILLS_DIR = BASE_DIR / ".agents" / "skills"


def get_city_telemetry_and_hotspots(city: str) -> Dict[str, Any]:
    """Tool to fetch Open-Meteo atmospheric telemetry and SQLite community reports for a city."""
    geo = fetch_coordinates_by_city(city)
    lat = geo["latitude"]
    lon = geo["longitude"]
    resolved_name = f"{geo['name']}, {geo.get('admin1', '')} ({geo.get('country', '')})"
    telemetry = query_telemetry(lat, lon, resolved_name, hourly=False)
    active_reports = get_active_reports(city)
    return {
        "telemetry": telemetry,
        "active_community_reports": active_reports
    }


# Lightweight Agent representation decoupled from ADK runtime
class SimpleSkill:
    def __init__(self, name: str, path: Path):
        self.name = name
        self.path = path


class SimpleSkillToolset:
    def __init__(self, skills: List[SimpleSkill]):
        self.skills = skills


class SimpleAgent:
    def __init__(self, name: str, model: str, description: str, tools: Optional[List[Any]] = None, instruction: str = "", output_key: str = "", sub_agents: Optional[List[Any]] = None):
        self.name = name
        self.model = model
        self.description = description
        self.tools = tools or []
        self.instruction = instruction
        self.output_key = output_key
        self.sub_agents = sub_agents or []


# Load the four skills from .agents/skills/
skills_list = []
if SKILLS_DIR.exists():
    for skill_name in ["smog-routine-planner", "indoor-air-quality", "sustainable-alternatives", "impact-quantifier"]:
        s_dir = SKILLS_DIR / skill_name
        if s_dir.exists():
            skills_list.append(SimpleSkill(name=skill_name, path=s_dir))

skills_toolset = SimpleSkillToolset(skills=skills_list)

grok_model = os.environ.get("GROK_MODEL", "grok-4.7")

# --- Agent 1: Telemetry & Hotspot Agent ---
telemetry_hotspot_agent = SimpleAgent(
    name="TelemetryHotspotAgent",
    model=grok_model,
    description="Gathers live atmospheric air quality, weather, active neighborhood hotspot reports, and ML inversion predictions.",
    tools=[get_city_telemetry_and_hotspots, predict_inversion_window],
    instruction="""You are the Telemetry & Hotspot Agent for the Winter Smog Assistant.
Gather real-time environmental data and ML boundary-layer forecasts.
Report all particulate metrics strictly in µg/m³.
Explicitly mark telemetry as [MODEL ESTIMATE / FORECAST].""",
    output_key="telemetry_and_hotspots"
)

# --- Agent 2: Family Action Planner Agent ---
family_action_planner_agent = SimpleAgent(
    name="FamilyActionPlannerAgent",
    model=grok_model,
    description="Generates protective daily routines, indoor air mitigation steps, and sustainable lifestyle swaps using xAI Grok.",
    tools=[skills_toolset],
    instruction="""You are the Family Action Planner Agent powered by xAI Grok.
Using environmental data and the family's profile, consult the loaded domain skills in .agents/skills/.""",
    output_key="raw_action_plan"
)

# --- Agent 3: Safety & Impact Critic Agent ---
safety_impact_critic_agent = SimpleAgent(
    name="SafetyImpactCriticAgent",
    model=grok_model,
    description="Audits the action plan for scientific precision, unit formatting (µg/m³), dose math, and health disclaimers.",
    tools=[skills_toolset],
    instruction="""You are the Safety & Impact Critic Agent.
Rigorously review and validate the plan:
1. UNIT VALIDATION: Verify every PM2.5 and PM10 concentration explicitly specifies 'µg/m³'.
2. DOSE AUDIT: Check the mathematical formula for inhaled PM2.5 dose reduction: Dose = C × V_E × t × (1 - η_mask).
3. Enforce the non-diagnostic medical disclaimer.""",
    output_key="validated_plan"
)

# --- Root Orchestrator Pipeline ---
root_agent = SimpleAgent(
    name="WinterSmogOrchestrator",
    model=grok_model,
    description="3-stage sequential multi-agent system powered by xAI Grok for winter smog navigation.",
    sub_agents=[telemetry_hotspot_agent, family_action_planner_agent, safety_impact_critic_agent]
)
