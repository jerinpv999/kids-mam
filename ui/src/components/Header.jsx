import AccountMenu from "./AccountMenu.jsx";

export default function Header({ health, onMenu, levelName }) {
  const ok = health?.llm === "ok";
  const label = !health ? "Checking…" : health.offline ? "Backend offline" : ok ? "AI ready" : "AI loading…";
  return (
    <header className="header">
      <button className="icon-btn menu-btn" onClick={onMenu} aria-label="Open menu">☰</button>
      <div className="brand">
        <span className="brand-logo" aria-hidden="true">🌼</span>
        <div>
          <h1>Kids Mam</h1>
          <p>{levelName ? `${levelName} · ` : ""}Learn · Stories · Chat</p>
        </div>
      </div>
      <div className={`status ${!health ? "" : ok ? "ok" : "down"}`} role="status" title="AI model status">
        <span className="dot" />
        <span className="status-text">{label}</span>
      </div>
      <AccountMenu />
    </header>
  );
}
