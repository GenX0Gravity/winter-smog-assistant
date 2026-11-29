---
name: impact-quantifier
description: >-
  Calculates and explains the direct impact of each recommended choice (estimated PM2.5 exposure reduction, emissions avoided, and household cost savings) using transparent formulas and clearly labeled assumptions. Use when evaluating the quantitative effectiveness of N95 masks, air purifiers, DIY Corsi-Rosenthal boxes, transit swaps, and calculating inhaled pollutant dose.
---
# Impact Quantifier Skill

This skill equips the agent with mathematically grounded, transparent formulas to calculate the direct benefits of environmental interventions: personal particulate exposure reduction, inhaled lung dose, carbon and tailpipe emissions avoided, and household cost-benefit economics.

## Core Directives from GEMINI.md
- **Units**: Inhaled dose and particulate exposure must be computed and displayed in **`µg`** or **`µg/m³`**.
- **Transparent Assumptions**: Always display the baseline values, assumed parameters (e.g., ventilation rate, hours of exposure, filter efficiencies), and standard conversion coefficients.

---

## 1. Inhaled Particulate Dose Model

To calculate the physical mass of PM2.5 entering a user's respiratory system across different activity settings:

### Mathematical Formula
$$\text{Dose}_{\text{PM2.5}} (\mu\text{g}) = \sum_{i} \left[ C_i \times V_E \times t_i \times (1 - \eta_{\text{mask}}) \right]$$

Where:
- $C_i$: Particulate concentration in micro-environment $i$ in **$\mu\text{g/m}^3$**.
- $V_E$: Minute ventilation rate (breathing volume in $\text{m}^3/\text{hr}$).
- $t_i$: Duration of exposure in micro-environment $i$ (hours).
- $\eta_{\text{mask}}$: Effective filtration efficiency of respiratory protection ($0.0 \le \eta \le 1.0$).

### Standard Reference Ventilation Rates ($V_E$)

| Activity Level | Adult Male ($\text{m}^3/\text{hr}$) | Adult Female ($\text{m}^3/\text{hr}$) | Child 6–11 yrs ($\text{m}^3/\text{hr}$) |
| :--- | :--- | :--- | :--- |
| **Resting / Sleeping** | $0.45$ | $0.38$ | $0.32$ |
| **Sedentary / Office / Desk Work** | $0.60$ | $0.50$ | $0.45$ |
| **Light Exercise (Walking 4 km/h)** | $1.20$ | $1.00$ | $0.85$ |
| **Strenuous Exercise (Running / Cycling)** | $2.50\text{--}3.20$ | $2.10\text{--}2.70$ | $1.60\text{--}2.20$ |

### Mask Filtration Efficiencies ($\eta_{\text{mask}}$)
- **No Mask**: $\eta = 0.0$ ($0\%$ reduction)
- **Cloth Bandana / Scarf**: $\eta = 0.10$ ($10\%$ reduction against sub-micron PM2.5)
- **Surgical Mask**: $\eta = 0.35$ ($35\%$ reduction due to perimeter gap leaks)
- **Well-fitted N95 / FFP2 / KN95**: $\eta = 0.95$ ($95\%$ reduction)

### Example Calculation
*Scenario*: An adult commuter walks for 1 hour ($V_E = 1.0\ \text{m}^3/\text{hr}$) in outdoor smog with ambient PM2.5 of $300\ \mu\text{g/m}^3$.
- **Without Mask**: $300\ \mu\text{g/m}^3 \times 1.0\ \text{m}^3/\text{hr} \times 1.0\ \text{hr} \times (1 - 0) = \mathbf{300\ \mu\text{g}}$ inhaled.
- **With N95 Mask**: $300 \times 1.0 \times 1.0 \times (1 - 0.95) = \mathbf{15\ \mu\text{g}}$ inhaled.
- **Direct Benefit**: **$285\ \mu\text{g}$ of PM2.5 blocked** from entering the alveolar tissue ($95\%$ reduction).

---

## 2. Emission Avoidance Models

Quantify community-level emission cuts when substituting transport habits:

### Transit Substitution Model (Per 10 km Commute)
- **Baseline (Solo Petrol/Diesel Car)**:
  - $\text{CO}_2$: $\approx 1.8\text{--}2.2\ \text{kg}$
  - Tailpipe PM2.5: $\approx 0.4\text{--}0.6\ \text{g}$
- **Alternative (Metro Rail / Electric Transit)**:
  - $\text{CO}_2$: $\approx 0.2\text{--}0.4\ \text{kg}$ (grid electricity basis)
  - Tailpipe PM2.5: $\approx 0\ \text{g}$ (zero direct urban street emissions)
- **Formula**:
  $$\Delta \text{Emissions} = (\text{EF}_{\text{baseline}} - \text{EF}_{\text{alternative}}) \times \text{Distance (km)}$$

---

## 3. Household Cost-Benefit & Purifier Sizing Economics

Demonstrate the economic viability of DIY interventions vs commercial solutions:

| Parameter | Commercial HEPA Purifier (H13) | DIY Corsi-Rosenthal Box (MERV 13) |
| :--- | :--- | :--- |
| **Initial Upfront Cost** | $\$120\text{--}\$250$ (₹10,000 – ₹20,000) | $\$35\text{--}\$50$ (₹3,000 – ₹4,000) |
| **Clean Air Delivery Rate (CADR)** | $200\text{--}300\ \text{CFM}$ | $450\text{--}550\ \text{CFM}$ |
| **Cost per CFM of Clean Air** | $\approx \$0.70/\text{CFM}$ | $\approx \$0.09/\text{CFM}$ (Over 7x more cost-effective) |
| **Filter Replacement Cycle** | $1 \times \text{proprietary filter every 6--12 mos} (\$35\text{--}\$60)$ | $4 \times \text{standard furnace filters every 6 mos} (\$20\text{--}\$30)$ |

### Output Template for Users
When answering user queries with impact data, format the explanation as follows:
1. **Intervention**: Name of action (e.g. N95 Mask during commute, DIY C-R Box in Living Room).
2. **Parameters Used**: Ambient concentration ($C$), breathing rate ($V_E$), time ($t$).
3. **Quantified Reduction**: Numerical reduction in PM2.5 inhaled ($\mu\text{g}$ or percentage).
4. **Economic & Environmental Bonus**: Monetary savings or avoided carbon emissions.
