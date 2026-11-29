"""
End-to-End Scenario Test Suite for Winter Smog Assistant
Verifies the four critical user scenarios:
1. Severe Morning Inversion (PM2.5 > 250 µg/m³) with kids & elderly hypertension.
2. Moderate Afternoon Window (PM2.5 ~ 65 µg/m³) with active cross-ventilation.
3. Budget-Conscious Household (DIY Corsi-Rosenthal box, low-smoke cooking/heating swaps).
4. Community Hyperlocal Hotspot Reporting (SQLite storage, 4h expiry, ventilation override).
"""

import unittest
from datetime import datetime, timedelta, timezone
from starlette.testclient import TestClient
from src.main import app
from src.services.gemini_advisor import generate_smog_plan
from src.db import create_report, get_active_reports, get_connection


class TestWinterSmogAssistantScenarios(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    def test_scenario_1_severe_morning_inversion(self):
        """
        Scenario 1: Severe Morning Inversion (PM2.5 > 250 µg/m³).
        Family in Kolkata with school child and elderly parent with mild hypertension.
        """
        severe_telemetry = {
            "location": {"query_name": "Kolkata, West Bengal (India)", "latitude": 22.56, "longitude": 88.36},
            "telemetry_metadata": {
                "source_type": "[MODEL ESTIMATE / FORECAST]",
                "standard_units": {"pm2_5": "µg/m³", "pm10": "µg/m³"}
            },
            "current_air_quality": {
                "us_aqi": 330,
                "category": "Hazardous (301+)",
                "pm2_5": 280.0,
                "pm10": 340.0,
                "nitrogen_dioxide": 65.0,
                "carbon_monoxide": 2100.0
            },
            "current_weather": {
                "temperature": 18.5,
                "relative_humidity": 82,
                "wind_speed": 2.1
            }
        }
        profile = {
            "city": "Kolkata",
            "has_children": True,
            "has_elderly": True,
            "has_respiratory": True,
            "has_purifier": True,
            "cooking_fuel": "LPG / Natural Gas",
            "heating_fuel": "Electric / None",
            "commute_mode": "Motorcycle / Open 2-Wheeler",
            "commute_distance_km": 10.0
        }

        plan = generate_smog_plan(severe_telemetry, profile)

        # 1. Verify units are strictly in µg/m³
        self.assertIn("µg/m³", plan["section_1_smog_status"]["pm2_5_concentration"])
        self.assertIn("280", plan["section_1_smog_status"]["pm2_5_concentration"])

        # 2. Verify morning outdoor walks are strictly blocked
        morning_schedule = plan["section_2_daily_routine_and_swaps"]["schedule"][0]["action"]
        self.assertTrue(
            "cancel" in morning_schedule.lower() or "avoid" in morning_schedule.lower(),
            f"Expected morning walks to be blocked, got: {morning_schedule}"
        )

        # 3. Verify solar mixing window (12:00 PM – 3:30 PM) is highlighted
        safe_windows = plan["section_1_smog_status"]["safe_outdoor_windows"]
        self.assertIn("12:00", safe_windows)
        self.assertIn("3:30", safe_windows)

        # 4. Verify pediatric and senior hypertension caveats
        vulnerability_caveats = " ".join(plan["section_1_smog_status"].get("vulnerability_caveats", []))
        self.assertTrue(
            "pediatric" in vulnerability_caveats.lower() or "children" in vulnerability_caveats.lower(),
            "Expected pediatric warning for children under 12."
        )
        self.assertTrue(
            "hypertension" in vulnerability_caveats.lower() or "blood pressure" in vulnerability_caveats.lower(),
            "Expected hypertension/blood pressure alert for elderly."
        )

        # 5. Verify quantified inhaled dose reduction in µg
        dose_card = plan["section_4_direct_impact_cards"]["cards"][0]
        self.assertIn("µg PM2.5 saved", dose_card["value"])
        self.assertIn("266", dose_card["value"])
        print("\n[PASSED] Scenario 1: Severe Morning Inversion assertions verified successfully.")

    def test_scenario_2_moderate_afternoon_cross_ventilation(self):
        """
        Scenario 2: Moderate Afternoon Window (PM2.5 ~ 65 µg/m³, moderate wind).
        Must recommend brief, monitored cross-ventilation rather than keeping windows sealed all day.
        """
        moderate_telemetry = {
            "location": {"query_name": "Kolkata, West Bengal (India)", "latitude": 22.56, "longitude": 88.36},
            "telemetry_metadata": {"source_type": "[MODEL ESTIMATE / FORECAST]"},
            "current_air_quality": {
                "us_aqi": 115,
                "category": "Unhealthy for Sensitive Groups",
                "pm2_5": 65.0,
                "pm10": 78.0,
                "nitrogen_dioxide": 28.0,
                "carbon_monoxide": 850.0
            },
            "current_weather": {
                "temperature": 26.0,
                "relative_humidity": 55,
                "wind_speed": 7.2  # Moderate dispersing wind
            }
        }
        profile = {
            "city": "Kolkata",
            "has_children": False,
            "has_elderly": False,
            "has_respiratory": False,
            "has_purifier": True,
            "cooking_fuel": "LPG / Natural Gas",
            "heating_fuel": "Electric / None",
            "commute_mode": "Metro / Electric Train",
            "commute_distance_km": 15.0
        }

        plan = generate_smog_plan(moderate_telemetry, profile)

        # Verify indoor air quality plan recommends monitored cross-ventilation
        seal_rule = plan["section_3_indoor_air_quality"]["seal_vs_ventilate_rule"]
        self.assertTrue(
            "cross-ventilation" in seal_rule.lower() or "ventilate" in seal_rule.lower(),
            f"Expected cross-ventilation guidance, got: {seal_rule}"
        )
        self.assertTrue(
            "15–20 minutes" in seal_rule or "15-20" in seal_rule or "15 minutes" in seal_rule,
            f"Expected 15-20 min window specified, got: {seal_rule}"
        )
        self.assertFalse(
            "keep sealed all day" in seal_rule.lower(),
            "Windows must NOT be kept sealed all day during moderate solar mixing window."
        )
        print("\n[PASSED] Scenario 2: Moderate Afternoon Cross-Ventilation assertions verified successfully.")

    def test_scenario_3_budget_conscious_household(self):
        """
        Scenario 3: Budget-Conscious Household.
        No air purifier, seeking low-smoke cooking, clean heating swaps, and DIY C-R box guidance.
        """
        budget_telemetry = {
            "location": {"query_name": "Kolkata, West Bengal (India)", "latitude": 22.56, "longitude": 88.36},
            "telemetry_metadata": {"source_type": "[MODEL ESTIMATE / FORECAST]"},
            "current_air_quality": {
                "us_aqi": 165,
                "category": "Unhealthy",
                "pm2_5": 85.0,
                "pm10": 110.0,
                "nitrogen_dioxide": 42.0,
                "carbon_monoxide": 1350.0
            },
            "current_weather": {
                "temperature": 21.0,
                "relative_humidity": 68,
                "wind_speed": 4.5
            }
        }
        profile = {
            "city": "Kolkata",
            "has_children": True,
            "has_elderly": True,
            "has_respiratory": False,
            "has_purifier": False,
            "cooking_fuel": "Biomass / Chulha",
            "heating_fuel": "Wood / Coal Fireplace",
            "commute_mode": "Motorcycle / Open 2-Wheeler",
            "commute_distance_km": 12.0
        }

        plan = generate_smog_plan(budget_telemetry, profile)

        # 1. Verify DIY Corsi-Rosenthal box guidance and cost trade-off
        diy_guidance = plan["section_3_indoor_air_quality"]["filter_and_diy_guidance"]["diy_cr_box"]
        self.assertIn("Corsi-Rosenthal", diy_guidance)
        self.assertIn("MERV 13", diy_guidance)
        self.assertIn("box fan", diy_guidance.lower())

        # 2. Verify Cost Trade-off card demonstrates ~70% cost savings
        cost_card = plan["section_4_direct_impact_cards"]["cards"][2]
        self.assertTrue(
            "70%" in cost_card["value"] or "savings" in cost_card["value"].lower(),
            f"Expected concrete cost savings in card, got: {cost_card['value']}"
        )
        self.assertIn("3,500", cost_card["subtext"])

        # 3. Verify clean cooking and heating swaps
        swaps = plan["section_2_daily_routine_and_swaps"]["sustainable_swaps"]
        cooking_swap = next(s for s in swaps if "cook" in s["category"].lower())
        heating_swap = next(s for s in swaps if "heat" in s["category"].lower())

        self.assertTrue(
            "induction" in cooking_swap["recommended_swap"].lower() or "lpg" in cooking_swap["recommended_swap"].lower(),
            f"Expected clean cooking swap, got: {cooking_swap}"
        )
        self.assertTrue(
            "radiant" in heating_swap["recommended_swap"].lower() or "fleece" in heating_swap["recommended_swap"].lower(),
            f"Expected clean heating swap, got: {heating_swap}"
        )
        self.assertIn("carbon monoxide", heating_swap["benefit"].lower())

        # 4. Verify medical disclaimer is explicitly present
        disclaimer = plan["section_4_direct_impact_cards"]["medical_disclaimer"]
        self.assertIn("medical diagnoses or prescriptions", disclaimer)
        print("\n[PASSED] Scenario 3: Budget-Conscious Household assertions verified successfully.")

    def test_scenario_4_community_hotspot_reporting_and_override(self):
        """
        Scenario 4: Community Hyperlocal Smog & Hotspot Reporting.
        Verify report creation, 4-hour expiration window, and ventilation override in Gemini advisor.
        """
        # 1. Post a new community pollution report via API
        report_payload = {
            "city": "Kolkata",
            "neighborhood": "Park Circus 7-Point",
            "incident_type": "Open Waste / Leaf Burning",
            "severity": "Critical",
            "description": "Massive plastic and leaf debris bonfire in vacant lot, thick toxic plume spreading to residential blocks."
        }
        res = self.client.post("/api/reports", json=report_payload)
        self.assertEqual(res.status_code, 200)
        report_data = res.json()["report"]
        self.assertEqual(report_data["neighborhood"], "Park Circus 7-Point")
        self.assertEqual(report_data["severity"], "Critical")

        # Verify 4-hour expiry calculation
        created_dt = datetime.fromisoformat(report_data["created_at"])
        expires_dt = datetime.fromisoformat(report_data["expires_at"])
        diff_hours = (expires_dt - created_dt).total_seconds() / 3600
        self.assertAlmostEqual(diff_hours, 4.0, places=1, msg="Expiry must be exactly 4 hours from creation.")

        # 2. Verify report appears in active reports endpoint
        list_res = self.client.get("/api/reports?city=Kolkata")
        self.assertEqual(list_res.status_code, 200)
        active_reports = list_res.json()["reports"]
        self.assertTrue(len(active_reports) >= 1)
        found = any(r["neighborhood"] == "Park Circus 7-Point" for r in active_reports)
        self.assertTrue(found, "Newly added report must appear in active reports list.")

        # 3. Verify advisor ventilation override when hotspot is present
        moderate_telemetry = {
            "location": {"query_name": "Kolkata, West Bengal (India)", "latitude": 22.56, "longitude": 88.36},
            "telemetry_metadata": {"source_type": "[MODEL ESTIMATE / FORECAST]"},
            "current_air_quality": {
                "us_aqi": 90,
                "category": "Moderate",
                "pm2_5": 45.0,
                "pm10": 60.0,
                "nitrogen_dioxide": 22.0,
                "carbon_monoxide": 650.0
            },
            "current_weather": {"temperature": 25.0, "relative_humidity": 60, "wind_speed": 6.0}
        }
        profile = {
            "city": "Kolkata",
            "has_children": True,
            "has_elderly": False,
            "has_respiratory": True,
            "has_purifier": True
        }

        # Generate plan with active reports passed
        plan = generate_smog_plan(moderate_telemetry, profile, active_reports=active_reports)

        # Assert hotspot alert exists
        self.assertIsNotNone(plan.get("community_hotspot_alert"))
        self.assertIn("Park Circus", plan["community_hotspot_alert"])

        # Assert ventilation rule is overridden to STRICT SEAL
        seal_rule = plan["section_3_indoor_air_quality"]["seal_vs_ventilate_rule"]
        self.assertIn("CRITICAL HOTSPOT OVERRIDE", seal_rule)
        self.assertIn("DO NOT OPEN WINDOWS", seal_rule)
        self.assertIn("Park Circus", seal_rule)

        # 4. Verify historical expired reports are filtered out
        with get_connection() as conn:
            past_time = (datetime.now(timezone.utc) - timedelta(hours=5)).isoformat()
            conn.execute("""
                INSERT INTO hotspot_reports (city, neighborhood, incident_type, description, severity, created_at, expires_at)
                VALUES ('Kolkata', 'Old Expired Zone', 'Trash Fire', 'Old smoke', 'Low', ?, ?)
            """, (past_time, past_time))
            conn.commit()

        unexpired = get_active_reports("Kolkata")
        expired_found = any(r["neighborhood"] == "Old Expired Zone" for r in unexpired)
        self.assertFalse(expired_found, "Expired reports past 4 hours must be excluded from active reports query.")

        print("\n[PASSED] Scenario 4: Community Hotspot Reporting & Override assertions verified successfully.")

    def test_scenario_5_ml_inversion_prediction(self):
        """
        Scenario 5: ML Tabular Inversion Predictor & ADK Tool Registration.
        Verifies:
        1. predict_inversion_window returns [ML MODEL FORECAST] attribution per GEMINI.md.
        2. Predictions and trajectories strictly format particulate units in µg/m³.
        3. Stagnant calm conditions trigger High/Moderate thermal inversion risk.
        4. Tool is registered in TelemetryHotspotAgent.
        5. REST endpoint GET /api/ml/predict-inversion returns valid forecast.
        """
        from src.ml.inversion_predictor import predict_inversion_window
        from src.agent.agent import telemetry_hotspot_agent

        # 1. Direct tool call with simulated severe morning conditions
        simulated_severe = {
            "current_air_quality": {"pm2_5": 240.0},
            "current_weather": {"temperature": 17.0, "relative_humidity": 85.0, "wind_speed": 2.2}
        }
        pred = predict_inversion_window(city="Kolkata", override_telemetry=simulated_severe)

        # Attribution label check
        self.assertEqual(pred["label"], "[ML MODEL FORECAST]")
        self.assertIn("forecast", pred)
        self.assertIn("predicted_pm2_5_next_6h", pred["forecast"])
        self.assertIn("µg/m³", pred["forecast"]["predicted_pm2_5_next_6h"])
        self.assertIn(pred["forecast"]["inversion_risk"], ["Low", "Moderate", "High"])
        self.assertEqual(pred["forecast"]["inversion_risk"], "High")

        # 6-hour trajectory checks
        trajectory = pred["forecast"]["hourly_trajectory"]
        self.assertEqual(len(trajectory), 6)
        for step in trajectory:
            self.assertIn("µg/m³", step["pm2_5"])
            self.assertIn("km/h", step["wind_speed"])

        # 2. Check tool registration on TelemetryHotspotAgent
        registered_tool_names = [getattr(t, "__name__", str(t)) for t in telemetry_hotspot_agent.tools]
        self.assertIn("predict_inversion_window", registered_tool_names)

        # 3. Test REST API endpoint
        response = self.client.get("/api/ml/predict-inversion?city=Kolkata")
        self.assertEqual(response.status_code, 200)
        api_data = response.json()
        self.assertEqual(api_data["label"], "[ML MODEL FORECAST]")
        self.assertIn("forecast", api_data)
        self.assertIn("µg/m³", api_data["forecast"]["predicted_pm2_5_next_6h"])

        print("\n[PASSED] Scenario 5: ML Inversion Prediction & ADK Tool Registration verified successfully.")


if __name__ == "__main__":
    unittest.main()
