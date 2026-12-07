export type Lang = "en" | "ta" | "hi";

export const LANG_LABELS: Record<Lang, string> = {
  en: "EN",
  ta: "தமிழ்",
  hi: "हिन्दी",
};

type Dict = Record<string, Record<Lang, string>>;

export const dict: Dict = {
  brand: { en: "Clinical Decision Support", ta: "மருத்துவ முடிவு ஆதரவு", hi: "क्लिनिकल निर्णय सहायता" },
  nav_checker: { en: "Symptom Checker", ta: "அறிகுறி பரிசோதனை", hi: "लक्षण जांच" },
  nav_history: { en: "History", ta: "வரலாறு", hi: "इतिहास" },
  nav_dashboard: { en: "Dashboard", ta: "டாஷ்போர்டு", hi: "डैशबोर्ड" },
  sign_in: { en: "Sign in", ta: "உள்நுழைய", hi: "साइन इन करें" },
  sign_out: { en: "Sign out", ta: "வெளியேறு", hi: "साइन आउट" },
  hi_user: { en: "Hi", ta: "வணக்கம்", hi: "नमस्ते" },

  // Auth dialog
  auth_signin_title: { en: "Sign in", ta: "உள்நுழைய", hi: "साइन इन करें" },
  auth_signup_title: { en: "Create account", ta: "கணக்கை உருவாக்கு", hi: "खाता बनाएं" },
  auth_name: { en: "Name", ta: "பெயர்", hi: "नाम" },
  auth_email: { en: "Email", ta: "மின்னஞ்சல்", hi: "ईमेल" },
  auth_password: { en: "Password", ta: "கடவுச்சொல்", hi: "पासवर्ड" },
  auth_no_account: { en: "No account? ", ta: "கணக்கு இல்லையா? ", hi: "खाता नहीं है? " },
  auth_have_account: { en: "Have an account? ", ta: "ஏற்கனவே கணக்கு உள்ளதா? ", hi: "पहले से खाता है? " },
  auth_create_one: { en: "Create one", ta: "ஒன்றை உருவாக்கு", hi: "बनाएं" },
  auth_signin_instead: { en: "Sign in instead", ta: "பதிலாக உள்நுழைய", hi: "इसके बजाय साइन इन करें" },
  auth_please_wait: { en: "Please wait…", ta: "காத்திருக்கவும்…", hi: "कृपया प्रतीक्षा करें…" },

  // Symptom checker page
  checker_title: { en: "Symptom Checker", ta: "அறிகுறி பரிசோதனை", hi: "लक्षण जांच" },
  checker_subtitle: {
    en: "Describe symptoms in plain language. This is a research prototype for preliminary guidance only — not a substitute for professional medical evaluation.",
    ta: "அறிகுறிகளை எளிய மொழியில் விவரிக்கவும். இது ஒரு ஆராய்ச்சி முன்மாதிரி மட்டுமே — தொழில்முறை மருத்துவ ஆலோசனைக்கு மாற்றாக இல்லை.",
    hi: "लक्षणों को सरल भाषा में बताएं। यह केवल एक शोध प्रोटोटाइप है — पेशेवर चिकित्सा मूल्यांकन का विकल्प नहीं है।",
  },
  form_symptoms_label: { en: "Symptoms", ta: "அறிகுறிகள்", hi: "लक्षण" },
  form_symptoms_placeholder: {
    en: "e.g. fever with chills and body pain for 2 days",
    ta: "எ.கா. 2 நாட்களாக காய்ச்சல், குளிர் மற்றும் உடல் வலி",
    hi: "जैसे 2 दिनों से बुखार, ठंड लगना और शरीर में दर्द",
  },
  form_age: { en: "Age", ta: "வயது", hi: "आयु" },
  form_gender: { en: "Gender", ta: "பாலினம்", hi: "लिंग" },
  form_gender_unspecified: { en: "Not specified", ta: "குறிப்பிடப்படவில்லை", hi: "निर्दिष्ट नहीं" },
  form_gender_male: { en: "Male", ta: "ஆண்", hi: "पुरुष" },
  form_gender_female: { en: "Female", ta: "பெண்", hi: "महिला" },
  form_gender_other: { en: "Other", ta: "மற்றவை", hi: "अन्य" },
  form_allergies: { en: "Known allergies (comma separated)", ta: "தெரிந்த ஒவ்வாமைகள் (கமாவால் பிரிக்கவும்)", hi: "ज्ञात एलर्जी (कॉमा से अलग करें)" },
  form_conditions: { en: "Pre-existing conditions (comma separated)", ta: "முன்பே உள்ள நோய்கள் (கமாவால் பிரிக்கவும்)", hi: "पूर्व-मौजूदा स्थितियां (कॉमा से अलग करें)" },
  form_current_medications: { en: "Current medications (comma separated)", ta: "தற்போது எடுத்துக்கொள்ளும் மருந்துகள் (கமாவால் பிரிக்கவும்)", hi: "वर्तमान दवाएं (कॉमा से अलग करें)" },
  form_patient_name: { en: "Patient name (optional)", ta: "நோயாளியின் பெயர் (விருப்பம்)", hi: "रोगी का नाम (वैकल्पिक)" },
  form_run: { en: "Run Assessment", ta: "மதிப்பீட்டை இயக்கு", hi: "मूल्यांकन चलाएं" },
  form_running: { en: "Running 10-stage pipeline…", ta: "10-நிலை செயலாக்கம் இயங்குகிறது…", hi: "10-चरण प्रक्रिया चल रही है…" },

  // Result panel
  result_predicted: { en: "Predicted condition", ta: "கணிக்கப்பட்ட நிலை", hi: "अनुमानित स्थिति" },
  result_confidence: { en: "Confidence", ta: "நம்பகத்தன்மை", hi: "विश्वास स्तर" },
  result_source: { en: "Source", ta: "மூலம்", hi: "स्रोत" },
  result_other_candidates: { en: "Other candidates considered", ta: "பரிசீலிக்கப்பட்ட மற்ற சாத்தியங்கள்", hi: "विचार किए गए अन्य विकल्प" },
  result_treatment: { en: "Treatment", ta: "சிகிச்சை", hi: "उपचार" },
  result_drug: { en: "Drug", ta: "மருந்து", hi: "दवा" },
  result_drug_none: { en: "None eligible — clinician review needed", ta: "தகுதியான மருந்து இல்லை — மருத்துவர் ஆலோசனை தேவை", hi: "कोई उपयुक्त दवा नहीं — चिकित्सक की समीक्षा आवश्यक" },
  result_dosage: { en: "Dosage", ta: "அளவு", hi: "खुराक" },
  result_safety_check: { en: "Safety check", ta: "பாதுகாப்பு சரிபார்ப்பு", hi: "सुरक्षा जांच" },
  result_lifestyle: { en: "Lifestyle guidance", ta: "வாழ்க்கை முறை வழிகாட்டுதல்", hi: "जीवनशैली मार्गदर्शन" },
  result_seek_care: { en: "Seek care if", ta: "எப்போது மருத்துவரை அணுகவும்", hi: "कब चिकित्सा सहायता लें" },
  result_followup: { en: "Follow-up questions", ta: "தொடர் கேள்விகள்", hi: "अनुवर्ती प्रश्न" },
  result_followup_none: { en: "None — input was sufficient.", ta: "எதுவும் இல்லை — தகவல் போதுமானது.", hi: "कोई नहीं — जानकारी पर्याप्त थी।" },
  result_pipeline_info: { en: "Pipeline info", ta: "செயலாக்க தகவல்", hi: "प्रक्रिया जानकारी" },
  result_consultation_id: { en: "Consultation ID", ta: "ஆலோசனை எண்", hi: "परामर्श आईडी" },
  result_execution_time: { en: "Execution time", ta: "செயல்படுத்தல் நேரம்", hi: "निष्पादन समय" },
  result_triage_category: { en: "Triage category", ta: "முன்னுரிமை வகை", hi: "ट्राइएज श्रेणी" },
  result_overspecific: { en: "Over-specific flag", ta: "மிகை-குறிப்பிட்ட கொடி", hi: "अति-विशिष्ट ध्वज" },
  result_download_pdf: { en: "Download PDF report", ta: "PDF அறிக்கையை பதிவிறக்கு", hi: "पीडीएफ रिपोर्ट डाउनलोड करें" },
  result_generating: { en: "Generating…", ta: "உருவாக்குகிறது…", hi: "बनाया जा रहा है…" },
  result_play_voice: { en: "Play voice summary", ta: "குரல் சுருக்கத்தை இயக்கு", hi: "आवाज़ सारांश चलाएं" },
  result_emergency_title: { en: "Emergency escalation", ta: "அவசர மேலாண்மை", hi: "आपातकालीन स्तरवृद्धि" },
  result_yes: { en: "Yes", ta: "ஆம்", hi: "हाँ" },
  result_no: { en: "No", ta: "இல்லை", hi: "नहीं" },
  result_interaction_title: { en: "Interaction with", ta: "இதனுடன் தொடர்பு", hi: "इसके साथ इंटरैक्शन" },
  result_critical_title: { en: "CRITICAL", ta: "அவசரநிலை", hi: "गंभीर" },
  result_critical_message: {
    en: "This presentation has scored HIGH severity. Please seek immediate medical attention or visit the nearest emergency department without delay.",
    ta: "இந்த நிலை உயர் தீவிரத்துடன் மதிப்பிடப்பட்டுள்ளது. உடனடியாக மருத்துவ உதவியை நாடவும் அல்லது தாமதமின்றி அருகிலுள்ள அவசர சிகிச்சைப் பிரிவுக்குச் செல்லவும்.",
    hi: "इस स्थिति को उच्च गंभीरता के रूप में आंका गया है। कृपया तुरंत चिकित्सा सहायता लें या बिना देरी किए निकटतम आपातकालीन विभाग जाएं।",
  },

  // History page
  history_title: { en: "Consultation History", ta: "ஆலோசனை வரலாறு", hi: "परामर्श इतिहास" },
  history_subtitle: { en: "Sign in to view your saved consultations.", ta: "உங்கள் சேமிக்கப்பட்ட ஆலோசனைகளைப் பார்க்க உள்நுழையவும்.", hi: "अपने सहेजे गए परामर्श देखने के लिए साइन इन करें।" },
  history_signin_prompt: { en: "Sign in to load history.", ta: "வரலாற்றை ஏற்ற உள்நுழையவும்.", hi: "इतिहास लोड करने के लिए साइन इन करें।" },
  history_loading: { en: "Loading…", ta: "ஏற்றுகிறது…", hi: "लोड हो रहा है…" },
  history_empty: { en: "No consultations yet.", ta: "இதுவரை ஆலோசனைகள் இல்லை.", hi: "अभी तक कोई परामर्श नहीं।" },
  history_col_id: { en: "ID", ta: "எண்", hi: "आईडी" },
  history_col_patient: { en: "Patient", ta: "நோயாளி", hi: "रोगी" },
  history_col_symptoms: { en: "Symptoms", ta: "அறிகுறிகள்", hi: "लक्षण" },
  history_col_predicted: { en: "Predicted", ta: "கணிக்கப்பட்டது", hi: "अनुमानित" },
  history_col_safety: { en: "Safety", ta: "பாதுகாப்பு", hi: "सुरक्षा" },

  // Dashboard page
  dash_title: { en: "Analytics Dashboard", ta: "பகுப்பாய்வு டாஷ்போர்டு", hi: "एनालिटिक्स डैशबोर्ड" },
  dash_subtitle: { en: "Aggregate stats across all consultations run on this backend.", ta: "இந்த பின்தளத்தில் நடத்தப்பட்ட அனைத்து ஆலோசனைகளின் மொத்த புள்ளிவிவரங்கள்.", hi: "इस बैकएंड पर चलाए गए सभी परामर्शों के समग्र आंकड़े।" },
  dash_refresh: { en: "Refresh", ta: "புதுப்பிக்க", hi: "रीफ्रेश करें" },
  dash_total: { en: "Total consultations", ta: "மொத்த ஆலோசனைகள்", hi: "कुल परामर्श" },
  dash_avg_age: { en: "Avg. patient age", ta: "சராசரி நோயாளி வயது", hi: "औसत रोगी आयु" },
  dash_chatbot_queries: { en: "Chatbot queries", ta: "அரட்டை பாட் கேள்விகள்", hi: "चैटबॉट प्रश्न" },
  dash_safety_blocks: { en: "Safety blocks", ta: "பாதுகாப்பு தடுப்புகள்", hi: "सुरक्षा रोक" },
  dash_top_conditions: { en: "Top predicted conditions", ta: "முதன்மையாக கணிக்கப்பட்ட நிலைகள்", hi: "शीर्ष अनुमानित स्थितियां" },
  dash_safety_breakdown: { en: "Safety action breakdown", ta: "பாதுகாப்பு நடவடிக்கை பிரிவு", hi: "सुरक्षा कार्रवाई विवरण" },
  dash_no_data: { en: "No data yet.", ta: "இன்னும் தரவு இல்லை.", hi: "अभी तक कोई डेटा नहीं।" },

  // Chat widget
  chat_title: { en: "Dr. MedAI", ta: "டாக்டர் மெட்AI", hi: "डॉ. मेडएआई" },
  chat_intro: {
    en: "Hi, I'm Dr. MedAI. Ask me a general health question — for symptom assessment, use the Symptom Checker.",
    ta: "வணக்கம், நான் டாக்டர் மெட்AI. பொதுவான உடல்நல கேள்வியைக் கேளுங்கள் — அறிகுறி மதிப்பீட்டிற்கு அறிகுறி பரிசோதனையைப் பயன்படுத்தவும்.",
    hi: "नमस्ते, मैं डॉ. मेडएआई हूं। मुझसे सामान्य स्वास्थ्य प्रश्न पूछें — लक्षण मूल्यांकन के लिए लक्षण जांच का उपयोग करें।",
  },
  chat_placeholder: { en: "Ask a general health question…", ta: "பொதுவான உடல்நல கேள்வியைக் கேளுங்கள்…", hi: "सामान्य स्वास्थ्य प्रश्न पूछें…" },
  chat_redirect_tip: {
    en: "Tip: switch to the Symptom Checker tab for an actual assessment.",
    ta: "குறிப்பு: உண்மையான மதிப்பீட்டிற்கு அறிகுறி பரிசோதனை தாவலுக்கு மாறவும்.",
    hi: "सुझाव: वास्तविक मूल्यांकन के लिए लक्षण जांच टैब पर जाएं।",
  },
  chat_unavailable: {
    en: "Chatbot unavailable right now.",
    ta: "அரட்டை பாட் தற்போது கிடைக்கவில்லை.",
    hi: "चैटबॉट अभी उपलब्ध नहीं है।",
  },

  // Sidebar / app shell
  brand_badge: { en: "2.0", ta: "2.0", hi: "2.0" },
  brand_tagline: {
    en: "Multi-Agent Clinical Intelligence System",
    ta: "பல்-முகவர் மருத்துவ நுண்ணறிவு அமைப்பு",
    hi: "मल्टी-एजेंट क्लिनिकल इंटेलिजेंस सिस्टम",
  },
  sidebar_new_assessment: { en: "New Assessment", ta: "புதிய மதிப்பீடு", hi: "नया मूल्यांकन" },
  sidebar_diagnose: { en: "Diagnose", ta: "நோய் கண்டறிதல்", hi: "रोग निदान" },
  sidebar_chat: { en: "AI Chat", ta: "AI அரட்டை", hi: "AI चैट" },
  sidebar_lifestyle: { en: "Lifestyle", ta: "வாழ்க்கை முறை", hi: "जीवनशैली" },
  sidebar_history: { en: "History", ta: "வரலாறு", hi: "इतिहास" },
  sidebar_analytics: { en: "Analytics", ta: "பகுப்பாய்வு", hi: "विश्लेषण" },
  sidebar_profile: { en: "Profile", ta: "சுயவிவரம்", hi: "प्रोफ़ाइल" },
  sidebar_language: { en: "Language", ta: "மொழி", hi: "भाषा" },
  sidebar_backend_server: { en: "Backend Server", ta: "பின்தள சேவையகம்", hi: "बैकएंड सर्वर" },
  sidebar_online: { en: "Online", ta: "இணைப்பில் உள்ளது", hi: "ऑनलाइन" },
  sidebar_offline: { en: "Offline — Start backend!", ta: "இணைப்பில் இல்லை — பின்தளத்தை தொடங்குங்கள்!", hi: "ऑफ़लाइन — बैकएंड शुरू करें!" },
  sidebar_backend_offline_banner: {
    en: "Backend Offline — Cannot Connect to AI Server",
    ta: "பின்தளம் இணைப்பில் இல்லை — AI சேவையகத்துடன் இணைக்க முடியவில்லை",
    hi: "बैकएंड ऑफ़लाइन — एआई सर्वर से कनेक्ट नहीं हो सका",
  },
  sidebar_backend_offline_hint: {
    en: "Run: uvicorn app.main:app --reload --port 8000 inside the backend folder.",
    ta: "பின்தள கோப்புறையில் இயக்கவும்: uvicorn app.main:app --reload --port 8000",
    hi: "बैकएंड फ़ोल्डर के अंदर चलाएं: uvicorn app.main:app --reload --port 8000",
  },

  // Landing page
  landing_badge: { en: "Multi-Agent Clinical Intelligence System", ta: "பல்-முகவர் மருத்துவ நுண்ணறிவு அமைப்பு", hi: "मल्टी-एजेंट क्लिनिकल इंटेलिजेंस सिस्टम" },
  landing_title_1: { en: "Agentic AI Clinical", ta: "ஏஜென்டிக் AI மருத்துவ", hi: "एजेंटिक एआई क्लिनिकल" },
  landing_title_2: { en: "Decision Support System", ta: "முடிவு ஆதரவு அமைப்பு", hi: "निर्णय सहायता प्रणाली" },
  landing_subtitle: {
    en: "Preliminary symptom assessment powered by 10 collaborating AI agents — local ML classification, LLaMA fallback reasoning, structured drug-safety checks, and multilingual voice consults.",
    ta: "10 ஒத்துழைக்கும் AI முகவர்களால் இயக்கப்படும் ஆரம்ப அறிகுறி மதிப்பீடு — உள்ளூர் ML வகைப்பாடு, LLaMA பின்வாங்கல் தர்க்கம், கட்டமைக்கப்பட்ட மருந்து-பாதுகாப்பு சரிபார்ப்புகள் மற்றும் பன்மொழி குரல் ஆலோசனைகள்.",
    hi: "10 सहयोगी एआई एजेंटों द्वारा संचालित प्रारंभिक लक्षण मूल्यांकन — स्थानीय एमएल वर्गीकरण, LLaMA फॉलबैक तर्क, संरचित दवा-सुरक्षा जांच, और बहुभाषी वॉयस परामर्श।",
  },
  landing_cta_start: { en: "Start Clinical Consultation", ta: "மருத்துவ ஆலோசனையைத் தொடங்கு", hi: "क्लिनिकल परामर्श शुरू करें" },
  landing_cta_chat: { en: "Talk to Dr. MedAI", ta: "டாக்டர் மெட்AI உடன் பேசு", hi: "डॉ. मेडएआई से बात करें" },
  landing_pipeline: { en: "10-Agent Pipeline", ta: "10-முகவர் செயலாக்கம்", hi: "10-एजेंट पाइपलाइन" },
  landing_features: { en: "Features", ta: "அம்சங்கள்", hi: "विशेषताएं" },
  landing_sign_in: { en: "Sign In", ta: "உள்நுழைய", hi: "साइन इन करें" },

  // Profile page
  profile_title: { en: "Profile", ta: "சுயவிவரம்", hi: "प्रोफ़ाइल" },
  profile_signed_in_as: { en: "Signed in as", ta: "இதன் மூலம் உள்நுழைந்துள்ளீர்கள்", hi: "इस रूप में साइन इन" },
  profile_not_signed_in: { en: "You're not signed in.", ta: "நீங்கள் உள்நுழையவில்லை.", hi: "आप साइन इन नहीं हैं।" },
  profile_role: { en: "Role", ta: "பங்கு", hi: "भूमिका" },

  // Quick clinical test scenarios
  scenarios_title: { en: "Clinical test scenarios", ta: "மருத்துவ பரிசோதனை காட்சிகள்", hi: "क्लिनिकल परीक्षण परिदृश्य" },
  scenarios_click_to_test: { en: "Click to test", ta: "சோதிக்க கிளிக் செய்யவும்", hi: "परीक्षण के लिए क्लिक करें" },
  scenario_acute_fever: { en: "Acute Fever", ta: "கடுமையான காய்ச்சல்", hi: "तीव्र बुखार" },
  scenario_cold_cough: { en: "Cold & Cough", ta: "சளி & இருமல்", hi: "सर्दी और खांसी" },
  scenario_body_pain: { en: "Body Pain", ta: "உடல் வலி", hi: "शरीर में दर्द" },
  scenario_migraine: { en: "Acute Migraine", ta: "கடுமையான தலைவலி", hi: "तीव्र माइग्रेन" },

  // Emergency contacts
  emergency_title: { en: "Emergency Help", ta: "அவசர உதவி", hi: "आपातकालीन सहायता" },
  emergency_call_ambulance: { en: "Call Ambulance", ta: "ஆம்புலன்ஸை அழைக்கவும்", hi: "एम्बुलेंस को कॉल करें" },
  emergency_national_number: { en: "National Emergency Number", ta: "தேசிய அவசர எண்", hi: "राष्ट्रीय आपातकालीन नंबर" },
  emergency_poison_control: { en: "Poison Control", ta: "விஷக் கட்டுப்பாடு", hi: "विष नियंत्रण" },
  emergency_find_hospitals: { en: "Find Nearby Hospitals", ta: "அருகிலுள்ள மருத்துவமனைகளைக் கண்டறியவும்", hi: "नज़दीकी अस्पताल खोजें" },
  emergency_locating: { en: "Getting your location…", ta: "உங்கள் இருப்பிடத்தைப் பெறுகிறது…", hi: "आपका स्थान प्राप्त किया जा रहा है…" },
  emergency_location_denied: {
    en: "Location access denied — showing a general search instead. Allow location access in your browser for accurate results.",
    ta: "இருப்பிட அணுகல் மறுக்கப்பட்டது — பொதுவான தேடலைக் காட்டுகிறது. துல்லியமான முடிவுகளுக்கு உங்கள் உலாவியில் இருப்பிட அணுகலை அனுமதிக்கவும்.",
    hi: "स्थान पहुंच अस्वीकृत — सामान्य खोज दिखा रहे हैं। सटीक परिणामों के लिए अपने ब्राउज़र में स्थान पहुंच की अनुमति दें।",
  },
  emergency_note: {
    en: "In a life-threatening emergency, call your local emergency number immediately.",
    ta: "உயிருக்கு ஆபத்தான அவசர நிலையில், உடனடியாக உங்கள் உள்ளூர் அவசர எண்ணை அழைக்கவும்.",
    hi: "जानलेवा आपातकाल में, तुरंत अपने स्थानीय आपातकालीन नंबर पर कॉल करें।",
  },
};

export function t(key: keyof typeof dict, lang: Lang): string {
  return dict[key]?.[lang] ?? dict[key]?.en ?? key;
}
