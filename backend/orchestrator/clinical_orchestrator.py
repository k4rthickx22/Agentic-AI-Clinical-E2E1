import re
from agents.patient_agent import PatientAgent
from agents.drug_agent import DrugAgent
from agents.risk_agent import RiskAgent
from agents.decision_agent import DecisionAgent
from agents.severity_agent import SeverityAgent
from agents.contraindication_agent import ContraindicationAgent
from agents.diagnosis_supervisor import DiagnosisSupervisor
from agents.interaction_agent import DrugInteractionAgent

# NEW AGENTS
from agents.question_agent import QuestionAgent
from agents.safety_agent import SafetyAgent
from agents.triage_tree_agent import TriageTreeAgent
from agents.diagnostic_safety_gate import DiagnosticSafetyGate, ClinicalOutcomeStatus
from agents.red_flag_engine import RedFlagEngine
from agents.hallucination_validator import HallucinationValidator
from agents.treatment_safety_gate import TreatmentSafetyGate, TreatmentOutcomeStatus

# PHASE 7 HOME-CARE SCOPE & ADAPTIVE ENGINES
from agents.evidence_model import ClinicalEvidence, FindingState
from agents.homecare_scope_gate import HomeCareScopeGate, ScopeStatus
from agents.adaptive_question_engine import AdaptiveQuestionEngine


