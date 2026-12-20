// Lenient answer checking for young children (spoken or typed answers).

const STOP = new Set(["a", "an", "the", "for", "as", "in", "is", "says", "say", "big", "small", "and", "of", "it", "this", "to", "on", "goes", "lives", "with"]);
const NUMS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
  "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"];

export function norm(s) {
  let t = String(s || "").toLowerCase().normalize("NFC").replace(/[\p{P}\p{S}]/gu, " ").replace(/\s+/g, " ").trim();
  // "five" -> "5" so spoken and typed numbers match
  t = t.split(" ").map((w) => { const i = NUMS.indexOf(w); return i >= 0 ? String(i) : w; }).join(" ");
  return t;
}

const isLatin = (s) => /^[\x00-\x7f]*$/.test(s);

/** The words that count as a right answer for a lesson card. */
export function answersFor(card) {
  const out = new Set();
  for (const raw of [card.label, card.front]) {
    if (!raw) continue;
    const n = norm(raw);
    if (n) out.add(n);
    for (const w of n.split(" ")) {
      if (!w || STOP.has(w)) continue;
      if (!isLatin(w) || w.length >= 2 || /\d/.test(w)) out.add(w);
    }
  }
  return [...out];
}

export function isCorrect(input, card) {
  const n = norm(input);
  if (!n) return false;
  const words = n.split(" ");
  for (const a of answersFor(card)) {
    if (n === a || words.includes(a)) return true;
    if (!isLatin(a) && (n.includes(a) || (n.length >= 2 && a.includes(n)))) return true; // Hindi / Malayalam
    if (a.length >= 4 && n.includes(a)) return true; // "it is an apple"
  }
  return false;
}

/** Short enough (one or two letters / digits) to practise writing on the pad. */
export function canWrite(text) {
  if (!text || /\p{Extended_Pictographic}/u.test(text)) return false;
  const seg = typeof Intl !== "undefined" && Intl.Segmenter ? [...new Intl.Segmenter(undefined, { granularity: "grapheme" }).segment(text.replace(/\s/g, ""))] : [...text.replace(/\s/g, "")];
  return seg.length >= 1 && seg.length <= 2;
}
