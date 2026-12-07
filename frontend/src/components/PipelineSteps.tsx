import { useEffect, useState } from "react";

// The API does not stream progress yet, so steps advance on typical timings.
const STEPS = [
  { label: "Soru genişletiliyor", done: "Soru genişletildi", after: 0 },
  { label: "Belgelerde aranıyor", done: "Arama tamam", after: 3000 },
  { label: "Yeniden sıralanıyor", done: "Sıralandı", after: 7000 },
  { label: "Cevap yazılıyor", done: "Cevap yazıldı", after: 14000 },
];

export default function PipelineSteps() {
  const [elapsed, setElapsed] = useState(0);

  useEffect(() => {
    const start = Date.now();
    const timer = window.setInterval(() => setElapsed(Date.now() - start), 200);
    return () => window.clearInterval(timer);
  }, []);

  const current = STEPS.reduce((acc, step, i) => (elapsed >= step.after ? i : acc), 0);

  return (
    <div className="pipeline" role="status" aria-live="polite">
      <div className="pipeline-head">
        <span className="thinking" aria-hidden="true">
          <i />
          <i />
          <i />
        </span>
        <span>Düşünüyor</span>
        <span className="elapsed">{(elapsed / 1000).toFixed(0)} sn</span>
      </div>
      <ol className="stepper">
        {STEPS.map((step, i) => (
          <li key={step.label} className={i < current ? "done" : i === current ? "now" : ""}>
            <span className="track" />
            <span className="label">{i < current ? step.done : step.label}</span>
          </li>
        ))}
      </ol>
    </div>
  );
}
