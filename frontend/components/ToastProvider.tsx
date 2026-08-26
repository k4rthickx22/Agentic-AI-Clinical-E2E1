"use client";

import React, { createContext, useContext, useState, useCallback } from "react";

export type ToastType = "success" | "warning" | "error" | "info";

export interface ToastItem {
  id: string;
  type: ToastType;
  message: string;
  duration?: number;
}

interface ToastContextValue {
  showToast: (message: string, type?: ToastType, duration?: number) => void;
  success: (message: string) => void;
  warning: (message: string) => void;
  error: (message: string) => void;
  info: (message: string) => void;
}

const ToastContext = createContext<ToastContextValue | null>(null);

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [toasts, setToasts] = useState<ToastItem[]>([]);

  const removeToast = useCallback((id: string) => {
    setToasts((prev) => prev.filter((t) => t.id !== id));
  }, []);

  const showToast = useCallback(
    (message: string, type: ToastType = "info", duration: number = 4000) => {
      const id = `${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
      const newToast: ToastItem = { id, type, message, duration };

      setToasts((prev) => [...prev.slice(-4), newToast]); // keep max 5 toasts

      if (duration > 0) {
        setTimeout(() => {
          removeToast(id);
        }, duration);
      }
    },
    [removeToast]
  );

  const success = useCallback((msg: string) => showToast(msg, "success"), [showToast]);
  const warning = useCallback((msg: string) => showToast(msg, "warning"), [showToast]);
  const error = useCallback((msg: string) => showToast(msg, "error"), [showToast]);
  const info = useCallback((msg: string) => showToast(msg, "info"), [showToast]);

  return (
    <ToastContext.Provider value={{ showToast, success, warning, error, info }}>
      {children}
      {/* Toast Container */}
      <aside
        aria-live="polite"
        aria-label="Notifications"
        style={{
          position: "fixed",
          bottom: 24,
          right: 24,
          zIndex: 9999,
          display: "flex",
          flexDirection: "column",
          gap: 10,
          maxWidth: "90vw",
          width: 380,
          pointerEvents: "none",
        }}
      >
        {toasts.map((toast) => {
          const styles = {
            success: { bg: "rgba(16, 185, 129, 0.92)", icon: "✅", border: "#059669" },
            warning: { bg: "rgba(245, 158, 11, 0.92)", icon: "⚠️", border: "#d97706" },
            error: { bg: "rgba(239, 68, 68, 0.92)", icon: "🚨", border: "#dc2626" },
            info: { bg: "rgba(59, 130, 246, 0.92)", icon: "ℹ️", border: "#2563eb" },
          }[toast.type];

          return (
            <div
              key={toast.id}
              role="alert"
              style={{
                background: styles.bg,
                border: `1px solid ${styles.border}`,
                backdropFilter: "blur(12px)",
                color: "#ffffff",
                padding: "12px 16px",
                borderRadius: 12,
                fontSize: 13.5,
                fontWeight: 500,
                lineHeight: 1.45,
                boxShadow: "0 8px 24px rgba(0,0,0,0.3)",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 12,
                pointerEvents: "auto",
                animation: "fadeUp 0.25s ease",
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <span>{styles.icon}</span>
                <span>{toast.message}</span>
              </div>
              <button
                type="button"
                onClick={() => removeToast(toast.id)}
                aria-label="Dismiss notification"
                style={{
                  background: "transparent",
                  border: "none",
                  color: "rgba(255,255,255,0.8)",
                  cursor: "pointer",
                  fontSize: 16,
                  padding: "2px 6px",
                  borderRadius: 4,
                }}
              >
                ✕
              </button>
            </div>
          );
        })}
      </aside>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const context = useContext(ToastContext);
  if (!context) {
    throw new Error("useToast must be used within a ToastProvider");
  }
  return context;
}