def build_multi_symptom_regimen(patient_data: dict, structured_symptoms: dict, primary_disease: str, allergies: str = "", conditions: str = "") -> list:
    """
    Constructs an evidence-grounded, multi-symptom pharmacotherapy regimen
    covering ALL active patient-reported symptoms safely.
    """
    raw_lower = (str(patient_data.get("symptoms", "")) + " " + str(patient_data.get("chief_complaint", ""))).lower()
    allergies_lower = str(allergies or "").lower()
    conditions_lower = str(conditions or "").lower()
    
    medications = []
    
    # 1. FEVER / HIGH TEMPERATURE / CHILLS / BODY HEAT
    has_fever = (
        structured_symptoms.get("fever")
        or structured_symptoms.get("subjective_fever")
        or structured_symptoms.get("chills")
        or any(w in raw_lower for w in ["fever", "temperature", "chills", "pyrexia", "feel hot", "body hot", "shivering", "burning up"])
    ) and not any(w in raw_lower for w in ["no fever", "without fever", "denies fever", "zero fever"])
    
    if has_fever:
        is_liver_compromised = any(w in conditions_lower for w in ["liver", "cirrhosis", "hepatitis"])
        para_dose = "325mg every 6–8 hours (reduced dose for hepatic precaution)" if is_liver_compromised else "500mg – 650mg orally every 4 to 6 hours with food or water as needed (Maximum 3000mg in 24 hours)"
        medications.append({
            "symptom": "Fever & High Body Temperature",
            "icon": "🌡️",
            "drug": "Paracetamol (Acetaminophen)",
            "dosage": para_dose,
            "purpose": "First-line antipyretic & body ache relief. (Safe antipyretic: Avoid Ibuprofen/Aspirin/NSAIDs when viral/Dengue etiology cannot be ruled out)",
            "category": "Antipyretic / Analgesic",
            "instructions": "Take with a full glass of water. Maintain interval of at least 4 hours between doses."
        })

    # 2. COLD / RUNNY NOSE / NASAL CONGESTION / SNEEZING
    has_cold = (
        structured_symptoms.get("runny_nose")
        or structured_symptoms.get("sneezing")
        or any(w in raw_lower for w in ["cold", "runny nose", "sneezing", "nasal congestion", "blocked nose", "nose blocked", "rhinorrhea", "mucus running", "post nasal", "sneeze"])
    ) and not any(w in raw_lower for w in ["no cold", "no runny nose"])
    
    if has_cold:
        medications.append({
            "symptom": "Cold, Runny Nose & Nasal Congestion",
            "icon": "🤧",
            "drug": "Cetirizine 10mg + Saline Nasal Spray",
            "dosage": "Cetirizine: 10mg once daily at bedtime; Saline Spray: 2–3 sprays per nostril 3 times daily as needed",
            "purpose": "Non-sedating daytime antihistamine to stop rhinorrhea/sneezing, and isotonic saline to decongest nasal passages safely",
            "category": "Antihistamine & Nasal Decongestant",
            "instructions": "Steam inhalation for 5–10 minutes 2 times daily helps loosen thick nasal secretions."
        })

    # 3. COUGH (DRY OR PRODUCTIVE)
    has_cough = (
        structured_symptoms.get("cough")
        or any(w in raw_lower for w in ["cough", "coughing", "dry cough", "phlegm", "mucus in chest", "chest congestion", "throat tickle", "sputum"])
    ) and not any(w in raw_lower for w in ["no cough", "without cough"])
    
    if has_cough:
        is_wet = any(w in raw_lower for w in ["phlegm", "mucus", "wet cough", "productive", "sputum"])
        cough_drug = "Guaifenesin Expectorant Syrup" if is_wet else "Dextromethorphan (or Herbal Honey & Glycerin Lozenge)"
        cough_dose = "100–200mg (10ml) every 4 hours with warm water" if is_wet else "10–20mg every 6–8 hours as needed (or 1 soothing lozenge dissolved slowly)"
        medications.append({
            "symptom": "Cough & Airway Irritation",
            "icon": "😮‍💨",
            "drug": cough_drug,
            "dosage": cough_dose,
            "purpose": "Thins mucus secretions" if is_wet else "Suppresses persistent dry hacking cough reflex and calms irritated throat lining",
            "category": "Antitussive / Expectorant",
            "instructions": "Drink warm water with a teaspoon of honey (for patients > 1 year). Avoid cold refrigerated beverages."
        })

    # 4. NAUSEA & VOMITING
    has_vomiting = (
        structured_symptoms.get("vomiting")
        or structured_symptoms.get("nausea")
        or any(w in raw_lower for w in ["vomit", "vomiting", "constant vomiting", "nausea", "nauseous", "feel sick", "throwing up", "throw up", "puking"])
    ) and not any(w in raw_lower for w in ["no vomiting", "without vomiting", "no nausea"])
    
    if has_vomiting:
        medications.append({
            "symptom": "Nausea & Vomiting",
            "icon": "🤢",
            "drug": "Oral Rehydration Salts (ORS) + Ondansetron 4mg",
            "dosage": "ORS: Sip 50–100ml continuously every 10–15 minutes (do not gulp); Ondansetron: 4mg orally 30 mins before food/fluids if vomiting persists",
            "purpose": "Prevents dehydration and rapidly suppresses emetic trigger zone to allow fluid retention",
            "category": "Antiemetic & Electrolyte Rehydration",
            "instructions": "Take very small frequent sips (one spoonful or small sip every few minutes) rather than large glasses which trigger emesis."
        })

    # 5. DIARRHEA / LOOSE MOTIONS
    has_diarrhea = (
        structured_symptoms.get("diarrhea")
        or any(w in raw_lower for w in ["diarrhea", "diarrhoea", "loose motion", "loose stool", "watery stool", "watery diarrhea"])
    ) and not any(w in raw_lower for w in ["no diarrhea", "no loose stool"])
    
    if has_diarrhea:
        medications.append({
            "symptom": "Diarrhea & Loose Stools",
            "icon": "💧",
            "drug": "Oral Rehydration Salts (ORS) + Zinc 20mg",
            "dosage": "Drink 200ml freshly prepared ORS solution after each loose motion; Zinc 20mg once daily for 10–14 days",
            "purpose": "Replaces lost water and potassium/sodium minerals and regenerates damaged intestinal mucosa",
            "category": "Oral Electrolyte Solution & Gut Mucosal Support",
            "instructions": "Follow BRAT diet (Bananas, Rice, Applesauce, Toast). Avoid dairy, greasy foods, and sugary drinks."
        })

    # 6. KNEE PAIN / JOINT PAIN / JOINT STIFFNESS
    has_knee_or_joint = (
        structured_symptoms.get("knee_pain")
        or structured_symptoms.get("joint_pain")
        or any(w in raw_lower for w in ["knee pain", "knee hurts", "severe knee pain", "knees", "joint pain", "joints hurt", "joint stiffness", "stiff joint"])
    ) and not any(w in raw_lower for w in ["no knee pain", "no joint pain"])
    
    if has_knee_or_joint:
        medications.append({
            "symptom": "Knee Pain & Joint Stiffness",
            "icon": "🦵",
            "drug": "Topical Diclofenac Gel (1%–2%) + Paracetamol 500mg",
            "dosage": "Apply Diclofenac gel gently over affected knee/joint 3 to 4 times daily; Paracetamol 500mg orally up to 3 times daily with food if pain is severe",
            "purpose": "Targeted local NSAID anti-inflammatory action directly at the joint capsule without systemic stomach irritation",
            "category": "Topical NSAID Analgesic & Joint Care",
            "instructions": "Practice RICE protocol (Rest joint, Ice pack for 15 mins, Compression knee sleeve, Elevation). Avoid deep squats and high-impact loading."
        })

    # 7. EYE PAIN / EYE STRAIN / EYE IRRITATION
    has_eye_symptom = (
        structured_symptoms.get("eye_pain")
        or structured_symptoms.get("dry_eyes")
        or any(w in raw_lower for w in ["eye is paining", "eye pain", "pain in my eye", "eyes hurt", "pain in eye", "eye ache", "eyes burning", "dry eyes", "eye strain", "ocular pain"])
    ) and not any(w in raw_lower for w in ["no eye pain", "no eye issue"])
    
    if has_eye_symptom:
        medications.append({
            "symptom": "Eye Pain & Ocular Discomfort",
            "icon": "👁️",
            "drug": "Carboxymethylcellulose 0.5% Lubricating Eye Drops",
            "dosage": "Instill 1 to 2 drops in the affected eye(s) 3 to 4 times daily as needed",
            "purpose": "Restores corneal tear film, eliminates friction and dryness, and relieves ocular strain and aching",
            "category": "Ophthalmic Lubricant / Artificial Tears",
            "instructions": "Rest eyes every 20 minutes (20-20-20 rule). Apply a clean, warm compress over closed eyelids for 10 minutes. Avoid rubbing."
        })

    # 8. HEADACHE
    has_headache = (
        structured_symptoms.get("headache")
        or any(w in raw_lower for w in ["headache", "head ache", "head pain", "throbbing head", "temple pain", "forehead pain"])
    ) and not any(w in raw_lower for w in ["no headache", "without headache"]) and not has_fever
    
    if has_headache:
        is_nsaid_allergic = any(w in allergies_lower for w in ["ibuprofen", "nsaid", "aspirin"])
        headache_drug = "Paracetamol (Acetaminophen) 500mg–1000mg" if is_nsaid_allergic or any(w in conditions_lower for w in ["kidney", "ulcer", "gastritis"]) else "Ibuprofen 400mg (or Paracetamol 500mg–650mg)"
        headache_dose = "1 dose every 6 to 8 hours with food or a full glass of water as needed (Max 3 doses in 24 hours)"
        medications.append({
            "symptom": "Headache & Cranial Tension",
            "icon": "🧠",
            "drug": headache_drug,
            "dosage": headache_dose,
            "purpose": "Relieves muscular band-like cranial tension and vascular head throbbing",
            "category": "Analgesic / Anti-inflammatory",
            "instructions": "Rest in a quiet, dimmed room. Drink 500ml of water to rule out mild dehydration. Massage temple and neck muscles."
        })

    # 9. ACID REFLUX / HEARTBURN / STOMACH BURNING
    has_acidity = (
        structured_symptoms.get("heartburn")
        or structured_symptoms.get("dyspepsia")
        or any(w in raw_lower for w in ["heartburn", "acid reflux", "stomach burning", "burning in stomach", "acid coming up", "sour taste", "burping", "acidity"])
    ) and not any(w in raw_lower for w in ["no heartburn", "no acidity"])
    
    if has_acidity:
        medications.append({
            "symptom": "Acid Reflux & Stomach Burning",
            "icon": "🔥",
            "drug": "Pantoprazole 40mg (or Omeprazole 20mg) + Antacid Gel",
            "dosage": "Pantoprazole: 1 tablet 30 minutes before breakfast on an empty stomach; Antacid Gel: 10ml as needed 1 hour after meals",
            "purpose": "Inhibits gastric acid proton pumps and neutralizes active hydrochloric acid to protect mucosal lining",
            "category": "Proton Pump Inhibitor (PPI) & Antacid",
            "instructions": "Avoid lying down for 3 hours after eating. Stay away from oily, heavily spiced foods, tea, coffee, and carbonated beverages."
        })

    # 10. SORE THROAT (IF NO COUGH/COLD ALREADY COVERED)
    has_sore_throat = (
        structured_symptoms.get("sore_throat")
        or any(w in raw_lower for w in ["sore throat", "throat pain", "throat irritation", "painful swallowing"])
    ) and not any(w in raw_lower for w in ["no sore throat"])
    
    if has_sore_throat and not has_cold:
        medications.append({
            "symptom": "Sore Throat & Pharyngeal Irritation",
            "icon": "🧣",
            "drug": "Warm Salt Water Gargle & Throat Lozenges",
            "dosage": "Gargle with warm salt water (1/2 tsp salt in 1 glass warm water) 3–4 times daily; 1 soothing lozenge every 3–4 hours",
            "purpose": "Reduces localized mucosal edema, clears inflammatory exudates, and provides local topical soothing",
            "category": "Topical Pharyngeal Soothing",
            "instructions": "Keep neck warm and drink warm broths or herbal tea. Avoid acidic fruit juices and dry smoking."
        })

    # 11. TOOTHACHE & DENTAL PAIN
    has_tooth = (
        structured_symptoms.get("toothache")
        or any(w in raw_lower for w in ["tooth", "teeth", "toothache", "gums", "dental pain", "tooth hurts"])
    ) and not any(w in raw_lower for w in ["no toothache", "no dental pain"])
    if has_tooth:
        medications.append({
            "symptom": "Toothache & Dental Pain",
            "icon": "🦷",
            "drug": "Paracetamol 500mg + Clove Oil / Topical Benzocaine",
            "dosage": "Paracetamol 500–1000mg every 6h with food; apply 1–2 drops clove oil on cotton pellet to aching tooth cavity",
            "purpose": "Rapid temporary dental analgesia and numbing of irritated pulp nerve endings pending urgent dentist visit",
            "category": "Dental Analgesic & Essential Oil Numbing",
            "instructions": "Rinse mouth with warm salt water. Avoid hot/cold/sweet drinks. Seek urgent dental evaluation."
        })

    # 12. JAW PAIN & TMJ DYSFUNCTION
    has_jaw = (
        structured_symptoms.get("jaw_pain")
        or any(w in raw_lower for w in ["jaw pain", "tmj", "jaw clicking", "chewing pain", "jaw hurts"])
    ) and not has_tooth
    if has_jaw:
        medications.append({
            "symptom": "Jaw Pain & TMJ Soreness",
            "icon": "🤐",
            "drug": "Topical Diclofenac Gel + Moist Heat Compress",
            "dosage": "Apply Diclofenac gel gently over jaw/preauricular joint 2–3 times daily; warm compress for 15 mins",
            "purpose": "Relieves masseter muscle spasm and reduces articular disc capsular inflammation",
            "category": "Topical NSAID & Masticatory Muscle Care",
            "instructions": "Eat soft foods (soups, yogurt). Avoid wide yawning, gum chewing, or clenching teeth."
        })

    # 13. SHOULDER PAIN & ROTATOR CUFF
    has_shoulder = (
        structured_symptoms.get("shoulder_pain")
        or any(w in raw_lower for w in ["shoulder", "shoulder blade", "scapula", "rotator cuff", "shoulder hurts"])
    ) and not any(w in raw_lower for w in ["no shoulder pain"])
    if has_shoulder:
        medications.append({
            "symptom": "Shoulder Pain & Rotator Cuff Tendinitis",
            "icon": "🦾",
            "drug": "Topical Diclofenac Gel (1%–2%) + Paracetamol 500mg",
            "dosage": "Apply Diclofenac gel over anterior/lateral shoulder 3–4 times daily; Paracetamol 500mg as needed",
            "purpose": "Targeted subacromial anti-inflammatory action without stomach irritation",
            "category": "Topical NSAID & Shoulder Tendinopathy Care",
            "instructions": "Perform gentle Codman pendulum swings. Apply ice for 15 mins after activity. Avoid overhead reaching."
        })

    # 14. ELBOW PAIN / TENNIS & GOLFER'S ELBOW
    has_elbow = (
        structured_symptoms.get("elbow_pain")
        or any(w in raw_lower for w in ["tennis elbow", "golfer's elbow", "inner elbow", "outer elbow", "elbow pain"])
    )
    if has_elbow:
        medications.append({
            "symptom": "Elbow Pain & Epicondylitis",
            "icon": "💪",
            "drug": "Topical Diclofenac Gel + Counterforce Elbow Strap",
            "dosage": "Apply gel over outer/inner elbow 3 times daily; wear counterforce strap during forearm activity",
            "purpose": "Unloads tension on extensor/flexor tendon origins and provides localized analgesia",
            "category": "Topical NSAID & Epicondyle Offloading",
            "instructions": "Rest from repetitive gripping, wringing, or heavy typing. Ice elbow for 10 minutes twice daily."
        })

    # 15. WRIST & THUMB PAIN / DE QUERVAIN
    has_wrist = (
        structured_symptoms.get("wrist_pain")
        or any(w in raw_lower for w in ["wrist pain", "thumb pain", "de quervain", "wrist hurts", "carpal tunnel"])
    )
    if has_wrist:
        medications.append({
            "symptom": "Wrist & Thumb Pain (De Quervain / Strain)",
            "icon": "🖐️",
            "drug": "Thumb Spica / Wrist Brace + Topical Diclofenac",
            "dosage": "Immobilize wrist/thumb with brace; apply Diclofenac gel over radial styloid 3 times daily",
            "purpose": "Rests inflamed tendon sheaths and suppresses localized synovial swelling",
            "category": "Orthopedic Immobilization & Topical NSAID",
            "instructions": "Avoid repetitive texting or wringing motions. Keep wrist in neutral position when sleeping."
        })

    # 16. SHIN SPLINTS
    has_shin = (
        structured_symptoms.get("shin_pain")
        or any(w in raw_lower for w in ["shin pain", "shins", "shin splints", "pain along shin"])
    )
    if has_shin:
        medications.append({
            "symptom": "Shin Splints & Tibial Soreness",
            "icon": "🏃",
            "drug": "Ice Massage + Paracetamol 500mg",
            "dosage": "Apply ice cup massage along shin bone for 10–12 mins post-activity; Paracetamol 500mg orally as needed",
            "purpose": "Reduces tibial periosteal inflammation and numbs localized micro-stress soreness",
            "category": "Cryotherapy & Musculoskeletal Analgesia",
            "instructions": "Switch from running to low-impact swimming or cycling. Wear supportive footwear with arch supports."
        })

    # 17. CALF MUSCLE CRAMP & SPASM
    has_calf = (
        structured_symptoms.get("calf_pain")
        or any(w in raw_lower for w in ["calf cramp", "calf cramps", "cramp in calf", "calf spasm", "charlie horse"])
    )
    if has_calf:
        medications.append({
            "symptom": "Calf Muscle Cramp & Striated Spasm",
            "icon": "🦵",
            "drug": "Oral Electrolyte Rehydration (Magnesium & Potassium) + Passive Dorsiflexion Stretch",
            "dosage": "Drink 300–500ml oral electrolyte rehydration solution; gently pull toes upward toward knee",
            "purpose": "Replenishes depleted neuromuscular electrolytes and forcibly releases acute involuntary muscle tetany",
            "category": "Neuromuscular Electrolyte Repletion & Myofascial Release",
            "instructions": "Perform calf stretch against a wall. Apply warm towel to relax tightness. Stay well hydrated."
        })

    # 18. ACHILLES TENDINITIS & HEEL PAIN
    has_heel = (
        structured_symptoms.get("heel_pain")
        or any(w in raw_lower for w in ["heel pain", "pain behind ankle", "achilles", "heel hurts"])
    )
    if has_heel:
        medications.append({
            "symptom": "Achilles Tendinitis & Heel Pain",
            "icon": "🦶",
            "drug": "Topical Diclofenac Gel + Heel Lift Insert",
            "dosage": "Apply Diclofenac gel behind ankle 3 times daily; insert 5–10mm temporary heel cushion in shoes",
            "purpose": "Alleviates tensile strain on calcaneal tendon and suppresses retrocalcaneal inflammation",
            "category": "Topical NSAID & Biomechanical Heel Cushioning",
            "instructions": "Avoid flat barefoot walking. Practice gentle calf stretches and ice ankle after standing."
        })

    # 19. DYSMENORRHEA / MENSTRUAL CRAMPS
    has_menstrual = (
        structured_symptoms.get("menstrual_cramps")
        or any(w in raw_lower for w in ["period cramps", "menstrual cramps", "dysmenorrhea", "cramps with period", "menstrual period"])
    )
    if has_menstrual:
        medications.append({
            "symptom": "Menstrual Cramps & Pelvic Discomfort",
            "icon": "🌸",
            "drug": "Mefenamic Acid 500mg (or Ibuprofen 400mg) + Heat Therapy",
            "dosage": "Mefenamic acid 500mg 3 times daily with food at onset of period (or Ibuprofen 400mg every 8 hours)",
            "purpose": "Blocks endometrial prostaglandin synthesis to halt painful uterine myometrial contractions",
            "category": "Prostaglandin Synthetase Inhibitor & Pelvic Thermal Care",
            "instructions": "Place a heating pad over lower abdomen. Sip warm chamomile or ginger tea. Rest with knees bent."
        })

    # 20. THERMAL BURN & SCALD CARE
    burn_keywords = [
        "burn injury", "burnt", "burned", "thermal burn", "playing with fire",
        "fire", "flame", "scald", "scalded", "boiling water", "hot oil",
        "hot pan", "hot stove", "hot iron", "தீக்காயம்", "जल गया"
    ]
    has_burn_injury = (
        structured_symptoms.get("burn_injury")
        or structured_symptoms.get("thermal_burn")
        or any(w in raw_lower for w in burn_keywords)
        or (bool(re.search(r"\b(?:burns?|burnt|burned)\b", raw_lower)) and "burning" not in raw_lower)
    )
    if has_burn_injury:
        medications.append({
            "symptom": "Acute Thermal Burn & Scald First Aid",
            "icon": "🔥",
            "drug": "Cool Water Irrigation + Silver Sulfadiazine 1% Cream (or Bacitracin / Aloe Vera)",
            "dosage": "Immediately cool under running tap water (15–20°C) for 10–20 min; apply thin layer of cream under sterile non-adherent dressing twice daily",
            "purpose": "Rapidly cools damaged dermal tissue, arrests thermal depth progression, and forms an antimicrobial barrier against infection",
            "category": "Topical Thermal Wound Protective & Antimicrobial Barrier",
            "instructions": "NEVER apply ice, butter, or toothpaste. Do NOT pop blisters. Take Paracetamol 500mg PO every 4-6h for pain as needed. Seek immediate ER evaluation if burn covers > 10% body surface, involves face/airway/major joints, or if skin is white/leathery/charred."
        })

    # 21. PERIPHERAL NEUROPATHY / EXTREMITY BURNING & TINGLING
    has_neuropathy = (
        (
            structured_symptoms.get("neuropathic_pain")
            or any(w in raw_lower for w in ["burning feet", "pins and needles in feet", "burning in my feet", "toes tingling", "neuropathy"])
        )
        and not has_burn_injury
    )
    if has_neuropathy:
        medications.append({
            "symptom": "Peripheral Neuropathy & Burning Sensation",
            "icon": "⚡",
            "drug": "Vitamin B-Complex (B1, B6, B12) + Specialist Neuropathic Consultation",
            "dosage": "Take 1 Vitamin B-Complex tablet once daily with meals; consult physician for targeted neuropathic agent",
            "purpose": "Supports nerve myelin sheath regeneration and enzymatic nerve metabolic function",
            "category": "Neurotropic Micronutrients & Neurological Workup",
            "instructions": "Inspect feet daily for cuts or blisters. Wear seamless cushioned socks and supportive shoes."
        })

    # 21. FIBROMYALGIA & WIDESPREAD PAIN
    has_fibro = (
        structured_symptoms.get("widespread_pain")
        or (any(w in raw_lower for w in ["fibromyalgia", "all over body pain", "pain all over my body", "widespread body pain"]) and "fatigue" in raw_lower)
    )
    if has_fibro:
        medications.append({
            "symptom": "Widespread Musculoskeletal Pain (Fibromyalgia Care)",
            "icon": "🧘",
            "drug": "Gentle Pacing + Moist Heat & Paracetamol 500mg",
            "dosage": "Paracetamol 500mg as needed for acute flare; primary focus on low-impact walking and sleep hygiene",
            "purpose": "Gentle central desensitization and musculoskeletal soothing without risk of medication overuse",
            "category": "Central Sensitivity Pacing & Non-Opioid Analgesia",
            "instructions": "Engage in 20 mins gentle walking or warm water exercise. Maintain fixed sleep-wake schedule."
        })

    return medications


