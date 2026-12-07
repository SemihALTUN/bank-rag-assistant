import { useEffect, useRef, useState } from "react";
import { ask, health } from "./api";
import { bankOf } from "./banks";
import AnswerText from "./components/AnswerText";
import { Icon } from "./components/Icons";
import { LogoTile } from "./components/Logo";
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

const MAX_LEN = 500;

interface Turn {
  id: number;
  question: string;
  status: "loading" | "done" | "error";
  result?: AskResponse;
  error?: string;
}

type Status = "checking" | "online" | "offline";
type Filter = "all" | "cited";

const STATUS_TEXT: Record<Status, string> = {
  online: "Yerel model hazır",
  offline: "API'ye ulaşılamıyor",
  checking: "Bağlanıyor…",
};

export default function App() {
  const [input, setInput] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [highlighted, setHighlighted] = useState<number | null>(null);
  const [menuOpen, setMenuOpen] = useState(false);
  const [sheetOpen, setSheetOpen] = useState(false);
  const [filter, setFilter] = useState<Filter>("all");
  const [status, setStatus] = useState<Status>("checking");
  const threadEnd = useRef<HTMLDivElement>(null);
  const textarea = useRef<HTMLTextAreaElement>(null);
  const nextId = useRef(1);

  const started = turns.length > 0;
  const loading = turns.some((t) => t.status === "loading");
  const active = turns.find((t) => t.id === activeId) ?? null;
  const sources = active?.result?.sources ?? [];
  const cited = active?.result?.cited ?? [];
  const visibleSources = filter === "cited" ? sources.filter((s) => cited.includes(s.id)) : sources;
  const title = turns[0]?.question ?? "Yeni sohbet";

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
  }, [input, started]);

  // Close drawers with Escape.
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") {
        setMenuOpen(false);
        setSheetOpen(false);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  async function submit(text: string) {
    const question = text.trim();
    if (question.length < 3 || loading) return;
    const id = nextId.current++;
    setTurns((prev) => [...prev, { id, question, status: "loading" }]);
    setActiveId(id);
    setFilter("all");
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
    setFilter("all");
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
    setFilter("all");
  }

  function renderComposer(variant: "hero" | "dock") {
    const canSend = !loading && input.trim().length >= 3;
    return (
      <form
        className={`composer composer--${variant}`}
        onSubmit={(e) => {
          e.preventDefault();
          submit(input);
        }}
      >
        <label htmlFor="question" className="sr-only">
          Sorunuz
        </label>
        <textarea
          id="question"
          ref={textarea}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              submit(input);
            }
          }}
          placeholder={variant === "hero" ? "Sözleşmeler hakkında bir soru sorun…" : "Takip sorusu sorun…"}
          rows={variant === "hero" ? 2 : 1}
          maxLength={MAX_LEN}
          disabled={loading}
        />
        <div className="composer-bar">
          {variant === "hero" && (
            <>
              <span className="composer-hint">Enter gönderir · Shift+Enter yeni satır</span>
              <span className="composer-count">
                {input.length} / {MAX_LEN}
              </span>
            </>
          )}
          <button type="submit" className="send" disabled={!canSend} aria-label="Gönder">
            {loading ? <span className="spinner" /> : <Icon name="send" />}
          </button>
        </div>
      </form>
    );
  }

  return (
    <div className={`app ${started ? "started" : "empty"}`}>
      <Sidebar open={menuOpen} onClose={() => setMenuOpen(false)} onNewChat={reset} canReset={started && !loading} />

      <main className="chat">
        <header className="topbar">
          <button className="icon-btn only-compact" onClick={() => setMenuOpen(true)} aria-label="Menüyü aç">
            <Icon name="menu" />
          </button>
          <div className="topbar-title">
            {started && <h1 title={title}>{title}</h1>}
            <span className={`status ${status}`}>
              <i />
              {STATUS_TEXT[status]}
            </span>
          </div>
          {!started && <span className="topbar-note">Hukuki tavsiye değildir</span>}
          {started && (
            <button className="sources-toggle only-mobile" onClick={() => setSheetOpen(true)} disabled={sources.length === 0}>
              <Icon name="doc" size={16} />
              <span className="sources-label">Kaynaklar</span>
              {sources.length > 0 && <b>{sources.length}</b>}
            </button>
          )}
        </header>

        <div className="thread">
          {!started && (
            <section className="hero">
              <span className="hero-badge">
                <Icon name="shield" size={14} /> Verileriniz bilgisayarınızdan çıkmaz
              </span>
              <h2>
                Sözleşmenizde ne yazıyor?
                <br />
                <em>Kaynağıyla birlikte öğrenin.</em>
              </h2>
              <p>
                Akbank, Garanti BBVA, İş Bankası, Ziraat Bankası sözleşmeleri ve BDDK yönetmelikleri üzerinde arama yapar,
                her cümlenin kaynağını gösterir.
              </p>

              {renderComposer("hero")}

              <div className="examples">
                {EXAMPLES.map((ex, i) => (
                  <button
                    key={ex.text}
                    className="example"
                    style={{ animationDelay: `${160 + i * 60}ms` }}
                    onClick={() => submit(ex.text)}
                  >
                    <span className="example-icon">
                      <Icon name={ex.icon} size={17} />
                    </span>
                    <span className="example-body">
                      <strong>{ex.title}</strong>
                      <span>{ex.text}</span>
                    </span>
                  </button>
                ))}
              </div>
            </section>
          )}

          {turns.map((turn) => {
            const result = turn.result;
            const citedSources = result ? result.sources.filter((s) => result.cited.includes(s.id)) : [];
            return (
              <div key={turn.id} className={`turn ${turn.id === activeId ? "active" : ""}`}>
                <div className="bubble-user">{turn.question}</div>

                <article className="answer" onClick={() => setActiveId(turn.id)}>
                  <div className="answer-head">
                    <span className="avatar">
                      <LogoTile size={30} />
                    </span>
                    {turn.status === "done" && result && (
                      <div className="badges">
                        {result.blocked && (
                          <span className="badge danger">
                            <Icon name="block" /> Engellendi · {result.block_reason}
                          </span>
                        )}
                        {!result.blocked && result.confident && (
                          <span className="badge ok">
                            <Icon name="check" /> Kaynaklı cevap
                          </span>
                        )}
                        {!result.blocked && !result.confident && (
                          <span className="badge warn">
                            <Icon name="alert" /> Belgelerde net cevap yok
                          </span>
                        )}
                        {result.pii_masked.length > 0 && (
                          <span className="badge info">
                            <Icon name="eye" /> Kişisel veri gizlendi · {result.pii_masked.join(", ")}
                          </span>
                        )}
                      </div>
                    )}
                  </div>

                  <div className="answer-body">
                    {turn.status === "loading" && <PipelineSteps />}

                    {turn.status === "error" && (
                      <div className="reply-error" role="alert">
                        <Icon name="alert" />
                        {turn.error}
                      </div>
                    )}

                    {turn.status === "done" && result && (
                      <>
                        <AnswerText
                          text={result.answer}
                          sourceCount={result.sources.length}
                          onCitationClick={(sid) => showSource(turn.id, sid)}
                        />

                        {citedSources.length > 0 && (
                          <div className="cited-strip only-mobile">
                            {citedSources.map((s) => {
                              const bank = bankOf(s.bank);
                              return (
                                <button
                                  key={s.id}
                                  className="cited-chip"
                                  onClick={(e) => {
                                    e.stopPropagation();
                                    showSource(turn.id, s.id);
                                  }}
                                >
                                  <span className="cited-chip-head">
                                    <span className="mini-num">{s.id}</span>
                                    {bank.name}
                                  </span>
                                  <span className="cited-chip-meta">
                                    {s.document.replace(/-/g, " ")} · s.{s.page}
                                  </span>
                                </button>
                              );
                            })}
                          </div>
                        )}

                        <footer className="reply-meta">
                          <span className="meta-chip">
                            <Icon name="clock" size={14} /> {(result.latency_ms / 1000).toFixed(1).replace(".", ",")} sn
                          </span>
                          {result.sources.length > 0 && (
                            <button
                              className="meta-chip"
                              onClick={(e) => {
                                e.stopPropagation();
                                showSource(turn.id, result.cited[0] ?? result.sources[0].id);
                              }}
                            >
                              <Icon name="doc" size={14} /> {result.sources.length} kaynak · {result.cited.length} atıf
                            </button>
                          )}
                        </footer>

                        {result.queries.length > 1 && (
                          <details className="queries">
                            <summary>
                              <Icon name="search" size={14} /> Aramada kullanılan sorgular ({result.queries.length})
                            </summary>
                            <ul>
                              {result.queries.map((q) => (
                                <li key={q}>{q}</li>
                              ))}
                            </ul>
                          </details>
                        )}
                      </>
                    )}
                  </div>
                </article>
              </div>
            );
          })}
          <div ref={threadEnd} className="thread-end" />
        </div>

        {started && (
          <div className="composer-wrap">
            {renderComposer("dock")}
            <p className="disclaimer">Yalnızca yüklü belgelere dayanır, hukuki tavsiye değildir.</p>
          </div>
        )}
      </main>

      <div className={`scrim sheet-scrim ${sheetOpen ? "show" : ""}`} onClick={() => setSheetOpen(false)} />
      <aside className={`sources-panel ${sheetOpen ? "open" : ""}`} aria-label="Kaynaklar">
        <button className="sheet-handle" onClick={() => setSheetOpen(false)} aria-label="Kaynakları kapat">
          <span />
        </button>
        <header className="panel-head">
          <h2>Kaynaklar</h2>
          {sources.length > 0 && <span className="count">{sources.length}</span>}
          <div className="segmented" role="group" aria-label="Kaynak filtresi">
            <button className={filter === "all" ? "on" : ""} onClick={() => setFilter("all")} aria-pressed={filter === "all"}>
              Tümü
            </button>
            <button
              className={filter === "cited" ? "on" : ""}
              onClick={() => setFilter("cited")}
              aria-pressed={filter === "cited"}
              disabled={cited.length === 0}
            >
              Atıflı
            </button>
          </div>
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
          <div className="source-list" key={`${activeId ?? 0}-${filter}`}>
            {visibleSources.map((source, i) => (
              <SourceCard
                key={source.id}
                index={i}
                source={source}
                cited={cited.includes(source.id)}
                highlighted={highlighted === source.id}
              />
            ))}
          </div>
        )}
      </aside>
    </div>
  );
}
