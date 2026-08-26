"use client";

import React, { Component, ErrorInfo, ReactNode } from "react";

interface Props {
  children: ReactNode;
  fallbackTitle?: string;
  fallbackMessage?: string;
}

interface State {
  hasError: boolean;
  error?: Error;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
  };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error("[ErrorBoundary] Uncaught component error:", error, errorInfo);
  }

  private handleReset = () => {
    this.setState({ hasError: false, error: undefined });
    if (typeof window !== "undefined") {
      window.location.reload();
    }
  };

  private handleGoHome = () => {
    this.setState({ hasError: false, error: undefined });
    if (typeof window !== "undefined") {
      window.location.href = "/clinic";
    }
  };

  public render() {
    if (this.state.hasError) {
      return (
        <div
          role="alert"
          style={{
            minHeight: "100vh",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            background: "#030712",
            color: "#f2f2f7",
            padding: "24px",
            fontFamily: "system-ui, -apple-system, sans-serif",
            textAlign: "center",
          }}
        >
          <div
            style={{
              maxWidth: 480,
              background: "rgba(255, 255, 255, 0.04)",
              border: "1px solid rgba(255, 255, 255, 0.08)",
              borderRadius: 20,
              padding: "36px 28px",
              backdropFilter: "blur(20px)",
              boxShadow: "0 8px 32px rgba(0,0,0,0.5)",
            }}
          >
            <div style={{ fontSize: 44, marginBottom: 16 }}>🩺</div>
            <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 10, color: "#93c5fd" }}>
              {this.props.fallbackTitle || "Clinical Application Temporarily Interrupted"}
            </h2>
            <p style={{ fontSize: 14, color: "rgba(242, 242, 247, 0.65)", lineHeight: 1.6, marginBottom: 24 }}>
              {this.props.fallbackMessage ||
                "A temporary interface issue occurred. Your clinical data is safe. Please refresh or return to the clinic assessment to continue."}
            </p>
            <div style={{ display: "flex", gap: 12, justifyContent: "center", flexWrap: "wrap" }}>
              <button
                type="button"
                onClick={this.handleReset}
                style={{
                  background: "linear-gradient(135deg, #3b7eff 0%, #2563eb 100%)",
                  color: "#ffffff",
                  border: "none",
                  borderRadius: 12,
                  padding: "12px 22px",
                  fontSize: 14,
                  fontWeight: 600,
                  cursor: "pointer",
                  minHeight: 44,
                }}
              >
                🔄 Refresh Page
              </button>
              <button
                type="button"
                onClick={this.handleGoHome}
                style={{
                  background: "rgba(255, 255, 255, 0.06)",
                  color: "#f2f2f7",
                  border: "1px solid rgba(255, 255, 255, 0.12)",
                  borderRadius: 12,
                  padding: "12px 22px",
                  fontSize: 14,
                  fontWeight: 600,
                  cursor: "pointer",
                  minHeight: 44,
                }}
              >
                🏥 Return to Clinic
              </button>
            </div>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
