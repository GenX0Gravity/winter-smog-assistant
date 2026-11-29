---
name: smog-routine-planner
description: >-
  Maps hourly AQI levels, PM2.5/PM10 concentrations in µg/m³, wind speed, and household vulnerability profiles (children, elderly, commuters, respiratory conditions) to safe outdoor windows and low-emission daily schedules. Use when planning daily schedules, deciding when to commute or exercise outdoors, evaluating school recess safety, or tracking diurnal smog inversion cycles.
---
# Smog Routine Planner Skill

This skill guides the agent in constructing dynamic, personalized daily routines that minimize particulate inhalation during winter smog episodes. It leverages diurnal atmospheric boundary layer dynamics, meteorological conditions (wind speed, temperature inversion), and household vulnerability profiles.

## Mandatory Reporting & Measurement Standards
In accordance with `GEMINI.md`:
- **Units**: All PM2.5 and PM10 concentrations must be explicitly stated in **`µg/m³`** (micrograms per cubic meter) alongside localized AQI index values.
- **Source Attribution**: Always demarcate telemetry as **`[LIVE STATION]`** (e.g. ground monitor reading) or **`[MODEL ESTIMATE / FORECAST]`** (e.g. numerical dispersion model).

---

## 1. Atmospheric Inversion & Diurnal Smog Cycle Heuristics

Winter urban smog follows distinct diurnal patterns governed by atmospheric radiation inversions:

| Time Window | Atmospheric Condition | Typical PM2.5 Trend | Guidance |
| :--- | :--- | :--- | :--- |
| **05:00 – 09:30 (Dawn & Early Morning)** | Deep nocturnal inversion layer trap; minimal vertical air mixing; calm winds. | **Peak Hazard** (Often $>250\ \mu\text{g/m}^3$) | **Strictly Avoid Outdoors.** Cancel outdoor jogs, morning walks, and early recess. Seal living spaces. |
| **10:00 – 11:30 (Late Morning Transition)** | Surface solar warming begins; inversion base starts rising. | Declining concentrations. | Transition window. Outdoor errands acceptable only for low-risk individuals with N95 masks. |
| **12:00 – 15:30 (Solar Mixing Window)** | Maximum planetary boundary layer (PBL) height; thermal convection dilutes surface pollutants. | **Daily Diurnal Minimum** | **Optimal Outdoor Window.** Safest time for essential errands, outdoor logistics, and brief indoor ventilation flushes. |
| **16:00 – 18:30 (Dusk & Evening Rush)** | Sun angle drops; nocturnal boundary layer collapses; vehicular emissions trapped. | Rapid spike in PM2.5 and $\text{NO}_2$. | High risk. Commute with car/bus windows closed, recirculation mode on, and N95 masks fitted. |
| **19:00 – 04:00 (Nighttime Inversion)** | Shallow ground-level inversion; cooling air traps domestic heating and freight emissions. | Sustained Elevated Hazard | Keep indoor air purifiers running continuously; keep all windows latched shut. |

---

## 2. Household Vulnerability Matrix

Adjust schedule recommendations based on the most vulnerable household member:

### A. Children & School-Age Youth
- **Physiology**: Minute ventilation per kg is roughly double that of adults; narrow airway branches.
- **Cutoff**: If PM2.5 $> 60\ \mu\text{g/m}^3$, outdoor sports/recess must be substituted with indoor low-intensity activities.
- **Commute**: Wear certified pediatric N95/KN95 masks; avoid open e-rickshaws or walking along arterial roads during peak rush hours.

### B. Elderly & Cardiovascular Vulnerable
- **Physiology**: Increased risk of autonomic dysregulation, elevated blood pressure, and ischemic heart disease.
- **Cutoff**: Shift outdoor walks to indoor corridors or strictly between 12:30 PM and 14:30 PM if ambient PM2.5 $< 100\ \mu\text{g/m}^3$.
- **Advisory**: Check blood pressure daily and stay well hydrated.

### C. Respiratory-Sensitive (Asthma, COPD, Allergies)
- **Physiology**: Extreme bronchial hyper-reactivity; particulate triggers bronchospasms.
- **Cutoff**: Outdoor activity restricted if PM2.5 $> 35\ \mu\text{g/m}^3$. Keep rescue inhaler on person at all times.
- **Target**: Maintain bedroom indoor PM2.5 $< 15\ \mu\text{g/m}^3$.

### D. Daily Commuters & Delivery Workers
- Recommend high-filtration N95/FFP2 respirators with verified nose-bridge seal.
- Route navigation: Prioritize routes along metro corridors or residential secondary lanes over heavy diesel freight arteries.

---

## 3. Workflow for Generating a Daily Routine Plan

When a user requests a schedule or plan:
1. **Fetch & Display Environmental Telemetry**:
   - Report PM2.5 concentration in $\mu\text{g/m}^3$, PM10 in $\mu\text{g/m}^3$, wind speed (km/h), and temperature.
   - Tag explicitly: `[LIVE STATION]` or `[MODEL ESTIMATE / FORECAST]`.
2. **Collect Household Constraints**:
   - Number of members, presence of kids/elderly/respiratory conditions, commute requirements.
3. **Generate Time-Blocked Schedule**:
   - Categorize hours into: `SAFE OUTDOOR WINDOW`, `ESSENTIAL COMMUTE ONLY (N95 MANDATORY)`, or `STRICT INDOOR SHELTER`.
4. **Attach Non-Diagnostic Safety Caveat**:
   - Reference `GEMINI.md` standard medical disclaimer whenever advising sensitive demographics.
