import { useCallback, useRef, useState } from "react";
import { streamChat } from "../lib/api.js";

/** Keeps a separate conversation for each class + mode, and streams replies from the backend. */
export function useChat(level, persona, childId, subject, topic) {
  // kid mode keeps one conversation per subject; teacher mode ignores the subject
  const subj = persona === "child" ? subject || "" : "";
  const key = `${childId || "guest"}:${level}:${persona}:${subj}:${subj ? topic || "" : ""}`;
  const [threads, setThreads] = useState({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const abortRef = useRef(null);
  const convIds = useRef({}); // saved conversation per thread (signed-in users)

  const messages = threads[key] || [];

  const update = useCallback((k, fn) => setThreads((t) => ({ ...t, [k]: fn(t[k] || []) })), []);

  const send = useCallback(
    async (text) => {
      text = text.trim();
      if (!text || busy) return;
      const k = key;
      const history = [...(threads[k] || []), { role: "user", content: text }];
      update(k, () => [...history, { role: "assistant", content: "", streaming: true }]);
      setBusy(true);
      setError("");
      const ctrl = new AbortController();
      abortRef.current = ctrl;
      let reply = "";
      try {
        await streamChat({
          level,
          persona,
          childId,
          subject: subj,
          topic: subj ? topic : "",
          conversationId: convIds.current[k],
          onMeta: (m) => { if (m.conversationId) convIds.current[k] = m.conversationId; },
          messages: history.map(({ role, content }) => ({ role, content })),
          signal: ctrl.signal,
          onDelta: (d) => {
            reply += d;
            update(k, (m) => [...m.slice(0, -1), { role: "assistant", content: reply, streaming: true }]);
          },
          onReplace: (safe) => {
            reply = safe;
            update(k, (m) => [...m.slice(0, -1), { role: "assistant", content: reply, streaming: true }]);
          },
        });
        if (!reply) throw new Error("No answer came back. Please try again.");
        update(k, (m) => [...m.slice(0, -1), { role: "assistant", content: reply }]);
      } catch (e) {
        if (e.name === "AbortError") {
          // keep what arrived; drop the question if nothing came back
          update(k, (m) => (reply ? [...m.slice(0, -1), { role: "assistant", content: reply }] : m.slice(0, -2)));
        } else {
          update(k, (m) => m.slice(0, -2)); // remove the unanswered turn so history stays valid
          setError(e.message || "Something went wrong.");
        }
      } finally {
        setBusy(false);
        abortRef.current = null;
      }
    },
    [busy, key, level, persona, childId, subj, topic, threads, update]
  );

  const stop = useCallback(() => abortRef.current?.abort(), []);
  const clear = useCallback(() => { stop(); update(key, () => []); delete convIds.current[key]; setError(""); }, [key, stop, update]);

  return { messages, busy, error, send, stop, clear, dismissError: () => setError("") };
}
