import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useFetch } from "../hooks/useFetch.js";
import { useListen } from "../hooks/useListen.js";
import { getLessons, getSubjects, savePractice, streamChat } from "../lib/api.js";
import { useAccount } from "../lib/account.jsx";
import { canWrite, isCorrect } from "../lib/grade.js";
import MamAvatar from "./MamAvatar.jsx";
import WritePad from "./WritePad.jsx";

const ROUND = 6; // cards taught per round
const QUESTIONS = 5; // questions asked per round

// What Mam says, by the subject's language.
const LINES = {
  en: { start: (t) => `Hello! Today we will learn ${t}. Listen carefully!`, check: "Now it's your turn. I will ask you some questions!",
    what: "What goes with this? Tell me!", read: "Can you read this for me?", pick: "Which one is it? Tap the right answer.",
    write: (x) => `Write ${x} on the board!`, yes: ["Yes! Very good!", "Super!", "Well done!", "Correct! Shabash!"],
    again: "Almost! Try once more.", hint: (x) => `It starts with ${x}.`, answer: (x) => `It is ${x}.`, writeAgain: "Nice try! Trace the dotted letter and try again.",
    done: (s, t) => `You got ${s} out of ${t}! Great learning today!`, back: "Now, back to our lesson!", ask: "Ask Mam by voice or type", resting: "Mam is resting for a moment. Let's keep learning!" },
  hi: { start: (t) => `नमस्ते! आज हम ${t} सीखेंगे। ध्यान से सुनो!`, check: "अब तुम्हारी बारी! मैं सवाल पूछूँगी।",
    what: "यह क्या है? बताओ!", read: "इसे पढ़ो!", pick: "सही जवाब पर टैप करो।",
    write: (x) => `बोर्ड पर ${x} लिखो!`, yes: ["शाबाश!", "बहुत बढ़िया!", "बिल्कुल सही!"],
    again: "थोड़ा और! फिर से कोशिश करो।", hint: (x) => `यह ${x} से शुरू होता है।`, answer: (x) => `यह ${x} है।`, writeAgain: "अच्छी कोशिश! बिंदु वाले अक्षर पर लिखो।",
    done: (s, t) => `तुमने ${t} में से ${s} सही किए! शाबाश!`, back: "अब वापस पाठ पर चलते हैं!", ask: "मैम से बोलकर या लिखकर पूछो", resting: "मैम थोड़ी देर आराम कर रही हैं। चलो पढ़ते रहें!" },
  ml: { start: (t) => `നമസ്കാരം! ഇന്ന് നമ്മൾ ${t} പഠിക്കും. ശ്രദ്ധിച്ച് കേൾക്കൂ!`, check: "ഇനി നിന്റെ ഊഴം! ഞാൻ ചോദ്യങ്ങൾ ചോദിക്കാം.",
    what: "ഇത് എന്താണ്? പറയൂ!", read: "ഇത് വായിക്കൂ!", pick: "ശരിയായ ഉത്തരത്തിൽ തൊടൂ.",
    write: (x) => `ബോർഡിൽ ${x} എഴുതൂ!`, yes: ["മിടുക്ക്!", "വളരെ നന്നായി!", "ശരിയാണ്!"],
    again: "കുറച്ചുകൂടി! ഒന്നുകൂടി ശ്രമിക്കൂ.", hint: (x) => `ഇത് ${x} കൊണ്ട് തുടങ്ങുന്നു.`, answer: (x) => `ഇത് ${x} ആണ്.`, writeAgain: "നല്ല ശ്രമം! കുത്തുകളുള്ള അക്ഷരത്തിന് മുകളിൽ എഴുതൂ.",
    done: (s, t) => `${t} ൽ ${s} ശരി! മിടുക്ക്!`, back: "ഇനി നമുക്ക് പാഠത്തിലേക്ക് മടങ്ങാം!", ask: "മാമിനോട് പറഞ്ഞോ എഴുതിയോ ചോദിക്കൂ", resting: "മാം ഒരു നിമിഷം വിശ്രമിക്കുന്നു. നമുക്ക് പഠനം തുടരാം!" },
};
const langKey = (bcp) => (bcp?.startsWith("hi") ? "hi" : bcp?.startsWith("ml") ? "ml" : "en");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const readFlag = (k, def) => { try { const v = localStorage.getItem(k); return v === null ? def : v === "1"; } catch { return def; } };
const saveFlag = (k, v) => { try { localStorage.setItem(k, v ? "1" : "0"); } catch { /* storage unavailable */ } };
const pickOne = (a) => a[Math.floor(Math.random() * a.length)];
const shuffle = (a) => [...a].sort(() => Math.random() - 0.5);

