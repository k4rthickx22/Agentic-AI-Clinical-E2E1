import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from agents.intake_agent import IntakeAgent
from orchestrator.clinical_orchestrator import ClinicalOrchestrator

def run_tests():
    intake = IntakeAgent()
    orchestrator = ClinicalOrchestrator()

    # Case 1: Dengue
    s_dengue = intake.start_intake(symptoms='I feel like a sudden increase in my body temperature')
    intake.process_answer(s_dengue['session_id'], 'fever_severity', '1–3 days with high fever (>102°F)')
    intake.process_answer(s_dengue['session_id'], 'fever_dengue_signs', 'Yes (Dengue warning sign)')
    res_dengue = orchestrator.run_pipeline(intake.get_collected_patient_data(s_dengue['session_id']))
    d1 = res_dengue['primary_diagnosis']['disease']
    p1 = res_dengue['primary_diagnosis']['probability'] * 100
    t1 = res_dengue['triage']['level']
    print(f"Case 1 (Dengue Signs 'Yes'): {d1} ({p1:.1f}%) | Triage: {t1}")

    # Case 2: Malaria
    s_malaria = intake.start_intake(symptoms='I have a high fever with chills')
    intake.process_answer(s_malaria['session_id'], 'fever_severity', '1–3 days with high fever (>102°F)')
    intake.process_answer(s_malaria['session_id'], 'fever_dengue_signs', 'No')
    intake.process_answer(s_malaria['session_id'], 'fever_malaria_pattern', 'Yes (Malaria pattern)')
    res_malaria = orchestrator.run_pipeline(intake.get_collected_patient_data(s_malaria['session_id']))
    d2 = res_malaria['primary_diagnosis']['disease']
    p2 = res_malaria['primary_diagnosis']['probability'] * 100
    t2 = res_malaria['triage']['level']
    print(f"Case 2 (Malaria Pattern 'Yes'): {d2} ({p2:.1f}%) | Triage: {t2}")

    # Case 3: Costochondritis
    s_costo = intake.start_intake(symptoms='pain in my chest')
    intake.process_answer(s_costo['session_id'], 'chest_nature', 'Sharp pain when pressing on ribs / sternum (tender to touch)')
    intake.process_answer(s_costo['session_id'], 'chest_radiation_redflag', 'No')
    res_costo = orchestrator.run_pipeline(intake.get_collected_patient_data(s_costo['session_id']))
    d3 = res_costo['primary_diagnosis']['disease']
    p3 = res_costo['primary_diagnosis']['probability'] * 100
    t3 = res_costo['triage']['level']
    print(f"Case 3 (Chest Wall Tender): {d3} ({p3:.1f}%) | Triage: {t3}")

    # Case 4: UTI
    s_uti = intake.start_intake(symptoms='pain when peeing')
    intake.process_answer(s_uti['session_id'], 'uri_burning', 'Yes')
    res_uti = orchestrator.run_pipeline(intake.get_collected_patient_data(s_uti['session_id']))
    d4 = res_uti['primary_diagnosis']['disease']
    p4 = res_uti['primary_diagnosis']['probability'] * 100
    t4 = res_uti['triage']['level']
    print(f"Case 4 (Burning Urination 'Yes'): {d4} ({p4:.1f}%) | Triage: {t4}")

    # Case 5: Normal / Viral Fever (All red flags answered 'No')
    s_viral = intake.start_intake(symptoms='I feel like a sudden increase in my body temperature')
    intake.process_answer(s_viral['session_id'], 'fever_severity', '1–3 days with mild fever (<101°F)')
    intake.process_answer(s_viral['session_id'], 'fever_dengue_signs', 'No')
    intake.process_answer(s_viral['session_id'], 'fever_malaria_pattern', 'No')
    res_viral = orchestrator.run_pipeline(intake.get_collected_patient_data(s_viral['session_id']))
    d5 = res_viral['primary_diagnosis']['disease']
    p5 = res_viral['primary_diagnosis']['probability'] * 100
    t5 = res_viral['triage']['level']
    print(f"Case 5 (Mild Fever & All 'No'): {d5} ({p5:.1f}%) | Triage: {t5}")

if __name__ == "__main__":
    run_tests()
