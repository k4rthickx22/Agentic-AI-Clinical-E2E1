// ───────────────────────────────────────────────
// i18n.js — Multi-language translations
// Supported: en (English), ta (Tamil), hi (Hindi)
// ───────────────────────────────────────────────

export const languages = [
  { code: "en", label: "EN", full: "English" },
  { code: "ta", label: "தமிழ்", full: "Tamil" },
  { code: "hi", label: "हिन्दी", full: "Hindi" },
];

export const translations = {
  en: {
    // Tabs
    diagnose: "Diagnose",
    chat: "AI Chat",
    history: "History",
    analytics: "Analytics",
    profile: "Profile",

    // Section Titles Requested by User
    clinicalInquiry: "CLINICAL INQUIRY · DR. MEDAI",
    differentialCandidates: "DIFFERENTIAL DIAGNOSIS CANDIDATES",
    pharmacotherapyPrescription: "PHARMACOTHERAPY PRESCRIPTION",
    clinicalWarnings: "CLINICAL WARNINGS & PRECAUTIONS",
    clinicalTestScenarios: "CLINICAL TEST SCENARIOS",
    clinicalDecisionSupport: "CLINICAL DECISION SUPPORT SYSTEM",
    clinicalExplanation: "📋 CLINICAL EXPLANATION",
    stepByStepPlan: "🗂️ STEP-BY-STEP TREATMENT PLAN",
    followUp: "❓ Follow-up Questions",
    followUpSub: "Click a question to send it to the AI Chat",
    lifestyle: "Lifestyle Recommendations",
    drugSafety: "Drug Safety Assessment",
    whenToSeekCare: "WHEN TO SEEK MEDICAL CARE",
    aiAnalysis: "AI Doctor's Detailed Analysis",
    poweredByGroq: "Powered by Groq · llama-3.3-70b-versatile",
    recommendedLabTests: "RECOMMENDED DIAGNOSTIC BLOOD & LAB TESTS",
    labInvestigationSub: "Clinical investigation required for confirmation",
    takeAtNearbyHospital: "🏥 Take at Nearby Hospital / Diagnostic Lab",
    labClinicalReason: "Clinical Reason",
    labTimeline: "Timeline",

    // Diagnose page
    diagnosisTitle: "AI Clinical Diagnosis & Decision Support",
    diagnosisSubtitle: "Multi-Agent Clinical Intelligence System · Evidence-Based 2.0",
    patientName: "PATIENT NAME",
    patientNamePlaceholder: "Enter patient name",
    age: "AGE",
    agePlaceholder: "Years",
    gender: "GENDER",
    genderMale: "Male",
    genderFemale: "Female",
    genderOther: "Other",
    symptoms: "DESCRIBE SYMPTOMS",
    symptomsPlaceholder: "Describe symptoms in detail, e.g.: I have had high fever for 3 days with headache and body pain...",
    conditions: "PRE-EXISTING CONDITIONS",
    conditionsPlaceholder: "e.g. hypertension, kidney disease",
    allergies: "ALLERGIES",
    allergiesPlaceholder: "e.g. penicillin, sulfa, peanuts",
    runDiagnosis: "Run diagnosis",
    diagnoseBtn: "Run diagnosis",
    analyzing: "Analyzing symptoms...",
    primaryDiagnosis: "PRIMARY CLINICAL DIAGNOSIS",
    treatmentPlan: "TREATMENT PLAN",
    treatmentTitle: "Treatment Plan",
    drug: "DRUG",
    dosage: "DOSAGE",
    duration: "DURATION",
    downloadReport: "📄 Download Comprehensive Clinical Report (.pdf)",
    enterPatientDetails: "Enter patient details to begin",
    aiAgentsWillAnalyze: "10+ specialized AI agents will analyze your symptoms",
    runningAgents: "Analyzing symptoms...",
    safetyLevel: "Safety Level",
    riskScore: "Risk Score",
    noContraindications: "No contraindications detected",
    patientInfo: "Patient Information",
    drugInteractions: "Drug Interaction Alerts",
    reasoningTrace: "How did AI decide this?",
    noDataYet: "Run a diagnosis to see results here.",
    authorisedGuidelines: "AUTHORISED CLINICAL GUIDELINES & DIAGNOSIS PROTOCOL",
    guidelineCitation: "AUTHORITATIVE GUIDELINE CITATION",
    icd10Code: "ICD-10 TAXONOMY",
    evidenceLevel: "EVIDENCE QUALITY",
    issuingAuthorities: "ISSUING HEALTH AUTHORITIES",
    yes: "✓ Yes",
    no: "✕ No",
    confirm: "Confirm",
    concludeDiagnoseNow: "⚡ Conclude & Diagnose Now",
    emergencyPrimaryTitle: "Immediate Emergency Evaluation Required",
    emergencyPrimarySub: "Critical red-flag indicators detected. Please seek immediate in-person emergency medical care.",
    emergencyDifferentialTitle: "DIAGNOSTIC CONSIDERATIONS FOR ATTENDING CLINICIAN",
    emergencyRxHoldTitle: "EMERGENCY PRESCRIPTION HOLD",
    emergencyRxHoldNotice: "⚠️ Medication Withheld: Self-treatment is unsafe in emergency presentations. Pharmacotherapy requires direct physician supervision.",
    febrilePrimaryTitle: "Acute Febrile Presentation",
    febrilePrimarySub: "Medical consultation & hospital visit advised for physical evaluation, diagnostic blood testing, and symptom-directed medications. A single definitive disease label is withheld to avoid delayed medical testing.",
    bloodTestRequiredTitle: "Recommended Diagnostic Blood Tests",
    bloodTestAdvice: "Undergo blood testing (e.g., CBC, Dengue NS1, Typhoid/Widal, Malaria Smear) to identify the specific cause and consult a doctor.",
    findNearbyLabs: "Find Nearby Blood Test Labs",
    findNearbyHospital: "Navigate to Nearest Hospital / Clinic",
    differentialCandidatesSubtitle: "Preliminary diagnostic possibilities to be confirmed via laboratory blood testing:",

    // Real-Time Doctor Modules
    bodyMap: "Anatomical Pain Locator",
    medicalVision: "Medical Vision Scanner",
    liveVitals: "Live Vitals (NEWS2)",
    clinicianMode: "Clinician Mode (SOAP)",
    patientMode: "Patient Mode",
    emergencyDial: "🚨 Emergency Direct Dial (108 / 911 / 112)",
    findNearbyER: "🏥 Locate Nearest 24/7 Hospital",
    dayTracker: "Longitudinal Recovery Tracker",

    // Chat
    chatTitle: "AI Medical Chat",
    chatSubtitle: "Clinical knowledge assistant powered by medical AI",
    chatPlaceholder: "Ask about any disease, medication, or symptom...",

    // History
    historyTitle: "Patient History",
    historySubtitle: "Recent consultations and clinical records",
    records: "Records",
    noRecords: "No records for this filter",
    close: "Close",

    // Analytics
    analyticsTitle: "Analytics",
    analyticsSubtitle: "Clinical intelligence from patient data",
    totalConsultations: "Total Consultations",
    topDiseases: "Top Diagnosed Diseases",
    triageDistribution: "Triage Distribution",
    agentPerformance: "Agent Performance",

    // Profile
    profileTitle: "My Profile",
    profileSubtitle: "Manage your account and view recent activity",
    editProfile: "Edit Profile",
    saveChanges: "Save Changes",
    cancel: "Cancel",
    yourRole: "Role",
    memberSince: "Member Since",
    lastLogin: "Last Login",
    recentActivity: "Recent Activity",
    noActivity: "No consultations found.",
    logout: "Sign Out",
  },

  ta: {
    // Tabs
    diagnose: "நோய் கண்டறிதல்",
    chat: "AI அரட்டை",
    history: "வரலாறு",
    analytics: "பகுப்பாய்வு",
    profile: "சுயவிவரம்",

    // Section Titles Requested by User
    clinicalInquiry: "மருத்துவ விசாரணை · DR. MEDAI",
    differentialCandidates: "மாற்று நோய் கண்டறிதல் தேர்வுகள்",
    pharmacotherapyPrescription: "மருந்து சிகிச்சை பரிந்துரை",
    clinicalWarnings: "மருத்துவ எச்சரிக்கைகள் & முன்னெச்சரிக்கைகள்",
    clinicalTestScenarios: "மருத்துவ பரிசோதனை காட்சிகள்",
    clinicalDecisionSupport: "மருத்துவ முடிவு ஆதரவு அமைப்பு",
    clinicalExplanation: "📋 மருத்துவ விளக்கம்",
    stepByStepPlan: "🗂️ படிப்படியான சிகிச்சை திட்டம்",
    followUp: "❓ தொடர்ச்சியான கேள்விகள்",
    followUpSub: "கேள்வியை கிளிக் செய்து AI அரட்டைக்கு அனுப்பவும்",
    lifestyle: "வாழ்க்கை முறை பரிந்துரைகள்",
    drugSafety: "மருந்து பாதுகாப்பு மதிப்பீடு",
    whenToSeekCare: "மருத்துவ உதவி எப்போது நாட வேண்டும்",
    aiAnalysis: "AI மருத்துவரின் விரிவான பகுப்பாய்வு",
    poweredByGroq: "Groq · llama-3.3-70b-versatile மூலம் இயங்குகிறது",
    recommendedLabTests: "பரிந்துரைக்கப்பட்ட இரத்த & ஆய்வக சோதனைகள்",
    labInvestigationSub: "உறுதிப்படுத்தலுக்கு தேவையான மருத்துவ பரிசோதனை",
    takeAtNearbyHospital: "🏥 அருகில் உள்ள மருத்துவமனை / ஆய்வகத்தில் எடுக்கவும்",
    labClinicalReason: "மருத்துவக் காரணம்",
    labTimeline: "கால அளவு",

    // Diagnose
    diagnosisTitle: "AI மருத்துவ நோய் கண்டறிதல்",
    diagnosisSubtitle: "Multi-Agent Clinical Intelligence System · Evidence-Based 2.0",
    patientName: "நோயாளி பெயர்",
    patientNamePlaceholder: "நோயாளி பெயரை உள்ளிடவும்",
    age: "வயது",
    agePlaceholder: "ஆண்டுகள்",
    gender: "பாலினம்",
    genderMale: "ஆண்",
    genderFemale: "பெண்",
    genderOther: "மற்றவை",
    symptoms: "அறிகுறிகளை விவரிக்கவும்",
    symptomsPlaceholder: "உங்கள் அறிகுறிகளை விரிவாக விவரிக்கவும், எ.கா: 3 நாட்களாக தலைவலி மற்றும் உடல் வலியுடன் கடுமையான காய்ச்சல் உள்ளது...",
    conditions: "ஏற்கனவே உள்ள நிலைமைகள்",
    conditionsPlaceholder: "எ.கா. உயர் இரத்த அழுத்தம், சிறுநீரக நோய்",
    allergies: "ஒவ்வாமை",
    allergiesPlaceholder: "எ.கா. பெனிசிலின், சல்பா, கடலை",
    runDiagnosis: "பரிசோதனை செய் (Run diagnosis)",
    diagnoseBtn: "பரிசோதனை செய் (Run diagnosis)",
    analyzing: "அறிகுறிகள் பகுப்பாய்வு செய்யப்படுகின்றன...",
    primaryDiagnosis: "முதன்மை நோய் கண்டறிதல்",
    treatmentPlan: "சிகிச்சை திட்டம்",
    treatmentTitle: "சிகிச்சை திட்டம்",
    drug: "மருந்து",
    dosage: "அளவு",
    duration: "காலம்",
    downloadReport: "📄 முழுமையான மருத்துவ அறிக்கையை பதிவிறக்கவும் (.pdf)",
    enterPatientDetails: "நோய் கண்டறிதலை தொடங்க நோயாளி விவரங்களை உள்ளிடவும்",
    aiAgentsWillAnalyze: "10+ சிறப்பு AI முகவர்கள் அறிகுறிகளை பகுப்பாய்வு செய்வார்கள்",
    runningAgents: "அறிகுறிகள் பகுப்பாய்வு செய்யப்படுகின்றன...",
    safetyLevel: "பாதுகாப்பு நிலை",
    riskScore: "ஆபத்து மதிப்பெண்",
    noContraindications: "எந்த முரண்பாடுகளும் கண்டறியப்படவில்லை",
    patientInfo: "நோயாளி தகவல்",
    drugInteractions: "மருந்து தொடர்பு எச்சரிக்கைகள்",
    reasoningTrace: "AI இதை எவ்வாறு தீர்மானித்தது?",
    noDataYet: "முடிவுகளைக் காண நோய் கண்டறிதலை இயக்கவும்.",
    authorisedGuidelines: "அங்கீகரிக்கப்பட்ட மருத்துவ வழிகாட்டுதல்கள் & நெறிமுறை",
    guidelineCitation: "அதிகாரப்பூர்வ வழிகாட்டுதல் சான்று",
    icd10Code: "ICD-10 வகைப்பாடு",
    evidenceLevel: "சான்றுகளின் தரம்",
    issuingAuthorities: "வழங்கும் சுகாதார அமைப்புகள்",
    yes: "✓ ஆம்",
    no: "✕ இல்லை",
    confirm: "உறுதி செய்",
    concludeDiagnoseNow: "⚡ முடித்துவிட்டு உடனடியாக நோய் கண்டறி",
    emergencyPrimaryTitle: "உடனடி அவசர மருத்துவ பரிசோதனை தேவை",
    emergencyPrimarySub: "கடுமையான எச்சரிக்கை அறிகுறிகள் உள்ளதால் உடனே அவசர மருத்துவ உதவி பெறவும்.",
    emergencyDifferentialTitle: "பரிசீலிக்க வேண்டிய மாற்று நோயியல் சாத்தியங்கள் (மருத்துவர் பார்வைக்கு)",
    emergencyRxHoldTitle: "அவசர மருந்து நிறுத்திவைப்பு எச்சரிக்கை",
    emergencyRxHoldNotice: "⚠️ மருந்து நிறுத்திவைப்பு: அவசர அறிகுறிகள் உள்ளதால் சுயமாக மருந்து உட்கொள்ளக்கூடாது. மருத்துவர் மேற்பார்வை தேவை.",
    febrilePrimaryTitle: "அக்யூட் காய்ச்சல் நிலை (Acute Febrile Presentation)",
    febrilePrimarySub: "மருத்துவ பரிசோதனை, இரத்த பரிசோதனை மற்றும் அறிகுறிகளுக்கேற்ப மருந்து பெற மருத்துவமனை செல்லவும். இரத்த பரிசோதனை இன்றி நோயை முடிவு செய்ய முடியாது.",
    bloodTestRequiredTitle: "பரிந்துரைக்கப்படும் இரத்த பரிசோதனைகள்",
    bloodTestAdvice: "சரியான காரணத்தை கண்டறிய இரத்த பரிசோதனை (CBC, டெங்கு NS1, டைபாய்டு, மலேரியா) செய்து மருத்துவரை அணுகவும்.",
    findNearbyLabs: "அருகில் உள்ள இரத்த பரிசோதனை மையங்கள்",
    findNearbyHospital: "அருகில் உள்ள மருத்துவமனைக்கு செல்ல",
    differentialCandidatesSubtitle: "இரத்த பரிசோதனை மூலம் உறுதி செய்யப்பட வேண்டிய நோயியல் சாத்தியங்கள்:",

    // Real-Time Doctor Modules
    bodyMap: "உடற்கூறியல் வரைபடம்",
    medicalVision: "மருத்துவ பார்வை ஸ்கேனர்",
    liveVitals: "நேரடி உடலியல் அளவீடுகள் (NEWS2)",
    clinicianMode: "மருத்துவர் முறை (SOAP)",
    patientMode: "நோயாளி முறை",
    emergencyDial: "🚨 அவசர நேரடி அழைப்பு (108 / 911 / 112)",
    findNearbyER: "🏥 அருகில் உள்ள 24/7 மருத்துவமனை",
    dayTracker: "நீண்ட கால மீட்பு கண்காணிப்பு",

    // Chat
    chatTitle: "AI மருத்துவ அரட்டை",
    chatSubtitle: "மருத்துவ AI மூலம் இயங்கும் அறிவு உதவியாளர்",
    chatPlaceholder: "எந்தவொரு நோய், மருந்து அல்லது அறிகுறி பற்றியும் கேளுங்கள்...",

    // History
    historyTitle: "நோயாளி வரலாறு",
    historySubtitle: "சமீபத்திய ஆலோசனைகள் மற்றும் பதிவுகள்",
    records: "பதிவுகள்",
    noRecords: "பதிவுகள் எதுவும் இல்லை",
    close: "மூடு",

    // Analytics
    analyticsTitle: "பகுப்பாய்வு",
    analyticsSubtitle: "நோயாளி தரவுகளிலிருந்து மருத்துவ நுண்ணறிவு",
    totalConsultations: "மொத்த ஆலோசனைகள்",
    topDiseases: "முக்கிய நோய்கள்",
    triageDistribution: "அவசரநிலை விநியோகம்",
    agentPerformance: "AI முகவர் செயல்பாடு",

    // Profile
    profileTitle: "எனது சுயவிவரம்",
    profileSubtitle: "உங்கள் கணக்கை நிர்வகிக்கவும்",
    editProfile: "சுயவிவரத்தைத் திருத்து",
    saveChanges: "மாற்றங்களைச் சேமி",
    cancel: "ரத்து செய்",
    yourRole: "பங்கு",
    memberSince: "சேர்ந்த தேதி",
    lastLogin: "கடைசி உள்நுழைவு",
    recentActivity: "சமீபத்திய செயல்பாடு",
    noActivity: "பதிவுகள் எதுவும் இல்லை.",
    logout: "வெளியேறு",
  },

  hi: {
    // Tabs
    diagnose: "रोग निदान",
    chat: "AI चैट",
    history: "इतिहास",
    analytics: "विश्लेषण",
    profile: "प्रोफ़ाइल",

    // Section Titles Requested by User
    clinicalInquiry: "चिकित्सीय पूछताछ · DR. MEDAI",
    differentialCandidates: "विभेदक निदान के उम्मीदवार",
    pharmacotherapyPrescription: "औषधोपचार पर्चा",
    clinicalWarnings: "चिकित्सीय चेतावनी और सावधानियां",
    clinicalTestScenarios: "चिकित्सीय परीक्षण परिदृश्य",
    clinicalDecisionSupport: "नैदानिक निर्णय समर्थन प्रणाली",
    clinicalExplanation: "📋 चिकित्सीय स्पष्टीकरण",
    stepByStepPlan: "🗂️ चरण-दर-चरण उपचार योजना",
    followUp: "❓ अनुवर्ती प्रश्न",
    followUpSub: "AI चैट पर भेजने के लिए किसी प्रश्न पर क्लिक करें",
    lifestyle: "जीवनशैली संबंधी सुझाव",
    drugSafety: "दवा सुरक्षा मूल्यांकन",
    whenToSeekCare: "चिकित्सा सहायता कब लें",
    aiAnalysis: "AI डॉक्टर का विस्तृत विश्लेषण",
    poweredByGroq: "Groq · llama-3.3-70b-versatile द्वारा संचालित",
    recommendedLabTests: "अनुशंसित नैदानिक रक्त और प्रयोगशाला परीक्षण",
    labInvestigationSub: "पुष्टि के लिए आवश्यक नैदानिक जांच",
    takeAtNearbyHospital: "🏥 नजदीकी अस्पताल / डायग्नोस्टिक लैब में करवाएं",
    labClinicalReason: "चिकित्सीय कारण",
    labTimeline: "समय सीमा",

    // Diagnose
    diagnosisTitle: "AI रोग निदान",
    diagnosisSubtitle: "Multi-Agent Clinical Intelligence System · Evidence-Based 2.0",
    patientName: "मरीज़ का नाम",
    patientNamePlaceholder: "मरीज़ का नाम दर्ज करें",
    age: "उम्र",
    agePlaceholder: "वर्ष",
    gender: "लिंग",
    genderMale: "पुरुष",
    genderFemale: "महिला",
    genderOther: "अन्य",
    symptoms: "लक्षणों का विवरण दें",
    symptomsPlaceholder: "अपने लक्षणों का विस्तार से वर्णन करें, जैसे: मुझे 3 दिनों से सिरदर्द और बदन दर्द के साथ तेज बुखार है...",
    conditions: "मौजूदा बीमारियां",
    conditionsPlaceholder: "जैसे उच्च रक्तचाप, गुर्दे की बीमारी",
    allergies: "एलर्जी",
    allergiesPlaceholder: "जैसे पेनिसिलिन, सल्फा, मूंगफली",
    runDiagnosis: "रोग निदान करें (Run diagnosis)",
    diagnoseBtn: "रोग निदान करें (Run diagnosis)",
    analyzing: "लक्षणों का विश्लेषण हो रहा है...",
    primaryDiagnosis: "प्राथमिक चिकित्सीय निदान",
    treatmentPlan: "उपचार योजना",
    treatmentTitle: "उपचार योजना",
    drug: "दवा",
    dosage: "खुराक",
    duration: "अवधि",
    downloadReport: "📄 पूरी चिकित्सीय रिपोर्ट डाउनलोड करें (.pdf)",
    enterPatientDetails: "निदान शुरू करने के लिए मरीज़ का विवरण दर्ज करें",
    aiAgentsWillAnalyze: "10+ विशेष AI एजेंट आपके लक्षणों का विश्लेषण करेंगे",
    runningAgents: "लक्षणों का विश्लेषण हो रहा है...",
    safetyLevel: "सुरक्षा स्तर",
    riskScore: "जोखिम स्कोर",
    noContraindications: "कोई मतभेद नहीं पाया गया",
    patientInfo: "मरीज़ की जानकारी",
    drugInteractions: "दवा पारस्परिक क्रिया चेतावनियां",
    reasoningTrace: "AI ने यह निर्णय कैसे लिया?",
    noDataYet: "परिणाम देखने के लिए निदान चलाएं।",
    authorisedGuidelines: "अधिकृत चिकित्सीय दिशानिर्देश और निदान प्रोटोकॉल",
    guidelineCitation: "प्रामाणिक दिशानिर्देश उद्धरण",
    icd10Code: "ICD-10 वर्गीकरण",
    evidenceLevel: "साक्ष्य की गुणवत्ता",
    issuingAuthorities: "जारीकर्ता स्वास्थ्य प्राधिकरण",
    yes: "✓ हाँ",
    no: "✕ नहीं",
    confirm: "पुष्टि करें",
    concludeDiagnoseNow: "⚡ समाप्त करें और तुरंत निदान करें",
    emergencyPrimaryTitle: "तत्काल आपातकालीन चिकित्सीय जांच आवश्यक",
    emergencyPrimarySub: "गंभीर चेतावनी लक्षण पाए गए हैं। कृपया तुरंत नजदीकी अस्पताल में आपातकालीन सहायता लें।",
    emergencyDifferentialTitle: "उपस्थित चिकित्सक के लिए संभावित नैदानिक विचार",
    emergencyRxHoldTitle: "आपातकालीन दवा रोक चेतावनी",
    emergencyRxHoldNotice: "⚠️ दवा रोक: आपातकालीन स्थिति में स्वयं दवा लेना असुरक्षित है। केवल डॉक्टर की प्रत्यक्ष देखरेख में ही उपचार संभव है।",
    febrilePrimaryTitle: "तीव्र ज्वर की स्थिति (Acute Febrile Presentation)",
    febrilePrimarySub: "शारीरिक जांच, रक्त परीक्षण और लक्षणों के अनुसार दवा के लिए अस्पताल/डॉक्टर से परामर्श लें। रक्त परीक्षण के बिना अंतिम रोग तय नहीं किया जा सकता।",
    bloodTestRequiredTitle: "अनुशंसित रक्त परीक्षण",
    bloodTestAdvice: "सटीक कारण जानने के लिए रक्त परीक्षण (CBC, डेंगू NS1, टाइफाइड, मलेरिया) करवाएं और डॉक्टर से परामर्श करें।",
    findNearbyLabs: "नजदीकी ब्लड टेस्ट लैब खोजें",
    findNearbyHospital: "नजदीकी अस्पताल / क्लीनिक पर जाएं",
    differentialCandidatesSubtitle: "रक्त परीक्षण द्वारा पुष्टि की जाने वाली प्रारंभिक रोग संभावनाएं:",

    // Real-Time Doctor Modules
    bodyMap: "शारीरिक दर्द मानचित्र",
    medicalVision: "चिकित्सीय दृष्टि स्कैनर",
    liveVitals: "शारीरिक महत्वपूर्ण माप (NEWS2)",
    clinicianMode: "चिकित्सक मोड (SOAP)",
    patientMode: "मरीज़ मोड",
    emergencyDial: "🚨 आपातकालीन कॉल (108 / 911 / 112)",
    findNearbyER: "🏥 नजदीकी 24/7 अस्पताल",
    dayTracker: "दीर्घकालिक सुधार ट्रैकर",

    // Chat
    chatTitle: "AI मेडिकल चैट",
    chatSubtitle: "मेडिकल AI द्वारा संचालित ज्ञान सहायक",
    chatPlaceholder: "किसी भी बीमारी, दवा या लक्षण के बारे में पूछें...",

    // History
    historyTitle: "मरीज़ का इतिहास",
    historySubtitle: "हाल के परामर्श और रिकॉर्ड",
    records: "रिकॉर्ड",
    noRecords: "कोई रिकॉर्ड नहीं मिला",
    close: "बंद करें",

    // Analytics
    analyticsTitle: "विश्लेषण",
    analyticsSubtitle: "मरीज़ के डेटा से चिकित्सीय जानकारी",
    totalConsultations: "कुल परामर्श",
    topDiseases: "शीर्ष बीमारियां",
    triageDistribution: "आपातकालीन स्थिति वितरण",
    agentPerformance: "AI एजेंट का प्रदर्शन",

    // Profile
    profileTitle: "मेरी प्रोफ़ाइल",
    profileSubtitle: "अपना खाता प्रबंधित करें",
    editProfile: "प्रोफ़ाइल संपादित करें",
    saveChanges: "परिवर्तन सहेजें",
    cancel: "रद्द करें",
    yourRole: "भूमिका",
    memberSince: "सदस्य बने",
    lastLogin: "अंतिम लॉगिन",
    recentActivity: "हाल की गतिविधि",
    noActivity: "कोई परामर्श नहीं मिला।",
    logout: "साइन आउट",
  },
};