export default function ClassView({ level, levelInfo, speech, target, onTargetUsed }) {
  const subjects = useFetch((s) => getSubjects(s), []);
  const [subject, setSubject] = useState(target?.subject || "english");
  const [lessonId, setLessonId] = useState(target?.lessonId || null);
  const lessons = useFetch((s) => getLessons(level, subject, s), [level, subject]);

  useEffect(() => {
    if (target) { setSubject(target.subject); setLessonId(target.lessonId); onTargetUsed(); }
  }, [target, onTargetUsed]);
  useEffect(() => { if (!target) setLessonId(null); }, [level]); // eslint-disable-line react-hooks/exhaustive-deps

  const subj = subjects.data?.find((s) => s.id === subject);
  const lesson = lessons.data?.lessons?.find((l) => l.id === lessonId);

  if (lesson && subj) {
    return <ClassSession key={lesson.id + level} lesson={lesson} subject={subj} level={level} speech={speech} onExit={() => setLessonId(null)} />;
  }
  return (
    <section className="learn">
      <div className="class-hero">
        <MamAvatar size={92} />
        <div>
          <h2>Class with Mam</h2>
          <p className="muted">Mam teaches a lesson, then asks you questions. Answer by speaking, typing, tapping or writing!</p>
        </div>
      </div>
      <div className="subject-bar" role="tablist" aria-label="Subjects">
        {(subjects.data || []).filter((s) => s.id !== "activity").map((s) => (
          <button key={s.id} role="tab" aria-selected={s.id === subject} className={`subject ${s.id === subject ? "active" : ""}`}
            style={{ "--c": s.color }} onClick={() => { setSubject(s.id); setLessonId(null); }}>
            <span className="subject-icon">{s.icon}</span><span className="subject-name">{s.native}</span>
          </button>
        ))}
      </div>
      <div className="pad">
        <h2 className="section-title">Choose a lesson · {subj?.name} · {levelInfo?.name}</h2>
        {lessons.loading && <div className="grid">{[1, 2, 3].map((i) => <div key={i} className="skeleton" />)}</div>}
        <div className="grid">
          {lessons.data?.lessons?.map((l) => (
            <button key={l.id} className="lesson-card" style={{ "--c": subj?.color }} onClick={() => setLessonId(l.id)}>
              <span className="lesson-icon">{l.icon}</span>
              <span className="lesson-title">{l.title}</span>
              <span className="lesson-count">🎓 Start class</span>
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}

// ===================================================================== one class
function ClassSession({ lesson, subject, level, speech, onExit }) {
  const { activeChild } = useAccount();
  const lang = subject.lang || "en-IN";
  const L = LINES[langKey(lang)];
  const cards = useMemo(() => lesson.items.filter((c) => c.front), [lesson]);
  const [round, setRound] = useState(0);
  const roundCards = useMemo(() => cards.slice(round * ROUND, round * ROUND + ROUND), [cards, round]);
  const [phase, setPhase] = useState("intro"); // intro | teach | check | done
  const [i, setI] = useState(0);
  const [bubble, setBubble] = useState("");
  const [talking, setTalking] = useState(false);
  const [score, setScore] = useState(0);
  const [qs, setQs] = useState([]);
  const [tries, setTries] = useState(0);
  const [feedback, setFeedback] = useState(null); // "right" | "wrong" | null
  const [typed, setTyped] = useState("");
  const [showChoices, setShowChoices] = useState(false);
  const [asking, setAsking] = useState(false);
  const [question, setQuestion] = useState("");
  const [autoTeach, setAutoTeach] = useState(() => readFlag("km-auto-teach", true));
  const [autoListen, setAutoListen] = useState(() => readFlag("km-auto-listen", true));
  const [paused, setPaused] = useState(false);
  const started = useRef(Date.now());
  const pad = useRef(null);
  const sayGen = useRef(0);
  const flow = useRef(0); // auto-teach run id: changing it stops a running auto-teach
  const qToken = useRef(0); // id of the question being asked: stops a late auto-listen
  const listen = useListen();
  // always-fresh copies for callbacks that run later (speech results, timers)
  const listenRef = useRef(listen); listenRef.current = listen;
  const autoListenRef = useRef(autoListen); autoListenRef.current = autoListen;
  const answerRef = useRef(null);
  const sendRef = useRef(null);
  const startCheckRef = useRef(null);

  // ---- Mam speaks (with a timed fallback when the device has no voice for this language)
  const say = useCallback((text) => new Promise((resolve) => {
    const gen = ++sayGen.current;
    setBubble(text);
    setTalking(true);
    const finish = () => { if (sayGen.current === gen) setTalking(false); resolve(); };
    const synth = window.speechSynthesis;
    const voices = synth?.getVoices() || [];
    const voice = voices.find((v) => v.lang === lang) || voices.find((v) => v.lang?.slice(0, 2) === lang.slice(0, 2));
    const est = Math.min(7000, 600 + text.length * 60);
    if (!synth || !voice) { setTimeout(finish, est); return; }
    synth.cancel();
    const u = new SpeechSynthesisUtterance(text.replace(/[*_#]/g, ""));
    u.lang = lang; u.voice = voice; u.rate = 0.88; u.pitch = 1.1;
    let done = false;
    const end = () => { if (!done) { done = true; finish(); } };
    u.onend = end; u.onerror = () => setTimeout(end, est);
    setTimeout(end, est * 2 + 2000);
    synth.speak(u);
  }), [lang]);

  useEffect(() => () => { flow.current++; qToken.current++; sayGen.current++; window.speechSynthesis?.cancel(); listenRef.current.stop(); }, []);
  useEffect(() => { saveFlag("km-auto-teach", autoTeach); saveFlag("km-auto-listen", autoListen); }, [autoTeach, autoListen]);

  /** Stop whatever Mam is saying or doing (auto-teach, speech, listening). */
  const hush = useCallback(() => {
    flow.current++; qToken.current++; sayGen.current++;
    window.speechSynthesis?.cancel();
    listenRef.current.stop();
    setTalking(false);
  }, []);

  // ---- teaching
  const teachCard = useCallback((k) => {
    const c = roundCards[k];
    if (c) say(c.speak.endsWith(".") ? c.speak : c.speak + ".");
  }, [roundCards, say]);

  // auto teach: Mam goes through the cards one by one, pauses a little, then starts the questions
  const playFrom = useCallback(async (k) => {
    const my = ++flow.current;
    setPaused(false);
    for (let n = k; n < roundCards.length; n++) {
      setI(n);
      const c = roundCards[n];
      await say(c.speak.endsWith(".") ? c.speak : c.speak + ".");
      if (flow.current !== my) return;
      await sleep(1000);
      if (flow.current !== my) return;
    }
    startCheckRef.current();
  }, [roundCards, say]);

  const begin = () => {
    window.speechSynthesis?.speak(new SpeechSynthesisUtterance("")); // unlock speech on mobile
    setPhase("teach");
    setI(0);
    const my = ++flow.current;
    say(L.start(lesson.title)).then(() => {
      if (flow.current !== my) return;
      if (autoTeach) playFrom(0); else teachCard(0);
    });
  };

  const next = () => {
    hush(); setPaused(true);
    if (i < roundCards.length - 1) { setI(i + 1); teachCard(i + 1); return; }
    startCheck();
  };
  const again = () => { hush(); setPaused(true); teachCard(i); };
  const pause = () => { hush(); setPaused(true); };
  const resume = () => playFrom(i); // say the current card again, then go on by itself

  // ---- asking the child
  const makeQuestions = useCallback(() => {
    const pool = shuffle(roundCards).slice(0, Math.min(QUESTIONS, roundCards.length));
    const labels = [...new Set(cards.map((c) => c.label || c.front))];
    const cycle = level === "prekg" ? ["pick", "write"] : level === "lkg" ? ["pick", "say", "write"]
      : level === "ukg" ? ["say", "write", "pick"] : ["say", "pick", "say", "write"]; // Class 1-3: mostly say or type
    return pool.map((c, k) => {
      let type = cycle[k % cycle.length];
      const writable = canWrite(c.front) && ["english", "hindi", "malayalam", "maths"].includes(subject.id);
      if (type === "write" && !writable) type = "say";
      const answer = c.label || c.front;
      const options = shuffle([answer, ...shuffle(labels.filter((x) => x !== answer)).slice(0, 3)]);
      const showEmoji = Boolean(c.emoji && c.label);
      return { card: c, type, answer, options, showEmoji };
    });
  }, [cards, roundCards, level, subject.id]);

  const askQuestion = useCallback((q) => {
    const token = ++qToken.current;
    setTries(0); setFeedback(null); setTyped(""); setShowChoices(q.type === "pick"); pad.current?.clear();
    const prompt = q.type === "write" ? L.write(q.card.front) : q.type === "pick" ? L.pick : q.showEmoji ? L.what : L.read;
    say(prompt).then(() => {
      // auto-listen: after Mam asks a "say it" question the microphone opens by itself
      if (qToken.current !== token || q.type !== "say" || !autoListenRef.current || !listenRef.current.supported) return;
      listenRef.current.start(lang, (heard) => { setTyped(heard); answerRef.current?.(heard); });
    });
  }, [L, lang, say]);

  const startCheck = () => {
    const list = makeQuestions();
    setQs(list); setScore(0); setI(0); setPhase("check");
    const token = ++qToken.current;
    say(L.check).then(() => { if (qToken.current === token) askQuestion(list[0]); });
  };
  startCheckRef.current = startCheck;

  const finishRound = useCallback(async (finalScore) => {
    setPhase("done");
    await say(L.done(finalScore, qs.length));
    if (activeChild) {
      savePractice({ childId: activeChild.id, subject: subject.id, lessonId: lesson.id, title: lesson.title,
        score: finalScore, total: qs.length, seconds: Math.round((Date.now() - started.current) / 1000) }).catch(() => {});
    }
  }, [L, activeChild, lesson, qs.length, say, subject.id]);

  const goNext = useCallback((s) => {
    setTimeout(() => {
      if (i < qs.length - 1) { setI(i + 1); askQuestion(qs[i + 1]); } else finishRound(s);
    }, 1400);
  }, [askQuestion, finishRound, i, qs]);

  const judge = useCallback((ok) => {
    const q = qs[i];
    if (ok) {
      const s = score + (tries === 0 ? 1 : 0);
      setScore(s); setFeedback("right");
      say(`${pickOne(L.yes)} ${q.card.speak.replace(/\.$/, "")}.`).then(() => goNext(s));
      return;
    }
    setFeedback("wrong");
    if (tries === 0) {
      setTries(1);
      if (q.type === "write") { say(L.writeAgain); pad.current?.clear(); }
      else { setShowChoices(true); say(`${L.again} ${L.hint([...q.answer][0])}`); }
      return;
    }
    say(`${L.answer(q.answer)} ${q.card.speak.replace(/\.$/, "")}.`).then(() => goNext(score));
  }, [L, goNext, i, qs, say, score, tries]);

  const submitText = (text) => { if (text.trim()) judge(isCorrect(text, qs[i].card)); };
  answerRef.current = submitText;
  const speakAnswer = () => {
    if (listen.listening) return listen.stop();
    window.speechSynthesis?.cancel();
    listen.start(lang, (heard) => { setTyped(heard); answerRef.current?.(heard); });
  };

  // ---- the child asks Mam a question about this lesson, by voice or typing (answers stay on the lesson)
  const sendQuestion = async (text) => {
    const q = (text || "").trim();
    if (!q) return;
    hush();
    setQuestion(""); setAsking(false);
    let reply = "";
    setBubble("…"); setTalking(true);
    try {
      await streamChat({ level, persona: "child", voice: true, speaker: "mam", subject: subject.id, topic: lesson.title, childId: activeChild?.id,
        messages: [{ role: "user", content: q }], onDelta: (d) => { reply += d; setBubble(reply); }, onReplace: (t) => { reply = t; setBubble(t); } });
      await say(reply || L.back);
    } catch {
      await say(L.resting);
    }
    // go back to the lesson
    if (phase === "teach" && autoTeach) {
      await say(L.back);
      if (i < roundCards.length - 1) playFrom(i + 1); else startCheck();
    } else if (phase === "check" && qs[i]) {
      await say(L.back);
      askQuestion(qs[i]);
    }
  };
  sendRef.current = sendQuestion;

  const toggleAsk = () => {
    if (asking) { listen.stop(); setAsking(false); return; }
    hush(); setPaused(true); setAsking(true);
    askByVoice(); // open the microphone straight away; the child can also just type
  };
  const askByVoice = () => {
    if (!listen.supported) return;
    if (listen.listening) return listen.stop();
    window.speechSynthesis?.cancel();
    listen.start(lang, (heard) => { setQuestion(heard); sendRef.current?.(heard); });
  };
  const askBox = asking && (
    <form className="inline-form" onSubmit={(e) => { e.preventDefault(); sendQuestion(question); }}>
      {listen.supported && (
        <button type="button" className={`mic small ${listen.listening ? "listening" : ""}`} onClick={askByVoice} aria-label="Ask Mam by voice">
          {listen.listening ? "👂" : "🎤"}
        </button>
      )}
      <input autoFocus value={listen.listening ? listen.interim : question} onChange={(e) => setQuestion(e.target.value)}
        placeholder={listen.listening ? "I am listening…" : `${L.ask} · ${lesson.title}`} maxLength={300} aria-label="Your question" lang={lang} />
      <button className="btn">Ask</button>
    </form>
  );

  const c = phase === "teach" ? roundCards[i] : phase === "check" ? qs[i]?.card : null;
  const q = phase === "check" ? qs[i] : null;
  const hasMore = (round + 1) * ROUND < cards.length;

  return (
    <section className="pad class-session" style={{ "--c": subject.color }}>
      <div className="detail-head">
        <button className="back" onClick={() => { hush(); onExit(); }}>← Lessons</button>
        <h2>{lesson.icon} {lesson.title}</h2>
        {phase === "check" && <span className="pill-tag">⭐ {score} · question {i + 1}/{qs.length}</span>}
      </div>

      <div className="class-stage">
        <MamAvatar talking={talking} size={96} />
        <div className={`class-bubble ${talking ? "on" : ""}`} aria-live="polite" lang={lang}>{bubble || "…"}</div>
      </div>

      {phase === "intro" && (
        <div className="class-board center">
          <p className="board-big">{lesson.icon}</p>
          <p>{cards.length} cards · Mam teaches {Math.min(ROUND, cards.length)}, then asks {Math.min(QUESTIONS, Math.min(ROUND, cards.length))} questions.</p>
          <div className="auto-opts">
            <label className="auto-toggle">
              <input type="checkbox" checked={autoTeach} onChange={(e) => setAutoTeach(e.target.checked)} />
              <span><b>▶ Auto teach</b> · Mam goes through all the cards by herself</span>
            </label>
            {listen.supported && (
              <label className="auto-toggle">
                <input type="checkbox" checked={autoListen} onChange={(e) => setAutoListen(e.target.checked)} />
                <span><b>🎤 Auto listen</b> · the microphone opens after Mam asks, so you can just say the answer</span>
              </label>
            )}
          </div>
          <button className="btn big-btn" onClick={begin}>🎓 Start class</button>
        </div>
      )}

      {phase === "teach" && c && (
        <>
          <div className="class-board center" lang={lang}>
            {c.emoji && <div className="board-emoji">{c.emoji}</div>}
            <div className="board-big">{c.front}</div>
            {c.label && <div className="board-label">{c.label}</div>}
            {c.extra && <div className="muted">{c.extra}</div>}
            <div className="dots-row" aria-hidden="true">{roundCards.map((_, k) => <span key={k} className={k <= i ? "on" : ""} />)}</div>
          </div>
          <div className="reader-nav">
            {autoTeach && (paused
              ? <button className="btn-ghost" onClick={resume}>▶ Continue</button>
              : <button className="btn-ghost" onClick={pause}>⏸ Pause</button>)}
            <button className="btn-ghost" onClick={again}>🔁 Again</button>
            <button className="btn-ghost" onClick={toggleAsk}>✋ Ask Mam {listen.supported ? "🎤" : ""}</button>
            <button className="btn" onClick={next}>{i < roundCards.length - 1 ? "Next ▶" : "Questions ✏️"}</button>
          </div>
          {askBox}
        </>
      )}

      {phase === "check" && q && (
        <>
          <div className={`class-board center ${feedback || ""}`} lang={lang}>
            {q.type === "write" ? (
              <WritePad ref={pad} text={q.card.front} guide={level === "prekg" ? 0.35 : level === "lkg" ? 0.22 : level === "ukg" ? 0.12 : 0.07} size={Math.min(300, window.innerWidth - 80)} />
            ) : (
              <>
                {/* always show the word with its picture, so grammar and vocabulary questions are both clear */}
                {q.card.emoji && <div className={`board-emoji ${q.showEmoji ? "" : "small"}`}>{q.card.emoji}</div>}
                <div className="board-big">{q.card.front}</div>
              </>
            )}
            {feedback === "right" && <div className="feedback ok">⭐ {pickOne(L.yes)}</div>}
            {feedback === "wrong" && tries > 0 && <div className="feedback no">💡 {L.again}</div>}
          </div>

          {q.type === "write" ? (
            <div className="reader-nav">
              <button className="btn-ghost" onClick={() => pad.current?.clear()}>🧽 Clear</button>
              <button className="btn" onClick={() => judge(pad.current?.check().ok)}>✅ Check</button>
            </div>
          ) : (
            <>
              {showChoices && (
                <div className="test-opts">
                  {q.options.map((o) => <button key={o} className="test-opt" onClick={() => judge(o === q.answer)} lang={lang}>{o}</button>)}
                </div>
              )}
              <form className="answer-row" onSubmit={(e) => { e.preventDefault(); submitText(typed); }}>
                {listen.supported && (
                  <button type="button" className={`mic small ${listen.listening ? "listening" : ""}`} onClick={speakAnswer} aria-label="Say the answer">
                    {listen.listening ? "👂" : "🎤"}
                  </button>
                )}
                <input value={listen.listening ? listen.interim : typed} onChange={(e) => setTyped(e.target.value)} placeholder="Say or type the answer"
                  aria-label="Your answer" lang={lang} />
                <button className="btn">Answer</button>
                {!showChoices && <button type="button" className="btn-ghost" onClick={() => setShowChoices(true)}>Show choices</button>}
              </form>
              {listen.error && <p className="form-error small">{listen.error}</p>}
            </>
          )}
          <div className="reader-nav">
            <button className="btn-ghost" onClick={toggleAsk}>✋ Ask Mam {listen.supported ? "🎤" : ""}</button>
          </div>
          {askBox}
        </>
      )}

      {phase === "done" && (
        <div className="class-board center">
          <div className="test-stars">{"⭐".repeat(score >= qs.length * 0.9 ? 3 : score >= qs.length * 0.6 ? 2 : score > 0 ? 1 : 0) || "🌱"}</div>
          <h3>{score} / {qs.length}</h3>
          {!activeChild && <p className="muted small">Sign in on the Progress tab to save scores.</p>}
          <div className="row-btns">
            <button className="btn-ghost" onClick={() => { setPhase("intro"); setI(0); }}>🔁 Again</button>
            {hasMore && <button className="btn" onClick={() => { setRound(round + 1); setPhase("intro"); setI(0); }}>Next cards ▶</button>}
            <button className="btn-ghost" onClick={onExit}>Choose lesson</button>
          </div>
        </div>
      )}
    </section>
  );
}
