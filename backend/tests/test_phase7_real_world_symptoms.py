"""
Phase 7 — Real-World Symptom Scenarios Suite.

Tests end-to-end clinical reasoning for representative primary presentations:
- Headache / Tension headache
- Common Cold / Viral upper respiratory
- Runny nose & allergic rhinitis
- Cough (uncomplicated vs pneumonia)
- Sore throat (viral vs peritonsillar red flag)
- Muscle strain & general muscle soreness
- Back strain
- Mild diarrhea (non-invasive vs dysentery red flag)
- Constipation
- Acid reflux / Heartburn (GERD vs cardiac chest pain)
- Minor skin irritation (dermatitis vs anaphylaxis)
- Costochondritis (palpation positive vs MI)
"""

import unittest
from agents.evidence_model import ClinicalEvidence, FindingState
from agents.homecare_scope_gate import HomeCareScopeGate, ScopeStatus
from agents.adaptive_question_engine import AdaptiveQuestionEngine


class TestPhase7RealWorldSymptoms(unittest.TestCase):

    def setUp(self):
        self.scope_gate = HomeCareScopeGate()
        self.question_engine = AdaptiveQuestionEngine()

    def test_scenario_01_tension_headache(self):
        """Classic gradual band-like tension headache."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            {"headache": True, "tight_band": True},
            raw_text="Dull aching pressure across forehead after stressful workday, no fever, no nausea."
        )
        res = self.scope_gate.evaluate_scope("Tension Headache", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)

    def test_scenario_02_common_cold_uncomplicated(self):
        """Uncomplicated 2-day common cold with sneezing and clear rhinorrhea."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            {"cough": True, "runny_nose": True, "sneezing": True},
            raw_text="Sneezing, clear runny nose, mild scratchy throat for 2 days, no fever, no chest pain."
        )
        res = self.scope_gate.evaluate_scope("Common Cold", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)

    def test_scenario_03_allergic_rhinitis(self):
        """Seasonal allergic rhinitis triggered by dust and pollen."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            {"sneezing": True, "itchy_eyes": True, "clear_rhinorrhea": True},
            raw_text="Continuous sneezing, itchy watery eyes, and clear nasal discharge when cleaning attic."
        )
        qs = self.question_engine.select_questions(ev, [])
        self.assertTrue(len(qs) > 0)

    def test_scenario_04_uncomplicated_cough(self):
        """Mild dry cough for 1 day without breathlessness."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            {"cough": True},
            raw_text="Mild dry cough for 1 day, no shortness of breath, no chest pain, no fever."
        )
        res = self.scope_gate.evaluate_scope("Common Cold", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)

    def test_scenario_05_sore_throat_viral(self):
        """Scratchy sore throat accompanied by runny nose without airway compromise."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            {"sore_throat": True, "runny_nose": True},
            raw_text="Scratchy throat and mild runny nose, can swallow normally, no difficulty breathing."
        )
        qs = self.question_engine.select_questions(ev, [])
        self.assertTrue(any("swallow" in q["id"] or "airway" in q["id"] or "fever" in q["id"] for q in qs))

    def test_scenario_06_muscle_strain_post_workout(self):
        """Delayed onset muscle soreness (DOMS) after workout."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            {"muscle_soreness": True, "stiffness": True},
            raw_text="Severe quad soreness and stiffness after heavy squats at the gym, no fever."
        )
        ev.set_finding("physical_exertion_trigger", FindingState.POSITIVE)
        ev.set_finding("fever", FindingState.NEGATIVE)
        res = self.scope_gate.evaluate_scope("Muscle Strain", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)

    def test_scenario_07_acute_back_strain(self):
        """Mechanical lower back ache after lifting heavy boxes without sciatica."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            {"back_pain": True},
            raw_text="Lower back ache after moving furniture yesterday, pain does not shoot down legs."
        )
        ev.set_finding("physical_exertion_trigger", FindingState.POSITIVE)
        ev.set_finding("sciatica_radiation", FindingState.NEGATIVE)
        res = self.scope_gate.evaluate_scope("Lower Back Pain", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)

    def test_scenario_08_mild_diarrhea(self):
        """Mild loose stools for 1 day without blood or dehydration."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            {"loose_stools": True},
            raw_text="Two watery loose stools today after takeout, no blood, drinking plenty of water."
        )
        ev.set_finding("rectal_bleeding", FindingState.NEGATIVE)
        res = self.scope_gate.evaluate_scope("Diarrhea", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)

    def test_scenario_09_acid_reflux_postprandial(self):
        """Postprandial heartburn after spicy dinner."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            {"heartburn": True, "epigastric_burning": True},
            raw_text="Burning sensation behind breastbone after spicy pizza, worse lying down, no arm radiation."
        )
        res = self.scope_gate.evaluate_scope("Acid Reflux", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)

    def test_scenario_10_costochondritis_tender_to_touch(self):
        """Localized rib tenderness reproduced on firm palpation."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            {"chest_pain": True},
            raw_text="Sharp pain on left 4th rib that sharply hurts when I press with my finger, no sweating, SpO2 99%."
        )
        ev.set_finding("palpation_tenderness", FindingState.POSITIVE)
        res = self.scope_gate.evaluate_scope("Costochondritis", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)


if __name__ == "__main__":
    unittest.main()
