import json
import os

treatments_path = "backend/data/treatments.json"
scope_path = "backend/data/clinical_scope.json"

with open(treatments_path, "r", encoding="utf-8") as f:
    treatments = json.load(f)

with open(scope_path, "r", encoding="utf-8") as f:
    scope = json.load(f)

# Comprehensive Pain Treatments
new_treatments = {
    "Toothache / Dental Pulpitis": {
        "drug": "Paracetamol 500mg–1000mg or Ibuprofen 400mg + Clove Oil / Topical Benzocaine",
        "dosage": "Paracetamol 500–1000mg every 6h OR Ibuprofen 400mg every 8h with food. Apply 1–2 drops clove oil on cotton pellet to aching tooth cavity.",
        "duration": "1–2 days (Immediate emergency dental consultation required)",
        "explanation": "Dental pulpitis causes intense throbbing pain due to pulp inflammation or cavity decay. Oral analgesics and clove oil provide brief temporary relief while awaiting urgent professional dental restoration or endodontic therapy.",
        "lifestyle": [
            "Rinse mouth gently with warm salt water (1/2 tsp salt in 1 cup warm water) 3–4 times daily.",
            "Avoid very hot, cold, sweet, or acidic foods and drinks that trigger dentin sensitivity.",
            "Chew food on the opposite side of the mouth.",
            "Maintain gentle flossing to remove any trapped food debris around the affected tooth."
        ],
        "warnings": [
            "Do NOT place an aspirin tablet directly against the gum tissue (causes severe chemical burn).",
            "Seek emergency dental or hospital care immediately if experiencing facial swelling, eye swelling, difficulty swallowing, or high fever."
        ]
    },
    "Temporomandibular Joint (TMJ) Dysfunction": {
        "drug": "Topical Diclofenac Gel or Ibuprofen 400mg",
        "dosage": "Ibuprofen 400mg every 8h with meals for 3–5 days; apply topical Diclofenac gel gently over the preauricular TMJ area 2–3 times daily.",
        "duration": "3–5 days (Consult dentist or maxillofacial specialist if pain persists)",
        "explanation": "TMJ dysfunction results from masticatory muscle spasm, jaw clenching/bruxism, or articular disc displacement causing dull aching pain and joint clicking.",
        "lifestyle": [
            "Eat a soft-food diet (eggs, soups, yogurt, cooked vegetables) to rest the masticatory muscles.",
            "Apply moist warm compresses to the jaw muscles for 15 minutes 2–3 times daily.",
            "Avoid extreme jaw movements such as wide yawning, chewing gum, or biting hard foods.",
            "Practice gentle jaw relaxation exercises (tongue up against the roof of the mouth)."
        ],
        "warnings": [
            "Consult a dentist for custom dental bite splint evaluation if clenching teeth at night.",
            "Seek urgent evaluation if experiencing acute jaw lock (inability to open or close mouth)."
        ]
    },
    "Trigeminal Neuralgia": {
        "drug": "Physician-Prescribed Anticonvulsant (e.g. Carbamazepine) under Medical Supervision",
        "dosage": "Requires formal neurological evaluation and baseline blood tests (CBC, electrolytes) before initiation.",
        "duration": "Immediate specialist neurological referral required",
        "explanation": "Trigeminal neuralgia is a neuropathic disorder characterized by paroxysmal, unilateral electric-shock or stabbing facial pain along the fifth cranial nerve branches.",
        "lifestyle": [
            "Avoid known facial trigger factors (cold wind against the face, vigorous face washing, direct drafts).",
            "Wash the face gently using lukewarm water and soft cotton pads.",
            "Chew on the unaffected side of the mouth during meals.",
            "Keep a symptom diary tracking pain triggers and attack frequency."
        ],
        "warnings": [
            "Standard OTC painkillers (aspirin, acetaminophen, NSAIDs) have minimal efficacy for neuropathic pain.",
            "Seek urgent neurological consultation if facial numbness, weakness, or vision changes occur."
        ]
    },
    "Cervical Radiculopathy": {
        "drug": "Ibuprofen 400mg + Topical Diclofenac Gel",
        "dosage": "Ibuprofen 400mg every 8h with food for 5 days; apply Diclofenac gel to cervical paraspinal region 3 times daily.",
        "duration": "3–5 days (Consult neurologist or spine specialist if arm weakness develops)",
        "explanation": "Cervical radiculopathy occurs when a cervical nerve root is compressed or inflamed, sending shooting pain, numbness, or tingling down the shoulder, arm, or hand.",
        "lifestyle": [
            "Maintain neutral cervical spine alignment; avoid prolonged downward neck flexion (text neck).",
            "Use a contoured cervical orthopedic pillow during sleep.",
            "Apply gentle heat or ice pack to the neck for 15–20 minutes several times daily.",
            "Avoid heavy lifting, overhead sports, or rapid neck manipulation."
        ],
        "warnings": [
            "Seek immediate medical care if you develop progressive arm weakness, clumsiness dropping objects, or gait imbalance."
        ]
    },
    "Rotator Cuff Tendinitis": {
        "drug": "Topical Diclofenac Gel (1%–2%) + Paracetamol 500mg",
        "dosage": "Apply Diclofenac gel to anterior/lateral shoulder 3–4 times daily; Paracetamol 500mg up to 3 times daily with food.",
        "duration": "5–7 days (Consult orthopedic specialist/physiotherapist)",
        "explanation": "Rotator cuff tendinitis and subacromial impingement involve inflammation of the supraspinatus tendon causing sharp or aching pain exacerbated by overhead reach.",
        "lifestyle": [
            "Practice Codman pendulum exercises (gentle circular arm swinging while bent at the waist).",
            "Apply an ice pack wrapped in a towel for 15 minutes after activity.",
            "Avoid overhead lifting, throwing, or sleeping directly on the painful shoulder.",
            "Maintain upright thoracic posture to widen the subacromial space."
        ],
        "warnings": [
            "Seek urgent evaluation if there is sudden complete loss of active arm abduction after trauma (acute rotator cuff tear)."
        ]
    },
    "Golfer's Elbow": {
        "drug": "Topical Diclofenac Gel (1%–2%) + Paracetamol 500mg",
        "dosage": "Apply Diclofenac gel to medial epicondyle (inner elbow) 3 times daily; Paracetamol 500mg orally as needed for pain.",
        "duration": "5–7 days (Consult physiotherapist if persistent)",
        "explanation": "Medial epicondylitis (Golfer's Elbow) is an overuse tendinopathy of the wrist flexor and pronator tendon origins at the inner elbow.",
        "lifestyle": [
            "Rest from repetitive wrist flexion, heavy gripping, and forearm pronation activities.",
            "Apply ice massage over the inner elbow for 10 minutes 2–3 times daily.",
            "Use a forearm counterforce strap positioned 2 inches below the medial elbow crease.",
            "Perform gentle wrist extensor and flexor stretching."
        ],
        "warnings": [
            "Avoid painful gripping activities that reproduce sharp medial elbow pain."
        ]
    },
    "De Quervain Tenosynovitis": {
        "drug": "Topical Diclofenac Gel (1%–2%) + Paracetamol 500mg",
        "dosage": "Apply Diclofenac gel over radial styloid (base of thumb) 3 times daily; Paracetamol 500mg orally every 6–8h as needed.",
        "duration": "5–7 days (Consult orthopedic hand specialist)",
        "explanation": "De Quervain's tenosynovitis is painful inflammation of the abductor pollicis longus and extensor pollicis brevis tendon sheaths at the radial wrist.",
        "lifestyle": [
            "Wear a thumb spica splint to immobilize the thumb and wrist during flare-ups.",
            "Apply ice packs for 15 minutes 2–3 times daily over the radial wrist.",
            "Avoid repetitive thumb texting, wringing motions, and pinching.",
            "Adopt ergonomic neutral wrist posture when using a keyboard or mouse."
        ],
        "warnings": [
            "Do not perform forceful Finkelstein maneuvers when inflamed."
        ]
    },
    "Piriformis Syndrome": {
        "drug": "Topical Diclofenac Gel + Paracetamol 500mg–650mg",
        "dosage": "Paracetamol 500–650mg every 6–8h with food; apply Diclofenac gel deeply over the tender buttock region 3 times daily.",
        "duration": "5–7 days (Consult physiotherapist)",
        "explanation": "Piriformis syndrome occurs when the piriformis muscle in the buttock spasms and compresses the adjacent sciatic nerve, causing buttock ache and leg radiation.",
        "lifestyle": [
            "Perform seated figure-4 piriformis stretches for 30 seconds, 3 repetitions per side.",
            "Avoid sitting on hard chairs or keeping a thick wallet in the back pocket.",
            "Apply moist heat or use a foam roller / tennis ball gently across the buttock gluteal muscles.",
            "Take frequent standing breaks every 30–45 minutes during desk work."
        ],
        "warnings": [
            "Seek immediate medical care if you develop numbness in the saddle/groin area or changes in bowel/bladder control."
        ]
    },
    "Trochanteric Bursitis": {
        "drug": "Topical Diclofenac Gel (1%–2%) + Paracetamol 500mg",
        "dosage": "Apply Diclofenac gel over the outer lateral hip 3 times daily; Paracetamol 500mg orally up to 3 times daily with food.",
        "duration": "5–7 days (Consult orthopedic specialist)",
        "explanation": "Greater trochanteric pain syndrome (trochanteric bursitis) causes sharp or aching lateral hip pain exacerbated by lying on the side or climbing stairs.",
        "lifestyle": [
            "Sleep on the unaffected side with a pillow between knees to align hip adduction.",
            "Avoid crossing legs when seated.",
            "Apply ice packs over the lateral hip for 15 minutes after walking.",
            "Perform gentle iliotibial band and gluteal stretching."
        ],
        "warnings": [
            "Consult a physician for localized ultrasound or corticosteroid injection consideration if conservative care fails."
        ]
    },
    "Hamstring Strain": {
        "drug": "Paracetamol 500mg + Topical Diclofenac Gel",
        "dosage": "Apply Diclofenac gel over the posterior thigh 3 times daily; Paracetamol 500mg every 6h with food as needed.",
        "duration": "5–7 days (Consult sports physiotherapist)",
        "explanation": "Hamstring muscle strain involves acute micro-tears in the posterior thigh muscles during sprinting, kicking, or sudden lunging.",
        "lifestyle": [
            "Follow RICE protocol (Rest from running/sprinting, Ice for 15–20 mins every 3 hours, Compression thigh sleeve, Elevation).",
            "Avoid aggressive passive stretching in the first 48 hours to prevent tear enlargement.",
            "Gradually initiate pain-free isometric hamstring contractions after 72 hours.",
            "Warm up dynamically prior to future athletic activities."
        ],
        "warnings": [
            "Seek urgent evaluation if there is an audible 'pop' with large hematoma or inability to walk."
        ]
    },
    "Shin Splints": {
        "drug": "Paracetamol 500mg + Topical Diclofenac Gel",
        "dosage": "Apply Diclofenac gel along the anterior/medial tibia 3 times daily; Paracetamol 500mg every 6h as needed for pain.",
        "duration": "5–7 days (Consult sports medicine specialist)",
        "explanation": "Medial tibial stress syndrome (Shin Splints) is periosteal inflammation along the tibia caused by repetitive high-impact loading and poor shock absorption.",
        "lifestyle": [
            "Immediately substitute high-impact running with low-impact cross-training (swimming, cycling).",
            "Apply ice cup massage directly along the shin bone for 10–12 minutes post-activity.",
            "Wear supportive athletic footwear with shock-absorbing orthotic insoles.",
            "Perform calf and Achilles tendon stretching twice daily."
        ],
        "warnings": [
            "Seek medical imaging (X-ray/MRI) if localized focal bone tenderness persists to rule out tibial stress fracture."
        ]
    },
    "Achilles Tendinitis": {
        "drug": "Topical Diclofenac Gel (1%–2%) + Paracetamol 500mg",
        "dosage": "Apply Diclofenac gel over the Achilles tendon 3 times daily; Paracetamol 500mg orally every 6–8h with food.",
        "duration": "5–7 days (Consult physiotherapist)",
        "explanation": "Achilles tendinitis is overuse inflammation of the calcaneal tendon causing stiffness and aching pain behind the ankle, especially with the first morning steps.",
        "lifestyle": [
            "Perform eccentric heel drops on a step (Alfredson protocol) as guided by a physiotherapist.",
            "Wear a slight heel lift (5–10mm) in shoes to reduce tension on the Achilles tendon.",
            "Apply an ice pack for 15 minutes after walking or standing.",
            "Avoid flat footwear, barefoot walking, or uphill running during the acute recovery phase."
        ],
        "warnings": [
            "Seek emergency care immediately if you hear a loud 'snap' with sudden severe pain and inability to push off the toes (Achilles tendon rupture)."
        ]
    },
    "Calf Muscle Cramp": {
        "drug": "Oral Rehydration Electrolyte Solution + Magnesium & Potassium rich fluids",
        "dosage": "Drink 300–500ml oral electrolyte rehydration solution; Paracetamol 500mg once if residual soreness persists.",
        "duration": "Acute relief (within minutes to hours)",
        "explanation": "Acute calf muscle cramps (gastrocnemius spasm) are involuntary, painful striated muscle contractions triggered by dehydration, electrolyte depletion, or muscle fatigue.",
        "lifestyle": [
            "Immediately perform passive dorsiflexion: gently pull the toes toward the knee while keeping the knee straight.",
            "Massage the contracted muscle firmly with upward strokes.",
            "Apply a warm moist towel or heating pad to relax the cramped muscle.",
            "Maintain daily hydration and consume potassium/magnesium rich foods (bananas, coconut water, nuts)."
        ],
        "warnings": [
            "Seek urgent medical evaluation if calf pain is accompanied by unilateral calf swelling, warmth, and redness (to rule out deep vein thrombosis / DVT)."
        ]
    },
    "Abdominal Colic": {
        "drug": "Dicyclomine 10–20mg (Prescription Antispasmodic) or Peppermint Oil Capsules + ORS",
        "dosage": "Consult a physician for prescription antispasmodic; sip Oral Rehydration Salts slowly for electrolyte balance.",
        "duration": "1–2 days (Consult a physician for clinical assessment)",
        "explanation": "Abdominal colic refers to wave-like spasmodic visceral pain caused by smooth muscle contraction in hollow organs (bowel, biliary, or urinary tract).",
        "lifestyle": [
            "Apply a warm water bottle or heating pad over the abdomen for comfort.",
            "Drink warm clear fluids (ginger tea, light broth, ORS) in small, frequent sips.",
            "Avoid fatty, fried, spicy, or high-fiber foods during active cramping.",
            "Rest in a comfortable curled fetal position to ease abdominal wall tension."
        ],
        "warnings": [
            "Seek immediate emergency care if experiencing rigid abdomen, severe localized right lower quadrant pain, high fever, or blood in stool."
        ]
    },
    "Dysmenorrhea": {
        "drug": "Mefenamic Acid 500mg (or Ibuprofen 400mg) + Paracetamol 500mg",
        "dosage": "Mefenamic acid 500mg three times daily with food at the onset of menstruation (or Ibuprofen 400mg every 8 hours).",
        "duration": "2–3 days during peak menses",
        "explanation": "Primary dysmenorrhea involves cramping pelvic and lower abdominal pain mediated by excessive endometrial prostaglandin release during menstruation.",
        "lifestyle": [
            "Apply a warm heating pad or warm water bottle over the lower abdomen and pelvis.",
            "Engage in light aerobic exercise (gentle walking or yoga) to promote pelvic circulation.",
            "Stay well-hydrated and reduce intake of salty, sugary, and caffeinated beverages.",
            "Rest with knees bent upward to relieve pelvic strain."
        ],
        "warnings": [
            "Consult a gynecologist if pain is progressively worsening, unresponsive to NSAIDs, or accompanied by abnormal bleeding."
        ]
    },
    "Renal Colic": {
        "drug": "Physician-Prescribed NSAID Analgesia (e.g. Ketorolac or Diclofenac) + Antispasmodic",
        "dosage": "Requires immediate medical evaluation, urinalysis, and renal ultrasound or CT KUB scan.",
        "duration": "Immediate hospital/emergency clinical consultation",
        "explanation": "Renal colic is severe, sharp, spasmodic flank pain that radiates anteriorly to the groin, caused by urinary obstruction from a migrating kidney stone.",
        "lifestyle": [
            "Maintain oral fluid intake (2–3 liters of water per day) if not vomiting.",
            "Filter urine through a fine strainer to catch any passed stones for laboratory analysis.",
            "Rest in a comfortable position and apply mild warmth to the flank."
        ],
        "warnings": [
            "Seek immediate emergency medical care if renal colic is accompanied by fever, chills, intractable vomiting, or inability to pass urine."
        ]
    },
    "Peripheral Neuropathy": {
        "drug": "B-Complex Vitamins (B1, B6, B12) + Alpha-Lipoic Acid (Specialist Neuropathic Care)",
        "dosage": "Vitamin B-Complex tablet once daily with food; formal physician consult for neuropathic agents (Gabapentin/Pregabalin) if severe.",
        "duration": "Ongoing management under physician supervision",
        "explanation": "Peripheral neuropathy involves burning, tingling, or numbness in a stocking-glove distribution (feet and hands), commonly secondary to diabetes, nutritional deficiencies, or nerve compression.",
        "lifestyle": [
            "Inspect feet daily for cuts, blisters, redness, or pressure sores.",
            "Wear well-fitting, cushioned, seamless socks and supportive protective shoes.",
            "Test bath water temperature with the elbow to prevent accidental scalding.",
            "Maintain tight control of blood glucose levels if diabetic, and avoid alcohol consumption."
        ],
        "warnings": [
            "Schedule regular diabetic foot examinations with a podiatrist or physician.",
            "Seek immediate care for any non-healing foot ulcer or infection."
        ]
    },
    "Fibromyalgia": {
        "drug": "Multidisciplinary Care + Low-Dose Analgesic Support (Paracetamol 500mg)",
        "dosage": "Paracetamol 500mg as needed for acute flare; primary management relies on non-pharmacological pacing and physician-directed neuromodulators.",
        "duration": "Chronic care coordination with rheumatologist",
        "explanation": "Fibromyalgia is a nociplastic pain syndrome characterized by chronic widespread musculoskeletal pain, sleep disturbances, fatigue, and cognitive fog.",
        "lifestyle": [
            "Engage in gentle, gradual low-impact aerobic exercise (walking, warm water hydrotherapy, tai chi).",
            "Establish strict sleep hygiene routines (consistent bedtimes, dark cool room, no screens).",
            "Practice stress-reduction techniques (mindfulness meditation, progressive muscle relaxation).",
            "Pace daily activities to prevent post-exertional symptom flares."
        ],
        "warnings": [
            "Avoid high-dose opioids and chronic sedatives, which carry high dependence risk without long-term efficacy in nociplastic pain."
        ]
    },
    "Coccydynia": {
        "drug": "Topical Diclofenac Gel + Paracetamol 500mg",
        "dosage": "Apply Diclofenac gel gently over the sacrococcygeal area 2–3 times daily; Paracetamol 500mg orally with food as needed.",
        "duration": "5–7 days (Consult orthopedic specialist)",
        "explanation": "Coccydynia is localized pain at the tailbone (coccyx), often aggravated by prolonged sitting, rising from a seated position, or after a fall.",
        "lifestyle": [
            "Use a coccyx cut-out cushion (donut or wedge cushion) to eliminate direct pressure on the tailbone when sitting.",
            "Lean slightly forward when seated to shift weight to the ischial tuberosities.",
            "Apply ice packs for 15 minutes 2–3 times daily during acute flare-ups.",
            "Avoid prolonged sitting on hard or unyielding surfaces."
        ],
        "warnings": [
            "Seek medical imaging (X-ray) if pain followed a significant fall or direct trauma to exclude coccygeal fracture."
        ]
    }
}

