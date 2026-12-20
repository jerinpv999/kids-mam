import { useCallback, useEffect, useRef, useState } from "react";
import { MacawStage } from "../lib/macawStage.js";
import { streamChat } from "../lib/api.js";
import { useListen } from "../hooks/useListen.js";
import { load, save } from "../lib/storage.js";
import { useAccount } from "../lib/account.jsx";

const LANGS = [
  { id: "en", label: "English", speech: "en-IN" },
  { id: "hi", label: "हिंदी", speech: "hi-IN" },
  { id: "ml", label: "മലയാളം", speech: "ml-IN" },
];

const GREETING = {
  en: "Hello! I am Mithu the macaw. Tap the big button and ask me anything!",
  hi: "नमस्ते! मैं मिठू तोता हूँ। बड़ा बटन दबाओ और मुझसे कुछ भी पूछो!",
  ml: "നമസ്കാരം! ഞാൻ മിഠു തത്തയാണ്. വലിയ ബട്ടൺ അമർത്തി എന്തും ചോദിക്കൂ!",
};

const ASK_IDEAS = {
  en: ["What sound does a cow make?", "Why do we brush our teeth?", "What is 2 + 3?", "What colour is a parrot?"],
  hi: ["गाय क्या देती है?", "आम किस रंग का होता है?", "तोता क्या खाता है?", "बारिश कहाँ से आती है?"],
  ml: ["ആനയ്ക്ക് എത്ര കാലുകൾ ഉണ്ട്?", "മഴ എവിടെ നിന്ന് വരുന്നു?", "തത്ത എന്ത് കഴിക്കും?", "മാങ്ങയുടെ നിറം എന്താണ്?"],
};

const UI_TEXT = {
  en: { tap: "Tap to talk", listening: "Listening…", thinking: "Mithu is thinking…", type: "Type instead" },
  hi: { tap: "बोलने के लिए दबाओ", listening: "सुन रहा हूँ…", thinking: "मिठू सोच रहा है…", type: "लिखकर पूछो" },
  ml: { tap: "സംസാരിക്കാൻ അമർത്തൂ", listening: "കേൾക്കുന്നു…", thinking: "മിഠു ആലോചിക്കുന്നു…", type: "ടൈപ്പ് ചെയ്യൂ" },
};

