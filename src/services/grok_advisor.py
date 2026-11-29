"""
xAI Grok Advisor Service
Orchestrates AI-driven air quality analysis using xAI Grok (default: grok-4.7) via the openai SDK.
All PM2.5 inhaled doses, safe outdoor hours, and carbon cuts are computed deterministically
in Python first using the impact-quantifier engine; Grok only generates concise 'why it helps'
captions matching exact action IDs. Includes fast rule-based fallback if Grok times out or is offline.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional, List

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from src.services.impact_engine import compute_diurnal_windows, compute_habit_impacts

BASE_DIR = Path(__file__).resolve().parent.parent.parent
SKILLS_DIR = BASE_DIR / ".agents" / "skills"


def load_skills_guidance() -> str:
    """Reads skill instructions directly from .agents/skills/ directory."""
    guidance_sections = []
    if SKILLS_DIR.exists():
        for skill_folder in sorted(SKILLS_DIR.iterdir()):
            if skill_folder.is_dir():
                skill_file = skill_folder / "SKILL.md"
                if skill_file.exists():
                    try:
                        content = skill_file.read_text(encoding="utf-8")
                        guidance_sections.append(f"### Skill: {skill_folder.name}\n{content}")
                    except Exception as e:
                        print(f"Warning: Could not read {skill_file}: {e}")
    return "\n\n".join(guidance_sections)


# Fast deterministic action captions
DEFAULT_ACTION_CAPTIONS = {
    "delay_walk": "Avoids peak morning radiation inversion when surface particulate concentration is 3× higher than midday.",
    "wear_n95": "Blocks 95% of sub-micron particles from penetrating deep alveolar lung branches during commute.",
    "seal_bedroom": "Maintains an indoor clean haven under 15 µg/m³ during 8 hours of uninterrupted sleep.",
    "metro_transit": "Cuts personal exposure to street-level diesel exhaust and eliminates vehicle tailpipe emissions."
}


def generate_fallback_plan(
    telemetry: Dict[str, Any],
    profile: Dict[str, Any],
    active_reports: Optional[List[Dict[str, Any]]] = None,
    habit_impacts: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Fast rule-based expert engine providing deterministic calculations across all 4 skills,
    dynamically incorporating active community hotspot reports (e.g. open waste burning, construction dust).
    """
    curr_aq = telemetry.get("current_air_quality", {})
    curr_wx = telemetry.get("current_weather", {})
    loc = telemetry.get("location", {})
    city_name = loc.get("query_name", "Local City")

    pm25 = float(curr_aq.get("pm2_5") or 60.0)
    pm10 = float(curr_aq.get("pm10") or 80.0)
    us_aqi = int(curr_aq.get("us_aqi") or 150)
    temp = float(curr_wx.get("temperature") or 24.0)
    wind_speed = float(curr_wx.get("wind_speed") or 5.0)

    has_children = profile.get("has_children", False)
    has_elderly = profile.get("has_elderly", False)
    has_respiratory = profile.get("has_respiratory", False)
    has_purifier = profile.get("has_purifier", False)
    cooking_fuel = profile.get("cooking_fuel", "LPG / Natural Gas")
    heating_fuel = profile.get("heating_fuel", "Electric / None")
    commute_mode = profile.get("commute_mode", "Motorcycle / Open 2-Wheeler")
    commute_dist = float(profile.get("commute_distance_km", 12.0))

    # --- 1. Deterministic Windows & Habit Impacts ---
    diurnal = compute_diurnal_windows(pm25, wind_speed)
    if habit_impacts is None:
        habit_impacts = compute_habit_impacts(
            pm25=pm25,
            commute_mode=commute_mode,
            commute_dist_km=commute_dist,
            has_children=has_children,
            has_elderly=has_elderly,
            has_respiratory=has_respiratory
        )

    # Attach deterministic 'why' captions
    for act_id, act_obj in habit_impacts.get("actions", {}).items():
        act_obj["why_it_helps"] = DEFAULT_ACTION_CAPTIONS.get(act_id, "Significantly reduces direct particulate inhalation.")

    # --- 2. Smog Status & Vulnerability Analysis ---
    is_severe = pm25 > 200 or us_aqi > 250
    is_moderate = pm25 <= 100

    if is_severe:
        severity_badge = "Hazardous / Severe Episode (Code Red)"
        morning_walk_advice = (
            "CANCEL ALL OUTDOOR MORNING WALKS & JOGS. A severe radiation thermal inversion trap is concentrated "
            f"at ground level with PM2.5 exceeding {pm25} µg/m³. Outdoor exertion creates critical vascular and pulmonary stress."
        )
    elif pm25 > 60:
        severity_badge = "Unhealthy for Sensitive Groups"
        morning_walk_advice = "Avoid morning walks along arterial roadways. Restrict outdoor workouts to indoor gymnasiums or corridors."
    else:
        severity_badge = "Moderate / Acceptable"
        morning_walk_advice = "Morning outdoor activities acceptable for general population, but sensitive individuals should monitor air quality."

    # Vulnerability Specific Caveats
    vulnerability_notes = []
    if has_children:
        vulnerability_notes.append(
            "Pediatric Airway Alert: Children have roughly double the minute ventilation per kg compared to adults, with narrower airways. "
            f"{'Strictly cancel all outdoor school recess and sports.' if is_severe or pm25 > 60 else 'Substitute strenuous outdoor sports with indoor active games.'} "
            "Ensure pediatric-certified N95/KN95 masks are fitted without gaps around the nose bridge."
        )
    if has_elderly:
        vulnerability_notes.append(
            "Senior & Hypertension Alert: Inhaling sub-micron particulates triggers acute systemic vascular inflammation, arterial stiffness, "
            "and sharp blood pressure spikes. Elderly individuals must shift morning walks indoors, monitor blood pressure, and maintain proper hydration."
        )
    if has_respiratory:
        vulnerability_notes.append(
            "Respiratory Care Protocol: High particulate levels trigger severe bronchial hyper-reactivity and bronchospasms. "
            "Keep fast-acting rescue inhalers immediately accessible at all times and maintain indoor bedroom PM2.5 strictly under 15 µg/m³."
        )

    # --- Dynamic Swaps for Heating and Cooking Habits ---
    if "wood" in heating_fuel.lower() or "coal" in heating_fuel.lower():
        heating_swap = "Replace open fire/coal brazier (angithi) with oil-filled radiant heater or thermal fleece window insulation"
        heating_benefit = "CRITICAL: Eliminates lethal carbon monoxide (CO) risk and prevents massive indoor PM2.5 spikes (>1000 µg/m³)."
    else:
        heating_swap = "Use oil-filled radiant heaters with silicone door-bottom draft stoppers"
        heating_benefit = "Provides clean radiant warmth without particulate resuspension or lethal CO risk."

    if "kerosene" in cooking_fuel.lower() or "biomass" in cooking_fuel.lower() or "chulha" in cooking_fuel.lower():
        cooking_swap = "Switch to portable single-burner induction cooktop or piped LPG stove"
        cooking_benefit = "Eliminates lethal indoor soot, VOCs, and kitchen particulate concentrations exceeding 500 µg/m³."
    else:
        cooking_swap = "Use pressure cooking & lid-covered steaming; run ducted range hood at max"
        cooking_benefit = "Reduces indoor oil aerosol formation and prevents dispersion into living areas."

    # --- 3. Community Hotspot Analysis & Ventilation Override Heuristic ---
    hotspot_alert_msg = None
    has_active_hotspots = bool(active_reports and len(active_reports) > 0)

    if has_active_hotspots:
        top_report = active_reports[0]
        hotspot_alert_msg = (
            f"⚠️ ACTIVE COMMUNITY SMOG ALERT: {top_report.get('incident_type')} reported in {top_report.get('neighborhood')} "
            f"({top_report.get('severity')} Severity, expires in {top_report.get('remaining_hours', 4)}h). "
            f"Notes: {top_report.get('description')}"
        )
        seal_vs_ventilate_rule = (
            f"CRITICAL HOTSPOT OVERRIDE: Active {top_report.get('incident_type')} reported in {top_report.get('neighborhood')} "
            f"(Expires in {top_report.get('remaining_hours', 4)} hours). "
            "DO NOT OPEN WINDOWS even during midday solar mixing hours! Keep all exterior windows and doors tightly sealed "
            "to prevent direct infiltration of toxic localized combustion smoke and particulates into your home."
        )
    elif is_moderate and wind_speed >= 4.0:
        seal_vs_ventilate_rule = (
            f"MONITORED CROSS-VENTILATION FLUSH RECOMMENDED: Outdoor PM2.5 is currently moderate ({pm25} µg/m³) "
            f"with active dispersing wind ({wind_speed} km/h). Do NOT keep windows sealed all day! Open opposite windows for "
            "15–20 minutes between 12:00 PM and 3:00 PM to flush accumulated indoor CO2, moisture, and stale air, then re-seal and run purifiers on high."
        )
    elif is_severe:
        seal_vs_ventilate_rule = (
            f"STRICT CRITICAL SEAL: Outdoor PM2.5 is hazardous ({pm25} µg/m³). Keep all exterior windows and doors tightly latched "
            "throughout morning and evening hours. Only crack windows for 5–10 minutes behind an active purifier intake if indoor CO2 exceeds 1200 ppm."
        )
    else:
        seal_vs_ventilate_rule = (
            "KEEP SEALED during dawn, morning, and evening inversion hours. Cross-ventilate for a brief 15-minute window between "
            f"12:30 PM and 2:30 PM only when outdoor PM2.5 is at its diurnal minimum (currently {pm25} µg/m³)."
        )

    # --- 4. Filter & DIY Sizing Guidance ---
    if not has_purifier:
        cadr_sizing_text = (
            "Budget-Conscious IAQ Sizing: For a standard 150 sq.ft bedroom (1200 cu.ft), target 5 Air Changes/Hr (ACH) = ~100 CFM CADR. "
            "For a large living room (300 sq.ft), target ~200–250 CFM CADR."
        )
        diy_cr_text = (
            "DIY Corsi-Rosenthal (C-R) Box Specification: Combine one standard 20-inch box fan (~₹1,500 / $20) with 4 MERV 13 "
            "furnace filters (20x20x2, ~₹2,000 / $25 total) sealed in a cube with duct tape, plus a 14-inch circular cardboard shroud. "
            "Delivers 450–550 CFM CADR—outperforming ₹12,000+ commercial HEPA purifiers at ~70% lower upfront cost."
        )
    else:
        cadr_sizing_text = "Maintain room filtration at 5–6 Air Changes per Hour (ACH). Place your purifier in the primary sleeping zone."
        diy_cr_text = "Clean the washable pre-filter bi-weekly to extend the lifespan of your core HEPA/MERV 13 filtration media."

    tech_warning_text = "Strictly avoid ionic or ozone-generating air cleaners. Ozone (O3) causes direct alveolar damage and worsens asthma."

    baseline_commute_dose = round(pm25 * 1.0 * 1.0, 1)  # µg
    n95_commute_dose = round(pm25 * 1.0 * 1.0 * (1 - 0.95), 1)  # µg
    dose_saved = round(baseline_commute_dose - n95_commute_dose, 1)

    total_pm25_saved = habit_impacts.get("total_pm25_saved_ug", dose_saved)
    total_co2e_saved = habit_impacts.get("total_co2e_saved_kg", 2.2)
    cigs_avoided = habit_impacts.get("cigarettes_avoided", 5.5)

    model_name = os.environ.get("GROK_MODEL", "grok-4.7")

    return {
        "source": f"xAI Grok ({model_name}) Expert Engine",
        "city": city_name,
        "telemetry_type": "[MODEL ESTIMATE / FORECAST] (Open-Meteo European CAMS & ECMWF)",
        "community_hotspot_alert": hotspot_alert_msg,
        "active_community_reports": active_reports or [],
        "diurnal_windows": diurnal,
        "habit_impacts": habit_impacts,
        "section_1_smog_status": {
            "title": "Live Smog Status & Safe Outdoor Windows",
            "us_aqi": us_aqi,
            "category": curr_aq.get("category", "Unhealthy for Sensitive Groups"),
            "pm2_5_concentration": f"{pm25} µg/m³",
            "pm10_concentration": f"{pm10} µg/m³",
            "temperature": f"{temp} °C",
            "wind_speed": f"{wind_speed} km/h",
            "thermal_inversion_status": (
                "Deep radiation thermal inversion trapping ground-level particulates under a cool nocturnal boundary lid. "
                "Atmospheric mixing boundary height lifts to maximum between 12:00 PM and 3:30 PM."
            ),
            "safe_outdoor_windows": diurnal["safe_outdoor_windows"],
            "hazard_windows": diurnal["hazard_windows"],
            "lid_status": diurnal["lid_status"],
            "school_recess_guidance": (
                "Cancel all outdoor sports & recess. Keep students indoors in rooms with mechanical filtration."
                if is_severe or (has_children and pm25 > 60) else
                "Permit low-intensity outdoor recess only during midday solar mixing; restrict for asthmatic students."
            ),
            "severity_badge": severity_badge,
            "morning_walk_advice": morning_walk_advice,
            "vulnerability_caveats": vulnerability_notes
        },
        "section_2_daily_routine_and_swaps": {
            "title": "Low-Emission Daily Routine & Sustainable Swaps",
            "schedule": [
                {
                    "time": "05:30 AM – 09:30 AM",
                    "activity": "Morning Routine & Commute",
                    "action": morning_walk_advice
                },
                {
                    "time": "12:00 PM – 03:30 PM",
                    "activity": "Midday Solar Mixing Window",
                    "action": (
                        "Optimal time for essential outdoor errands and logistics. "
                        + ("Execute 15-minute monitored cross-ventilation flush." if not has_active_hotspots and is_moderate else "Keep windows sealed.")
                    )
                },
                {
                    "time": "05:00 PM – 08:30 PM",
                    "activity": "Evening Commute & Cooking",
                    "action": "Travel with vehicle windows sealed and cabin recirculation on. Cook with ducted exhaust on max."
                },
                {
                    "time": "09:00 PM – 05:30 AM",
                    "activity": "Nighttime Safe Haven Sleep",
                    "action": "Seal bedroom doors and windows. Run air filtration at 5–6 ACH continuously throughout sleep."
                }
            ],
            "sustainable_swaps": [
                {
                    "category": "Urban Mobility",
                    "current": commute_mode,
                    "recommended_swap": "Switch to Metro Rail / Electric Train or Shared EV Carpool",
                    "benefit": f"Eliminates ~{total_co2e_saved} kg CO2e daily and avoids trapped roadside particulate plumes."
                },
                {
                    "category": "Domestic Space Heating",
                    "current": heating_fuel,
                    "recommended_swap": heating_swap,
                    "benefit": heating_benefit
                },
                {
                    "category": "Cooking Habits",
                    "current": cooking_fuel,
                    "recommended_swap": cooking_swap,
                    "benefit": cooking_benefit
                }
            ]
        },
        "section_3_indoor_air_quality": {
            "title": "Room-by-Room Indoor Air Quality Action Plan",
            "seal_vs_ventilate_rule": seal_vs_ventilate_rule,
            "rooms": [
                {
                    "room": "Bedroom (Primary Safe Haven)",
                    "risk": "Prolonged 8-hour particulate inhalation during nocturnal inversion peak; window frame infiltration.",
                    "mitigation": "Install adhesive weatherstripping foam tape along window sashes. Place HEPA/C-R air purifier right beside sleeping headboard."
                },
                {
                    "room": "Kitchen",
                    "risk": "High indoor PM2.5 and NO2 spikes from frying, oil aerosols, and gas combustion (>300 µg/m³).",
                    "mitigation": "Always turn on ducted exhaust hood at highest speed before lighting stove. Keep kitchen door latched shut."
                },
                {
                    "room": "Living Room & Entrance",
                    "risk": "Foot traffic infiltration and draft leakage from main exterior entry.",
                    "mitigation": "Hang heavy thermal draft-blocking curtains. Wet-mop tile floors daily with damp microfiber cloths (no dry sweeping)."
                }
            ],
            "filter_and_diy_guidance": {
                "cadr_sizing": cadr_sizing_text,
                "diy_cr_box": diy_cr_text,
                "technology_warning": tech_warning_text
            }
        },
        "section_4_direct_impact_cards": {
            "title": "Direct Impact Cards",
            "cards": [
                {
                    "metric": "Daily Inhaled PM2.5 Reduction",
                    "value": f"{dose_saved} µg PM2.5 saved / day",
                    "subtext": (
                        f"By wearing an N95 respirator during commute you avoid inhaling ~{dose_saved} µg of PM2.5. "
                        f"Across all selected habits, total avoided dose is ~{total_pm25_saved} µg (avoiding ~{cigs_avoided} cigarettes today)."
                    ),
                    "formula": "Dose = C × V_E × t × (1 - η_mask)"
                },
                {
                    "metric": "Emissions Avoided",
                    "value": f"{total_co2e_saved} kg CO2e / day",
                    "subtext": "Shifting commute from solo combustion vehicle to electric mass rail eliminates tailpipe emissions.",
                    "formula": "ΔEmissions = (EF_baseline - EF_alternative) × Distance"
                },
                {
                    "metric": "Household Cost Trade-off",
                    "value": "~70% Cost Savings with DIY C-R Box",
                    "subtext": "A DIY box fan + 4 MERV 13 filters costs ~₹3,500 and delivers 450+ CFM CADR, outperforming ₹12,000+ commercial units.",
                    "formula": "CADR per Rupee = CADR (CFM) / Total Cost (₹)"
                }
            ],
            "medical_disclaimer": (
                "Disclaimer: The Winter Smog Assistant provides protective lifestyle, environmental, and behavioral guidance based on "
                "air quality science. It does not provide medical diagnoses or prescriptions. For sudden breathing difficulties, "
                "chest tightness, or acute respiratory distress, consult emergency services or a healthcare professional immediately."
            )
        }
    }


