// Mam, the friendly class teacher. A simple original SVG; the mouth moves while she talks.
export default function MamAvatar({ talking = false, mood = "happy", size = 120 }) {
  return (
    <svg className={`mam ${talking ? "talking" : ""} ${mood}`} width={size} height={size} viewBox="0 0 160 160" role="img" aria-label="Mam, your teacher">
      <defs>
        <clipPath id="mam-circle"><circle cx="80" cy="80" r="78" /></clipPath>
      </defs>
      <g clipPath="url(#mam-circle)">
        <circle cx="80" cy="80" r="78" fill="#ffe7b8" />
        {/* shoulders: teal top with a yellow border */}
        <path d="M18 160 C 22 122, 52 110, 80 110 C 108 110, 138 122, 142 160 Z" fill="#2a9d8f" />
        <path d="M40 130 C 60 118, 100 118, 120 130" stroke="#ffb703" strokeWidth="7" fill="none" strokeLinecap="round" />
        {/* neck */}
        <rect x="70" y="96" width="20" height="20" rx="8" fill="#c98b5a" />
        {/* hair back and bun */}
        <circle cx="80" cy="26" r="16" fill="#2b1d16" />
        <ellipse cx="80" cy="62" rx="44" ry="46" fill="#2b1d16" />
        {/* face */}
        <ellipse cx="80" cy="68" rx="34" ry="38" fill="#d9a06b" />
        {/* hair front */}
        <path d="M46 58 C 50 30, 110 30, 114 58 C 100 44, 62 44, 46 58 Z" fill="#2b1d16" />
        {/* eyes */}
        <g className="mam-eyes">
          <ellipse cx="67" cy="68" rx="4.5" ry="5.5" fill="#2b1d16" />
          <ellipse cx="93" cy="68" rx="4.5" ry="5.5" fill="#2b1d16" />
          <circle cx="68.5" cy="66" r="1.5" fill="#fff" />
          <circle cx="94.5" cy="66" r="1.5" fill="#fff" />
        </g>
        <path d="M60 58 Q 67 54 74 58" stroke="#2b1d16" strokeWidth="2.5" fill="none" strokeLinecap="round" />
        <path d="M86 58 Q 93 54 100 58" stroke="#2b1d16" strokeWidth="2.5" fill="none" strokeLinecap="round" />
        {/* cheeks */}
        <circle cx="58" cy="82" r="6" fill="#ef8c8c" opacity=".35" />
        <circle cx="102" cy="82" r="6" fill="#ef8c8c" opacity=".35" />
        {/* mouth: a smile; opens while talking */}
        <path className="mam-smile" d="M68 86 Q 80 96 92 86" stroke="#7a2e2e" strokeWidth="3" fill="none" strokeLinecap="round" />
        <ellipse className="mam-mouth" cx="80" cy="89" rx="8" ry="5" fill="#7a2e2e" />
        {/* earrings */}
        <circle cx="46" cy="80" r="3" fill="#ffb703" />
        <circle cx="114" cy="80" r="3" fill="#ffb703" />
      </g>
    </svg>
  );
}
