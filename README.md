# 🌬️ Winter Smog Assistant

> **Proactive urban air-quality navigation & atmospheric inversion shield powered by xAI Grok (`grok-4.7`), Open-Meteo telemetry, and deterministic environmental physics.**

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.14-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![xAI Grok](https://img.shields.io/badge/xAI%20Grok-grok--4.7-000000?style=flat&logo=x&logoColor=white)](https://x.ai)
[![Open-Meteo](https://img.shields.io/badge/Telemetry-Open--Meteo-blue?style=flat)](https://open-meteo.com)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat&logo=docker&logoColor=white)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📌 Executive Overview

During seasonal winter episodes across South Asian and northern urban valleys, **radiation thermal inversions** trap toxic particulate matter ($\text{PM}_{2.5}$, $\text{PM}_{10}$, $\text{NO}_2$) beneath a cold, stagnant ground-level boundary layer "lid". Surface concentrations during morning inversion peaks frequently exceed **$250\ \mu\text{g/m}^3$** (more than 16× the WHO daily threshold).

The **Winter Smog Assistant** bridges atmospheric meteorology, empirical sensor telemetry, and preventive health science into an intuitive, motion-driven dashboard. It computes all physical numbers—diurnal ventilation windows, inhaled particulate dose reductions, and carbon savings—**deterministically in Python first**, using **xAI Grok (`grok-4.7`)** to generate concise, plain-language behavioral rationale.

---

## ✨ Key Interactive Features

### 1. 🌡️ Animated 'Smog-Lid' Air Column Component
- **60fps Fluid Particle Physics**: An HTML5 Canvas + CSS atmospheric simulation visualizing the planetary boundary layer (PBL) from ground surface ($0\text{m}$) to troposphere ($1200\text{m}$).
- **Dynamic Physics Engine**: Driven by live wind speed, ambient temperature, and hourly $\text{PM}_{2.5}$ forecasts:
  - **`Lid Trapped` State**: Morning cool air and low wind ($< 5\text{ km/h}$) pin the boundary lid low ($\sim 220\text{m}$), trapping dense particulates in a stagnant surface pool.
  - **`Air Clearing` State**: Afternoon solar warming ($12:00\text{ PM} - 3:30\text{ PM}$) and dispersing winds lift the lid to $\sim 950\text{m}$, creating upward thermal convection currents that dilute ground smog.
- **Minimal Text**: Clean status badge (**`Lid Trapped`** vs. **`Air Clearing`**) and safe window hours.

### 2. ⚡ Deterministic 'Your Impact' Engine (4 One-Tap Toggles)
Instantaneous client and server calculations quantifying avoided exposure without LLM hallucinations:
- **Delay Outdoor Walk to Safe Window**: Shifts walks to the midday solar mixing window. If children, elderly, or asthmatics are in the home, automatically restricts walks to a filtered indoor corridor ($\le 15\ \mu\text{g/m}^3$).
- **Wear N95 Mask on Commute**: Deterministic filtration efficiency ($95\%$) cutting alveolar particulate penetration.
- **Seal & Filter Bedroom Safe Haven**: Continuous 8-hour sleep protection maintaining bedroom $\text{PM}_{2.5} \le 12\ \mu\text{g/m}^3$.
- **Swap Solo Vehicle to Electric Metro**: Bypasses roadside diesel smoke and eliminates tailpipe $\text{CO}_2\text{e}$ emissions.
- **Instant Metrics**: Real-time animated counters showing **$\mu\text{g}$ of $\text{PM}_{2.5}$ saved**, **cigarette-equivalents avoided** ($22\ \mu\text{g}\ \text{PM}_{2.5} \approx 1\text{ cigarette}$), and **$\text{kg}$ of $\text{CO}_2\text{e}$ saved**.

### 3. 📢 Multilingual Privacy-Safe 'Share Neighborhood Bulletin'
- **English / Bengali (বাংলা) / Hindi (हिंदी)** instant language segmented switcher on the main screen.
- Generates and copies a WhatsApp-ready community alert containing today's $\text{PM}_{2.5}$ in $\mu\text{g/m}^3$, the safe midday window, and one clean-air community tip.
- **Zero Privacy Leak**: Strictly excludes all private family profile data.

### 4. 🔥 Hyperlocal Community Hotspot Reporting & Override
- Crowdsources local open waste fires, dry leaf bonfires, and construction dust plumes with a 4-hour auto-expiration window.
- When an active hotspot is reported nearby, the system **automatically overrides ventilation advice to a strict critical seal**.

### 5. 🤖 Scikit-Learn Tabular Inversion Predictor
- Machine learning pipeline evaluating surface temperature gradients, wind speed, relative humidity, and baseline $\text{PM}_{2.5}$ to forecast 6-hour inversion risk (**Low**, **Moderate**, **High**).

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph Telemetry ["Atmospheric Telemetry Layer"]
        OM_AQ["Open-Meteo Air Quality API\n(CAMS European Model)"]
        OM_WX["Open-Meteo Weather API\n(ECMWF Global Dispersion)"]
        DB["SQLite Hotspot DB\n(4-hr Expiring Reports)"]
    end

    subgraph Backend ["FastAPI Production Server (Python)"]
        Agent1["Stage 1: TelemetryHotspotAgent\n(Real-Time Assimilation)"]
        ML["ML Inversion Predictor\n(RandomForest / Ridge Gradient)"]
        Engine["Deterministic Impact Engine\n(Mathematical Dose & CO2e Formulas)"]
        Agent2["Stage 2: FamilyActionPlannerAgent\nxAI Grok (grok-4.7) Advisor"]
        Agent3["Stage 3: SafetyImpactCriticAgent\n(Unit Audit & Caveat Enforcement)"]
    end

    subgraph Frontend ["Motion-Driven Dashboard (SPA)"]
        Lid["Smog-Lid Air Column\n(HTML5 Canvas + CSS Updrafts)"]
        Impact["Interactive Impact Toggles\n(Instant Metric Animation)"]
        Share["Neighborhood Bulletin\n(EN / বাংলা / हिंदी WhatsApp Alert)"]
        City["City Quick-Switcher\n(Kolkata, Delhi, Mumbai, Bengaluru, Lahore)"]
    end

    OM_AQ --> Agent1
    OM_WX --> Agent1
    DB --> Agent1
    Agent1 --> ML
    Agent1 --> Engine
    Engine --> Agent2
    Agent2 --> Agent3
    Agent3 --> Frontend
```

---

## 🚀 Local Quickstart

### Prerequisites
- Python 3.10+ (tested through Python 3.14)
- Git

### 1. Clone & Set Up Environment
```bash
git clone https://github.com/GenX0Gravity/winter-smog-assistant.git
cd winter-smog-assistant

# Create and activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy the example environment template:
```bash
cp .env.example .env
```

Edit `.env` (optional, the application automatically uses deterministic fallback if no API key is provided):
```ini
XAI_API_KEY=xai-your-api-key-here
GROK_MODEL=grok-4.7
PORT=8000
HOST=0.0.0.0
```

### 3. Run the Development Server
```bash
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```
Open **[http://localhost:8000](http://localhost:8000)** in your browser.

---

## 🐳 Docker & Cloud Deployment

### Run with Docker Locally
```bash
# Build production container
docker build -t winter-smog-assistant .

# Run container (binds to port 8000)
docker run -p 8000:8000 -e PORT=8000 -e XAI_API_KEY="your-key-here" winter-smog-assistant
```

### Deploy to Google Cloud Run
```bash
# Authenticate and set project
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# Build and deploy directly from source
gcloud run deploy winter-smog-assistant \
  --source . \
  --region asia-south1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars "GROK_MODEL=grok-4.7" \
  --set-secrets "XAI_API_KEY=xai-api-key:latest"
```

---

## ⏱️ 60-Second Demo Walkthrough

1. **Observe the Atmospheric Smog-Lid**: Notice how the cool morning air and calm wind trap particulates under a low $\sim 220\text{m}$ ceiling (`Lid Trapped`).
2. **Switch Cities**: Tap **Delhi** or **Kolkata** to see hazardous inversion spikes, or tap **Bengaluru** / **Mumbai** to observe coastal dispersion.
3. **Toggle Habits in 'Your Impact'**:
   - Turn on/off *'Delay outdoor walk to safe window'*, *'Wear N95 mask on commute'*, or *'Seal & filter bedroom'*.
   - Watch the animated count-up numbers immediately update avoided $\text{PM}_{2.5}$ ($\mu\text{g}$), avoided cigarettes, and avoided $\text{CO}_2\text{e}$ ($\text{kg}$).
4. **Copy Community Bulletin**:
   - Tap **বাংলা (Bengali)** or **हिंदी (Hindi)** on the main screen bulletin component.
   - Click **Share Bulletin** to copy a privacy-safe, WhatsApp-ready neighborhood alert with zero personal data leakage.
5. **Report a Hyperlocal Hotspot**:
   - Click **Report Hotspot** in the header. Submit an open leaf burning event.
   - Notice the top warning banner appear and the ventilation guidance automatically switch to **Strict Critical Seal**.

---

## 📡 API Reference

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/health` | `GET` | Health check & readiness verification (returns status, LLM mode, database state). |
| `/api/generate-plan` | `POST` | Executes the 3-stage sequential agent pipeline generating a customized smog navigation plan. |
| `/api/compute-impact` | `POST` | Deterministically recalculates dose reductions and carbon cuts for arbitrary habit toggles. |
| `/api/telemetry` | `GET` | Fetches real-time Open-Meteo telemetry & hourly series for any coordinate or city. |
| `/api/reports` | `GET` / `POST` | Retrieves or records community pollution incidents (4-hour expiration window). |
| `/api/ml/predict-inversion` | `GET` | Predicts atmospheric inversion risk using the trained scikit-learn model. |

---

## 🧪 Running Automated Tests

Run the full end-to-end test suite:
```bash
python -m unittest discover src/tests
```

All 5 core scenario test suites verify:
- Scenario 1: Severe Morning Inversion ($\text{PM}_{2.5} > 250\ \mu\text{g/m}^3$) & pediatric caveats.
- Scenario 2: Moderate Afternoon Window with brief monitored cross-ventilation flush.
- Scenario 3: Budget-Conscious DIY Corsi-Rosenthal box sizing & clean cooking/heating swaps.
- Scenario 4: Hyperlocal Hotspot Reporting & automatic ventilation override.
- Scenario 5: Tabular ML Inversion Predictor & ADK tool registration.

---

## 🛡️ Medical Disclaimer & Telemetry Attribution

- **Atmospheric Data**: Real-time numerical weather prediction & atmospheric model assimilations provided by Open-Meteo European CAMS & ECMWF (`[MODEL ESTIMATE / FORECAST]`).
- **Medical Non-Diagnostic Disclaimer**:
  > *The Winter Smog Assistant provides protective lifestyle, environmental, and behavioral guidance based on air quality science. It does not provide medical diagnoses or prescriptions. For sudden breathing difficulties, chest tightness, or respiratory distress, contact emergency services or a healthcare professional immediately.*

---

## 📄 License
MIT License. Open-source for community health, urban resilience, and clean-air advocacy.