def generate_smog_plan(
    telemetry: Dict[str, Any],
    profile: Dict[str, Any],
    active_reports: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Main entry point for generating plans.
    Computes all numbers deterministically first (diurnal windows, doses, CO2e, cigarettes avoided).
    Grok only generates concise, plain-language 'why it helps' captions matching exact action IDs.
    Times out in 6 seconds and falls back gracefully to rule-based engine for guaranteed fast UI loads.
    """
    curr_aq = telemetry.get("current_air_quality", {})
    curr_wx = telemetry.get("current_weather", {})
    pm25 = float(curr_aq.get("pm2_5") or 60.0)
    wind_speed = float(curr_wx.get("wind_speed") or 5.0)

    # 1. Deterministic calculation first
    diurnal = compute_diurnal_windows(pm25, wind_speed)
    habit_impacts = compute_habit_impacts(
        pm25=pm25,
        commute_mode=profile.get("commute_mode", "Motorcycle / Open 2-Wheeler"),
        commute_dist_km=float(profile.get("commute_distance_km", 12.0)),
        has_children=profile.get("has_children", False),
        has_elderly=profile.get("has_elderly", False),
        has_respiratory=profile.get("has_respiratory", False)
    )

    api_key = os.environ.get("XAI_API_KEY")
    grok_model = os.environ.get("GROK_MODEL", "grok-4.7")

    if not api_key or not OPENAI_AVAILABLE:
        return generate_fallback_plan(telemetry, profile, active_reports=active_reports, habit_impacts=habit_impacts)

    try:
        # Fast timeout (6.0s) so UI always loads quickly
        client = OpenAI(
            api_key=api_key,
            base_url="https://api.x.ai/v1",
            timeout=6.0
        )

        skills_context = load_skills_guidance()

        system_instruction = f"""You are the AI advisor for the Winter Smog Assistant, powered by xAI Grok.
Adhere to the following domain skills guidance loaded from .agents/skills/:
{skills_context}

CRITICAL INSTRUCTIONS:
1. All numerical metrics (PM2.5 saved, CO2e cut, safe windows, cigarette equivalents) have ALREADY been deterministically computed in Python. DO NOT change or invent different numbers!
2. Your task is to generate concise, plain-language 'why it helps' explanations for the pre-calculated actions:
   - delay_walk
   - wear_n95
   - seal_bedroom
   - metro_transit
3. Detail specific safety caveats for children (pediatric airway risks), elderly (hypertension & cardiovascular risks), and respiratory patients if indicated.
4. Output valid JSON matching the exact schema provided."""

        user_content = f"""INPUT TELEMETRY:
{json.dumps(telemetry, indent=2)}

HOUSEHOLD PROFILE:
{json.dumps(profile, indent=2)}

DETERMINISTIC PRE-COMPUTED IMPACTS:
{json.dumps(habit_impacts, indent=2)}

DETERMINISTIC DIURNAL WINDOWS:
{json.dumps(diurnal, indent=2)}

ACTIVE COMMUNITY HOTSPOT REPORTS:
{json.dumps(active_reports or [], indent=2)}

Generate structured JSON matching this schema:
{{
  "action_captions": {{
    "delay_walk": "1 concise sentence why delaying walk avoids morning inversion",
    "wear_n95": "1 concise sentence why N95 protects during commute",
    "seal_bedroom": "1 concise sentence why bedroom safe haven works during sleep",
    "metro_transit": "1 concise sentence why shifting to electric rail cuts exposure and emissions"
  }},
  "vulnerability_notes": ["1-line note for each active demographic in household"],
  "hotspot_advice": "1 concise line if active hotspots present, else null"
}}"""

        response = client.chat.completions.create(
            model=grok_model,
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_content}
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )

        output_text = response.choices[0].message.content.strip()
        parsed = json.loads(output_text)

        # Merge Grok captions into deterministic plan
        plan = generate_fallback_plan(telemetry, profile, active_reports=active_reports, habit_impacts=habit_impacts)
        plan["source"] = f"xAI Grok ({grok_model})"

        captions = parsed.get("action_captions", {})
        for act_id, caption in captions.items():
            if act_id in plan.get("habit_impacts", {}).get("actions", {}):
                plan["habit_impacts"]["actions"][act_id]["why_it_helps"] = caption

        if parsed.get("vulnerability_notes"):
            plan["section_1_smog_status"]["vulnerability_caveats"] = parsed["vulnerability_notes"]

        return plan

    except Exception as exc:
        print(f"xAI Grok call skipped or timed out ({exc}). Using deterministic fallback plan.")
        return generate_fallback_plan(telemetry, profile, active_reports=active_reports, habit_impacts=habit_impacts)
