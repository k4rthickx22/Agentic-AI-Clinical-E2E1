import type { Metadata, Viewport } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MedAI 2.0 – Multi-Agent Clinical Intelligence System · Evidence-Based 2.0",
  description: "Next-generation multi-agent clinical diagnostic intelligence system with evidence-based treatment plans aligned with WHO, NICE, and AAFP guidelines.",
};

// ── THIS IS THE CRITICAL FIX ──────────────────────────────────────────────
// Without this, iOS Safari renders the page at 980px, breaking all
// @media (max-width: 768px) queries and making the site non-responsive.
export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  maximumScale: 1,         // prevents iOS auto-zoom on form focus
  userScalable: false,
};
// ─────────────────────────────────────────────────────────────────────────

import { ErrorBoundary } from "@/components/ErrorBoundary";
import { ToastProvider } from "@/components/ToastProvider";
import { OfflineBanner } from "@/components/OfflineBanner";

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased">
        <ErrorBoundary>
          <ToastProvider>
            <OfflineBanner />
            {children}
          </ToastProvider>
        </ErrorBoundary>
      </body>
    </html>
  );
}

