"use client";

import { useCallback, useRef, useState } from "react";

// Minimal shape of the non-standard SpeechRecognition API (webkit-prefixed
// in Chrome/Edge). Not in TypeScript's DOM lib by default.
interface SpeechRecognitionResultLike {
  transcript: string;
}
interface SpeechRecognitionEventLike extends Event {
  results: { [i: number]: { [j: number]: SpeechRecognitionResultLike; isFinal: boolean }; length: number };
}
interface SpeechRecognitionLike extends EventTarget {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  start: () => void;
  stop: () => void;
  onresult: ((ev: SpeechRecognitionEventLike) => void) | null;
  onerror: ((ev: Event) => void) | null;
  onend: (() => void) | null;
}

const LANG_CODES: Record<string, string> = { en: "en-IN", ta: "ta-IN", hi: "hi-IN" };

export function useSpeechToText(
  lang: "en" | "ta" | "hi",
  onResult: (text: string) => void,
  onDone?: (hadResult: boolean) => void
) {
  const [listening, setListening] = useState(false);
  const [supported, setSupported] = useState(true);
  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);
  const gotResultRef = useRef(false);

  const start = useCallback(() => {
    const w = window as unknown as {
      SpeechRecognition?: new () => SpeechRecognitionLike;
      webkitSpeechRecognition?: new () => SpeechRecognitionLike;
    };
    const Ctor = w.SpeechRecognition || w.webkitSpeechRecognition;
    if (!Ctor) {
      setSupported(false);
      return;
    }

    const recognition = new Ctor();
    recognition.lang = LANG_CODES[lang] || "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;

    gotResultRef.current = false;

    recognition.onresult = (ev) => {
      const last = ev.results[ev.results.length - 1];
      const text = last?.[0]?.transcript;
      if (text) {
        gotResultRef.current = true;
        onResult(text);
      }
    };
    recognition.onerror = () => setListening(false);
    recognition.onend = () => {
      setListening(false);
      onDone?.(gotResultRef.current);
    };

    recognitionRef.current = recognition;
    setListening(true);
    recognition.start();
  }, [lang, onResult, onDone]);

  const stop = useCallback(() => {
    recognitionRef.current?.stop();
    setListening(false);
  }, []);

  return { listening, supported, start, stop };
}
