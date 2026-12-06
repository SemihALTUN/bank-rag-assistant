import { useState } from "react";
import type { Source } from "../types";

const BANKS: Record<string, { name: string; color: string }> = {
  akbank: { name: "Akbank", color: "#c0645a" },
  isbank: { name: "İş Bankası", color: "#5b7fa6" },
  ziraat: { name: "Ziraat Bankası", color: "#c48a4e" },
  garanti: { name: "Garanti BBVA", color: "#5f8f6e" },
  bddk: { name: "BDDK", color: "#8a7aa8" },
};

interface Props {
  source: Source;
  index: number;
  cited: boolean;
  highlighted: boolean;
}

export default function SourceCard({ source, index, cited, highlighted }: Props) {
  const [open, setOpen] = useState(false);
  const bank = BANKS[source.bank] ?? { name: source.bank, color: "#a39a8c" };
  const doc = source.document.replace(/-/g, " ");
  const score = Math.max(0, Math.min(1, source.score ?? 0));

  return (
    <article
      id={`source-${source.id}`}
      className={`source ${cited ? "cited" : ""} ${highlighted ? "flash" : ""}`}
      style={{ animationDelay: `${index * 60}ms`, ["--bank" as string]: bank.color }}
    >
      <header className="source-head">
        <span className="source-num">{source.id}</span>
        <div className="source-meta">
          <strong>{bank.name}</strong>
          <span>
            {doc} · s.{source.page}
            {source.article && ` · Madde ${source.article}`}
          </span>
        </div>
        {cited && <span className="cited-tag">Atıf</span>}
      </header>

      {source.score !== null && (
        <div className="relevance" title="Reranker puanı (0–1)">
          <div className="bar">
            <div style={{ width: `${Math.max(3, score * 100)}%`, animationDelay: `${200 + index * 60}ms` }} />
          </div>
          <span>{score.toFixed(2)}</span>
        </div>
      )}

      <p className={`source-text ${open ? "open" : ""}`}>{source.text}</p>
      <button className="link" onClick={() => setOpen(!open)}>
        {open ? "Daha az göster" : "Metnin tamamı"}
      </button>
    </article>
  );
}
