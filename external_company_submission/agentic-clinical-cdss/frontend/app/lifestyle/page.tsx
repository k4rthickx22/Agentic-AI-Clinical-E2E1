"use client";

import { AppShell } from "@/components/AppShell";
import { Card, CardContent } from "@/components/ui/card";
import { BmiCalculator, WaterIntakeCalculator } from "@/components/LifestyleCalculators";

const CATEGORIES = [
  {
    icon: "🥗",
    title: "Diet & Nutrition",
    tips: [
      "Fill half your plate with vegetables at each meal",
      "Prefer whole grains (brown rice, millets) over refined ones",
      "Limit added sugar and fried snacks to occasional treats",
      "Include a protein source (dal, eggs, paneer, fish) at every meal",
      "Space meals evenly rather than skipping and overeating later",
    ],
  },
  {
    icon: "😴",
    title: "Sleep Hygiene",
    tips: [
      "Keep a consistent sleep and wake time, even on weekends",
      "Avoid screens for 30-60 minutes before bed",
      "Keep the bedroom cool, dark, and quiet",
      "Avoid caffeine after mid-afternoon",
      "If you can't sleep after 20 minutes, get up and do something calm rather than lying awake frustrated",
    ],
  },
  {
    icon: "🧘",
    title: "Stress & Mental Wellness",
    tips: [
      "Try 4-7-8 breathing: inhale 4s, hold 7s, exhale 8s, repeat 4 times",
      "Take short breaks during long work sessions",
      "Spend a few minutes outdoors in daylight each day",
      "Write down worries before bed to clear your mind",
      "Reach out to someone you trust if stress feels persistent",
    ],
  },
  {
    icon: "🏃",
    title: "Exercise & Movement",
    tips: [
      "Aim for at least 150 minutes of moderate activity per week",
      "Take short walking breaks every hour if you sit for long periods",
      "Include light stretching, especially for neck/back/shoulders",
      "Start slow if you're new to exercise; consistency beats intensity",
      "Choose stairs over elevators when practical",
    ],
  },
  {
    icon: "🌦️",
    title: "Seasonal Health",
    tips: [
      "Monsoon: avoid stagnant water exposure; watch for dengue/malaria symptoms",
      "Summer: stay hydrated, avoid peak-heat outdoor activity, wear light clothing",
      "Winter: maintain vitamin D through safe sun exposure; watch for dry-skin irritation",
      "During season changes, prioritize sleep and nutrition to support immunity",
    ],
  },
];

const HOME_REMEDIES = [
  { condition: "Common cold", remedy: "Ginger tea, steam inhalation, warm salt-water gargle" },
  { condition: "Mild indigestion", remedy: "Jeera (cumin) water, fennel seeds after meals" },
  { condition: "Tension headache", remedy: "Hydration, rest in a dark quiet room, gentle neck stretches" },
  { condition: "Mild sore throat", remedy: "Warm water with honey and lemon, salt-water gargle" },
];

export default function LifestylePage() {
  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-2xl font-bold tracking-tight">🌿 Natural Healthy Lifestyle</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          General wellness guidance — not a substitute for the diagnosis-specific treatment plan from the
          Symptom Checker, and not medical advice for an existing condition.
        </p>
      </div>

      <div className="mb-8 grid gap-4 sm:grid-cols-2">
        <BmiCalculator />
        <WaterIntakeCalculator />
      </div>

      <h2 className="mb-4 text-lg font-bold">Wellness Categories</h2>
      <div className="grid gap-4 sm:grid-cols-2">
        {CATEGORIES.map((c) => (
          <Card key={c.title}>
            <CardContent className="pt-5">
              <p className="text-lg font-semibold">
                {c.icon} {c.title}
              </p>
              <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-muted-foreground">
                {c.tips.map((tip, i) => (
                  <li key={i}>{tip}</li>
                ))}
              </ul>
            </CardContent>
          </Card>
        ))}
      </div>

      <h2 className="mb-4 mt-8 text-lg font-bold">Home Remedies for Minor Complaints</h2>
      <Card>
        <CardContent className="space-y-3 pt-5">
          {HOME_REMEDIES.map((r) => (
            <div key={r.condition} className="flex flex-col gap-1 border-b border-border pb-3 last:border-0 sm:flex-row sm:items-baseline sm:gap-3">
              <span className="w-40 flex-shrink-0 text-sm font-semibold">{r.condition}</span>
              <span className="text-sm text-muted-foreground">{r.remedy}</span>
            </div>
          ))}
          <p className="pt-2 text-xs text-muted-foreground">
            ⚠️ These are general wellness suggestions, not drug recommendations. For an actual medication
            recommendation with dosage and safety checks, use the Symptom Checker.
          </p>
        </CardContent>
      </Card>
    </AppShell>
  );
}