export const t = (lang, key) => {
  return translations[lang]?.[key] ?? translations.en[key] ?? key;
};

// Helper for dynamic question and option localization
export const localizeQuestion = (lang, q) => {
  if (!q || !lang || lang === "en") return q;

  const TA_QUESTIONS = {
    ask_age: {
      text: "நோயாளிக்கு சிறந்த மருத்துவ ஆலோசனை வழங்க அவர்களின் வயதை குறிப்பிடவும்:",
      placeholder: "வயதை உள்ளிடவும் (எ.கா. 28)"
    },
    chest_nature: {
      text: "நெஞ்சு அசௌகரியம் எவ்வாறு உணரப்படுகிறது?",
      options: [
        "விலா எலும்புகள் / மார்பெலும்பை அழுத்தும் போது கூர்மையான வலி (தொட்டால் வலிப்பது)",
        "மார்பின் நடுவில் கடுமையான அழுத்தம், பிழிவது போன்ற இறுக்கம்",
        "நெஞ்செரிச்சல் / அமில எதிர்ப்பளிப்பு",
        "மார்பு மற்றும் உடலில் மந்தமான தசை வலி"
      ]
    },
    chest_radiation_redflag: {
      text: "வலி இடது கை, தாடை, கழுத்து அல்லது முதுகுக்கு பரவுகிறதா, அல்லது வியர்வை / மயக்கம் உள்ளதா?",
      options: ["ஆம் (அவசர அறிகுறி)", "இல்லை"]
    },
    chest_duration: {
      text: "இந்த நெஞ்சு அசௌகரியம் எவ்வளவு காலமாக உள்ளது?",
      options: ["கடந்த சில மணிநேரங்களில் தொடங்கியது", "1–3 நாட்கள்", "ஒரு வாரத்திற்கும் மேலாக", "உடல் அசைவுகளுடன் விட்டு விட்டு வருவது"]
    },
    chest_cough_fever: {
      text: "உங்களுக்கு இருமல், கடுமையான காய்ச்சல் அல்லது சளி உள்ளதா?",
      options: ["ஆம்", "இல்லை"]
    },
    resp_duration: {
      text: "இருமல் அல்லது சுவாச அறிகுறிகள் எத்தனை நாட்களாக உள்ளன?",
      options: ["1–3 நாட்கள் (தீவிரமானது)", "4–7 நாட்கள்", "1–3 வாரங்கள்", "3 வாரங்களுக்கும் மேலாக"]
    },
    resp_cough_nature: {
      text: "உங்கள் இருமல் எவ்வாறு உள்ளது மற்றும் சளி வருகிறதா?",
      options: [
        "வறட்டு இருமல் (சளி இல்லை)",
        "மூக்கொழுகலுடன் தெளிவான சளி",
        "மஞ்சள் அல்லது பச்சை நிற தடித்த சளி",
        "இருமல் இல்லை, முக்கியமாக தொண்டை வலி மற்றும் தும்மல்"
      ]
    },
    resp_fever_chills: {
      text: "உங்களுக்கு காய்ச்சல், குளிர் நடுக்கம் அல்லது பொதுவான உடல் வலி உள்ளதா?",
      options: ["காய்ச்சல் இல்லை", "லேசான காய்ச்சல் (<100°F)", "குளிர் நடுக்கத்துடன் அதிக காய்ச்சல் (>101°F)"]
    },
    resp_breath_difficulty: {
      text: "ஓய்வெடுக்கும் போதும் மூச்சுத் திணறல் அல்லது இழுப்பு உள்ளதா?",
      options: ["ஆம்", "இல்லை"]
    },
    resp_throat_swallowing: {
      text: "விழுங்குவது மிகவும் வலியாக உள்ளதா, அல்லது மூக்கொழுகுதல் மற்றும் தும்மல் உள்ளதா?",
      options: ["விழுங்குவதில் வலி / தொண்டை வலி", "மூக்கொழுகுதல் மற்றும் தும்மல்", "இரண்டும்", "எதுவும் இல்லை"]
    },
    headache_location: {
      text: "தலைவலி எங்கு உள்ளது மற்றும் அதன் தன்மை என்ன?",
      options: [
        "ஒரு பக்க துடிக்கும் தலைவலி",
        "நெற்றியின் இருபுறமும் இறுக்கமான பட்டை போன்ற வலி",
        "கண்கள், நெற்றி மற்றும் கன்ன எலும்புகளுக்கு பின்னால் வலி (முக அழுத்தம்)",
        "ஒரு கண்ணைச் சுற்றி கூர்மையான குத்தும் வலி"
      ]
    },
    headache_nausea_aura: {
      text: "பிரகாசமான வெளிச்சம்/ஒலிக்கு உணர்திறன் உள்ளதா, அல்லது தலைவலியுடன் குமட்டல் உள்ளதா?",
      options: ["ஆம் (குமட்டல் / வெளிச்ச உணர்திறனுடன்)", "இல்லை"]
    },
    headache_dizziness_type: {
      text: "தலையை திருப்பும்போது அறை சுழல்வது போல உணர்கிறீர்களா (மயக்கம்), அல்லது தலைச்சுற்றல் உள்ளதா?",
      options: ["சுழல் போன்ற உணர்வு (வெர்டிகோ)", "தலைச்சுற்றல் / மயக்கம்", "மயக்கம் இல்லை"]
    },
    headache_thunderclap_redflag: {
      text: "இந்த தலைவலி திடீரென சில நொடிகளில் தீவிரமாக தாக்கியதா, அல்லது பலவீனம்/பேச்சு குறைபாடு உள்ளதா?",
      options: ["ஆம் (அவசர அறிகுறி)", "இல்லை"]
    },
    abd_location: {
      text: "வயிற்று அசௌகரியம் எங்கு அமைந்துள்ளது?",
      options: [
        "மேல் நடு வயிறு (எரிச்சல் / அமிலத்தன்மை)",
        "அடிவயிறு / பொதுவான பிடிப்பு",
        "வலது கீழ் பகுதி (கூர்மையான வலி)",
        "வாயு மற்றும் வீக்கத்துடன் உடல் முழுவதும்"
      ]
    },
    abd_bowel_vomit: {
      text: "வயிற்றுப்போக்கு, வாந்தி அல்லது மலச்சிக்கல் உள்ளதா?",
      options: [
        "அடிக்கடி நீர்ம வயிற்றுப்போக்கு",
        "குமட்டல் மற்றும் வாந்தி மட்டுமே",
        "வாந்தி மற்றும் வயிற்றுப்போக்கு இரண்டும்",
        "மலச்சிக்கல்",
        "வயிற்றுப்போக்கு அல்லது வாந்தி இல்லை"
      ]
    },
    abd_duration: {
      text: "இந்த செரிமான அறிகுறிகள் எவ்வளவு காலமாக உள்ளன?",
      options: ["இன்று தொடங்கியது / < 24 மணி நேரம்", "1–3 நாட்கள்", "4–7 நாட்கள்", "நீண்ட காலம் (> 2 வாரங்கள்)"]
    },
    abd_blood_redflag: {
      text: "வாந்தியில் இரத்தம் அல்லது கருப்பு/இரத்த மலம் உள்ளதா?",
      options: ["ஆம் (அவசர அறிகுறி)", "இல்லை"]
    },
    abd_meal_relation: {
      text: "சாப்பிட்ட பிறகு அல்லது படுத்த பிறகு நெஞ்செரிச்சல் அதிகரிக்கிறதா?",
      options: [
        "உணவுக்குப் பின் / படுக்கும் போது அதிகம்",
        "சாப்பிட்ட பின் அல்லது அமில நீக்கியால் குணமாகிறது",
        "உணவோடு தொடர்பில்லை"
      ]
    },
    fever_cycles_rash: {
      text: "காய்ச்சல் எவ்வாறு வருகிறது மற்றும் உடலில் தடிப்புகள் உள்ளதா?",
      options: [
        "தொடர்ச்சியான அதிக காய்ச்சல்",
        "குளிர் நடுக்கத்துடன் விட்டு விட்டு வரும் காய்ச்சல்",
        "தோல் தடிப்பு / புள்ளிகளுடன் கூடிய காய்ச்சல்",
        "மிதமான காய்ச்சல்"
      ]
    }
  };

  const HI_QUESTIONS = {
    ask_age: {
      text: "मरीज़ को सटीक चिकित्सीय सलाह देने के लिए कृपया उनकी उम्र बताएं:",
      placeholder: "उम्र दर्ज करें (जैसे 28)"
    },
    chest_nature: {
      text: "सीने में बेचैनी किस तरह की महसूस हो रही है?",
      options: [
        "पसलियों/सीने की हड्डी को दबाने पर तेज दर्द (छूने पर दर्द)",
        "सीने के बीच में भारी दबाव, निचोड़न या जकड़न",
        "सीने में जलन / एसिड रिफ्लक्स",
        "सीने और शरीर में हल्का मांसपेशियों का दर्द"
      ]
    },
    chest_radiation_redflag: {
      text: "क्या दर्द बाएं हाथ, जबड़े, गर्दन या पीठ में फैल रहा है, या पसीना / चक्कर आ रहे हैं?",
      options: ["हाँ (आपातकालीन संकेत)", "नहीं"]
    },
    chest_duration: {
      text: "यह सीने की तकलीफ कितने समय से है?",
      options: ["पिछले कुछ घंटों में शुरू हुआ", "1–3 दिन", "एक सप्ताह से अधिक", "उठने-बैठने पर रुक-रुक कर"]
    },
    chest_cough_fever: {
      text: "क्या आपको खांसी, तेज बुखार या बलगम है?",
      options: ["हाँ", "नहीं"]
    },
    resp_duration: {
      text: "खांसी या सांस से जुड़े लक्षण कितने दिनों से हैं?",
      options: ["1–3 दिन (तीव्र)", "4–7 दिन", "1–3 सप्ताह", "3 सप्ताह से अधिक"]
    },
    resp_cough_nature: {
      text: "आपकी खांसी कैसी है और क्या बलगम आ रहा है?",
      options: [
        "सूखी खांसी (बलगम नहीं)",
        "बहती नाक के साथ पतला बलगम",
        "गाढ़ा पीला या हरा बलगम",
        "खांसी नहीं, मुख्य रूप से गले में खराश और छींकें"
      ]
    },
    resp_fever_chills: {
      text: "क्या आपको बुखार, कंपकंपी या शरीर में दर्द है?",
      options: ["बुखार नहीं है", "हल्का बुखार (<100°F)", "कंपकंपी के साथ तेज बुखार (>101°F)"]
    },
    resp_breath_difficulty: {
      text: "क्या आराम करते समय भी सांस लेने में तकलीफ या घरघराहट हो रही है?",
      options: ["हाँ", "नहीं"]
    },
    resp_throat_swallowing: {
      text: "क्या निगलने में बहुत दर्द हो रहा है, या नाक बह रही है और छींकें आ रही हैं?",
      options: ["निगलने में दर्द / गले में खराश", "नाक बहना और छींकना", "दोनों", "कोई नहीं"]
    },
    headache_location: {
      text: "सिरदर्द कहाँ है और इसका प्रकार क्या है?",
      options: [
        "एक तरफ का धड़कता हुआ सिरदर्द",
        "माथे के दोनों तरफ पट्टी जैसा जकड़न वाला दर्द",
        "आंखों, माथे और गालों के पीछे दबाव (चेहरे का दबाव)",
        "एक आंख के आसपास तेज चुभने वाला दर्द"
      ]
    },
    headache_nausea_aura: {
      text: "क्या तेज रोशनी/आवाज से परेशानी है, या सिरदर्द के साथ उल्टी/मतली आ रही है?",
      options: ["हाँ (मतली / रोशनी के प्रति संवेदनशीलता के साथ)", "नहीं"]
    },
    headache_dizziness_type: {
      text: "क्या सिर घुमाने पर कमरा घूमता हुआ लगता है (चक्कर), या हल्कापन महसूस हो रहा है?",
      options: ["घूमने जैसा अहसास (वर्टिगो)", "सिर में हल्कापन / बेहोशी जैसा", "चक्कर नहीं है"]
    },
    headache_thunderclap_redflag: {
      text: "क्या यह सिरदर्द अचानक कुछ ही सेकंड में असहनीय हो गया, या कमजोरी/बोलने में कठिनाई है?",
      options: ["हाँ (आपातकालीन संकेत)", "नहीं"]
    },
    abd_location: {
      text: "पेट में तकलीफ कहाँ पर है?",
      options: [
        "ऊपरी पेट के बीच में (जलन / एसिडिटी)",
        "निचला पेट / सामान्य मरोड़",
        "दाईं तरफ नीचे (तेज दर्द)",
        "गैस और सूजन के साथ पूरे पेट में"
      ]
    },
    abd_bowel_vomit: {
      text: "क्या आपको दस्त, उल्टी या कब्ज है?",
      options: [
        "बार-बार पानी जैसा दस्त",
        "केवल मतली और उल्टी",
        "उल्टी और दस्त दोनों",
        "कब्ज की समस्या",
        "दस्त या उल्टी नहीं"
      ]
    },
    abd_duration: {
      text: "पाचन से जुड़े ये लक्षण कितने समय से हैं?",
      options: ["आज शुरू हुआ / < 24 घंटे", "1–3 दिन", "4–7 दिन", "लंबे समय से (> 2 सप्ताह)"]
    },
    abd_blood_redflag: {
      text: "क्या उल्टी में खून या काला/खूनी मल आया है?",
      options: ["हाँ (आपातकालीन संकेत)", "नहीं"]
    },
    abd_meal_relation: {
      text: "क्या खाने के बाद या लेटने पर सीने में जलन बढ़ जाती है?",
      options: [
        "भोजन के बाद / लेटने पर अधिक जलन",
        "खाने के बाद या एंटासिड से आराम मिलता है",
        "भोजन से कोई संबंध नहीं"
      ]
    },
    fever_cycles_rash: {
      text: "बुखार किस प्रकार आ रहा है और क्या शरीर पर चकत्ते हैं?",
      options: [
        "लगातार तेज बुखार",
        "कंपकंपी के साथ रुक-रुक कर आने वाला बुखार",
        "त्वचा पर लाल चकत्तों के साथ बुखार",
        "हल्का बुखार"
      ]
    }
  };

  const dict = lang === "ta" ? TA_QUESTIONS : HI_QUESTIONS;
  const match = dict[q.id];
  if (match) {
    return {
      ...q,
      text: match.text || q.text,
      placeholder: match.placeholder || q.placeholder,
      options: match.options || q.options
    };
  }
  return q;
};
