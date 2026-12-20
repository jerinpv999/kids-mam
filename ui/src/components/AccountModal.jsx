import { useEffect, useRef, useState } from "react";
import { useAccount } from "../lib/account.jsx";

export default function AccountModal({ onClose, startWith = "signin" }) {
  const { signIn, signUp } = useAccount();
  const [mode, setMode] = useState(startWith);
  const [form, setForm] = useState({ name: "", email: "", password: "", role: "parent" });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const first = useRef(null);

  useEffect(() => {
    first.current?.focus();
    const onKey = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose, mode]);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      if (mode === "signin") await signIn(form.email, form.password);
      else await signUp(form);
      onClose();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="modal-scrim" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal" role="dialog" aria-modal="true" aria-labelledby="acct-title">
        <div className="modal-head">
          <h2 id="acct-title">{mode === "signin" ? "Sign in" : "Create an account"}</h2>
          <button className="icon-btn" onClick={onClose} aria-label="Close">✕</button>
        </div>
        <p className="muted small">For parents and teachers. Children use the app through a parent's or teacher's account.</p>
        <form onSubmit={submit} className="form">
          {mode === "signup" && (
            <>
              <div className="seg two" role="radiogroup" aria-label="I am a">
                {[["parent", "👪 Parent"], ["teacher", "👩‍🏫 Teacher"]].map(([v, l]) => (
                  <button type="button" key={v} role="radio" aria-checked={form.role === v}
                    className={`seg-btn ${form.role === v ? "active" : ""}`} onClick={() => setForm({ ...form, role: v })}>
                    <span className="seg-main">{l}</span>
                  </button>
                ))}
              </div>
              <label>Your name<input ref={first} value={form.name} onChange={set("name")} required maxLength={60} autoComplete="name" /></label>
            </>
          )}
          <label>Email<input ref={mode === "signin" ? first : null} type="email" value={form.email} onChange={set("email")} required autoComplete="email" /></label>
          <label>Password<input type="password" value={form.password} onChange={set("password")} required minLength={8}
            autoComplete={mode === "signin" ? "current-password" : "new-password"} /></label>
          {error && <p className="form-error" role="alert">{error}</p>}
          <button className="btn wide" disabled={busy}>{busy ? "Please wait…" : mode === "signin" ? "Sign in" : "Create account"}</button>
        </form>
        <p className="center small">
          {mode === "signin" ? "New here? " : "Already have an account? "}
          <button className="link-btn" onClick={() => { setMode(mode === "signin" ? "signup" : "signin"); setError(""); }}>
            {mode === "signin" ? "Create an account" : "Sign in"}
          </button>
        </p>
      </div>
    </div>
  );
}
