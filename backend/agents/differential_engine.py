"""
DifferentialEngine — Phase 3 Domain-General Clinical Differential & Reasoning Engine.

Core Responsibilities:
1. Builds structured Clinical Problem Representation (CPR) from patient inputs, vitals, triggers, and denials.
2. Identifies and reconciles clinical contradictions with complete audit preservation.
3. Generates domain-general candidate conditions across all supported clinical domains.
4. Evaluates evidence per candidate (supporting findings, contradictory findings, absent expected findings,
   temporal compatibility, severity compatibility, risk factors, red flags, missing information) with provenance.
5. Scores and ranks differential without anchoring to ML or LLM predictions.
6. Evaluates Information Sufficiency as a first-class outcome.
"""

from typing import Dict, Any, List, Optional, Tuple
import re


class EvidenceFinding:
    """Represents a single clinical finding with provenance."""
    def __init__(
        self,
        finding: str,
        source: str = "patient_report",
        status: str = "positive",  # positive, negative, objective_measurement, contradiction
        value: Any = None,
        notes: str = ""
    ):
        self.finding = finding
        self.source = source
        self.status = status
        self.value = value
        self.notes = notes

    def to_dict(self) -> Dict[str, Any]:
        d = {
            "finding": self.finding,
            "source": self.source,
            "status": self.status
        }
        if self.value is not None:
            d["value"] = self.value
        if self.notes:
            d["notes"] = self.notes
        return d


class ConditionClinicalProfile:
    """Domain-general clinical knowledge profile for a disease entity."""
    def __init__(
        self,
        name: str,
        domain: str,
        cardinal_findings: List[str],
        supporting_findings: List[str],
        contradicting_findings: List[str],
        expected_negatives: Optional[List[str]] = None,
        temporal_match: Optional[Dict[str, Any]] = None,
        triggers: Optional[List[str]] = None,
        locations: Optional[List[str]] = None,
        risk_factors: Optional[List[str]] = None,
        red_flags: Optional[List[str]] = None,
        discriminating_questions: Optional[List[str]] = None,
        missing_data_templates: Optional[List[str]] = None
    ):
        self.name = name
        self.domain = domain
        self.cardinal_findings = cardinal_findings
        self.supporting_findings = supporting_findings
        self.contradicting_findings = contradicting_findings
        self.expected_negatives = expected_negatives or []
        self.temporal_match = temporal_match or {}
        self.triggers = triggers or []
        self.locations = locations or []
        self.risk_factors = risk_factors or []
        self.red_flags = red_flags or []
        self.discriminating_questions = discriminating_questions or []
        self.missing_data_templates = missing_data_templates or []


class ClinicalProblemRepresentation:
    """Rich structured internal representation of the patient case."""
    def __init__(self):
        self.positive_findings: List[EvidenceFinding] = []
        self.negative_findings: List[EvidenceFinding] = []
        self.objective_measurements: List[EvidenceFinding] = []
        self.contradictions_detected: List[Dict[str, Any]] = []
        self.temporal: Dict[str, Any] = {
            "onset": "unknown",
            "duration_days": None,
            "progression": "unknown",
            "pattern": "unknown"
        }
        self.triggers: List[str] = []
        self.anatomical_locations: List[str] = []
        self.demographics: Dict[str, Any] = {}
        self.risk_factors: List[str] = []
        self.red_flags: List[Dict[str, Any]] = []
        self.raw_text: str = ""
        self.is_insufficient: bool = False
        self.insufficiency_reasons: List[str] = []


