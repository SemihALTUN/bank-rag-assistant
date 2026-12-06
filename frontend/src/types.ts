// Mirrors the AskResponse model in src/api/main.py
export interface Source {
  id: number;
  bank: string;
  document: string;
  file: string;
  page: number;
  article: string | null;
  score: number | null;
  text: string;
}

export interface AskResponse {
  question: string;
  answer: string;
  confident: boolean;
  blocked: boolean;
  block_reason: string | null;
  pii_masked: string[];
  queries: string[];
  sources: Source[];
  cited: number[];
  latency_ms: number;
}
