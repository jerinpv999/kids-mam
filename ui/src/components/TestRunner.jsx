import { useState } from "react";
import { submitAttempt } from "../lib/api.js";

/** A child takes a test: one big question at a time, then a score with stars. */
export default function TestRunner({ test, child, onDone }) {
  const [i, setI] = useState(0);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const q = test.questions[i];
  const last = i === test.questions.length - 1;

  const choose = async (opt) => {
    const next = { ...answers, [q.id]: opt };
    setAnswers(next);
    if (!last) { setTimeout(() => setI(i + 1), 250); return; }
    try {
      setResult(await submitAttempt(test.id, { childId: child.id, answers: next }));
    } catch (e) {
      setError(e.message);
    }
  };

  if (result) {
    const { score, total } = result.attempt;
    const pct = total ? score / total : 0;
    const stars = pct >= 0.9 ? 3 : pct >= 0.6 ? 2 : pct > 0 ? 1 : 0;
    return (
      <div className="test-card center">
        <div className="test-stars" aria-label={`${stars} stars`}>{"⭐".repeat(stars) || "🌱"}</div>
        <h3>{child.name} got {score} out of {total}!</h3>
        <p className="muted">{pct >= 0.9 ? "Excellent!" : pct >= 0.6 ? "Well done! Keep practising." : "Good try! Let's learn and try again."}</p>
        <ol className="test-review">
          {test.questions.map((qq) => {
            const r = result.results.find((x) => x.id === qq.id);
            return <li key={qq.id}>{r?.correct ? "✅" : "❌"} {qq.emoji} {qq.prompt} <strong>{r?.answer}</strong></li>;
          })}
        </ol>
        <button className="btn" onClick={onDone}>Done</button>
      </div>
    );
  }

  return (
    <div className="test-card">
      <div className="progress" aria-hidden="true">
        {test.questions.map((_, k) => <span key={k} className={k <= i ? "on" : ""} />)}
      </div>
      <p className="muted small">{test.title} · question {i + 1} of {test.questions.length}</p>
      {q.emoji && <div className="test-emoji">{q.emoji}</div>}
      <h3 className="test-q">{q.prompt}</h3>
      <div className="test-opts">
        {q.options.map((o) => (
          <button key={o} className={`test-opt ${answers[q.id] === o ? "picked" : ""}`} onClick={() => choose(o)}>{o}</button>
        ))}
      </div>
      {error && <p className="form-error">{error}</p>}
      <div className="reader-nav">
        <button className="btn-ghost" onClick={onDone}>Stop</button>
        <button className="btn-ghost" disabled={i === 0} onClick={() => setI(i - 1)}>◀ Back</button>
      </div>
    </div>
  );
}
