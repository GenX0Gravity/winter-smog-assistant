---
name: indoor-air-quality
description: >-
  Gives room-by-room indoor air quality mitigation steps, HEPA/MERV filter guidance, DIY box-fan air cleaner sizing, and clear rules on when to seal windows versus cross-ventilate. Use when dealing with indoor smog infiltration, selecting or building air purifiers, sizing DIY Corsi-Rosenthal boxes, sealing drafts, or deciding whether to open windows.
---
# Indoor Air Quality (IAQ) Mitigation Skill

This skill guides the agent in providing actionable, room-by-room interventions, filter selection advice, DIY Corsi-Rosenthal (C-R) box construction specifications, and aerodynamic ventilation guidance to maintain clean indoor air ($<15\ \mu\text{g/m}^3$) during winter smog crises.

## Core Directives from GEMINI.md
- **Units**: Quantify all indoor particulate concentrations in **`µg/m³`**.
- **Evidence-Based Filtration**: Prioritize True HEPA (H13/H14) and MERV 13+ mechanical filtration. Explicitly warn against ozone-generating ionic air cleaners.

---

## 1. Room-by-Room Mitigation Playbook

| Room | Primary Risks | Mandatory Actions |
| :--- | :--- | :--- |
| **Bedroom (Primary Safe Haven)** | Nighttime particulate exposure (7–9 hrs of uninterrupted breathing); window draft leaks. | - Place air purifier closest to breathing zone (bedside).<br>- Seal frame gaps with adhesive foam weatherstripping tape.<br>- Keep door shut while operating purifier overnight to minimize room volume. |
| **Kitchen** | High indoor PM2.5 spikes from frying, cooking oils, and gas combustion ($>300\ \mu\text{g/m}^3$). | - Always run ducted exhaust hoods at maximum speed before igniting burners.<br>- Keep kitchen door closed to prevent aerosol dispersion into living rooms.<br>- Avoid high-heat stir-frying, deep frying, or charred grilling during severe smog days. |
| **Living / Common Room** | High foot traffic infiltration; main exterior entrance opening. | - Create a double-door buffer or hang heavy thermal draft-blocking curtains near entrances.<br>- Utilize high-CADR purifier or multi-fan DIY box cleaner.<br>- Prohibit indoor incense sticks (*agarbatti*), dhoop, scented candles, and smoking. |
| **Children's Nursery / Study** | Ground-level particulate resuspension from carpets and rugs. | - Wet-mop hard floors with damp microfiber cloths (avoid dry sweeping/vacuuming without HEPA exhaust).<br>- Keep indoor PM2.5 strictly under $15\ \mu\text{g/m}^3$. |

---

## 2. Air Purifier Selection & DIY Corsi-Rosenthal (C-R) Box Sizing

### Sizing Heuristic (Air Changes per Hour - ACH)
To combat severe outdoor infiltration during winter smog, target **5 to 6 ACH** (Air Changes per Hour) in clean-haven rooms:

$$\text{Required CADR } (\text{CFM}) = \frac{\text{Room Volume } (\text{ft}^3) \times \text{Target ACH}}{60}$$

*Metric equivalent:*
$$\text{Required CADR } (\text{m}^3/\text{hr}) = \text{Room Volume } (\text{m}^3) \times \text{Target ACH}$$

### Filter Technology Comparison

| Filter Class | Efficiency Rating | Suitability | Notes |
| :--- | :--- | :--- | :--- |
| **True HEPA (H13/H14)** | $\ge 99.97\%$ at $0.3\ \mu\text{m}$ | **Gold Standard** | Best for sealed bedrooms and sensitive individuals. Replace pre-filter every 2 months, HEPA every 6–12 months. |
| **MERV 13 to 16** | $\ge 85\%$ at $0.3\text{--}1.0\ \mu\text{m}$, $>90\%$ at $1.0\text{--}3.0\ \mu\text{m}$ | **High / DIY Standard** | Ideal for DIY Corsi-Rosenthal boxes. Excellent airflow-to-resistance ratio. |
| **Ionic / Ozone Purifiers** | Variable / Ineffective | **AVOID / HARMFUL** | Generates ozone ($O_3$), a severe pulmonary irritant that exacerbates asthma and lung inflammation. |

### DIY Corsi-Rosenthal (C-R) Box Assembly Guide
For budget-constrained households, a DIY Corsi-Rosenthal box provides up to 500 CFM CADR at a fraction of commercial costs:
1. **Materials**: One 20-inch box fan, 4 or 5 MERV 13 furnace filters (20"x20"x2"), duct tape, and cardboard shroud.
2. **Configuration**: Tape filters into a 4-sided cube (arrows pointing inward). Seal the bottom with cardboard.
3. **Cardboard Shroud**: Cut a circular hole (approx. 14"–15" diameter) in a cardboard sheet and tape it to the front face of the fan to prevent aerodynamic backflow and boost clean air delivery rate by 15–20%.

---

## 3. Decision Matrix: When to Seal vs. When to Cross-Ventilate

Never ventilate blindly. Indoor $\text{CO}_2$ accumulation ($>1200\text{ ppm}$) causes fatigue, but outdoor smog contains toxic sub-micron particulates and carcinogens.

```mermaid
flowchart TD
    Start["Check Current Time & Ambient PM2.5"] --> TimeCheck{"Is it 12:00 PM – 15:30 PM?"}
    TimeCheck -- No --> Seal["SEAL ALL WINDOWS & RUN PURIFIERS<br>(Inversion trap active outdoors)"]
    TimeCheck -- Yes --> PMCheck{"Is Outdoor PM2.5 < 150 µg/m³?"}
    PMCheck -- Yes --> QuickFlush["FLUSH VENTILATION:<br>Open opposite windows for 15-20 min<br>Then re-seal & blast purifiers on high"]
    PMCheck -- No --> PurifierCheck{"Do you have HEPA / C-R running?"}
    PurifierCheck -- Yes --> CrackVent["CRACK OPEN WINDOW 1-2 INCHES<br>directly behind air purifier intake for 10 min"]
    PurifierCheck -- No --> StaySealed["KEEP SEALED:<br>Particulate risk far outweighs temporary CO2 buildup"]
```