# Update treatments
for k, v in new_treatments.items():
    treatments[k] = v

with open(treatments_path, "w", encoding="utf-8") as f:
    json.dump(treatments, f, indent=2, ensure_ascii=False)

print(f"Successfully updated {treatments_path} with {len(new_treatments)} pain conditions. Total: {len(treatments)}")

# Comprehensive Pain Scope Entries
new_scope_conditions = {
    "Toothache / Dental Pulpitis": {
        "category": "CLINICIAN_REVIEW_REQUIRED",
        "home_care_eligible": False,
        "required_symptoms": ["toothache", "throbbing dental pain", "tooth sensitivity"],
        "red_flags": ["facial swelling", "submandibular swelling (Ludwig angina)", "difficulty breathing/swallowing", "high fever"],
        "escalation_level": "DENTAL_EMERGENCY",
        "diagnostic_tests": ["Dental Periapical Radiograph (X-Ray)", "Dental Pulp Vitality Testing"],
        "guideline_citation": "ADA Clinical Practice Guidelines on Dental Pain"
    },
    "Temporomandibular Joint (TMJ) Dysfunction": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["jaw pain", "tmj pain", "jaw clicking", "jaw soreness"],
        "red_flags": ["acute jaw locking", "inability to open mouth < 25mm", "facial trauma"],
        "escalation_level": "NONE",
        "guideline_citation": "AAOP Guidelines on Orofacial Pain"
    },
    "Trigeminal Neuralgia": {
        "category": "CLINICIAN_REVIEW_REQUIRED",
        "home_care_eligible": False,
        "required_symptoms": ["electric shock facial pain", "stabbing facial pain", "unilateral face pain"],
        "red_flags": ["sensory loss over face", "corneal reflex loss", "motor weakness"],
        "escalation_level": "CLINICIAN_REVIEW_REQUIRED",
        "diagnostic_tests": ["Brain MRI with CISS/FIESTA sequence (Neurovascular conflict)"],
        "guideline_citation": "AAN / EFNS Guidelines on Trigeminal Neuralgia"
    },
    "Cervical Radiculopathy": {
        "category": "CLINICIAN_REVIEW_REQUIRED",
        "home_care_eligible": False,
        "required_symptoms": ["shooting arm pain", "neck pain radiating down arm", "cervical numbness"],
        "red_flags": ["progressive motor weakness in arm", "myelopathic signs (hyperreflexia, gait instability)"],
        "escalation_level": "CLINICIAN_REVIEW_REQUIRED",
        "diagnostic_tests": ["Cervical Spine MRI", "Electromyography / Nerve Conduction Study (EMG/NCS)"],
        "guideline_citation": "NASS Clinical Guidelines for Cervical Radiculopathy"
    },
    "Rotator Cuff Tendinitis": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["shoulder pain", "pain with overhead reach", "subacromial tenderness"],
        "red_flags": ["complete inability to elevate arm after fall", "referred cardiac chest/shoulder pain"],
        "escalation_level": "NONE",
        "diagnostic_tests": ["Shoulder Ultrasound", "Shoulder MRI if persistent"],
        "guideline_citation": "AAOS Management of Rotator Cuff Injuries"
    },
    "Golfer's Elbow": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["inner elbow pain", "medial epicondyle tenderness", "wrist flexion pain"],
        "red_flags": ["ulnar nerve paresthesia in 4th/5th digits", "inability to bend elbow"],
        "escalation_level": "NONE",
        "guideline_citation": "AAOS Elbow Tendinopathy Guidelines"
    },
    "De Quervain Tenosynovitis": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["radial wrist pain", "thumb pain", "pain on grasping"],
        "red_flags": ["sensory numbness over dorsal thumb", "visible tendon sheath rupture"],
        "escalation_level": "NONE",
        "guideline_citation": "ASSH De Quervain Tendinopathy"
    },
    "Piriformis Syndrome": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["buttock pain", "deep aching gluteal pain", "pain with sitting"],
        "red_flags": ["cauda equina syndrome", "bilateral leg numbness", "urinary retention"],
        "escalation_level": "NONE",
        "guideline_citation": "AAPM&R Musculoskeletal Practice Guidelines"
    },
    "Trochanteric Bursitis": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["lateral hip pain", "outer hip tenderness", "pain lying on side"],
        "red_flags": ["inability to bear weight", "fever with hot swollen hip joint (septic bursitis)"],
        "escalation_level": "NONE",
        "guideline_citation": "AAOS Hip and Pelvis Care"
    },
    "Hamstring Strain": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["posterior thigh pain", "hamstring soreness", "pain during sprinting"],
        "red_flags": ["large palpable tendon defect with massive hematoma", "complete inability to walk"],
        "escalation_level": "NONE",
        "guideline_citation": "BJSM Hamstring Injury Guidelines"
    },
    "Shin Splints": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["shin pain", "pain along shin bone", "tibial soreness after running"],
        "red_flags": ["focal point tenderness with localized swelling (stress fracture)", "anterior compartment tension/numbness"],
        "escalation_level": "NONE",
        "guideline_citation": "ACSM Shin Splints Consensus"
    },
    "Achilles Tendinitis": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["heel pain", "pain behind ankle", "achilles tendon morning stiffness"],
        "red_flags": ["sudden loud snap with inability to plantarflex (Achilles tendon rupture)"],
        "escalation_level": "NONE",
        "guideline_citation": "AAOS Achilles Tendinopathy Clinical Summary"
    },
    "Calf Muscle Cramp": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["calf cramp", "calf muscle spasm", "painful tightening in calf"],
        "red_flags": ["unilateral calf swelling, warmth, and erythema (DVT risk)", "homan sign positive"],
        "escalation_level": "NONE",
        "guideline_citation": "AAFP Muscle Cramp Management"
    },
    "Abdominal Colic": {
        "category": "CLINICIAN_REVIEW_REQUIRED",
        "home_care_eligible": False,
        "required_symptoms": ["abdominal cramping", "colicky stomach pain", "wave-like belly pain"],
        "red_flags": ["rigid abdomen", "rebound tenderness", "high fever", "peritoneal signs"],
        "escalation_level": "CLINICIAN_REVIEW_REQUIRED",
        "diagnostic_tests": ["Abdominal Ultrasound", "Complete Blood Count (CBC)"],
        "guideline_citation": "ACG Abdominal Pain Evaluation"
    },
    "Dysmenorrhea": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["menstrual cramps", "lower abdominal pain with period", "pelvic cramping"],
        "red_flags": ["acute severe unilateral pelvic pain (ectopic pregnancy / ovarian torsion)", "heavy bleeding with clots and syncope"],
        "escalation_level": "NONE",
        "guideline_citation": "ACOG Practice Bulletin on Dysmenorrhea"
    },
    "Renal Colic": {
        "category": "EMERGENCY_ESCALATION",
        "home_care_eligible": False,
        "required_symptoms": ["severe flank pain", "pain radiating to groin", "colicky side pain"],
        "red_flags": ["fever with chills (infected hydronephrosis - urological emergency)", "anuria"],
        "escalation_level": "EMERGENCY_ESCALATION",
        "diagnostic_tests": ["Non-contrast CT KUB", "Urinalysis", "Renal Function Tests (BUN/Creatinine)"],
        "guideline_citation": "EAU Guidelines on Urolithiasis"
    },
    "Peripheral Neuropathy": {
        "category": "CLINICIAN_REVIEW_REQUIRED",
        "home_care_eligible": False,
        "required_symptoms": ["burning feet", "pins and needles in feet", "numbness in toes/fingers"],
        "red_flags": ["rapidly ascending motor weakness", "diabetic foot ulcer / skin breakdown"],
        "escalation_level": "CLINICIAN_REVIEW_REQUIRED",
        "diagnostic_tests": ["Fasting Blood Glucose / HbA1c", "Serum Vitamin B12", "Nerve Conduction Studies"],
        "guideline_citation": "ADA Neuropathy Guidelines / AAN Diabetic Neuropathy"
    },
    "Fibromyalgia": {
        "category": "CLINICIAN_REVIEW_REQUIRED",
        "home_care_eligible": False,
        "required_symptoms": ["widespread body pain", "chronic musculoskeletal pain", "unexplained fatigue"],
        "red_flags": ["inflammatory joint swelling", "temporal artery tenderness", "unexplained weight loss"],
        "escalation_level": "CLINICIAN_REVIEW_REQUIRED",
        "diagnostic_tests": ["ESR / CRP", "Thyroid Function Tests (TSH)", "Complete Blood Count"],
        "guideline_citation": "ACR Diagnostic Criteria for Fibromyalgia / EULAR Revised Guidelines"
    },
    "Coccydynia": {
        "category": "HOME_CARE_SUPPORTED",
        "home_care_eligible": True,
        "required_symptoms": ["tailbone pain", "coccyx soreness", "pain sitting on hard chair"],
        "red_flags": ["sacral numbness", "cauda equina symptoms", "mass or draining sinus over sacrum"],
        "escalation_level": "NONE",
        "guideline_citation": "NICE Guidelines on Coccydynia"
    }
}

conditions_dict = scope.setdefault("conditions", {})
for k, v in new_scope_conditions.items():
    conditions_dict[k] = v

with open(scope_path, "w", encoding="utf-8") as f:
    json.dump(scope, f, indent=2, ensure_ascii=False)

print(f"Successfully updated {scope_path} with {len(new_scope_conditions)} pain conditions. Total: {len(conditions_dict)}")
