import { useEffect, useState } from "react";

interface Props {
  text: string;
  sourceCount: number;
  onCitationClick: (id: number) => void;
}

// Reveals the answer word by word and turns "[2]" into clickable citation chips.
export default function AnswerText({ text, sourceCount, onCitationClick }: Props) {
  const tokens = text.split(/(\[\d+\]|\s+)/g).filter(Boolean);
  const [shown, setShown] = useState(0);

  useEffect(() => {
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) {
      setShown(tokens.length);
      return;
    }
    setShown(0);
    const timer = window.setInterval(() => {
      setShown((n) => {
        if (n >= tokens.length) {
          window.clearInterval(timer);
          return n;
        }
        return n + 2;
      });
    }, 30);
    return () => window.clearInterval(timer);
  }, [text]); // eslint-disable-line react-hooks/exhaustive-deps

  const typing = shown < tokens.length;

  return (
    <p className={`answer-text ${typing ? "typing" : ""}`}>
      {tokens.slice(0, shown).map((part, i) => {
        const match = part.match(/^\[(\d+)\]$/);
        const id = match ? Number(match[1]) : 0;
        if (match && id >= 1 && id <= sourceCount) {
          return (
            <button
              key={i}
              className="cite"
              onClick={(e) => {
                e.stopPropagation();
                onCitationClick(id);
              }}
              title={`Kaynak ${id}`}
            >
              {id}
            </button>
          );
        }
        return <span key={i}>{part}</span>;
      })}
    </p>
  );
}
