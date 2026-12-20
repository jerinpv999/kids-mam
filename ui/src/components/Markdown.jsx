// Small, safe markdown renderer: builds React elements, never uses innerHTML.
// Supports **bold**, "- " / "1. " lists, ## headings and line breaks.
function inline(text, keyBase) {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((p, i) =>
    p.startsWith("**") && p.endsWith("**") && p.length > 4 ? <strong key={`${keyBase}-${i}`}>{p.slice(2, -2)}</strong> : p
  );
}

export default function Markdown({ text }) {
  const blocks = [];
  let list = null;
  const flush = () => {
    if (list) {
      const Tag = list.type;
      blocks.push(<Tag key={`l${blocks.length}`}>{list.items}</Tag>);
      list = null;
    }
  };
  text.split("\n").forEach((line, i) => {
    const ul = line.match(/^\s*[-•*]\s+(.*)/);
    const ol = line.match(/^\s*\d+[.)]\s+(.*)/);
    const h = line.match(/^#{1,4}\s+(.*)/);
    if (ul || ol) {
      const type = ul ? "ul" : "ol";
      if (!list || list.type !== type) { flush(); list = { type, items: [] }; }
      list.items.push(<li key={i}>{inline((ul || ol)[1], i)}</li>);
      return;
    }
    flush();
    if (h) blocks.push(<p key={i} className="md-h">{inline(h[1], i)}</p>);
    else if (line.trim()) blocks.push(<p key={i}>{inline(line, i)}</p>);
  });
  flush();
  return <div className="md">{blocks}</div>;
}
