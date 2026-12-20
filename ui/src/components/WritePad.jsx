import { forwardRef, useCallback, useEffect, useImperativeHandle, useRef } from "react";

const FONT = (px) => `700 ${px}px "Nunito", "Noto Sans Devanagari", "Noto Sans Malayalam", system-ui, sans-serif`;

/**
 * A finger-writing pad with a faint guide of the letter or number. check() compares the drawing with
 * the letter's shape: enough of the letter must be covered, and most of the ink must be on the letter.
 */
const WritePad = forwardRef(function WritePad({ text, guide = 0.25, size = 300 }, ref) {
  const guideRef = useRef(null);
  const drawRef = useRef(null);
  const drawing = useRef(false);
  const last = useRef(null);
  const brush = Math.round(size * 0.075);

  const fontPx = useCallback((ctx) => {
    let px = size * 0.72;
    ctx.font = FONT(px);
    const w = ctx.measureText(text).width;
    if (w > size * 0.85) px *= (size * 0.85) / w;
    return px;
  }, [size, text]);

  const paintGlyph = useCallback((ctx, mode) => {
    ctx.clearRect(0, 0, size, size);
    ctx.font = FONT(fontPx(ctx));
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    if (mode === "guide") {
      ctx.fillStyle = `rgba(42,157,143,${guide})`;
      ctx.fillText(text, size / 2, size / 2 + size * 0.04);
      return;
    }
    ctx.fillStyle = "#000";
    ctx.strokeStyle = "#000";
    ctx.lineJoin = "round";
    if (mode === "tolerant") {
      ctx.lineWidth = brush * 2.2;
      ctx.strokeText(text, size / 2, size / 2 + size * 0.04);
    }
    ctx.fillText(text, size / 2, size / 2 + size * 0.04);
  }, [brush, fontPx, guide, size, text]);

  const clear = useCallback(() => {
    const c = drawRef.current;
    c?.getContext("2d").clearRect(0, 0, size, size);
  }, [size]);

  useEffect(() => {
    for (const c of [guideRef.current, drawRef.current]) {
      if (!c) continue;
      c.width = size;
      c.height = size;
    }
    paintGlyph(guideRef.current.getContext("2d"), "guide");
    clear();
  }, [text, size, guide, paintGlyph, clear]);

  const pos = (e) => {
    const r = drawRef.current.getBoundingClientRect();
    return [((e.clientX - r.left) / r.width) * size, ((e.clientY - r.top) / r.height) * size];
  };
  const down = (e) => {
    e.preventDefault();
    drawRef.current.setPointerCapture?.(e.pointerId);
    drawing.current = true;
    last.current = pos(e);
    stroke(last.current, last.current);
  };
  const move = (e) => {
    if (!drawing.current) return;
    const p = pos(e);
    stroke(last.current, p);
    last.current = p;
  };
  const up = () => { drawing.current = false; };
  const stroke = (a, b) => {
    const ctx = drawRef.current.getContext("2d");
    ctx.strokeStyle = "#e5486b";
    ctx.lineWidth = brush;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.beginPath();
    ctx.moveTo(a[0], a[1]);
    ctx.lineTo(b[0], b[1]);
    ctx.stroke();
  };

  useImperativeHandle(ref, () => ({
    clear,
    /** returns { ok, coverage, precision, inked } */
    check() {
      const N = 64;
      const sample = (canvas) => {
        const s = document.createElement("canvas");
        s.width = s.height = N;
        const g = s.getContext("2d");
        g.drawImage(canvas, 0, 0, N, N);
        const d = g.getImageData(0, 0, N, N).data;
        const out = new Uint8Array(N * N);
        for (let i = 0; i < N * N; i++) out[i] = d[i * 4 + 3] > 60 ? 1 : 0;
        return out;
      };
      const tmp = document.createElement("canvas");
      tmp.width = tmp.height = size;
      paintGlyph(tmp.getContext("2d"), "exact");
      const glyph = sample(tmp);
      paintGlyph(tmp.getContext("2d"), "tolerant");
      const near = sample(tmp);
      const ink = sample(drawRef.current);
      let g = 0, covered = 0, inked = 0, onLetter = 0;
      for (let i = 0; i < N * N; i++) {
        if (glyph[i]) { g++; if (ink[i]) covered++; }
        if (ink[i]) { inked++; if (near[i]) onLetter++; }
      }
      const coverage = g ? covered / g : 0;
      const precision = inked ? onLetter / inked : 0;
      return { ok: inked > 25 && coverage >= 0.45 && precision >= 0.65, coverage, precision, inked };
    },
  }), [clear, paintGlyph, size]);

  return (
    <div className="writepad" style={{ width: size, height: size }}>
      <canvas ref={guideRef} className="writepad-guide" aria-hidden="true" />
      <canvas ref={drawRef} className="writepad-draw" aria-label={`Write ${text} here with your finger`}
        onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up} onPointerLeave={up} />
    </div>
  );
});

export default WritePad;
