"""
Deterministic Environmental Impact & Inhaled Dose Calculation Engine
Computes PM2.5 inhaled dose (µg), cigarette-equivalents avoided, safe outdoor windows,
and CO2e emissions avoided using strict mathematical formulas from the impact-quantifier skill.
Zero LLM hallucinations: used across FastAPI REST endpoints and client-side reactivity.
"""

from typing import Dict, Any, List, Optional


def compute_diurnal_windows(pm25: float, wind_speed: float) -> Dict[str, str]:
    """
    Computes diurnal safe outdoor mixing windows vs. thermal inversion hazard hours
    based on atmospheric boundary layer dynamics.
    """
    if pm25 > 250:
        safe_window = "12:00 PM – 03:30 PM (Midday Solar Peak Mixing Window)"
        hazard_window = "05:00 AM – 11:30 AM & 04:30 PM – 10:00 PM (Severe Inversion Trap)"
        lid_status = "Lid Trapped (Severe Surface Inversion)"
    elif pm25 > 120:
        safe_window = "12:00 PM – 03:30 PM (Midday Solar Mixing)"
        hazard_window = "05:00 AM – 09:30 AM & 05:30 PM – 09:00 PM (Nocturnal Inversion Trap)"
        lid_status = "Lid Trapped (Cool Morning Boundary)"
    elif pm25 > 60:
        safe_window = "11:30 AM – 04:00 PM (Active Thermal Convection)"
        hazard_window = "05:30 AM – 08:30 AM & 06:00 PM – 08:30 PM (Morning Inversion)"
        lid_status = "Air Clearing (Moderate Solar Mixing)"
    else:
        safe_window = "10:30 AM – 05:00 PM (Extended Clean Dispersion)"
        hazard_window = "06:00 AM – 08:00 AM (Minor Early Morning Cool)"
        lid_status = "Air Clearing (High Boundary Mixing)"

    return {
        "safe_outdoor_windows": safe_window,
        "hazard_windows": hazard_window,
        "lid_status": lid_status
    }


