import { useCallback, useEffect, useRef, useState } from "react";

const Recognition = typeof window !== "undefined" ? window.SpeechRecognition || window.webkitSpeechRecognition : undefined;

/**
 * Speech-to-text with the browser's speech recognition (Chrome, Edge, Safari, Android).
 * Needs HTTPS or localhost, and microphone permission.
 */
export function useListen() {
  const [listening, setListening] = useState(false);
  const [interim, setInterim] = useState("");
  const [error, setError] = useState("");
  const recRef = useRef(null);

  useEffect(() => () => recRef.current?.abort(), []);

  const start = useCallback((lang, onFinal) => {
    if (!Recognition) return;
    recRef.current?.abort();
    const rec = new Recognition();
    rec.lang = lang;
    rec.interimResults = true;
    rec.continuous = false;
    rec.maxAlternatives = 1;
    let finalText = "";
    rec.onstart = () => { setListening(true); setInterim(""); setError(""); };
    rec.onresult = (e) => {
      let text = "";
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const r = e.results[i];
        if (r.isFinal) finalText += r[0].transcript;
        else text += r[0].transcript;
      }
      setInterim(finalText + text);
    };
    rec.onerror = (e) => {
      const msg = {
        "not-allowed": "Please allow the microphone so I can hear you.",
        "no-speech": "I didn't hear anything. Tap and try again!",
        "audio-capture": "No microphone found.",
        network: "Voice needs an internet connection in this browser.",
        "language-not-supported": "This browser can't listen in that language yet. Please type instead.",
      }[e.error];
      if (e.error !== "aborted") setError(msg || "Couldn't hear you. Please try again.");
    };
    rec.onend = () => {
      setListening(false);
      const text = finalText.trim();
      setInterim("");
      if (text) onFinal(text);
    };
    recRef.current = rec;
    try { rec.start(); } catch { setError("Microphone is busy. Try again."); }
  }, []);

  const stop = useCallback(() => recRef.current?.stop(), []);

  return { supported: Boolean(Recognition), listening, interim, error, start, stop, clearError: () => setError("") };
}
