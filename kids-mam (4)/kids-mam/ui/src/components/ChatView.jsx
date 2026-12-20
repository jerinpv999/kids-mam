import { useEffect, useRef, useState } from "react";
import Markdown from "./Markdown.jsx";
import { SUGGESTIONS, SUBJECT_SUGGESTIONS } from "../lib/prompts.js";

import { useFetch } from "../hooks/useFetch.js";
import { getSubjects } from "../lib/api.js";

export default function ChatView({ chat, level, persona, levelInfo, pending, onPendingDone, subject, topic, onSubject }) {
  const subjects = useFetch((s) => getSubjects(s), []);
  const subjectList = [...(subjects.data || []).filter((s) => s.id !== "activity"), { id: "stories", name: "Stories", native: "Stories", icon: "📖", color: "#f4845f" }];
  const subjectName = subjectList.find((s) => s.id === subject)?.name || subject;
  const { messages, busy, error, send, stop, clear, dismissError } = chat;
  const [text, setText] = useState("");
  const listRef = useRef(null);
  const inputRef = useRef(null);

  // A question sent from Learn or Stories ("Ask Mam"). The ref makes sure it is sent once,
  // even when React runs effects twice in development.
  const handled = useRef(null);
  useEffect(() => {
    if (pending && !busy && handled.current !== pending.id) {
      handled.current = pending.id;
      send(pending.text);
      onPendingDone();
    }
  }, [pending, busy, send, onPendingDone]);

  useEffect(() => {
    const el = listRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [messages]);

  const submit = (e) => {
    e?.preventDefault();
    if (!text.trim() || busy) return;
    send(text);
    setText("");
    if (inputRef.current) inputRef.current.style.height = "auto";
  };

  const suggestions = persona === "child" ? SUBJECT_SUGGESTIONS[subject] || SUGGESTIONS.child[level] : SUGGESTIONS[persona]?.[level] || [];

  return (
    <section className="chat" aria-label="Chat with Mam">
      {persona === "child" && (
        <div className="subject-bar compact" role="tablist" aria-label="Talk about">
          {subjectList.map((s) => (
            <button key={s.id} role="tab" aria-selected={s.id === subject} className={`subject ${s.id === subject ? "active" : ""}`}
              style={{ "--c": s.color }} onClick={() => onSubject(s.id)} disabled={busy}>
              <span className="subject-icon">{s.icon}</span><span className="subject-name">{s.native}</span>
            </button>
          ))}
        </div>
      )}
      <div className="chat-bar">
        <span className="pill-tag">{persona === "child" ? `🧒 ${subjectName}${topic ? `: ${topic}` : ""}` : "👩‍🏫 Teacher mode"} · {levelInfo?.name}</span>
        {messages.length > 0 && <button className="link-btn" onClick={clear}>New chat</button>}
      </div>

      <div className="messages" ref={listRef} aria-live="polite">
        {messages.length === 0 ? (
          <div className="welcome">
            <div className="welcome-emoji">{persona === "child" ? "🧒" : "👩‍🏫"}</div>
            <h2>{persona === "child" ? "Namaste! I am Mam." : "How can I help your class?"}</h2>
            <p>{persona === "child"
              ? `Let's talk about ${subjectName}! Ask me anything about it.`
              : "Ask for lesson plans, Montessori presentations, worksheets or assessments."}</p>
          </div>
        ) : (
          messages.map((m, i) => (
            <div key={i} className={`bubble-row ${m.role}`}>
              {m.role === "assistant" && <span className="avatar" aria-hidden="true">🌼</span>}
              <div className={`bubble ${m.role} ${m.streaming ? "streaming" : ""}`}>
                {m.role === "assistant" ? (m.content ? <Markdown text={m.content} /> : <span className="dots"><i /><i /><i /></span>)
                  : m.content}
              </div>
            </div>
          ))
        )}
      </div>

      {error && (
        <div className="alert" role="alert">
          ⚠️ {error}
          <button className="link-btn" onClick={dismissError}>Dismiss</button>
        </div>
      )}

      {messages.length === 0 && (
        <div className="suggestions">
          {suggestions.map((q) => (
            <button key={q} className="chip" onClick={() => send(q)} disabled={busy}>{q}</button>
          ))}
        </div>
      )}

      <form className="composer" onSubmit={submit}>
        <textarea
          ref={inputRef}
          rows={1}
          maxLength={2000}
          value={text}
          placeholder={persona === "child" ? "Ask Mam anything…" : "Ask about a lesson or worksheet…"}
          onChange={(e) => {
            setText(e.target.value);
            e.target.style.height = "auto";
            e.target.style.height = Math.min(e.target.scrollHeight, 140) + "px";
          }}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) submit(e);
          }}
          aria-label="Message"
        />
        {busy ? (
          <button type="button" className="send stop" onClick={stop} aria-label="Stop">■</button>
        ) : (
          <button type="submit" className="send" disabled={!text.trim()} aria-label="Send">➤</button>
        )}
      </form>
    </section>
  );
}