class ClinicalOrchestrator:

    def __init__(self):
        self.patient_agent = PatientAgent()
        self.drug_agent = DrugAgent()
        self.risk_agent = RiskAgent()
        self.decision_agent = DecisionAgent()
        self.severity_agent = SeverityAgent()
        self.contra_agent = ContraindicationAgent()
        self.supervisor = DiagnosisSupervisor()
        self.interaction_agent = DrugInteractionAgent()

        # PHASE 2 & 3 AGENTS
        self.question_agent = QuestionAgent()
        self.safety_agent = SafetyAgent()
        self.triage_tree = TriageTreeAgent()

        # PHASE 4 SAFETY & GUARDRAIL ENGINES
        self.safety_gate = DiagnosticSafetyGate()
        self.red_flag_engine = RedFlagEngine()
        self.hallucination_validator = HallucinationValidator()

        # PHASE 5 TREATMENT & MEDICATION SAFETY GATE
        self.treatment_safety_gate = TreatmentSafetyGate()

        # PHASE 7 HOME-CARE SCOPE & ADAPTIVE QUESTION ENGINES
        self.homecare_scope_gate = HomeCareScopeGate()
        self.adaptive_question_engine = AdaptiveQuestionEngine()

    def run_pipeline(self, patient_data):

        reasoning_trace = []

        # Sanitize age input to enforce clinical bounds (0-125)
        raw_age = patient_data.get("age")
        try:
            if raw_age is not None and str(raw_age).strip() != "":
                parsed_age = int(raw_age)
                if parsed_age < 0 or parsed_age > 125:
                    patient_data["age"] = None
                else:
                    patient_data["age"] = parsed_age
            else:
                patient_data["age"] = None
        except (ValueError, TypeError):
            patient_data["age"] = None

        # -----------------------------
        # 1️⃣ Patient Analysis
        # -----------------------------
        profile = self.patient_agent.analyze_patient(
            age=patient_data.get("age"),
            gender=patient_data.get("gender", "unknown"),
            symptoms=patient_data.get("symptoms", ""),
            allergies=patient_data.get("allergies", "none"),
            conditions=patient_data.get("conditions", "none")
        )

        has_answers = bool(patient_data.get("question_answers") or patient_data.get("answers") or patient_data.get("intake_answers"))
        if has_answers:
            profile["insufficient_information"] = False
            profile["intake_completed"] = True
            if profile.get("diagnostic_confidence") in ("uncertain", "low"):
                profile["diagnostic_confidence"] = "moderate"

        # -----------------------------
        # 1.1️⃣ Early Return for Multi-Signal INSUFFICIENT_INFORMATION State
        # -----------------------------
        if profile.get("insufficient_information") and not has_answers:
            severity = self.severity_agent.detect_severity(profile)
            rf_eval = self.red_flag_engine.evaluate(
                raw_text=patient_data.get("symptoms", ""),
                structured_symptoms=profile.get("structured_symptoms", {}),
                measurements=patient_data.get("home_measurements", {})
            )
            follow_up_questions = self.question_agent.generate_questions(
                patient_data.get("symptoms", ""),
                []
            )
            
            treatment_info = {
                "predicted_disease": "Insufficient Information",
                "recommended_drug": "None (Assessment Inconclusive)",
                "dosage": "N/A",
                "duration": "N/A",
                "lifestyle": [
                    "Rest and maintain adequate oral fluid hydration",
                    "Monitor for any new or worsening symptoms",
                    "Seek clinical medical evaluation for persistent discomfort"
                ],
                "explanation": "Reported symptoms are insufficient to establish a reliable clinical diagnosis. Further details regarding onset, duration, and specific localized sensations are needed.",
                "when_to_seek_care": "Consult a healthcare professional or visit a local clinic for a physical examination.",
                "warnings": ["⚠️ Insufficient clinical data to safely recommend medication."],
                "treatment_plan": [
                    "1️⃣ Symptom Clarification: Note exact symptom onset and localized changes.",
                    "2️⃣ Supportive Care: Maintain hydration and adequate rest.",
                    "3️⃣ Medical Consultation: Consult a physician if symptoms persist or escalate."
                ]
            }

            return {
                "outcome_status": ClinicalOutcomeStatus.INSUFFICIENT_INFORMATION.value,
                "treatment_outcome": TreatmentOutcomeStatus.TREATMENT_BLOCKED.value,
                "homecare_scope": {
                    "home_care_eligible": False,
                    "status": "INSUFFICIENT_INFORMATION",
                    "reason": "Chief complaint lacks specific localizing evidence."
                },
                "treatment_safety": {
                    "gate_passed": False,
                    "allergy_status": "WITHHELD",
                    "contraindication_status": "WITHHELD",
                    "interaction_status": "WITHHELD",
                    "dose_status": "WITHHELD",
                    "stewardship_status": "WITHHELD",
                    "blocking_reasons": ["Chief complaint lacks specific localizing evidence to safely recommend medication."],
                    "warnings": ["Medication withheld: Inconclusive diagnosis."]
                },
                "treatment_options": [],
                "clinician_required": True,
                "primary_diagnosis": {"disease": "Insufficient Information", "flag": "insufficient_information"},
                "differential_diagnoses": [],
                "follow_up_questions": follow_up_questions,
                "treatment": treatment_info,
                "triage": severity,
                "drug_safety": {
                    "safety_level": "CAUTION",
                    "risk_score": 0,
                    "clinical_warnings": ["Medication withheld: Inconclusive diagnosis."],
                    "final_recommendation": "Consult a healthcare provider."
                },
                "drug_interactions": [],
                "supportive_care": treatment_info["lifestyle"],
                "diagnostic_tests": {"required": True, "tests": ["Clinical physical examination"], "urgency": "Routine"},
                "red_flags": rf_eval["triggers"],
                "safety_gate": {
                    "gate_passed": False,
                    "outcome": ClinicalOutcomeStatus.INSUFFICIENT_INFORMATION.value,
                    "evidence_threshold_met": False,
                    "red_flags_present": rf_eval["triggers"],
                    "hallucination_detected": False,
                    "unsupported_reasons": ["Chief complaint is non-specific or lacks localizing features."],
                    "contradictions_unresolved": []
                },
                "evidence_summary": {
                    "supporting": [],
                    "contradicting": [],
                    "missing": profile.get("missing_information", ["Specific onset and duration", "Localizing details"]),
                    "uncertainty_level": "uncertain"
                },
                "reasoning_trace": ["Insufficient symptom details to safely isolate a primary diagnosis without guessing."],
                "patient_profile": profile,
                "insufficient_information": True,
                "missing_information": profile.get("missing_information", []),
                "supporting_evidence": profile.get("supporting_evidence", []),
                "contradicting_evidence": profile.get("contradicting_evidence", []),
                "contradictions_detected": profile.get("contradictions_detected", []),
                "confidence_score": 0.0,
                "confidence": {
                    "ml_confidence": profile.get("ml_confidence", 0.0),
                    "diagnostic_confidence": "uncertain",
                    "llm_agreement_status": profile.get("llm_agreement_status", "insufficient_data"),
                    "note": profile.get("confidence_note", "Insufficient symptom data.")
                }
            }

        # profile contains:
        # profile["disease_probabilities"] → Top diseases
        differential = profile.get("disease_probabilities", [])
        pred_disease = profile.get("predicted_disease")
        if pred_disease and pred_disease not in ("Unknown", "Insufficient Information"):
            diff_names = [str(d.get("disease", "")).strip().lower() for d in differential]
            if pred_disease.lower() not in diff_names:
                differential.insert(0, {
                    "disease": pred_disease,
                    "probability": profile.get("ml_confidence", 0.75)
                })

        if differential:
            reasoning_trace.append(f"Patient profile built. Top symptom match: {differential[0]['disease']} ({round(differential[0]['probability']*100,1)}% confidence).")
        else:
            differential = [{"disease": profile.get("predicted_disease", "Common Cold"), "probability": 0.5}]

        # -----------------------------
        # 2️⃣ Decision Tree Screening
        # -----------------------------
        screened_diseases = self.triage_tree.screen_diseases(
            profile,
            differential
        )
        reasoning_trace.append(f"Triage tree screened {len(screened_diseases)} differential diagnoses for clinical plausibility.")

        # -----------------------------
        # 3️⃣ Supervisor Ranking (Advisory Validator & Safety Annotator)
        # -----------------------------
        established_primary = {
            "disease": profile.get("predicted_disease"),
            "flag": profile.get("flag", "possible"),
            "probability": profile.get("ml_confidence", 0.50)
        }
        diagnosis = self.supervisor.select_primary(
            screened_diseases,
            established_primary=established_primary
        )
        reasoning_trace.append(f"Supervisor confirmed primary diagnosis: {diagnosis['disease']}.")

        # -----------------------------
        # 4️⃣ Safety Filtering
        # -----------------------------
        diagnosis = self.safety_agent.filter_diagnosis(
            profile,
            diagnosis
        )
        if diagnosis.get("flag"):
            reasoning_trace.append(f"Safety agent adjusted diagnosis ({diagnosis['flag']}): {diagnosis['disease']} — over-diagnosis risk reduced.")
        else:
            reasoning_trace.append(f"Safety agent confirmed diagnosis: {diagnosis['disease']} — no over-diagnosis flags raised.")

        # -----------------------------
        # 5️⃣ Phase 7 Evidence Model & HomeCareScopeGate Arbitration
        # -----------------------------
        evidence = ClinicalEvidence.from_extracted_symptoms(
            extracted=profile.get("structured_symptoms", {}),
            raw_text=patient_data.get("symptoms", ""),
            age=patient_data.get("age"),
            gender=patient_data.get("gender"),
            allergies=patient_data.get("allergies"),
            conditions=patient_data.get("conditions")
        )
        raw_answers = patient_data.get("intake_answers") or patient_data.get("question_answers") or patient_data.get("answers")
        if raw_answers and isinstance(raw_answers, dict):
            evidence = self.adaptive_question_engine.apply_answers(evidence, raw_answers)

        rf_eval = self.red_flag_engine.evaluate(
            raw_text=patient_data.get("symptoms", ""),
            structured_symptoms=profile.get("structured_symptoms", {}),
            measurements=patient_data.get("home_measurements", {}),
            intake_answers=raw_answers if isinstance(raw_answers, dict) else None
        )
        red_flags = rf_eval.get("triggers", [])

        homecare_scope = self.homecare_scope_gate.evaluate_scope(
            candidate_disease=diagnosis.get("disease"),
            evidence=evidence,
            red_flags=red_flags
        )
        reasoning_trace.append(f"Phase 7 HomeCareScopeGate evaluated: {homecare_scope['status']} (Home-care eligible: {homecare_scope['home_care_eligible']}).")

        if homecare_scope.get("home_care_eligible") and homecare_scope.get("condition"):
            scoped_name = homecare_scope["condition"]
            if isinstance(diagnosis, dict):
                diagnosis["disease"] = scoped_name
            
            # Match existing candidate to avoid duplicating (e.g. "Common Cold (Viral Upper Respiratory Infection)" vs "Common Cold")
            matched_existing = False
            for d in screened_diseases:
                d_clean = str(d.get("disease", "")).split("(")[0].strip().lower()
                s_clean = scoped_name.split("(")[0].strip().lower()
                if d_clean == s_clean or d_clean in s_clean or s_clean in d_clean:
                    d["disease"] = scoped_name
                    d["probability"] = max(float(d.get("probability", 0.0)), 0.88)
                    matched_existing = True
                    break
            if not matched_existing:
                screened_diseases.insert(0, {"disease": scoped_name, "probability": 0.88})

        # Sanitize and deduplicate screened_diseases
        deduped_diffs = []
        seen_cand = set()
        for d in screened_diseases:
            cand_name = str(d.get("disease", "")).strip()
            # Clean common bracketed aliases
            base_cand = cand_name.split("(")[0].strip()
            if base_cand.lower() not in seen_cand:
                seen_cand.add(base_cand.lower())
                c_item = dict(d)
                c_item["disease"] = base_cand
        # Sort screened_diseases so primary diagnosis is at the top with highest probability
        primary_name = diagnosis["disease"]
        primary_item = next((d for d in deduped_diffs if d.get("disease", "").lower() == primary_name.lower()), None)
        other_items = [d for d in deduped_diffs if d.get("disease", "").lower() != primary_name.lower()]
        other_items.sort(key=lambda x: float(x.get("probability", 0.0)), reverse=True)
        if primary_item:
            primary_prob = max(float(primary_item.get("probability", 0.85)), 0.85)
            primary_item["probability"] = primary_prob
            screened_diseases = [primary_item] + other_items
        else:
            screened_diseases = [{"disease": primary_name, "probability": 0.88}] + other_items

        # Ensure the profile retains the finalized, filtered diagnosis 
        # so DecisionAgent and RiskAgent operate on the verified condition
        profile["predicted_disease"] = diagnosis["disease"]

        # -----------------------------
        # 6️⃣ Follow-up Questions & Adaptive Question Generation
        # -----------------------------
        follow_up_questions = self.question_agent.generate_questions(
            patient_data.get("symptoms", ""),
            screened_diseases
        )
        adaptive_questions = self.adaptive_question_engine.select_questions(
            evidence=evidence,
            candidate_differentials=screened_diseases
        )

        # -----------------------------
        # 7️⃣ Drug Recommendation
        # -----------------------------
        drug_options = self.drug_agent.get_drugs_for_differential(
            screened_diseases
        )

        ranked_drugs = self.risk_agent.calculate_risk(
            profile,
            drug_options
        )

        # -----------------------------
        # 8️⃣ Final Treatment Decision
        # -----------------------------
        final_decision = self.decision_agent.make_decision(
            profile,
            ranked_drugs
        )
        reasoning_trace.append(f"Treatment decision: {final_decision['recommended_drug']} prescribed for {final_decision['predicted_disease']}. Dosage: {final_decision.get('dosage', 'N/A')}.")

        # -----------------------------
        # 9️⃣ Severity Detection
        # -----------------------------
        severity = self.severity_agent.detect_severity(
            profile
        )
        reasoning_trace.append(f"Triage severity assessed as {severity['level']} (score: {severity['score']}). {len(severity.get('reasons', []))} risk factor(s) identified.")

        # -----------------------------
        # 🔟 Contraindication Check
        # -----------------------------
        safety = self.contra_agent.evaluate(
            profile,
            final_decision,
            severity
        )
        reasoning_trace.append(f"Contraindication check: Safety level = {safety['safety_level']} (risk score: {safety['risk_score']}/100). {len(safety.get('clinical_warnings', []))} warning(s) issued.")

        if "final_recommendation" in safety:
            final_decision["recommended_drug"] = safety["final_recommendation"]

        # -----------------------------
        # 1️⃣1️⃣ Drug Interaction Check
        # -----------------------------
        drug_interactions = self.interaction_agent.check_interactions(
            final_decision,
            profile
        )
        if drug_interactions:
            reasoning_trace.append(f"Drug interaction check: {len(drug_interactions)} interaction(s) detected — review warnings before dispensing.")
        else:
            reasoning_trace.append("Drug interaction check: No significant interactions detected with patient's current conditions/medications.")

        # -----------------------------
        # 1️⃣2️⃣ Supportive Care & Lab Recommendations
        # -----------------------------
        from agents.clinical_reference import get_supportive_care_plan, get_recommended_lab_tests
        
        supportive_plan = get_supportive_care_plan(diagnosis["disease"], patient_data.get("symptoms", ""))
        lab_tests = get_recommended_lab_tests(diagnosis["disease"], patient_data.get("symptoms", ""))

        # -----------------------------
        # 1️⃣3️⃣ Phase 4 Diagnostic Safety Gate Arbitration
        # -----------------------------
        cpr = profile.get("cpr")
        safety_gate_result = self.safety_gate.evaluate_gate(
            proposed_diagnosis=diagnosis,
            differential_diagnoses=profile.get("differential_diagnoses", screened_diseases),
            patient_profile=profile,
            cpr=cpr,
            raw_text=patient_data.get("symptoms", ""),
            intake_answers=patient_data.get("intake_answers", {}),
            reasoning_trace=reasoning_trace
        )

        outcome_status = safety_gate_result["outcome_status"]
        red_flag_data = safety_gate_result["red_flag_data"]
        red_flags = red_flag_data.get("triggers", red_flags)

        # Enforce absolute red-flag triage precedence
        if red_flag_data.get("red_flag_detected") or outcome_status == ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value:
            severity["level"] = "HIGH"
            severity["recommendation"] = red_flag_data.get("emergency_message", "🚨 Emergency red flags detected. Seek immediate medical attention.")
            severity["score"] = max(severity.get("score", 0), 88)
            reasoning_trace.append("Diagnostic Safety Gate: Absolute red-flag precedence enforced (Triage escalated to HIGH).")

        if not homecare_scope["home_care_eligible"] and outcome_status not in [ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value, ClinicalOutcomeStatus.INSUFFICIENT_INFORMATION.value]:
            if homecare_scope["status"] == ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value:
                # Diagnosis is clinically supported, but laboratory blood workup is required
                outcome_status = ClinicalOutcomeStatus.DIAGNOSTIC_ASSESSMENT.value
                suggested = homecare_scope.get("suggested_tests", [])
                lab_tests = {
                    "required": True,
                    "tests": suggested if isinstance(suggested, list) else [suggested],
                    "urgency": "Prompt / Same-day",
                    "rationale": homecare_scope.get("reason", "Diagnostic laboratory testing required to evaluate febrile / systemic presentation.")
                }
            elif homecare_scope["status"] == ScopeStatus.NEEDS_MORE_INFORMATION.value:
                if profile.get("insufficient_information", False):
                    outcome_status = ClinicalOutcomeStatus.NEEDS_MORE_INFORMATION.value
            elif homecare_scope["status"] == ScopeStatus.CLINICIAN_REVIEW.value:
                outcome_status = ClinicalOutcomeStatus.DIAGNOSTIC_ASSESSMENT.value
            elif homecare_scope["status"] == ScopeStatus.URGENT_MEDICAL_EVALUATION.value:
                outcome_status = ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value

        # -----------------------------
        # 1️⃣4️⃣ Phase 5 Treatment Safety Gate Arbitration
        # -----------------------------
        treatment_gate_result = self.treatment_safety_gate.evaluate_treatment_gate(
            diagnostic_outcome=outcome_status,
            proposed_treatment=final_decision,
            patient_profile=profile,
            triage=severity,
            red_flags=red_flags,
            differential_diagnoses=screened_diseases
        )
        treatment_outcome = treatment_gate_result["treatment_outcome"]
        final_treatment = treatment_gate_result["adjusted_treatment"]

        # -----------------------------
        # 1️⃣5️⃣ Rigorous Synchronization of Severity, Risk Score, and Home-Care Eligibility
        # -----------------------------
        is_emergency = (
            outcome_status == ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value
            or treatment_outcome == TreatmentOutcomeStatus.EMERGENCY_ESCALATION.value
            or (isinstance(red_flags, list) and len(red_flags) > 0)
            or homecare_scope.get("status") in [ScopeStatus.URGENT_MEDICAL_EVALUATION.value, ScopeStatus.EMERGENCY_ESCALATION.value]
        )

        if is_emergency:
            severity["level"] = "HIGH"
            severity["score"] = max(severity.get("score", 0), 88)
            severity["recommendation"] = "🚨 Critical clinical escalation: Immediate in-person emergency hospital evaluation indicated."
            if "Emergency escalation safety gate triggered" not in severity.setdefault("reasons", []):
                severity["reasons"].append("Emergency escalation safety gate triggered")
            outcome_status = ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value
            treatment_outcome = TreatmentOutcomeStatus.EMERGENCY_ESCALATION.value
            if isinstance(final_treatment, dict):
                final_treatment["recommended_drug"] = "Emergency Medical Evaluation Required — Medication Withheld"
                final_treatment["dosage"] = "N/A — Immediate hospital transport indicated"
                final_treatment["duration"] = "Immediate: Dial 108 / 911 / 112 or present to nearest emergency department"
                final_treatment["symptom_targeted_medications"] = []

        # Strict alignment of Home Care recommendation: only if strictly LOW and eligible
        is_safe_for_homecare = (
            not is_emergency
            and severity.get("level") == "LOW"
            and homecare_scope.get("home_care_eligible", False) is True
            and outcome_status == ClinicalOutcomeStatus.DIAGNOSTIC_ASSESSMENT.value
            and treatment_outcome == TreatmentOutcomeStatus.TREATMENT_GUIDANCE_ALLOWED.value
        )

        if not is_safe_for_homecare:
            if severity.get("level") == "HIGH" or is_emergency:
                severity["level"] = "HIGH"
                severity["score"] = max(severity.get("score", 0), 88)
                severity["recommendation"] = "🚨 Immediate in-person medical evaluation required — self-care contraindicated."
            elif severity.get("level") == "MODERATE":
                severity["recommendation"] = "⚠️ Medical consultation advised within 24–48 hours for clinical evaluation."
            else:
                severity["recommendation"] = "ℹ️ Medical consultation recommended for clinical evaluation."
        else:
            severity["recommendation"] = "✅ Home care possible with close symptom monitoring."

        # -----------------------------
        # 1️⃣6️⃣ Freeze Medication Duration Rule by Severity
        # -----------------------------
        if is_emergency:
            if isinstance(final_treatment, dict):
                final_treatment["duration"] = "Immediate: Emergency evaluation indicated"
        else:
            sev_level = severity.get("level", "LOW")
            if isinstance(final_treatment, dict):
                if sev_level == "LOW":
                    final_treatment["duration"] = "1–2 days (If symptoms persist, consult a doctor immediately)"
                elif sev_level == "MODERATE":
                    final_treatment["duration"] = "2–3 days (If symptoms persist, consult a doctor immediately)"
                elif sev_level == "HIGH":
                    final_treatment["duration"] = "Immediate clinical evaluation required"

        # -----------------------------
        # 1️⃣7️⃣ Blood Test Recommendation Engine & Febrile / High-Risk Presentation Protocol
        # -----------------------------
        blood_test_conditions = [
            "Viral Fever", "Bacterial Fever", "Dengue", "Dengue Fever", "Malaria", "Typhoid", 
            "Typhoid Fever", "Bacterial Infection", "Urinary Tract Infection", 
            "Pneumonia", "Anemia", "Jaundice", "Hepatitis", "Acute Febrile Illness", "Normal Fever"
        ]
        all_candidate_names = [diagnosis.get("disease", "")] + [d.get("disease", "") for d in screened_diseases]
        matched_blood_conditions = [c for c in all_candidate_names if any(b.lower() in str(c).lower() for b in blood_test_conditions)]
        
        raw_symptoms_lower = str(patient_data.get("symptoms", "")).lower()
        has_fever_symptom = bool(
            profile.get("structured_symptoms", {}).get("fever")
            or profile.get("structured_symptoms", {}).get("subjective_fever")
            or any(w in raw_symptoms_lower for w in ["fever", "temperature", "chills", "pyrexia", "feel hot", "body hot"])
        )
        
        FEBRILE_AND_HIGH_RISK_SET = {
            "viral fever", "bacterial fever", "typhoid fever", "typhoid",
            "dengue fever", "dengue", "malaria", "pneumonia", "sepsis",
            "acute febrile illness", "normal fever", "systemic inflammatory syndrome"
        }
        
        primary_disease_lower = str(diagnosis.get("disease", "")).lower()
        has_severe_fever = has_fever_symptom and any(w in raw_symptoms_lower for w in ["severe", "high", "constant", "vomit", "vomiting", "shivering", "rigors", "extreme"])
        is_febrile_or_high_risk = (
            any(fh in primary_disease_lower for fh in FEBRILE_AND_HIGH_RISK_SET)
            or bool(profile.get("is_febrile_or_high_risk"))
            or (has_fever_symptom and bool(matched_blood_conditions))
            or has_severe_fever
        )
        
        # Clean any legacy "Normal Fever" label from differential candidates
        for d in screened_diseases:
            if str(d.get("disease", "")).lower() == "normal fever":
                d["disease"] = "Acute Febrile Illness"
                if "condition" in d:
                    d["condition"] = "Acute Febrile Illness"

        if matched_blood_conditions or is_febrile_or_high_risk:
            specific_tests = ["Complete Blood Count (CBC) with Platelets"]
            candidates_to_check = matched_blood_conditions if matched_blood_conditions else [diagnosis.get("disease", "Viral Fever")]
            for mc in candidates_to_check:
                mc_lower = str(mc).lower()
                if ("dengue" in mc_lower or is_febrile_or_high_risk) and "Dengue NS1 Antigen & IgM/IgG" not in specific_tests:
                    specific_tests.append("Dengue NS1 Antigen & IgM/IgG")
                if ("malaria" in mc_lower or is_febrile_or_high_risk) and "Peripheral Blood Smear for Malaria (RDT)" not in specific_tests:
                    specific_tests.append("Peripheral Blood Smear for Malaria (RDT)")
                if ("typhoid" in mc_lower or is_febrile_or_high_risk) and "Widal / Typhidot Test (Blood Culture)" not in specific_tests:
                    specific_tests.append("Widal / Typhidot Test (Blood Culture)")
                if "bacterial" in mc_lower and "Serum C-Reactive Protein (CRP) / ESR" not in specific_tests:
                    specific_tests.append("Serum C-Reactive Protein (CRP) / ESR")
                if "anemia" in mc_lower and "Serum Ferritin & Iron Profile" not in specific_tests:
                    specific_tests.append("Serum Ferritin & Iron Profile")
                if "urinary" in mc_lower and "Urinalysis (Routine & Microscopic)" not in specific_tests:
                    specific_tests.append("Urinalysis (Routine & Microscopic)")
            
            lab_tests = {
                "required": True,
                "tests": specific_tests,
                "urgency": "Prompt / Same-day",
                "rationale": "Clinical safety protocol: Laboratory blood testing (CBC, Dengue NS1, Typhoid, Malaria) is required to determine exact etiology before initiating targeted medications."
            }

        # Protocolize Primary Clinical Diagnosis for Febrile / High-Risk Presentations:
        # A single disease label is withheld; display severity and mandate hospital/clinic consultation for symptom-directed medications.
        if is_febrile_or_high_risk:
            severity_level = severity.get("level", "MODERATE")
            primary_display = f"Acute Febrile Presentation ({severity_level} Severity)"
            
            diagnosis = dict(diagnosis)
            diagnosis["original_candidate"] = diagnosis.get("disease")
            diagnosis["disease"] = primary_display
            diagnosis["display_title"] = "Acute Febrile Presentation"
            diagnosis["severity_level"] = severity_level
            diagnosis["is_febrile_or_high_risk"] = True
            diagnosis["requires_hospital_visit"] = True
            diagnosis["hospital_recommendation"] = "Consult a physician or visit a hospital/clinic for physical examination, lab workup, and symptom-directed prescription medications."
            diagnosis["requires_blood_test"] = True
            diagnosis["blood_test_recommendation"] = "Undergo diagnostic blood testing (CBC with Platelets, Dengue NS1, Typhoid, Malaria) to identify the specific cause."

            if isinstance(final_treatment, dict):
                final_treatment["predicted_disease"] = primary_display
                final_treatment["is_febrile_or_high_risk"] = True
                final_treatment["original_candidate"] = diagnosis.get("original_candidate")
                final_treatment["recommended_drug"] = "Prescription Medications to be Prescribed by Attending Physician"
                final_treatment["dosage"] = "Take diagnostic blood tests and consult a doctor for tailored prescription"
                final_treatment["when_to_seek_care"] = (
                    "Visit the nearest clinic or hospital for clinical evaluation, diagnostic blood tests, "
                    "and symptom-directed medications. Seek emergency medical care immediately if experiencing "
                    "high fever > 103°F, persistent vomiting, severe abdominal pain, difficulty breathing, rash, or bleeding."
                )
                final_treatment["treatment_plan"] = [
                    "1️⃣ Hospital / Clinic Visit: Consult a physician for clinical examination and symptom-directed prescription medications.",
                    "2️⃣ Diagnostic Blood Tests: Complete recommended blood tests (CBC with Platelets, Dengue NS1, Widal/Typhidot, Malaria Smear) at a certified diagnostic laboratory.",
                    "3️⃣ Supportive Care: Maintain adequate oral fluid hydration (water, ORS, coconut water) and restful recovery.",
                    "4️⃣ Red Flag Vigilance: Seek emergency care immediately if high fever persists > 3 days, breathlessness, abdominal pain, or abnormal bleeding develops."
                ]

            # Populate differential candidates with possibilities (Viral Fever, Dengue, Typhoid, Malaria, etc.)
            existing_diff_names = {d.get("disease", "").lower() for d in screened_diseases}
            standard_febrile_diffs = [
                {"disease": "Viral Fever", "probability": 0.45},
                {"disease": "Dengue Fever", "probability": 0.25},
                {"disease": "Typhoid Fever", "probability": 0.18},
                {"disease": "Malaria", "probability": 0.12},
            ]
            for sfd in standard_febrile_diffs:
                if sfd["disease"].lower() not in existing_diff_names and len(screened_diseases) < 5:
                    screened_diseases.append({
                        "disease": sfd["disease"],
                        "condition": sfd["disease"],
                        "probability": sfd["probability"],
                        "evidence_score": sfd["probability"],
                        "rank": len(screened_diseases) + 1,
                        "certainty": "possible",
                        "status": "possible",
                        "supporting_findings": ["Fever presentation", "Systemic symptoms"],
                        "contradictory_findings": [],
                        "missing_information": ["Confirmatory diagnostic blood test (CBC, Serology, Smear)"],
                        "reasoning_summary": "Diagnostic possibility under active investigation via differential diagnostic laboratory testing."
                    })

        # Attach multi-symptom pharmacotherapy regimen covering ALL patient complaints
        multi_symptom_meds = build_multi_symptom_regimen(
            patient_data=patient_data,
            structured_symptoms=profile.get("structured_symptoms", {}),
            primary_disease=diagnosis.get("disease", ""),
            allergies=patient_data.get("allergies", ""),
            conditions=patient_data.get("conditions", "")
        )
        if isinstance(final_treatment, dict):
            final_treatment["symptom_targeted_medications"] = multi_symptom_meds
            final_treatment["recommended_lab_tests"] = lab_tests
            
            if multi_symptom_meds and outcome_status not in [ClinicalOutcomeStatus.INSUFFICIENT_INFORMATION.value, ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value] and treatment_outcome != TreatmentOutcomeStatus.EMERGENCY_ESCALATION.value and not is_emergency:
                treatment_outcome = TreatmentOutcomeStatus.TREATMENT_GUIDANCE_ALLOWED.value
                if "treatment_safety" in final_treatment and isinstance(final_treatment["treatment_safety"], dict):
                    final_treatment["treatment_safety"]["gate_passed"] = True

                if len(multi_symptom_meds) >= 2:
                    drug_names = [m["drug"].split("(")[0].strip() for m in multi_symptom_meds]
                    final_treatment["recommended_drug"] = " + ".join(drug_names)
                    final_treatment["dosage"] = " | ".join([f"{m['symptom'].split('&')[0].strip()}: {m['dosage'].split(';')[0].strip()}" for m in multi_symptom_meds])
                elif len(multi_symptom_meds) == 1:
                    final_treatment["recommended_drug"] = multi_symptom_meds[0]["drug"]
                    final_treatment["dosage"] = multi_symptom_meds[0]["dosage"]

        profile["age"] = patient_data.get("age")
        reasoning_trace.append(f"Phase 5 Treatment Safety Gate outcome: {treatment_outcome} (Gate passed: {treatment_gate_result['treatment_safety']['gate_passed']}).")

        # -----------------------------
        # 1️⃣8️⃣ Final Structured Response
        # -----------------------------
        # Calculate true confidence score based on ML probability, diagnostic agreement, and evidentiary backing
        top_prob = 0.85
        if screened_diseases and isinstance(screened_diseases[0], dict):
            top_prob = float(screened_diseases[0].get("probability", 0.85))
        elif profile.get("ml_confidence"):
            top_prob = float(profile.get("ml_confidence", 0.85))

        diag_level = str(profile.get("diagnostic_confidence", "high")).lower()
        if outcome_status == ClinicalOutcomeStatus.INSUFFICIENT_INFORMATION.value:
            calculated_confidence = 0.25
        elif diag_level == "high":
            calculated_confidence = max(round(top_prob, 2), 0.88)
        elif diag_level == "moderate":
            calculated_confidence = min(max(round(top_prob, 2), 0.65), 0.84)
        elif diag_level in ("uncertain", "low"):
            calculated_confidence = min(round(top_prob, 2), 0.45)
        else:
            calculated_confidence = round(top_prob, 2)

        return {
            "outcome_status": outcome_status,
            "treatment_outcome": treatment_outcome,
            "homecare_scope": homecare_scope,
            "primary_diagnosis": diagnosis,
            "differential_diagnoses": screened_diseases[:5],
            "follow_up_questions": follow_up_questions,
            "adaptive_questions": adaptive_questions,
            "clinical_evidence": {
                "positive": evidence.positive_findings_list(),
                "negative": evidence.negative_findings_list(),
                "severity": evidence.severity,
                "duration_days": evidence.duration_days
            },
            "treatment": final_treatment,
            "treatment_safety": treatment_gate_result["treatment_safety"],
            "treatment_options": treatment_gate_result["treatment_options"],
            "clinician_required": treatment_gate_result["clinician_required"],
            "triage": severity,
            "drug_safety": safety,
            "drug_interactions": drug_interactions,
            "supportive_care": supportive_plan,
            "diagnostic_tests": lab_tests,
            "red_flags": red_flags,
            "safety_gate": safety_gate_result.get("safety_gate", {}),
            "evidence_summary": safety_gate_result.get("evidence_summary", {
                "supporting": profile.get("supporting_evidence", []),
                "contradicting": profile.get("contradicting_evidence", []),
                "missing": profile.get("missing_information", []),
                "uncertainty_level": profile.get("diagnostic_confidence", "moderate")
            }),
            "reasoning_trace": reasoning_trace,
            "patient_profile": profile,
            "insufficient_information": outcome_status == ClinicalOutcomeStatus.INSUFFICIENT_INFORMATION.value,
            "supporting_evidence": profile.get("supporting_evidence", []),
            "contradicting_evidence": profile.get("contradicting_evidence", []),
            "missing_information": profile.get("missing_information", []),
            "contradictions_detected": profile.get("contradictions_detected", False),
            "confidence_score": calculated_confidence,
            "confidence": {
                "score": calculated_confidence,
                "level": "high" if calculated_confidence >= 0.7 else "moderate" if calculated_confidence >= 0.4 else "uncertain",
                "diagnostic_confidence": "high" if calculated_confidence >= 0.7 else "moderate" if calculated_confidence >= 0.4 else "uncertain",
                "llm_agreement_status": profile.get("llm_agreement_status", "not_evaluated"),
                "note": profile.get("confidence_note", "")
            }
        }