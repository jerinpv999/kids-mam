import { useEffect, useState } from "react";
import { useFetch } from "../hooks/useFetch.js";
import { getStories, logLearn } from "../lib/api.js";
import { useAccount } from "../lib/account.jsx";

const isHindi = (s) => /[\u0900-\u097F]/.test(s);
const isMalayalam = (s) => /[\u0D00-\u0D7F]/.test(s);
const langOf = (s) => (isMalayalam(s) ? "ml-IN" : isHindi(s) ? "hi-IN" : "en-IN");

export default function StoriesView({ level, levelInfo, speech, onAsk }) {
  const res = useFetch((s) => getStories(level, s), [level]);
  const [storyId, setStoryId] = useState(null);
  useEffect(() => setStoryId(null), [level]);

  const story = res.data?.stories?.find((s) => s.id === storyId);
  if (story) return <StoryReader story={story} speech={speech} onBack={() => setStoryId(null)} onAsk={onAsk} />;

  return (
    <section className="pad stories">
      <h2 className="section-title">Stories for {levelInfo?.name}</h2>
      {res.loading && <div className="grid">{[1, 2, 3].map((i) => <div key={i} className="skeleton tall" />)}</div>}
      {res.error && <p className="muted">Could not load stories. Is the backend running?</p>}
      <div className="grid">
        {res.data?.stories?.map((s) => (
          <button key={s.id} className="story-card" onClick={() => setStoryId(s.id)}>
            <span className="story-emoji">{s.emoji}</span>
            <span className="story-title">{s.title}</span>
            <span className="story-meta">{s.theme} · {s.minutes} min</span>
          </button>
        ))}
      </div>
    </section>
  );
}

function StoryReader({ story, speech, onBack, onAsk }) {
  const total = story.pages.length;
  const [page, setPage] = useState(0); // page === total shows the moral and questions
  const atEnd = page === total;
  const { activeChild } = useAccount();
  useEffect(() => {
    if (atEnd && activeChild) logLearn({ childId: activeChild.id, kind: "story", subject: "stories", itemId: story.id, title: story.title, completed: true });
  }, [atEnd, activeChild?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  const { stop } = speech; // stable callback: stop reading only when leaving the story
  useEffect(() => () => stop(), [stop]);
  useEffect(() => {
    const onKey = (e) => {
      if (e.key === "ArrowRight") setPage((p) => Math.min(p + 1, total));
      if (e.key === "ArrowLeft") setPage((p) => Math.max(p - 1, 0));
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [total]);

  const read = () => {
    const text = atEnd ? `${story.moral}` : story.pages[page];
    speech.speak(text, langOf(text));
  };

  return (
    <section className="pad reader">
      <div className="detail-head">
        <button className="back" onClick={() => { speech.stop(); onBack(); }}>← Stories</button>
        <h2>{story.emoji} {story.title}</h2>
      </div>

      <div className="progress" aria-hidden="true">
        {Array.from({ length: total + 1 }).map((_, i) => <span key={i} className={i <= page ? "on" : ""} />)}
      </div>

      <article className="page" key={page} lang={langOf(atEnd ? story.moral : story.pages[page])}>
        {!atEnd ? (
          <>
            <div className="page-emoji">{story.emoji}</div>
            <p className="page-text">{story.pages[page]}</p>
            <p className="page-num">{page + 1} / {total}</p>
          </>
        ) : (
          <>
            <div className="page-emoji">⭐</div>
            <p className="moral"><strong>Moral:</strong> {story.moral}</p>
            <h3>Let's talk</h3>
            <ol className="questions">{story.questions.map((q) => <li key={q}>{q}</li>)}</ol>
            <button className="btn" onClick={() => onAsk("Ask me a question about the story.", { subject: "stories", topic: story.title })}>
              💬 Talk about it with Mam
            </button>
          </>
        )}
      </article>

      <div className="reader-nav">
        <button className="btn-ghost" onClick={() => setPage((p) => Math.max(p - 1, 0))} disabled={page === 0}>◀ Back</button>
        {speech.supported && (
          <button className="btn-ghost" onClick={speech.speaking ? speech.stop : read} aria-label="Read aloud">
            {speech.speaking ? "⏹ Stop" : "🔊 Read"}
          </button>
        )}
        {atEnd ? (
          <button className="btn" onClick={() => setPage(0)}>↺ Again</button>
        ) : (
          <button className="btn" onClick={() => setPage((p) => p + 1)}>{page === total - 1 ? "Finish ⭐" : "Next ▶"}</button>
        )}
      </div>
    </section>
  );
}
