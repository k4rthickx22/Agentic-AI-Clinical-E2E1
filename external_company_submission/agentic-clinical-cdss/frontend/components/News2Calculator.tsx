"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

interface Vitals {
  respRate: number;
  spo2: number;
  systolicBp: number;
  heartRate: number;
  tempF: number;
}

const DEFAULTS: Vitals = { respRate: 16, spo2: 98, systolicBp: 120, heartRate: 72, tempF: 98.6 };

function scoreRespRate(v: number): number {
  if (v <= 8) return 3;
  if (v <= 11) return 1;
  if (v <= 20) return 0;
  if (v <= 24) return 2;
  return 3;
}

function scoreSpo2(v: number): number {
  if (v <= 91) return 3;
  if (v <= 93) return 2;
  if (v <= 95) return 1;
  return 0;
}

function scoreSystolicBp(v: number): number {
  if (v <= 90) return 3;
  if (v <= 100) return 2;
  if (v <= 110) return 1;
  if (v <= 219) return 0;
  return 3;
}

function scoreHeartRate(v: number): number {
  if (v <= 40) return 3;
  if (v <= 50) return 1;
  if (v <= 90) return 0;
  if (v <= 110) return 1;
  if (v <= 130) return 2;
  return 3;
}

function scoreTemp(fahrenheit: number): number {
  const c = ((fahrenheit - 32) * 5) / 9;
  if (c <= 35.0) return 3;
  if (c <= 36.0) return 1;
  if (c <= 38.0) return 0;
  if (c <= 39.0) return 1;
  return 2;
}

interface Result {
  total: number;
  band: "NORMAL" | "LOW" | "MEDIUM" | "HIGH";
  parts: { label: string; value: string; points: number }[];
}

function calculateNews2(v: Vitals): Result {
  const parts = [
    { label: "Respiratory rate", value: `${v.respRate}/min`, points: scoreRespRate(v.respRate) },
    { label: "SpO2", value: `${v.spo2}%`, points: scoreSpo2(v.spo2) },
    { label: "Systolic BP", value: `${v.systolicBp} mmHg`, points: scoreSystolicBp(v.systolicBp) },
    { label: "Heart rate", value: `${v.heartRate} bpm`, points: scoreHeartRate(v.heartRate) },
    { label: "Temperature", value: `${v.tempF}°F`, points: scoreTemp(v.tempF) },
  ];
  const total = parts.reduce((s, p) => s + p.points, 0);
  const anyThree = parts.some((p) => p.points === 3);

  let band: Result["band"];
  if (total === 0) band = "NORMAL";
  else if (total >= 7) band = "HIGH";
  else if (total >= 5 || anyThree) band = "MEDIUM";
  else band = "LOW";

  return { total, band, parts };
}

const BAND_STYLES: Record<Result["band"], { text: string; bg: string; label: string; protocol: string }> = {
  NORMAL: {
    text: "text-success",
    bg: "bg-success/10 border-success/40",
    label: "NORMAL RISK",
    protocol: "Vital parameters within stable physiological baseline. Routine observation recommended.",
  },
  LOW: {
    text: "text-success",
    bg: "bg-success/10 border-success/40",
    label: "LOW RISK",
    protocol: "Continue routine ward-based monitoring; reassess per standard schedule.",
  },
  MEDIUM: {
    text: "text-warning",
    bg: "bg-warning/10 border-warning/40",
    label: "MEDIUM RISK",
    protocol: "Urgent review by a clinician recommended; increase monitoring frequency.",
  },
  HIGH: {
    text: "text-destructive",
    bg: "bg-destructive/10 border-destructive/40",
    label: "HIGH RISK",
    protocol: "Emergency clinical response indicated — continuous monitoring and immediate escalation recommended.",
  },
};

export function News2Calculator() {
  const [vitals, setVitals] = useState<Vitals>(DEFAULTS);
  const [result, setResult] = useState<Result | null>(null);

  function update<K extends keyof Vitals>(key: K, value: string) {
    const n = parseFloat(value);
    setVitals((v) => ({ ...v, [key]: isNaN(n) ? 0 : n }));
  }

  const styles = result ? BAND_STYLES[result.band] : null;

  return (
    <Card>
      <CardHeader>
        <CardTitle>🫀 Live Vitals & NEWS2 Risk Evaluator</CardTitle>
        <p className="text-sm text-muted-foreground">
          Royal College of Physicians NEWS2 scoring — real-time clinical escalation protocol
        </p>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-5">
          <div>
            <Label>BP Systolic</Label>
            <Input type="number" value={vitals.systolicBp} onChange={(e) => update("systolicBp", e.target.value)} />
          </div>
          <div>
            <Label>Heart Rate (bpm)</Label>
            <Input type="number" value={vitals.heartRate} onChange={(e) => update("heartRate", e.target.value)} />
          </div>
          <div>
            <Label>SpO2 (%)</Label>
            <Input type="number" value={vitals.spo2} onChange={(e) => update("spo2", e.target.value)} />
          </div>
          <div>
            <Label>Temp (°F)</Label>
            <Input type="number" step="0.1" value={vitals.tempF} onChange={(e) => update("tempF", e.target.value)} />
          </div>
          <div>
            <Label>Resp Rate (/min)</Label>
            <Input type="number" value={vitals.respRate} onChange={(e) => update("respRate", e.target.value)} />
          </div>
        </div>

        <Button className="mt-4 w-full" onClick={() => setResult(calculateNews2(vitals))}>
          ⚡ Calculate NEWS2 Risk Score
        </Button>

        {result && styles && (
          <div className={`mt-5 rounded-lg border p-4 ${styles.bg}`}>
            <div className="flex items-center justify-between">
              <p className="text-sm font-semibold text-muted-foreground">Physiological Early Warning Evaluation</p>
              <span className={`text-lg font-extrabold ${styles.text}`}>
                NEWS2 Score: {result.total} · {styles.label}
              </span>
            </div>
            <p className={`mt-2 text-sm ${styles.text}`}>🏥 {styles.protocol}</p>
            <div className="mt-3 grid grid-cols-2 gap-2 text-xs sm:grid-cols-5">
              {result.parts.map((p) => (
                <div key={p.label} className="rounded border border-border bg-card px-2 py-1.5">
                  <p className="text-muted-foreground">{p.label}</p>
                  <p className="font-semibold">
                    {p.value} {p.points > 0 && <span className="text-warning">(+{p.points})</span>}
                  </p>
                </div>
              ))}
            </div>
            <p className="mt-3 text-xs text-muted-foreground">
              Demonstration calculator using the published NEWS2 scoring table. Not a substitute for real clinical
              monitoring or professional assessment.
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
