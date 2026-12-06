import type { AskResponse } from "./types";

export async function ask(question: string): Promise<AskResponse> {
  const response = await fetch("/api/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (response.status === 422) {
    throw new Error("Soru en az 3, en fazla 500 karakter olmalı.");
  }
  if (!response.ok) {
    throw new Error("Asistana ulaşılamadı. API, Ollama ve veritabanının çalıştığından emin olun.");
  }
  return response.json();
}

export async function health(): Promise<boolean> {
  try {
    const response = await fetch("/api/health");
    return response.ok;
  } catch {
    return false;
  }
}
