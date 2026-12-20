export const TABS = [
  { id: "talk", label: "Talk", icon: "🦜" },
  { id: "class", label: "Class", icon: "🎓" },
  { id: "learn", label: "Learn", icon: "📚" },
  { id: "stories", label: "Stories", icon: "📖" },
  { id: "chat", label: "Ask Mam", icon: "💬" },
  { id: "progress", label: "Progress", icon: "📊" },
];

/** Top tabs on wide screens, bottom navigation bar on phones (same component, CSS decides). */
export default function Tabs({ tab, onTab }) {
  return (
    <nav className="tabs" aria-label="Sections">
      {TABS.map((t) => (
        <button key={t.id} className={`tab ${tab === t.id ? "active" : ""}`} onClick={() => onTab(t.id)}
          aria-current={tab === t.id ? "page" : undefined}>
          <span className="tab-icon" aria-hidden="true">{t.icon}</span>
          <span className="tab-label">{t.label}</span>
        </button>
      ))}
    </nav>
  );
}
