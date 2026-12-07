import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/hooks/useAuth";
import { LangProvider } from "@/hooks/useLang";
import { ToastProvider } from "@/hooks/useToast";

export const metadata: Metadata = {
  title: "MedAI 2.0 — Multi-Agent Clinical Intelligence System",
  description: "Agentic AI Clinical Decision Support System",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full flex flex-col">
        <LangProvider>
          <AuthProvider>
            <ToastProvider>{children}</ToastProvider>
          </AuthProvider>
        </LangProvider>
      </body>
    </html>
  );
}