def compute_habit_impacts(
    pm25: float,
    commute_mode: str = "Motorcycle / Open 2-Wheeler",
    commute_dist_km: float = 12.0,
    has_children: bool = False,
    has_elderly: bool = False,
    has_respiratory: bool = False,
    toggles: Optional[Dict[str, bool]] = None
) -> Dict[str, Any]:
    """
    Deterministically computes personal particulate dose reduction (µg),
    cigarette-equivalents avoided, and carbon emissions avoided for 4 core one-tap habits.

    Mathematical Basis:
    Dose = C * V_E * t * (1 - eta_mask)
    Cigarettes = Dose / 22 µg (Berkeley Earth standard active alveolar mass equivalence)
    """
    if toggles is None:
        toggles = {
            "delay_walk": True,
            "wear_n95": True,
            "seal_bedroom": True,
            "metro_transit": True
        }

    # 1. Delay Outdoor Walk to Safe Window
    # Baseline morning inversion concentration is ~1.4x mean PM2.5; midday is ~0.45x
    c_morning = pm25 * 1.4
    c_midday = pm25 * 0.45
    v_e_walk = 1.0  # m3/hr for light walking
    t_walk = 1.0    # 1 hour walk

    # Vulnerability safety constraint: children, elderly (hypertension), and respiratory sensitive
    # must NOT walk outdoors if PM2.5 > 60; walk is shifted indoors to protect airways and vascular health
    is_vulnerable = has_children or has_elderly or has_respiratory
    if is_vulnerable and pm25 > 60:
        # Shift to indoor corridor walk with indoor PM2.5 (~15 µg/m³)
        delta_dose_walk = max(0.0, round((c_morning - 15.0) * v_e_walk * t_walk, 1))
        walk_vulnerability_note = "Restricted outdoor walk for vulnerable members; shifted to filtered indoor corridor."
    else:
        delta_dose_walk = max(0.0, round((c_morning - c_midday) * v_e_walk * t_walk, 1))
        walk_vulnerability_note = "Walk scheduled strictly during 12:00 PM – 3:30 PM solar mixing window."

    # 2. Wear N95 Mask on Commute
    # Commute duration: ~1 hr at 1.0 m3/hr. N95 efficiency: 95%
    t_commute = 1.0
    delta_dose_n95 = round(pm25 * v_e_walk * t_commute * 0.95, 1)

    # 3. Seal & Filter Bedroom Safe Haven
    # Sleeping 8 hours at 0.45 m3/hr = 3.6 m3 air breathed.
    # Unfiltered indoor air ~ 70% of outdoor PM2.5; HEPA/C-R box brings room to <= 12 µg/m³
    v_e_sleep = 0.45
    t_sleep = 8.0
    air_slept_m3 = v_e_sleep * t_sleep
    c_unfiltered_indoor = pm25 * 0.70
    c_filtered_indoor = min(12.0, pm25 * 0.15)
    delta_dose_bedroom = max(0.0, round((c_unfiltered_indoor - c_filtered_indoor) * air_slept_m3, 1))

    # 4. Swap Solo Vehicle Commute to Electric Metro
    # Avoids roadside tailpipe plume (reduces inhaled commute PM2.5 by ~25 µg)
    # Plus eliminates tailpipe CO2e emissions
    mode_lower = commute_mode.lower()
    if "car" in mode_lower:
        ef_baseline = 0.18  # kg CO2e / km
    elif "motorcycle" in mode_lower or "scooter" in mode_lower:
        ef_baseline = 0.07  # kg CO2e / km
    else:
        ef_baseline = 0.04  # shared bus / mixed

    ef_metro = 0.012  # kg CO2e / km electric rail
    co2e_avoided_kg = round(commute_dist_km * max(0.0, ef_baseline - ef_metro), 2)
    delta_dose_transit = min(40.0, round(pm25 * 0.25, 1))

    # Catalog of Actions with deterministic metrics
    actions = {
        "delay_walk": {
            "id": "delay_walk",
            "title": "Delay walk to safe window",
            "active": toggles.get("delay_walk", True),
            "pm25_saved_ug": delta_dose_walk,
            "co2e_saved_kg": 0.0,
            "category": "Routine Timing",
            "vulnerability_note": walk_vulnerability_note
        },
        "wear_n95": {
            "id": "wear_n95",
            "title": "Wear N95 mask on commute",
            "active": toggles.get("wear_n95", True),
            "pm25_saved_ug": delta_dose_n95,
            "co2e_saved_kg": 0.0,
            "category": "Personal Protection",
            "vulnerability_note": "Ensure pediatric-sized seal for children; avoid valves in crowded public settings."
        },
        "seal_bedroom": {
            "id": "seal_bedroom",
            "title": "Seal & filter bedroom safe haven",
            "active": toggles.get("seal_bedroom", True),
            "pm25_saved_ug": delta_dose_bedroom,
            "co2e_saved_kg": 0.0,
            "category": "Indoor Haven",
            "vulnerability_note": "Maintains bedroom PM2.5 < 15 µg/m³; crucial for asthmatics and infants."
        },
        "metro_transit": {
            "id": "metro_transit",
            "title": "Swap solo vehicle to electric metro",
            "active": toggles.get("metro_transit", True),
            "pm25_saved_ug": delta_dose_transit,
            "co2e_saved_kg": co2e_avoided_kg,
            "category": "Clean Mobility",
            "vulnerability_note": "Bypasses roadside diesel smoke and cuts tailpipe greenhouse emissions."
        }
    }

    # Sum only active toggles
    total_pm25_saved = sum(act["pm25_saved_ug"] for act in actions.values() if act["active"])
    total_co2e_saved = sum(act["co2e_saved_kg"] for act in actions.values() if act["active"])

    # Baseline daily intake estimation without mitigations:
    # 14 hrs indoor unfiltered (0.7 * pm25 * 0.5 m3/hr * 14h) + 1h outdoor walk + 1h commute + 8h sleep
    baseline_inhaled_dose = round(
        (0.7 * pm25 * 0.5 * 14) + (c_morning * 1.0 * 1.0) + (pm25 * 1.0 * 1.0) + (c_unfiltered_indoor * 0.45 * 8),
        1
    )
    baseline_inhaled_dose = max(baseline_inhaled_dose, total_pm25_saved + 15.0)

    reduction_percent = round(min(95.0, (total_pm25_saved / baseline_inhaled_dose) * 100), 1)
    cigarettes_avoided = round(total_pm25_saved / 22.0, 1)

    return {
        "baseline_inhaled_dose_ug": baseline_inhaled_dose,
        "total_pm25_saved_ug": round(total_pm25_saved, 1),
        "reduction_percent": reduction_percent,
        "cigarettes_avoided": cigarettes_avoided,
        "total_co2e_saved_kg": round(total_co2e_saved, 2),
        "actions": actions,
        "active_toggle_count": sum(1 for act in actions.values() if act["active"])
    }
