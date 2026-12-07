import { apiFetch } from "@/lib/api";

export interface ChatResponse {
  session_id: string;
  reply: string;
  redirect_to_consult: boolean;
}

export const chatService = {
  ask: (message: string, sessionId: string | null) =>
    apiFetch<ChatResponse>("/chatbot/ask", {
      method: "POST",
      body: JSON.stringify({ message, session_id: sessionId }),
    }),
};
