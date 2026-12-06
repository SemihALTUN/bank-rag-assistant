import { Icon } from "./Icons";

const BANKS = [
  { name: "Akbank", color: "#c0645a" },
  { name: "Garanti BBVA", color: "#5f8f6e" },
  { name: "İş Bankası", color: "#5b7fa6" },
  { name: "Ziraat Bankası", color: "#c48a4e" },
  { name: "BDDK yönetmelikleri", color: "#8a7aa8" },
];

const SAFETY = [
  { icon: "lock", text: "Yerel model, veri dışarı çıkmaz" },
  { icon: "eye", text: "TCKN, IBAN, kart, telefon maskelenir" },
  { icon: "shield", text: "Prompt injection engellenir" },
  { icon: "check", text: "Kaynak yoksa uydurmaz" },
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
      <aside className={`sidebar ${open ? "open" : ""}`}>
        <div className="brand">
          <div className="brand-mark">₺</div>
          <div>
            <strong>BankRAG</strong>
            <span>Sözleşme Asistanı</span>
          </div>
          <button className="icon-btn only-compact" onClick={onClose} aria-label="Kapat">
            <Icon name="close" />
          </button>
        </div>

        <button className="new-chat" onClick={onNewChat} disabled={!canReset}>
          <Icon name="plus" /> Yeni sohbet
        </button>

        <section className="side-section">
          <h3>Kapsam</h3>
          <ul className="bank-list">
            {BANKS.map((b) => (
              <li key={b.name}>
                <span className="dot" style={{ background: b.color }} />
                {b.name}
              </li>
            ))}
          </ul>
        </section>

        <section className="side-section">
          <h3>Güvenlik</h3>
          <ul className="safety-list">
            {SAFETY.map((s) => (
              <li key={s.text}>
                <span className="safety-icon">
                  <Icon name={s.icon} size={14} />
                </span>
                {s.text}
              </li>
            ))}
          </ul>
        </section>

        <section className="side-section">
          <h3>Nasıl çalışır</h3>
          <ol className="pipeline-list">
            {PIPELINE.map((p) => (
              <li key={p}>{p}</li>
            ))}
          </ol>
        </section>

        <div className="side-foot">
          <Icon name="layers" size={14} /> Qwen3 8B · bge-m3 · pgvector
        </div>
      </aside>
    </>
  );
}
