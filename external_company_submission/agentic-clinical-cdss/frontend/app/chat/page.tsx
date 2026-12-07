"use client";

import { useState, useRef, useEffect } from "react";
import { Send } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { chatService } from "@/services/chatService";
import { useLang } from "@/hooks/useLang";
import { cn } from "@/lib/utils";

interface Msg {
  role: "user" | "bot";
  text: string;
}

export default function ChatPage() {
  const { lang, t } = useLang();
  const [messages, setMessages] = useState<Msg[]>([{ role: "bot", text: t("chat_intro") }]);
  const [input, setInput] = useState("");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const bodyRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bodyRef.current?.scrollTo({ top: bodyRef.current.scrollHeight });
  }, [messages]);

  async function send() {
    const msg = input.trim();
    if (!msg || sending) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", text: msg }]);
    setSending(true);
    try {
      const res = await chatService.ask(msg, sessionId);
      setSessionId(res.session_id);
      setMessages((m) => [...m, { role: "bot", text: res.reply }]);
      if (res.redirect_to_consult) {
        setMessages((m) => [...m, { role: "bot", text: t("chat_redirect_tip") }]);
      }
    } catch (e) {
      setMessages((m) => [
        ...m,
        { role: "bot", text: e instanceof Error ? e.message : t("chat_unavailable") },
      ]);
    } finally {
      setSending(false);
    }
  }

  const suggestions = [
    "Dengue fever treatment",
    "Diabetes lifestyle tips",
    "Chest pain causes",
    "Pneumonia symptoms",
    "Stress & mental health",
    "Hypertension diet",
  ];

  return (
    <AppShell>
      <div className="mb-5 flex items-center gap-2">
        <span className="text-2xl">🩺</span>
        <div>
          <h1 className="text-2xl font-bold tracking-tight">{t("sidebar_chat")}</h1>
          <p className="text-sm text-muted-foreground">
            Clinical knowledge assistant powered by medical AI · speaking{" "}
            <span className="text-primary">{lang === "en" ? "English" : lang === "ta" ? "தமிழ்" : "हिन्दी"}</span>
          </p>
        </div>
      </div>

      <Card className="mb-4">
        <CardContent className="flex h-[440px] flex-col p-0">
          <div ref={bodyRef} className="flex-1 space-y-3 overflow-y-auto p-5">
            {messages.map((m, i) => (
              <div
                key={i}
                className={cn(
                  "max-w-[80%] rounded-lg px-4 py-3 text-sm",
                  m.role === "user"
                    ? "ml-auto bg-primary text-primary-foreground"
                    : "bg-secondary text-secondary-foreground"
                )}
              >
                {m.text}
              </div>
            ))}
          </div>
          <div className="flex border-t border-border">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && send()}
              placeholder={t("chat_placeholder")}
              className="flex-1 border-0 bg-transparent px-4 py-3 text-sm outline-none"
            />
            <Button size="icon" className="m-1.5" onClick={send} disabled={sending}>
              <Send size={16} />
            </Button>
          </div>
        </CardContent>
      </Card>

      <div className="flex flex-wrap gap-2">
        {suggestions.map((s) => (
          <button
            key={s}
            onClick={() => setInput(s)}
            className="rounded-full border border-border bg-secondary/40 px-3 py-1.5 text-xs hover:bg-secondary"
          >
            {s}
          </button>
        ))}
      </div>
    </AppShell>
  );
}
