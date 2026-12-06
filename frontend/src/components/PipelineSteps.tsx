import { useEffect, useState } from "react";

// The API does not stream progress yet, so steps advance on typical timings.
const STEPS = [
  { label: "Soru genişletiliyor", after: 0 },
  { label: "Belgelerde aranıyor", after: 3000 },
  { label: "Sonuçlar yeniden sıralanıyor", after: 7000 },
  { label: "Cevap yazılıyor", after: 14000 },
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
    <div className="card pipeline">
      <div className="pipeline-head">
        <span className="thinking">
          <i />
          <i />
          <i />
        </span>
        <span>Düşünüyor</span>
        <span className="elapsed">{(elapsed / 1000).toFixed(0)} sn</span>
      </div>
      <ul>
        {STEPS.map((step, i) => (
          <li key={step.label} className={i < current ? "done" : i === current ? "now" : ""}>
            <span className="step-dot" />
            {step.label}
          </li>
        ))}
      </ul>
      <div className="progress">
        <div />
      </div>
    </div>
  );
}
