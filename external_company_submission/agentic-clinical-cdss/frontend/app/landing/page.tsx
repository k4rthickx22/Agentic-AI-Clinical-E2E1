"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useAuth } from "@/hooks/useAuth";
import { useLang } from "@/hooks/useLang";
import { LANG_LABELS, type Lang } from "@/lib/i18n";
import { News2Calculator } from "@/components/News2Calculator";

const AGENTS = [
  { n: "01", icon: "🧑‍⚕️", name: "Patient Agent", tag: "Symptom & Attribute Extraction" },
  { n: "02", icon: "🌲", name: "Triage Tree Agent", tag: "Clinical Plausibility Screening" },
  { n: "03", icon: "⚖️", name: "Diagnosis Supervisor", tag: "ML + LLaMA Fallback Ranking" },
  { n: "04", icon: "🛡️", name: "Safety Agent", tag: "Over-Diagnosis Filtering" },
  { n: "05", icon: "❓", name: "Question Agent", tag: "Adaptive Follow-Up Questions" },
  { n: "06", icon: "💊", name: "Drug Agent", tag: "Treatment Candidate Retrieval" },
  { n: "07", icon: "📊", name: "Risk Agent", tag: "Age & Comorbidity Adjustment" },
  { n: "08", icon: "🚨", name: "Severity Agent", tag: "Vitals-Aware Triage Score" },
  { n: "09", icon: "🧾", name: "Decision Agent", tag: "Treatment Plan Synthesis" },
  { n: "10", icon: "✅", name: "Contraindication Agent", tag: "Final Drug-Safety Validation" },
];

const FEATURES = [
  {
    icon: "🤖",
    title: "10-Agent Collaborative Pipeline",
    body: "Sequential multi-agent reasoning covering intake, triage, diagnosis, drug retrieval, risk adjustment, severity scoring, and final safety validation.",
  },
  {
    icon: "🧠",
    title: "Confidence-Gated LLaMA Fallback",
    body: "The local classifier handles most cases instantly; uncertain inputs (confidence below 35%) are escalated to a LLaMA 3.3-70B reasoning pass via Groq.",
  },
  {
    icon: "🛡️",
    title: "Deterministic Drug-Safety Rules",
    body: "Allergy conflicts, pediatric restrictions, and age/renal-risk dosing are enforced by hard-coded rules the language model cannot override.",
  },
  {
    icon: "🫀",
    title: "Live Vitals & NEWS2 Scoring",
    body: "Real-time physiological risk scoring using the published Royal College of Physicians NEWS2 early-warning table.",
  },
  {
    icon: "🌐",
    title: "Multilingual Voice & Reports",
    body: "Full consultation flow in English, Tamil (தமிழ்) and Hindi (हिन्दी), with downloadable PDF reports and voice summaries.",
  },
  {
    icon: "📈",
    title: "Analytics & Audit Trail",
    body: "Every consultation, safety block, and chatbot exchange is logged for the built-in analytics dashboard.",
  },
];

const STEPS = [
  { n: 1, title: "Describe Symptoms", body: "Type or speak your chief complaint in English, Tamil, or Hindi." },
  { n: 2, title: "Follow-Up Questions", body: "The Question Agent asks targeted clarifying questions when input is ambiguous." },
  { n: 3, title: "10-Agent Analysis", body: "The full pipeline screens red flags, checks allergies, and cross-references treatment guidelines." },
  { n: 4, title: "Complete Care Plan", body: "Receive a dosed treatment plan, lifestyle guidance, and a downloadable PDF report." },
];

const EXAMPLE_SCENARIOS = [
  {
    input: "\"Fever 104°F for 3 days, severe headache, light sensitivity\"",
    output: "Escalated to emergency review — hyperpyrexia + neurological red-flag keywords detected before treatment stage.",
  },
  {
    input: "\"Sore throat, fever, allergic to penicillin\"",
    output: "Penicillin-class drug candidates automatically rejected by the Contraindication Agent; alternative substituted.",
  },
  {
    input: "\"Runny nose and cough for 4 days\"",
    output: "Classified as Common Cold with high confidence; low severity score; standard home-care guidance returned.",
  },
];

