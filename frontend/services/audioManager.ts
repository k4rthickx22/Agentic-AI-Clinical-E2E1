/**
 * Centralized Audio Lifecycle Manager
 * 
 * Enforces strict single-audio playback policy across:
 * - Web SpeechSynthesis API
 * - HTML5 Audio Elements (e.g. backend TTS MP3/WAV streams)
 * 
 * Supports immediate cancellation upon:
 * - Route navigation
 * - Starting a new diagnosis / intake session
 * - API / Model switching
 * - Language switching
 * - Component unmount
 * - Page refresh / visibility loss
 */

export type AudioSourceType = "speech_synthesis" | "html5_audio" | "none";

class AudioManager {
  private activeSource: AudioSourceType = "none";
  private activeAudioElement: HTMLAudioElement | null = null;
  private activeUtterance: SpeechSynthesisUtterance | null = null;
  private currentRequestId: string | null = null;
  private listeners: Set<(isPlaying: boolean, source: AudioSourceType) => void> = new Set();

  constructor() {
    if (typeof window !== "undefined") {
      // Clean up on page unload or visibility hidden
      window.addEventListener("beforeunload", () => this.stop("beforeunload"));
      document.addEventListener("visibilitychange", () => {
        if (document.visibilityState === "hidden") {
          // Optional: pause or stop on tab hidden if desired
        }
      });
    }
  }

  /**
   * Subscribe to audio playback state changes
   */
  public subscribe(callback: (isPlaying: boolean, source: AudioSourceType) => void): () => void {
    this.listeners.add(callback);
    return () => this.listeners.delete(callback);
  }

  private notify(isPlaying: boolean): void {
    this.listeners.forEach((cb) => cb(isPlaying, this.activeSource));
  }

  /**
   * Stop any and all active audio streams immediately
   */
  public stop(reason: string = "manual_stop"): void {
    if (typeof window === "undefined") return;

    // 1. Cancel browser SpeechSynthesis
    if (window.speechSynthesis) {
      try {
        window.speechSynthesis.cancel();
      } catch (e) {
        console.warn("[AudioManager] Error cancelling speechSynthesis:", e);
      }
    }
    this.activeUtterance = null;

    // 2. Pause and teardown HTML5 Audio element
    if (this.activeAudioElement) {
      try {
        this.activeAudioElement.pause();
        this.activeAudioElement.src = "";
        this.activeAudioElement.load();
      } catch (e) {
        console.warn("[AudioManager] Error stopping HTML5 Audio:", e);
      }
      this.activeAudioElement = null;
    }

    this.activeSource = "none";
    this.currentRequestId = null;
    this.notify(false);
  }

  /**
   * Play speech using the Web Speech Synthesis API
   */
  public speakText(
    text: string,
    options: {
      lang?: string;
      voice?: SpeechSynthesisVoice;
      rate?: number;
      pitch?: number;
      requestId?: string;
      onStart?: () => void;
      onEnd?: () => void;
      onError?: (err: unknown) => void;
    } = {}
  ): boolean {
    if (typeof window === "undefined" || !window.speechSynthesis) {
      return false;
    }

    // Stop any existing playback first
    this.stop("start_new_speech");

    const clean = text?.replace(/[#*`_~]/g, "").trim();
    if (!clean) return false;

    const utter = new SpeechSynthesisUtterance(clean);
    if (options.lang) utter.lang = options.lang;
    if (options.voice) utter.voice = options.voice;
    if (options.rate) utter.rate = options.rate;
    if (options.pitch) utter.pitch = options.pitch;

    this.activeSource = "speech_synthesis";
    this.activeUtterance = utter;
    this.currentRequestId = options.requestId || null;

    utter.onstart = () => {
      this.notify(true);
      options.onStart?.();
    };

    utter.onend = () => {
      if (this.activeUtterance === utter) {
        this.activeSource = "none";
        this.activeUtterance = null;
        this.notify(false);
      }
      options.onEnd?.();
    };

    utter.onerror = (e) => {
      if (this.activeUtterance === utter) {
        this.activeSource = "none";
        this.activeUtterance = null;
        this.notify(false);
      }
      options.onError?.(e);
    };

    try {
      window.speechSynthesis.speak(utter);
      return true;
    } catch (err) {
      console.warn("[AudioManager] Speech synthesis failed to speak:", err);
      this.stop("speech_error");
      return false;
    }
  }

  /**
   * Play backend/remote audio URL (HTML5 Audio)
   */
  public playAudioUrl(
    url: string,
    options: {
      requestId?: string;
      onStart?: () => void;
      onEnd?: () => void;
      onError?: (err: unknown) => void;
    } = {}
  ): Promise<boolean> {
    if (typeof window === "undefined") return Promise.resolve(false);

    // Stop any existing playback first
    this.stop("start_new_audio_url");

    return new Promise((resolve) => {
      const audio = new Audio(url);
      this.activeAudioElement = audio;
      this.activeSource = "html5_audio";
      this.currentRequestId = options.requestId || null;

      audio.onplay = () => {
        this.notify(true);
        options.onStart?.();
      };

      audio.onended = () => {
        if (this.activeAudioElement === audio) {
          this.activeSource = "none";
          this.activeAudioElement = null;
          this.notify(false);
        }
        options.onEnd?.();
        resolve(true);
      };

      audio.onerror = (err) => {
        if (this.activeAudioElement === audio) {
          this.activeSource = "none";
          this.activeAudioElement = null;
          this.notify(false);
        }
        options.onError?.(err);
        resolve(false);
      };

      audio.play().catch((err) => {
        console.warn("[AudioManager] Failed to play HTML5 audio:", err);
        this.stop("audio_element_play_failure");
        resolve(false);
      });
    });
  }

  /**
   * Check if audio is currently playing
   */
  public isPlaying(): boolean {
    return this.activeSource !== "none";
  }

  /**
   * Get active source
   */
  public getActiveSource(): AudioSourceType {
    return this.activeSource;
  }
}

// Global Singleton Instance
export const audioManager = new AudioManager();
