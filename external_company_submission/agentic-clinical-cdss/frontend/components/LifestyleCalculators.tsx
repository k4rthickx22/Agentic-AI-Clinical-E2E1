"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

function bmiCategory(bmi: number): { label: string; color: string } {
  if (bmi < 18.5) return { label: "Underweight", color: "text-warning" };
  if (bmi < 25) return { label: "Normal weight", color: "text-success" };
  if (bmi < 30) return { label: "Overweight", color: "text-warning" };
  return { label: "Obese", color: "text-destructive" };
}

export function BmiCalculator() {
  const [weight, setWeight] = useState("70");
  const [height, setHeight] = useState("170");
  const [result, setResult] = useState<{ bmi: number; category: string; color: string } | null>(null);

  function calculate() {
    const w = parseFloat(weight);
    const hCm = parseFloat(height);
    if (!w || !hCm) return;
    const hM = hCm / 100;
    const bmi = w / (hM * hM);
    const cat = bmiCategory(bmi);
    setResult({ bmi: Math.round(bmi * 10) / 10, category: cat.label, color: cat.color });
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>⚖️ BMI Calculator</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <Label>Weight (kg)</Label>
            <Input type="number" value={weight} onChange={(e) => setWeight(e.target.value)} />
          </div>
          <div>
            <Label>Height (cm)</Label>
            <Input type="number" value={height} onChange={(e) => setHeight(e.target.value)} />
          </div>
        </div>
        <Button className="mt-4 w-full" onClick={calculate}>
          Calculate BMI
        </Button>
        {result && (
          <div className="mt-4 rounded-lg border border-border bg-secondary p-4 text-center">
            <p className="text-2xl font-extrabold">{result.bmi}</p>
            <p className={`text-sm font-semibold ${result.color}`}>{result.category}</p>
            <p className="mt-2 text-xs text-muted-foreground">
              BMI is a general screening indicator, not a diagnosis. Muscle mass, age, and body composition
              affect its accuracy.
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

export function WaterIntakeCalculator() {
  const [weight, setWeight] = useState("70");
  const [activity, setActivity] = useState<"low" | "moderate" | "high">("moderate");
  const [result, setResult] = useState<number | null>(null);

  function calculate() {
    const w = parseFloat(weight);
    if (!w) return;
    const base = w * 0.033; // standard ~33ml per kg body weight
    const multiplier = activity === "low" ? 1 : activity === "moderate" ? 1.15 : 1.3;
    setResult(Math.round(base * multiplier * 10) / 10);
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>💧 Daily Water Intake Calculator</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <Label>Weight (kg)</Label>
            <Input type="number" value={weight} onChange={(e) => setWeight(e.target.value)} />
          </div>
          <div>
            <Label>Activity level</Label>
            <select
              value={activity}
              onChange={(e) => setActivity(e.target.value as "low" | "moderate" | "high")}
              className="h-9 w-full rounded-md border border-input bg-card px-3 text-sm shadow-sm"
            >
              <option value="low">Low (mostly sitting)</option>
              <option value="moderate">Moderate (some activity)</option>
              <option value="high">High (very active / exercise)</option>
            </select>
          </div>
        </div>
        <Button className="mt-4 w-full" onClick={calculate}>
          Calculate Water Intake
        </Button>
        {result !== null && (
          <div className="mt-4 rounded-lg border border-border bg-secondary p-4 text-center">
            <p className="text-2xl font-extrabold">{result} L / day</p>
            <p className="mt-2 text-xs text-muted-foreground">
              General estimate (~33ml/kg body weight, adjusted for activity). Individual needs vary with
              climate, health conditions, and pregnancy/breastfeeding status.
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
