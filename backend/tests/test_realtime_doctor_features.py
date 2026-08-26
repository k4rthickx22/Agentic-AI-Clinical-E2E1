"""
Unit tests for Real-Time Doctor features: VitalsAgent and VisionAgent.
"""
import unittest
from agents.vitals_agent import VitalsAgent
from agents.vision_agent import VisionAgent

class TestRealTimeDoctorFeatures(unittest.TestCase):

    def setUp(self):
        self.vitals_agent = VitalsAgent()
        self.vision_agent = VisionAgent()

    def test_normal_vitals_evaluation(self):
        vitals = {
            "systolic_bp": 120,
            "diastolic_bp": 80,
            "heart_rate": 72,
            "respiratory_rate": 16,
            "spo2": 98,
            "temperature": 98.6
        }
        res = self.vitals_agent.evaluate_vitals(vitals)
        self.assertEqual(res["risk_level"], "NORMAL")
        self.assertEqual(res["news2_score"], 0)
        self.assertEqual(len(res["alerts"]), 0)

    def test_high_risk_vitals_evaluation(self):
        vitals = {
            "systolic_bp": 85,    # Score 3 (Severe Hypotension)
            "heart_rate": 135,    # Score 3 (Severe Tachycardia)
            "respiratory_rate": 26,# Score 3 (Severe Tachypnea)
            "spo2": 89,           # Score 3 (Severe Hypoxemia)
            "temperature": 103.5  # Score 2 (High Pyrexia)
        }
        res = self.vitals_agent.evaluate_vitals(vitals)
        self.assertEqual(res["risk_level"], "HIGH")
        self.assertGreaterEqual(res["news2_score"], 7)
        self.assertTrue(any("Hypoxemia" in a for a in res["alerts"]))
        self.assertTrue(any("Hypotension" in a for a in res["alerts"]))

    def test_vision_agent_skin_analysis(self):
        res = self.vision_agent.analyze_image("", context="itchy red rash and hives", image_type="skin")
        self.assertIn("modality", res)
        self.assertEqual(res["modality"], "Dermatology")
        self.assertIn("visual_findings", res)
        self.assertIn("clinical_impression", res)

    def test_vision_agent_throat_analysis(self):
        res = self.vision_agent.analyze_image("", context="sore throat pain when swallowing", image_type="throat")
        self.assertEqual(res["modality"], "ENT / Oropharynx")
        self.assertIn("Pharyngitis", res["clinical_impression"])

if __name__ == "__main__":
    unittest.main()
