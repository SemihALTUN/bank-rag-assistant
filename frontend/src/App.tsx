import { useEffect, useRef, useState } from "react";
import { ask, health } from "./api";
import AnswerText from "./components/AnswerText";
import { Icon } from "./components/Icons";
import PipelineSteps from "./components/PipelineSteps";
import Sidebar from "./components/Sidebar";
import SourceCard from "./components/SourceCard";
import type { AskResponse } from "./types";
import "./App.css";

const EXAMPLES = [
  { icon: "card", title: "Kart limiti", text: "Kredi kartı limiti gelirin kaç katı olabilir?" },
  { icon: "receipt", title: "Yıllık aidat", text: "Kredi kartı yıllık aidatı iade edilir mi?" },
  { icon: "percent", title: "KMH faizi", text: "Kredili mevduat hesabında faiz nasıl hesaplanır?" },
  { icon: "undo", title: "Cayma hakkı", text: "Tüketici kredisinden cayma hakkım var mı?" },
] as const;

interface Turn {
  id: number;
  question: string;
  status: "loading" | "done" | "error";
  result?: AskResponse;
  error?: string;
}

type Status = "checking" | "online" | "offline";

export default function App() {
  const [input, setInput] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [highlighted, setHighlighted] = useState<number | null>(null);
  const [menuOpen, setMenuOpen] = useState(false);
  const [sheetOpen, setSheetOpen] = useState(false);
  const [status, setStatus] = useState<Status>("checking");
  const threadEnd = useRef<HTMLDivElement>(null);
  const textarea = useRef<HTMLTextAreaElement>(null);
  const nextId = useRef(1);

  const loading = turns.some((t) => t.status === "loading");
  const active = turns.find((t) => t.id === activeId) ?? null;
  const sources = active?.result?.sources ?? [];

  useEffect(() => {
    health().then((ok) => setStatus(ok ? "online" : "offline"));
  }, []);

  useEffect(() => {
    threadEnd.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [turns]);

  // Auto-grow the composer up to ~6 lines.
  useEffect(() => {
    const el = textarea.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }, [input]);

  async function submit(text: string) {
    const question = text.trim();
    if (question.length < 3 || loading) return;
    const id = nextId.current++;
    setTurns((prev) => [...prev, { id, question, status: "loading" }]);
    setActiveId(id);
    setInput("");
    setMenuOpen(false);
    try {
      const result = await ask(question);
      setTurns((prev) => prev.map((t) => (t.id === id ? { ...t, status: "done", result } : t)));
      setStatus("online");
    } catch (e) {
      const error = e instanceof Error ? e.message : "Beklenmeyen bir hata oluştu.";
      setTurns((prev) => prev.map((t) => (t.id === id ? { ...t, status: "error", error } : t)));
    }
  }

  function showSource(turnId: number, sourceId: number) {
    setActiveId(turnId);
    setSheetOpen(true);
    setHighlighted(sourceId);
    window.setTimeout(() => {
      document.getElementById(`source-${sourceId}`)?.scrollIntoView({ behavior: "smooth", block: "center" });
    }, 120);
    window.setTimeout(() => setHighlighted(null), 2000);
  }

  function reset() {
    setTurns([]);
    setActiveId(null);
    setMenuOpen(false);
    setSheetOpen(false);
  }

  return (
    <div className="app">
      <div className="aurora" aria-hidden="true">
        <span />
        <span />
        <span />
      </div>

      <Sidebar open={menuOpen} onClose={() => setMenuOpen(false)} onNewChat={reset} canReset={turns.length > 0 && !loading} />

      <main className="chat">
        <header className="topbar">
          <button className="icon-btn only-compact" onClick={() => setMenuOpen(true)} aria-label="Menü">
            <Icon name="menu" />
          </button>
          <div className="topbar-title">
            <h1>Sözleşme Asistanı</h1>
            <span className={`status ${status}`}>
              <i />
              {status === "online" ? "Yerel model hazır" : status === "offline" ? "API'ye ulaşılamıyor" : "Bağlanıyor…"}
            </span>
          </div>
          <button
            className="sources-toggle only-mobile"
            onClick={() => setSheetOpen(true)}
            disabled={sources.length === 0}
          >
            <Icon name="doc" />
            Kaynaklar
            {sources.length > 0 && <b>{sources.length}</b>}
          </button>
        </header>

        <div className="thread">
          {turns.length === 0 && (
            <section className="hero">
              <div className="hero-badge">
                <Icon name="shield" /> Verileriniz bilgisayarınızdan çıkmaz
              </div>
              <h2>
                Sözleşmenizde ne yazıyor?
                <br />
                <span className="gradient-text">Kaynağıyla birlikte öğrenin.</span>
              </h2>
              <p>
                Akbank, Garanti BBVA, İş Bankası, Ziraat Bankası sözleşmeleri ve BDDK yönetmelikleri üzerinde arama yapar,
                her cümlenin kaynağını gösterir.
              </p>
              <div className="examples">
                {EXAMPLES.map((ex, i) => (
                  <button
                    key={ex.text}
                    className="example"
                    style={{ animationDelay: `${120 + i * 70}ms` }}
                    onClick={() => submit(ex.text)}
                  >
                    <span className="example-icon">
                      <Icon name={ex.icon} />
                    </span>
                    <span className="example-body">
                      <strong>{ex.title}</strong>
                      <span>{ex.text}</span>
                    </span>
                    <span className="example-arrow">
                      <Icon name="arrow" />
                    </span>
                  </button>
                ))}
              </div>
            </section>
          )}

          {turns.map((turn) => (
            <div key={turn.id} className={`turn ${turn.id === activeId ? "active" : ""}`}>
              <div className="bubble-user">{turn.question}</div>

              <div className="assistant">
                <div className="avatar">₺</div>
                {turn.status === "loading" && <PipelineSteps />}

                {turn.status === "error" && (
                  <div className="card reply error">
                    <Icon name="alert" />
                    {turn.error}
                  </div>
                )}

                {turn.status === "done" && turn.result && (
                  <div className="card reply" onClick={() => setActiveId(turn.id)}>
                    <div className="badges">
                      {turn.result.blocked && (
                        <span className="badge danger">
                          <Icon name="block" /> Engellendi · {turn.result.block_reason}
                        </span>
                      )}
                      {!turn.result.blocked && turn.result.confident && (
                        <span className="badge ok">
                          <Icon name="check" /> Kaynaklı cevap
                        </span>
                      )}
                      {!turn.result.blocked && !turn.result.confident && (
                        <span className="badge warn">
                          <Icon name="alert" /> Belgelerde net cevap yok
                        </span>
                      )}
                      {turn.result.pii_masked.length > 0 && (
                        <span className="badge info">
                          <Icon name="eye" /> Kişisel veri gizlendi · {turn.result.pii_masked.join(", ")}
                        </span>
                      )}
                    </div>

                    <AnswerText
                      text={turn.result.answer}
                      sourceCount={turn.result.sources.length}
                      onCitationClick={(sid) => showSource(turn.id, sid)}
                    />

                    <footer className="reply-meta">
                      <span>
                        <Icon name="clock" /> {(turn.result.latency_ms / 1000).toFixed(1)} sn
                      </span>
                      {turn.result.sources.length > 0 && (
                        <button className="meta-link" onClick={() => showSource(turn.id, turn.result!.cited[0] ?? 1)}>
                          <Icon name="doc" /> {turn.result.sources.length} kaynak · {turn.result.cited.length} atıf
                        </button>
                      )}
                    </footer>

                    {turn.result.queries.length > 1 && (
                      <details className="queries">
                        <summary>
                          <Icon name="search" /> Aramada kullanılan sorgular ({turn.result.queries.length})
                        </summary>
                        <ul>
                          {turn.result.queries.map((q) => (
                            <li key={q}>{q}</li>
                          ))}
                        </ul>
                      </details>
                    )}
                  </div>
                )}
              </div>
            </div>
          ))}
          <div ref={threadEnd} className="thread-end" />
        </div>

        <div className="composer-wrap">
          <form
            className="composer"
            onSubmit={(e) => {
              e.preventDefault();
              submit(input);
            }}
          >
            <textarea
              ref={textarea}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  submit(input);
                }
              }}
              placeholder="Sözleşmeler hakkında bir soru sorun…"
              rows={1}
              maxLength={500}
              disabled={loading}
            />
            <button type="submit" className="send" disabled={loading || input.trim().length < 3} aria-label="Gönder">
              {loading ? <span className="spinner" /> : <Icon name="send" />}
            </button>
          </form>
          <p className="disclaimer">Yalnızca yüklü belgelere dayanır, hukuki tavsiye değildir.<span className="keys"> Enter ile gönder, Shift+Enter yeni satır.</span></p>
        </div>
      </main>

      <div className={`scrim ${sheetOpen ? "show" : ""}`} onClick={() => setSheetOpen(false)} />
      <aside className={`sources-panel ${sheetOpen ? "open" : ""}`}>
        <div className="sheet-handle" onClick={() => setSheetOpen(false)} />
        <header className="panel-head">
          <h2>
            <Icon name="doc" /> Kaynaklar
          </h2>
          {sources.length > 0 && <span className="count">{sources.length}</span>}
          <button className="icon-btn only-mobile close" onClick={() => setSheetOpen(false)} aria-label="Kapat">
            <Icon name="close" />
          </button>
        </header>
        {sources.length === 0 ? (
          <div className="panel-empty">
            {active?.status === "loading" ? (
              <>
                <div className="skeleton" />
                <div className="skeleton" />
                <div className="skeleton short" />
              </>
            ) : (
              <>
                <span className="panel-empty-icon">
                  <Icon name="doc" />
                </span>
                <p>Cevabın dayandığı sözleşme parçaları burada görünür. Cevaptaki numaralara tıklayarak ilgili kaynağa gidebilirsiniz.</p>
              </>
            )}
          </div>
        ) : (
          <div className="source-list" key={activeId ?? 0}>
            {sources.map((source, i) => (
              <SourceCard
                key={source.id}
                index={i}
                source={source}
                cited={active?.result?.cited.includes(source.id) ?? false}
                highlighted={highlighted === source.id}
              />
            ))}
          </div>
        )}
      </aside>
    </div>
  );
}
