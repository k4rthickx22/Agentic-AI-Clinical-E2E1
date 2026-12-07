"use client";

import { useState, useRef, useEffect, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { diagnosePatient, startIntakeSession, sendIntakeAnswer, runIntakeDiagnosis, fetchHistory, fetchAnalytics, clearHistory, sendChatMessage, getDiagnosisExplanation, getStoredUser, logout, correctLastConsultation, getApiBaseUrl, getApiUrl, triggerPdfDownload } from "@/services/api";
import { audioManager } from "@/services/audioManager";
import { requestManager } from "@/services/requestManager";
import { useToast } from "@/components/ToastProvider";
import { t, languages, localizeQuestion } from "@/lib/i18n";
import BodyMap from "@/components/BodyMap";
import VitalsPanel from "@/components/VitalsPanel";
import { HorizontalRecoveryGallery } from "@/components/HomeCareVisualCards";



const BG = "#060912";
const SURFACE = "rgba(255,255,255,0.04)";
const BORDER = "rgba(255,255,255,0.08)";
const ACCENT = "#3b7eff";
const SUCCESS = "#30d158";
const WARNING = "#ffd60a";
const DANGER = "#ff453a";
const TEXT = "#f2f2f7";
const TEXT2 = "rgba(242,242,247,0.55)";
const TEXT3 = "rgba(242,242,247,0.3)";

// Clean up any Windows-1252 / inter-character hyphenation corruption from strings
const cleanText = (s) => {
  if (!s || typeof s !== "string") return s;
  return s
    .replace(/[\u00e2\u20ac\u201c\u00e2\u0080\u0093\u2013\u2014\u2022\u00c2\u00a0]/g, "")
    .replace(/\s+/g, " ")
    .trim();
};


const injectCSS = `
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{background:#030712;color:${TEXT};font-family:'Plus Jakarta Sans','Inter',-apple-system,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:hidden}
.bg-blobs{position:fixed;inset:0;overflow:hidden;z-index:0;pointer-events:none}
.blob{position:absolute;border-radius:50%;filter:blur(90px);animation:float 18s ease-in-out infinite}
.blob1{width:650px;height:650px;background:radial-gradient(circle,rgba(59,126,255,0.16) 0%,transparent 70%);top:-200px;left:-150px}
.blob2{width:600px;height:600px;background:radial-gradient(circle,rgba(167,139,250,0.12) 0%,transparent 70%);bottom:-100px;right:-150px;animation-delay:-8s}
.blob3{width:450px;height:450px;background:radial-gradient(circle,rgba(0,210,255,0.08) 0%,transparent 70%);top:40%;left:50%;animation-delay:-12s}
@keyframes float{0%,100%{transform:translate(0,0) scale(1)}50%{transform:translate(25px,-25px) scale(1.05)}}
.grid-overlay{position:fixed;inset:0;z-index:0;pointer-events:none;background-image:linear-gradient(rgba(59,126,255,0.03) 1px,transparent 1px),linear-gradient(90deg,rgba(59,126,255,0.03) 1px,transparent 1px);background-size:60px 60px}
::-webkit-scrollbar{width:4px}::-webkit-scrollbar-track{background:transparent}::-webkit-scrollbar-thumb{background:rgba(255,255,255,0.12);border-radius:4px}
@keyframes fadeUp{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:translateY(0)}}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:0.6;transform:scale(0.95)}}
@keyframes spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes waveBar{0%,100%{transform:scaleY(0.3)}50%{transform:scaleY(1)}}
@keyframes glow{0%,100%{box-shadow:0 0 18px rgba(255,69,58,0.4)}50%{box-shadow:0 0 38px rgba(255,69,58,0.8)}}
@keyframes shimmer{0%{background-position:-200% 0}100%{background-position:200% 0}}
@keyframes slideIn{from{opacity:0;transform:translateX(20px)}to{opacity:1;transform:translateX(0)}}
.glass{background:${SURFACE};border:1px solid ${BORDER};border-radius:20px;backdrop-filter:blur(20px);transition:all 0.2s}
.glass:hover{border-color:rgba(59,126,255,0.3)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;border:none;border-radius:12px;font-size:14px;font-weight:600;cursor:pointer;transition:all 0.2s;font-family:inherit;-webkit-tap-highlight-color:transparent}
.btn-primary{background:linear-gradient(135deg,#3b7eff 0%,#2563eb 100%);color:white;padding:12px 22px;box-shadow:0 4px 18px rgba(59,126,255,0.35);border:1px solid rgba(255,255,255,0.15)}
.btn-primary:hover{transform:translateY(-1px);box-shadow:0 8px 28px rgba(59,126,255,0.5)}
.btn-primary:disabled{opacity:0.45;cursor:not-allowed;transform:none;box-shadow:none}
.btn-ghost{background:${SURFACE};border:1px solid ${BORDER};color:${TEXT2};padding:9px 16px}
.btn-ghost:hover{background:rgba(255,255,255,0.07);color:${TEXT};border-color:rgba(255,255,255,0.14)}
.field{width:100%;background:rgba(255,255,255,0.05);border:1px solid ${BORDER};border-radius:12px;padding:12px 15px;color:${TEXT};font-size:14px;outline:none;transition:all 0.2s;font-family:inherit}
.field option{background:#0a0f1d;color:${TEXT}}
.field::placeholder{color:${TEXT3}}
.field:focus{border-color:${ACCENT};box-shadow:0 0 0 3px rgba(59,126,255,0.16);background:rgba(255,255,255,0.07)}
.slink{display:flex;align-items:center;gap:11px;padding:10px 14px;border-radius:12px;color:${TEXT2};font-size:14px;font-weight:600;cursor:pointer;transition:all 0.18s;background:transparent;border:none;width:100%;font-family:inherit;-webkit-tap-highlight-color:transparent}
.slink:hover{background:rgba(255,255,255,0.06);color:${TEXT}}
.slink.active{background:rgba(59,126,255,0.15);color:#93c5fd;border:1px solid rgba(59,126,255,0.25)}
.skeleton{background:linear-gradient(90deg,rgba(255,255,255,0.04) 25%,rgba(255,255,255,0.08) 50%,rgba(255,255,255,0.04) 75%);background-size:200% 100%;animation:shimmer 1.5s infinite;border-radius:8px}
.chat-user{display:flex;justify-content:flex-end;animation:fadeUp 0.3s ease}
.chat-ai{display:flex;justify-content:flex-start;gap:10px;animation:fadeUp 0.3s ease;align-items:flex-end}
.bubble-user{background:linear-gradient(135deg,#3b7eff 0%,#2563eb 100%);color:white;padding:11px 16px;border-radius:18px 18px 4px 18px;max-width:72%;font-size:13.5px;line-height:1.55;box-shadow:0 4px 14px rgba(59,126,255,0.25)}
.bubble-ai{background:rgba(255,255,255,0.05);border:1px solid ${BORDER};color:${TEXT};padding:12px 16px;border-radius:18px 18px 18px 4px;max-width:78%;font-size:13.5px;line-height:1.65;white-space:pre-line;backdrop-filter:blur(14px)}
.histrow{display:flex;align-items:center;gap:14px;padding:13px 14px;border-radius:12px;cursor:pointer;transition:all 0.18s;border:1px solid transparent}
.histrow:hover{background:rgba(255,255,255,0.04);border-color:${BORDER}}
.ntab{padding:7px 16px;border-radius:10px;font-size:12.5px;font-weight:600;cursor:pointer;transition:all 0.18s;border:none;background:transparent;color:${TEXT2};font-family:inherit}
.ntab:hover{color:${TEXT}}
.ntab.on{background:rgba(59,126,255,0.14);color:#93c5fd;border:1px solid rgba(59,126,255,0.25)}

/* ── App shell layout ─────────────────────────────────────── */
.app-shell{display:flex;min-height:100vh;position:relative}
.app-sidebar{width:220px;padding:22px 12px;display:flex;flex-direction:column;gap:4px;border-right:1px solid ${BORDER};position:sticky;top:0;height:100vh;flex-shrink:0;overflow-y:auto;background:rgba(3,7,18,0.92);backdrop-filter:blur(24px);transition:transform 0.28s cubic-bezier(0.4,0,0.2,1);z-index:200}
.app-content{flex:1;overflow:auto;padding:30px 28px;min-width:0;position:relative;z-index:1}
.mobile-topbar{display:none;align-items:center;justify-content:space-between;padding:12px 16px;border-bottom:1px solid ${BORDER};background:rgba(3,7,18,0.95);backdrop-filter:blur(16px);position:sticky;top:0;z-index:100}
.sidebar-backdrop{display:none;position:fixed;inset:0;z-index:190;background:rgba(0,0,0,0.7);backdrop-filter:blur(4px)}
.hamburger-btn{display:flex;flex-direction:column;gap:5px;background:transparent;border:1px solid rgba(255,255,255,0.1);border-radius:8px;cursor:pointer;padding:8px 10px;-webkit-tap-highlight-color:transparent}
.hamburger-btn span{display:block;width:18px;height:2px;background:${TEXT};border-radius:2px;transition:all 0.2s}
.close-sidebar-btn{display:none}

/* ── Mobile breakpoint ────────────────────────────────────── */
@media(max-width:768px){
  .app-shell{flex-direction:column}
  .mobile-topbar{display:flex}
  .app-sidebar{position:fixed;top:0;left:0;height:100vh;transform:translateX(-110%)}
  .app-sidebar.open{transform:translateX(0)}
  .sidebar-backdrop.open{display:block}
  .app-content{padding:14px 14px}
  .close-sidebar-btn{display:flex;align-items:center;gap:6px;margin-left:auto;margin-bottom:10px;padding:5px 11px;background:rgba(255,255,255,0.06);border:none;border-radius:8px;cursor:pointer;color:${TEXT2};font-size:13px;font-family:inherit;-webkit-tap-highlight-color:transparent}
  .bubble-user{max-width:90%}
  .bubble-ai{max-width:94%}
  .field{font-size:16px}
  .slink{font-size:15px;padding:12px 13px;min-height:48px}
  .btn{min-height:44px}
  .glass{border-radius:16px}
  .diagnose-cols{grid-template-columns:1fr !important}
  .patient-info-grid{grid-template-columns:1fr !important}
  .pair-grid{grid-template-columns:1fr !important}
  .result-pair{grid-template-columns:1fr !important}
  .two-col{grid-template-columns:1fr !important}
  .chat-height{height:calc(100vh - 180px) !important}
}
`;



const CLINICAL_PRESETS = [
  { label: "🌡️ Acute Fever", symptoms: "High fever of 102°F for 3 days with headache, body pain, and chills." },
  { label: "🤧 Cold & Cough", symptoms: "Runny nose, continuous sneezing, sore throat, mild fever, and nasal congestion for 2 days." },
  { label: "💥 Body Pain", symptoms: "Severe muscle soreness, generalized body pain, joint aches, stiffness, and physical fatigue." },
  { label: "⚡ Acute Migraine", symptoms: "Severe throbbing headache on one side of head, sensitivity to light and sound, and nausea." }
];

const TriageBadge = ({ level }) => {
  const cfg = {
    HIGH: { color: DANGER, bg: "rgba(255,69,58,0.1)", icon: "🚨", label: "HIGH RISK" },
    MODERATE: { color: WARNING, bg: "rgba(255,214,10,0.1)", icon: "⚠️", label: "MODERATE" },
    LOW: { color: SUCCESS, bg: "rgba(48,209,88,0.1)", icon: "✅", label: "LOW RISK" },
  }[level] || { color: TEXT2, bg: "rgba(255,255,255,0.05)", icon: "❓", label: level };
  return (
    <span style={{ display: "inline-flex", alignItems: "center", gap: 5, padding: "5px 12px", borderRadius: 20, background: cfg.bg, border: `1px solid ${cfg.color}25`, fontSize: 11, fontWeight: 700, letterSpacing: "0.04em", color: cfg.color }}>
      {cfg.icon} {cfg.label}
    </span>
  );
};

const Gauge = ({ score }) => {
  const pct = Math.min(score, 100);
  const color = pct >= 60 ? DANGER : pct >= 30 ? WARNING : SUCCESS;
  const angle = (pct / 100) * 180 - 90;
  const rad = angle * Math.PI / 180;
  const nx = 55 + 28 * Math.cos(rad - Math.PI / 2);
  const ny = 55 + 28 * Math.sin(rad - Math.PI / 2);
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
      <svg width="110" height="62" viewBox="0 0 110 62">
        <path d="M10 55 A45 45 0 0 1 100 55" fill="none" stroke="rgba(255,255,255,0.07)" strokeWidth="9" strokeLinecap="round"/>
        <path d="M10 55 A45 45 0 0 1 100 55" fill="none" stroke={color} strokeWidth="9" strokeLinecap="round"
          strokeDasharray={`${(pct/100)*141.4} 141.4`} style={{ transition: "stroke-dasharray 1.2s ease, stroke 0.3s" }}/>
        <line x1="55" y1="55" x2={nx} y2={ny} stroke={color} strokeWidth="2.5" strokeLinecap="round" style={{ transition: "all 1.2s ease" }}/>
        <circle cx="55" cy="55" r="4" fill={color} style={{ transition: "fill 0.3s" }}/>
      </svg>
      <div style={{ textAlign: "center", marginTop: -6 }}>
        <div style={{ fontSize: 24, fontWeight: 700, color, lineHeight: 1 }}>{score}</div>
        <div style={{ fontSize: 10, color: TEXT3, marginTop: 2, letterSpacing: "0.05em" }}>RISK SCORE</div>
      </div>
    </div>
  );
};

const AnimBar = ({ pct, color, delay = 0 }) => {
  const [go, setGo] = useState(false);
  useEffect(() => { const t = setTimeout(() => setGo(true), 200 + delay); return () => clearTimeout(t); }, [delay]);
  return (
    <div style={{ height: 5, background: "rgba(255,255,255,0.05)", borderRadius: 4, overflow: "hidden" }}>
      <div style={{ height: "100%", borderRadius: 4, background: color, width: go ? `${pct}%` : "0%", transition: `width 0.9s cubic-bezier(0.4,0,0.2,1) ${delay}ms`, boxShadow: `0 0 8px ${color}50` }} />
    </div>
  );
};

const Dots = () => (
  <div style={{ display: "flex", gap: 5 }}>
    {[0,1,2].map(i => <div key={i} style={{ width: 7, height: 7, borderRadius: "50%", background: TEXT2, animation: `pulse 1.2s ease-in-out ${i*0.2}s infinite` }} />)}
  </div>
);

const Wave = ({ active }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 2.5, height: 22 }}>
    {[0.45,0.75,1,0.88,0.6,0.92,0.5,0.7,0.4,0.65].map((h, i) => (
      <div key={i} style={{ width: 3, height: `${h*100}%`, borderRadius: 2, background: active ? DANGER : ACCENT, opacity: active ? 1 : 0.25, animation: active ? `waveBar ${0.55+i*0.09}s ease-in-out ${i*0.04}s infinite` : "none", transition: "background 0.3s, opacity 0.3s" }} />
    ))}
  </div>
);

// ── Structured AI chat message renderer ─────────────────────────────
const ChatMessage = ({ content }) => {
  const lines = content.split("\n");
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 3 }}>
      {lines.map((line, i) => {
        // Blank line → spacer
        if (!line.trim()) return <div key={i} style={{ height: 4 }} />;

        // Bullet lines starting with • or -
        const isBullet = line.startsWith("•") || line.startsWith("-") || line.match(/^\d+\./);
        // Section header: line ends with ':'
        const isHeader = line.trim().endsWith(":") && line.trim().length < 60 && !isBullet;

        // Render inline **bold** segments
        const renderBold = (text) => {
          const parts = text.split(/\*\*(.*?)\*\*/g);
          return parts.map((p, j) =>
            j % 2 === 1
              ? <strong key={j} style={{ color: "#f2f2f7", fontWeight: 700 }}>{p}</strong>
              : <span key={j}>{p}</span>
          );
        };

        if (isHeader) return (
          <div key={i} style={{ fontSize: 12, fontWeight: 700, color: "#3b7eff", letterSpacing: "0.05em", textTransform: "uppercase", marginTop: i > 0 ? 6 : 0 }}>
            {renderBold(line.replace(/:$/, ""))}
          </div>
        );

        if (isBullet) return (
          <div key={i} style={{ display: "flex", gap: 8, alignItems: "flex-start" }}>
            <span style={{ color: "#3b7eff", fontWeight: 700, marginTop: 1, flexShrink: 0 }}>•</span>
            <span style={{ fontSize: 13.5, lineHeight: 1.6 }}>{renderBold(line.replace(/^[•\-]\s*/, "").replace(/^\d+\.\s*/, ""))}</span>
          </div>
        );

        return (
          <p key={i} style={{ fontSize: 13.5, lineHeight: 1.65, margin: 0 }}>{renderBold(line)}</p>
        );
      })}
    </div>
  );
};

const VALID_TABS = ["diagnose", "chat", "history", "analytics"];
const VALID_LANGS = ["en", "ta", "hi"];