class DifferentialEngine:
    """Domain-General Clinical Differential & Reasoning Engine."""

    def __init__(self):
        self.knowledge_base = self._build_knowledge_base()

    def _build_knowledge_base(self) -> Dict[str, ConditionClinicalProfile]:
        """Constructs domain-general structured evidence profiles."""
        profiles = [
            # ─── RESPIRATORY ───────────────────────────────────────────────
            ConditionClinicalProfile(
                name="Acute Upper Respiratory Infection",
                domain="respiratory",
                cardinal_findings=["cough", "runny_nose", "sore_throat"],
                supporting_findings=["fever", "subjective_fever", "fatigue", "headache", "sneezing", "body_pain"],
                contradicting_findings=["dysuria", "watery_diarrhea", "jaundice", "blood_in_stool"],
                expected_negatives=["breathing_difficulty", "chest_pain", "wheezing"],
                temporal_match={"onset": ["acute", "sudden"], "typical_duration_days": (1, 10)},
                triggers=["dust", "cold_air", "weather_change"],
                locations=["throat", "nose", "sinus"],
                discriminating_questions=[
                    "Is your cough dry or producing colored mucus/phlegm?",
                    "Are you experiencing any shortness of breath or chest tightness?"
                ],
                missing_data_templates=["Exact duration of symptoms", "Presence of chest tightness or breathlessness"]
            ),
            ConditionClinicalProfile(
                name="Common Cold",
                domain="respiratory",
                cardinal_findings=["runny_nose", "sneezing", "sore_throat", "cough"],
                supporting_findings=["subjective_fever", "mild_fever", "headache", "fatigue"],
                contradicting_findings=["high_fever", "breathing_difficulty", "chest_pain", "severe_joint_pain"],
                expected_negatives=["breathing_difficulty", "chest_pain", "vomiting"],
                temporal_match={"onset": ["gradual", "acute"], "typical_duration_days": (1, 7)},
                triggers=["dust", "cold_exposure"],
                locations=["nose", "throat"],
                discriminating_questions=["Do you have any facial pain, ear pain, or colored mucus?"]
            ),
            ConditionClinicalProfile(
                name="Acute Bronchitis",
                domain="respiratory",
                cardinal_findings=["cough", "chest_congestion"],
                supporting_findings=["fever", "sore_throat", "fatigue", "wheezing", "sputum"],
                contradicting_findings=["dysuria", "abdominal_cramps", "rash"],
                expected_negatives=["severe_hypoxia", "hemoptysis"],
                temporal_match={"onset": ["acute"], "typical_duration_days": (5, 21)},
                locations=["chest", "airways"],
                discriminating_questions=["How many days has the cough lasted, and are you bringing up green or yellow phlegm?"]
            ),
            ConditionClinicalProfile(
                name="Pneumonia",
                domain="respiratory",
                cardinal_findings=["breathing_difficulty"],
                supporting_findings=["cough", "fever", "chills", "chest_pain", "fatigue", "sweating", "confusion", "body_pain"],
                contradicting_findings=["isolated_runny_nose_without_cough", "dysuria_without_fever"],
                expected_negatives=[],
                temporal_match={"onset": ["acute", "subacute"], "typical_duration_days": (2, 14)},
                locations=["chest", "lungs"],
                red_flags=["SpO2 < 93%", "Severe shortness of breath", "Confusion in elderly", "High fever with rigors"],
                discriminating_questions=[
                    "Are you experiencing shortness of breath or pain when taking a deep breath?",
                    "Have you measured your oxygen level (SpO2) with a pulse oximeter?"
                ],
                missing_data_templates=["Oxygen saturation (SpO2) reading", "Chest X-ray confirmation", "Presence of pleuritic chest pain"]
            ),
            ConditionClinicalProfile(
                name="Asthma",
                domain="respiratory",
                cardinal_findings=["wheezing", "breathing_difficulty", "chest_tightness"],
                supporting_findings=["cough", "nocturnal_cough", "allergic_rhinitis", "sneezing"],
                contradicting_findings=["high_fever", "purulent_sputum", "dysuria"],
                expected_negatives=["fever"],
                temporal_match={"onset": ["episodic", "sudden"], "pattern": "intermittent"},
                triggers=["dust", "cold_air", "exercise", "smoke", "allergens"],
                locations=["chest", "airways"],
                discriminating_questions=["Is the breathing difficulty triggered by dust, cold air, exercise, or worse at night?"]
            ),
            ConditionClinicalProfile(
                name="Sinusitis",
                domain="ent",
                cardinal_findings=["facial_pressure", "nasal_congestion"],
                supporting_findings=["runny_nose", "post_nasal_drip", "headache", "fever", "cough", "tooth_pain"],
                contradicting_findings=["dysuria", "diarrhea", "joint_swelling"],
                expected_negatives=["breathing_difficulty", "chest_pain"],
                temporal_match={"onset": ["subacute", "gradual"], "typical_duration_days": (7, 28)},
                locations=["face", "forehead", "cheeks"],
                discriminating_questions=["Do you have tenderness over your forehead or cheekbones when pressing or bending forward?"]
            ),
            ConditionClinicalProfile(
                name="Ear Infection",
                domain="ent",
                cardinal_findings=["ear_pain", "reduced_hearing"],
                supporting_findings=["ear_discharge", "fever", "ear_fullness", "tinnitus", "mastoid_tenderness"],
                contradicting_findings=["dysuria", "diarrhea", "rash"],
                expected_negatives=["facial_droop", "confusion"],
                temporal_match={"onset": ["acute"]},
                locations=["ear", "ear_canal"],
                discriminating_questions=["Do you have throbbing pain in your ear or yellow discharge from the ear canal?"]
            ),
            ConditionClinicalProfile(
                name="Tonsillitis",
                domain="ent",
                cardinal_findings=["sore_throat", "swollen_tonsils", "painful_swallowing"],
                supporting_findings=["fever", "tonsillar_exudate", "cervical_lymphadenopathy", "bad_breath", "voice_change"],
                contradicting_findings=["dysuria", "diarrhea", "joint_swelling"],
                expected_negatives=["breathing_difficulty", "stridor"],
                temporal_match={"onset": ["acute"]},
                locations=["throat", "tonsils"],
                discriminating_questions=["Are your tonsils visibly red, swollen, or covered with white spots or patches?"]
            ),

            # ─── INFECTIOUS / FEBRILE ──────────────────────────────────────
            ConditionClinicalProfile(
                name="Viral Fever",
                domain="infectious_febrile",
                cardinal_findings=["fever", "body_pain"],
                supporting_findings=["headache", "chills", "fatigue", "weakness", "loss_of_appetite", "sore_throat", "cough"],
                contradicting_findings=["dysuria", "burning_urination", "focal_abdominal_tenderness"],
                expected_negatives=["bleeding", "severe_hypoxia", "petechiae"],
                temporal_match={"onset": ["acute"], "typical_duration_days": (1, 5)},
                locations=["generalized", "body"],
                discriminating_questions=[
                    "What is your highest measured body temperature, and do you have shivering chills?",
                    "Have you noticed any skin rashes or bleeding spots?"
                ],
                missing_data_templates=["Exact thermometer temperature reading", "Duration of fever in days"]
            ),
            ConditionClinicalProfile(
                name="Dengue Fever",
                domain="infectious_febrile",
                cardinal_findings=["fever", "retro_orbital_pain", "joint_pain", "rash", "bleeding"],
                supporting_findings=["severe_myalgia", "headache", "chills", "vomiting", "fatigue", "body_pain"],
                contradicting_findings=["cough_with_colored_sputum", "dysuria", "isolated_runny_nose"],
                expected_negatives=[],
                temporal_match={"onset": ["sudden", "acute"], "typical_duration_days": (2, 7)},
                locations=["behind_eyes", "joints", "skin", "body"],
                red_flags=["Bleeding gums or nosebleeds", "Petechiae/purpura", "Persistent severe abdominal pain", "Platelet drop"],
                discriminating_questions=[
                    "Do you have intense pain behind your eyes or severe aching in your bones/joints?",
                    "Have you noticed any tiny red spots on your skin, bleeding gums, or dark stool?"
                ],
                missing_data_templates=["Complete Blood Count (CBC) with Platelet count", "Dengue NS1 Antigen / IgM test"]
            ),
            ConditionClinicalProfile(
                name="Malaria",
                domain="infectious_febrile",
                cardinal_findings=["fever", "chills", "sweating"],
                supporting_findings=["rigors", "headache", "fatigue", "body_pain", "nausea", "vomiting"],
                contradicting_findings=["runny_nose", "sneezing", "isolated_facial_pressure"],
                expected_negatives=[],
                temporal_match={"onset": ["acute", "paroxysmal"], "pattern": "cyclical"},
                locations=["generalized"],
                red_flags=["Altered consciousness/confusion", "Severe jaundice", "High-grade continuous hyperpyrexia"],
                discriminating_questions=["Does the fever occur in cyclical shivering and sweating spikes?"]
            ),
            ConditionClinicalProfile(
                name="Typhoid Fever",
                domain="infectious_febrile",
                cardinal_findings=["fever", "abdominal_pain", "headache"],
                supporting_findings=["fatigue", "constipation", "diarrhea", "loss_of_appetite", "chills", "weakness"],
                contradicting_findings=["runny_nose", "sneezing", "wheezing"],
                expected_negatives=[],
                temporal_match={"onset": ["step_ladder", "gradual"], "typical_duration_days": (5, 21)},
                locations=["abdomen", "generalized"],
                discriminating_questions=["Has the fever been steadily climbing over several days with stomach discomfort?"]
            ),

            # ─── GASTROINTESTINAL ──────────────────────────────────────────
            ConditionClinicalProfile(
                name="Acid Reflux",
                domain="gastrointestinal",
                cardinal_findings=["heartburn", "acid_regurgitation"],
                supporting_findings=["dyspepsia", "burping", "sour_taste", "epigastric_burning", "bloating", "chest_discomfort"],
                contradicting_findings=["high_fever", "chills", "dysuria", "watery_diarrhea"],
                expected_negatives=["fever", "vomiting_blood", "weight_loss"],
                temporal_match={"onset": ["postprandial", "episodic", "recurrent"]},
                triggers=["spicy_food", "heavy_meals", "lying_down", "coffee", "citrus"],
                locations=["upper_stomach", "retrosternal", "throat"],
                discriminating_questions=[
                    "Does the burning sensation worsen after spicy/fatty meals or when lying flat?",
                    "Do you notice a sour or acidic liquid rising into your throat?"
                ]
            ),
            ConditionClinicalProfile(
                name="Gastritis",
                domain="gastrointestinal",
                cardinal_findings=["abdominal_pain", "epigastric_burning"],
                supporting_findings=["nausea", "vomiting", "bloating", "loss_of_appetite", "dyspepsia", "burping"],
                contradicting_findings=["dysuria", "cough", "runny_nose"],
                expected_negatives=["high_fever", "black_tarry_stools"],
                temporal_match={"onset": ["acute", "subacute"]},
                triggers=["spicy_food", "nsaid_use", "fasting", "alcohol"],
                locations=["epigastric", "upper_abdomen"],
                discriminating_questions=["Where in your stomach is the pain, and is it relieved or aggravated by food?"]
            ),
            ConditionClinicalProfile(
                name="Gastroenteritis",
                domain="gastrointestinal",
                cardinal_findings=["diarrhea", "vomiting", "abdominal_cramps"],
                supporting_findings=["nausea", "fever", "fatigue", "loss_of_appetite", "weakness"],
                contradicting_findings=["dysuria", "cough", "chest_pain"],
                expected_negatives=["bloody_stool"],
                temporal_match={"onset": ["acute", "sudden"], "typical_duration_days": (1, 5)},
                triggers=["contaminated_food", "outside_food"],
                locations=["abdomen", "bowels"],
                red_flags=["Severe dehydration (inability to keep liquids down)", "Blood in stool", "High fever > 39°C"],
                discriminating_questions=["How many loose stools or vomiting episodes have you had in the last 24 hours?"]
            ),
            ConditionClinicalProfile(
                name="Constipation",
                domain="gastrointestinal",
                cardinal_findings=["constipation", "hard_stool"],
                supporting_findings=["bloating", "abdominal_discomfort", "straining", "gas"],
                contradicting_findings=["diarrhea", "frequent_loose_motions"],
                expected_negatives=["fever", "rectal_bleeding", "vomiting"],
                temporal_match={"onset": ["gradual", "chronic"]},
                triggers=["low_fiber", "dehydration", "sedentary"],
                locations=["lower_abdomen", "rectum"],
                discriminating_questions=["How many days has it been since your last normal bowel movement?"]
            ),

            # ─── NEUROLOGICAL & HEADACHE ───────────────────────────────────
            ConditionClinicalProfile(
                name="Migraine",
                domain="neurological",
                cardinal_findings=["headache", "unilateral_headache"],
                supporting_findings=["nausea", "photophobia", "phonophobia", "vomiting", "dizziness", "visual_aura"],
                contradicting_findings=["high_fever_with_rigors", "dysuria", "cough"],
                expected_negatives=["fever", "neck_stiffness", "focal_weakness"],
                temporal_match={"onset": ["episodic", "sudden_or_gradual"], "typical_duration_hours": (4, 72)},
                triggers=["stress", "lack_of_sleep", "bright_light", "loud_noise", "hormonal"],
                locations=["temple", "one_sided_head", "forehead"],
                discriminating_questions=[
                    "Is the headache throbbing or pulsating on one side of your head?",
                    "Are you sensitive to light or sound, or experiencing nausea?"
                ]
            ),
            ConditionClinicalProfile(
                name="Tension Headache",
                domain="neurological",
                cardinal_findings=["headache"],
                supporting_findings=["neck_stiffness", "scalp_tenderness", "fatigue", "stress"],
                contradicting_findings=["nausea_and_vomiting", "photophobia", "fever"],
                expected_negatives=["fever", "vomiting", "aura"],
                temporal_match={"onset": ["gradual", "constant"], "pattern": "tight_band"},
                triggers=["stress", "screen_time", "poor_posture", "fatigue"],
                locations=["forehead", "bilateral_temples", "back_of_head"],
                discriminating_questions=["Does the head pain feel like a tight band pressing around your entire forehead?"]
            ),
            ConditionClinicalProfile(
                name="Cluster Headache",
                domain="neurological",
                cardinal_findings=["retro_orbital_pain", "headache"],
                supporting_findings=["facial_sweating", "eyelid_droop", "restlessness"],
                contradicting_findings=["nausea", "photophobia", "bilateral_headache", "fever"],
                expected_negatives=["nausea", "photophobia", "fever"],
                temporal_match={"onset": ["sudden"], "typical_duration_hours": (0.5, 3)},
                locations=["behind_eye", "temple"],
                discriminating_questions=["Is the pain piercing behind one eye with eye redness or tearing?"]
            ),
            ConditionClinicalProfile(
                name="Sinus Headache",
                domain="ent",
                cardinal_findings=["headache", "facial_pressure", "nasal_congestion"],
                supporting_findings=["runny_nose", "post_nasal_drip", "forehead_pain", "fever"],
                contradicting_findings=["isolated_occipital_pain_without_nasal_signs", "dysuria"],
                expected_negatives=["nausea", "photophobia"],
                temporal_match={"onset": ["subacute"]},
                locations=["forehead", "maxillary", "cheeks"],
                discriminating_questions=["Is the facial pressure worse when bending your head forward?"]
            ),
            ConditionClinicalProfile(
                name="Vertigo",
                domain="neurological",
                cardinal_findings=["dizziness"],
                supporting_findings=["nausea", "loss_of_balance", "vomiting", "tinnitus", "ear_fullness"],
                contradicting_findings=["isolated_cough", "dysuria", "joint_swelling"],
                expected_negatives=["limb_weakness", "slurred_speech", "facial_droop"],
                temporal_match={"onset": ["sudden", "episodic", "positional"]},
                triggers=["head_movement", "rolling_in_bed", "standing_quickly"],
                locations=["head", "inner_ear"],
                red_flags=["Sudden limb weakness or numbness", "Slurred speech", "Inability to walk or stand"],
                discriminating_questions=["Does the room feel like it is spinning around you when turning your head?"]
            ),

            # ─── CARDIOVASCULAR & CHEST ────────────────────────────────────
            ConditionClinicalProfile(
                name="Costochondritis",
                domain="musculoskeletal_chest",
                cardinal_findings=["chest_pain"],
                supporting_findings=["rib_pain", "pain_worse_with_deep_breath", "pain_worse_with_movement", "localized_chest_pain"],
                contradicting_findings=["dysuria", "diarrhea", "productive_cough"],
                expected_negatives=["fever", "diaphoresis", "radiation_to_jaw_arm"],
                temporal_match={"onset": ["acute", "subacute"], "pattern": "sharp_localized"},
                triggers=["pressing_on_ribs", "deep_breathing", "twisting", "coughing"],
                locations=["sternum", "rib_cartilage", "left_chest_wall"],
                discriminating_questions=[
                    "Is the chest pain directly reproducible or tender when you press on your ribs or breastbone?",
                    "Does the discomfort get worse when taking a deep breath or twisting your torso?"
                ]
            ),
            ConditionClinicalProfile(
                name="Hypertension",
                domain="cardiovascular",
                cardinal_findings=["elevated_blood_pressure"],
                supporting_findings=["headache", "dizziness", "palpitations", "visual_blurring"],
                contradicting_findings=["fever", "cough", "diarrhea"],
                expected_negatives=["fever"],
                temporal_match={"onset": ["gradual", "asymptomatic", "chronic"]},
                locations=["blood_pressure", "head"],
                red_flags=["BP > 180/120 with severe headache, chest pain, or neurological symptoms (Hypertensive Crisis)"],
                discriminating_questions=["Was this blood pressure reading confirmed after 5 minutes of quiet rest?"]
            ),

            # ─── UROLOGICAL ────────────────────────────────────────────────
            ConditionClinicalProfile(
                name="UTI",
                domain="urological",
                cardinal_findings=["dysuria", "urinary_frequency"],
                supporting_findings=["urinary_urgency", "lower_abdominal_pain", "cloudy_urine", "fever", "nocturia"],
                contradicting_findings=["isolated_cough_and_cold", "wheezing", "rhinorrhea"],
                expected_negatives=["wheezing", "rhinorrhea"],
                temporal_match={"onset": ["acute"], "typical_duration_days": (1, 7)},
                locations=["bladder", "lower_abdomen", "urethra"],
                red_flags=["High fever with shaking chills and severe flank/back pain (Pyelonephritis)"],
                discriminating_questions=[
                    "Do you feel a sharp burning sensation or urge to urinate frequently?",
                    "Have you noticed any lower back pain, chills, or visible blood in your urine?"
                ],
                missing_data_templates=["Urine Dipstick / Routine Microscopy", "Urine Culture"]
            ),

            # ─── MUSCULOSKELETAL ───────────────────────────────────────────
            ConditionClinicalProfile(
                name="Muscle Strain",
                domain="musculoskeletal",
                cardinal_findings=["leg_pain", "back_pain", "body_pain"],
                supporting_findings=["muscle_cramps", "stiffness", "soreness", "localized_tenderness"],
                contradicting_findings=["high_fever", "cough", "dysuria"],
                expected_negatives=["fever", "joint_redness", "numbness_down_leg"],
                temporal_match={"onset": ["acute_post_exertion", "subacute"]},
                triggers=["walking", "exercise", "lifting", "standing_long_hours"],
                locations=["calves", "legs", "lower_back", "thighs"],
                discriminating_questions=["Did the muscle soreness start following unaccustomed walking, exercise, or lifting?"]
            ),
            ConditionClinicalProfile(
                name="Lower Back Pain",
                domain="musculoskeletal",
                cardinal_findings=["back_pain"],
                supporting_findings=["muscle_spasm", "buttock_ache", "pain_worse_with_bending"],
                contradicting_findings=["dysuria", "cough", "runny_nose"],
                expected_negatives=["fever", "loss_of_bladder_bowel_control", "saddle_numbness"],
                temporal_match={"onset": ["acute_or_chronic"]},
                triggers=["lifting", "bending", "prolonged_sitting"],
                locations=["lower_back", "lumbar"],
                red_flags=["Loss of bowel or bladder control", "Numbness in the groin/saddle area", "Progressive leg weakness (Cauda Equina)"],
                discriminating_questions=["Do you have any numbness in your groin or loss of bowel/bladder control?"]
            ),
            ConditionClinicalProfile(
                name="Osteoarthritis",
                domain="musculoskeletal",
                cardinal_findings=["joint_pain", "knee_pain"],
                supporting_findings=["crepitus", "pain_worse_with_weight_bearing", "morning_stiffness_short"],
                contradicting_findings=["high_fever", "productive_cough", "dysuria"],
                expected_negatives=["fever", "hot_red_joint"],
                temporal_match={"onset": ["chronic", "gradual", "acute"]},
                triggers=["stairs", "walking_long_distances", "cold_weather"],
                locations=["knees", "hips", "hands", "joints"],
                discriminating_questions=["Is the joint stiffness worse after activity or climbing stairs?"]
            ),
            ConditionClinicalProfile(
                name="Eye Strain",
                domain="ophthalmic",
                cardinal_findings=["eye_pain"],
                supporting_findings=["dry_eyes", "fatigue", "headache"],
                contradicting_findings=["high_fever", "cough", "vomiting", "dysuria"],
                expected_negatives=["severe_vision_loss"],
                temporal_match={"onset": ["acute", "subacute"]},
                triggers=["screen_time", "reading", "fatigue"],
                locations=["eyes", "forehead"],
                discriminating_questions=["Have you been spending extended time on screens or reading?"]
            ),
            ConditionClinicalProfile(
                name="Conjunctivitis",
                domain="ophthalmic",
                cardinal_findings=["eye_pain", "eye_redness"],
                supporting_findings=["dry_eyes", "watery_eyes"],
                contradicting_findings=["high_fever", "dysuria"],
                expected_negatives=["severe_vision_loss"],
                temporal_match={"onset": ["acute"]},
                locations=["eyes"],
                discriminating_questions=["Do you have red eyes with discharge or crusting?"]
            ),
            ConditionClinicalProfile(
                name="Ankle Sprain",
                domain="musculoskeletal",
                cardinal_findings=["ankle_pain", "ankle_swelling", "difficulty_bearing_weight"],
                supporting_findings=["bruising", "twisted_ankle", "pain_worse_with_walking", "joint_swelling"],
                contradicting_findings=["high_fever", "cough", "dysuria"],
                expected_negatives=["fever", "numbness_in_foot"],
                temporal_match={"onset": ["sudden", "acute_post_trauma"]},
                triggers=["running", "sports", "twisting_foot", "stepping_awkwardly"],
                locations=["ankle", "foot"],
                discriminating_questions=["Did you roll or twist your ankle while walking or running?"]
            ),
            ConditionClinicalProfile(
                name="Neck Pain",
                domain="musculoskeletal",
                cardinal_findings=["neck_pain"],
                supporting_findings=["stiffness", "muscle_cramps", "body_pain", "headache"],
                contradicting_findings=["high_fever", "cough", "dysuria"],
                expected_negatives=["high_fever", "focal_neurological_deficit"],
                temporal_match={"onset": ["acute_post_strain", "subacute"]},
                triggers=["poor_posture", "sleeping_position", "computer_use", "sudden_turn"],
                locations=["neck", "cervical_spine", "shoulders"],
                discriminating_questions=["Did the neck stiffness or soreness start after prolonged desk work, poor sleeping posture, or an awkward movement?"]
            ),
            ConditionClinicalProfile(
                name="Constipation",
                domain="gastrointestinal",
                cardinal_findings=["constipation"],
                supporting_findings=["abdominal_cramps", "bloating", "loss_of_appetite", "nausea"],
                contradicting_findings=["watery_diarrhea", "high_fever", "cough"],
                expected_negatives=["melena", "hematochezia", "high_fever"],
                temporal_match={"onset": ["gradual", "subacute"]},
                triggers=["low_fiber", "dehydration", "inactivity"],
                locations=["abdomen", "bowel"],
                discriminating_questions=["How many days has it been since your last bowel movement, and are the stools hard and difficult to pass?"]
            ),

            # ─── METABOLIC / ENDOCRINE ─────────────────────────────────────
            ConditionClinicalProfile(
                name="Diabetes Type 2",
                domain="endocrine_metabolic",
                cardinal_findings=["excessive_thirst", "urinary_frequency"],
                supporting_findings=["unexplained_weight_loss", "fatigue", "blurred_vision", "slow_healing_sores", "elevated_glucose"],
                contradicting_findings=["acute_fever_with_rigors", "cough"],
                expected_negatives=[],
                temporal_match={"onset": ["insidious", "chronic"]},
                locations=["blood_glucose", "systemic"],
                discriminating_questions=["Are you drinking significantly more water and waking up multiple times at night to urinate?"]
            ),

            # ─── DERMATOLOGY ───────────────────────────────────────────────
            ConditionClinicalProfile(
                name="Skin Allergy",
                domain="dermatology",
                cardinal_findings=["rash"],
                supporting_findings=["skin_itching", "red_patches", "urticaria", "swelling", "allergic_rhinitis"],
                contradicting_findings=["cough_with_colored_phlegm", "dysuria"],
                expected_negatives=["high_fever", "throat_swelling", "breathing_difficulty"],
                temporal_match={"onset": ["acute_after_exposure", "sudden"]},
                triggers=["new_soap", "food", "medication", "insect_bite", "dust"],
                locations=["skin", "arms", "legs", "torso"],
                red_flags=["Swelling of the lips, tongue, or throat with difficulty breathing (Anaphylaxis)"],
                discriminating_questions=["Did the rash or itching appear after exposure to a specific food, medication, or cosmetic product?"]
            ),
            ConditionClinicalProfile(
                name="Conjunctivitis",
                domain="ophthalmology",
                cardinal_findings=["eye_redness", "watery_eyes", "itchy_eyes"],
                supporting_findings=["eye_crusting", "morning_discharge", "gritty_sensation", "eyelid_swelling"],
                contradicting_findings=["cough_with_colored_phlegm", "dysuria"],
                expected_negatives=["vision_loss", "severe_eye_pain"],
                temporal_match={"onset": ["acute"]},
                locations=["eyes", "eyelids"],
                red_flags=["Severe eye pain", "Changes in vision or loss of sight", "Extreme light sensitivity"],
                discriminating_questions=["Do your eyes feel gritty or sticky with morning crusting and discharge?"]
            ),
            ConditionClinicalProfile(
                name="Toothache / Dental Pulpitis",
                domain="dental_orofacial",
                cardinal_findings=["toothache"],
                supporting_findings=["throbbing_pain", "temperature_sensitivity", "mouth_ulcers", "jaw_pain"],
                contradicting_findings=["productive_cough", "watery_diarrhea"],
                expected_negatives=["facial_asymmetry_stroke"],
                temporal_match={"onset": ["acute", "subacute"]},
                locations=["teeth", "jaw", "mouth"],
                red_flags=["Facial swelling extending to the eye or neck", "Difficulty swallowing or breathing (Ludwig Angina)"],
                discriminating_questions=["Is the tooth sensitive to hot or cold temperatures, and is the pain throbbing?"]
            ),
            ConditionClinicalProfile(
                name="Temporomandibular Joint (TMJ) Dysfunction",
                domain="dental_orofacial",
                cardinal_findings=["jaw_pain"],
                supporting_findings=["jaw_clicking", "chewing_pain", "headache", "ear_fullness"],
                contradicting_findings=["high_fever", "cough"],
                expected_negatives=["facial_droop"],
                temporal_match={"onset": ["subacute", "chronic"]},
                locations=["jaw", "tmj", "temples"],
                discriminating_questions=["Does your jaw click or lock when chewing or opening widely?"]
            ),
            ConditionClinicalProfile(
                name="Trigeminal Neuralgia",
                domain="neurology",
                cardinal_findings=["facial_pain"],
                supporting_findings=["electric_shock_pain", "stabbing_pain", "unilateral_facial_pain"],
                contradicting_findings=["high_fever", "productive_cough"],
                expected_negatives=["facial_weakness"],
                temporal_match={"onset": ["paroxysmal", "sudden"]},
                locations=["face", "cheeks", "jaw"],
                discriminating_questions=["Are you feeling sudden, electric-shock-like shooting jolts triggered by touching your face or chewing?"]
            ),
            ConditionClinicalProfile(
                name="Shin Splints",
                domain="musculoskeletal",
                cardinal_findings=["shin_pain"],
                supporting_findings=["tibial_soreness", "dull_aching", "pain_worse_with_running"],
                contradicting_findings=["high_fever", "cough"],
                expected_negatives=["fever"],
                temporal_match={"onset": ["subacute", "post_exercise"]},
                locations=["shins", "legs"],
                discriminating_questions=["Did the shin aching begin after running or high-impact athletic activities?"]
            ),
            ConditionClinicalProfile(
                name="Calf Muscle Cramp",
                domain="musculoskeletal",
                cardinal_findings=["calf_pain", "muscle_cramps"],
                supporting_findings=["tightening_spasm", "dehydration", "pain_after_exertion"],
                contradicting_findings=["high_fever", "cough"],
                expected_negatives=["unilateral_calf_swelling_warmth"],
                temporal_match={"onset": ["acute", "sudden"]},
                locations=["calf", "legs"],
                discriminating_questions=["Did your calf suddenly seize or tighten into a painful knot?"]
            ),
            ConditionClinicalProfile(
                name="Achilles Tendinitis",
                domain="musculoskeletal",
                cardinal_findings=["heel_pain"],
                supporting_findings=["morning_stiffness", "pain_behind_ankle", "pain_with_walking"],
                contradicting_findings=["high_fever", "cough"],
                expected_negatives=["audible_snap_gap"],
                temporal_match={"onset": ["subacute", "gradual"]},
                locations=["heel", "achilles", "ankle"],
                discriminating_questions=["Is there tenderness or morning stiffness directly behind the ankle at the back of the heel?"]
            ),
            ConditionClinicalProfile(
                name="Rotator Cuff Tendinitis",
                domain="musculoskeletal",
                cardinal_findings=["shoulder_pain"],
                supporting_findings=["pain_with_overhead_reach", "night_shoulder_pain", "aching_shoulder"],
                contradicting_findings=["high_fever", "cough"],
                expected_negatives=["chest_pressure"],
                temporal_match={"onset": ["subacute", "chronic"]},
                locations=["shoulder", "arm"],
                discriminating_questions=["Does the pain increase when reaching overhead or sleeping on that side?"]
            ),
            ConditionClinicalProfile(
                name="Tennis Elbow",
                domain="musculoskeletal",
                cardinal_findings=["elbow_pain"],
                supporting_findings=["outer_elbow_tenderness", "pain_with_gripping", "forearm_ache"],
                contradicting_findings=["high_fever", "cough"],
                expected_negatives=[],
                temporal_match={"onset": ["subacute", "chronic"]},
                locations=["elbow", "forearm"],
                discriminating_questions=["Does lifting or gripping objects trigger sharp pain on the outside of your elbow?"]
            ),
            ConditionClinicalProfile(
                name="De Quervain Tenosynovitis",
                domain="musculoskeletal",
                cardinal_findings=["wrist_pain"],
                supporting_findings=["radial_wrist_pain", "thumb_pain", "pain_with_pinching"],
                contradicting_findings=["high_fever", "cough"],
                expected_negatives=[],
                temporal_match={"onset": ["subacute"]},
                locations=["wrist", "thumb"],
                discriminating_questions=["Does moving your thumb or gripping reproduce pain on the thumb side of your wrist?"]
            ),
            ConditionClinicalProfile(
                name="Dysmenorrhea",
                domain="gynecological",
                cardinal_findings=["menstrual_cramps"],
                supporting_findings=["lower_abdominal_cramping", "pelvic_pain", "fatigue"],
                contradicting_findings=["high_fever", "cough"],
                expected_negatives=["rigid_abdomen"],
                temporal_match={"onset": ["acute_cyclical"]},
                locations=["pelvis", "abdomen"],
                discriminating_questions=["Does the cramping pain coincide with the onset of your menstrual period?"]
            ),
            ConditionClinicalProfile(
                name="Peripheral Neuropathy",
                domain="neurology",
                cardinal_findings=["foot_pain", "neuropathic_pain"],
                supporting_findings=["burning_feet", "pins_and_needles", "toes_numbness"],
                contradicting_findings=["acute_high_fever"],
                expected_negatives=[],
                temporal_match={"onset": ["chronic", "insidious"]},
                locations=["feet", "hands", "toes"],
                discriminating_questions=["Are you experiencing constant burning sensations or pins and needles in both feet?"]
            ),
            ConditionClinicalProfile(
                name="Fibromyalgia",
                domain="rheumatology",
                cardinal_findings=["widespread_pain", "fatigue"],
                supporting_findings=["body_aches", "unrefreshing_sleep", "cognitive_fog"],
                contradicting_findings=["joint_swelling", "high_fever"],
                expected_negatives=["synovitis"],
                temporal_match={"onset": ["chronic"]},
                locations=["whole body", "joints", "muscles"],
                discriminating_questions=["Has widespread aching pain across multiple areas of your body been present for over 3 months?"]
            ),
            ConditionClinicalProfile(
                name="Superficial Thermal Burn",
                domain="dermatology_trauma",
                cardinal_findings=["burn_injury", "thermal_burn"],
                supporting_findings=["skin_pain", "blister", "scald", "erythema"],
                contradicting_findings=["dysuria", "diarrhea", "high_fever_without_wound"],
                expected_negatives=["full_thickness_necrosis"],
                temporal_match={"onset": ["sudden", "acute"]},
                locations=["fingers", "hands", "arms", "face", "legs", "skin"],
                red_flags=["burn > 10% TBSA", "circumferential burn", "inhalation injury", "facial burn", "charred leathery skin"],
                discriminating_questions=[
                    "Did the burn happen from direct fire/flame, hot liquids (scald), or a hot surface?",
                    "Have you cooled the burn under running tap water for 10-20 minutes, and are there large blisters or charred skin?"
                ]
            )
        ]
        return {p.name: p for p in profiles}

    # =========================================================================
    # 1. BUILD CLINICAL PROBLEM REPRESENTATION (CPR)
    # =========================================================================
    def build_problem_representation(
        self,
        structured_symptoms: Dict[str, Any],
        raw_text: str,
        patient_profile: Optional[Dict[str, Any]] = None
    ) -> ClinicalProblemRepresentation:
        """Transforms structured symptom dictionary and profile into a complete CPR."""
        cpr = ClinicalProblemRepresentation()
        cpr.raw_text = raw_text or ""
        profile = patient_profile or {}

        # 1. Demographics & Context
        cpr.demographics = {
            "age": profile.get("age"),
            "gender": profile.get("gender", "unknown"),
            "allergies": profile.get("allergies", "none"),
            "conditions": profile.get("conditions", "none")
        }

        # 2. Extract Positive Findings with Provenance
        for key, val in structured_symptoms.items():
            if isinstance(val, bool) and val is True:
                cpr.positive_findings.append(
                    EvidenceFinding(
                        finding=key,
                        source="patient_report",
                        status="positive"
                    )
                )

        # 3. Extract Negative / Denied Findings
        neg_list = structured_symptoms.get("negative_symptoms", [])
        for neg in neg_list:
            cpr.negative_findings.append(
                EvidenceFinding(
                    finding=neg,
                    source="patient_denial",
                    status="negative"
                )
            )

        # 4. Extract Objective Home Measurements
        measurements = structured_symptoms.get("home_measurements", {})
        for m_key, m_val in measurements.items():
            cpr.objective_measurements.append(
                EvidenceFinding(
                    finding=m_key,
                    source="objective_measurement",
                    status="objective_measurement",
                    value=m_val
                )
            )

        # 5. Extract Temporal Information
        cpr.temporal["duration_days"] = structured_symptoms.get("duration_days")
        cpr.temporal["duration_text"] = structured_symptoms.get("duration_text")
        
        lower_text = (raw_text or "").lower()
        if any(w in lower_text for w in ["sudden", "suddenly", "woke up with", "out of nowhere", "struck"]):
            cpr.temporal["onset"] = "sudden"
        elif any(w in lower_text for w in ["gradual", "slowly", "over a few days", "developing for weeks"]):
            cpr.temporal["onset"] = "gradual"
        elif any(w in lower_text for w in ["came on this morning", "started yesterday", "since yesterday"]):
            cpr.temporal["onset"] = "acute"

        # 6. Extract Triggers & Anatomical Locations
        cpr.triggers = structured_symptoms.get("timing_triggers", [])
        cpr.anatomical_locations = structured_symptoms.get("anatomical_locations", [])

        if any(w in lower_text for w in ["spicy", "after eating", "after meal", "heavy food"]):
            if "postprandial" not in cpr.triggers:
                cpr.triggers.append("postprandial")
        if any(w in lower_text for w in ["walking", "stairs", "exercise", "lifting", "after running"]):
            if "exertion" not in cpr.triggers:
                cpr.triggers.append("exertion")

        # 7. Contradiction Detection
        self._detect_contradictions(cpr, lower_text, measurements)

        # 8. Information Sufficiency Evaluation
        self._evaluate_information_sufficiency(cpr, lower_text, measurements)

        return cpr

    # =========================================================================
    # 2. CONTRADICTION DETECTION & RECONCILIATION
    # =========================================================================
    def _detect_contradictions(
        self,
        cpr: ClinicalProblemRepresentation,
        text: str,
        measurements: Dict[str, Any]
    ) -> None:
        """Detects contradictions between patient statements and measurements/positive reports."""
        neg_keys = {f.finding for f in cpr.negative_findings}
        pos_keys = {f.finding for f in cpr.positive_findings}

        temp_c = measurements.get("temperature_c")
        temp_f = measurements.get("temperature_f")
        has_measured_fever = (temp_c is not None and temp_c >= 37.8) or (temp_f is not None and temp_f >= 100.0)

        if "fever" in neg_keys and has_measured_fever:
            measured_str = f"{temp_c}°C" if temp_c else f"{temp_f}°F"
            cpr.contradictions_detected.append({
                "patient_reported_denial": "fever",
                "objective_measurement": f"Thermometer reading: {measured_str}",
                "contradiction_detected": True,
                "reconciliation_action": "Objective thermometer measurement takes evidentiary precedence over verbal denial",
                "finding_key": "fever"
            })
            cpr.positive_findings.append(
                EvidenceFinding(
                    finding="fever",
                    source="objective_measurement_override",
                    status="positive",
                    value=measured_str,
                    notes="Patient verbally denied fever, but objective temperature confirmed fever."
                )
            )

        if "chest_pain" in neg_keys and any(w in text for w in ["chest pressure", "chest tightness", "rib pain", "crushing chest"]):
            cpr.contradictions_detected.append({
                "patient_reported_denial": "chest pain",
                "objective_measurement": "Patient reported chest tightness/pressure in detail",
                "contradiction_detected": True,
                "reconciliation_action": "Detailed sensation of chest tightness recognized as chest discomfort",
                "finding_key": "chest_pain"
            })

        spo2 = measurements.get("spo2_percent")
        if "breathing_difficulty" in neg_keys and spo2 and spo2 < 93:
            cpr.contradictions_detected.append({
                "patient_reported_denial": "breathing difficulty",
                "objective_measurement": f"SpO2: {spo2}%",
                "contradiction_detected": True,
                "reconciliation_action": "Objective hypoxia takes precedence over subjective denial",
                "finding_key": "breathing_difficulty"
            })

    # =========================================================================
    # 3. INFORMATION SUFFICIENCY EVALUATION
    # =========================================================================
    def _evaluate_information_sufficiency(
        self,
        cpr: ClinicalProblemRepresentation,
        text: str,
        measurements: Dict[str, Any]
    ) -> None:
        """Determines if the presentation is too vague or lacks minimal discriminating data."""
        AMBIGUOUS_EXACT_OR_PREFIX = (
            "don't feel well", "dont feel well", "not feeling well",
            "feel weak", "i am weak", "just weak", "weakness",
            "feel tired", "i'm tired", "im tired", "just tired",
            "head feels heavy", "heavy head", "head is heavy",
            "feels strange", "feel strange", "something strange", "stomach feels strange",
            "have pain", "some pain", "just pain",
            "feel hot", "feeling hot", "i feel hot",
            "fine", "nil", "none", "nothing", "okay", "ok"
        )

        has_actionable_vitals = bool(
            measurements.get("bp_systolic")
            or measurements.get("temperature_c")
            or measurements.get("temperature_f")
            or measurements.get("glucose_mg_dl")
            or measurements.get("spo2_percent")
        )

        pos_count = len(cpr.positive_findings)
        cleaned_text = text.strip().rstrip(".").lower()

        has_temporal_context = cpr.temporal.get("onset") != "unknown" or cpr.temporal.get("duration_days") is not None
        has_localizing_symptom = any(f.finding in (
            "cough", "abdominal_pain", "dysuria", "chest_pain", "rash",
            "diarrhea", "vomiting", "nausea", "chills", "sore_throat", "runny_nose", "ear_pain",
            "joint_pain", "back_pain", "constipation", "insomnia", "dizziness", "neck_pain",
            "facial_pressure", "eye_redness", "sneezing", "wheezing", "heartburn"
        ) for f in cpr.positive_findings)

        # Purely vague phrase without specific localizing findings, temporal context, or measured vitals (short bare text)
        is_bare_vague = (
            any(sub in cleaned_text for sub in AMBIGUOUS_EXACT_OR_PREFIX)
            and not has_actionable_vitals
            and not has_temporal_context
            and len(cleaned_text) < 45
        )
        if is_bare_vague:
            cpr.is_insufficient = True
            cpr.insufficiency_reasons.append("Chief complaint is highly non-specific without localizing features, duration, or vitals.")
            return

        # Empty, trivial text, or 0 extracted positive symptoms
        if (len(cleaned_text) < 4 or pos_count == 0) and not has_actionable_vitals:
            cpr.is_insufficient = True
            cpr.insufficiency_reasons.append("Symptom description lacks extracted clinical concepts or vitals.")
            return

        # Isolated non-specific vague symptom (fatigue/weakness/subjective warmth) with no temporal context or vitals in short text
        VAGUE_SYMPTOMS = {"fatigue", "weakness", "subjective_fever"}
        all_vague = len(cpr.positive_findings) > 0 and all(f.finding in VAGUE_SYMPTOMS for f in cpr.positive_findings)
        if all_vague and not has_actionable_vitals and not has_temporal_context and len(cleaned_text) < 45:
            cpr.is_insufficient = True
            cpr.insufficiency_reasons.append("Non-specific systemic sensations without onset, duration, or localizing signs are inconclusive.")

    # =========================================================================
    # 4. MULTI-SOURCE CANDIDATE GENERATION
    # =========================================================================
    def generate_candidates(
        self,
        cpr: ClinicalProblemRepresentation,
        ml_candidates: List[Dict[str, Any]],
        groq_analysis: Optional[Dict[str, Any]] = None,
        gemini_analysis: Optional[Dict[str, Any]] = None
    ) -> List[Tuple[str, List[str]]]:
        """Generates candidate pool from structured match, ML, and LLMs with source provenance."""
        candidates_map: Dict[str, List[str]] = {}

        ALIAS_MAP = {
            "acute otitis media": "Ear Infection",
            "acute tonsillitis": "Tonsillitis",
            "allergic conjunctivitis": "Conjunctivitis",
            "strep throat": "Tonsillitis",
            "otitis media": "Ear Infection",
            "acute upper respiratory infection": "Common Cold",
            "upper respiratory infection": "Common Cold",
            "uri": "Common Cold",
            "urti": "Common Cold",
            "ankle sprain (lateral)": "Ankle Sprain",
            "burn": "Superficial Thermal Burn",
            "burns": "Superficial Thermal Burn",
            "burnt fingers": "Superficial Thermal Burn",
            "thermal burn": "Superficial Thermal Burn",
            "minor burn": "Superficial Thermal Burn",
            "scald": "Superficial Thermal Burn"
        }

        def _add_cand(name: str, src: str):
            if not name or name == "Unknown" or name == "Insufficient Information":
                return
            canonical = ALIAS_MAP.get(name.lower().strip(), name)
            for k in self.knowledge_base.keys():
                if k.lower() == canonical.lower() or k.lower() in canonical.lower():
                    canonical = k
                    break
            if canonical not in candidates_map:
                candidates_map[canonical] = []
            if src not in candidates_map[canonical]:
                candidates_map[canonical].append(src)

        pos_keys = {f.finding for f in cpr.positive_findings}
        for name, profile in self.knowledge_base.items():
            cardinal_matches = [cf for cf in profile.cardinal_findings if cf in pos_keys]
            if len(cardinal_matches) >= 1:
                _add_cand(name, "clinical_knowledge_matcher")

        for ml_c in ml_candidates:
            d_name = ml_c.get("disease", "")
            _add_cand(d_name, "ml_classifier")

        if groq_analysis and groq_analysis.get("predicted_disease"):
            _add_cand(groq_analysis["predicted_disease"], "groq_llm")
            for diff in groq_analysis.get("disease_probabilities", []):
                _add_cand(diff.get("disease", ""), "groq_llm")

        if gemini_analysis and gemini_analysis.get("predicted_disease"):
            _add_cand(gemini_analysis["predicted_disease"], "gemini_llm")
            for diff in gemini_analysis.get("disease_probabilities", []):
                _add_cand(diff.get("disease", ""), "gemini_llm")

        return list(candidates_map.items())

    # =========================================================================
    # 5. EVIDENCE EVALUATION (PER CANDIDATE)
    # =========================================================================
    def evaluate_candidate_evidence(
        self,
        candidate_name: str,
        sources: List[str],
        cpr: ClinicalProblemRepresentation
    ) -> Dict[str, Any]:
        """Performs rigorous, traceable evidence evaluation for a single condition."""
        profile = self.knowledge_base.get(candidate_name)
        pos_keys = {f.finding: f for f in cpr.positive_findings}
        neg_keys = {f.finding: f for f in cpr.negative_findings}
        measurements = {f.finding: f.value for f in cpr.objective_measurements}

        supporting_findings: List[Dict[str, Any]] = []
        contradictory_findings: List[Dict[str, Any]] = []
        absent_expected_findings: List[str] = []
        missing_information: List[str] = []
        red_flags_present: List[str] = []

        if not profile:
            for p_key, p_finding in pos_keys.items():
                supporting_findings.append({
                    "finding": f"Reported presence of {p_key.replace('_', ' ')}",
                    "source": p_finding.source,
                    "status": "positive"
                })
            return {
                "condition": candidate_name,
                "disease": candidate_name,
                "evidence_score": 0.35,
                "probability": 0.35,
                "supporting_findings": supporting_findings,
                "contradictory_findings": contradictory_findings,
                "absent_expected_findings": absent_expected_findings,
                "missing_information": ["Detailed clinical examination", "Diagnostic lab confirmation"],
                "risk_factors": [],
                "red_flags": [],
                "evidence_sources": sources,
                "temporal_compatibility": "compatible",
                "severity_compatibility": "compatible",
                "reasoning_summary": f"Candidate considered based on {', '.join(sources)}."
            }

        # 1. Cardinal & Supporting Evidence
        cardinal_match_count = 0
        for cf in profile.cardinal_findings:
            if cf in pos_keys:
                cardinal_match_count += 1
                supporting_findings.append({
                    "finding": f"Cardinal finding present: {cf.replace('_', ' ')}",
                    "source": pos_keys[cf].source,
                    "status": "positive"
                })
            else:
                absent_expected_findings.append(f"Expected cardinal sign absent: {cf.replace('_', ' ')}")

        for sf in profile.supporting_findings:
            if sf in pos_keys:
                supporting_findings.append({
                    "finding": f"Supporting finding present: {sf.replace('_', ' ')}",
                    "source": pos_keys[sf].source,
                    "status": "positive"
                })

        # 2. Trigger Evidence
        for trg in profile.triggers:
            if trg in cpr.triggers:
                supporting_findings.append({
                    "finding": f"Compatible trigger: {trg.replace('_', ' ')}",
                    "source": "trigger_analysis",
                    "status": "positive"
                })

        # 3. Contradictory Findings & Denials
        for contra in profile.contradicting_findings:
            if contra in pos_keys:
                contradictory_findings.append({
                    "finding": f"Contradictory positive finding: {contra.replace('_', ' ')}",
                    "source": pos_keys[contra].source,
                    "status": "contradictory"
                })

        for exp_neg in profile.expected_negatives:
            if exp_neg in pos_keys:
                contradictory_findings.append({
                    "finding": f"Incompatible symptom present for uncomplicated course: {exp_neg.replace('_', ' ')}",
                    "source": pos_keys[exp_neg].source,
                    "status": "contradictory"
                })

        for card_f in profile.cardinal_findings:
            if card_f in neg_keys:
                contradictory_findings.append({
                    "finding": f"Patient specifically denies key cardinal finding: {card_f.replace('_', ' ')}",
                    "source": neg_keys[card_f].source,
                    "status": "negative_denial"
                })

        # Febrile domain requirement: infectious febrile candidates require fever
        if profile.domain == "infectious_febrile" and "fever" not in pos_keys:
            contradictory_findings.append({
                "finding": f"Absence of documented fever in febrile candidate '{candidate_name}'",
                "source": "clinical_knowledge_rule",
                "status": "contradictory"
            })

        # Musculoskeletal exertion trigger boost
        if candidate_name == "Muscle Strain" and ("exertion" in cpr.triggers or "exercise" in cpr.triggers or "postural" in cpr.triggers):
            cardinal_match_count = max(cardinal_match_count, 1)
            supporting_findings.append({
                "finding": "Musculoskeletal soreness directly preceded by unaccustomed physical activity/exertion",
                "source": "trigger_analysis",
                "status": "positive"
            })

        # 4. Temporal Compatibility
        temporal_score = 1.0
        dur_days = cpr.temporal.get("duration_days")
        if profile.temporal_match:
            typ_range = profile.temporal_match.get("typical_duration_days")
            if dur_days is not None and typ_range:
                min_d, max_d = typ_range
                if dur_days > max_d * 2:
                    temporal_score *= 0.7
                    contradictory_findings.append({
                        "finding": f"Symptom duration ({dur_days} days) exceeds typical acute course ({min_d}-{max_d} days)",
                        "source": "temporal_reasoning",
                        "status": "temporal_mismatch"
                    })
                elif min_d <= dur_days <= max_d:
                    supporting_findings.append({
                        "finding": f"Duration ({dur_days} days) matches expected clinical timeline ({min_d}-{max_d} days)",
                        "source": "temporal_reasoning",
                        "status": "temporal_match"
                    })

        # 5. Missing Discriminating Information
        for templ in profile.missing_data_templates:
            missing_information.append(templ)
        if dur_days is None:
            missing_information.append("Exact symptom duration in days")
        if "fever" in pos_keys and "temperature_c" not in measurements and "temperature_f" not in measurements:
            missing_information.append("Measured thermometer temperature")

        # 6. Red Flags
        for rf in profile.red_flags:
            if any(kw in cpr.raw_text.lower() for kw in rf.lower().split()):
                red_flags_present.append(rf)

        # 7. Compute Quantitative Evidence Score (0.0 to 1.0)
        cardinal_weight = cardinal_match_count * 0.40
        supporting_weight = min(len(supporting_findings) * 0.12, 0.40)
        raw_score = cardinal_weight + supporting_weight

        contra_penalty = len(contradictory_findings) * 0.30
        if cardinal_match_count == 0 and len(profile.cardinal_findings) > 0:
            absent_cardinal_penalty = 0.35
        else:
            absent_cardinal_penalty = 0.0
        
        net_score = max((raw_score - contra_penalty - absent_cardinal_penalty) * temporal_score, 0.05)
        evidence_score = round(min(max(net_score, 0.05), 0.95), 4)

        if cardinal_match_count > 0 and len(contradictory_findings) == 0:
            summary = f"Supported by presence of {', '.join(f['finding'] for f in supporting_findings[:3])}."
        elif len(contradictory_findings) > 0:
            summary = f"Considered, but weakened by: {', '.join(f['finding'] for f in contradictory_findings[:2])}."
        else:
            summary = f"Possible candidate supported by generalized clinical overlap."

        return {
            "condition": candidate_name,
            "disease": candidate_name,
            "evidence_score": evidence_score,
            "probability": evidence_score,
            "supporting_findings": supporting_findings,
            "contradictory_findings": contradictory_findings,
            "absent_expected_findings": absent_expected_findings,
            "missing_information": missing_information[:4],
            "risk_factors": profile.risk_factors,
            "red_flags": red_flags_present,
            "evidence_sources": sources,
            "temporal_compatibility": "compatible" if temporal_score >= 0.9 else "prolonged",
            "severity_compatibility": "compatible",
            "reasoning_summary": summary
        }

    # =========================================================================
    # 6. DIFFERENTIAL RANKING & SYNTHESIS
    # =========================================================================
    def rank_differential(
        self,
        cpr: ClinicalProblemRepresentation,
        candidates: List[Tuple[str, List[str]]]
    ) -> List[Dict[str, Any]]:
        """Evaluates all candidates, sorts by evidence score, and assigns ranks."""
        evaluated = []
        for cand_name, sources in candidates:
            ev = self.evaluate_candidate_evidence(cand_name, sources, cpr)
            evaluated.append(ev)

        evaluated.sort(key=lambda x: x["evidence_score"], reverse=True)

        for i, item in enumerate(evaluated):
            item["rank"] = i + 1
            score = item["evidence_score"]
            c_name = item["condition"]
            
            if cpr.is_insufficient:
                certainty = "insufficient_information"
            elif item["red_flags"]:
                certainty = "urgent_evaluation_required"
            elif c_name in {"Dengue Fever", "Malaria", "Typhoid Fever", "Pneumonia", "Sepsis", "Meningitis"}:
                certainty = "suspected"
            elif score >= 0.65:
                certainty = "likely"
            elif score >= 0.35:
                certainty = "possible"
            else:
                certainty = "possible"

            item["certainty"] = certainty
            item["status"] = certainty

        return evaluated
