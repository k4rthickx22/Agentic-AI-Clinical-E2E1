"""
Script to update and standardize all lifestyle recommendations across all 74 diseases in treatments.json.
Ensures 100% pure lifestyle medicine (diet, hydration, sleep, posture, physical rehabilitation, thermal therapy).
Completely removes inappropriate drug mentions and switching advice (such as 'Avoid NSAIDs — switch to Paracetamol').
"""

import json
import os

LIFESTYLE_RECOMMENDATIONS = {
    # ── 1. Febrile & Acute Infectious Presentations ────────────────────────
    "Viral Fever": [
        "Drink at least 2.5 to 3 liters of fluids (warm water, tender coconut water, clear broths) daily to maintain hydration",
        "Take complete physical rest for 2 to 3 days to conserve energy for immune defense",
        "Eat light, easily digestible, warm meals (rice gruel, steamed vegetables, mild lentil soup)",
        "Monitor body temperature every 4 to 6 hours and log readings",
        "Wear loose, lightweight cotton clothing and keep the room well-ventilated",
        "Apply lukewarm water sponging to the forehead and body if feeling uncomfortably warm (avoid cold water baths)"
    ],
    "Bacterial Fever": [
        "Maintain high oral fluid intake with electrolyte-rich solutions and clean water to assist metabolic recovery",
        "Ensure 8 to 10 hours of uninterrupted bed rest to support cellular immune response",
        "Consume nutrient-dense, easily digestible foods rich in lean proteins and vitamins",
        "Track temperature and pulse rate every 4 hours until fever stabilizes",
        "Maintain good personal hygiene, frequent handwashing, and a clean, comfortable recovery room"
    ],
    "Acute Febrile Illness": [
        "Maintain continuous oral hydration with clean water, coconut water, and fresh diluted juices",
        "Rest adequately and avoid any strenuous physical or mental exertion",
        "Eat freshly prepared, light, and nutritious home-cooked meals in modest portions",
        "Monitor body temperature twice daily and maintain a daily symptom chart",
        "Wear breathable, lightweight clothing and maintain comfortable room ventilation",
        "Use gentle lukewarm sponge baths to alleviate thermal discomfort if needed"
    ],
    "Normal Fever": [
        "Maintain liberal oral fluid intake (water, warm herbal infusions, electrolyte drinks)",
        "Ensure adequate bed rest and avoid fatigue or physical strain",
        "Eat mild, nourishing, easy-to-digest home meals",
        "Monitor temperature regularly and note any emerging symptom changes",
        "Keep the bedroom well-ventilated at a comfortable ambient temperature (20–22°C)"
    ],
    "Common Cold": [
        "Perform facial steam inhalation for 10 minutes 2 to 3 times daily to relieve nasal congestion",
        "Gargle with warm saline water (1/2 teaspoon salt in 1 cup warm water) 3 to 4 times daily for throat comfort",
        "Drink warm soothing fluids frequently (warm water with ginger and lemon, mild broths, herbal teas)",
        "Ensure 8 or more hours of sound sleep with the head slightly elevated on an extra pillow",
        "Avoid icy beverages, air conditioner drafts, and direct exposure to cold winds",
        "Wash hands frequently with soap and water to prevent transmitting the virus to others"
    ],
    "Influenza": [
        "Isolate in a dedicated, well-ventilated room to prevent viral transmission to household members",
        "Take complete bed rest for at least 3 to 5 days until systemic body aches and fever abate",
        "Drink 2.5 to 3 liters of warm fluids daily (clear chicken or vegetable broths, herbal teas, electrolyte water)",
        "Monitor body temperature and respiratory rate every 6 hours",
        "Wear a protective mask if moving through shared household spaces",
        "Disinfect frequently touched surfaces (doorknobs, phones, switches) daily"
    ],
    "Bronchitis": [
        "Inhale warm steam for 10 to 15 minutes twice daily to moisten bronchial airways and thin thick mucus",
        "Drink 2 to 3 liters of warm fluids daily to facilitate easy expectoration of bronchial secretions",
        "Strictly avoid active tobacco smoking, secondhand smoke, dust, and toxic airborne fumes",
        "Sleep in a semi-upright position with head and torso elevated to reduce nighttime coughing spells",
        "Use a cool-mist room humidifier to maintain comfortable ambient moisture",
        "Avoid cold, dry air exposure; wear a light scarf or mask covering the mouth and nose when outdoors"
    ],
    "Dengue Fever": [
        "Drink oral rehydration solutions (ORS), tender coconut water, and fresh fruit juices continuously throughout the day",
        "Strictly adhere to complete bed rest — avoid any heavy lifting, physical exertion, or sports",
        "Consume soft, bland, nutrient-dense foods (khichdi, mild porridge, vegetable purees)",
        "Sleep under mosquito bed nets and use window screens to prevent further mosquito transmission",
        "Avoid any vigorous tooth brushing, contact sports, or activities carrying a risk of physical trauma or bleeding",
        "Maintain calm surroundings and attend scheduled outpatient clinical lab checkups"
    ],
    "Typhoid Fever": [
        "Drink strictly boiled, filtered, or bottled drinking water at all times",
        "Consume only freshly cooked, piping-hot meals; strictly avoid raw salads, unpeeled fruits, and street foods",
        "Take complete physical bed rest to facilitate intestinal mucosal healing and conserve systemic strength",
        "Wash hands thoroughly with soap and water before handling food and immediately after using the restroom",
        "Use gentle lukewarm sponge baths to cool down if temperature spikes uncomfortably",
        "Eat high-calorie, low-residue soft foods (steamed rice, boiled potatoes, strained vegetable soups)"
    ],
    "Malaria": [
        "Drink abundant clean fluids, ORS, and warm soups to counteract fluid loss from severe shivering and sweating cycles",
        "Maintain absolute bed rest in a quiet, temperate room throughout the acute fever paroxysms",
        "Sleep inside insecticide-treated mosquito bed nets (ITNs) every night without exception",
        "Wear long-sleeved protective clothing and apply mosquito repellent during dawn and dusk hours",
        "Eliminate any standing water containers, planters, or puddles in and around your living premises"
    ],
    "Pneumonia": [
        "Strictly observe bed rest in a comfortable semi-reclined posture to optimize lung volume expansion",
        "Drink 8 to 10 glasses of warm water and clear broths daily to loosen and liquefy pulmonary secretions",
        "Consume small, high-protein, calorie-rich meals (pureed lentils, soft scrambled eggs, vegetable broths)",
        "Perform slow, gentle deep breathing exercises and controlled coughing techniques to keep air passages clear",
        "Completely avoid all exposure to tobacco smoke, fireplace soot, cooking fumes, and cold damp drafts",
        "Pace all activities slowly and rest immediately whenever feeling short of breath"
    ],
    "Bacterial Infection": [
        "Maintain rigorous systemic rest to allow cellular and humoral immune mechanisms to clear the infection",
        "Drink liberal quantities of clean water and warm fluids to aid metabolic filtration and toxin clearance",
        "Consume natural probiotic-rich foods (plain unsweetened yogurt, fermented foods) to sustain healthy gut microflora",
        "Practice meticulous hand hygiene and keep the living space hygienic and well-aired",
        "Eat a well-rounded diet with colorful vegetables, fruits, and lean protein to replenish micronutrient reserves"
    ],

    # ── 2. Respiratory & ENT Conditions ─────────────────────────────────────
    "Asthma": [
        "Identify and strictly minimize exposure to personal asthma triggers (dust mites, animal dander, pollen, cold drafts)",
        "Use an air purifier equipped with a HEPA filter in the bedroom and keep indoor humidity between 30% and 50%",
        "Encase pillows and mattresses in zippered allergen-proof dust covers; wash bed linens weekly in hot water (60°C)",
        "Warm up with gentle low-intensity aerobic movement for 10 to 15 minutes before exercising in warm, humid air",
        "Practice pursed-lip and diaphragmatic breathing techniques to promote controlled alveolar ventilation",
        "Avoid active and passive tobacco smoke, wood-burning stoves, chemical aerosol sprays, and harsh air fresheners"
    ],
    "Sinusitis": [
        "Perform gentle saline nasal irrigation using a Neti pot or sterile nasal rinse twice daily to clear sinus pathways",
        "Inhale steam with a towel tent for 10 to 15 minutes 2 to 3 times daily to promote sinus ostium drainage",
        "Apply a warm, moist towel compress across the forehead, cheeks, and bridge of the nose for 10 minutes",
        "Stay well hydrated with warm water and herbal teas to decrease the viscosity of sinus mucus",
        "Sleep with the head of your bed elevated by 15 to 20 cm to prevent nighttime sinus vascular engorgement",
        "Avoid sudden temperature transitions, dry air environments, and cigarette smoke exposure"
    ],
    "Tonsillitis": [
        "Gargle gently with warm saline water (1/2 teaspoon table salt in 1 cup warm water) 3 to 4 times daily",
        "Drink plenty of warm, soothing liquids such as clear broths, warm water with honey, and non-acidic herbal teas",
        "Choose soft, smooth, non-irritating foods (lukewarm oatmeal, vegetable purees, yogurt, chilled smoothies)",
        "Rest your vocal cords — avoid shouting, prolonged speaking, or whispering (which strains laryngeal tissues)",
        "Run a cool-mist bedside humidifier to prevent nocturnal drying of inflamed pharyngeal membranes"
    ],
    "Ear Infection": [
        "Keep the affected ear strictly dry — avoid swimming and place a clean cotton ball coated with petroleum jelly in the outer ear during bathing",
        "Apply a soothing, dry warm compress (such as a warm washcloth or warm water bottle wrapped in a towel) over the outer ear for 15 minutes",
        "Rest with the head and upper body slightly elevated on two pillows to facilitate Eustachian tube drainage",
        "Strictly avoid inserting cotton-tipped swabs (Q-tips), fingers, hairpins, or any objects into the ear canal",
        "Avoid forceful nose blowing — blow one nostril gently at a time to prevent retrograde middle ear pressure"
    ],

    # ── 3. Gastrointestinal & Abdominal Conditions ──────────────────────────
    "Gastritis": [
        "Eat smaller, more frequent, evenly spaced meals — avoid prolonged fasting, skipped meals, or heavy feasts",
        "Eliminate gastric mucosal irritants: strictly avoid deeply fried, oily, spicy, acidic foods, citrus fruits, and carbonated sodas",
        "Remain upright for at least 2 to 3 hours after eating — never lie down immediately following a meal",
        "Elevate the head of your bed by 15 to 20 cm (6 to 8 inches) using bed risers or a wedge cushion",
        "Completely abstain from tobacco smoking and alcohol consumption, both of which erode the protective gastric lining",
        "Practice daily relaxation techniques (slow diaphragmatic breathing, meditation) as stress markedly spikes gastric acid production"
    ],
    "Acid Reflux": [
        "Identify and avoid common reflux-triggering foods: caffeine, dark chocolate, mint, citrus, onions, garlic, and fatty meals",
        "Eat modest portion sizes and chew food slowly and thoroughly",
        "Do not eat any snacks or meals within 3 hours of your planned bedtime",
        "Elevate the head of your bed by 20 cm (8 inches) to utilize gravity against nocturnal esophageal acid transit",
        "Avoid tight-fitting belts, girdles, or tight waistbands that increase intra-abdominal pressure",
        "Maintain an upright posture during and after meals, and engage in light post-meal walking rather than sitting slouched"
    ],
    "Gastroenteritis": [
        "Drink Oral Rehydration Solution (ORS) and clean fluids in small frequent sips to maintain optimal hydration and electrolyte balance",
        "Adopt the gentle BRAT diet (Bananas, Rice, Applesauce, Toast) once vomiting abates and oral intake is tolerated",
        "Avoid dairy products, high-fat foods, spicy dishes, concentrated fruit juices, and caffeinated beverages until fully recovered",
        "Wash hands rigorously with soap and running water for 20 seconds after every bathroom visit and before handling food",
        "Rest the digestive tract by eating small, bland portions at room temperature rather than very hot or very cold meals",
        "Disinfect bathroom surfaces regularly to prevent spreading infection to household contacts"
    ],
    "Irritable Bowel Syndrome": [
        "Follow a structured low-FODMAP dietary approach under dietitian guidance to pinpoint individual fermentable carbohydrate triggers",
        "Establish regular, unhurried meal times daily — avoid skipping meals or eating on the go",
        "Limit dietary triggers such as high caffeine, alcohol, carbonated drinks, and artificial sweeteners (sorbitol, mannitol)",
        "Engage in 30 minutes of daily low-impact exercise (brisk walking, swimming, yoga) to regulate gut motility",
        "Practice gut-directed relaxation techniques (diaphragmatic breathing, progressive muscle relaxation) to calm the brain-gut axis"
    ],
    "Constipation": [
        "Gradually increase dietary fiber intake to 25–35 grams daily with whole oats, ground flaxseed, chia seeds, lentils, prunes, and leafy greens",
        "Drink at least 2 to 2.5 liters of water daily to ensure dietary fiber properly softens stool bulk",
        "Engage in daily aerobic exercise such as 30 minutes of walking to naturally stimulate colonic peristalsis",
        "Respond immediately to the natural gastrocolic reflex — never postpone or resist the urge to defecate",
        "Use a small footstool in front of the toilet to elevate the knees above the hips, achieving an anatomical squatting angle"
    ],
    "Haemorrhoids": [
        "Increase dietary soluble and insoluble fiber (25–35g/day from oats, chia, legumes, vegetables) to keep stools soft and formed",
        "Drink 2 to 2.5 liters of clean water daily to prevent hard stool formation and rectal friction",
        "Take a warm sitz bath for 15 minutes twice daily and after bowel movements to relax the anal sphincter and soothe irritation",
        "Avoid straining or breath-holding during bowel movements; do not sit on the toilet for more than 3 to 5 minutes at a time",
        "Use moist flushable wipes or a gentle bidet wash instead of dry, abrasive toilet paper",
        "Avoid prolonged uninterrupted sitting; use a soft cushion and stand up for brief walking breaks every hour"
    ],
    "Abdominal Colic": [
        "Apply a soothing warm water bottle or heating pad on a low setting over the abdomen to relax cramping smooth muscle",
        "Sip warm clear liquids (chamomile or peppermint tea, warm water, light clear broth) in small, unhurried quantities",
        "Rest in a comfortable lateral position with knees drawn up toward the chest to reduce abdominal wall tension",
        "Avoid heavy, greasy, fried, highly spiced, or gas-producing foods during acute episodes of cramping",
        "Eat smaller, frequent meals and avoid carbonated beverages or chewing gum"
    ],

    # ── 4. Neurological, Headache & Sleep Conditions ────────────────────────
    "Migraine": [
        "Retreat to a quiet, completely darkened, cool, and well-ventilated room at the earliest onset of symptoms",
        "Apply an ice pack or cold gel compress wrapped in a soft cloth over the forehead, temples, or back of the neck",
        "Maintain strict regularity in daily sleep and wake schedules, including on weekends",
        "Eat meals at consistent times daily; never skip meals, as hypoglycemia is a potent migraine trigger",
        "Keep a detailed headache journal to identify and eliminate specific triggers (aged cheeses, processed meats, MSG, red wine)",
        "Engage in regular moderate aerobic exercise (brisk walking, cycling) during symptom-free intervals"
    ],
    "Tension Headache": [
        "Follow the 20-20-20 screen rule: every 20 minutes, gaze at an object 20 feet away for at least 20 seconds",
        "Optimize workstation ergonomics — set the computer screen at direct eye level and ensure supportive lumbar back seating",
        "Apply a warm moist heat pack across the posterior neck and shoulders to release accumulated muscular tension",
        "Perform gentle neck mobility stretches (chin tucks, slow side-to-side head turns, shoulder rolls) every hour",
        "Practice deep diaphragmatic breathing and progressive muscle relaxation to reduce daily physical stress",
        "Ensure 7 to 8 hours of uninterrupted, restful sleep on a supportive cervical pillow"
    ],
    "Tension-Type Headache": [
        "Take structured ergonomic breaks every 30 to 45 minutes during desk or computer work",
        "Maintain upright, neutral spine posture without protruding the chin or rounding the shoulders",
        "Apply alternating warm compresses to the neck muscles and cool compresses to the forehead for relief",
        "Perform gentle isometric neck strengthening and trapezius stretches twice daily",
        "Stay consistently hydrated by drinking 2 liters of water throughout the working day",
        "Establish relaxing evening decompression routines (reading, warm bath, guided meditation) before sleep"
    ],
    "Cluster Headache": [
        "Strictly and completely abstain from all alcohol consumption during an active cluster period, as it is a direct attack trigger",
        "Maintain an unyielding, regular sleep schedule — avoid afternoon naps or irregular bedtimes that disrupt circadian rhythms",
        "Avoid abrupt changes in ambient temperature, hot baths, saunas, and prolonged exposure to direct blazing sunlight",
        "Eliminate exposure to intense chemical odors, oil paints, perfumes, solvents, and tobacco fumes",
        "Rest in a quiet, cool, dimly lit environment with comfortable upright head positioning during early prodrome"
    ],
    "Sinus Headache": [
        "Perform gentle saline nasal washes using a Neti pot with sterile saline twice daily to clear blocked sinus passages",
        "Inhale warm moist steam for 10 minutes 2 to 3 times daily to thin inspissated sinus secretions",
        "Place a warm, damp compress across the nasal bridge, cheeks, and eyes to soothe facial pressure",
        "Drink generous quantities of warm fluids (water, herbal teas, broths) throughout the day",
        "Sleep with the head of the bed elevated on two pillows to facilitate gravitational sinus drainage",
        "Use a cool-mist room humidifier to keep indoor air humidified and prevent nasal mucosal crusting"
    ],
    "Trigeminal Neuralgia": [
        "Wash the face gently using lukewarm water and soft cotton pads or a washcloth, avoiding vigorous rubbing",
        "Shield the face from cold drafts, air conditioning vents, and sudden gusts of cold wind with a soft scarf",
        "Chew food slowly and deliberately on the unaffected side of the mouth during meals",
        "Choose soft, room-temperature foods that require minimal biting and chewing effort",
        "Use a soft-bristled toothbrush and lukewarm water when performing oral hygiene"
    ],
    "Vertigo": [
        "Change positions slowly — sit upright on the edge of the bed for 30 to 60 seconds before standing up",
        "Avoid rapid, sudden head movements, extreme upward neck extension, or fast bending down to the floor",
        "Sleep with your head slightly elevated on two pillows to stabilize the vestibular apparatus",
        "Keep walkways and hallways clear of clutter and ensure nightlights are on to prevent falls in the dark",
        "Stay well hydrated throughout the day; avoid excessive dietary sodium, caffeine, and alcohol",
        "Do not drive, climb ladders, or operate hazardous machinery while actively experiencing vertigo"
    ],
    "Insomnia": [
        "Maintain a fixed, non-negotiable bedtime and wake-up time 7 days a week, regardless of hours slept",
        "Remove all electronic screens (smartphones, tablets, laptops, television) from the bedroom at least 1 hour before bed",
        "Ensure the bedroom is pitch-dark, quiet, and comfortably cool (around 18 to 20°C / 65 to 68°F)",
        "Strictly avoid caffeine, nicotine, and energy drinks after 12:00 PM (noon)",
        "Develop a relaxing pre-sleep wind-down ritual (light reading, warm bath, calming instrumental music, or journaling)",
        "If unable to fall asleep after 20 minutes, leave the bed, sit in dim light, and do a relaxing activity until sleepy"
    ],
    "Anxiety": [
        "Practice box breathing (inhale for 4s, hold for 4s, exhale for 4s, hold for 4s) to activate parasympathetic calming",
        "Engage in 30 minutes of moderate aerobic physical activity (brisk walking, jogging, cycling) 5 days a week",
        "Limit or eliminate caffeine, pre-workout supplements, and alcohol, which can directly trigger palpitations and anxiety",
        "Maintain a structured daily routine with regular meal times, work hours, and dedicated relaxation breaks",
        "Practice daily mindfulness meditation or progressive muscle relaxation for 15 minutes each morning",
        "Keep a thought diary to write down worrying thoughts and objectively challenge cognitive distortions"
    ],

    # ── 5. Metabolic, Endocrine & Cardiovascular Conditions ──────────────────
    "Hypertension": [
        "Follow the DASH (Dietary Approaches to Stop Hypertension) dietary pattern: rich in vegetables, fruits, whole grains, and low-fat dairy",
        "Restrict dietary sodium intake to less than 1,500 to 2,000 mg daily — avoid processed snacks, canned soups, papads, and pickles",
        "Perform at least 30 minutes of moderate aerobic exercise (brisk walking, cycling, swimming) 5 days per week",
        "Limit alcohol consumption strictly and achieve or maintain a healthy body mass index (BMI)",
        "Engage in daily stress reduction through meditation, deep breathing exercises, and ensuring 7 to 8 hours of sleep",
        "Log blood pressure readings at home at the same time each morning and evening under calm, seated conditions"
    ],
    "Diabetes Type 2": [
        "Adopt a low-glycemic-index whole-food diet: replace refined white carbohydrates with whole grains, legumes, and non-starchy vegetables",
        "Engage in at least 150 minutes of moderate physical activity per week, combining aerobic movement with resistance strength training",
        "Inspect both feet daily with a hand mirror for minor cuts, blisters, redness, cracks, or pressure points",
        "Avoid sugar-sweetened beverages, commercial fruit juices, packaged pastries, and deep-fried snacks",
        "Maintain consistent, evenly spaced meal timings to prevent wide postprandial glucose fluctuations",
        "Maintain proper daily hydration and stay active by walking for 10 to 15 minutes following main meals"
    ],
    "Diabetes Type 1": [
        "Maintain meticulous, consistent meal timing and precise carbohydrate counting for every meal and snack",
        "Always carry rapid-acting oral glucose (pure glucose tablets, small fruit juice cartons) wherever you go",
        "Regularly rotate injection and continuous glucose sensor infusion sites across the abdomen, thighs, and buttocks",
        "Wear a clearly visible medical identification bracelet or necklace stating Type 1 Diabetes",
        "Inspect feet every evening for any minor abrasions or calluses, and wear supportive, seamless socks and shoes",
        "Maintain consistent hydration before, during, and after physical exercise"
    ],
    "Prediabetes": [
        "Target a 5% to 7% reduction in total body weight through sustained, balanced nutritional adjustments",
        "Engage in brisk walking or cycling for at least 30 to 45 minutes daily (aim for 150 to 200 minutes weekly)",
        "Replace refined flour, white rice, and sugary drinks with high-fiber legumes, quinoa, oats, and leafy greens",
        "Ensure 7 to 8 hours of quality, uninterrupted sleep nightly, as chronic sleep deficit worsens cellular insulin resistance",
        "Take a brief 10-minute walk after lunch and dinner to assist postprandial glucose uptake into skeletal muscles"
    ],
    "Hypothyroidism": [
        "Consume a nutrient-dense, balanced diet rich in selenium and zinc (brazil nuts, sunflower seeds, lentils, whole grains)",
        "Engage in regular low-impact aerobic exercise (walking, swimming, light cycling) to boost energy and metabolic rate",
        "Eat plenty of fiber-rich vegetables, fruits, and fluids to counteract sluggish intestinal motility and constipation",
        "Establish consistent, restorative sleep routines to combat chronic daytime fatigue and sluggishness",
        "Dress warmly in layers during cooler weather to protect against cold sensitivity and thermal discomfort"
    ],
    "Hyperthyroidism": [
        "Avoid excess dietary iodine intake — limit consumption of seaweed, kelp, seafood, and heavily iodized salts",
        "Strictly avoid caffeine, high-energy drinks, pre-workout supplements, and stimulants that exacerbate cardiac palpitations",
        "Eat frequent, nutrient-dense, calorie-rich meals to counteract the high resting metabolic burn and prevent muscle wasting",
        "Wear UV-blocking sunglasses and use lubricating comfort eye drops when outdoors if experiencing dry or prominent eyes",
        "Practice calming, restorative activities (gentle restorative yoga, slow walking) and avoid high-intensity exhausting workouts",
        "Ensure a cool, comfortable, air-conditioned sleep environment to ease heat intolerance and nocturnal sweating"
    ],
    "Anemia": [
        "Consume dietary iron-rich foods: spinach, dark leafy greens, lentils, beans, fortified cereals, and lean meats",
        "Pair plant-based iron sources with vitamin C-rich foods (lemon juice, oranges, bell peppers, tomatoes) to double absorption",
        "Avoid drinking black tea, coffee, or milk within 1 hour before or 2 hours after iron-containing meals (tannins and calcium inhibit iron)",
        "Cook meals in traditional cast-iron cookware to naturally boost dietary iron content",
        "Pace daily activities evenly and schedule brief rest intervals throughout the day to avoid severe fatigue",
        "Stay well hydrated with clean water and fresh fruit smoothies"
    ],

    # ── 6. Renal & Urological Conditions ───────────────────────────────────
    "UTI": [
        "Drink 2.5 to 3 liters of water daily to ensure frequent urinary flushing and clear bacteria from the bladder",
        "Urinate promptly whenever the urge arises — never hold urine for prolonged periods",
        "Always wipe from front to back after using the toilet to prevent the migration of rectal bacteria to the urethra",
        "Urinate promptly within 15 minutes following sexual intercourse",
        "Wear loose-fitting, breathable 100% cotton underwear and avoid tight synthetic trousers or leggings",
        "Avoid bubble baths, scented feminine hygiene sprays, douches, and irritating bath chemicals"
    ],
    "Renal Colic": [
        "Maintain high oral fluid intake (2.5 to 3 liters of clean water daily, if not vomiting) to encourage urine flow and stone transit",
        "Strain all urine through a clean mesh filter or urine strainer to catch any passed stones for laboratory composition analysis",
        "Apply a warm heating pad or warm water bottle over the painful flank and back for muscular relaxation",
        "Rest in a comfortable position and avoid sudden, jarring physical activities during an acute painful episode",
        "Limit excessive dietary sodium and animal protein intake to lower urinary calcium stone risk"
    ],

    # ── 7. Musculoskeletal & Orthopedic Conditions ──────────────────────────
    "Knee Pain": [
        "Follow the PRICE protocol for acute flare-ups: Protect the knee, Rest, Ice (15–20 mins with towel barrier), Compress, Elevate",
        "Engage in low-impact conditioning (swimming, stationary cycling, gentle walking) rather than high-impact running or jumping",
        "Avoid deep squatting, kneeling on hard surfaces, and prolonged sitting with knees acutely bent",
        "Perform gentle quadriceps-strengthening exercises (straight leg raises, seated quad sets) once acute swelling resolves",
        "Wear supportive, well-cushioned athletic shoes with good shock absorption and arch support",
        "Maintain a healthy body weight — every kilogram of weight lost removes approximately 4 kilograms of mechanical pressure off the knees"
    ],
    "Lower Back Pain": [
        "Avoid prolonged bed rest — short, gentle walking intervals every hour significantly accelerate spinal recovery",
        "Maintain a neutral spine posture when sitting; use an ergonomic chair with dedicated lumbar support",
        "Apply an ice pack for 15 to 20 minutes every 3 hours during the first 48 hours, then transition to soothing moist heat",
        "Sleep on your side with a supportive pillow placed between your knees, or on your back with a pillow under your knees",
        "Avoid heavy lifting, twisting while lifting, and bending forward at the waist (always bend at the knees and hips)",
        "Engage in gentle core-strengthening and hamstring stretching routines once acute pain improves"
    ],
    "Shoulder Pain": [
        "Perform gentle Codman pendulum exercises (leaning forward and letting the arm gently swing in small circles) 3 times daily",
        "Avoid overhead reaching, heavy lifting, sudden throwing motions, or carrying heavy bags on the affected side",
        "Apply an ice pack wrapped in a cloth towel over the shoulder for 15 minutes after physical activities",
        "Never sleep directly on the painful shoulder; sleep on your back or on the opposite side with a pillow supporting the arm",
        "Maintain upright thoracic posture with shoulders relaxed down and back to maximize subacromial joint space"
    ],
    "Neck Pain": [
        "Position computer monitors directly at eye level to prevent sustained forward head carriage ('text neck')",
        "Take a posture micro-break every 30 minutes to perform gentle chin tucks and shoulder blade retractions",
        "Apply a warm heating pad or warm compress to the neck muscles for 15 minutes to relieve painful spasm",
        "Sleep on a contoured cervical orthopedic pillow that keeps the neck in neutral alignment with the spine",
        "Avoid cradling a telephone between the ear and shoulder; avoid reading or scrolling on mobile phones while lying flat"
    ],
    "Ankle Sprain": [
        "Implement the modern POLICE protocol immediately: Protect ankle, Optimal Loading, Ice (15–20 mins every 2–3 hours), Compress, Elevate above heart level",
        "Use crutches or a supportive brace if bearing weight on the foot causes acute pain",
        "Begin gentle ankle circles and alphabet writing exercises with the toes after 48 hours within a pain-free range",
        "Practice proprioceptive single-leg balance exercises once weight-bearing is comfortable to prevent recurrent instability",
        "Wear supportive lace-up footwear or an ankle stabilizer when returning to walking or light sport"
    ],
    "Muscle Strain": [
        "Rest the strained muscle and avoid the inciting physical activity for the initial 48 to 72 hours",
        "Apply an ice pack wrapped in a thin towel for 15 to 20 minutes every 3 to 4 hours to minimize tissue swelling",
        "Use an elastic compression wrap to provide gentle support without restricting arterial circulation",
        "Elevate the injured limb above heart level whenever resting to assist lymphatic drainage",
        "Perform gentle, pain-free active stretching and gradual reloading starting from day 3 onward",
        "Always warm up dynamically for 10 minutes prior to exercise and maintain adequate hydration and electrolyte balance"
    ],
    "Sciatica": [
        "Engage in gentle, frequent walking on level ground rather than strict bed rest, which stiffens spinal tissues",
        "Perform gentle McKenzie extension exercises and piriformis stretches as tolerated to ease nerve root compression",
        "Avoid sitting for longer than 30 consecutive minutes; use an ergonomic chair with firm lumbar support",
        "Alternate ice packs (for acute nerve inflammation) and moist heat pads (for surrounding lumbar muscle spasm)",
        "Sleep on a firm mattress on your side with a supportive pillow placed between your knees"
    ],
    "Osteoarthritis": [
        "Engage in low-impact joint-friendly physical activity: swimming, water aerobics, stationary cycling, or walking",
        "Apply moist heat in the morning for 15 minutes to relieve stiffness, and cold packs in the evening for joint flare-ups",
        "Achieve and maintain a healthy body weight to markedly decrease joint compressive loads",
        "Perform regular range-of-motion and muscle-strengthening exercises to fortify muscles stabilizing the affected joint",
        "Wear cushioned, supportive footwear with shock-absorbing insoles; use a walking cane on the opposite side if needed"
    ],
    "Carpal Tunnel Syndrome": [
        "Wear a rigid wrist splint in a neutral (straight) position, especially throughout the night during sleep",
        "Avoid sustained repetitive wrist flexion, heavy hand gripping, or resting wrists directly on hard desk edges",
        "Optimize workstation ergonomics — position keyboard and mouse so elbows rest at 90 degrees with neutral wrists",
        "Take a 5-minute break every hour during computer work to perform tendon-gliding and finger-stretching exercises",
        "Apply a cold pack wrapped in a towel to the volar wrist for 10 to 15 minutes after extensive hand activities"
    ],
    "Tennis Elbow": [
        "Rest from the repetitive wrist extension, heavy gripping, or tool use that provoked the lateral elbow discomfort",
        "Apply an ice pack or ice cup massage over the lateral epicondyle for 15 minutes 2 to 3 times daily",
        "Wear a forearm counterforce strap placed approximately 2 inches below the elbow crease during active daily tasks",
        "Perform gentle eccentric wrist extensor strengthening exercises (slowly lowering a light weight) as pain settles",
        "Use an ergonomic vertical mouse and maintain forearm support during desk and keyboard work"
    ],
    "Golfer's Elbow": [
        "Rest from repetitive wrist flexion, heavy gripping, and forearm pronation activities",
        "Apply ice massage over the inner elbow for 10 to 15 minutes 2 to 3 times daily",
        "Use a forearm counterforce strap positioned 2 inches below the medial elbow crease during manual activities",
        "Perform gentle eccentric wrist flexor and forearm stretching routines twice daily",
        "Adjust sports equipment grips and use ergonomic hand tools to reduce medial forearm strain"
    ],
    "Plantar Fasciitis": [
        "Gently stretch the calves and plantar fascia before taking the first morning steps out of bed",
        "Roll the arch of the foot over a frozen water bottle for 10 minutes each evening to massage the plantar fascia and reduce inflammation",
        "Wear supportive shoes with firm arch support and cushioned heels at all times — never walk barefoot on tile, hardwood, or concrete floors",
        "Use custom or over-the-counter orthotic arch support insoles in all daily walking footwear",
        "Maintain a healthy body weight to reduce repetitive impact forces through the heel"
    ],
    "Costochondritis": [
        "Apply a warm moist towel or heating pad on low setting to the tender anterior chest wall for 15 minutes 2 to 3 times daily",
        "Avoid heavy upper-body lifting, pushing, bench presses, or strenuous upper-extremity sporting activities",
        "Practice calm, relaxed diaphragmatic abdominal breathing to minimize exaggerated chest wall movement",
        "Maintain an upright posture while sitting and working to reduce mechanical anterior rib cage compression",
        "Avoid activities or sudden twisting motions that provoke sharp chest wall pain"
    ],
    "Acute Musculoskeletal Strain": [
        "Implement relative rest and avoid re-injury during the initial 48 to 72 hours",
        "Apply an ice pack for 15 to 20 minutes every 3 to 4 hours over the strained muscle group",
        "Begin gentle, active range-of-motion stretching within a pain-free boundary from day 3 onward",
        "Gradually resume normal physical activities as muscle comfort and strength return",
        "Warm up dynamically prior to athletic exertion and ensure adequate daily magnesium and water intake"
    ],
    "Temporomandibular Joint (TMJ) Dysfunction": [
        "Eat a soft-food diet (soups, scrambled eggs, yogurt, cooked oatmeal, steamed vegetables) to rest masticatory muscles",
        "Apply moist warm compresses over the jaw muscles for 15 minutes 2 to 3 times daily",
        "Avoid extreme jaw openings such as wide yawning, singing loudly, chewing gum, or biting into hard apples or crusty bread",
        "Practice jaw relaxation techniques: keep teeth apart, lips together, and tongue gently resting on the roof of the mouth",
        "Avoid resting the chin in your hand or holding telephone handsets between the shoulder and jaw"
    ],
    "Cervical Radiculopathy": [
        "Maintain a neutral cervical spine posture; strictly avoid prolonged downward neck flexion ('text neck')",
        "Use a contoured cervical orthopedic pillow during sleep to maintain neutral alignment of the spinal canal",
        "Apply gentle moist heat or cold packs to the neck and upper shoulder for 15 to 20 minutes several times daily",
        "Avoid heavy lifting, carrying shoulder bags on the symptomatic side, or sudden jerking neck movements",
        "Perform gentle isometric neck strengthening exercises under physical therapy guidance"
    ],
    "Rotator Cuff Tendinitis": [
        "Perform gentle Codman pendulum exercises (relaxed circular arm swings while leaning forward) 3 times daily",
        "Apply an ice pack wrapped in a cloth towel over the anterolateral shoulder for 15 minutes after activity",
        "Avoid overhead lifting, throwing, or sleeping directly on the symptomatic shoulder",
        "Maintain upright thoracic spine posture with shoulders retracted to widen the subacromial joint space",
        "Perform gentle rotator cuff strengthening exercises using low-resistance elastic bands as tolerated"
    ],
    "De Quervain Tenosynovitis": [
        "Wear a supportive thumb spica splint to immobilize the thumb and wrist in neutral alignment during flare-ups",
        "Apply an ice pack over the radial wrist for 15 minutes 2 to 3 times daily to reduce tendon sheath swelling",
        "Avoid repetitive thumb texting, wringing wet cloths, forceful pinching, and repetitive side-to-side wrist motions",
        "Adopt neutral wrist ergonomics when typing or operating a computer mouse"
    ],
    "Piriformis Syndrome": [
        "Perform seated figure-4 piriformis stretches for 30 seconds per side, repeating 3 times daily",
        "Avoid sitting on hard chairs or keeping a thick wallet in your back pocket, which directly compresses the sciatic nerve",
        "Apply moist heat or use a foam roller gently across the gluteal muscles to relax deep muscle spasms",
        "Take frequent standing and walking breaks every 30 to 45 minutes during desk work"
    ],
    "Trochanteric Bursitis": [
        "Sleep on the unaffected side with a supportive pillow placed between your knees to maintain neutral hip alignment",
        "Avoid crossing your legs while seated, as this stretches the iliotibial band taut across the inflamed bursa",
        "Apply an ice pack over the lateral hip for 15 minutes following walking or physical activity",
        "Perform gentle iliotibial band and gluteal stretching exercises twice daily",
        "Avoid prolonged standing on one leg or walking on steep inclines and uneven surfaces"
    ],
    "Hamstring Strain": [
        "Follow the POLICE protocol: Protect the muscle, Optimal Loading, Ice for 15–20 minutes every 3 hours, Compression thigh sleeve, Elevation",
        "Avoid aggressive passive hamstring stretching during the initial 48 hours to prevent tear enlargement",
        "Gradually initiate gentle pain-free isometric hamstring contractions after 72 hours",
        "Perform dynamic leg warm-ups and progressive eccentric strengthening (Nordic curls) prior to resuming sport"
    ],
    "Shin Splints": [
        "Substitute high-impact running with non-impact cross-training (swimming, pool running, stationary cycling)",
        "Apply an ice cup massage along the medial shin bone for 10 to 12 minutes immediately following exercise",
        "Wear athletic shoes with adequate cushioning and supportive arch insoles; replace running shoes every 500 km",
        "Perform calf muscle and Achilles tendon stretching twice daily to relieve tension on the tibial periosteum",
        "Gradually transition running workouts to softer surfaces (grass, dirt trails, rubber tracks) rather than concrete"
    ],
    "Achilles Tendinitis": [
        "Perform eccentric heel drops on a step (Alfredson protocol) as guided by a physiotherapist once acute pain subsides",
        "Insert a slight heel lift (5 to 10 mm) in daily walking shoes to temporarily take tension off the Achilles tendon",
        "Apply an ice pack over the tendon for 15 minutes after walking or prolonged standing",
        "Avoid completely flat shoes, barefoot walking on hard floors, and uphill running during recovery",
        "Perform gentle calf stretches with the knee straight and slightly bent twice daily"
    ],
    "Calf Muscle Cramp": [
        "Perform immediate active dorsiflexion: gently pull the foot and toes upward toward the knee while keeping the leg straight",
        "Firmly massage the tight calf muscle with slow upward strokes to encourage myofascial release",
        "Apply a warm moist towel or heating pad to relax the contracted muscle fibers once acute spasm eases",
        "Maintain adequate daily hydration and consume potassium- and magnesium-rich foods (bananas, coconut water, nuts, leafy greens)",
        "Perform a gentle calf stretch against a wall before going to bed each evening"
    ],
    "Dysmenorrhea": [
        "Place a warm heating pad or warm water bottle over the lower abdomen and pelvic area to relieve uterine muscle cramping",
        "Engage in light aerobic physical activity such as a 20-minute gentle walk or restorative yoga poses (Child's Pose, Cat-Cow)",
        "Stay well hydrated with warm water and herbal teas (chamomile, ginger, peppermint)",
        "Reduce consumption of high-sodium snacks, refined sugars, and caffeinated drinks to minimize fluid retention and bloating",
        "Rest in a comfortable side-lying position with knees bent and supported by a pillow"
    ],
    "Peripheral Neuropathy": [
        "Perform a daily visual inspection of both feet (soles, heels, between toes) using a mirror to detect any minor sores, cuts, or blisters early",
        "Wear seamless, cushioned diabetic socks and well-fitting, supportive, closed-toe protective shoes",
        "Always test bath water temperature with the elbow or a bath thermometer to prevent accidental scalding",
        "Never walk barefoot, even indoors at home, to prevent unnoticed punctures or trauma",
        "Maintain tight glycemic control if diabetic, and completely avoid alcohol consumption to protect peripheral nerve fibers"
    ],
    "Fibromyalgia": [
        "Engage in gentle, gradual, low-impact aerobic exercise (warm-water hydrotherapy, gentle walking, tai chi)",
        "Establish rigorous sleep hygiene: maintain consistent bed and wake times in a cool, quiet, pitch-black bedroom",
        "Practice daily mindfulness meditation, progressive muscle relaxation, or gentle yoga to downregulate central nervous system sensitivity",
        "Pace daily activities evenly — avoid 'boom-and-bust' cycles of overexertion followed by severe fatigue",
        "Apply soothing moist warmth (warm baths, heating pads) to relieve generalized muscular stiffness"
    ],
    "Coccydynia": [
        "Use a coccyx cut-out cushion (donut or wedge cushion with a posterior cut-out) to eliminate direct pressure on the tailbone when seated",
        "Lean slightly forward when sitting to transfer upper-body weight onto the ischial tuberosities rather than the coccyx",
        "Apply cold gel packs wrapped in a towel over the tailbone area for 15 minutes 2 to 3 times daily during acute flare-ups",
        "Avoid prolonged sitting on hard, unpadded, or unyielding surfaces",
        "Maintain soft, regular bowel movements with high dietary fiber and hydration to prevent painful rectal pressure"
    ],

    # ── 8. Dermatological, Ophthalmic & Dental Conditions ───────────────────
    "Skin Allergy": [
        "Identify and strictly eliminate contact allergens: switch to hypoallergenic, fragrance-free laundry detergents and soaps",
        "Take brief showers in lukewarm water rather than hot water, which strips natural cutaneous lipid barriers",
        "Apply a generous layer of fragrance-free emollient cream or ointment to damp skin within 3 minutes of bathing",
        "Wear loose, breathable 100% cotton clothing; avoid wool, rough synthetics, and tight friction-causing garments",
        "Keep fingernails trimmed short to prevent scratch-induced skin trauma and secondary bacterial inoculation",
        "Maintain a personal symptom and exposure diary to track potential triggers (foods, skincare products, fabrics)"
    ],
    "Conjunctivitis": [
        "Wash hands frequently and thoroughly with soap and water, especially before and after touching the face",
        "Use individual clean towels and washcloths; change pillowcases daily and do not share with family members",
        "Apply a clean, cool, damp compress over closed eyelids for comfort and to gently wipe away ocular discharge",
        "Strictly avoid wearing contact lenses until all signs of infection and redness have completely resolved",
        "Avoid rubbing or touching the eyes, which worsens inflammation and spreads infection to the other eye"
    ],
    "Eye Strain": [
        "Follow the 20-20-20 rule: every 20 minutes of screen work, look at an object 20 feet away for at least 20 seconds",
        "Position computer displays approximately 20 to 26 inches away, with the top of the monitor slightly below eye level",
        "Adjust screen brightness and contrast to match room illumination, and minimize overhead fluorescent glare",
        "Consciously blink frequently and completely while reading or working on digital screens",
        "Apply a clean, warm compress over closed eyelids for 5 to 10 minutes to soothe ocular fatigue",
        "Avoid reading or using smartphones in complete darkness"
    ],
    "Toothache / Dental Pulpitis": [
        "Gently rinse the mouth with warm salt water (1/2 teaspoon salt dissolved in 1 cup warm water) 3 to 4 times daily",
        "Avoid foods and beverages that are extremely hot, icy cold, highly acidic, or sugary, which trigger sharp pulpal sensitivity",
        "Chew food exclusively on the opposite, unaffected side of the mouth",
        "Gently floss around the painful tooth to dislodge any trapped food particles without traumatizing the gingiva",
        "Maintain gentle oral hygiene, using a soft-bristled toothbrush around the tender area"
    ],
    "Superficial Thermal Burn": [
        "Immediately cool the burn under gently running cool tap water (15–25°C) for 10 to 20 minutes to arrest thermal progression",
        "NEVER apply ice, freezing water, or ice packs, which cause severe vasoconstriction and convert superficial burns to deep tissue necrosis",
        "NEVER apply butter, cooking oils, toothpaste, flour, or unsterile home substances, which trap heat and introduce severe bacterial infection",
        "Do NOT intentionally puncture or pop blisters; the intact blister roof provides a sterile biological barrier against infection",
        "Carefully and promptly remove rings, bracelets, watches, and tight clothing from the burned limb before edema sets in",
        "Cover the cleansed burn with a sterile, non-adherent dressing or clean cling wrap to protect sensitive nerve endings",
        "Drink generous quantities of clean water and electrolyte fluids to support tissue hydration and healing"
    ]
}


def update_treatments_file(filepath: str):
    if not os.path.exists(filepath):
        print(f"[SKIP] File not found: {filepath}")
        return

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    updated_count = 0
    for disease, lifestyle_list in LIFESTYLE_RECOMMENDATIONS.items():
        if disease in data:
            data[disease]["lifestyle"] = lifestyle_list
            updated_count += 1
        else:
            print(f"  [WARN] Disease '{disease}' not in {filepath}")

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"[SUCCESS] Updated {updated_count}/{len(data)} diseases in {filepath}")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target1 = os.path.join(base_dir, "data", "treatments.json")
    target2 = os.path.join(
        os.path.dirname(base_dir),
        "external_company_submission",
        "agentic-clinical-cdss",
        "backend",
        "app",
        "data",
        "treatments.json"
    )

    update_treatments_file(target1)
    update_treatments_file(target2)
