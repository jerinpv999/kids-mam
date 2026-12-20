// All calls go to the Go backend only. VITE_API_BASE can point at another host if needed.
import { load, save } from "./storage.js";

const BASE = (import.meta.env.VITE_API_BASE || "") + "/api";
const TOKEN_KEY = "didi.token";

export const FALLBACK_LEVELS = [
  { id: "prekg", name: "Pre-KG", age: "2.5 to 3.5 years" },
  { id: "lkg", name: "LKG", age: "3.5 to 4.5 years" },
  { id: "ukg", name: "UKG", age: "4.5 to 5.5 years" },
  { id: "class1", name: "Class 1", age: "6 to 7 years" },
  { id: "class2", name: "Class 2", age: "7 to 8 years" },
  { id: "class3", name: "Class 3", age: "8 to 9 years" },
];

export const getToken = () => load(TOKEN_KEY, "");
export const setToken = (t) => save(TOKEN_KEY, t || "");

function headers(json = true) {
  const h = json ? { "Content-Type": "application/json" } : {};
  const t = getToken();
  if (t) h.Authorization = `Bearer ${t}`;
  return h;
}

async function request(method, path, body, signal) {
  const res = await fetch(BASE + path, {
    method,
    headers: headers(body !== undefined),
    body: body !== undefined ? JSON.stringify(body) : undefined,
    signal,
  });
  const data = await res.json().catch(() => ({}));
  if (res.status === 401 && getToken() && !path.startsWith("/auth/")) {
    setToken("");
    window.dispatchEvent(new Event("didi:signed-out"));
  }
  if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
  return data;
}

const get = (path, signal) => request("GET", path, undefined, signal);
const post = (path, body) => request("POST", path, body ?? {});
const q = encodeURIComponent;

// ---- content
export const getLevels = (signal) => get("/levels", signal);
export const getHealth = (signal) => get("/health", signal);
export const getSubjects = (signal) => get("/subjects", signal);
export const getLessons = (level, subject, signal) => get(`/lessons?level=${q(level)}&subject=${q(subject)}`, signal);
export const getStories = (level, signal) => get(`/stories?level=${q(level)}`, signal);
export const getSyllabus = (level, signal) => get(`/syllabus?level=${q(level)}`, signal);

// ---- accounts
export const register = (body) => post("/auth/register", body);
export const login = (body) => post("/auth/login", body);
export const getMe = (signal) => get("/auth/me", signal);
export const createChild = (body) => post("/children", body);
export const joinClass = (childId, code) => post(`/children/${q(childId)}/join`, { code });
export const getChildHistory = (childId, signal) => get(`/children/${q(childId)}/history`, signal);
export const getConversation = (id, signal) => get(`/conversations/${q(id)}/messages`, signal);
export const logLearn = (body) => post("/learn", body).catch(() => {}); // never interrupt learning

// ---- classes, tests and marks
export const listClasses = (signal) => get("/classes", signal);
export const createClass = (body) => post("/classes", body);
export const getClassStudents = (id, signal) => get(`/classes/${q(id)}/students`, signal);
export const getClassMarks = (id, signal) => get(`/classes/${q(id)}/marks`, signal);
export const listTests = (childId, signal) => get(`/tests?childId=${q(childId)}`, signal);
export const listTestsByLevel = (level, signal) => get(`/tests?level=${q(level)}`, signal);
export const getTest = (id, signal) => get(`/tests/${q(id)}`, signal);
export const generateTest = (body) => post("/tests/generate", body);
export const submitAttempt = (testId, body) => post(`/tests/${q(testId)}/attempts`, body);
export const enterMarks = (body) => post("/marks", body);
export const savePractice = (body) => post("/practice", body);

/**
 * Streams a chat reply. Calls onDelta(text) for each piece.
 * The backend sends Server-Sent Events: `data: {"delta":"…"}`, `event: meta` (saved conversation id),
 * `event: replace` (child-safety guard), `event: error`, and `data: [DONE]`.
 */
export async function streamChat({ level, persona, messages, signal, onDelta, onReplace, onMeta, language, voice, speaker, childId, conversationId, subject, topic }) {
  const res = await fetch(BASE + "/chat", {
    method: "POST",
    headers: headers(),
    body: JSON.stringify({ level, persona, messages, stream: true, language, voice, speaker: speaker || undefined, childId: childId || undefined, conversationId: conversationId || undefined, subject: subject || undefined, topic: topic || undefined }),
    signal,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.error || `Request failed (${res.status})`);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let event = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let nl;
    while ((nl = buffer.indexOf("\n")) >= 0) {
      const line = buffer.slice(0, nl).trim();
      buffer = buffer.slice(nl + 1);
      if (!line) { event = ""; continue; }
      if (line.startsWith("event:")) { event = line.slice(6).trim(); continue; }
      if (!line.startsWith("data:")) continue;
      const data = line.slice(5).trim();
      if (data === "[DONE]") return;
      let obj;
      try { obj = JSON.parse(data); } catch { continue; }
      if (event === "error") throw new Error(obj.error || "The AI had a problem.");
      // The backend's child-safety guard replaced an unsuitable answer: show the safe text instead.
      if (event === "replace") { onReplace?.(obj.text || ""); continue; }
      if (event === "meta") { onMeta?.(obj); continue; }
      if (obj.delta) onDelta(obj.delta);
    }
  }
}
