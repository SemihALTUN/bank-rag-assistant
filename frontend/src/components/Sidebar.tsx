import { BANKS, TOTAL_DOCS } from "../banks";
import { Icon } from "./Icons";
import { LogoTile } from "./Logo";

const SAFETY = [
  { icon: "lock", text: "Yerel model", hint: "Veri dışarı çıkmaz" },
  { icon: "eye", text: "KVKK maskeleme", hint: "TCKN, IBAN, kart, telefon" },
  { icon: "shield", text: "Injection engeli", hint: "Zararlı komutlar engellenir" },
  { icon: "check", text: "Uydurma yok", hint: "Kaynak yoksa cevap vermez" },
];

const PIPELINE = ["Sorgu genişletme", "Hibrit arama", "Yeniden sıralama", "Kaynaklı cevap"];

interface Props {
  open: boolean;
  onClose: () => void;
  onNewChat: () => void;
  canReset: boolean;
}

export default function Sidebar({ open, onClose, onNewChat, canReset }: Props) {
  return (
    <>
      <div className={`scrim menu-scrim ${open ? "show" : ""}`} onClick={onClose} />
      <aside className={`sidebar ${open ? "open" : ""}`} aria-label="Menü">
        <div className="brand">
          <LogoTile size={40} />
          <div className="brand-text">
            <strong>BankRAG</strong>
            <span>Sözleşme Asistanı</span>
          </div>
          <button className="icon-btn only-compact" onClick={onClose} aria-label="Menüyü kapat">
            <Icon name="close" />
          </button>
        </div>

        <button className="new-chat" onClick={onNewChat} disabled={!canReset}>
          <Icon name="plus" size={16} /> Yeni sohbet
        </button>

        <section className="side-section">
          <h3>Kapsam · {TOTAL_DOCS} belge</h3>
          <ul className="bank-list">
            {Object.entries(BANKS).map(([key, b]) => (
              <li key={key}>
                <span className="dot" style={{ background: b.color }} />
                <span className="bank-name">{key === "bddk" ? "BDDK yönetmelikleri" : b.name}</span>
                <span className="bank-count">{b.docs}</span>
              </li>
            ))}
          </ul>
        </section>

        <section className="side-section">
          <h3>Güvenlik</h3>
          <ul className="safety-grid">
            {SAFETY.map((s) => (
              <li key={s.text} title={s.hint}>
                <Icon name={s.icon} size={16} />
                <span>{s.text}</span>
              </li>
            ))}
          </ul>
        </section>

        <section className="side-section">
          <h3>Nasıl çalışır</h3>
          <div className="pipeline-bar" aria-hidden="true">
            {PIPELINE.map((p) => (
              <span key={p} />
            ))}
          </div>
          <p className="pipeline-text">{PIPELINE.join(" → ")}</p>
        </section>

        <div className="side-foot">
          <span className="live-dot" /> Qwen3 8B · bge-m3 · pgvector
        </div>
      </aside>
    </>
  );
}
