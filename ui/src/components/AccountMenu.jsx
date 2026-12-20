import { useState } from "react";
import { useAccount } from "../lib/account.jsx";
import AccountModal from "./AccountModal.jsx";

export default function AccountMenu() {
  const { user, kids, activeChild, setActiveChildId, signOut, isTeacher } = useAccount();
  const [open, setOpen] = useState(false);
  const [menu, setMenu] = useState(false);

  if (!user) {
    return (
      <>
        <button className="btn-ghost small-btn" onClick={() => setOpen(true)}>Sign in</button>
        {open && <AccountModal onClose={() => setOpen(false)} />}
      </>
    );
  }
  return (
    <div className="acct">
      {!isTeacher && kids.length > 0 && (
        <select className="child-select" value={activeChild?.id || ""} onChange={(e) => setActiveChildId(e.target.value)} aria-label="Child">
          {kids.map((k) => <option key={k.id} value={k.id}>🧒 {k.name}</option>)}
        </select>
      )}
      <button className="avatar-btn" onClick={() => setMenu((m) => !m)} aria-label="Account menu" aria-expanded={menu}>
        {isTeacher ? "👩‍🏫" : "👪"}
      </button>
      {menu && (
        <div className="acct-menu" role="menu" onMouseLeave={() => setMenu(false)}>
          <p><strong>{user.name}</strong><br /><span className="muted small">{user.email} · {user.role}</span></p>
          <button role="menuitem" className="link-btn" onClick={() => { setMenu(false); signOut(); }}>Sign out</button>
        </div>
      )}
    </div>
  );
}
