import { lazy, Suspense, useCallback, useEffect, useMemo, useState } from "react";
import Header from "./components/Header.jsx";
import Sidebar from "./components/Sidebar.jsx";
import Tabs from "./components/Tabs.jsx";
import ChatView from "./components/ChatView.jsx";
import LearnView from "./components/LearnView.jsx";
import StoriesView from "./components/StoriesView.jsx";
import ProgressView from "./components/ProgressView.jsx";
import ClassView from "./components/ClassView.jsx";
import { useAccount } from "./lib/account.jsx";

// three.js is large, so the 3D macaw screen loads only when the Talk tab is opened.
const TalkView = lazy(() => import("./components/TalkView.jsx"));
import { useChat } from "./hooks/useChat.js";
import { useSpeech } from "./hooks/useSpeech.js";
import { FALLBACK_LEVELS, getHealth, getLevels } from "./lib/api.js";
import { load, save } from "./lib/storage.js";

export default function App() {
  const [levels, setLevels] = useState(FALLBACK_LEVELS);
  const [level, setLevel] = useState(() => load("didi.level", "lkg"));
  const [persona, setPersona] = useState(() => load("didi.persona", "child"));
  const [tab, setTab] = useState(() => load("didi.tab", "talk"));
  const [menuOpen, setMenuOpen] = useState(false);
  const [health, setHealth] = useState(null);
  const [pending, setPending] = useState(null);

  const { activeChild } = useAccount();
  // the class level follows the selected child
  useEffect(() => { if (activeChild?.level) setLevel(activeChild.level); }, [activeChild?.id, activeChild?.level]);
  const [chatSubject, setChatSubject] = useState(() => load("didi.chatSubject", "english"));
  const [chatTopic, setChatTopic] = useState("");
  const [classTarget, setClassTarget] = useState(null);
  useEffect(() => save("didi.chatSubject", chatSubject), [chatSubject]);
  const chat = useChat(level, persona, activeChild?.id, chatSubject, chatTopic);
  const speech = useSpeech();
  const levelInfo = useMemo(() => levels.find((l) => l.id === level), [levels, level]);

  useEffect(() => save("didi.level", level), [level]);
  useEffect(() => save("didi.persona", persona), [persona]);
  useEffect(() => save("didi.tab", tab), [tab]);

  useEffect(() => {
    const ctrl = new AbortController();
    getLevels(ctrl.signal).then((l) => Array.isArray(l) && l.length && setLevels(l)).catch(() => {});
    return () => ctrl.abort();
  }, []);

  useEffect(() => {
    let alive = true;
    const check = () =>
      getHealth()
        .then((h) => alive && setHealth(h))
        .catch(() => alive && setHealth({ offline: true }));
    check();
    const id = setInterval(check, 15000);
    return () => { alive = false; clearInterval(id); };
  }, []);

  // Close the drawer with Escape
  useEffect(() => {
    const onKey = (e) => e.key === "Escape" && setMenuOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const stopSpeech = speech.stop;
  // "Ask Mam" from a lesson or story: open the chat on that subject (and lesson / story)
  const askMam = useCallback((question, ctx = {}) => {
    stopSpeech();
    if (ctx.subject) { setChatSubject(ctx.subject); setChatTopic(ctx.topic || ""); }
    setPending({ id: Date.now(), text: question });
    setTab("chat");
  }, [stopSpeech]);
  const teachMe = useCallback((subject, lessonId) => { stopSpeech(); setClassTarget({ subject, lessonId }); setTab("class"); }, [stopSpeech]);
  const clearTarget = useCallback(() => setClassTarget(null), []);

  const clearPending = useCallback(() => setPending(null), []);

  return (
    <div className="app">
      <Header health={health} onMenu={() => setMenuOpen(true)} levelName={levelInfo?.name} />
      <div className="body">
        <Sidebar
          levels={levels}
          level={level}
          onLevel={(l) => { setLevel(l); setMenuOpen(false); }}
          persona={persona}
          onPersona={(p) => { setPersona(p); setMenuOpen(false); }}
          open={menuOpen}
          onClose={() => setMenuOpen(false)}
        />
        <main className="main">
          {/* Quick class switch for phones (the sidebar is a drawer there) */}
          <div className="quick-levels" role="radiogroup" aria-label="Class">
            {levels.map((l) => (
              <button key={l.id} role="radio" aria-checked={l.id === level}
                className={`ql ${l.id === level ? "active" : ""}`} onClick={() => setLevel(l.id)}>{l.name}</button>
            ))}
          </div>
          <Tabs tab={tab} onTab={setTab} />
          <div className="view">
            {tab === "talk" && (
              <Suspense fallback={<div className="stage-msg static">🦜 Loading Mithu…</div>}>
                <TalkView level={level} levelInfo={levelInfo} />
              </Suspense>
            )}
            {tab === "class" && <ClassView level={level} levelInfo={levelInfo} speech={speech} target={classTarget} onTargetUsed={clearTarget} />}
            {tab === "learn" && <LearnView level={level} levelInfo={levelInfo} speech={speech} onAsk={askMam} onTeach={teachMe} />}
            {tab === "stories" && <StoriesView level={level} levelInfo={levelInfo} speech={speech} onAsk={askMam} />}
            {tab === "progress" && <ProgressView />}
            {tab === "chat" && (
              <ChatView chat={chat} level={level} persona={persona} levelInfo={levelInfo}
                pending={pending} onPendingDone={clearPending}
                subject={chatSubject} topic={chatTopic} onSubject={(s) => { setChatSubject(s); setChatTopic(""); }} />
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
