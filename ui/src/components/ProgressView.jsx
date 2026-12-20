import { useEffect, useState } from "react";
import { useAccount } from "../lib/account.jsx";
import { useFetch } from "../hooks/useFetch.js";
import {
  createClass, enterMarks, generateTest, getChildHistory, getClassMarks, getClassStudents, getConversation,
  getSubjects, joinClass, listTests, listTestsByLevel,
} from "../lib/api.js";
import AccountModal from "./AccountModal.jsx";
import TestRunner from "./TestRunner.jsx";

const LEVELS = [["prekg", "Pre-KG"], ["lkg", "LKG"], ["ukg", "UKG"], ["class1", "Class 1"], ["class2", "Class 2"], ["class3", "Class 3"]];
const levelName = (id) => LEVELS.find(([v]) => v === id)?.[1] || id;
const when = (s) => new Date(s).toLocaleString(undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

export default function ProgressView() {
  const { ready, user, isTeacher } = useAccount();
  const [modal, setModal] = useState(null);
  if (!ready) return <p className="pad muted">Loading…</p>;
  if (!user) {
    return (
      <section className="pad progress-view">
        <div className="hero-card">
          <div className="welcome-emoji">📊</div>
          <h2>Track learning and marks</h2>
          <p className="muted">Parents and teachers can save each child's chats, lessons, stories, tests and exam marks.</p>
          <ul className="ticks">
            <li>👪 Parents: add your child, see what they learned, take fun tests</li>
            <li>👩‍🏫 Teachers: make classes, share a class code, create tests, enter exam marks</li>
          </ul>
          <div className="row-btns">
            <button className="btn" onClick={() => setModal("signup")}>Create account</button>
            <button className="btn-ghost" onClick={() => setModal("signin")}>Sign in</button>
          </div>
        </div>
        {modal && <AccountModal startWith={modal} onClose={() => setModal(null)} />}
      </section>
    );
  }
  return isTeacher ? <TeacherView /> : <ParentView />;
}

// ===================================================================== parents
function ParentView() {
  const { kids, activeChild, setActiveChildId } = useAccount();
  const [adding, setAdding] = useState(false);
  const [taking, setTaking] = useState(null);
  const [reload, setReload] = useState(0);
  const hist = useFetch((s) => (activeChild ? getChildHistory(activeChild.id, s) : Promise.resolve(null)), [activeChild?.id, reload]);
  const tests = useFetch((s) => (activeChild ? listTests(activeChild.id, s) : Promise.resolve([])), [activeChild?.id, reload]);

  if (!kids.length || adding) return <AddChild onDone={() => setAdding(false)} canCancel={kids.length > 0} />;
  if (taking) return <section className="pad"><TestRunner test={taking} child={activeChild} onDone={() => { setTaking(null); setReload((r) => r + 1); }} /></section>;

  const h = hist.data;
  return (
    <section className="pad progress-view">
      <div className="detail-head">
        <h2>📊 {activeChild?.name}'s progress</h2>
        {kids.length > 1 && (
          <select className="child-select big" value={activeChild?.id} onChange={(e) => setActiveChildId(e.target.value)} aria-label="Child">
            {kids.map((k) => <option key={k.id} value={k.id}>{k.name}</option>)}
          </select>
        )}
        <button className="btn-ghost" onClick={() => setAdding(true)}>+ Add child</button>
      </div>
      <p className="muted small">{levelName(activeChild?.level)}{activeChild?.className ? ` · ${activeChild.className}` : ""}</p>
      {!activeChild?.classId && <JoinClass child={activeChild} />}

      {h && (
        <div className="stat-row">
          <Stat n={h.summary.lessons} label="lessons" icon="📚" />
          <Stat n={h.summary.stories} label="stories" icon="📖" />
          <Stat n={h.summary.chats} label="chats" icon="💬" />
          <Stat n={h.summary.tests} label="tests" icon="📝" />
          <Stat n={`${h.summary.averagePercent}%`} label="average" icon="⭐" />
        </div>
      )}

      <h3 className="section-title">📝 Tests to take</h3>
      {tests.data?.length ? (
        <div className="grid">
          {tests.data.map((t) => (
            <button key={t.id} className="lesson-card" onClick={() => setTaking(t)}>
              <span className="lesson-icon">📝</span>
              <span className="lesson-title">{t.title}</span>
              <span className="lesson-count">{t.questions.length} questions · {t.subject}</span>
            </button>
          ))}
          <PracticeTest child={activeChild} onMade={(t) => setTaking(t)} />
        </div>
      ) : (
        <div className="grid"><PracticeTest child={activeChild} onMade={(t) => setTaking(t)} /></div>
      )}

      <h3 className="section-title">🏅 Marks</h3>
      <MarksTable marks={h?.marks || []} />

      <h3 className="section-title">📚 Learning history</h3>
      {h?.learn?.length ? (
        <ul className="history">
          {h.learn.slice(0, 30).map((e) => (
            <li key={e.id}><span>{e.kind === "story" ? "📖" : "📚"} {e.title}{e.subject ? ` · ${e.subject}` : ""}{e.completed ? " ✅" : ""}</span><time>{when(e.at)}</time></li>
          ))}
        </ul>
      ) : <p className="muted">Lessons and stories {activeChild?.name} opens will show here.</p>}

      <h3 className="section-title">💬 Chat history</h3>
      <ChatHistory conversations={h?.conversations || []} />
    </section>
  );
}

function Stat({ n, label, icon }) {
  return <div className="stat"><span className="stat-icon">{icon}</span><strong>{n}</strong><span>{label}</span></div>;
}

function MarksTable({ marks, names }) {
  if (!marks.length) return <p className="muted">No marks yet.</p>;
  return (
    <div className="table-wrap">
      <table className="marks">
        <thead><tr>{names && <th>Child</th>}<th>Exam / test</th><th>Subject</th><th>Marks</th><th>Date</th></tr></thead>
        <tbody>
          {marks.map((m) => (
            <tr key={m.id}>
              {names && <td>{names[m.childId] || "—"}</td>}
              <td>{m.examName} {m.kind === "offline" && <span className="tag">paper</span>}</td>
              <td>{m.subject || "—"}</td>
              <td><strong>{m.score}</strong> / {m.total}</td>
              <td>{new Date(m.at).toLocaleDateString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function ChatHistory({ conversations }) {
  const [open, setOpen] = useState(null);
  const msgs = useFetch((s) => (open ? getConversation(open, s) : Promise.resolve(null)), [open]);
  if (!conversations.length) return <p className="muted">Chats with Mam and Mithu will show here.</p>;
  return (
    <ul className="history">
      {conversations.map((c) => (
        <li key={c.id} className="history-chat">
          <button className="link-btn left" onClick={() => setOpen(open === c.id ? null : c.id)} aria-expanded={open === c.id}>
            {c.voice ? "🦜" : "💬"} {c.title} <span className="muted small">({c.messages} messages)</span>
          </button>
          <time>{when(c.updatedAt)}</time>
          {open === c.id && msgs.data && (
            <div className="chat-log">
              {msgs.data.messages.map((m) => (
                <p key={m.id} className={m.role}><strong>{m.role === "user" ? "🧒" : c.voice ? "🦜" : "🌼"}</strong> {m.content}{m.flagged && <span className="tag">safety</span>}</p>
              ))}
            </div>
          )}
        </li>
      ))}
    </ul>
  );
}

function AddChild({ onDone, canCancel }) {
  const { addChild } = useAccount();
  const [f, setF] = useState({ name: "", level: "lkg", className: "", joinCode: "" });
  const [err, setErr] = useState("");
  const submit = async (e) => {
    e.preventDefault();
    try { await addChild(f); onDone(); } catch (x) { setErr(x.message); }
  };
  return (
    <section className="pad">
      <form className="form card-form" onSubmit={submit}>
        <h2>🧒 Add your child</h2>
        <label>Child's name<input value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} required maxLength={40} /></label>
        <label>Class
          <select value={f.level} onChange={(e) => setF({ ...f, level: e.target.value })}>
            {LEVELS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
          </select>
        </label>
        <label>Class name (optional)<input placeholder="e.g. LKG A" value={f.className} onChange={(e) => setF({ ...f, className: e.target.value })} maxLength={40} /></label>
        <label>Class code from the teacher (optional)<input placeholder="e.g. K7QP2M" value={f.joinCode} onChange={(e) => setF({ ...f, joinCode: e.target.value.toUpperCase() })} maxLength={8} /></label>
        {err && <p className="form-error">{err}</p>}
        <div className="row-btns">
          <button className="btn">Save</button>
          {canCancel && <button type="button" className="btn-ghost" onClick={onDone}>Cancel</button>}
        </div>
      </form>
    </section>
  );
}

function JoinClass({ child }) {
  const { refresh } = useAccount();
  const [code, setCode] = useState("");
  const [msg, setMsg] = useState("");
  if (!child) return null;
  return (
    <form className="inline-form" onSubmit={async (e) => {
      e.preventDefault();
      try { await joinClass(child.id, code); setMsg("Joined!"); refresh(); } catch (x) { setMsg(x.message); }
    }}>
      <input placeholder="Teacher's class code" value={code} onChange={(e) => setCode(e.target.value.toUpperCase())} maxLength={8} aria-label="Class code" />
      <button className="btn-ghost">Join class</button>
      {msg && <span className="small muted">{msg}</span>}
    </form>
  );
}

function PracticeTest({ child, onMade }) {
  const subjects = useFetch((s) => getSubjects(s), []);
  const [subject, setSubject] = useState("english");
  const [err, setErr] = useState("");
  return (
    <div className="lesson-card practice">
      <span className="lesson-icon">🎲</span>
      <span className="lesson-title">Practice test</span>
      <select value={subject} onChange={(e) => setSubject(e.target.value)} aria-label="Subject">
        {(subjects.data || []).filter((s) => s.id !== "activity").map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
      </select>
      <button className="btn small-btn" onClick={async () => {
        try { onMade(await generateTest({ level: child.level, subject, count: 6, title: "Practice" })); } catch (x) { setErr(x.message); }
      }}>Start</button>
      {err && <span className="form-error small">{err}</span>}
    </div>
  );
}

// ===================================================================== teachers
function TeacherView() {
  const { classes, refresh } = useAccount();
  const [classId, setClassId] = useState("");
  const [reload, setReload] = useState(0);
  useEffect(() => { if (!classId && classes.length) setClassId(classes[0].id); }, [classes, classId]);
  const cls = classes.find((c) => c.id === classId);
  const students = useFetch((s) => (classId ? getClassStudents(classId, s) : Promise.resolve(null)), [classId, reload]);
  const marks = useFetch((s) => (classId ? getClassMarks(classId, s) : Promise.resolve(null)), [classId, reload]);
  const tests = useFetch((s) => (cls ? listTestsByLevel(cls.level, s) : Promise.resolve([])), [cls?.level, reload]);

  return (
    <section className="pad progress-view">
      <div className="detail-head"><h2>👩‍🏫 My classes</h2></div>
      <div className="pills-row">
        {classes.map((c) => (
          <button key={c.id} className={`ql ${c.id === classId ? "active" : ""}`} onClick={() => setClassId(c.id)}>{c.name}</button>
        ))}
      </div>
      <NewClass onMade={async (c) => { await refresh(); setClassId(c.id); }} />

      {cls && (
        <>
          <div className="tip">Class code for parents: <strong className="code">{cls.joinCode}</strong> · {levelName(cls.level)}{cls.school ? ` · ${cls.school}` : ""}</div>

          <h3 className="section-title">🧒 Students ({students.data?.students?.length || 0})</h3>
          {students.data?.students?.length ? (
            <ul className="history">{students.data.students.map((s) => <li key={s.id}><span>{s.name}</span></li>)}</ul>
          ) : <p className="muted">Share the class code with parents. Their children appear here when they join.</p>}

          <h3 className="section-title">📝 Make a test</h3>
          <MakeTest cls={cls} onMade={() => setReload((r) => r + 1)} />
          {tests.data?.filter((t) => t.classId === cls.id).length > 0 && (
            <ul className="history">
              {tests.data.filter((t) => t.classId === cls.id).map((t) => (
                <li key={t.id}><span>📝 {t.title} · {t.questions.length} questions · {t.subject}</span><time>{when(t.createdAt)}</time></li>
              ))}
            </ul>
          )}

          <h3 className="section-title">✍️ Enter exam marks</h3>
          <EnterMarks students={students.data?.students || []} onSaved={() => setReload((r) => r + 1)} />

          <h3 className="section-title">🏅 Class marks</h3>
          <MarksTable marks={marks.data?.marks || []} names={marks.data?.names || {}} />
        </>
      )}
    </section>
  );
}

function NewClass({ onMade }) {
  const [f, setF] = useState({ name: "", level: "lkg", school: "" });
  const [err, setErr] = useState("");
  return (
    <form className="inline-form wrap" onSubmit={async (e) => {
      e.preventDefault();
      try { const c = await createClass(f); setF({ ...f, name: "" }); onMade(c); } catch (x) { setErr(x.message); }
    }}>
      <input placeholder="New class name, e.g. LKG A" value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} required maxLength={40} aria-label="Class name" />
      <select value={f.level} onChange={(e) => setF({ ...f, level: e.target.value })} aria-label="Level">
        {LEVELS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select>
      <input placeholder="School (optional)" value={f.school} onChange={(e) => setF({ ...f, school: e.target.value })} maxLength={80} aria-label="School" />
      <button className="btn">+ Create class</button>
      {err && <span className="form-error small">{err}</span>}
    </form>
  );
}

function MakeTest({ cls, onMade }) {
  const subjects = useFetch((s) => getSubjects(s), []);
  const [f, setF] = useState({ subject: "english", count: 8, title: "" });
  const [made, setMade] = useState(null);
  const [err, setErr] = useState("");
  return (
    <>
      <form className="inline-form wrap" onSubmit={async (e) => {
        e.preventDefault();
        try {
          const t = await generateTest({ ...f, level: cls.level, classId: cls.id, count: Number(f.count) });
          setMade(t); onMade();
        } catch (x) { setErr(x.message); }
      }}>
        <select value={f.subject} onChange={(e) => setF({ ...f, subject: e.target.value })} aria-label="Subject">
          {(subjects.data || []).filter((s) => s.id !== "activity").map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </select>
        <input type="number" min={3} max={20} value={f.count} onChange={(e) => setF({ ...f, count: e.target.value })} aria-label="Number of questions" />
        <input placeholder="Title (optional)" value={f.title} onChange={(e) => setF({ ...f, title: e.target.value })} maxLength={80} aria-label="Title" />
        <button className="btn">Generate from lessons</button>
        {err && <span className="form-error small">{err}</span>}
      </form>
      {made && (
        <div className="test-preview">
          <strong>{made.title}</strong> ({made.totalMarks} marks), now shown to children in {cls.name}
          <ol>{made.questions.map((q) => <li key={q.id}>{q.emoji} {q.prompt} <span className="muted">→ {q.answer}</span></li>)}</ol>
        </div>
      )}
    </>
  );
}

function EnterMarks({ students, onSaved }) {
  const [f, setF] = useState({ childId: "", examName: "Term 1", subject: "english", score: "", total: 20 });
  const [msg, setMsg] = useState("");
  if (!students.length) return <p className="muted">Students need to join before you can enter marks.</p>;
  return (
    <form className="inline-form wrap" onSubmit={async (e) => {
      e.preventDefault();
      try {
        await enterMarks({ ...f, childId: f.childId || students[0].id, score: Number(f.score), total: Number(f.total) });
        setMsg("Saved ✓"); setF({ ...f, score: "" }); onSaved();
      } catch (x) { setMsg(x.message); }
    }}>
      <select value={f.childId || students[0].id} onChange={(e) => setF({ ...f, childId: e.target.value })} aria-label="Student">
        {students.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
      </select>
      <input value={f.examName} onChange={(e) => setF({ ...f, examName: e.target.value })} required maxLength={80} aria-label="Exam name" />
      <select value={f.subject} onChange={(e) => setF({ ...f, subject: e.target.value })} aria-label="Subject">
        {["english", "hindi", "malayalam", "maths", "evs"].map((s) => <option key={s} value={s}>{s}</option>)}
      </select>
      <input type="number" min={0} placeholder="Score" value={f.score} onChange={(e) => setF({ ...f, score: e.target.value })} required aria-label="Score" />
      <span>/</span>
      <input type="number" min={1} value={f.total} onChange={(e) => setF({ ...f, total: e.target.value })} required aria-label="Total" />
      <button className="btn">Save marks</button>
      {msg && <span className="small muted">{msg}</span>}
    </form>
  );
}