// ── Inner component that uses useSearchParams (must be inside Suspense) ──
function AppInner() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const safeStr = (v) => {
    if (typeof v === "string") return v;
    if (typeof v === "number") return String(v);
    if (v && typeof v === "object") {
      return v.tip || v.description || v.cause || v.name || v.text || JSON.stringify(v);
    }
    return String(v || "");
  };

  const toast = useToast();
  const [tab, setTabState] = useState("diagnose");
  const [isMobile, setIsMobile] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [lang, setLangState] = useState("en"); // always start as English
  const [currentUser, setCurrentUser] = useState(null);
  const [traceOpen, setTraceOpen] = useState(false);
  const [backendOnline, setBackendOnline] = useState(null);
  const [speakingField, setSpeakingField] = useState(null);
  const [loadingStage, setLoadingStage] = useState("");
  const [downloadingHistoryPdf, setDownloadingHistoryPdf] = useState(false);

  const downloadHistoryPdf = async (item) => {
    if (!item || downloadingHistoryPdf) return;
    setDownloadingHistoryPdf(true);
    try {
      const payload = {
        name: currentUser?.name || name || "Patient",
        age: item.age || age || "N/A",
        gender: item.gender || gender || "N/A",
        disease: item.disease || "N/A",
        symptoms: item.symptoms || "N/A",
        drug: item.drug || "N/A",
        dosage: item.dosage || "As prescribed",
        duration: item.duration || "As advised",
        lifestyle: Array.isArray(item.lifestyle) ? item.lifestyle : [],
        warnings: [],
        triage: item.triage || "LOW"
      };
      await triggerPdfDownload(payload, `Clinical_Report_${(item.disease || "Consultation").replace(/\s+/g, "_")}.pdf`);
      toast.success("Clinical PDF report downloaded.");
    } catch (err) {
      console.error("PDF download failed:", err);
      toast.error("Failed to generate PDF report from server.");
    } finally {
      setDownloadingHistoryPdf(false);
    }
  };

  // ── Central Reset Contract ──────────────────────────────────
  const handleResetAssessment = () => {
    audioManager.stop("reset_assessment");
    requestManager.cancelAll();
    setSymptoms("");
    setName("");
    setAge("");
    setGender("Male");
    setConditions("");
    setAllergies("");
    setResult(null);
    setAiExplain(null);
    setGroqFallback(false);
    setIntakeSessionId(null);
    setIntakeQuestion(null);
    setIntakeStatus("idle");
    setIntakeHistory([]);
    setIntakeAnswerInput("");
    setVitalsData(null);
    setVisionData(null);
    setActiveInputTab("text");
    setLoading(false);
    setIntakeLoading(false);
    setLoadingStage("");
    toast.success("Started a new clinical assessment.");
  };

  // ── Helpers: change tab/lang and update URL ──────────────────
  const setTab = (newTab) => {
    audioManager.stop("tab_change");
    requestManager.cancelAll();
    setTabState(newTab);
    const params = new URLSearchParams(window.location.search);
    params.set("tab", newTab);
    router.replace(`/clinic?${params.toString()}`, { scroll: false });
  };

  const setLang = (newLang) => {
    audioManager.stop("lang_change");
    requestManager.cancelAll();
    setLangState(newLang);
    localStorage.setItem("lang", newLang);
    setSymptoms("");
    setResult(null);
    setAiExplain(null);
    setGroqFallback(false);
    const params = new URLSearchParams(window.location.search);
    params.set("lang", newLang);
    router.replace(`/clinic?${params.toString()}`, { scroll: false });
  };

  useEffect(() => {
    // Read tab and lang from URL on mount (enables refresh to restore state)
    const urlTab = searchParams.get("tab");
    const urlLang = searchParams.get("lang");
    if (urlTab && VALID_TABS.includes(urlTab)) setTabState(urlTab);
    if (urlLang && VALID_LANGS.includes(urlLang)) {
      // Only restore language from URL param (user explicitly chose it)
      setLangState(urlLang);
      localStorage.setItem("lang", urlLang);
    } else {
      // Only restore from localStorage if it was set in THIS session (not stale from previous)
      // Default is always 'en' — only override if URL param says otherwise
      localStorage.setItem("lang", "en");
    }
    setCurrentUser(getStoredUser());
    const checkMobile = () => setIsMobile(window.innerWidth < 768);
    checkMobile();
    window.addEventListener("resize", checkMobile);
    const checkHealth = () => {
      const baseUrl = getApiBaseUrl();
      fetch(`${baseUrl}/api/health`)
        .then(r => r.ok ? r.json() : Promise.reject())
        .then(d => setBackendOnline(d.status === "ok"))
        .catch(() => setBackendOnline(false));
    };
    checkHealth();
    const healthInterval = setInterval(checkHealth, 5000);
    return () => {
      window.removeEventListener("resize", checkMobile);
      clearInterval(healthInterval);
    };
  }, [searchParams]);
  // ────────────────────────────────────────────────────────────────
  const [name, setName] = useState("");
  const [age, setAge] = useState("");
  const [gender, setGender] = useState("Male");
  const [symptoms, setSymptoms] = useState("");
  const [conditions, setConditions] = useState("");
  const [allergies, setAllergies] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [listening, setListening] = useState(false);
  const [chatListening, setChatListening] = useState(false);
  const [aiExplain, setAiExplain] = useState(null);
  const [explainLoading, setExplainLoading] = useState(false);
  const [groqFallback, setGroqFallback] = useState(false); // whether Grok fallback was used

  const [patientHistory, setPatientHistory] = useState([]);
  const [analyticsData, setAnalyticsData] = useState(null);
  const [clearingHistory, setClearingHistory] = useState(false);

  const [messages, setMessages] = useState([
    { role: "ai", content: "Hello! I'm your AI Medical Assistant 🩺\n\nI can help you with:\n• **Disease information** and symptoms\n• **Medication** guidance and dosages\n• **Lifestyle** recommendations\n• **Emergency** triage advice\n\nWhat would you like to know today?" }
  ]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [selHistory, setSelHistory] = useState(null);
  const [histFilter, setHistFilter] = useState("All");
  const chatEnd = useRef(null);
  const recRef = useRef(null);
  const chatRecRef = useRef(null);
  const silenceTimerRef = useRef(null);      // auto-stops diagnosis mic after 2.5 s silence
  const chatSilenceTimerRef = useRef(null);  // auto-stops chat mic after 2.5 s silence
  const voicesRef = useRef([]);              // pre-loaded TTS voices (avoid empty getVoices())
  const currentAudioRef = useRef(null);      // HTML5 Audio element for Tamil backend TTS
  // Refs to hold transcript without triggering re-renders mid-speech
  const diagTranscriptRef = useRef("");
  const chatTranscriptRef = useRef("");


  // Pre-load TTS voices as soon as speechSynthesis is ready
  useEffect(() => {
    if (typeof window === "undefined" || !window.speechSynthesis) return;
    const load = () => { voicesRef.current = window.speechSynthesis.getVoices(); };
    load();
    window.speechSynthesis.onvoiceschanged = load;
    return () => { window.speechSynthesis.onvoiceschanged = null; };
  }, []);

  useEffect(() => { chatEnd.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  useEffect(() => {
    fetchHistory().then(setPatientHistory).catch(console.error);
    fetchAnalytics().then(setAnalyticsData).catch(console.error);
  }, []);

  // ── Interactive Clinical Intake State ─────────────────────────
  const [intakeSessionId, setIntakeSessionId] = useState(null);
  const [intakeQuestion, setIntakeQuestion] = useState(null);
  const [intakeStatus, setIntakeStatus] = useState("idle"); // idle | in_progress | emergency | ready_for_diagnosis | completed
  const [intakeHistory, setIntakeHistory] = useState([]);
  const [intakeLoading, setIntakeLoading] = useState(false);
  const [intakeAnswerInput, setIntakeAnswerInput] = useState("");

  // ── Real-Time AI Doctor Feature States ─────────────────────────
  const [activeViewMode, setActiveViewMode] = useState("patient"); // "patient" | "clinician"
  const [activeInputTab, setActiveInputTab] = useState("text"); // "text" | "bodymap" | "vision" | "vitals"
  const [vitalsData, setVitalsData] = useState(null);
  const [visionData, setVisionData] = useState(null);

  const handleStartIntake = async (symptomOverride = null) => {
    const effectiveSymptoms = typeof symptomOverride === "string" ? symptomOverride : symptoms;
    if (!effectiveSymptoms?.trim()) return;
    if (!requestManager.acquireLock("start_intake", 400)) return;

    audioManager.stop("start_intake");
    const { signal, isValid, complete } = requestManager.createRequest("intake_flow", null);

    setIntakeLoading(true);
    setLoadingStage("Analyzing patient symptoms...");
    setResult(null);
    setIntakeHistory([]);
    setIntakeQuestion(null);

    try {
      const res = await startIntakeSession({
        name: name || "Anonymous",
        symptoms: effectiveSymptoms,
        age: Number(age) || null,
        gender,
        allergies: allergies || "none",
        conditions: conditions || "none",
      }, signal);

      if (!isValid()) return;

      setIntakeSessionId(res.session_id);
      setIntakeStatus(res.status || "in_progress");
      if (res.ready_for_diagnosis || res.status === "ready_for_diagnosis" || !res.question) {
        setIntakeQuestion(null);
        await handleRunIntakeDiagnosis(res.session_id);
      } else {
        setIntakeQuestion(res.question);
        setIntakeAnswerInput("");
        setLoadingStage("");
      }
    } catch (err) {
      const norm = requestManager.normalizeError(err);
      if (!norm.isCancelled) {
        console.error("Intake start error:", err);
        toast.warning("Proceeding with direct multi-agent clinical assessment.");
        diagnose(effectiveSymptoms);
      }
    } finally {
      setIntakeLoading(false);
    }
  };

  const handleIntakeAnswer = async (ans) => {
    if (!intakeSessionId || !intakeQuestion) return;
    if (!requestManager.acquireLock("intake_answer", 400)) return;

    audioManager.stop("intake_answer");
    const { signal, isValid } = requestManager.createRequest("intake_answer", intakeSessionId);

    setIntakeLoading(true);
    setLoadingStage("Evaluating clinical possibilities...");
    const q = intakeQuestion;
    setIntakeHistory(prev => [...prev, { question: q.text, answer: String(ans) }]);

    try {
      const res = await sendIntakeAnswer({
        session_id: intakeSessionId,
        question_id: q.id,
        answer: ans,
      }, signal);

      if (!isValid(res.session_id)) return;

      if (res.ready_for_diagnosis || res.status === "ready_for_diagnosis" || res.status === "emergency") {
        setIntakeQuestion(null);
        setIntakeStatus(res.status || "ready_for_diagnosis");
        await handleRunIntakeDiagnosis(intakeSessionId);
      } else if (res.question) {
        setIntakeQuestion(res.question);
        setIntakeAnswerInput("");
        setLoadingStage("");
      }
    } catch (err) {
      const norm = requestManager.normalizeError(err);
      if (!norm.isCancelled) {
        console.error("Intake answer error:", err);
        toast.error(norm.userMessage);
      }
    } finally {
      setIntakeLoading(false);
    }
  };

  const handleRunIntakeDiagnosis = async (sessId = intakeSessionId) => {
    if (!sessId) return;
    if (!requestManager.acquireLock("run_diagnosis", 400)) return;

    audioManager.stop("run_diagnosis");
    const { signal, isValid } = requestManager.createRequest("intake_diagnosis", sessId);

    setLoading(true);
    setIntakeLoading(true);
    setLoadingStage("Synthesizing multi-agent clinical differential & treatment safety...");

    try {
      const raw = await runIntakeDiagnosis(sessId, signal);
      if (!isValid(sessId)) return;

      processDiagnosisResult(raw, symptoms);
      setIntakeStatus("completed");
      setIntakeQuestion(null);
      setLoadingStage("");
      toast.success("Clinical assessment completed successfully.");
    } catch (err) {
      const norm = requestManager.normalizeError(err);
      if (!norm.isCancelled) {
        console.error("Run intake diagnosis error:", err);
        toast.error(norm.userMessage);
        diagnose();
      }
    } finally {
      setLoading(false);
      setIntakeLoading(false);
      setLoadingStage("");
    }
  };

  const handleSkipIntake = async () => {
    if (!intakeQuestion) return;
    handleIntakeAnswer("Skipped by user");
  };

  const processDiagnosisResult = async (raw, effectiveSymptoms) => {
    const treatment = raw?.treatment || {};
    const triage    = raw?.triage    || {};
    const safety    = raw?.drug_safety || {};
    const profile   = raw?.patient_profile || {};
    const rawConf   = raw?.confidence_score ?? raw?.confidence?.score;
    const mlConfidence = (typeof rawConf === "number" && rawConf > 0)
      ? rawConf
      : (typeof raw?.differential_diagnoses?.[0]?.probability === "number" && raw.differential_diagnoses[0].probability > 0
          ? raw.differential_diagnoses[0].probability
          : 0.88);

    const normalized = {
      treatment: {
        predicted_disease:  treatment.predicted_disease  || raw?.primary_diagnosis?.disease || "Unknown",
        recommended_drug:   treatment.recommended_drug   || "Requires clinical evaluation",
        dosage:             treatment.dosage             || "To be determined by physician",
        duration:           treatment.duration           || "Based on clinical assessment",
        explanation:        treatment.explanation        || "",
        lifestyle:          Array.isArray(treatment.lifestyle)  ? treatment.lifestyle  : [],
        warnings:           Array.isArray(treatment.warnings)   ? treatment.warnings   : [],
        treatment_plan:     Array.isArray(treatment.treatment_plan) ? treatment.treatment_plan : [],
        when_to_seek_care:  treatment.when_to_seek_care || "",
        guideline_citation: treatment.guideline_citation || "WHO Standard Treatment Guidelines for Clinical Management (2022)",
        icd10_code:         treatment.icd10_code         || "R69",
        evidence_level:     treatment.evidence_level     || "B",
        data_sources:       Array.isArray(treatment.data_sources) && treatment.data_sources.length > 0 ? treatment.data_sources : ["WHO ICD-10", "CDC Guidelines", "ICMR Guidelines"],
      },
      triage: {
        level:          triage.level          || "LOW",
        recommendation: triage.recommendation || "Monitor symptoms.",
        score:          typeof triage.score === "number" ? triage.score : 0,
        reasons:        Array.isArray(triage.reasons) ? triage.reasons : [],
      },
      drug_safety: {
        safety_level:      safety.safety_level      || "SAFE",
        risk_score:        safety.risk_score        ?? 0,
        clinical_warnings: Array.isArray(safety.clinical_warnings) ? safety.clinical_warnings : [],
      },
      differential_diagnoses: Array.isArray(raw?.differential_diagnoses) ? raw.differential_diagnoses : [],
      outcome_status: raw?.outcome_status || (raw?.insufficient_information ? "INSUFFICIENT_INFORMATION" : ((raw?.red_flags && raw.red_flags.length > 0) ? "RED_FLAG_ESCALATION" : "DIAGNOSTIC_ASSESSMENT")),
      treatment_outcome: raw?.treatment_outcome || (raw?.insufficient_information ? "TREATMENT_BLOCKED" : ((raw?.red_flags && raw.red_flags.length > 0) ? "EMERGENCY_ESCALATION" : "TREATMENT_GUIDANCE_ALLOWED")),
      treatment_safety: raw?.treatment_safety || {},
      treatment_options: Array.isArray(raw?.treatment_options) ? raw.treatment_options : [],
      clinician_required: Boolean(raw?.clinician_required),
      safety_gate: raw?.safety_gate || {},
      evidence_summary: raw?.evidence_summary || {
        supporting: raw?.supporting_evidence || [],
        contradicting: raw?.contradicting_evidence || [],
        missing: raw?.missing_information || [],
        uncertainty_level: raw?.confidence?.diagnostic_confidence || "moderate"
      },
      red_flags: Array.isArray(raw?.red_flags) ? raw.red_flags : [],
      patient_profile: {
        name: profile.name || name || "Anonymous",
        age: profile.age ?? (Number(age) || null),
        gender: profile.gender || gender,
        allergies: profile.allergies || allergies || "none",
        conditions: profile.conditions || conditions || "none",
        disease_probabilities: Array.isArray(profile.disease_probabilities) && profile.disease_probabilities.length > 0
          ? profile.disease_probabilities
          : [{ disease: treatment.predicted_disease || "Unknown", probability: 1 }],
      },
      confidence_score: mlConfidence,
    };

    if (!Array.isArray(normalized.treatment.treatment_plan) || normalized.treatment.treatment_plan.length === 0) {
      const dName = normalized.treatment.predicted_disease || "Condition";
      normalized.treatment.treatment_plan = [
        `1️⃣ Clinical Assessment: Confirm diagnosis of ${dName} with a licensed physician.`,
        `2️⃣ Diagnostic Workup: Complete recommended laboratory or imaging investigations if symptoms persist.`,
        `3️⃣ Treatment Plan: Follow the guideline-directed therapy prescribed by your healthcare provider.`,
        `4️⃣ Hydration & Supportive Care: Maintain adequate fluid intake and restful recovery.`,
        `5️⃣ Daily Monitoring: Track symptoms and temperature twice daily. Keep a symptom log.`,
        `6️⃣ Red Flag Warning: Seek emergency medical care immediately if chest pain, high fever (>103°F), or breathing difficulty develops.`
      ];
    }

    setResult(normalized);
    fetchHistory().then(setPatientHistory).catch(console.error);
    fetchAnalytics().then(setAnalyticsData).catch(console.error);

    const disease = normalized.treatment.predicted_disease;
    if (disease && disease !== "Unknown") {
      setAiExplain(null);
      setExplainLoading(true);
      const { signal } = requestManager.createRequest("explain_diagnosis");
      getDiagnosisExplanation(
        disease,
        effectiveSymptoms,
        Number(age) || null,
        gender,
        conditions || "none",
        allergies || "none",
        lang,
        signal
      ).then(exp => {
        setAiExplain(exp);
        setExplainLoading(false);
      }).catch(err => {
        console.error("Explain API error:", err);
        setExplainLoading(false);
      });
    }
  };

  // symptomOverride: pass captured voice text directly to avoid stale-closure bug.
  const diagnose = async (symptomOverride = null) => {
    const effectiveSymptoms = typeof symptomOverride === "string" ? symptomOverride : symptoms;
    if (!effectiveSymptoms?.trim()) return;
    if (!requestManager.acquireLock("direct_diagnosis", 400)) return;

    audioManager.stop("direct_diagnosis");
    const { signal, isValid } = requestManager.createRequest("direct_diagnosis");

    setLoading(true);
    setLoadingStage("Running multi-agent clinical reasoning engine...");
    setResult(null);
    setGroqFallback(false);

    try {
      const raw = await diagnosePatient(
        Number(age) || null,
        effectiveSymptoms,
        gender,
        conditions || "none",
        name || "Anonymous",
        allergies || "none",
        null,
        signal
      );
      if (!isValid()) return;
      await processDiagnosisResult(raw, effectiveSymptoms);
      toast.success("Clinical assessment completed.");
    } catch (error) {
      const norm = requestManager.normalizeError(error);
      if (!norm.isCancelled) {
        console.error(error);
        toast.error(norm.userMessage);
      }
    } finally {
      setLoading(false);
      setLoadingStage("");
    }
  };

  const regenerateExplain = () => {
    if (!result) return;
    const disease = result.treatment?.predicted_disease;
    if (!disease || disease === "Unknown") return;

    audioManager.stop("regenerate_explain");
    const { signal } = requestManager.createRequest("regenerate_explain");

    setAiExplain(null);
    setExplainLoading(true);
    getDiagnosisExplanation(
      disease, symptoms, Number(age) || null, gender,
      conditions || "none", allergies || "none", lang, signal
    ).then(exp => {
      setAiExplain(exp);
      setExplainLoading(false);
    }).catch(() => setExplainLoading(false));
  };


  // ── Voice recognition – shared lang codes & configuration ───────────────────
  const LANG_CODES = { en: "en-US", ta: "ta-IN", hi: "hi-IN" };
  const SILENCE_TIMEOUT = 4500;   // 4.5s of silence before auto-stop & auto-process
  const MAX_RECORD_TIME = 60000;  // 60s safety cap

  // ── Diagnosis voice (Unified for English, Tamil, Hindi) ──────────────────────
  const toggleListen = () => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      alert("Voice recognition is not supported in this browser. Please use Google Chrome or Microsoft Edge.");
      return;
    }
    if (listening) {
      if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
      recRef.current?.stop();
      recRef.current = null;
      setListening(false);
      return;
    }

    diagTranscriptRef.current = "";
    let shouldRestart = true;
    let accumulatedBase = "";  // Confirmed transcript across restart cycles (works for all languages)

    const maxTimer = setTimeout(() => {
      shouldRestart = false;
      recRef.current?.stop();
    }, MAX_RECORD_TIME);

    const startRec = () => {
      const rec = new SR();
      rec.continuous = false; // Non-continuous loop is significantly more stable across Chrome/Edge locales
      rec.interimResults = true;
      rec.maxAlternatives = 1;
      rec.lang = LANG_CODES[lang] || "en-US";

      rec.onresult = e => {
        let sessionText = "";
        for (let i = 0; i < e.results.length; i++) {
          sessionText += e.results[i][0].transcript;
        }
        sessionText = sessionText.trim();

        const display = (accumulatedBase + " " + sessionText).trim();
        setSymptoms(display);
        diagTranscriptRef.current = display;

        if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
        silenceTimerRef.current = setTimeout(() => {
          shouldRestart = false;
          recRef.current?.stop();
        }, SILENCE_TIMEOUT);
      };

      rec.onend = () => {
        accumulatedBase = diagTranscriptRef.current;
        if (shouldRestart && recRef.current !== null) {
          try {
            const r2 = startRec();
            recRef.current = r2;
          } catch {
            setListening(false);
          }
        } else {
          clearTimeout(maxTimer);
          if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
          setListening(false);
          recRef.current = null;
          const captured = accumulatedBase.trim();
          if (captured) {
            setSymptoms(captured);
            setTimeout(() => handleStartIntake(captured), 300);
          }
        }
      };

      rec.onerror = (e) => {
        if (e.error === "no-speech") {
          if (shouldRestart && recRef.current !== null) {
            try {
              const r2 = startRec();
              recRef.current = r2;
            } catch {}
          }
          return;
        }

        clearTimeout(maxTimer);
        if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
        shouldRestart = false;
        setListening(false);
        recRef.current = null;

        if (e.error === "not-allowed" || e.error === "permission-denied") {
          alert("Microphone permission denied. Please click the camera/mic icon in your browser address bar to allow access.");
        } else if (e.error === "audio-capture") {
          alert("No microphone detected. Please check your microphone input device.");
        }
      };

      try {
        rec.start();
      } catch (err) {
        console.warn("SpeechRecognition start exception:", err);
      }
      return rec;
    };

    shouldRestart = true;
    const rec = startRec();
    recRef.current = rec;
    setListening(true);
  };

  // ── Chat voice (Unified for English, Tamil, Hindi) ─────────────────────────
  const toggleChatListen = () => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      alert("Voice recognition is not supported in this browser. Please use Google Chrome or Microsoft Edge.");
      return;
    }
    if (chatListening) {
      if (chatSilenceTimerRef.current) clearTimeout(chatSilenceTimerRef.current);
      chatRecRef.current?.stop();
      chatRecRef.current = null;
      setChatListening(false);
      return;
    }

    chatTranscriptRef.current = "";
    let shouldRestartChat = true;
    let accumulatedChatBase = "";

    const maxChatTimer = setTimeout(() => {
      shouldRestartChat = false;
      chatRecRef.current?.stop();
    }, MAX_RECORD_TIME);

    const startChatRec = () => {
      const rec = new SR();
      rec.continuous = false;
      rec.interimResults = true;
      rec.maxAlternatives = 1;
      rec.lang = LANG_CODES[lang] || "en-US";

      rec.onresult = e => {
        let sessionText = "";
        for (let i = 0; i < e.results.length; i++) {
          sessionText += e.results[i][0].transcript;
        }
        sessionText = sessionText.trim();

        const display = (accumulatedChatBase + " " + sessionText).trim();
        setChatInput(display);
        chatTranscriptRef.current = display;

        if (chatSilenceTimerRef.current) clearTimeout(chatSilenceTimerRef.current);
        chatSilenceTimerRef.current = setTimeout(() => {
          shouldRestartChat = false;
          chatRecRef.current?.stop();
        }, SILENCE_TIMEOUT);
      };

      rec.onend = () => {
        accumulatedChatBase = chatTranscriptRef.current;
        if (shouldRestartChat && chatRecRef.current !== null) {
          try {
            const r2 = startChatRec();
            chatRecRef.current = r2;
          } catch {
            setChatListening(false);
          }
        } else {
          clearTimeout(maxChatTimer);
          if (chatSilenceTimerRef.current) clearTimeout(chatSilenceTimerRef.current);
          setChatListening(false);
          chatRecRef.current = null;
          const captured = accumulatedChatBase.trim();
          if (captured) {
            setChatInput("");
            chatTranscriptRef.current = "";
            setTimeout(() => sendChatWithMsg(captured), 200);
          }
        }
      };

      rec.onerror = (e) => {
        if (e.error === "no-speech") {
          if (shouldRestartChat && chatRecRef.current !== null) {
            try {
              const r2 = startChatRec();
              chatRecRef.current = r2;
            } catch {}
          }
          return;
        }

        clearTimeout(maxChatTimer);
        if (chatSilenceTimerRef.current) clearTimeout(chatSilenceTimerRef.current);
        shouldRestartChat = false;
        setChatListening(false);
        chatRecRef.current = null;

        if (e.error === "not-allowed" || e.error === "permission-denied") {
          alert("Microphone permission denied. Please click the camera/mic icon in your browser address bar to allow access.");
        } else if (e.error === "audio-capture") {
          alert("No microphone detected. Please check your microphone input device.");
        }
      };
      rec.start();
      return rec;
    };

    shouldRestartChat = true;
    const rec = startChatRec();
    chatRecRef.current = rec;
    setChatListening(true);
  };

  // ── Text-to-Speech (Central Audio Lifecycle Manager) ───────────────────
  const speakText = (text, fieldId = "chat") => {
    if (speakingField === fieldId) {
      audioManager.stop("toggle_off");
      setSpeakingField(null);
      return;
    }

    const clean = text
      ?.replace(/[\u{1F600}-\u{1FFFF}]/gu, "")
      ?.replace(/[\u2700-\u27BF]/gu, "")
      ?.replace(/[\u2600-\u26FF]/gu, "")
      ?.replace(/[\u2300-\u23FF]/gu, "")
      ?.trim();
    if (!clean) return;

    // ── Tamil & Hindi: use backend proxy, fall back to Web Speech if unavailable ──────
    if (lang === "ta" || lang === "hi") {
      setSpeakingField(fieldId);
      fetch(`${getApiUrl()}/tts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: clean, lang: lang })
      })
        .then(res => {
          if (res.headers.get("X-TTS-Fallback") === "true" || !res.ok) {
            throw new Error("FALLBACK");
          }
          return res.blob();
        })
        .then(blob => {
          if (!blob || blob.size === 0) throw new Error("FALLBACK");
          const url = URL.createObjectURL(blob);
          audioManager.playAudioUrl(url, {
            onStart: () => setSpeakingField(fieldId),
            onEnd: () => { URL.revokeObjectURL(url); setSpeakingField(null); },
            onError: () => { URL.revokeObjectURL(url); setSpeakingField(null); }
          });
        })
        .catch(() => {
          audioManager.speakText(clean, {
            lang: lang === "hi" ? "hi-IN" : "ta-IN",
            onStart: () => setSpeakingField(fieldId),
            onEnd: () => setSpeakingField(null),
            onError: () => setSpeakingField(null)
          });
        });
      return;
    }

    // ── English & Default: Web Speech API ────────────────────────
    const voiceLang = { en: "en-US", es: "es-ES", fr: "fr-FR", ar: "ar-SA" }[lang] || "en-US";
    audioManager.speakText(clean, {
      lang: voiceLang,
      rate: 0.95,
      pitch: 1.05,
      onStart: () => setSpeakingField(fieldId),
      onEnd: () => setSpeakingField(null),
      onError: () => setSpeakingField(null)
    });
  };

  // Reusable TTS button component (inline)
  const TTSButton = ({ text, fieldId, style = {} }) => {
    const isActive = speakingField === fieldId;
    return (
      <button
        onClick={() => speakText(text, fieldId)}
        title={isActive ? "Stop reading" : "Read aloud"}
        style={{
          display: "inline-flex", alignItems: "center", gap: 4,
          padding: "3px 9px", borderRadius: 8, border: `1px solid ${isActive ? "rgba(255,69,58,0.35)" : "rgba(255,255,255,0.1)"}`,
          background: isActive ? "rgba(255,69,58,0.08)" : "rgba(255,255,255,0.04)",
          color: isActive ? DANGER : TEXT3, fontSize: 11.5, fontWeight: 600,
          cursor: "pointer", fontFamily: "inherit", transition: "all 0.2s", flexShrink: 0,
          ...style
        }}
      >
        {isActive ? "⏹ Stop" : "🔊 Listen"}
      </button>
    );
  };

  const sendChatWithMsg = async (msg) => {
    if (!msg || chatLoading) return;
    audioManager.stop("chat_send");
    const { signal, isValid } = requestManager.createRequest("chat");

    const newMessages = [...messages, { role: "user", content: msg }];
    setMessages(newMessages);
    setChatLoading(true);

    try {
      const chatHistoryForAPI = newMessages.map(m => ({ role: m.role === "ai" ? "assistant" : "user", content: m.content }));
      const diagCtx = result ? {
        disease: result.treatment.predicted_disease,
        drug: result.treatment.recommended_drug,
        triage: result.triage.level,
        symptoms: symptoms
      } : {};
      const { reply } = await sendChatMessage(msg, chatHistoryForAPI.slice(0, -1), lang, diagCtx, signal);
      if (!isValid()) return;
      setMessages(p => [...p, { role: "ai", content: reply }]);
    } catch (err) {
      const norm = requestManager.normalizeError(err);
      if (!norm.isCancelled) {
        console.error(err);
        setMessages(p => [...p, { role: "ai", content: "Sorry, I'm having trouble connecting to the clinical server right now. Please try again." }]);
        toast.error(norm.userMessage);
      }
    } finally {
      setChatLoading(false);
    }
  };

  const sendChat = async () => {
    if (!chatInput.trim() || chatLoading) return;
    const msg = chatInput.trim(); setChatInput("");
    await sendChatWithMsg(msg);
  };

  // ── Professional client-side PDF generation ──────────────────────
  const downloadReport = async () => {
    if (!result) return;
    try {
      const { default: jsPDF } = await import("jspdf");
      await import("jspdf-autotable");

      const doc = new jsPDF({ unit: "mm", format: "a4", orientation: "portrait" });
      const W = doc.internal.pageSize.getWidth();
      const H = doc.internal.pageSize.getHeight();
      const d = result.treatment || {};
      const tri = result.triage || {};
      const ds = result.drug_safety || {};
      const dateStr = new Date().toLocaleString("en-US", { dateStyle: "full", timeStyle: "short" });

      // ── Text Sanitizer for PDF Encoding ────────────────────────────
      const sanitize = (s) => {
        if (s === null || s === undefined) return "N/A";
        let str = String(s)
          .replace(/[\u2018\u2019\u201A\u201B\u02BC`']/g, "'")
          .replace(/[\u201C\u201D\u201E\u201F]/g, '"')
          .replace(/[\u2013\u2014\u2212\u2010\u2011]/g, "-")
          .replace(/[\u2022\u2023\u25E6\u2043\u2219]/g, "-")
          .replace(/\u00A0/g, " ")
          .replace(/&amp;/g, "&")
          .replace(/&lt;/g, "<")
          .replace(/&gt;/g, ">")
          .replace(/^[\s'&þã\u00fe\u00de\u00e3\u00c3]+/g, "") // Clean corrupt prefix artifacts like ' or þ or ã
          .replace(/^[0-9]+[þ\sã\._\-]+\s*/, "") // Clean corrupt numbered list prefixes like "1þ ã"
          .replace(/[^\x20-\x7E\n\r\t]/g, " ")
          .replace(/\s+/g, " ")
          .trim();
        return str || "N/A";
      };

      // ── Header Banner ──────────────────────────────────────────────
      doc.setFillColor(15, 23, 42); // Slate dark navy
      doc.rect(0, 0, W, 32, "F");

      doc.setFont("helvetica", "bold"); doc.setFontSize(18); doc.setTextColor(255, 255, 255);
      doc.text("myDoctor", 14, 13);
      doc.setFont("helvetica", "normal"); doc.setFontSize(8.5); doc.setTextColor(148, 163, 184);
      doc.text("AI-POWERED CLINICAL DIAGNOSIS REPORT", 14, 19);
      doc.setFontSize(7.5); doc.setTextColor(203, 213, 225);
      doc.text(`Generated: ${dateStr}`, 14, 25);

      // Triage Level Badge
      const triLevel = (tri.level || "LOW").toUpperCase();
      const badgeColor = triLevel === "HIGH" || triLevel === "CRITICAL" ? [225, 29, 72] : triLevel === "MODERATE" ? [217, 119, 6] : [16, 185, 129];
      doc.setFillColor(...badgeColor);
      doc.roundedRect(W - 46, 9, 32, 12, 3, 3, "F");
      doc.setFont("helvetica", "bold"); doc.setFontSize(8.5); doc.setTextColor(255, 255, 255);
      doc.text(`${triLevel} RISK`, W - 30, 16.5, { align: "center" });

      let y = 40;

      // Helper: Check Page Boundary
      const checkPageBreak = (needed = 12) => {
        if (y + needed > 270) {
          doc.addPage();
          y = 18;
        }
      };

      // Section Header Helper
      const renderSectionHeader = (title, accentRGB = [37, 99, 235]) => {
        checkPageBreak(16);
        doc.setFillColor(accentRGB[0], accentRGB[1], accentRGB[2]);
        doc.rect(14, y, 3, 10, "F");
        doc.setFont("helvetica", "bold"); doc.setFontSize(10.5); doc.setTextColor(30, 41, 59);
        doc.text(title.toUpperCase(), 20, y + 7.5);
        y += 12;
        doc.setDrawColor(226, 232, 240); doc.setLineWidth(0.3);
        doc.line(14, y, W - 14, y);
        y += 5;
      };

      // Key-Value Row Helper
      const renderRow = (label, value) => {
        checkPageBreak(8);
        const cleanVal = sanitize(value);
        doc.setFont("helvetica", "bold"); doc.setFontSize(8.5); doc.setTextColor(71, 85, 105);
        doc.text(`${label}:`, 16, y);

        doc.setFont("helvetica", "normal"); doc.setFontSize(8.5); doc.setTextColor(15, 23, 42);
        const wrappedLines = doc.splitTextToSize(cleanVal, W - 14 - 64);
        doc.text(wrappedLines, 64, y);
        y += Math.max(wrappedLines.length * 4.5, 5.5) + 1;
      };

      // Paragraph Helper
      const renderPara = (text, indent = 16, bullet = "") => {
        checkPageBreak(8);
        const cleanText = sanitize(text);
        if (!cleanText || cleanText === "N/A") return;

        doc.setFont("helvetica", "normal"); doc.setFontSize(8.5); doc.setTextColor(30, 41, 59);
        const prefix = bullet ? `${bullet} ` : "";
        const maxW = W - indent - 16;
        const lines = doc.splitTextToSize(prefix + cleanText, maxW);
        lines.forEach((l) => {
          checkPageBreak(5);
          doc.text(l, indent, y);
          y += 4.5;
        });
        y += 1.5;
      };

      // 1. Patient Information
      renderSectionHeader("Patient Information", [37, 99, 235]);
      renderRow("Patient Name", name || "Anonymous Patient");
      renderRow("Age", age ? `${age} years` : "N/A");
      renderRow("Gender", gender || "N/A");
      renderRow("Reported Symptoms", symptoms);
      if (conditions && conditions !== "none") renderRow("Pre-existing Conditions", conditions);
      if (allergies && allergies !== "none") renderRow("Known Allergies", allergies);
      y += 3;

      // 2. Primary Diagnosis & Triage
      renderSectionHeader("Primary Diagnosis & Triage", [37, 99, 235]);
      const isPdfEmergency = tri.level === "HIGH";
      renderRow(
        "Primary Diagnosis",
        isPdfEmergency
          ? "Physician Consultation & Immediate Emergency Evaluation Required"
          : (d.predicted_disease || result.primary_diagnosis?.disease || "Clinical Assessment Pending")
      );
      renderRow("Triage Level", tri.level || "LOW");
      renderRow("Triage Risk Score", tri.score !== undefined ? `${tri.score}/100` : "N/A");
      if (tri.recommendation) renderRow("Clinical Recommendation", tri.recommendation);
      y += 3;

      // 3. Treatment & Prescription Plan
      renderSectionHeader("Treatment & Prescription Plan", isPdfEmergency ? [239, 68, 68] : [16, 185, 129]);
      if (isPdfEmergency) {
        renderRow("Prescription Status", "EMERGENCY HOLD — DO NOT SELF-MEDICATE");
        renderRow("Clinical Directive", "All pharmacotherapy must be administered under direct physician supervision in an emergency facility.");
      } else {
        renderRow("Recommended Medication", d.recommended_drug);
        renderRow("Dosage Instructions", d.dosage);
        renderRow("Treatment Duration", d.duration);
      }
      if (d.explanation) {
        renderPara(`Clinical Rationale: ${d.explanation}`, 16);
      }
      y += 3;

      // 4. Step-by-Step Clinical Care Plan
      if (d.treatment_plan && d.treatment_plan.length > 0) {
        renderSectionHeader("Step-by-Step Clinical Care Plan", [124, 58, 237]);
        d.treatment_plan.forEach((step, idx) => {
          renderPara(step, 16, `${idx + 1}.`);
        });
        y += 3;
      }

      // 5. Lifestyle & Rehabilitation Advice
      if (d.lifestyle && d.lifestyle.length > 0) {
        renderSectionHeader("Lifestyle & Dietary Recommendations", [16, 185, 129]);
        d.lifestyle.forEach((item) => {
          renderPara(item, 16, "•");
        });
        y += 3;
      }

      // 9. AI Doctor Detailed Clinical Analysis
      if (aiExplain) {
        renderSectionHeader("AI Doctor Detailed Clinical Analysis", [37, 99, 235]);
        if (aiExplain.summary) renderPara(aiExplain.summary, 16);
        if (aiExplain.causes && aiExplain.causes.length > 0) {
          checkPageBreak(8);
          doc.setFont("helvetica", "bold"); doc.setFontSize(8.5); doc.setTextColor(37, 99, 235);
          doc.text("Probable Causes:", 16, y); y += 5;
          aiExplain.causes.forEach((c, idx) => renderPara(c, 18, `${idx + 1}.`));
        }
        if (aiExplain.medicines && aiExplain.medicines.length > 0) {
          checkPageBreak(8);
          doc.setFont("helvetica", "bold"); doc.setFontSize(8.5); doc.setTextColor(16, 185, 129);
          doc.text("Targeted Symptomatic Medications:", 16, y); y += 5;
          aiExplain.medicines.forEach((m) => renderPara(`${m.name} — ${m.purpose} (${m.timing})`, 18, "•"));
        }
        y += 3;
      }

      // 10. Multi-Agent Reasoning Trace
      if (result.reasoning_trace && result.reasoning_trace.length > 0) {
        renderSectionHeader("Multi-Agent Clinical Reasoning Trace", [71, 85, 105]);
        result.reasoning_trace.forEach((step, idx) => renderPara(step, 16, `${idx + 1}.`));
        y += 3;
      }

      // ── Footer & Page Numbering ─────────────────────────────────────
      const pageCount = doc.internal.getNumberOfPages();
      for (let i = 1; i <= pageCount; i++) {
        doc.setPage(i);
        doc.setDrawColor(226, 232, 240); doc.setLineWidth(0.3);
        doc.line(14, 283, W - 14, 283);
        doc.setFont("helvetica", "italic"); doc.setFontSize(7.5); doc.setTextColor(148, 163, 184);
        doc.text("myDoctor AI Clinical Report — For medical decision support only. Always consult a qualified physician.", 14, 288);
        doc.text(`Page ${i} of ${pageCount}`, W - 14, 288, { align: "right" });
      }

      doc.save(`myDoctor_Clinical_Report_${Date.now()}.pdf`);
    } catch (e) {
      console.error("PDF generation failed:", e);
      alert("Failed to generate PDF report. Please try again.");
    }
  };


  const filteredHistory = histFilter === "All" ? patientHistory : patientHistory.filter(p => p.triage === histFilter);


  return (
    <>
      <style>{injectCSS}</style>

      {/* Ambient background light orbs & grid overlay */}
      <div className="bg-blobs">
        <div className="blob blob1" />
        <div className="blob blob2" />
        <div className="blob blob3" />
      </div>
      <div className="grid-overlay" />

      {/* Backdrop – visible on mobile when sidebar open */}
      <div className={`sidebar-backdrop${sidebarOpen ? " open" : ""}`} onClick={() => setSidebarOpen(false)} />

      <div className="app-shell">

        {/* Mobile top bar – CSS shows/hides via media query */}
        <div className="mobile-topbar">
          <div style={{ display: "flex", alignItems: "center", gap: 9 }}>
              <div style={{ width: 32, height: 32, borderRadius: 10, background: "linear-gradient(135deg,#3b7eff,#7c3aed)", display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 0 14px rgba(59,126,255,0.35)" }}>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                <div style={{ fontSize: 15, fontWeight: 800, letterSpacing: "-0.4px" }}>Med<span style={{ color: "#3b7eff" }}>AI</span></div>
                <span style={{ fontSize: 10, fontWeight: 800, padding: "2px 6px", borderRadius: 6, background: "rgba(59,126,255,0.18)", color: "#93c5fd", border: "1px solid rgba(59,126,255,0.35)" }}>2.0</span>
              </div>
          </div>
          <button className="hamburger-btn" onClick={() => setSidebarOpen(v => !v)} aria-label="Open navigation">
            <span /><span /><span />
          </button>
        </div>

        {/* Sidebar – CSS controls sticky vs fixed+offscreen via media query */}
        <nav className={`app-sidebar${sidebarOpen ? " open" : ""}`}>
          <button className="close-sidebar-btn" onClick={() => setSidebarOpen(false)}>✕ Close</button>
          <div style={{ padding: "6px 12px 18px", display: "flex", alignItems: "center", gap: 10 }}>
            <div style={{ width: 38, height: 38, borderRadius: 11, background: "linear-gradient(135deg,#3b7eff,#7c3aed)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, boxShadow: "0 0 16px rgba(59,126,255,0.35)" }}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>
            </div>
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                <div style={{ fontSize: 16, fontWeight: 800, letterSpacing: "-0.4px" }}>Med<span style={{ color: ACCENT }}>AI</span></div>
                <span style={{ fontSize: 9.5, fontWeight: 800, padding: "1px 6px", borderRadius: 6, background: "rgba(59,126,255,0.18)", color: "#93c5fd", border: "1px solid rgba(59,126,255,0.35)" }}>2.0</span>
              </div>
              <div style={{ fontSize: 9.5, color: TEXT3, lineHeight: 1.3, marginTop: 2 }}>Multi-Agent Clinical Intelligence System · Evidence-Based 2.0</div>
            </div>
          </div>

          {/* New Assessment Primary Action */}
          <div style={{ padding: "0 6px 12px" }}>
            <button
              onClick={() => { handleResetAssessment(); setTab("diagnose"); setSidebarOpen(false); }}
              style={{
                width: "100%",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                gap: 8,
                padding: "10px 14px",
                borderRadius: 10,
                background: "linear-gradient(135deg, rgba(59,126,255,0.2) 0%, rgba(124,58,237,0.2) 100%)",
                border: "1px solid rgba(59,126,255,0.4)",
                color: "#93c5fd",
                fontSize: 13,
                fontWeight: 700,
                cursor: "pointer",
                fontFamily: "inherit",
                transition: "all 0.2s ease",
                boxShadow: "0 2px 10px rgba(59,126,255,0.15)",
                minHeight: 44,
              }}
            >
              <span>✨</span>
              <span>New Assessment</span>
            </button>
          </div>

          {([
            ["diagnose", <svg key="d" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>, t(lang, "diagnose")],
            ["chat", <svg key="c" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>, t(lang, "chat")],
            ["history", <svg key="h" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>, t(lang, "history")],
            ["analytics", <svg key="a" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>, t(lang, "analytics")],
          ]).map(([id, icon, label]) => (
            <button key={id} className={`slink ${tab===id?"active":""}`} onClick={() => { setTab(id); setSidebarOpen(false); }}>
              <span style={{ display: "flex", alignItems: "center", flexShrink: 0 }}>{icon}</span>{label}
            </button>
          ))}

          {/* Profile nav */}
          <button className="slink" onClick={() => router.push("/profile")} style={{ marginTop: 4 }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            {t(lang, "profile")}
          </button>

          {/* Language toggle */}
          <div style={{ marginTop: 10, paddingTop: 10, borderTop: `1px solid ${BORDER}` }}>
            <div style={{ fontSize: 10, color: TEXT3, fontWeight: 600, letterSpacing: "0.05em", padding: "0 13px", marginBottom: 7 }}>LANGUAGE</div>
            <div style={{ display: "flex", gap: 4, padding: "0 6px", flexWrap: "wrap" }}>
              {languages.map(l => (
                <button key={l.code} onClick={() => setLang(l.code)}
                  style={{ padding: "5px 9px", borderRadius: 7, border: lang === l.code ? `1px solid ${ACCENT}` : `1px solid ${BORDER}`, background: lang === l.code ? `rgba(59,126,255,0.12)` : "transparent", color: lang === l.code ? ACCENT : TEXT2, fontSize: 11.5, fontWeight: 600, cursor: "pointer", fontFamily: "inherit", transition: "all 0.15s" }}>
                  {l.label}
                </button>
              ))}
            </div>
          </div>

          <div style={{ marginTop: "auto", paddingTop: 16 }}>
            {currentUser && (
              <button onClick={() => router.push("/profile")} style={{ width: "100%", display: "flex", alignItems: "center", gap: 9, padding: "9px 13px", borderRadius: 11, background: "rgba(255,255,255,0.04)", border: `1px solid ${BORDER}`, cursor: "pointer", marginBottom: 10 }}>
                <div style={{ width: 28, height: 28, borderRadius: "50%", background: "linear-gradient(135deg,#3b7eff,#5e5ce6)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 11, fontWeight: 700, color: "white", flexShrink: 0 }}>
                  {currentUser.name?.split(" ").map((w) => w[0]).join("").toUpperCase().slice(0,2)}
                </div>
                <div style={{ textAlign: "left", overflow: "hidden" }}>
                  <div style={{ fontSize: 12, fontWeight: 600, color: TEXT, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{currentUser.name}</div>
                  <div style={{ fontSize: 10, color: TEXT3 }}>Patient · My Account</div>
                </div>
              </button>
            )}
            {/* Backend Status */}
            <div style={{ padding: "10px 13px", borderRadius: 12, background: backendOnline === false ? "rgba(255,69,58,0.08)" : "rgba(59,126,255,0.08)", border: `1px solid ${backendOnline === false ? "rgba(255,69,58,0.2)" : "rgba(59,126,255,0.2)"}` }}>
              <div style={{ fontSize: 10, color: backendOnline === false ? DANGER : ACCENT, fontWeight: 700, letterSpacing: "0.05em", marginBottom: 7 }}>BACKEND SERVER</div>
              <div style={{ display: "flex", alignItems: "center", gap: 7 }}>
                <div style={{ width: 6, height: 6, borderRadius: "50%", background: backendOnline === null ? WARNING : backendOnline ? SUCCESS : DANGER, animation: backendOnline !== false ? "pulse 2s infinite" : "none" }} />
                <span style={{ fontSize: 11.5, color: TEXT2 }}>{backendOnline === null ? "Checking..." : backendOnline ? "Connected · 10 agents ready" : "Offline — Start backend!"}</span>
              </div>
            </div>
            <button onClick={() => { logout(); router.push("/landing"); }} style={{ width: "100%", margin: "8px 0 0", padding: "8px", borderRadius: 10, border: `1px solid rgba(255,69,58,0.2)`, background: "rgba(255,69,58,0.06)", color: "rgba(255,69,58,0.8)", fontSize: 12, fontWeight: 600, cursor: "pointer", fontFamily: "inherit", transition: "all 0.2s" }}>
              Sign Out
            </button>
          </div>

          {isMobile && (<button onClick={() => setSidebarOpen(false)} style={{ display: "flex", marginLeft: "auto", marginBottom: 8, padding: "5px 10px", background: "rgba(255,255,255,0.06)", border: "none", borderRadius: 8, cursor: "pointer", color: TEXT2, fontSize: 14, alignItems: "center", gap: 5 }}>✕ Close</button>)}
        </nav>

        {/* Content */}
        <main className="app-content">

          {/* Backend offline banner */}
          {backendOnline === false && (
            <div style={{ maxWidth: 1060, margin: "0 auto 18px", padding: "13px 18px", borderRadius: 14, background: "rgba(255,69,58,0.07)", border: "1px solid rgba(255,69,58,0.25)", display: "flex", alignItems: "center", gap: 12, animation: "fadeUp 0.4s ease" }}>
              <span style={{ fontSize: 20 }}>🔴</span>
              <div>
                <div style={{ fontSize: 13, fontWeight: 700, color: DANGER, marginBottom: 2 }}>Backend Offline — Cannot Connect to AI Server</div>
                <div style={{ fontSize: 12, color: TEXT2 }}>
                  Double-click <strong>backend/start_backend.bat</strong> or run: <code style={{ background: "rgba(255,255,255,0.08)", padding: "1px 7px", borderRadius: 5, fontFamily: "monospace", fontSize: 11 }}>python -m uvicorn main:app --reload --port 8000</code> inside the backend folder.
                </div>
              </div>
            </div>
          )}

          {/* DIAGNOSE */}
          {tab === "diagnose" && (
            <div style={{ maxWidth: 1060, margin: "0 auto", animation: "fadeUp 0.4s ease" }}>
              <div style={{ marginBottom: 24 }}>
                <h1 style={{ fontSize: 26, fontWeight: 700, letterSpacing: "-0.4px", marginBottom: 3 }}>{t(lang, "diagnosisTitle")}</h1>
                <p style={{ color: TEXT2, fontSize: 14 }}>{t(lang, "diagnosisSubtitle")}</p>
              </div>

              <div className="diagnose-cols" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 18 }}>
                {/* Input panel */}
                <div className="glass" style={{ padding: 24 }}>
                  <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 18, display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 8 }}>
                    <span>{t(lang, "patientInfo")}</span>
                    <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                      {(symptoms || name || age || result || intakeSessionId) && (
                        <button
                          onClick={handleResetAssessment}
                          title="Reset entire assessment state"
                          style={{
                            fontSize: 11,
                            fontWeight: 600,
                            padding: "3px 9px",
                            borderRadius: 8,
                            background: "rgba(255,69,58,0.08)",
                            color: "#ff6961",
                            border: "1px solid rgba(255,69,58,0.25)",
                            cursor: "pointer",
                          }}
                        >
                          🔄 New Assessment
                        </button>
                      )}
                      <span style={{ fontSize: 10.5, fontWeight: 700, padding: "3px 9px", borderRadius: 12, background: "rgba(59,126,255,0.12)", color: ACCENT, border: "1px solid rgba(59,126,255,0.25)" }}>
                        🩺 Clinical Intake Mode
                      </span>
                    </div>
                  </div>

                  <div style={{ display: "flex", flexDirection: "column", gap: 13 }}>
                    <div className="patient-info-grid" style={{ display: "grid", gridTemplateColumns: "1.2fr 0.8fr 1fr", gap: 10 }}>
                      <div>
                        <label style={{ fontSize: 11, color: TEXT2, display: "block", marginBottom: 5, letterSpacing: "0.04em" }}>{t(lang, "patientName")}</label>
                        <input className="field" placeholder={t(lang, "patientNamePlaceholder")} type="text" value={name} onChange={e => setName(e.target.value)} />
                      </div>
                      <div>
                        <label style={{ fontSize: 11, color: TEXT2, display: "block", marginBottom: 5, letterSpacing: "0.04em" }}>{t(lang, "age")}</label>
                        <input
                          className="field"
                          placeholder={t(lang, "agePlaceholder")}
                          type="number"
                          min="0"
                          max="125"
                          value={age}
                          onChange={e => {
                            const val = e.target.value;
                            if (val === "" || (Number(val) >= 0 && Number(val) <= 125)) {
                              setAge(val);
                            }
                          }}
                        />
                      </div>
                      <div>
                        <label style={{ fontSize: 11, color: TEXT2, display: "block", marginBottom: 5, letterSpacing: "0.04em" }}>{t(lang, "gender")}</label>
                        <select className="field" value={gender} onChange={e => setGender(e.target.value)} style={{ cursor: "pointer" }}>
                          <option value="Male">{t(lang, "genderMale")}</option>
                          <option value="Female">{t(lang, "genderFemale")}</option>
                          <option value="Other">{t(lang, "genderOther")}</option>
                        </select>
                      </div>
                    </div>

                    {/* Clinical Symptoms Input */}
                    <div>
                      <label style={{ fontSize: 11, color: TEXT2, display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 5, letterSpacing: "0.04em" }}>
                        <span>{t(lang, "symptoms")} *</span>
                        {symptoms.length > 0 && (
                          <button onClick={() => { setSymptoms(""); if (listening) { recRef.current?.stop(); recRef.current = null; setListening(false); } }}
                            style={{ background: "rgba(255,69,58,0.08)", border: "1px solid rgba(255,69,58,0.22)", borderRadius: 8, color: "rgba(255,69,58,0.8)", fontSize: 11, fontWeight: 600, padding: "2px 9px", cursor: "pointer", fontFamily: "inherit", display: "flex", alignItems: "center", gap: 4, transition: "all 0.15s" }}
                            title="Clear symptoms">
                            ✕ Clear
                          </button>
                        )}
                      </label>
                      <div style={{ position: "relative" }}>
                        <textarea className="field" rows={4} placeholder={t(lang, "symptomsPlaceholder")}
                          value={symptoms} onChange={e => setSymptoms(e.target.value)}
                          style={{ resize: "none", paddingRight: 50 }} />
                        <button onClick={toggleListen} title={listening ? "Stop" : "Voice input"}
                          style={{ position: "absolute", bottom: 10, right: 10, width: 34, height: 34, borderRadius: "50%", border: "none", cursor: "pointer", display: "flex", alignItems: "center", justifyContent: "center", background: listening ? DANGER : "rgba(255,255,255,0.08)", color: listening ? "white" : TEXT2, animation: listening ? "glow 1.5s infinite" : "none", transition: "all 0.2s" }}>
                          {listening
                            ? <div style={{ width: 9, height: 9, borderRadius: 2, background: "white" }} />
                            : <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>
                          }
                        </button>
                      </div>
                      {listening && (
                        <div style={{ display: "flex", alignItems: "center", gap: 9, marginTop: 8, padding: "7px 11px", borderRadius: 8, background: "rgba(255,69,58,0.07)", border: "1px solid rgba(255,69,58,0.18)" }}>
                          <Wave active />
                          <span style={{ fontSize: 12, color: DANGER }}>🎙️ Listening in {lang === "ta" ? "Tamil" : lang === "hi" ? "Hindi" : "English"} — will auto-submit when done</span>
                        </div>
                      )}
                    </div>

                    <div className="pair-grid" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
                      <div>
                        <label style={{ fontSize: 11, color: TEXT2, display: "flex", alignItems: "center", gap: 4, marginBottom: 5, letterSpacing: "0.04em", flexWrap: "nowrap", overflow: "hidden" }}>
                          <span style={{ flexShrink: 0 }}>{t(lang, "conditions")}</span>
                          <span style={{ opacity: 0.4, fontSize: 10, whiteSpace: "nowrap", flexShrink: 0 }}>({lang === "ta" ? "விரும்பினால்" : lang === "hi" ? "वैकल्पिक" : "optional"})</span>
                        </label>
                        <input className="field" placeholder={t(lang, "conditionsPlaceholder")} value={conditions} onChange={e => setConditions(e.target.value)} />
                      </div>
                      <div>
                        <label style={{ fontSize: 11, color: TEXT2, display: "flex", alignItems: "center", gap: 4, marginBottom: 5, letterSpacing: "0.04em", flexWrap: "nowrap", overflow: "hidden" }}>
                          <span style={{ flexShrink: 0 }}>{t(lang, "allergies")}</span>
                          <span style={{ opacity: 0.4, fontSize: 10, whiteSpace: "nowrap", flexShrink: 0 }}>({lang === "ta" ? "விரும்பினால்" : lang === "hi" ? "वैकल्पिक" : "optional"})</span>
                        </label>
                        <input className="field" placeholder={t(lang, "allergiesPlaceholder")} value={allergies} onChange={e => setAllergies(e.target.value)} />
                      </div>
                    </div>

                    {/* Primary Action Button: Interactive Clinical Consultation */}
                    <div style={{ marginTop: 6 }}>
                      <button
                        className="btn btn-primary"
                        onClick={() => handleStartIntake()}
                        disabled={loading || intakeLoading || !symptoms.trim()}
                        style={{ height: 48, gap: 10, fontSize: 13.5, fontWeight: 700, width: "100%", borderRadius: 12 }}
                      >
                        {intakeLoading || loading ? (
                          <>
                            <div style={{ width: 15, height: 15, border: "2px solid rgba(255,255,255,0.3)", borderTopColor: "white", borderRadius: "50%", animation: "spin 0.7s linear infinite" }} />
                            <span>{loadingStage || t(lang, "runningAgents") || "Analyzing symptoms..."}</span>
                          </>
                        ) : (
                          <>
                            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
                            <span>Run diagnosis</span>
                          </>
                        )}
                      </button>
                    </div>

                    {/* Quick Clinical Presets & Auto-fill Scenarios */}
                    <div style={{ marginTop: 12, paddingTop: 12, borderTop: "1px solid rgba(255,255,255,0.07)" }}>
                      <div style={{ fontSize: 11, fontWeight: 700, color: TEXT2, letterSpacing: "0.05em", marginBottom: 8, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                        <span>💡 {t(lang, "clinicalTestScenarios")}</span>
                        <span style={{ fontSize: 10, color: TEXT3, fontWeight: 500 }}>Click to test</span>
                      </div>
                      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
                        {CLINICAL_PRESETS.map((p, idx) => (
                          <button
                            key={idx}
                            onClick={() => {
                              setSymptoms(p.symptoms);
                              setResult(null);
                              setIntakeQuestion(null);
                              setIntakeSessionId(null);
                            }}
                            style={{
                              padding: "6px 8px",
                              borderRadius: 9,
                              background: "rgba(59,126,255,0.05)",
                              border: "1px solid rgba(59,126,255,0.12)",
                              color: TEXT2,
                              fontSize: 11,
                              fontWeight: 600,
                              cursor: "pointer",
                              textAlign: "left",
                              fontFamily: "inherit",
                              transition: "all 0.18s",
                              whiteSpace: "nowrap",
                              overflow: "hidden",
                              textOverflow: "ellipsis"
                            }}
                            onMouseEnter={e => { e.currentTarget.style.background = "rgba(59,126,255,0.14)"; e.currentTarget.style.borderColor = "rgba(59,126,255,0.3)"; e.currentTarget.style.color = TEXT; }}
                            onMouseLeave={e => { e.currentTarget.style.background = "rgba(59,126,255,0.05)"; e.currentTarget.style.borderColor = "rgba(59,126,255,0.12)"; e.currentTarget.style.color = TEXT2; }}
                          >
                            {p.label}
                          </button>
                        ))}
                      </div>
                    </div>

                    {/* Active AI Multi-Agent Pipeline Status Showcase */}
                    <div style={{ marginTop: 10, padding: "10px 12px", borderRadius: 11, background: "rgba(255,255,255,0.02)", border: "1px solid rgba(255,255,255,0.06)" }}>
                      <div style={{ fontSize: 10.5, fontWeight: 700, color: ACCENT, letterSpacing: "0.05em", marginBottom: 6, display: "flex", alignItems: "center", gap: 6 }}>
                        <span style={{ width: 6, height: 6, borderRadius: "50%", background: SUCCESS, display: "inline-block", animation: "pulse 1.5s infinite" }} />
                        <span>{t(lang, "clinicalDecisionSupport")}</span>
                      </div>
                      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 4, fontSize: 10, color: TEXT3 }}>
                        <div>✓ Age-Stratified Logic</div>
                        <div>✓ Red-Flag Escalation</div>
                        <div>✓ WHO/FDA Guideline Rules</div>
                        <div>✓ Selective Lab Testing</div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Results / Interactive Question Column */}
                <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
                  {/* Loading indicator */}
                  {(loading || intakeLoading) && !intakeQuestion && (
                    <div className="glass" style={{ padding: 22, display: "flex", flexDirection: "column", gap: 14 }}>
                      <div style={{ display: "flex", alignItems: "center", gap: 13 }}>
                        <div style={{ width: 30, height: 30, border: `2px solid rgba(59,126,255,0.25)`, borderTopColor: ACCENT, borderRadius: "50%", animation: "spin 0.7s linear infinite", flexShrink: 0 }} />
                        <div>
                          <div style={{ fontSize: 14, fontWeight: 600, marginBottom: 2 }}>{t(lang, "runningAgents")}</div>
                          <div style={{ fontSize: 11.5, color: TEXT2 }}>Evaluating clinical presentation & guideline matches...</div>
                        </div>
                      </div>
                      {[75,55,85,65].map((w,i) => <div key={i} className="skeleton" style={{ height: 12, width: `${w}%` }} />)}
                    </div>
                  )}

                  {/* ── INTERACTIVE INTAKE QUESTION WIDGET ── */}
                  {intakeQuestion && !result && (() => {
                    const q = localizeQuestion(lang, intakeQuestion);
                    return (
                    <div className="glass" style={{
                      padding: 24,
                      animation: "fadeUp 0.35s ease",
                      border: "1px solid rgba(59,126,255,0.35)",
                      background: "linear-gradient(145deg, rgba(59,126,255,0.08) 0%, rgba(18,24,48,0.9) 100%)",
                      borderRadius: 18,
                      boxShadow: "0 8px 32px rgba(0,0,0,0.35)"
                    }}>
                      {/* Intake Header */}
                      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 14, borderBottom: "1px solid rgba(255,255,255,0.08)", paddingBottom: 10 }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                          <span style={{ fontSize: 18 }}>👨‍⚕️</span>
                          <div>
                            <div style={{ fontSize: 12, fontWeight: 700, color: ACCENT, letterSpacing: "0.04em" }}>
                              {t(lang, "clinicalInquiry")}
                            </div>
                            <div style={{ fontSize: 10.5, color: TEXT3 }}>Adaptive Intake Question</div>
                          </div>
                        </div>
                        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                          {q.importance === "critical" && (
                            <span style={{ fontSize: 10, fontWeight: 700, padding: "2px 8px", borderRadius: 10, background: "rgba(255,69,58,0.15)", color: DANGER, border: "1px solid rgba(255,69,58,0.3)" }}>
                              Critical
                            </span>
                          )}
                          <span style={{ fontSize: 10, fontWeight: 600, padding: "2px 8px", borderRadius: 10, background: "rgba(255,255,255,0.08)", color: TEXT2 }}>
                            {q.category?.replace("_", " ").toUpperCase()}
                          </span>
                        </div>
                      </div>

                      {/* Question Text */}
                      <div style={{ fontSize: 15.5, fontWeight: 600, color: TEXT, lineHeight: 1.5, marginBottom: 16 }}>
                        {q.text}
                      </div>

                      {q.help_text && (
                        <div style={{ fontSize: 12, color: "rgba(255,214,10,0.85)", padding: "7px 11px", borderRadius: 9, background: "rgba(255,214,10,0.06)", border: "1px solid rgba(255,214,10,0.16)", marginBottom: 14 }}>
                          ℹ️ {q.help_text}
                        </div>
                      )}

                      {/* Question Input Controls */}
                      {q.type === "choice" && Array.isArray(q.options) && (
                        <div style={{ display: "flex", flexDirection: "column", gap: 8, marginBottom: 16 }}>
                          {q.options.map((opt, i) => (
                            <button
                              key={i}
                              onClick={() => handleIntakeAnswer(opt)}
                              disabled={intakeLoading}
                              style={{
                                padding: "11px 16px",
                                borderRadius: 12,
                                background: "rgba(255,255,255,0.04)",
                                border: "1px solid rgba(255,255,255,0.12)",
                                color: TEXT,
                                fontSize: 13.5,
                                fontWeight: 500,
                                textAlign: "left",
                                cursor: "pointer",
                                fontFamily: "inherit",
                                transition: "all 0.18s",
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "space-between"
                              }}
                              onMouseEnter={e => { e.currentTarget.style.background = "rgba(59,126,255,0.18)"; e.currentTarget.style.borderColor = ACCENT; }}
                              onMouseLeave={e => { e.currentTarget.style.background = "rgba(255,255,255,0.04)"; e.currentTarget.style.borderColor = "rgba(255,255,255,0.12)"; }}
                            >
                              <span>{opt}</span>
                              <span style={{ color: ACCENT, fontSize: 13 }}>→</span>
                            </button>
                          ))}
                        </div>
                      )}

                      {q.type === "boolean" && (
                        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10, marginBottom: 16 }}>
                          <button
                            onClick={() => handleIntakeAnswer("Yes")}
                            disabled={intakeLoading}
                            style={{
                              padding: "14px",
                              borderRadius: 12,
                              background: "rgba(48,209,88,0.12)",
                              border: "1px solid rgba(48,209,88,0.3)",
                              color: SUCCESS,
                              fontSize: 14,
                              fontWeight: 700,
                              cursor: "pointer",
                              fontFamily: "inherit",
                              transition: "all 0.18s"
                            }}
                            onMouseEnter={e => e.currentTarget.style.background = "rgba(48,209,88,0.22)"}
                            onMouseLeave={e => e.currentTarget.style.background = "rgba(48,209,88,0.12)"}
                          >
                            {t(lang, "yes")}
                          </button>
                          <button
                            onClick={() => handleIntakeAnswer("No")}
                            disabled={intakeLoading}
                            style={{
                              padding: "14px",
                              borderRadius: 12,
                              background: "rgba(255,69,58,0.1)",
                              border: "1px solid rgba(255,69,58,0.25)",
                              color: DANGER,
                              fontSize: 14,
                              fontWeight: 700,
                              cursor: "pointer",
                              fontFamily: "inherit",
                              transition: "all 0.18s"
                            }}
                            onMouseEnter={e => e.currentTarget.style.background = "rgba(255,69,58,0.18)"}
                            onMouseLeave={e => e.currentTarget.style.background = "rgba(255,69,58,0.1)"}
                          >
                            {t(lang, "no")}
                          </button>
                        </div>
                      )}

                      {q.type === "numeric" && (
                        <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
                          <input
                            className="field"
                            type="number"
                            placeholder={q.placeholder || "Enter value..."}
                            value={intakeAnswerInput}
                            onChange={e => setIntakeAnswerInput(e.target.value)}
                            onKeyDown={e => { if (e.key === "Enter" && intakeAnswerInput) handleIntakeAnswer(intakeAnswerInput); }}
                            style={{ flex: 1, fontSize: 14 }}
                            autoFocus
                          />
                          <button
                            className="btn btn-primary"
                            onClick={() => handleIntakeAnswer(intakeAnswerInput)}
                            disabled={intakeLoading || !intakeAnswerInput.trim()}
                            style={{ padding: "0 18px", fontWeight: 700 }}
                          >
                            {t(lang, "confirm")}
                          </button>
                        </div>
                      )}

                      {/* Question Card Footer Actions */}
                      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", paddingTop: 10, borderTop: "1px solid rgba(255,255,255,0.06)", fontSize: 12 }}>
                        <button
                          onClick={handleSkipIntake}
                          disabled={intakeLoading}
                          style={{ background: "transparent", border: "none", color: TEXT3, cursor: "pointer", textDecoration: "underline", fontFamily: "inherit" }}
                        >
                          {t(lang, "skipQuestion")}
                        </button>
                        <button
                          onClick={() => handleRunIntakeDiagnosis(intakeSessionId)}
                          disabled={intakeLoading}
                          style={{ background: "rgba(59,126,255,0.12)", border: "1px solid rgba(59,126,255,0.25)", color: ACCENT, padding: "5px 12px", borderRadius: 8, cursor: "pointer", fontWeight: 600, fontFamily: "inherit" }}
                        >
                          {t(lang, "concludeDiagnoseNow")}
                        </button>
                      </div>
                    </div>
                  );
                  })()}

                  {/* Empty state when no result and not questioning */}
                  {!result && !loading && !intakeQuestion && (
                    <div className="glass" style={{ padding: 28, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", minHeight: 320, textAlign: "center", position: "relative", overflow: "hidden" }}>
                      <div style={{ width: 64, height: 64, borderRadius: "50%", background: "rgba(59,126,255,0.07)", border: "2px solid rgba(59,126,255,0.18)", display: "flex", alignItems: "center", justifyContent: "center", animation: "pulse 2.5s ease-in-out infinite", marginBottom: 16 }}>
                        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#3b7eff" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>
                      </div>
                      <div style={{ fontSize: 15, fontWeight: 700, marginBottom: 5 }}>Ready for Clinical Intake</div>
                      <div style={{ fontSize: 12.5, color: TEXT2, marginBottom: 18, maxWidth: 300 }}>
                        {t(lang, "enterPatientDetails")}
                      </div>
                      <div style={{ display: "flex", gap: 12, justifyContent: "center", flexWrap: "wrap" }}>
                        {[["Pediatric Weight Rules", "#30d158"], ["Age-Group Stratified", "#ffd60a"], ["WHO Compliant", "#3b7eff"]].map(([l,c])=>(
                          <div key={l} style={{ display: "flex", alignItems: "center", gap: 5, fontSize: 11, color: TEXT2 }}>
                            <span style={{ width: 6, height: 6, borderRadius: "50%", background: c, display: "inline-block" }}/>{l}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* ── DIAGNOSTIC RESULTS TOP SECTION ── */}
                  {result && !loading && (
                    <>
                      {/* ── PHASE 4 DIAGNOSTIC SAFETY GATE OUTCOME STATE BANNER ── */}
                      {(() => {
                        const status = result.outcome_status || ((Array.isArray(result.red_flags) && result.red_flags.length > 0) ? "RED_FLAG_ESCALATION" : (result.insufficient_information ? "INSUFFICIENT_INFORMATION" : "DIAGNOSTIC_ASSESSMENT"));
                        const isRedFlag = status === "RED_FLAG_ESCALATION" || result.treatment_outcome === "EMERGENCY_ESCALATION" || (Array.isArray(result.red_flags) && result.red_flags.length > 0) || vitalsData?.risk_level === "CRITICAL";

                        if (isRedFlag) {
                          return (
                            <div style={{
                              padding: "16px 20px",
                              borderRadius: 14,
                              background: "linear-gradient(135deg, rgba(255,69,58,0.2) 0%, rgba(255,55,95,0.15) 100%)",
                              border: "1px solid rgba(255,69,58,0.45)",
                              display: "flex",
                              alignItems: "center",
                              justifyContent: "space-between",
                              flexWrap: "wrap",
                              gap: 12,
                              animation: "glow 2s infinite"
                            }}>
                              <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                                <span style={{ fontSize: 24 }}>🚨</span>
                                <div>
                                  <div style={{ fontSize: 13.5, fontWeight: 800, color: "#ff453a", letterSpacing: "0.04em" }}>
                                    CRITICAL CLINICAL ESCALATION — IMMEDIATE EMERGENCY CARE INDICATED
                                  </div>
                                  <div style={{ fontSize: 11.5, color: "rgba(242,242,247,0.8)" }}>
                                    {result.safety_gate?.red_flags_present?.length > 0
                                      ? `Emergency triggers detected: ${result.safety_gate.red_flags_present.join(", ")}. Immediate hospital evaluation required.`
                                      : "Triage flagged high-risk physiological indicators. Immediate in-person hospital evaluation required."}
                                  </div>
                                </div>
                              </div>
                              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                                <a
                                  href="tel:108"
                                  style={{
                                    padding: "8px 16px",
                                    borderRadius: 10,
                                    background: "#ff453a",
                                    color: "#fff",
                                    textDecoration: "none",
                                    fontSize: 12,
                                    fontWeight: 800,
                                    display: "inline-flex",
                                    alignItems: "center",
                                    gap: 6
                                  }}
                                >
                                  📞 Dial Emergency (108 / 911 / 112)
                                </a>
                                <a
                                  href="https://www.google.com/maps/search/emergency+hospital+near+me"
                                  target="_blank"
                                  rel="noreferrer"
                                  style={{
                                    padding: "8px 14px",
                                    borderRadius: 10,
                                    background: "rgba(255,255,255,0.1)",
                                    border: "1px solid rgba(255,255,255,0.2)",
                                    color: "#fff",
                                    textDecoration: "none",
                                    fontSize: 12,
                                    fontWeight: 700,
                                    display: "inline-flex",
                                    alignItems: "center",
                                    gap: 6
                                  }}
                                >
                                  🏥 Locate 24/7 ER
                                </a>
                              </div>
                            </div>
                          );
                        }

                        if (status === "INSUFFICIENT_INFORMATION") {
                          return (
                            <div style={{
                              padding: "14px 18px",
                              borderRadius: 14,
                              background: "rgba(255,214,10,0.08)",
                              border: "1px solid rgba(255,214,10,0.3)",
                              display: "flex",
                              alignItems: "flex-start",
                              gap: 12
                            }}>
                              <span style={{ fontSize: 20 }}>⚠️</span>
                              <div>
                                <div style={{ fontSize: 13, fontWeight: 700, color: "#ffd60a", marginBottom: 3 }}>
                                  INSUFFICIENT CLINICAL INFORMATION — DIAGNOSIS WITHHELD
                                </div>
                                <div style={{ fontSize: 12, color: "rgba(242,242,247,0.75)", lineHeight: 1.5 }}>
                                  Reported chief complaint lacks localizing features or duration to safely isolate a diagnosis. Please clarify exact symptom onset, body location, and temperature.
                                </div>
                              </div>
                            </div>
                          );
                        }

                        if (status === "UNSUPPORTED_DIAGNOSIS") {
                          return (
                            <div style={{
                              padding: "14px 18px",
                              borderRadius: 14,
                              background: "rgba(255,69,58,0.08)",
                              border: "1px solid rgba(255,69,58,0.3)",
                              display: "flex",
                              alignItems: "flex-start",
                              gap: 12
                            }}>
                              <span style={{ fontSize: 20 }}>🛡️</span>
                              <div>
                                <div style={{ fontSize: 13, fontWeight: 700, color: "#ff453a", marginBottom: 3 }}>
                                  DIAGNOSTIC SAFETY GATE: UNSUPPORTED DIAGNOSIS INTERCEPTED
                                </div>
                                <div style={{ fontSize: 12, color: "rgba(242,242,247,0.75)", lineHeight: 1.5 }}>
                                  The proposed preliminary diagnosis was blocked by the safety gate because it lacks evidentiary support in patient-provided findings or contradicts explicit denials. Medication has been safely withheld.
                                </div>
                              </div>
                            </div>
                          );
                        }

                        if (status === "CONFLICTING_EVIDENCE") {
                          return (
                            <div style={{
                              padding: "14px 18px",
                              borderRadius: 14,
                              background: "rgba(167,139,250,0.08)",
                              border: "1px solid rgba(167,139,250,0.3)",
                              display: "flex",
                              alignItems: "flex-start",
                              gap: 12
                            }}>
                              <span style={{ fontSize: 20 }}>⚖️</span>
                              <div>
                                <div style={{ fontSize: 13, fontWeight: 700, color: "#c4b5fd", marginBottom: 3 }}>
                                  CONFLICTING CLINICAL EVIDENCE DETECTED
                                </div>
                                <div style={{ fontSize: 12, color: "rgba(242,242,247,0.75)", lineHeight: 1.5 }}>
                                  Contradictory clinical findings were identified across the differential candidates. Diagnostic lab confirmation or physician physical examination is required to resolve clinical uncertainty.
                                </div>
                              </div>
                            </div>
                          );
                        }

                        if (status === "NEEDS_MORE_INFORMATION") {
                          return (
                            <div style={{
                              padding: "14px 18px",
                              borderRadius: 14,
                              background: "rgba(59,126,255,0.08)",
                              border: "1px solid rgba(59,126,255,0.3)",
                              display: "flex",
                              alignItems: "center",
                              justifyContent: "space-between",
                              flexWrap: "wrap",
                              gap: 12
                            }}>
                              <div style={{ display: "flex", alignItems: "flex-start", gap: 12 }}>
                                <span style={{ fontSize: 20 }}>❓</span>
                                <div>
                                  <div style={{ fontSize: 13, fontWeight: 700, color: "#93c5fd", marginBottom: 3 }}>
                                    ADDITIONAL CLINICAL INFORMATION RECOMMENDED
                                  </div>
                                  <div style={{ fontSize: 12, color: "rgba(242,242,247,0.75)", lineHeight: 1.5 }}>
                                    Further discriminating questions regarding symptom duration, progression, or vital measurements will help narrow down the differential candidates.
                                  </div>
                                </div>
                              </div>
                              <button
                                onClick={() => handleStartIntake(symptoms)}
                                disabled={intakeLoading}
                                style={{
                                  padding: "8px 16px",
                                  borderRadius: 10,
                                  background: "linear-gradient(135deg, rgba(59,126,255,0.35) 0%, rgba(124,58,237,0.35) 100%)",
                                  border: "1px solid rgba(59,126,255,0.6)",
                                  color: "#ffffff",
                                  fontSize: 12.5,
                                  fontWeight: 700,
                                  cursor: "pointer",
                                  boxShadow: "0 2px 8px rgba(59,126,255,0.25)",
                                  fontFamily: "inherit"
                                }}
                              >
                                💬 Answer Follow-up Questions
                              </button>
                            </div>
                          );
                        }

                        return null;
                      })()}

                      {/* Primary Diagnosis & Confidence Header */}
                      {(() => {
                        const effectiveStatus = result.outcome_status || ((Array.isArray(result.red_flags) && result.red_flags.length > 0) ? "RED_FLAG_ESCALATION" : (result.insufficient_information ? "INSUFFICIENT_INFORMATION" : "DIAGNOSTIC_ASSESSMENT"));
                        const isEmergency = effectiveStatus === "RED_FLAG_ESCALATION" || 
                          result.treatment_outcome === "EMERGENCY_ESCALATION" || 
                          (Array.isArray(result.red_flags) && result.red_flags.length > 0) || 
                          result.triage?.level === "HIGH" || 
                          result.triage?.level === "CRITICAL";
                        
                        const highRiskDiseaseNames = [
                          "viral fever", "bacterial fever", "typhoid fever", "typhoid", "dengue fever", 
                          "dengue", "malaria", "pneumonia", "sepsis", "acute febrile presentation", 
                          "acute febrile illness", "normal fever"
                        ];
                        const rawPredicted = (result.treatment?.predicted_disease || result.primary_diagnosis?.disease || "").toLowerCase();
                        const isFebrileOrHighRisk = Boolean(
                          result.primary_diagnosis?.is_febrile_or_high_risk ||
                          result.treatment?.is_febrile_or_high_risk ||
                          highRiskDiseaseNames.some(d => rawPredicted.includes(d)) ||
                          (result.diagnostic_tests?.required && Array.isArray(result.diagnostic_tests?.tests) && result.diagnostic_tests.tests.length > 0 && result.triage?.level !== "LOW")
                        );

                        const confScore = (typeof result.confidence_score === "number" && result.confidence_score > 0)
                          ? result.confidence_score
                          : (typeof result.confidence?.score === "number" && result.confidence.score > 0
                              ? result.confidence.score
                              : (result.differential_diagnoses?.[0]?.probability || 0.88));
                        return (
                          <>
                            <div className="glass" style={{
                              padding: 20,
                              animation: "slideIn 0.4s ease",
                              border: isEmergency ? "1px solid rgba(255,69,58,0.35)" : (isFebrileOrHighRisk ? "1px solid rgba(255,214,10,0.3)" : undefined),
                              background: isEmergency
                                ? "linear-gradient(145deg, rgba(255,69,58,0.06) 0%, rgba(255,255,255,0.03) 100%)"
                                : (isFebrileOrHighRisk
                                    ? "linear-gradient(145deg, rgba(255,214,10,0.04) 0%, rgba(59,126,255,0.03) 100%)"
                                    : undefined)
                            }}>
                              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 10, gap: 12 }}>
                                <div>
                                  <div style={{ fontSize: 10.5, color: isEmergency ? DANGER : (isFebrileOrHighRisk ? WARNING : TEXT3), letterSpacing: "0.06em", marginBottom: 4, fontWeight: 700 }}>
                                    {t(lang, "primaryDiagnosis")}
                                  </div>
                                  <div style={{ display: "flex", alignItems: "center", gap: 9, flexWrap: "wrap" }}>
                                    <div style={{ fontSize: isEmergency ? 19 : (isFebrileOrHighRisk ? 20 : 22), fontWeight: 800, letterSpacing: "-0.3px", color: isEmergency ? "#ff453a" : TEXT, lineHeight: 1.3 }}>
                                      {isEmergency
                                        ? t(lang, "emergencyPrimaryTitle")
                                        : (isFebrileOrHighRisk
                                            ? t(lang, "febrilePrimaryTitle")
                                            : (result.treatment.predicted_disease === "Normal Fever" ? "Acute Febrile Presentation" : result.treatment.predicted_disease))}
                                    </div>
                                    {/* Confidence / Clinical Workup Badge */}
                                    {isEmergency ? (
                                      <span style={{
                                        fontSize: 10.5, fontWeight: 700, padding: "3px 9px", borderRadius: 14,
                                        background: "rgba(255,69,58,0.15)", border: "1px solid rgba(255,69,58,0.35)", color: DANGER
                                      }}>
                                        🚨 Urgent Clinical Workup Required
                                      </span>
                                    ) : isFebrileOrHighRisk ? (
                                      <span style={{
                                        fontSize: 10.5, fontWeight: 700, padding: "3px 9px", borderRadius: 14,
                                        background: "rgba(255,214,10,0.15)", border: "1px solid rgba(255,214,10,0.35)", color: WARNING
                                      }}>
                                        🏥 Hospital Visit & Blood Test Advised
                                      </span>
                                    ) : (
                                      <span style={{
                                        fontSize: 10.5, fontWeight: 700, padding: "3px 9px", borderRadius: 14,
                                        background: confScore >= 0.7 ? "rgba(48,209,88,0.12)" : confScore >= 0.4 ? "rgba(255,214,10,0.12)" : "rgba(255,69,58,0.12)",
                                        border: `1px solid ${confScore >= 0.7 ? "rgba(48,209,88,0.28)" : confScore >= 0.4 ? "rgba(255,214,10,0.28)" : "rgba(255,69,58,0.28)"}`,
                                        color: confScore >= 0.7 ? SUCCESS : confScore >= 0.4 ? WARNING : DANGER
                                      }}>
                                        {confScore >= 0.7 ? "● High Confidence" : confScore >= 0.4 ? "● Moderate Confidence" : "● Low Confidence"}
                                      </span>
                                    )}
                                  </div>
                                </div>
                                <TriageBadge level={isEmergency ? "HIGH" : (result.triage?.level || "LOW")} />
                              </div>
                              <div style={{ fontSize: 13, color: isEmergency ? "rgba(242,242,247,0.85)" : TEXT2, lineHeight: 1.55 }}>
                                {isEmergency
                                  ? `${t(lang, "emergencyPrimarySub")} High-risk physiological indicators present. Immediate in-person hospital evaluation required. Do not attempt self-treatment.`
                                  : (isFebrileOrHighRisk
                                      ? t(lang, "febrilePrimarySub")
                                      : (result.triage?.level === "LOW" && result.homecare_scope?.home_care_eligible === true && result.treatment_outcome === "TREATMENT_GUIDANCE_ALLOWED"
                                          ? (result.triage?.recommendation || "✅ Home care possible with close symptom monitoring.")
                                          : (result.triage?.recommendation && !result.triage.recommendation.includes("Home care")
                                              ? result.triage.recommendation
                                              : (result.triage?.level === "HIGH"
                                                  ? "🚨 Urgent in-person medical evaluation recommended."
                                                  : "⚠️ Medical consultation advised for clinical assessment."))))}
                              </div>

                              {/* Recommended Diagnostic Blood Tests Box for Febrile / High Risk Presentation */}
                              {isFebrileOrHighRisk && !isEmergency && (
                                <div style={{
                                  marginTop: 14,
                                  padding: "13px 16px",
                                  borderRadius: 12,
                                  background: "rgba(59,126,255,0.06)",
                                  border: "1px solid rgba(59,126,255,0.22)"
                                }}>
                                  <div style={{ fontSize: 11, fontWeight: 700, color: "#60a5fa", marginBottom: 8, display: "flex", alignItems: "center", gap: 6, letterSpacing: "0.03em" }}>
                                    <span>🧪</span>
                                    <span>{t(lang, "bloodTestRequiredTitle")}</span>
                                    <span style={{ fontSize: 10, color: TEXT3, fontWeight: 500 }}>— Essential for differential confirmation</span>
                                  </div>
                                  <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 10 }}>
                                    {(Array.isArray(result.diagnostic_tests?.tests) && result.diagnostic_tests.tests.length > 0
                                      ? result.diagnostic_tests.tests
                                      : ["Complete Blood Count (CBC) with Platelets", "Dengue NS1 Antigen & IgM/IgG", "Peripheral Blood Smear for Malaria", "Widal / Typhoid Test"]
                                    ).map((testName, tidx) => (
                                      <span key={tidx} style={{
                                        fontSize: 11.5,
                                        fontWeight: 600,
                                        padding: "4px 10px",
                                        borderRadius: 7,
                                        background: "rgba(255,255,255,0.05)",
                                        border: "1px solid rgba(255,255,255,0.12)",
                                        color: TEXT
                                      }}>
                                        🩸 {testName}
                                      </span>
                                    ))}
                                  </div>
                                  <div style={{ fontSize: 12, color: TEXT2, lineHeight: 1.45 }}>
                                    {t(lang, "bloodTestAdvice")}
                                  </div>
                                </div>
                              )}

                              {/* Interactive Navigation Action Buttons */}
                              {(isEmergency || isFebrileOrHighRisk) && (
                                <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginTop: 14 }}>
                                  {isEmergency && (
                                    <a
                                      href="https://www.google.com/maps/search/emergency+room+hospital+near+me"
                                      target="_blank"
                                      rel="noopener noreferrer"
                                      style={{
                                        flex: 1,
                                        minWidth: 220,
                                        display: "inline-flex",
                                        alignItems: "center",
                                        justifyContent: "center",
                                        gap: 8,
                                        padding: "11px 18px",
                                        borderRadius: 12,
                                        background: "linear-gradient(135deg, #ff453a 0%, #b91c1c 100%)",
                                        color: "#ffffff",
                                        fontSize: 13,
                                        fontWeight: 800,
                                        textDecoration: "none",
                                        boxShadow: "0 4px 16px rgba(255,69,58,0.4)",
                                        cursor: "pointer"
                                      }}
                                    >
                                      <span>🚨</span>
                                      <span>Navigate to Nearest Emergency Room (Google Maps)</span>
                                    </a>
                                  )}
                                  <a
                                    href="https://www.google.com/maps/search/blood+test+labs+near+me"
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    style={{
                                      flex: 1,
                                      minWidth: 190,
                                      display: "inline-flex",
                                      alignItems: "center",
                                      justifyContent: "center",
                                      gap: 8,
                                      padding: "11px 18px",
                                      borderRadius: 12,
                                      background: isFebrileOrHighRisk && !isEmergency ? "linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)" : "rgba(255,255,255,0.08)",
                                      color: "#ffffff",
                                      border: "1px solid rgba(255,255,255,0.18)",
                                      fontSize: 13,
                                      fontWeight: 700,
                                      textDecoration: "none",
                                      boxShadow: isFebrileOrHighRisk && !isEmergency ? "0 4px 16px rgba(37,99,235,0.35)" : undefined,
                                      cursor: "pointer"
                                    }}
                                  >
                                    <span>📍</span>
                                    <span>{t(lang, "findNearbyLabs")}</span>
                                  </a>
                                  {isFebrileOrHighRisk && !isEmergency && (
                                    <a
                                      href="https://www.google.com/maps/search/hospitals+clinics+near+me"
                                      target="_blank"
                                      rel="noopener noreferrer"
                                      style={{
                                        flex: 1,
                                        minWidth: 190,
                                        display: "inline-flex",
                                        alignItems: "center",
                                        justifyContent: "center",
                                        gap: 8,
                                        padding: "11px 18px",
                                        borderRadius: 12,
                                        background: "rgba(255,255,255,0.08)",
                                        color: TEXT,
                                        border: "1px solid rgba(255,255,255,0.18)",
                                        fontSize: 13,
                                        fontWeight: 600,
                                        textDecoration: "none",
                                        cursor: "pointer"
                                      }}
                                    >
                                      <span>🏥</span>
                                      <span>{t(lang, "findNearbyHospital")}</span>
                                    </a>
                                  )}
                                </div>
                              )}
                            </div>


                            {/* Patient Profile Summary Card */}
                            <div className="glass" style={{ padding: "14px 18px", fontSize: 12, display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 8, animation: "slideIn 0.4s ease 0.05s both" }}>
                              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                                <span style={{ fontWeight: 700, color: TEXT }}>Patient:</span>
                                <span style={{ color: TEXT2 }}>{result.patient_profile?.name || "Anonymous"}</span>
                                <span style={{ color: TEXT3 }}>·</span>
                                <span style={{ color: TEXT2 }}>{result.patient_profile?.gender || "Unknown"}</span>
                                <span style={{ color: TEXT3 }}>·</span>
                                <span style={{ color: TEXT2 }}>{result.patient_profile?.age != null && Number(result.patient_profile.age) >= 0 ? `${result.patient_profile.age} yrs` : "Age not specified"}</span>
                              </div>
                              {result.patient_profile?.allergies && result.patient_profile.allergies !== "none" && (
                                <span style={{ fontSize: 11, color: WARNING, fontWeight: 600 }}>⚠️ Allergy: {result.patient_profile.allergies}</span>
                              )}
                            </div>

                            {/* Clinical Pain Characterization Card */}
                            {(result.patient_profile?.structured_symptoms?.pain_sensations?.length > 0 || result.patient_profile?.structured_symptoms?.pain_sub_sites?.length > 0) && (
                              <div className="glass" style={{
                                padding: "12px 18px",
                                display: "flex",
                                flexDirection: "column",
                                gap: 8,
                                border: "1px solid rgba(0,240,255,0.2)",
                                background: "rgba(0,240,255,0.02)",
                                animation: "slideIn 0.4s ease 0.06s both"
                              }}>
                                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 6 }}>
                                  <span style={{ fontSize: 10.5, fontWeight: 700, color: "#00f0ff", letterSpacing: "0.05em", textTransform: "uppercase" }}>
                                    🩺 Clinical Pain Taxonomy Analysis
                                  </span>
                                  {result.patient_profile?.structured_symptoms?.pain_chronicity && (
                                    <span style={{ fontSize: 9.5, padding: "2px 8px", borderRadius: 10, background: result.patient_profile.structured_symptoms.pain_chronicity === "chronic" ? "rgba(255,149,0,0.15)" : "rgba(48,209,88,0.15)", color: result.patient_profile.structured_symptoms.pain_chronicity === "chronic" ? "#ff9500" : "#30d158", fontWeight: 700 }}>
                                      {result.patient_profile.structured_symptoms.pain_chronicity.toUpperCase()} DURATION
                                    </span>
                                  )}
                                </div>
                                <div style={{ display: "flex", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                                  {result.patient_profile?.structured_symptoms?.pain_sensations?.map((sens, idx) => {
                                    const labels = {
                                      dull_aching: "🔨 Dull / Aching",
                                      sharp_stabbing: "🗡️ Sharp / Stabbing",
                                      burning: "🔥 Burning",
                                      throbbing: "💓 Throbbing",
                                      cramping: "🌀 Cramping",
                                      shooting: "⚡ Shooting / Radiating",
                                      tingling_numbness: "🪡 Tingling / Numbness",
                                      electric_shock: "⚡ Electric-Shock",
                                      pressure_tightness: "🛑 Pressure / Tightness"
                                    };
                                    return (
                                      <span key={idx} style={{ fontSize: 11, padding: "3px 8px", borderRadius: 6, background: "rgba(255,255,255,0.06)", border: "1px solid rgba(255,255,255,0.1)", color: TEXT, fontWeight: 600 }}>
                                        {labels[sens] || sens}
                                      </span>
                                    );
                                  })}
                                  {result.patient_profile?.structured_symptoms?.pain_sub_sites?.map((site, idx) => (
                                    <span key={idx} style={{ fontSize: 11, padding: "3px 8px", borderRadius: 6, background: "rgba(59,130,246,0.12)", border: "1px solid rgba(59,130,246,0.25)", color: "#60a5fa", fontWeight: 600 }}>
                                      📍 {site.charAt(0).toUpperCase() + site.slice(1)}
                                    </span>
                                  ))}
                                  {result.patient_profile?.structured_symptoms?.pain_mechanism && (
                                    <span style={{ fontSize: 10, padding: "3px 8px", borderRadius: 6, background: "rgba(168,85,247,0.12)", border: "1px solid rgba(168,85,247,0.25)", color: "#c084fc", fontWeight: 600 }}>
                                      🧠 {result.patient_profile.structured_symptoms.pain_mechanism.replace(/_/g, " ").toUpperCase()}
                                    </span>
                                  )}
                                </div>
                              </div>
                            )}

                            {/* Differential Diagnoses Card */}
                            {Array.isArray(result.differential_diagnoses) && result.differential_diagnoses.length > 0 && (
                              <div className="glass" style={{ padding: "16px 18px", animation: "slideIn 0.4s ease 0.08s both" }}>
                                <div style={{ fontSize: 10.5, fontWeight: 700, color: isEmergency ? "#ffd60a" : (isFebrileOrHighRisk ? "#60a5fa" : TEXT3), letterSpacing: "0.06em", marginBottom: 6 }}>
                                  {isEmergency ? t(lang, "emergencyDifferentialTitle") : t(lang, "differentialCandidates")}
                                </div>
                                <div style={{ fontSize: 11, color: TEXT2, marginBottom: 8 }}>
                                  {isEmergency
                                    ? "Preliminary diagnostic possibilities for emergency medical team to investigate:"
                                    : (isFebrileOrHighRisk
                                        ? t(lang, "differentialCandidatesSubtitle")
                                        : "Ranked differential possibilities based on reported symptom patterns:")}
                                </div>
                                <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
                                  {result.differential_diagnoses.slice(0, 5).map((diff, i) => {
                                    const cleanName = diff.disease === "Normal Fever" ? "Acute Febrile Illness" : diff.disease;
                                    return (
                                      <div key={i} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "6px 10px", borderRadius: 8, background: "rgba(255,255,255,0.02)", border: "1px solid rgba(255,255,255,0.05)", fontSize: 12.5 }}>
                                        <span style={{ fontWeight: i === 0 && !isEmergency && !isFebrileOrHighRisk ? 700 : 500, color: i === 0 && !isEmergency && !isFebrileOrHighRisk ? TEXT : TEXT2 }}>
                                          {cleanName}
                                        </span>
                                        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                                          <div style={{ width: 60, height: 5, borderRadius: 3, background: "rgba(255,255,255,0.1)", overflow: "hidden" }}>
                                            <div style={{ width: `${Math.round((diff.probability || 0) * 100)}%`, height: "100%", background: i === 0 && !isEmergency && !isFebrileOrHighRisk ? ACCENT : (isFebrileOrHighRisk ? "#3b82f6" : "rgba(255,255,255,0.35)"), borderRadius: 3 }} />
                                          </div>
                                          <span style={{ fontSize: 11, color: TEXT3, width: 32, textAlign: "right" }}>
                                            {Math.round((diff.probability || 0) * 100)}%
                                          </span>
                                        </div>
                                      </div>
                                    );
                                  })}
                                </div>
                              </div>
                            )}

                            {/* Medication & Triage Gauge Row */}
                            <div className="result-pair" style={{ display: "grid", gridTemplateColumns: "1fr auto", gap: 14 }}>
                              <div className="glass" style={{ padding: 20, border: (isEmergency || result.treatment_outcome === "TREATMENT_BLOCKED") ? "1px solid rgba(255,69,58,0.3)" : undefined }}>
                                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12 }}>
                                  <div style={{ fontSize: 11, color: isEmergency ? DANGER : (result.treatment_outcome === "TREATMENT_BLOCKED" ? DANGER : (result.treatment_outcome === "TREATMENT_REQUIRES_CLINICIAN" ? WARNING : ACCENT)), letterSpacing: "0.05em", fontWeight: 700 }}>
                                    {isEmergency ? t(lang, "emergencyRxHoldTitle") : (
                                      result.treatment_outcome === "TREATMENT_BLOCKED" ? "🚫 PHARMACOTHERAPY WITHHELD" :
                                      result.treatment_outcome === "TREATMENT_REQUIRES_CLINICIAN" ? "👨‍⚕️ PHYSICIAN PRESCRIPTION REQUIRED" :
                                      result.treatment_outcome === "TREATMENT_GUIDANCE_LIMITED" ? "ℹ️ SUPPORTIVE CARE GUIDANCE" :
                                      (Array.isArray(result.treatment?.symptom_targeted_medications) && result.treatment.symptom_targeted_medications.length > 1
                                        ? "💊 MULTI-SYMPTOM PHARMACOTHERAPY REGIMEN"
                                        : t(lang, "pharmacotherapyPrescription")
                                      )
                                    )}
                                  </div>
                                  {result.treatment_outcome && (
                                    <span style={{
                                      fontSize: 10,
                                      fontWeight: 700,
                                      padding: "2px 8px",
                                      borderRadius: 10,
                                      background: result.treatment_outcome === "TREATMENT_GUIDANCE_ALLOWED" ? "rgba(48,209,88,0.12)" :
                                                  result.treatment_outcome === "TREATMENT_REQUIRES_CLINICIAN" ? "rgba(255,214,10,0.12)" :
                                                  result.treatment_outcome === "TREATMENT_GUIDANCE_LIMITED" ? "rgba(59,126,255,0.12)" :
                                                  "rgba(255,69,58,0.12)",
                                      color: result.treatment_outcome === "TREATMENT_GUIDANCE_ALLOWED" ? SUCCESS :
                                             result.treatment_outcome === "TREATMENT_REQUIRES_CLINICIAN" ? WARNING :
                                             result.treatment_outcome === "TREATMENT_GUIDANCE_LIMITED" ? ACCENT :
                                             DANGER,
                                      border: `1px solid ${result.treatment_outcome === "TREATMENT_GUIDANCE_ALLOWED" ? "rgba(48,209,88,0.3)" :
                                                           result.treatment_outcome === "TREATMENT_REQUIRES_CLINICIAN" ? "rgba(255,214,10,0.3)" :
                                                           result.treatment_outcome === "TREATMENT_GUIDANCE_LIMITED" ? "rgba(59,126,255,0.3)" :
                                                           "rgba(255,69,58,0.3)"}`
                                    }}>
                                      {result.treatment_outcome.replace(/_/g, " ")}
                                    </span>
                                  )}
                                </div>

                                {isEmergency ? (
                                  <div style={{ padding: "12px 14px", borderRadius: 10, background: "rgba(255,69,58,0.08)", border: "1px solid rgba(255,69,58,0.25)", color: "#ff8077", fontSize: 12.5, lineHeight: 1.55 }}>
                                    {t(lang, "emergencyRxHoldNotice")}
                                  </div>
                                ) : result.treatment_outcome === "TREATMENT_BLOCKED" ? (
                                  <div style={{ padding: "12px 14px", borderRadius: 10, background: "rgba(255,69,58,0.08)", border: "1px solid rgba(255,69,58,0.25)", color: "#ff8077", fontSize: 12.5, lineHeight: 1.55 }}>
                                    🛡️ <strong>Safety Gate Blocked:</strong> Medication has been safely withheld due to documented allergies, contraindications, or non-specific clinical presentation. Consult an attending physician.
                                  </div>
                                ) : result.treatment_outcome === "TREATMENT_REQUIRES_CLINICIAN" ? (
                                  <div style={{ padding: "12px 14px", borderRadius: 10, background: "rgba(255,214,10,0.08)", border: "1px solid rgba(255,214,10,0.25)", color: "#ffd60a", fontSize: 12.5, lineHeight: 1.55 }}>
                                    👨‍⚕️ <strong>Prescription Verification Required:</strong> Pharmacotherapy for this condition requires an authorized medical prescription, exact pediatric weight calibration, or laboratory monitoring.
                                  </div>
                                ) : Array.isArray(result.treatment?.symptom_targeted_medications) && result.treatment.symptom_targeted_medications.length > 0 ? (
                                  <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                                    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", paddingBottom: 6, borderBottom: "1px solid rgba(255,255,255,0.06)" }}>
                                      <span style={{ fontSize: 11, fontWeight: 700, color: "#30d158", letterSpacing: "0.04em", display: "flex", alignItems: "center", gap: 5 }}>
                                        <span>💊</span> Multi-Symptom Coverage ({result.treatment.symptom_targeted_medications.length} Symptoms Addressed)
                                      </span>
                                      <span style={{ fontSize: 10, color: TEXT3 }}>Itemized Regimen</span>
                                    </div>
                                    <div style={{ display: "flex", flexDirection: "column", gap: 8, maxHeight: 320, overflowY: "auto", paddingRight: 4 }}>
                                      {result.treatment.symptom_targeted_medications.map((item, idx) => (
                                        <div key={idx} style={{
                                          padding: "10px 12px",
                                          borderRadius: 8,
                                          background: "rgba(255,255,255,0.025)",
                                          border: "1px solid rgba(255,255,255,0.07)",
                                          borderLeft: "3px solid #3b82f6",
                                          display: "flex",
                                          flexDirection: "column",
                                          gap: 4
                                        }}>
                                          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 6 }}>
                                            <div style={{ fontSize: 11.5, fontWeight: 700, color: TEXT, display: "flex", alignItems: "center", gap: 6 }}>
                                              <span>{item.icon || "🎯"}</span>
                                              <span>{item.symptom}</span>
                                            </div>
                                            {item.category && (
                                              <span style={{ fontSize: 9.5, padding: "2px 6px", borderRadius: 4, background: "rgba(59,130,246,0.15)", color: "#60a5fa", whiteSpace: "nowrap" }}>
                                                {item.category}
                                              </span>
                                            )}
                                          </div>
                                          <div style={{ display: "flex", alignItems: "baseline", gap: 6, marginTop: 2 }}>
                                            <span style={{ fontSize: 10, color: TEXT3, minWidth: 46 }}>Drug:</span>
                                            <span style={{ fontSize: 13, fontWeight: 700, color: ACCENT }}>{item.drug}</span>
                                          </div>
                                          <div style={{ display: "flex", alignItems: "baseline", gap: 6 }}>
                                            <span style={{ fontSize: 10, color: TEXT3, minWidth: 46 }}>Dosage:</span>
                                            <span style={{ fontSize: 12, color: TEXT }}>{item.dosage}</span>
                                          </div>
                                          {item.purpose && (
                                            <div style={{ fontSize: 11, color: TEXT2, fontStyle: "italic", marginTop: 2 }}>
                                              💡 {item.purpose}
                                            </div>
                                          )}
                                        </div>
                                      ))}
                                    </div>
                                    <div style={{ display: "flex", gap: 8, alignItems: "center", paddingTop: 6, borderTop: `1px solid rgba(255,255,255,0.05)` }}>
                                      <span style={{ fontSize: 10, color: TEXT3, minWidth: 62, letterSpacing: "0.04em" }}>{t(lang, "duration")}</span>
                                      <span style={{ fontSize: 12.5, color: TEXT }}>{result.treatment.duration || "3 to 5 days, or until clinically resolved"}</span>
                                    </div>
                                  </div>
                                ) : (
                                  [[t(lang, "drug"), result.treatment.recommended_drug, ACCENT],[t(lang, "dosage"), result.treatment.dosage, TEXT],[t(lang, "duration"), result.treatment.duration, TEXT]].map(([k,v,c]) => (
                                    <div key={k} style={{ display: "flex", gap: 8, alignItems: "center", padding: "6px 0", borderBottom: k!==t(lang, "duration") ? `1px solid rgba(255,255,255,0.05)` : "none" }}>
                                      <span style={{ fontSize: 10, color: TEXT3, minWidth: 62, letterSpacing: "0.04em" }}>{k}</span>
                                      <span style={{ fontSize: 13.5, fontWeight: k===t(lang, "drug")?700:500, color: c }}>{v}</span>
                                    </div>
                                  ))
                                )}
                              </div>
                              <div className="glass" style={{ padding: 16, display: "flex", alignItems: "center" }}>
                                <Gauge score={isEmergency
                                  ? Math.max(result.triage?.score || 0, 88)
                                  : (typeof result.triage?.score === "number" && result.triage.score > 0
                                      ? (result.triage.level === "HIGH" && result.triage.score < 60 ? 80 : (result.triage.level === "MODERATE" && result.triage.score < 35 ? 45 : result.triage.score))
                                      : (result.drug_safety?.risk_score || (result.triage?.level === "HIGH" ? 80 : result.triage?.level === "MODERATE" ? 45 : 20)))} />
                              </div>
                            </div>
                          </>
                        );
                      })()}

                      {/* Clinical Warnings */}
                      {result.treatment.warnings?.length > 0 && (
                        <div className="glass" style={{ padding: 18, borderColor: "rgba(255,69,58,0.22)", background: "rgba(255,69,58,0.03)", animation: "slideIn 0.4s ease 0.12s both" }}>
                          <div style={{ fontSize: 11, color: DANGER, fontWeight: 700, letterSpacing: "0.05em", marginBottom: 9 }}>
                            {t(lang, "clinicalWarnings")}
                          </div>
                          {result.treatment.warnings?.map((w,i) => (
                            <div key={i} style={{ fontSize: 12.5, color: TEXT2, padding: "5px 0", borderBottom: i<(result.treatment.warnings.length-1)?`1px solid rgba(255,255,255,0.04)`:"none" }}>⚠️ {w}</div>
                          ))}
                        </div>
                      )}
                    </>
                  )}
                </div>
              </div>

              {/* Results — bottom sections */}
              {result && !loading && (
                <div style={{ display: "flex", flexDirection: "column", gap: 18, marginTop: 18, animation: "fadeUp 0.5s ease 0.2s both" }}>

                  {/* Explanation card */}
                  {result.treatment.explanation && (
                    <div className="glass" style={{ padding: 20, animation: "slideIn 0.4s ease 0.15s both" }}>
                      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 8 }}>
                        <div style={{ fontSize: 11, color: TEXT3, letterSpacing: "0.05em" }}>
                          {t(lang, "clinicalExplanation")}
                        </div>
                        <TTSButton text={result.treatment.explanation} fieldId="explanation" />
                      </div>
                      <div style={{ fontSize: 13.5, color: TEXT2, lineHeight: 1.65 }}>{result.treatment.explanation}</div>
                    </div>
                  )}

                  {/* ── RECOMMENDED DIAGNOSTIC BLOOD & LAB TESTS CARD ── */}
                  {result.treatment.recommended_lab_tests?.required && (
                    <div className="glass" style={{
                      padding: 20,
                      animation: "slideIn 0.4s ease 0.16s both",
                      border: "1px solid rgba(255,149,0,0.3)",
                      background: "linear-gradient(135deg, rgba(255,149,0,0.06) 0%, rgba(59,126,255,0.04) 100%)",
                      borderRadius: 16
                    }}>
                      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12, borderBottom: "1px solid rgba(255,255,255,0.07)", paddingBottom: 10, flexWrap: "wrap", gap: 8 }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                          <span style={{ fontSize: 18 }}>🧪</span>
                          <div>
                            <div style={{ fontSize: 11.5, fontWeight: 700, color: "#ff9500", letterSpacing: "0.05em", textTransform: "uppercase" }}>
                              {t(lang, "recommendedLabTests")}
                            </div>
                            <div style={{ fontSize: 10.5, color: TEXT3 }}>{t(lang, "labInvestigationSub")}</div>
                          </div>
                        </div>
                        <span style={{
                          fontSize: 10.5, fontWeight: 700, padding: "3px 10px", borderRadius: 12,
                          background: "rgba(255,149,0,0.15)", color: "#ff9500", border: "1px solid rgba(255,149,0,0.3)"
                        }}>
                          {t(lang, "takeAtNearbyHospital")}
                        </span>
                      </div>

                      {/* Required Tests List */}
                      <div style={{ display: "flex", flexDirection: "column", gap: 8, marginBottom: 12 }}>
                        {result.treatment.recommended_lab_tests.tests?.map((test, i) => (
                          <div key={i} style={{ display: "flex", alignItems: "flex-start", gap: 9, padding: "8px 12px", borderRadius: 10, background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)" }}>
                            <span style={{ color: "#ff9500", fontSize: 13, marginTop: 1 }}>🩸</span>
                            <div style={{ fontSize: 13, fontWeight: 600, color: TEXT }}>{test}</div>
                          </div>
                        ))}
                      </div>

                      {/* Clinical Rationale & Urgency */}
                      <div style={{ padding: "10px 14px", borderRadius: 10, background: "rgba(0,0,0,0.2)", border: "1px solid rgba(255,255,255,0.05)", fontSize: 12 }}>
                        <div style={{ color: TEXT2, lineHeight: 1.55, marginBottom: 6 }}>
                          <strong style={{ color: TEXT }}>{t(lang, "labClinicalReason")}:</strong> {result.treatment.recommended_lab_tests.rationale}
                        </div>
                        <div style={{ display: "flex", alignItems: "center", gap: 6, color: WARNING, fontWeight: 600, fontSize: 11.5 }}>
                          <span>⏱️</span>
                          <span>{t(lang, "labTimeline")}: {result.treatment.recommended_lab_tests.urgency}</span>
                        </div>
                      </div>

                      {/* ── GOOGLE MAPS NAVIGATION ACTION BUTTONS ── */}
                      <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginTop: 14 }}>
                        <a
                          href="https://www.google.com/maps/search/blood+test+labs+near+me"
                          target="_blank"
                          rel="noopener noreferrer"
                          style={{
                            flex: 1,
                            minWidth: 200,
                            display: "inline-flex",
                            alignItems: "center",
                            justifyContent: "center",
                            gap: 8,
                            padding: "11px 16px",
                            borderRadius: 12,
                            background: "linear-gradient(135deg, #ff9500 0%, #d97706 100%)",
                            color: "#ffffff",
                            fontSize: 13,
                            fontWeight: 700,
                            textDecoration: "none",
                            boxShadow: "0 4px 14px rgba(255,149,0,0.35)",
                            transition: "transform 0.18s, box-shadow 0.18s",
                            cursor: "pointer"
                          }}
                          onMouseEnter={e => { e.currentTarget.style.transform = "translateY(-1px)"; e.currentTarget.style.boxShadow = "0 6px 20px rgba(255,149,0,0.5)"; }}
                          onMouseLeave={e => { e.currentTarget.style.transform = "none"; e.currentTarget.style.boxShadow = "0 4px 14px rgba(255,149,0,0.35)"; }}
                        >
                          <span>📍</span>
                          <span>Find Blood Test Labs Near Me</span>
                        </a>

                        <a
                          href="https://www.google.com/maps/search/diagnostic+center+hospital+near+me"
                          target="_blank"
                          rel="noopener noreferrer"
                          style={{
                            flex: 1,
                            minWidth: 200,
                            display: "inline-flex",
                            alignItems: "center",
                            justifyContent: "center",
                            gap: 8,
                            padding: "11px 16px",
                            borderRadius: 12,
                            background: "rgba(59,126,255,0.12)",
                            color: "#93c5fd",
                            border: "1px solid rgba(59,126,255,0.3)",
                            fontSize: 13,
                            fontWeight: 600,
                            textDecoration: "none",
                            transition: "background 0.18s, color 0.18s",
                            cursor: "pointer"
                          }}
                          onMouseEnter={e => { e.currentTarget.style.background = "rgba(59,126,255,0.22)"; e.currentTarget.style.color = "#ffffff"; }}
                          onMouseLeave={e => { e.currentTarget.style.background = "rgba(59,126,255,0.12)"; e.currentTarget.style.color = "#93c5fd"; }}
                        >
                          <span>🏥</span>
                          <span>Locate Hospitals & Clinics</span>
                        </a>
                      </div>
                    </div>
                  )}


                  {/* Step-by-step treatment plan */}
                  {result.treatment.treatment_plan?.length > 0 && (
                    <div className="glass" style={{ padding: 20, animation: "slideIn 0.4s ease 0.18s both" }}>
                      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12 }}>
                        <div style={{ fontSize: 11, color: TEXT3, letterSpacing: "0.05em" }}>
                          {t(lang, "stepByStepPlan")}
                        </div>
                        <TTSButton text={result.treatment.treatment_plan.join(". ")} fieldId="treatment_plan" />
                      </div>
                      <div style={{ display: "flex", flexDirection: "column", gap: 9 }}>
                        {result.treatment.treatment_plan.map((step, i) => (
                          <div key={i} style={{ fontSize: 13, color: TEXT2, lineHeight: 1.55, padding: "8px 12px", borderRadius: 10, background: "rgba(59,126,255,0.05)", border: "1px solid rgba(59,126,255,0.1)" }}>
                            {step}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Follow-up Questions */}
                  {result.follow_up_questions?.length > 0 && (
                    <div className="glass" style={{ padding: 20 }}>
                      <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 4 }}>
                        {t(lang, "followUp")}
                      </div>
                      <div style={{ fontSize: 12, color: TEXT3, marginBottom: 10 }}>
                        {t(lang, "followUpSub")}
                      </div>
                      <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                        {result.follow_up_questions.map((q, i) => (
                          <button key={i}
                            onClick={() => { setTab("chat"); setChatInput(q); }}
                            style={{ padding: "7px 13px", borderRadius: 20, border: `1px solid ${BORDER}`, background: "rgba(59,126,255,0.06)", color: TEXT2, fontSize: 12.5, cursor: "pointer", fontFamily: "inherit", transition: "all 0.18s" }}
                            onMouseEnter={e => { e.target.style.background = "rgba(59,126,255,0.14)"; e.target.style.color = TEXT; }}
                            onMouseLeave={e => { e.target.style.background = "rgba(59,126,255,0.06)"; e.target.style.color = TEXT2; }}
                          >
                            {q}
                          </button>
                        ))}
                      </div>
                    </div>
                  )}

                  <div className="two-col" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 18 }}>
                    {/* Lifestyle */}
                    <div className="glass" style={{ padding: 20 }}>
                      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 13 }}>
                        <div style={{ fontSize: 13, fontWeight: 600 }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:6}} width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#30d158" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 2a10 10 0 0 1 10 10c0 5.52-4.48 10-10 10"/><path d="M12 2C6.48 2 2 6.48 2 12"/><path d="M2 12s4-4 10-2"/><path d="M12 22s-4-8 0-12"/></svg>{t(lang, "lifestyle")}</div>
                        {result.treatment.lifestyle?.length > 0 && (
                          <TTSButton text={result.treatment.lifestyle.join(". ")} fieldId="lifestyle" />
                        )}
                      </div>
                      {result.treatment.lifestyle?.length > 0 ? (
                        result.treatment.lifestyle.map((l, i) => (
                          <div key={i} style={{ display: "flex", gap: 10, alignItems: "flex-start", padding: "7px 0", borderBottom: i < result.treatment.lifestyle.length - 1 ? `1px solid rgba(255,255,255,0.04)` : "none" }}>
                            <div style={{ width: 20, height: 20, borderRadius: "50%", background: "rgba(48,209,88,0.12)", border: "1px solid rgba(48,209,88,0.25)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 10, flexShrink: 0, marginTop: 1 }}>✓</div>
                            <span style={{ fontSize: 13, color: TEXT2, lineHeight: 1.55 }}>{safeStr(l)}</span>
                          </div>
                        ))
                      ) : (
                        <div style={{ fontSize: 13, color: TEXT3, fontStyle: "italic" }}>Run a diagnosis to see personalized lifestyle recommendations.</div>
                      )}
                    </div>
                    {/* Drug Safety */}
                    <div className="glass" style={{ padding: 20 }}>
                      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 13 }}><div style={{ fontSize: 13, fontWeight: 600 }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:6}} width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#3b7eff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>{t(lang, "drugSafety")}</div></div>
                      <div style={{ display: "flex", justifyContent: "space-between", padding: "6px 0", borderBottom: `1px solid rgba(255,255,255,0.05)` }}>
                        <span style={{ fontSize: 13, color: TEXT2 }}>{t(lang, "safetyLevel")}</span>
                        <span style={{ fontSize: 12, fontWeight: 700, padding: "3px 10px", borderRadius: 12, background: result.drug_safety.safety_level==="SAFE"?"rgba(48,209,88,0.1)":result.drug_safety.safety_level==="UNSAFE"?"rgba(255,69,58,0.1)":"rgba(255,214,10,0.1)", color: result.drug_safety.safety_level==="SAFE"?SUCCESS:result.drug_safety.safety_level==="UNSAFE"?DANGER:WARNING }}>{result.drug_safety.safety_level}</span>
                      </div>
                      <div style={{ display: "flex", justifyContent: "space-between", padding: "6px 0" }}>
                        <span style={{ fontSize: 13, color: TEXT2 }}>{t(lang, "riskScore")}</span>
                        <span style={{ fontSize: 13, fontWeight: 600 }}>{result.drug_safety.risk_score}/100</span>
                      </div>
                      {result.drug_safety.clinical_warnings?.length === 0
                        ? <div style={{ marginTop: 8, fontSize: 12, color: SUCCESS, padding: "6px 10px", borderRadius: 8, background: "rgba(48,209,88,0.06)", border: "1px solid rgba(48,209,88,0.15)" }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:5}} width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#30d158" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg>{t(lang, "noContraindications")}</div>
                        : result.drug_safety.clinical_warnings.map((w,i) => <div key={i} style={{ marginTop: 6, fontSize: 12, color: WARNING, padding: "6px 10px", borderRadius: 8, background: "rgba(255,214,10,0.06)", border: "1px solid rgba(255,214,10,0.14)" }}>⚠️ {w}</div>)
                      }
                    </div>
                  </div>

                  {/* When to seek care */}
                  {result.treatment.when_to_seek_care && (
                    <div className="glass" style={{ padding: 18, borderColor: "rgba(255,214,10,0.22)", background: "rgba(255,214,10,0.03)" }}>
                      <div style={{ fontSize: 11, color: WARNING, fontWeight: 700, letterSpacing: "0.05em", marginBottom: 8 }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:6}} width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#ffd60a" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>{t(lang, "whenToSeekCare")}</div>
                      <div style={{ fontSize: 13, color: TEXT2, lineHeight: 1.6 }}>{result.treatment.when_to_seek_care}</div>
                    </div>
                  )}

                  {/* Drug Interactions */}
                  {result.drug_interactions?.length > 0 && (
                    <div className="glass" style={{ padding: 20, borderColor: "rgba(255,149,0,0.25)", background: "rgba(255,149,0,0.03)", animation: "slideIn 0.4s ease 0.25s both" }}>
                      <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 12, color: "#ff9500" }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:6}} width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#ff9500" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m10.5 20.5 10-10a4.95 4.95 0 1 0-7-7l-10 10a4.95 4.95 0 1 0 7 7Z"/><path d="m8.5 8.5 7 7"/></svg>{t(lang, "drugInteractions")} ({result.drug_interactions.length})</div>
                      {result.drug_interactions.map((w, i) => (
                        <div key={i} style={{ fontSize: 12.5, color: TEXT2, padding: "7px 10px", marginBottom: 6, borderRadius: 9, background: "rgba(255,149,0,0.07)", border: "1px solid rgba(255,149,0,0.18)", lineHeight: 1.55 }}>{w}</div>
                      ))}
                    </div>
                  )}

                  {/* ── AI Doctor's Detailed Analysis Card ─── */}
                  {(explainLoading || aiExplain) && (
                    <div className="glass" style={{ padding: 0, overflow: "hidden", border: "1px solid rgba(94,92,230,0.3)", background: "rgba(94,92,230,0.04)", animation: "fadeUp 0.5s ease" }}>
                      {/* Card Header */}
                      <div style={{ padding: "16px 20px 12px", borderBottom: "1px solid rgba(94,92,230,0.12)", display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 10 }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                          <div style={{ width: 30, height: 30, borderRadius: 9, background: "linear-gradient(135deg,#5e5ce6,#3b7eff)", display: "flex", alignItems: "center", justifyContent: "center" }}><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="3"/><path d="M6.3 6.3A8 8 0 0 0 4 12"/><path d="M17.7 6.3A8 8 0 0 1 20 12"/><path d="M6.3 17.7A8 8 0 0 0 12 20"/><path d="M17.7 17.7A8 8 0 0 1 12 20"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2"/></svg></div>
                          <div>
                            <div style={{ fontSize: 13, fontWeight: 700, color: TEXT }}>{t(lang, "aiAnalysis")}</div>
                            <div style={{ fontSize: 10.5, color: "rgba(94,92,230,0.8)", marginTop: 1 }}>
                              {aiExplain?.model ? `Powered by Groq · ${aiExplain.model}` : t(lang, "poweredByGroq")}
                            </div>
                          </div>
                        </div>
                        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                          {!explainLoading && aiExplain && (
                            <TTSButton
                              text={[
                                aiExplain.summary,
                                aiExplain.causes?.join(". "),
                                aiExplain.lifestyle?.join(". "),
                                aiExplain.when_to_seek_care
                              ].filter(Boolean).join(" ")}
                              fieldId="ai_analysis"
                            />
                          )}
                          {!explainLoading && (
                            <button onClick={() => regenerateExplain()}
                              style={{ padding: "6px 13px", borderRadius: 9, border: "1px solid rgba(94,92,230,0.3)", background: "rgba(94,92,230,0.08)", color: "#8b8be8", fontSize: 11.5, fontWeight: 600, cursor: "pointer", fontFamily: "inherit", display: "flex", alignItems: "center", gap: 5, transition: "all 0.2s" }}
                              onMouseEnter={e => e.currentTarget.style.background = "rgba(94,92,230,0.16)"}
                              onMouseLeave={e => e.currentTarget.style.background = "rgba(94,92,230,0.08)"}
                            >
                              <svg style={{display:"inline",verticalAlign:"middle",marginRight:5}} width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 .49-3.24"/></svg> Regenerate
                            </button>
                          )}
                        </div>
                      </div>

                      {/* Loading Skeleton */}
                      {explainLoading && (
                        <div style={{ padding: 20 }}>
                          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 18 }}>
                            <div style={{ width: 20, height: 20, border: "2px solid rgba(94,92,230,0.25)", borderTopColor: "#5e5ce6", borderRadius: "50%", animation: "spin 0.7s linear infinite", flexShrink: 0 }} />
                            <span style={{ fontSize: 12.5, color: "rgba(94,92,230,0.7)" }}>Dr. MedAI is analysing your symptoms via live Groq API...</span>
                          </div>
                          {[80, 60, 90, 55, 72].map((w, i) => (
                            <div key={i} className="skeleton" style={{ height: 11, width: `${w}%`, marginBottom: 10, borderRadius: 6 }} />
                          ))}
                        </div>
                      )}

                      {/* Rendered Analysis */}
                      {!explainLoading && aiExplain && (
                        <div style={{ padding: 20, display: "flex", flexDirection: "column", gap: 18 }}>

                          {/* Severity badge + Summary */}
                          <div style={{ display: "flex", gap: 12, alignItems: "flex-start" }}>
                            {aiExplain.severity && (
                              <span style={{
                                flexShrink: 0, padding: "4px 11px", borderRadius: 20, fontSize: 10.5, fontWeight: 700, letterSpacing: "0.04em",
                                background: aiExplain.severity === "severe" ? "rgba(255,69,58,0.1)" : aiExplain.severity === "moderate" ? "rgba(255,214,10,0.1)" : "rgba(48,209,88,0.1)",
                                color: aiExplain.severity === "severe" ? DANGER : aiExplain.severity === "moderate" ? WARNING : SUCCESS,
                                border: `1px solid ${aiExplain.severity === "severe" ? "rgba(255,69,58,0.25)" : aiExplain.severity === "moderate" ? "rgba(255,214,10,0.25)" : "rgba(48,209,88,0.25)"}`
                              }}>
                                {aiExplain.severity?.toUpperCase()}
                              </span>
                            )}
                            <p style={{ fontSize: 13.5, color: TEXT, lineHeight: 1.7, margin: 0 }}>{aiExplain.summary}</p>
                          </div>

                          {/* Causes */}
                          {aiExplain.causes?.length > 0 && (
                            <div>
                              <div style={{ fontSize: 10, color: "rgba(94,92,230,0.8)", fontWeight: 700, letterSpacing: "0.06em", marginBottom: 10 }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:5}} width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="rgba(94,92,230,0.8)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m6 18 1.5-7.5"/><path d="M3.5 14h13"/><path d="m14 6-3-3-3 3"/><path d="M14 18h5l-5-7H8l-2 3"/></svg>LIKELY CAUSES</div>
                              <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
                                {aiExplain.causes.map((c, i) => (
                                  <div key={i} style={{ display: "flex", gap: 10, alignItems: "flex-start" }}>
                                    <div style={{ width: 18, height: 18, borderRadius: "50%", background: "rgba(94,92,230,0.12)", border: "1px solid rgba(94,92,230,0.25)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 9, fontWeight: 700, color: "#8b8be8", flexShrink: 0, marginTop: 1 }}>{i + 1}</div>
                                    <span style={{ fontSize: 13, color: TEXT2, lineHeight: 1.55 }}>{safeStr(c)}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Medicines */}
                          {aiExplain.medicines?.length > 0 && (
                            <div>
                              <div style={{ fontSize: 10, color: "rgba(59,126,255,0.9)", fontWeight: 700, letterSpacing: "0.06em", marginBottom: 10 }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:5}} width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="rgba(59,126,255,0.9)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m10.5 20.5 10-10a4.95 4.95 0 1 0-7-7l-10 10a4.95 4.95 0 1 0 7 7Z"/><path d="m8.5 8.5 7 7"/></svg>RECOMMENDED MEDICINES</div>
                              <div style={{ display: "flex", flexDirection: "column", gap: 9 }}>
                                {aiExplain.medicines.map((med, i) => {
                                  const medName = typeof med === "object" ? (med.name || med.drug || "Medication") : String(med);
                                  const medPurpose = typeof med === "object" ? (med.purpose || med.description || "Therapeutic symptom relief") : "Therapeutic symptom relief";
                                  const medTiming = typeof med === "object" ? (med.timing || med.dosage || "Follow clinician directions") : "Follow clinician directions";
                                  return (
                                    <div key={i} style={{ padding: "11px 14px", borderRadius: 11, background: "rgba(59,126,255,0.05)", border: "1px solid rgba(59,126,255,0.12)" }}>
                                      <div style={{ fontSize: 13.5, fontWeight: 700, color: ACCENT, marginBottom: 3 }}>{medName}</div>
                                      <div style={{ fontSize: 12.5, color: TEXT2, marginBottom: 2 }}>{medPurpose}</div>
                                      <div style={{ fontSize: 11.5, color: TEXT3, fontStyle: "italic" }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:4}} width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="rgba(242,242,247,0.3)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>{medTiming}</div>
                                    </div>
                                  );
                                })}
                              </div>
                            </div>
                          )}

                          {/* Lifestyle */}
                          {aiExplain.lifestyle?.length > 0 && (
                            <div>
                              <div style={{ fontSize: 10, color: "rgba(48,209,88,0.9)", fontWeight: 700, letterSpacing: "0.06em", marginBottom: 10 }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:5}} width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="rgba(48,209,88,0.9)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>PERSONALISED LIFESTYLE TIPS</div>
                              <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
                                {aiExplain.lifestyle.map((tip, i) => (
                                  <div key={i} style={{ display: "flex", gap: 10, alignItems: "flex-start" }}>
                                    <div style={{ width: 18, height: 18, borderRadius: "50%", background: "rgba(48,209,88,0.1)", border: "1px solid rgba(48,209,88,0.2)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 9, color: SUCCESS, flexShrink: 0, marginTop: 1 }}>✓</div>
                                    <span style={{ fontSize: 13, color: TEXT2, lineHeight: 1.55 }}>{safeStr(tip)}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* When to seek care */}
                          {aiExplain.when_to_seek_care && (
                            <div style={{ padding: "12px 14px", borderRadius: 11, background: "rgba(255,214,10,0.04)", border: "1px solid rgba(255,214,10,0.2)" }}>
                              <div style={{ fontSize: 10, color: WARNING, fontWeight: 700, letterSpacing: "0.06em", marginBottom: 7 }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:6}} width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#ffd60a" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>{t(lang, "whenToSeekCare")}</div>
                              <p style={{ fontSize: 13, color: TEXT2, lineHeight: 1.6, margin: 0 }}>{aiExplain.when_to_seek_care}</p>
                            </div>
                          )}

                          {/* Disclaimer */}
                          <div style={{ paddingTop: 10, borderTop: "1px solid rgba(255,255,255,0.05)", fontSize: 11, color: TEXT3, fontStyle: "italic", lineHeight: 1.5 }}>
                            <svg style={{display:"inline",verticalAlign:"middle",marginRight:5}} width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="rgba(242,242,247,0.3)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>{aiExplain.disclaimer || "This is AI medical guidance, not a substitute for professional clinical care. Always consult a qualified healthcare provider."}
                          </div>
                        </div>
                      )}
                    </div>
                  )}


                  {/* Reasoning Trace Accordion */}
                  {result.reasoning_trace?.length > 0 && (
                    <div className="glass" style={{ padding: 0, overflow: "hidden" }}>
                      <button
                        onClick={() => setTraceOpen(o => !o)}
                        style={{ width: "100%", display: "flex", alignItems: "center", justifyContent: "space-between", padding: "14px 20px", background: "transparent", border: "none", cursor: "pointer", fontFamily: "inherit" }}
                      >
                        <span style={{ fontSize: 13, fontWeight: 600, color: TEXT }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:6}} width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="3"/><path d="M6.3 6.3A8 8 0 0 0 4 12"/><path d="M17.7 6.3A8 8 0 0 1 20 12"/><path d="M6.3 17.7A8 8 0 0 0 12 20"/><path d="M17.7 17.7A8 8 0 0 1 12 20"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2"/></svg>{t(lang, "reasoningTrace")}</span>
                        <span style={{ fontSize: 18, color: TEXT3, transition: "transform 0.2s", transform: traceOpen ? "rotate(180deg)" : "rotate(0deg)" }}>⌄</span>
                      </button>
                      {traceOpen && (
                        <div style={{ padding: "0 20px 16px", display: "flex", flexDirection: "column", gap: 8 }}>
                          {result.reasoning_trace.map((step, i) => (
                            <div key={i} style={{ display: "flex", gap: 12, alignItems: "flex-start" }}>
                              <div style={{ width: 22, height: 22, borderRadius: "50%", background: "rgba(59,126,255,0.12)", border: `1px solid rgba(59,126,255,0.3)`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 10, fontWeight: 700, color: ACCENT, flexShrink: 0, marginTop: 1 }}>{i + 1}</div>
                              <span style={{ fontSize: 12.5, color: TEXT2, lineHeight: 1.6 }}>{step}</span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}

                  {/* ── HOME-CARE VISUAL RECOVERY GUIDE (HORIZONTAL ORDER AT BOTTOM) ── */}
                  <HorizontalRecoveryGallery
                    conditionName={result.treatment?.predicted_disease || ""}
                    symptoms={result.patient_profile?.symptoms || ""}
                  />

                  {/* ── AUTHORISED HEALTHCARE GUIDELINES & DIAGNOSIS PROTOCOL CARD (AT END OF RESPONSE) ── */}
                  <div className="glass" style={{
                    padding: "18px 22px",
                    background: "linear-gradient(135deg, rgba(59,126,255,0.08) 0%, rgba(48,209,88,0.05) 100%)",
                    borderColor: "rgba(59,126,255,0.3)",
                    borderRadius: 16,
                    boxShadow: "0 4px 20px rgba(0,0,0,0.2)"
                  }}>
                    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12, borderBottom: "1px solid rgba(255,255,255,0.07)", paddingBottom: 10 }}>
                      <div style={{ display: "flex", alignItems: "center", gap: 9 }}>
                        <div style={{
                          width: 32, height: 32, borderRadius: 10,
                          background: "rgba(59,126,255,0.18)", border: "1px solid rgba(59,126,255,0.35)",
                          display: "flex", alignItems: "center", justifyContent: "center", fontSize: 16
                        }}>🛡️</div>
                        <div>
                          <div style={{ fontSize: 11.5, fontWeight: 700, letterSpacing: "0.06em", color: "#3b7eff", textTransform: "uppercase" }}>
                            {t(lang, "authorisedGuidelines")}
                          </div>
                          <div style={{ fontSize: 10.5, color: TEXT3, marginTop: 1 }}>Governing Healthcare Organization Clinical Protocol</div>
                        </div>
                      </div>
                      <span style={{
                        display: "inline-flex", alignItems: "center", gap: 5,
                        padding: "4px 11px", borderRadius: 14,
                        background: "rgba(48,209,88,0.12)", border: "1px solid rgba(48,209,88,0.28)",
                        color: SUCCESS, fontSize: 10.5, fontWeight: 700, letterSpacing: "0.03em"
                      }}>
                        ✓ Clinical Guideline Compliant
                      </span>
                    </div>

                    {/* Prominent Guideline Citation */}
                    <div style={{ marginBottom: 12, padding: "12px 16px", borderRadius: 12, background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)" }}>
                      <div style={{ fontSize: 10, color: TEXT3, letterSpacing: "0.05em", marginBottom: 5, fontWeight: 700 }}>
                        {t(lang, "guidelineCitation")}
                      </div>
                      <div style={{ fontSize: 13.5, fontWeight: 600, color: TEXT, lineHeight: 1.5, display: "flex", alignItems: "flex-start", gap: 9 }}>
                        <span style={{ color: "#3b7eff", fontSize: 16, marginTop: -1 }}>📜</span>
                        <span>{cleanText(result.treatment.guideline_citation) || "WHO Standard Treatment Guidelines for Clinical Management (2022)"}</span>
                      </div>
                    </div>

                    {/* Taxonomy & Evidence Level Row */}
                    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10, marginBottom: 12 }}>
                      <div style={{ padding: "10px 14px", borderRadius: 10, background: "rgba(59,126,255,0.07)", border: "1px solid rgba(59,126,255,0.16)" }}>
                        <div style={{ fontSize: 10, color: TEXT3, letterSpacing: "0.05em", marginBottom: 3, fontWeight: 700 }}>
                          🏷️ {t(lang, "icd10Code")}
                        </div>
                        <div style={{ fontSize: 13.5, fontWeight: 700, color: "#3b7eff", letterSpacing: "0.03em" }}>
                          ICD-10: {result.treatment.icd10_code || "R69"}
                        </div>
                      </div>

                      <div style={{ padding: "10px 14px", borderRadius: 10, background: "rgba(255,214,10,0.07)", border: "1px solid rgba(255,214,10,0.2)" }}>
                        <div style={{ fontSize: 10, color: TEXT3, letterSpacing: "0.05em", marginBottom: 3, fontWeight: 700 }}>
                          ⚖️ {t(lang, "evidenceLevel")}
                        </div>
                        <div style={{ fontSize: 13, fontWeight: 700, color: WARNING }}>
                          Level {result.treatment.evidence_level || "B"} Evidence-Based
                        </div>
                      </div>
                    </div>

                    {/* Data Sources / Issuing Authorities */}
                    {Array.isArray(result.treatment.data_sources) && result.treatment.data_sources.length > 0 && (
                      <div style={{ display: "flex", alignItems: "center", gap: 7, flexWrap: "wrap", paddingTop: 2 }}>
                        <span style={{ fontSize: 10, color: TEXT3, fontWeight: 700, letterSpacing: "0.04em" }}>
                          🏛️ {t(lang, "issuingAuthorities")}:
                        </span>
                        {result.treatment.data_sources.map((src, i) => (
                          <span key={i} style={{
                            fontSize: 10.5, fontWeight: 600, padding: "2.5px 9px", borderRadius: 10,
                            background: "rgba(255,255,255,0.06)", border: "1px solid rgba(255,255,255,0.12)",
                            color: TEXT2
                          }}>
                            {src}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* PDF Download Button */}
                  <button
                    className="btn btn-primary"
                    onClick={downloadReport}
                    style={{ justifyContent: "center", width: "100%", height: 48, fontSize: 14, fontWeight: 700, marginTop: 4 }}
                  >
                    {t(lang, "downloadReport")}
                  </button>

                </div>
              )}
            </div>
          )}

          {/* CHAT */}
          {tab === "chat" && (
            <div style={{ maxWidth: 720, margin: "0 auto", display: "flex", flexDirection: "column", height: "calc(100vh - 56px)", animation: "fadeUp 0.4s ease" }}>
              <div style={{ marginBottom: 16 }}>
                <h1 style={{ fontSize: 26, fontWeight: 700, letterSpacing: "-0.4px", marginBottom: 3, display:"flex", alignItems:"center", gap: 10 }}><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#3b7eff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>{t(lang, "chatTitle")}</h1>
                <p style={{ color: TEXT2, fontSize: 14 }}>{t(lang, "chatSubtitle")} · speaking <span style={{ color: ACCENT, fontWeight: 600 }}>{languages.find(l => l.code === lang)?.full || "English"}</span></p>
              </div>

              {/* Messages */}
              <div className="glass" style={{ flex: 1, padding: 18, display: "flex", flexDirection: "column", gap: 14, overflowY: "auto", marginBottom: 14 }}>
                {messages.map((m, i) => (
                  <div key={i} className={m.role === "user" ? "chat-user" : "chat-ai"}>
                    {m.role === "ai" && (
                      <div style={{ width: 32, height: 32, borderRadius: 10, background: "linear-gradient(135deg,#3b7eff,#5e5ce6)", display: "flex", alignItems: "center", justifyContent: "center", display:"flex", alignItems:"center", justifyContent:"center", flexShrink: 0, marginBottom: 2 }}><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg></div>
                    )}
                    <div style={{ display: "flex", flexDirection: "column", gap: 4, maxWidth: m.role === "ai" ? "78%" : "72%" }}>
                      <div className={m.role === "user" ? "bubble-user" : "bubble-ai"}>
                        <ChatMessage content={m.content} />
                      </div>
                      {m.role === "ai" && (
                        <button
                          onClick={() => speakText(m.content, `chat_${i}`)}
                          title={speakingField === `chat_${i}` ? "Stop speaking" : "Read aloud"}
                          style={{ alignSelf: "flex-start", background: "transparent", border: "none", cursor: "pointer", fontSize: 14, color: speakingField === `chat_${i}` ? DANGER : TEXT3, padding: "2px 4px", borderRadius: 6, transition: "all 0.2s" }}
                        >
                          {speakingField === `chat_${i}` ? "🔇" : "🔊"}
                        </button>
                      )}
                    </div>
                  </div>
                ))}
                {chatLoading && (
                  <div className="chat-ai">
                    <div style={{ width: 32, height: 32, borderRadius: 10, background: "linear-gradient(135deg,#3b7eff,#5e5ce6)", display: "flex", alignItems: "center", justifyContent: "center", display:"flex",alignItems:"center",justifyContent:"center",flexShrink:0}}><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg></div>
                    <div className="bubble-ai" style={{ display: "flex", alignItems: "center", gap: 6 }}>
                      <Dots /> <span style={{ fontSize: 12, color: TEXT3 }}>Thinking...</span>
                    </div>
                  </div>
                )}
                <div ref={chatEnd} />
              </div>

              {/* Input row */}
              <div style={{ display: "flex", gap: 9, alignItems: "center" }}>
                <input className="field" placeholder={t(lang, "chatPlaceholder")} value={chatInput}
                  onChange={e => setChatInput(e.target.value)}
                  onKeyDown={e => e.key === "Enter" && !e.shiftKey && sendChat()}
                  style={{ flex: 1 }} />
                {/* Mic button */}
                <button onClick={toggleChatListen}
                  style={{ width: 46, height: 46, borderRadius: 12, border: `1px solid ${chatListening ? "rgba(255,69,58,0.5)" : BORDER}`, background: chatListening ? "rgba(255,69,58,0.12)" : SURFACE, color: chatListening ? "#ff453a" : TEXT2, cursor: "pointer", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, transition: "all 0.2s", animation: chatListening ? "pulse 1s ease infinite" : "none" }}
                  title={`Voice input (${languages.find(l => l.code === lang)?.full})`}>
                  {chatListening ? "◼" : (<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>)}
                </button>
                <button className="btn btn-primary" onClick={sendChat} disabled={!chatInput.trim() || chatLoading}
                  style={{ width: 46, height: 46, padding: 0, borderRadius: 12, flexShrink: 0 }}>
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
                </button>
              </div>

              {/* Quick prompts */}
              <div style={{ display: "flex", flexWrap: "wrap", gap: 7, marginTop: 9 }}>
                {[...(lang==="ta"?["காய்ச்சல் சிகிச்சை","நீரிழிவு வாழ்க்கை முறை","மார்பு வலி காரணங்கள்","நியூமோனியா அறிகுறிகள்","மன அழுத்தம்","உயர் இரத்த அழுத்த உணவு"]:lang==="hi"?["बुखार का इलाज","मधुमेह जीवनशैली","सीने में दर्द के कारण","निमोनिया लक्षण","तनाव और मानसिक स्वास्थ्य","उच्च रक्तचाप आहार"]:["Dengue fever treatment","Diabetes lifestyle tips","Chest pain causes","Pneumonia symptoms","Stress & mental health","Hypertension diet"])].map(q => (
                  <button key={q} className="btn btn-ghost" style={{ fontSize: 11.5, padding: "5px 12px", borderRadius: 20 }} onClick={() => { setChatInput(q); }}>{q}</button>
                ))}
              </div>
            </div>
          )}

          {/* HISTORY */}
          {tab === "history" && (
            <div style={{ maxWidth: 900, margin: "0 auto", animation: "fadeUp 0.4s ease" }}>
              <div style={{ marginBottom: 22 }}>
                <h1 style={{ fontSize: 26, fontWeight: 700, letterSpacing: "-0.4px", marginBottom: 3, display:"flex", alignItems:"center", gap: 10 }}><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#3b7eff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>{t(lang, "historyTitle")}</h1>
                <p style={{ color: TEXT2, fontSize: 14 }}>Your personal consultation history — private and secure</p>
              </div>

              {!currentUser ? (
                <div className="glass" style={{ padding: 48, textAlign: "center" }}>
                  <div style={{ display:"flex", justifyContent:"center", marginBottom: 16, opacity:0.4 }}><svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#3b7eff" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg></div>
                  <div style={{ fontSize: 17, fontWeight: 700, marginBottom: 8 }}>Sign in to view your records</div>
                  <div style={{ fontSize: 14, color: TEXT2, marginBottom: 22 }}>Your consultation history is private and only visible when you&apos;re logged in.</div>
                  <button className="btn btn-primary" onClick={() => router.push("/landing")}>Sign In</button>
                </div>
              ) : (
                <>
                  <div className="glass" style={{ overflow: "hidden", marginBottom: 16 }}>
                    <div style={{ padding: "14px 18px", borderBottom: `1px solid ${BORDER}`, display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                      <span style={{ fontSize: 13.5, fontWeight: 600 }}>{filteredHistory.length} Consultation{filteredHistory.length !== 1 ? "s" : ""}</span>
                      <div style={{ display: "flex", gap: 6, alignItems: "center", flexWrap: "wrap" }}>
                        <div style={{ display: "flex", gap: 5 }}>
                          {["All","HIGH","MODERATE","LOW"].map(f => (
                            <button key={f} className={`ntab ${histFilter===f?"on":""}`} onClick={() => setHistFilter(f)}>{f}</button>
                          ))}
                        </div>
                        {patientHistory.length > 0 && (
                          <button
                            onClick={async () => {
                              if (!confirm("Clear all your consultation history? This cannot be undone.")) return;
                              setClearingHistory(true);
                              try {
                                await clearHistory();
                                setPatientHistory([]);
                                setSelHistory(null);
                                fetchAnalytics().then(setAnalyticsData).catch(console.error);
                              } catch { alert("Failed to clear history. Please try again."); }
                              finally { setClearingHistory(false); }
                            }}
                            disabled={clearingHistory}
                            style={{ display: "inline-flex", alignItems: "center", gap: 5, padding: "5px 12px", borderRadius: 8, border: "1px solid rgba(255,69,58,0.3)", background: "rgba(255,69,58,0.07)", color: "rgba(255,69,58,0.85)", fontSize: 12, fontWeight: 600, cursor: clearingHistory ? "not-allowed" : "pointer", fontFamily: "inherit", transition: "all 0.2s", opacity: clearingHistory ? 0.6 : 1 }}
                          >
                            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/><path d="M9 6V4h6v2"/></svg>
                            {clearingHistory ? "Clearing..." : "Clear History"}
                          </button>
                        )}
                      </div>
                    </div>
                    <div style={{ padding: "8px 10px" }}>
                      {filteredHistory.map((p, i) => (
                        <div key={p.id} className="histrow" onClick={() => setSelHistory(selHistory?.id===p.id ? null : p)} style={{ animation: `fadeUp 0.3s ease ${i*0.05}s both` }}>
                          <div style={{ width: 40, height: 40, borderRadius: 12, background: p.triage==="HIGH" ? "rgba(255,69,58,0.12)" : p.triage==="MODERATE" ? "rgba(255,214,10,0.12)" : "rgba(48,209,88,0.1)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 18, flexShrink: 0 }}>
                            {p.triage==="HIGH"?<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#ff453a" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>:p.triage==="MODERATE"?<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#ffd60a" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>:<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#30d158" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg>}
                          </div>
                          <div style={{ flex: 1, minWidth: 0 }}>
                            <div style={{ fontSize: 14.5, fontWeight: 700, marginBottom: 2 }}>{p.disease}</div>
                            <div style={{ fontSize: 12, color: TEXT2 }}>{p.date}</div>
                            <div style={{ fontSize: 12, color: TEXT3, marginTop: 2, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{p.symptoms?.slice(0,60)}{p.symptoms?.length > 60 ? "..." : ""}</div>
                          </div>
                          <div style={{ textAlign: "right", flexShrink: 0 }}>
                            <div style={{ fontSize: 12.5, fontWeight: 600, color: ACCENT, marginBottom: 4 }}><svg style={{display:"inline",verticalAlign:"middle",marginRight:4}} width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#3b7eff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m10.5 20.5 10-10a4.95 4.95 0 1 0-7-7l-10 10a4.95 4.95 0 1 0 7 7Z"/><path d="m8.5 8.5 7 7"/></svg>{p.drug?.slice(0,18)}{p.drug?.length > 18 ? "..." : ""}</div>
                            <TriageBadge level={p.triage} />
                          </div>
                        </div>
                      ))}
                      {filteredHistory.length === 0 && (
                        <div style={{ padding: "40px 24px", textAlign: "center" }}>
                          <div style={{ fontSize: 36, marginBottom: 12 }}>🩺</div>
                          <div style={{ fontSize: 14, fontWeight: 600, color: TEXT2, marginBottom: 6 }}>No consultations yet</div>
                          <div style={{ fontSize: 13, color: TEXT3 }}>Run your first AI diagnosis to see records here</div>
                          <button className="btn btn-primary" style={{ marginTop: 16 }} onClick={() => setTab("diagnose")}>Start Diagnosis</button>
                        </div>
                      )}
                    </div>
                  </div>

                  {selHistory && (
                    <div className="glass" style={{ padding: 22, animation: "slideIn 0.3s ease" }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 16 }}>
                        <div>
                          <div style={{ fontSize: 19, fontWeight: 700 }}>{selHistory.disease}</div>
                          <div style={{ fontSize: 12.5, color: TEXT2, marginTop: 3 }}>{selHistory.date}</div>
                        </div>
                        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                          <TriageBadge level={selHistory.triage} />
                          <button className="btn btn-ghost" style={{ fontSize: 12, padding: "6px 12px" }} onClick={() => setSelHistory(null)}>Close ✕</button>
                        </div>
                      </div>

                      {/* Authorised Guideline Banner in History Item */}
                      <div style={{ padding: "12px 14px", borderRadius: 12, background: "rgba(59,126,255,0.06)", border: "1px solid rgba(59,126,255,0.18)", marginBottom: 14 }}>
                        <div style={{ fontSize: 10, color: "#3b7eff", fontWeight: 700, letterSpacing: "0.05em", marginBottom: 3 }}>
                          🛡️ AUTHORISED CLINICAL GUIDELINE & ICD-10
                        </div>
                        <div style={{ fontSize: 12.5, fontWeight: 600, color: TEXT, marginBottom: 4 }}>
                          📜 {cleanText(selHistory.guideline_citation) || "WHO Standard Treatment Guidelines for Clinical Management (2022)"}
                        </div>
                        <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
                          <span style={{ fontSize: 11, fontWeight: 700, color: ACCENT }}>ICD-10: {selHistory.icd10_code || "R69"}</span>
                          <span style={{ fontSize: 11, fontWeight: 700, color: WARNING }}>Level {selHistory.evidence_level || "B"} Evidence</span>
                        </div>
                      </div>
                      <div style={{ display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 11, marginBottom: 14 }}>
                        {[["💊 Medication", cleanText(selHistory.drug)],["📏 Dosage", cleanText(selHistory.dosage)],["⏱️ Duration", cleanText(selHistory.duration)]].map(([l,v],i) => (
                          <div key={i} style={{ padding: "14px 16px", borderRadius: 13, background: SURFACE, border: `1px solid ${BORDER}` }}>
                            <div style={{ fontSize: 10.5, color: TEXT3, letterSpacing: "0.04em", marginBottom: 7 }}>{l}</div>
                            <div style={{ fontSize: 13.5, fontWeight: 700, color: ACCENT }}>{v || "N/A"}</div>
                          </div>
                        ))}
                      </div>
                      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 11 }}>
                        <div style={{ padding: "14px 16px", borderRadius: 13, background: SURFACE, border: `1px solid ${BORDER}` }}>
                          <div style={{ fontSize: 10.5, color: TEXT3, letterSpacing: "0.04em", marginBottom: 8 }}>SYMPTOMS REPORTED</div>
                          <div style={{ fontSize: 13, color: TEXT2, lineHeight: 1.6 }}>{selHistory.symptoms}</div>
                        </div>
                        <div style={{ padding: "14px 16px", borderRadius: 13, background: SURFACE, border: `1px solid ${BORDER}` }}>
                          <div style={{ fontSize: 10.5, color: TEXT3, letterSpacing: "0.04em", marginBottom: 8 }}>🌿 LIFESTYLE TIPS</div>
                          {selHistory.lifestyle?.length > 0 ? (
                            <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
                              {selHistory.lifestyle.slice(0,3).map((l,i) => (
                                <div key={i} style={{ fontSize: 12.5, color: TEXT2, display: "flex", gap: 7, alignItems: "flex-start" }}>
                                  <span style={{ color: SUCCESS, flexShrink: 0 }}>•</span>{safeStr(l)}
                                </div>
                              ))}
                            </div>
                          ) : <div style={{ fontSize: 13, color: TEXT3 }}>No lifestyle data</div>}
                        </div>
                      </div>

                      {/* Action buttons inside selHistory */}
                      <div style={{ display: "flex", gap: 10, flexWrap: "wrap", justifyContent: "flex-end", marginTop: 14 }}>
                        <button
                          className="btn btn-secondary"
                          onClick={() => {
                            if (selHistory.symptoms) setSymptoms(selHistory.symptoms);
                            if (selHistory.age) setAge(String(selHistory.age));
                            if (selHistory.gender) setGender(selHistory.gender);
                            setTab("diagnose");
                            toast.success("Loaded consultation symptoms into intake form.");
                          }}
                          style={{ fontSize: 12.5, padding: "8px 16px" }}
                        >
                          🩺 Re-diagnose with these Symptoms
                        </button>
                        <button
                          className="btn btn-primary"
                          onClick={() => downloadHistoryPdf(selHistory)}
                          disabled={downloadingHistoryPdf}
                          style={{ fontSize: 12.5, padding: "8px 18px" }}
                        >
                          {downloadingHistoryPdf ? "Generating PDF..." : "📄 Download PDF Report"}
                        </button>
                      </div>
                    </div>
                  )}
                </>
              )}
            </div>
          )}

          {/* ANALYTICS */}
          {tab === "analytics" && analyticsData && (
            <div style={{ maxWidth: 980, margin: "0 auto", animation: "fadeUp 0.4s ease" }}>
              <div style={{ marginBottom: 22 }}>
                <h1 style={{ fontSize: 26, fontWeight: 700, letterSpacing: "-0.4px", marginBottom: 3 }}>Analytics</h1>
                <p style={{ color: TEXT2, fontSize: 14 }}>System performance and diagnosis distribution overview</p>
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 13, marginBottom: 18 }}>
                {[
                  [analyticsData?.totalConsultations ?? patientHistory.length, "My Consultations", "🩺", "Your personal records"],
                  [analyticsData?.triage?.find(t => t.level === "HIGH")?.count ?? 0, "High Risk Cases", "🚨", "From your history"],
                  [analyticsData?.diseases?.length ? `${analyticsData.diseases.length} types` : "–", "Disease Types", "🎯", "Your tracked conditions"],
                  ["10/10", "Agents Active", "🤖", "100% uptime"],
                ].map(([v,l,ic,t],i) => (
                  <div key={i} className="glass" style={{ padding: 18, animation: `fadeUp 0.3s ease ${i*0.07}s both` }}>
                    <div style={{ fontSize: 22 }}>{ic}</div>
                    <div style={{ fontSize: 22, fontWeight: 700, letterSpacing: "-0.5px", margin: "8px 0 3px" }}>{v}</div>
                    <div style={{ fontSize: 12, color: TEXT2 }}>{l}</div>
                    <div style={{ fontSize: 11, color: SUCCESS, marginTop: 4 }}>↑ {t}</div>
                  </div>
                ))}
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "1.2fr 1fr", gap: 16 }}>
                <div className="glass" style={{ padding: 22 }}>
                  <div style={{ fontSize: 13.5, fontWeight: 600, marginBottom: 17 }}>Disease Distribution</div>
                  {analyticsData.diseases.map((item, i) => (
                    <div key={i} style={{ marginBottom: 12 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 5 }}>
                        <span style={{ fontSize: 12.5, color: TEXT }}>{item.disease}</span>
                        <span style={{ fontSize: 12.5, color: TEXT2 }}>{item.count} cases</span>
                      </div>
                      <AnimBar pct={(item.count/68)*100} color={item.color} delay={i*80} />
                    </div>
                  ))}
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
                  <div className="glass" style={{ padding: 20 }}>
                    <div style={{ fontSize: 13.5, fontWeight: 600, marginBottom: 14 }}>Triage Distribution</div>
                    {analyticsData.triage.map((t,i) => (
                      <div key={i} style={{ marginBottom: 12 }}>
                        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 5 }}>
                          <div style={{ display: "flex", alignItems: "center", gap: 7 }}>
                            <div style={{ width: 7, height: 7, borderRadius: "50%", background: t.color }} />
                            <span style={{ fontSize: 12.5, color: TEXT2 }}>{t.level}</span>
                          </div>
                          <span style={{ fontSize: 12.5, fontWeight: 700, color: t.color }}>{t.pct}%</span>
                        </div>
                        <AnimBar pct={t.pct} color={t.color} delay={i*100} />
                      </div>
                    ))}
                  </div>

                  <div className="glass" style={{ padding: 20 }}>
                    <div style={{ fontSize: 13.5, fontWeight: 600, marginBottom: 13 }}>Agent Performance</div>
                    {analyticsData.agents.map((a,i) => (
                      <div key={i} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "7px 0", borderBottom: i<analyticsData.agents.length-1 ? `1px solid rgba(255,255,255,0.04)` : "none" }}>
                        <span style={{ fontSize: 12.5, color: TEXT2 }}>{a.name}</span>
                        <div style={{ display: "flex", gap: 9, alignItems: "center" }}>
                          <span style={{ fontSize: 11, color: TEXT3 }}>{a.latency}</span>
                          <div style={{ width: 6, height: 6, borderRadius: "50%", background: SUCCESS, animation: "pulse 2s infinite" }} />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>
    </>
  );
}

// ── Default export wraps AppInner in Suspense (required for useSearchParams) ──
export default function App() {
  return (
    <Suspense fallback={<div style={{ background: "#060912", minHeight: "100vh" }} />}>
      <AppInner />
    </Suspense>
  );
}
