"use client";

import { useCallback, useRef, useState } from "react";
import { Mic, Square } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { useLang } from "@/hooks/useLang";
import { useSpeechToText } from "@/hooks/useSpeechToText";
import type { ConsultPayload } from "@/lib/types";

interface Props {
  onSubmit: (payload: ConsultPayload) => void;
  loading: boolean;
}

const SCENARIOS = [
  { key: "scenario_acute_fever", icon: "🌡️", symptoms: "high fever with chills and body pain for 3 days" },
  { key: "scenario_cold_cough", icon: "🤧", symptoms: "runny nose, sore throat and persistent cough for 4 days" },
  { key: "scenario_body_pain", icon: "💥", symptoms: "severe muscle and joint pain all over the body since yesterday" },
  { key: "scenario_migraine", icon: "⚡", symptoms: "throbbing headache on one side with sensitivity to light" },
] as const;

const LISTENING_LANG_NAME: Record<string, string> = { en: "English", ta: "Tamil", hi: "Hindi" };

export function ConsultForm({ onSubmit, loading }: Props) {
  const { lang, t } = useLang();
  const [symptoms, setSymptoms] = useState("");
  const [age, setAge] = useState("");
  const [gender, setGender] = useState("");
  const [allergies, setAllergies] = useState("");
  const [conditions, setConditions] = useState("");
  const [currentMedications, setCurrentMedications] = useState("");
  const [patientName, setPatientName] = useState("");

  // Mirrors `symptoms` synchronously so the auto-submit-on-done handler
  // always sees the final transcribed text, even though React state
  // updates from the voice-result callback are asynchronous.
  const symptomsRef = useRef("");

  const buildPayload = useCallback(
    (finalSymptoms: string): ConsultPayload => ({
      patient_name: patientName.trim() || "Anonymous",
      symptoms: finalSymptoms.trim(),
      age: age ? parseInt(age, 10) : null,
      gender: gender || null,
      allergies: allergies.split(",").map((s) => s.trim()).filter(Boolean),
      conditions: conditions.split(",").map((s) => s.trim()).filter(Boolean),
      current_medications: currentMedications.split(",").map((s) => s.trim()).filter(Boolean),
      lang,
    }),
    [patientName, age, gender, allergies, conditions, currentMedications, lang]
  );

  const handleVoiceResult = useCallback((text: string) => {
    setSymptoms((prev) => {
      const next = prev.trim() ? `${prev.trim()} ${text}` : text;
      symptomsRef.current = next;
      return next;
    });
  }, []);

  const handleVoiceDone = useCallback(
    (hadResult: boolean) => {
      if (!hadResult) return;
      // "will auto-submit when done" -- run the assessment automatically
      // once speech recognition finishes, instead of requiring a
      // separate manual click.
      const finalText = symptomsRef.current;
      if (finalText.trim()) {
        onSubmit(buildPayload(finalText));
      }
    },
    [onSubmit, buildPayload]
  );

  const { listening, supported, start, stop } = useSpeechToText(lang, handleVoiceResult, handleVoiceDone);

  function handleSubmit() {
    if (!symptoms.trim()) return;
    onSubmit(buildPayload(symptoms));
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>{t("checker_title")}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div>
          <Label htmlFor="symptoms">{t("form_symptoms_label")}</Label>
          <div className="relative">
            <Textarea
              id="symptoms"
              placeholder={t("form_symptoms_placeholder")}
              value={symptoms}
              onChange={(e) => {
                setSymptoms(e.target.value);
                symptomsRef.current = e.target.value;
              }}
              className="pr-12"
            />
            {supported && !listening && (
              <button
                type="button"
                onClick={start}
                title="Speak your symptoms"
                className="absolute bottom-2 right-2 flex h-8 w-8 items-center justify-center rounded-full bg-secondary text-secondary-foreground hover:bg-secondary/80"
              >
                <Mic size={15} />
              </button>
            )}
            {listening && (
              <button
                type="button"
                onClick={stop}
                title="Stop listening"
                className="absolute bottom-2 right-2 flex h-8 w-8 items-center justify-center rounded-full bg-destructive text-destructive-foreground"
              >
                <Square size={13} fill="currentColor" />
              </button>
            )}
          </div>

          {listening && (
            <div className="mt-2 flex items-center gap-2 rounded-md border border-primary/40 bg-primary/10 px-3 py-2 text-xs text-primary">
              <span className="flex gap-0.5">
                <span className="h-3 w-0.5 animate-pulse bg-primary" style={{ animationDelay: "0ms" }} />
                <span className="h-4 w-0.5 animate-pulse bg-primary" style={{ animationDelay: "150ms" }} />
                <span className="h-2 w-0.5 animate-pulse bg-primary" style={{ animationDelay: "300ms" }} />
                <span className="h-4 w-0.5 animate-pulse bg-primary" style={{ animationDelay: "450ms" }} />
              </span>
              Listening in {LISTENING_LANG_NAME[lang]} — will auto-submit when done
            </div>
          )}
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <Label htmlFor="age">{t("form_age")}</Label>
            <Input id="age" type="number" value={age} onChange={(e) => setAge(e.target.value)} placeholder="30" />
          </div>
          <div>
            <Label htmlFor="gender">{t("form_gender")}</Label>
            <select
              id="gender"
              value={gender}
              onChange={(e) => setGender(e.target.value)}
              className="h-9 w-full rounded-md border border-input bg-card px-3 text-sm shadow-sm"
            >
              <option value="">{t("form_gender_unspecified")}</option>
              <option value="Male">{t("form_gender_male")}</option>
              <option value="Female">{t("form_gender_female")}</option>
              <option value="Other">{t("form_gender_other")}</option>
            </select>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <Label htmlFor="allergies">{t("form_allergies")}</Label>
            <Input id="allergies" value={allergies} onChange={(e) => setAllergies(e.target.value)} placeholder="penicillin" />
          </div>
          <div>
            <Label htmlFor="conditions">{t("form_conditions")}</Label>
            <Input
              id="conditions"
              value={conditions}
              onChange={(e) => setConditions(e.target.value)}
              placeholder="kidney disease"
            />
          </div>
        </div>

        <div>
          <Label htmlFor="currentMedications">{t("form_current_medications")}</Label>
          <Input
            id="currentMedications"
            value={currentMedications}
            onChange={(e) => setCurrentMedications(e.target.value)}
            placeholder="warfarin, metformin"
          />
        </div>

        <div>
          <Label htmlFor="patientName">{t("form_patient_name")}</Label>
          <Input id="patientName" value={patientName} onChange={(e) => setPatientName(e.target.value)} placeholder="Anonymous" />
        </div>

        <Button onClick={handleSubmit} disabled={loading || !symptoms.trim()}>
          {loading ? t("form_running") : t("form_run")}
        </Button>

        <div className="border-t border-border pt-4">
          <div className="mb-2 flex items-center justify-between">
            <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
              💡 {t("scenarios_title")}
            </p>
            <span className="text-xs text-muted-foreground">{t("scenarios_click_to_test")}</span>
          </div>
          <div className="grid grid-cols-2 gap-2">
            {SCENARIOS.map((s) => (
              <button
                key={s.key}
                type="button"
                onClick={() => {
                  setSymptoms(s.symptoms);
                  symptomsRef.current = s.symptoms;
                }}
                className="flex items-center gap-2 rounded-md border border-border bg-secondary/40 px-3 py-2 text-left text-sm hover:bg-secondary"
              >
                <span>{s.icon}</span>
                {t(s.key)}
              </button>
            ))}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
