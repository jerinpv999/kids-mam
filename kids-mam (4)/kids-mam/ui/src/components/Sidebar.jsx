import { useFetch } from "../hooks/useFetch.js";
import { getSyllabus } from "../lib/api.js";
import { PERSONAS } from "../lib/prompts.js";

export default function Sidebar({ levels, level, onLevel, persona, onPersona, open, onClose }) {
  const syl = useFetch((s) => getSyllabus(level, s), [level]);

  return (
    <>
      <div className={`scrim ${open ? "show" : ""}`} onClick={onClose} aria-hidden="true" />
      <aside className={`sidebar ${open ? "open" : ""}`} aria-label="Settings">
        <div className="sidebar-head">
          <strong>Settings</strong>
          <button className="icon-btn" onClick={onClose} aria-label="Close menu">✕</button>
        </div>

        <section>
          <h2>Class</h2>
          <div className="seg" role="radiogroup" aria-label="Class">
            {levels.map((l) => (
              <button key={l.id} role="radio" aria-checked={l.id === level}
                className={`seg-btn ${l.id === level ? "active" : ""}`} onClick={() => onLevel(l.id)}>
                <span className="seg-main">{l.name}</span>
                <span className="seg-sub">{l.age.replace(" years", " yrs")}</span>
              </button>
            ))}
          </div>
        </section>

        <section>
          <h2>Chat mode</h2>
          <div className="stack" role="radiogroup" aria-label="Chat mode">
            {PERSONAS.map((p) => (
              <button key={p.id} role="radio" aria-checked={p.id === persona}
                className={`mode-btn ${p.id === persona ? "active" : ""}`} onClick={() => onPersona(p.id)}>
                <span className="mode-icon">{p.icon}</span>
                <span><strong>{p.label}</strong><small>{p.hint}</small></span>
              </button>
            ))}
          </div>
        </section>

        <section>
          <h2>Syllabus</h2>
          {syl.loading && <p className="muted">Loading…</p>}
          {syl.error && <p className="muted">Syllabus unavailable.</p>}
          {syl.data?.syllabus && (
            <div className="syllabus">
              {Object.entries(syl.data.syllabus).filter(([, v]) => Array.isArray(v)).map(([subject, items]) => (
                <details key={subject} open={["English", "Maths"].includes(subject)}>
                  <summary>{subject}</summary>
                  <ul>{items.map((i) => <li key={i}>{i}</li>)}</ul>
                </details>
              ))}
            </div>
          )}
        </section>
      </aside>
    </>
  );
}
