"""
QuestionAgent — Targeted Clinical Follow-up Inquiries.

Generates 3–5 symptom-specific, clinically relevant follow-up questions to:
1. Discriminate between closely matching differential candidates.
2. Screen for emergency red-flag signs.
3. Quantify duration, severity, and functional impact.
"""

from typing import List, Dict, Any


class QuestionAgent:
    """Generates symptom-specific clinical follow-up questions."""

    SYMPTOM_SPECIFIC_QUESTIONS = {
        "fever_cough": [
            "How high is your body temperature and how many days have you had the fever?",
            "Is your cough dry or producing colored mucus/phlegm (yellow, green, or rust)?",
            "Are you experiencing any shortness of breath, chest pain, or wheezing?",
            "Do you have severe shivering chills, body aches, or sore throat?"
        ],
        "cough": [
            "Is your cough dry, tickly, or producing colored mucus/phlegm (clear, yellow, green, or blood-tinged)?",
            "How many days have you had this cough, and is it worse at night or when lying down?",
            "Are you experiencing any shortness of breath, wheezing, or chest tightness when coughing?",
            "Did this cough start after a cold, fever, or exposure to dust, smoke, or cold air?"
        ],
        "stomach_pain": [
            "Where exactly is the abdominal pain located (upper middle, lower belly, or right side)?",
            "How long has this pain been present and is it constant or cramping?",
            "Do you have vomiting, watery diarrhea, constipation, or fever?",
            "Does eating food make the pain better or worse?"
        ],
        "urinary": [
            "Do you feel a sharp burning or stinging sensation when you urinate?",
            "Are you needing to urinate much more frequently than usual or waking at night?",
            "Do you have lower abdominal cramping or severe lower back/flank pain?",
            "Have you noticed any blood, cloudiness, or strong odor in your urine?"
        ],
        "headache": [
            "Is the headache throbbing on one side, or a tight band around your forehead?",
            "Are you sensitive to bright lights/sounds or feeling nauseous?",
            "Did this headache strike suddenly at maximum severity in seconds ('worst headache of life')?",
            "Does physical movement or lack of sleep make it worse?"
        ],
        "chest_pain": [
            "Is the chest pain tender to the touch when pressing on ribs/sternum, or a heavy crushing pressure?",
            "Does the discomfort radiate to your left arm, jaw, neck, or back?",
            "Do you have accompanying shortness of breath, cold sweating, or dizziness?",
            "Is there any burning sensation behind your breastbone after eating?"
        ],
        "dizziness": [
            "Do you feel like the room is spinning when you move your head (vertigo), or lightheadedness?",
            "Does the dizziness occur specifically when standing up from bed or a chair?",
            "Have you experienced any fainting, loss of balance, or hearing changes?",
            "Are you having nausea, vomiting, or headache with the dizziness?"
        ],
        "joint_back": [
            "Which joints are affected and is there visible swelling, warmth, or redness?",
            "Is the stiffness worse in the morning for over 30 minutes, or aggravated by activity/stairs?",
            "Did the pain start suddenly after heavy lifting, twisting, or sports injury?",
            "Do you have any shooting numbness or tingling sensation down your leg or arm?"
        ],
        "acute_febrile": [
            "How high is your body temperature (thermometer reading) and how many days has the fever lasted?",
            "Do you have severe shivering chills, intense body/joint aches, or pain behind your eyes?",
            "Have you noticed any skin rash, tiny red spots, nosebleeds, or bleeding gums?",
            "Are you able to drink fluids adequately, or do you have persistent vomiting, diarrhea, or severe stomach pain?"
        ],
        "skin_rash": [
            "What does the rash look like (raised itchy hives, dry flaking patches, or tiny red spots)?",
            "Is there intense itching, or was there exposure to a new soap, food, insect, or medication?",
            "Are you experiencing any facial, lip, or throat swelling, or difficulty breathing?",
            "Do you have a fever accompanying the skin rash?"
        ],
        "subjective_heat": [
            "Do you have a measured body temperature reading with a thermometer (e.g. in °C or °F)?",
            "How many hours or days have you been feeling hot or feverish?",
            "Are you experiencing shivering chills, intense sweating, or severe body aches?",
            "Do you have any associated symptoms such as cough, sore throat, or headache?"
        ],
        "blood_pressure": [
            "Was this blood pressure reading taken after resting quietly for at least 5 minutes in a seated position?",
            "Have you observed similar elevated readings on multiple different days, or is this the first measurement?",
            "Are you experiencing any acute symptoms such as severe headache, chest discomfort, shortness of breath, or blurred vision?",
            "Do you have a known history of high blood pressure or take any blood pressure medications?"
        ],
        "exertional_legs": [
            "Does the aching occur in your calf muscles after a specific walking distance and resolve with rest, or feel like generalized muscle soreness?",
            "Do you have any joint stiffness, visible swelling, or redness around your knees or ankles?",
            "Does the pain radiate from your lower back down your leg, or cause numbness/tingling?",
            "Did this pain begin following a new exercise routine, prolonged standing, or unaccustomed walking?"
        ],
        "polydipsia_thirst": [
            "Are you needing to urinate much more frequently, particularly waking multiple times during the night (nocturia)?",
            "Have you noticed unintended weight loss, increased hunger, or persistent unexplained fatigue?",
            "Have you been exposed to hot weather, intense physical exertion, or reduced fluid intake recently?",
            "Has a healthcare provider checked your fasting blood sugar or HbA1c level recently?"
        ],
        "post_prandial": [
            "Do you feel a burning sensation rising into your chest/throat (heartburn) or an aching fullness in your upper stomach?",
            "Have you noticed a sour/acid taste in your mouth or frequent burping after meals?",
            "Do symptoms improve with antacids, water, or avoiding spicy and acidic foods?",
            "Are you experiencing any nausea, vomiting, or dark/tarry bowel movements?"
        ]
    }

    DISEASE_QUESTIONS = {
        "Dengue Fever": [
            "Have you noticed any tiny red spots on your skin, nosebleeds, or bleeding gums?",
            "Do you have severe aching pain behind your eyes or intense bone/joint aches?",
            "Are you experiencing persistent vomiting or severe abdominal pain?"
        ],
        "Malaria": [
            "Do you experience periodic severe shivering chills followed by high fever and intense sweating?",
            "Have you recently traveled to a mosquito-prone region or had mosquito bites?",
            "Do you have severe fatigue, nausea, or headache accompanying the fever?"
        ],
        "Typhoid Fever": [
            "How many days has the fever persisted (e.g. continuous for >4–7 days)?",
            "Do you have stomach pain, diarrhea, constipation, or extreme weakness?",
            "Have you consumed unboiled water or outside food prior to onset?"
        ],
        "Common Cold": [
            "Do you have a runny or blocked nose, sneezing, and a scratchy sore throat?",
            "How many days have you had these symptoms (e.g. 1–3 days)?",
            "Is your temperature normal or only mildly elevated?"
        ],
        "Viral Fever": [
            "How many days have you had the fever and is it accompanied by generalized body aches?",
            "Do you have any associated cough, runny nose, or headache?",
            "Have you noticed any red spots, bleeding, or extreme lethargy?"
        ],
        "Normal Fever": [
            "How high is your temperature and have you had adequate oral fluids and rest?",
            "Are there any specific localized symptoms like cough, burning urination, or throat pain?",
            "How long has the temperature been elevated?"
        ],
        "Pneumonia": [
            "Are you coughing up thick yellow, green, or rust-colored phlegm?",
            "Do you feel sharp chest pain when taking a deep breath or coughing?",
            "Are you experiencing shortness of breath even while resting?"
        ],
        "Asthma": [
            "Do you hear a whistling or wheezing sound when breathing out?",
            "Are symptoms triggered by cold air, dust, exercise, or lying down at night?",
            "Have you been diagnosed with asthma or used a bronchodilator inhaler previously?"
        ],
        "Bronchitis": [
            "Is your cough producing thick clear or yellow mucus after an initial cold?",
            "Do you feel chest congestion or soreness behind your breastbone when coughing?",
            "Are you experiencing any shortness of breath at rest?"
        ],
        "Costochondritis": [
            "Is the pain sharp and tender when you press with your fingers over your ribs/breastbone?",
            "Does taking a deep breath, coughing, or twisting your torso make the pain sharper?",
            "Can you confirm there is no crushing pressure or pain radiating to your left arm or jaw?"
        ],
        "Acid Reflux": [
            "Do you feel a burning sensation in your chest/throat after eating or when lying flat?",
            "Have you noticed a sour or bitter fluid rising into your mouth?",
            "Do antacids or drinking water provide temporary relief?"
        ],
        "Gastritis": [
            "Is there a burning or aching pain in your upper abdomen after meals?",
            "Do you have bloating, nausea, or loss of appetite?",
            "Do you regularly take pain relievers (like ibuprofen) or spicy foods?"
        ],
        "Gastroenteritis": [
            "How many loose or watery bowel movements have you passed today?",
            "Are you able to keep oral fluids and ORS down without vomiting?",
            "Have you seen any blood or mucus in your stool?"
        ],
        "Constipation": [
            "How many days has it been since your last normal bowel movement?",
            "Are your stools hard, dry, and painful to pass?",
            "Are you experiencing abdominal bloating or gas cramps?"
        ],
        "Migraine": [
            "Is the headache pulsating or throbbing predominantly on one side of your head?",
            "Do bright lights, loud noises, or routine movement worsen the head pain?",
            "Did you experience any visual flashing lights, zig-zag lines, or nausea before the pain?"
        ],
        "Tension Headache": [
            "Does the headache feel like a tight band or heavy dull pressure around your forehead?",
            "Have you been experiencing muscle stiffness in your neck or shoulders?",
            "Has stress, long screen time, or lack of sleep triggered this headache?"
        ],
        "Sinusitis": [
            "Do you feel facial pressure, fullness, or pain over your cheekbones, forehead, or behind eyes?",
            "Do you have thick discolored nasal discharge and a blocked nose?",
            "Does bending forward increase the facial pressure?"
        ],
        "UTI": [
            "Do you feel a sharp burning or stinging pain during urination?",
            "Are you experiencing an urgent, frequent need to urinate small amounts?",
            "Do you have any lower abdominal discomfort, high fever, or back pain?"
        ],
        "Diabetes Type 2": [
            "Have you noticed excessive thirst, frequent nighttime urination, or unexplained fatigue?",
            "Have you had your fasting blood sugar or HbA1c checked recently?",
            "Is there any family history of diabetes or high blood glucose?"
        ],
        "Hypothyroidism": [
            "Are you experiencing chronic fatigue, unexplained weight gain, or feeling cold easily?",
            "Have you noticed dry skin, hair thinning, or constipation?",
            "Have you had your thyroid levels (TSH) tested recently?"
        ],
        "Anemia": [
            "Do you feel unusually fatigued, weak, or dizzy when standing up?",
            "Have you or others noticed pale skin, pale inner eyelids, or cold hands/feet?",
            "Do you get breathless after minor physical exertion like climbing stairs?"
        ],
        "Osteoarthritis": [
            "Are your joints (e.g. knees or hips) stiff for less than 30 minutes in the morning?",
            "Does joint aching worsen after prolonged walking, standing, or climbing stairs?",
            "Do you hear a crunching or clicking sound (crepitus) when moving the joint?"
        ],
        "Sciatica": [
            "Does the pain shoot or radiate from your lower back down your buttock and leg to your foot?",
            "Do you feel numbness, tingling ('pins and needles'), or weakness in your leg/foot?",
            "Does sitting for long periods or coughing worsen the shooting leg pain?"
        ]
    }

    DEFAULT_QUESTIONS = [
        "How many days have you been experiencing these symptoms?",
        "Have you taken any home remedies, hydration, or medications so far?",
        "Do you have any known allergies, existing medical conditions, or pregnancy?"
    ]

    def generate_questions(self, symptoms_text: str, disease_probs: List[Dict[str, Any]]) -> List[str]:
        st = str(symptoms_text).lower()

        # 1. Isolated Blood Pressure Reading
        if "bp" in st or "blood pressure" in st or ("140" in st and "90" in st) or "/90" in st or "/80" in st or "/100" in st:
            return self.SYMPTOM_SPECIFIC_QUESTIONS["blood_pressure"]

        # 2. Subjective Heat / Feeling Hot without measured fever
        if ("feel hot" in st or "feeling hot" in st or "body feels hot" in st or "burning up" in st) and "cough" not in st and "vomit" not in st and "stomach" not in st:
            return self.SYMPTOM_SPECIFIC_QUESTIONS["subjective_heat"]

        # 3. Exertional Leg / Musculoskeletal Symptoms
        if ("leg" in st or "legs" in st or "calf" in st or "feet" in st) and ("walk" in st or "stand" in st or "exercise" in st or "climb" in st):
            return self.SYMPTOM_SPECIFIC_QUESTIONS["exertional_legs"]

        # 4. Excessive Thirst / Polydipsia
        if "thirst" in st or "thirsty" in st or "drink water" in st or "drinking a lot" in st:
            return self.SYMPTOM_SPECIFIC_QUESTIONS["polydipsia_thirst"]

        # 5. Post-Prandial Discomfort / Spicy Food
        if ("spicy" in st or "after eating" in st or "after meals" in st) and ("stomach" in st or "uncomfortable" in st or "burn" in st or "heartburn" in st):
            return self.SYMPTOM_SPECIFIC_QUESTIONS["post_prandial"]

        # 6. Combined Respiratory & Febrile
        if ("fever" in st or "temperature" in st or "chills" in st) and ("cough" in st or "phlegm" in st or "throat" in st):
            return self.SYMPTOM_SPECIFIC_QUESTIONS["fever_cough"]
        
        # 7. Acute Febrile Sensation
        if "fever" in st or "temperature" in st or "chills" in st or "pyrexia" in st:
            return self.SYMPTOM_SPECIFIC_QUESTIONS["acute_febrile"]
        
        # 8. Respiratory / Cough
        if "cough" in st or "phlegm" in st or "mucus" in st or "sputum" in st:
            return self.SYMPTOM_SPECIFIC_QUESTIONS["cough"]
        
        # 9. Gastrointestinal / Abdominal
        if any(w in st for w in ["stomach", "vomit", "diarrhea", "abdomen", "loose stool", "acid", "reflux", "belly"]):
            return self.SYMPTOM_SPECIFIC_QUESTIONS["stomach_pain"]
        
        # 10. Urinary
        if any(w in st for w in ["urin", "burning", "pee", "dysuria", "bladder"]):
            return self.SYMPTOM_SPECIFIC_QUESTIONS["urinary"]
        
        # 11. Chest Discomfort
        if any(w in st for w in ["chest pain", "rib pain", "chest tightness", "chest pressure", "breastbone"]):
            return self.SYMPTOM_SPECIFIC_QUESTIONS["chest_pain"]
        
        # 12. Headache
        if any(w in st for w in ["headache", "head pain", "migraine", "temple"]):
            return self.SYMPTOM_SPECIFIC_QUESTIONS["headache"]
        
        # 13. Dizziness / Vertigo
        if any(w in st for w in ["dizzy", "dizziness", "vertigo", "spinning", "unsteady", "off balance"]):
            return self.SYMPTOM_SPECIFIC_QUESTIONS["dizziness"]
        
        # 14. Joint / Back Pain
        if any(w in st for w in ["joint", "knee", "back", "sciatica", "shoulder", "ankle", "stiffness"]):
            return self.SYMPTOM_SPECIFIC_QUESTIONS["joint_back"]
        
        # 15. Dermatological / Rash
        if any(w in st for w in ["rash", "itch", "hives", "skin", "spots", "pimples"]):
            return self.SYMPTOM_SPECIFIC_QUESTIONS["skin_rash"]

        # 16. Top Differential Candidate Questions
        if disease_probs:
            top_disease = disease_probs[0]["disease"]
            if top_disease in self.DISEASE_QUESTIONS:
                return self.DISEASE_QUESTIONS[top_disease]

        return self.DEFAULT_QUESTIONS