export default function LandingPage() {
  const { user, logout } = useAuth();
  const router = useRouter();
  const { lang, setLang, t } = useLang();

  return (
    <div className="min-h-screen bg-background">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-border px-8 py-4">
        <div className="flex items-center gap-3">
          <span className="brand-gradient-bg flex h-9 w-9 items-center justify-center rounded-xl text-lg">🩺</span>
          <div className="flex items-center gap-1.5 text-lg font-extrabold">
            <span>Med</span>
            <span className="brand-gradient-text">AI</span>
            <span className="rounded bg-secondary px-1.5 py-0.5 text-[10px] font-bold text-secondary-foreground">
              {t("brand_badge")}
            </span>
          </div>
        </div>

        <nav className="hidden items-center gap-6 text-sm text-muted-foreground lg:flex">
          <a href="#agents" className="flex items-center gap-1.5 hover:text-foreground">
            📚 10-Agent Pipeline
          </a>
          <a href="#features" className="flex items-center gap-1.5 hover:text-foreground">
            ✅ Features
          </a>
          <a href="#vitals" className="flex items-center gap-1.5 hover:text-foreground">
            ▶ Interactive Demo
          </a>
          <a href="#scenarios" className="flex items-center gap-1.5 hover:text-foreground">
            💬 Reviews
          </a>
        </nav>

        <div className="flex items-center gap-4">
          <select
            value={lang}
            onChange={(e) => setLang(e.target.value as Lang)}
            className="h-8 rounded-md border border-input bg-card px-2 text-sm"
          >
            {(Object.keys(LANG_LABELS) as Lang[]).map((l) => (
              <option key={l} value={l}>
                {LANG_LABELS[l]}
              </option>
            ))}
          </select>
          {user ? (
            <>
              <span className="hidden text-sm text-muted-foreground md:inline">
                {t("hi_user")}, {user.name}
              </span>
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  logout();
                  router.push("/");
                }}
              >
                {t("sign_out")}
              </Button>
            </>
          ) : (
            <Link href="/">
              <Button variant="outline" size="sm">
                {t("landing_sign_in")}
              </Button>
            </Link>
          )}
          <Link href="/clinic">
            <Button size="sm" className="brand-gradient-bg text-white hover:opacity-90">
              Launch Clinic Free →
            </Button>
          </Link>
        </div>
      </header>

      {/* Hero */}
      <main className="mx-auto max-w-4xl px-8 py-20 text-center">
        <span className="mb-6 inline-flex items-center gap-2 rounded-full border border-border bg-secondary/50 px-4 py-1.5 text-sm">
          <span className="h-2 w-2 rounded-full bg-success" />
          {t("landing_badge")}
        </span>

        <h1 className="text-5xl font-extrabold leading-tight tracking-tight sm:text-6xl">
          <span className="block">{t("landing_title_1")}</span>
          <span className="brand-gradient-text block">{t("landing_title_2")}</span>
        </h1>

        <p className="mx-auto mt-6 max-w-2xl text-lg text-muted-foreground">{t("landing_subtitle")}</p>

        <div className="mt-10 flex flex-wrap items-center justify-center gap-3">
          <Link href="/clinic">
            <Button size="lg" className="brand-gradient-bg gap-2 text-white hover:opacity-90">
              💬 {t("landing_cta_start")}
            </Button>
          </Link>
          <Link href="/lifestyle">
            <Button size="lg" className="green-gradient-bg gap-2 text-white hover:opacity-90">
              🌿 Natural Healthy Lifestyle
            </Button>
          </Link>
          <a href="#vitals">
            <Button size="lg" variant="outline" className="gap-2">
              ▶ Live Vitals Demo
            </Button>
          </a>
        </div>

        <div className="mt-16 grid grid-cols-2 gap-4 sm:grid-cols-4">
          {[
            { label: "Mapped Disease Profiles", value: "50+" },
            { label: "Specialized Clinical Agents", value: "10" },
            { label: "Precision Treatment Duration", value: "2–3 Days" },
            { label: "Deterministic Safety Layer", value: "100%" },
          ].map((s) => (
            <div key={s.label} className="rounded-xl border border-border bg-card p-6">
              <p className="brand-gradient-text text-2xl font-extrabold sm:text-3xl">{s.value}</p>
              <p className="mt-1 text-xs text-muted-foreground sm:text-sm">{s.label}</p>
            </div>
          ))}
        </div>
      </main>

      {/* NEWS2 Vitals */}
      <section id="vitals" className="mx-auto max-w-4xl px-8 pb-20">
        <News2Calculator />
      </section>

      {/* 10-Agent pipeline */}
      <section id="agents" className="mx-auto max-w-5xl px-8 pb-20">
        <p className="mb-1 text-center text-xs font-bold uppercase tracking-wide text-primary">
          Autonomous Reasoning Architecture
        </p>
        <h2 className="text-center text-3xl font-extrabold tracking-tight">The 10-Agent Clinical Pipeline</h2>
        <p className="mx-auto mt-3 max-w-2xl text-center text-muted-foreground">
          Patient data is routed sequentially through ten specialized agents for clinical safety, evidence
          cross-referencing, and risk triage — never a single opaque model call.
        </p>
        <div className="mt-10 grid grid-cols-2 gap-4 sm:grid-cols-5">
          {AGENTS.map((a) => (
            <Card key={a.n}>
              <CardContent className="pt-5 text-center">
                <p className="text-xs font-bold text-muted-foreground">AGENT {a.n}</p>
                <p className="mt-1 text-2xl">{a.icon}</p>
                <p className="mt-2 text-sm font-semibold">{a.name}</p>
                <p className="mt-1 text-xs text-muted-foreground">{a.tag}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* Features */}
      <section id="features" className="mx-auto max-w-5xl px-8 pb-20">
        <p className="mb-1 text-center text-xs font-bold uppercase tracking-wide text-primary">
          Clinical Capabilities
        </p>
        <h2 className="text-center text-3xl font-extrabold tracking-tight">Built for Real Clinical Safety</h2>
        <div className="mt-10 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((f) => (
            <Card key={f.title}>
              <CardContent className="pt-5">
                <p className="text-2xl">{f.icon}</p>
                <p className="mt-2 font-semibold">{f.title}</p>
                <p className="mt-1 text-sm text-muted-foreground">{f.body}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section className="mx-auto max-w-4xl px-8 pb-20">
        <p className="mb-1 text-center text-xs font-bold uppercase tracking-wide text-primary">Patient Journey</p>
        <h2 className="text-center text-3xl font-extrabold tracking-tight">How It Works in 4 Steps</h2>
        <div className="mt-10 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {STEPS.map((s) => (
            <div key={s.n} className="rounded-xl border border-border bg-card p-5">
              <span className="brand-gradient-bg flex h-8 w-8 items-center justify-center rounded-full text-sm font-bold text-white">
                {s.n}
              </span>
              <p className="mt-3 font-semibold">{s.title}</p>
              <p className="mt-1 text-sm text-muted-foreground">{s.body}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Example scenarios (honest -- not fabricated testimonials) */}
      <section id="scenarios" className="mx-auto max-w-5xl px-8 pb-20">
        <p className="mb-1 text-center text-xs font-bold uppercase tracking-wide text-primary">
          Example Consultation Scenarios
        </p>
        <h2 className="text-center text-3xl font-extrabold tracking-tight">What the Pipeline Actually Does</h2>
        <p className="mx-auto mt-3 max-w-2xl text-center text-sm text-muted-foreground">
          Illustrative examples of how the agent pipeline responds to different inputs — not real patient
          testimonials.
        </p>
        <div className="mt-10 grid grid-cols-1 gap-4 sm:grid-cols-3">
          {EXAMPLE_SCENARIOS.map((s, i) => (
            <Card key={i}>
              <CardContent className="pt-5">
                <p className="text-sm italic text-muted-foreground">{s.input}</p>
                <p className="mt-3 text-sm">→ {s.output}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* Final CTA */}
      <section className="border-t border-border px-8 py-16 text-center">
        <p className="text-sm">🩺 Clinical AI Ready For Demonstration</p>
        <h2 className="mt-2 text-3xl font-extrabold tracking-tight">Ready for Your Clinical AI Consultation?</h2>
        <p className="mx-auto mt-3 max-w-xl text-muted-foreground">
          Research prototype for preliminary guidance only — available now in English, Tamil, and Hindi.
        </p>
        <Link href="/clinic">
          <Button size="lg" className="brand-gradient-bg mt-6 gap-2 text-white hover:opacity-90">
            Launch AI Doctor Now →
          </Button>
        </Link>
      </section>

      <footer className="border-t border-border px-8 py-6 text-center text-xs text-muted-foreground">
        MedAI 2.0 — Agentic AI Clinical Decision Support System. Research prototype, not a diagnostic device.
      </footer>
    </div>
  );
}
