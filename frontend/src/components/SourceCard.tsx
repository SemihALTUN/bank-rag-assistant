import { useState } from "react";
import { bankOf } from "../banks";
import type { Source } from "../types";

interface Props {
  source: Source;
  index: number;
  cited: boolean;
  highlighted: boolean;
}

export default function SourceCard({ source, index, cited, highlighted }: Props) {
  const [open, setOpen] = useState(false);
  const bank = bankOf(source.bank);
  const doc = source.document.replace(/-/g, " ");
  const score = Math.max(0, Math.min(1, source.score ?? 0));

  return (
    <article
      id={`source-${source.id}`}
      className={`source ${cited ? "cited" : ""} ${highlighted ? "flash" : ""}`}
      style={{ animationDelay: `${index * 60}ms` }}
    >
      <header className="source-head">
        <span className="source-num">{source.id}</span>
        <div className="source-meta">
          <strong>
            <span className="dot" style={{ background: bank.color }} />
            {bank.name}
          </strong>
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
          <span>{score.toFixed(2).replace(".", ",")} uyum</span>
        </div>
      )}

      <p className={`source-text ${open ? "open" : ""}`}>{source.text}</p>
      <button className="link" onClick={() => setOpen(!open)} aria-expanded={open}>
        {open ? "Daha az göster" : "Metnin tamamı"}
      </button>
    </article>
  );
}
