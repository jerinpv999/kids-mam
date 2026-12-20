import { useEffect, useState } from "react";
import { useFetch } from "../hooks/useFetch.js";
import { getLessons, getSubjects, logLearn } from "../lib/api.js";
import { useAccount } from "../lib/account.jsx";

export default function LearnView({ level, levelInfo, speech, onAsk, onTeach }) {
  const subjects = useFetch((s) => getSubjects(s), []);
  const [subject, setSubject] = useState("english");
  const [lessonId, setLessonId] = useState(null);
  const lessons = useFetch((s) => getLessons(level, subject, s), [level, subject]);

  useEffect(() => setLessonId(null), [level, subject]);
  const { activeChild } = useAccount();

  const subj = subjects.data?.find((s) => s.id === subject);
  const lesson = lessons.data?.lessons?.find((l) => l.id === lessonId);

  // learning history: record each lesson a signed-in child opens
  useEffect(() => {
    if (lesson && activeChild) logLearn({ childId: activeChild.id, kind: "lesson", subject, itemId: lesson.id, title: lesson.title });
  }, [lesson?.id, activeChild?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <section className="learn">
      <div className="subject-bar" role="tablist" aria-label="Subjects">
        {(subjects.data || []).map((s) => (
          <button key={s.id} role="tab" aria-selected={s.id === subject}
            className={`subject ${s.id === subject ? "active" : ""}`} style={{ "--c": s.color }}
            onClick={() => setSubject(s.id)}>
            <span className="subject-icon">{s.icon}</span>
            <span className="subject-name">{s.native}</span>
          </button>
        ))}
      </div>
      {subjects.error && <p className="muted pad">Could not load subjects. Is the backend running?</p>}

      {!lesson ? (
        <div className="pad">
          <h2 className="section-title">{subj?.name} · {levelInfo?.name}</h2>
          {lessons.loading && <div className="grid">{[1, 2, 3].map((i) => <div key={i} className="skeleton" />)}</div>}
          {lessons.error && <p className="muted">Could not load lessons.</p>}
          <div className="grid">
            {lessons.data?.lessons?.map((l) => (
              <button key={l.id} className="lesson-card" style={{ "--c": subj?.color }} onClick={() => setLessonId(l.id)}>
                <span className="lesson-icon">{l.icon}</span>
                <span className="lesson-title">{l.title}</span>
                <span className="lesson-count">{l.items.length} cards</span>
              </button>
            ))}
          </div>
        </div>
      ) : (
        <LessonDetail lesson={lesson} subject={subj} speech={speech} onBack={() => setLessonId(null)}
          onAsk={() => onAsk(`Tell me about ${lesson.title}.`, { subject: subj?.id === "activity" ? "" : subj?.id, topic: lesson.title })}
          onTeach={subj?.id === "activity" ? null : () => onTeach(subj.id, lesson.id)} />
      )}
    </section>
  );
}

function LessonDetail({ lesson, subject, speech, onBack, onAsk, onTeach }) {
  const [active, setActive] = useState(null);
  const { stop } = speech;
  useEffect(() => () => stop(), [stop]);
  const lang = subject?.lang || "en-IN";
  const noVoice = speech.supported && !speech.hasVoice(lang);

  const play = (i) => {
    setActive(i);
    speech.speak(lesson.items[i].speak, lang);
  };

  return (
    <div className="pad lesson-detail" style={{ "--c": subject?.color }}>
      <div className="detail-head">
        <button className="back" onClick={onBack}>← Back</button>
        <h2>{lesson.icon} {lesson.title}</h2>
        {onTeach && <button className="btn" onClick={onTeach}>🎓 Mam, teach me</button>}
        <button className="btn-ghost" onClick={onAsk}>💬 Ask Mam</button>
      </div>
      {lesson.tip && <p className="tip">💡 {lesson.tip}</p>}
      {speech.supported ? (
        <p className="muted small">Tap a card to hear it.{noVoice && " (This device has no voice for this language. Install one in your phone's speech settings.)"}</p>
      ) : (
        <p className="muted small">Read-aloud isn't supported in this browser.</p>
      )}
      <div className="cards">
        {lesson.items.map((c, i) => (
          <button key={i} className={`flash ${active === i ? "active" : ""} ${c.front.length > 14 ? "long" : ""}`} onClick={() => play(i)} lang={lang}>
            {c.emoji && <span className="flash-emoji" style={{ fontSize: emojiSize(c.emoji) }}>{c.emoji}</span>}
            <span className="flash-front" style={{ fontSize: frontSize(c.front) }}>{c.front}</span>
            {c.label && <span className="flash-label">{c.label}</span>}
            {c.extra && <span className="flash-extra">{c.extra}</span>}
          </button>
        ))}
      </div>
    </div>
  );
}

// Shrink long emoji rows (e.g. "🍎🍎🍎🍎🍎 ➕ 🍎🍎🍎🍎🍎") so they fit inside the card.
function emojiSize(e) {
  const n = [...e.replace(/\s|\u200d|\ufe0f/g, "")].length;
  return n <= 3 ? 34 : n <= 6 ? 26 : n <= 10 ? 19 : 15;
}

// Smaller text for sentences and reading passages.
function frontSize(t) {
  const n = [...t].length;
  return n <= 4 ? 30 : n <= 10 ? 24 : n <= 24 ? 19 : 16;
}