// Strip markdown and emoji so the voice reads clean words.
const speakable = (s) => s.replace(/[*_#`>|]/g, "").replace(/\p{Extended_Pictographic}/gu, "").replace(/\s+/g, " ").trim();

export default function TalkView({ level, levelInfo }) {
  const stageEl = useRef(null);
  const stage = useRef(null);
  const [modelState, setModelState] = useState("loading"); // loading | ready | error
  const [lang, setLang] = useState(() => load("didi.talkLang", "en"));
  const [muted, setMuted] = useState(false);
  const [question, setQuestion] = useState("");
  const [reply, setReply] = useState("");
  const [phase, setPhase] = useState("idle"); // idle | listening | thinking | talking
  const [typing, setTyping] = useState(false);
  const [text, setText] = useState("");
  const [error, setError] = useState("");
  const history = useRef([]);
  const convId = useRef(null);
  const { activeChild } = useAccount();
  useEffect(() => { history.current = []; convId.current = null; }, [activeChild?.id, level]);
  const abortRef = useRef(null);
  const speech = useRef({ queue: [], busy: false, started: false, streamDone: true, timer: null, gen: 0 });
  const listen = useListen();
  const L = LANGS.find((l) => l.id === lang) || LANGS[0];
  const ui = UI_TEXT[lang];

  useEffect(() => save("didi.talkLang", lang), [lang]);

  // ---- 3D stage
  useEffect(() => {
    const s = new MacawStage(stageEl.current, {
      onReady: (info) => { setModelState("ready"); console.info("[macaw] loaded", info); },
      onError: (e) => { console.error("macaw model:", e); setModelState("error"); },
      onPoke: () => pokeRef.current?.(),
    });
    stage.current = s;
    return () => { s.dispose(); stage.current = null; };
  }, []);

  const setStage = useCallback((p) => { setPhase(p); stage.current?.setState(p); }, []);

  // ---- speaking: a queue that says one sentence at a time, so Mithu starts talking before the
  // whole answer has arrived. If a language has no voice on this device, or speech fails, the beak
  // still moves for about as long as the words would take, while the text shows in the bubble.
  const finish = useCallback(() => {
    setStage("idle");
    stage.current?.play("happy");
  }, [setStage]);

  const speakOne = useCallback((sentence, gen) => new Promise((resolve) => {
    const clean = speakable(sentence);
    const est = Math.min(9000, 500 + clean.length * 70);
    const synth = window.speechSynthesis;
    const voices = synth?.getVoices() || [];
    const voice = voices.find((v) => v.lang === L.speech) || voices.find((v) => v.lang?.toLowerCase().startsWith(lang));
    const sp = speech.current;
    const done = () => { clearTimeout(sp.timer); if (sp.gen === gen) resolve(); };
    if (!clean) return resolve();
    if (muted || !synth || !voice) {
      sp.timer = setTimeout(done, est);
      return;
    }
    const u = new SpeechSynthesisUtterance(clean);
    u.lang = L.speech;
    u.voice = voice;
    u.rate = 0.92;
    u.pitch = 1.35; // a bright, birdy voice
    const t0 = performance.now();
    u.onboundary = () => stage.current?.wordPulse();
    u.onend = done;
    u.onerror = () => { // failed straight away: animate for the estimated time instead
      const left = est - (performance.now() - t0);
      clearTimeout(sp.timer);
      sp.timer = setTimeout(done, Math.max(0, left));
    };
    sp.timer = setTimeout(done, est * 2 + 3000); // safety net if the browser never fires onend
    synth.speak(u);
  }), [L.speech, lang, muted]);

  const pump = useCallback(async () => {
    const sp = speech.current;
    if (sp.busy) return;
    if (!sp.queue.length) {
      if (sp.streamDone && sp.started) { sp.started = false; finish(); }
      return;
    }
    sp.busy = true;
    sp.started = true;
    const gen = sp.gen;
    setStage("talking");
    await speakOne(sp.queue.shift(), gen);
    if (speech.current.gen !== gen) return; // stopped meanwhile
    sp.busy = false;
    pump();
  }, [finish, setStage, speakOne]);

  const say = useCallback((sentence) => {
    if (!speakable(sentence)) return;
    speech.current.queue.push(sentence);
    pump();
  }, [pump]);

  const stopAll = useCallback(() => {
    abortRef.current?.abort();
    window.speechSynthesis?.cancel();
    clearTimeout(speech.current.timer);
    speech.current = { queue: [], busy: false, started: false, streamDone: true, timer: null, gen: speech.current.gen + 1 };
    listen.stop();
    setStage("idle");
  }, [listen, setStage]);

  useEffect(() => () => { abortRef.current?.abort(); window.speechSynthesis?.cancel(); clearTimeout(speech.current.timer); }, []);

  // ---- asking
  const ask = useCallback(async (q) => {
    q = q.trim();
    if (!q) return;
    stopAll();
    setError("");
    setQuestion(q);
    setReply("");
    setStage("thinking");
    const messages = [...history.current, { role: "user", content: q }].slice(-8);
    const ctrl = new AbortController();
    abortRef.current = ctrl;
    speech.current.streamDone = false;
    let full = "";
    let pending = "";
    try {
      await streamChat({
        level, persona: "child", messages, language: lang, voice: true, signal: ctrl.signal,
        childId: activeChild?.id, conversationId: convId.current,
        onMeta: (m) => { if (m.conversationId) convId.current = m.conversationId; },
        onDelta: (d) => {
          full += d;
          pending += d;
          setReply(full);
          // speak each finished sentence (. ! ? or the Hindi full stop ।); keep the unfinished tail
          const parts = pending.split(/(?<=[.!?।])\s+/);
          pending = parts.pop();
          parts.forEach(say);
        },
        onReplace: (safe) => {
          // the guard caught something unsuitable: drop anything queued and say the safe answer
          window.speechSynthesis?.cancel();
          clearTimeout(speech.current.timer);
          const gen = speech.current.gen + 1;
          speech.current = { ...speech.current, queue: [], busy: false, gen };
          full = safe;
          pending = "";
          setReply(safe);
          say(safe);
        },
      });
      if (pending.trim()) say(pending);
      if (!full.trim()) throw new Error("Mithu didn't hear an answer. Please ask again!");
      history.current = [...messages, { role: "assistant", content: full }].slice(-8);
    } catch (e) {
      if (e.name !== "AbortError") {
        setError(e.message || "Something went wrong.");
        setStage("idle");
      }
    } finally {
      if (abortRef.current === ctrl) {
        speech.current.streamDone = true;
        pump();
      }
    }
  }, [lang, level, say, setStage, stopAll, pump, activeChild?.id]);

  const poke = () => {
    if (phase !== "idle") return;
    setQuestion("");
    setReply(GREETING[lang]);
    speech.current.streamDone = true;
    say(GREETING[lang]);
    stage.current?.play("wave");
  };
  const pokeRef = useRef(poke);
  pokeRef.current = poke;

  const mic = () => {
    if (listen.listening) return listen.stop();
    stopAll();
    // The first tap also "unlocks" speech on iOS/Chrome, which need a user gesture.
    window.speechSynthesis?.speak(new SpeechSynthesisUtterance(""));
    setStage("listening");
    setQuestion("");
    listen.start(L.speech, (finalText) => ask(finalText));
  };

  // if recognition ends without words, go back to idle
  useEffect(() => {
    if (!listen.listening && phase === "listening") setStage("idle");
  }, [listen.listening, phase, setStage]);

  const submitTyped = (e) => {
    e.preventDefault();
    if (!text.trim()) return;
    ask(text);
    setText("");
  };

  const bubble = phase === "thinking" && !reply ? ui.thinking : reply || GREETING[lang];
  const shownQuestion = listen.listening ? listen.interim || ui.listening : question;

  return (
    <section className="talk" aria-label="Talk to Mithu">
      <div className="talk-top">
        <div className="seg lang-seg" role="radiogroup" aria-label="Language">
          {LANGS.map((l) => (
            <button key={l.id} role="radio" aria-checked={l.id === lang}
              className={`seg-btn ${l.id === lang ? "active" : ""}`}
              onClick={() => { stopAll(); setLang(l.id); setReply(""); setQuestion(""); history.current = []; convId.current = null; }}>
              <span className="seg-main">{l.label}</span>
            </button>
          ))}
        </div>
        <button className="icon-btn" onClick={() => { setMuted((m) => !m); window.speechSynthesis?.cancel(); }}
          aria-label={muted ? "Turn sound on" : "Turn sound off"} title={muted ? "Sound off" : "Sound on"}>
          {muted ? "🔇" : "🔊"}
        </button>
      </div>

      <div className="stage">
        <div className="stage-canvas" ref={stageEl} />
        {modelState === "loading" && <div className="stage-msg">🦜 Loading Mithu…</div>}
        {modelState === "error" && <div className="stage-msg fallback-bird" aria-hidden="true">🦜</div>}

        <div className={`say-bubble ${phase}`} aria-live="polite" lang={lang}>
          <span className="say-name">Mithu</span>
          <p>{bubble}</p>
        </div>

        {shownQuestion && (
          <div className="child-says" lang={lang}><span aria-hidden="true">🧒</span> {shownQuestion}</div>
        )}
      </div>

      {(error || listen.error) && (
        <div className="alert" role="alert">
          ⚠️ {error || listen.error}
          <button className="link-btn" onClick={() => { setError(""); listen.clearError(); }}>OK</button>
        </div>
      )}

      <div className="ideas" lang={lang}>
        {ASK_IDEAS[lang].map((q) => (
          <button key={q} className="chip" onClick={() => ask(q)} disabled={phase === "thinking"}>{q}</button>
        ))}
      </div>

      <div className="talk-controls">
        {listen.supported && !typing ? (
          <>
            <button className="kbd-btn" onClick={() => setTyping(true)} aria-label={ui.type}>⌨️</button>
            <div className="mic-wrap">
              <button className={`mic ${phase}`} onClick={phase === "talking" || phase === "thinking" ? stopAll : mic}
                aria-label={phase === "talking" || phase === "thinking" ? "Stop" : ui.tap}>
                {phase === "listening" ? "👂" : phase === "talking" || phase === "thinking" ? "■" : "🎤"}
              </button>
              <span className="mic-label">
                {phase === "listening" ? ui.listening : phase === "thinking" ? ui.thinking : phase === "talking" ? "Stop" : ui.tap}
              </span>
            </div>
            <span className="kbd-btn ghost" aria-hidden="true" />
          </>
        ) : (
          <form className="composer talk-type" onSubmit={submitTyped}>
            {listen.supported && <button type="button" className="kbd-btn" onClick={() => setTyping(false)} aria-label="Use microphone">🎤</button>}
            <input value={text} onChange={(e) => setText(e.target.value)} maxLength={500} lang={lang}
              placeholder={ASK_IDEAS[lang][0]} aria-label="Ask Mithu" />
            <button type="submit" className="send" disabled={!text.trim() || phase === "thinking"} aria-label="Ask">➤</button>
          </form>
        )}
      </div>
      {!listen.supported && <p className="muted small center">Voice questions work in Chrome, Edge and Safari. You can type here.</p>}
      <p className="sr-only">{levelInfo?.name}</p>
    </section>
  );
}
