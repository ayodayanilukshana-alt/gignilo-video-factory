import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export const EditorialArt2D: React.FC<{
  artId: "subsea_cable" | "satellite_vs_ocean" | "global_fiber_map" | "scam_shield_art" | "money_flow_art";
  accent: string;
  danger: string;
  isDark: boolean;
}> = ({ artId, accent, danger, isDark }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const draw = interpolate(frame, [0, Math.round(fps * 0.9)], [0, 1], { extrapolateRight: "clamp" });
  const pulse = 0.7 + 0.3 * Math.sin(frame * 0.18);
  const fg = isDark ? "#F8FAFC" : "#111317";
  const cardBg = isDark ? "#131926" : "#FFFFFF";
  const stroke = isDark ? "rgba(255,255,255,0.16)" : "rgba(17,19,23,0.14)";

  // 1. MULTI-LAYERED SUBMARINE FIBER CABLE CROSS-SECTION (Kurzgesagt/Vox style!)
  if (artId === "subsea_cable") {
    const ring = (frame * 5) % 130;
    return (
      <div style={{ width: "100%", background: cardBg, border: `2.5px solid ${stroke}`, borderRadius: 32, padding: 26, boxShadow: "0 26px 65px rgba(0,0,0,0.18)" }}>
        <svg viewBox="0 0 860 520" style={{ width: "100%", height: 500 }}>
          {/* Deep ocean gradient interior */}
          <defs>
            <linearGradient id="seaGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#08243E" />
              <stop offset="100%" stopColor="#030D18" />
            </linearGradient>
          </defs>
          <rect x="0" y="0" width="860" height="520" rx="24" fill="url(#seaGrad)" />

          {/* Depth grid */}
          {[110, 220, 330, 440].map((y, i) => (
            <g key={y} opacity="0.35">
              <line x1="24" y1={y} x2="836" y2={y} stroke="#38BDF8" strokeDasharray="6 8" />
              <text x="36" y={y - 8} fill="#7DD3FC" fontSize="18" fontWeight="800" fontFamily="Inter, monospace">{(i + 1) * 1000}m</text>
            </g>
          ))}

          {/* Multi-layer Armored Submarine Cable Cutaway (Steel -> Copper -> Glowing Glass Fibers) */}
          <g transform="translate(0, 40)">
            {/* Outer polyethylene jacket */}
            <path d="M 40 240 Q 260 190 440 245 T 820 225" fill="none" stroke="#1E293B" strokeWidth="64" strokeLinecap="round" />
            {/* Steel wire armor layer */}
            <path d="M 40 240 Q 260 190 440 245 T 820 225" fill="none" stroke="#64748B" strokeWidth="44" strokeDasharray="12 6" strokeLinecap="round" />
            {/* Copper power conductor */}
            <path d="M 40 240 Q 260 190 440 245 T 820 225" fill="none" stroke="#D97706" strokeWidth="26" strokeLinecap="round" />
            {/* Glowing hair-thin optical fiber core + fast light packets! */}
            <path d="M 40 240 Q 260 190 440 245 T 820 225" fill="none" stroke={accent} strokeWidth="10" strokeLinecap="round" />
            <path d="M 40 240 Q 260 190 440 245 T 820 225" fill="none" stroke="#FFFFFF" strokeWidth="5" strokeDasharray="24 58" strokeDashoffset={-frame * 12} strokeLinecap="round" />

            {/* Seismic Fault Fracture Pulse in Center */}
            <g transform="translate(440, 245)">
              <circle r={ring} fill="none" stroke={danger} strokeWidth="6" opacity={1 - ring / 130} />
              <circle r={((ring + 65) % 130)} fill="none" stroke="#FACC15" strokeWidth="4" opacity={1 - ((ring + 65) % 130) / 130} />
              <circle r="16" fill={danger} />
            </g>
          </g>

          {/* Clean Callout Labels */}
          <rect x="490" y="34" width="325" height="54" rx="14" fill="rgba(11,15,23,0.88)" stroke={accent} strokeWidth="2" />
          <text x="652" y="68" textAnchor="middle" fill="#FFFFFF" fontSize="22" fontWeight="900" fontFamily="Inter, sans-serif">OPTICAL GLASS CORE (98%)</text>
          <rect x="40" y="424" width="340" height="54" rx="14" fill="rgba(220,38,38,0.92)" />
          <text x="210" y="458" textAnchor="middle" fill="#FFFFFF" fontSize="22" fontWeight="900" fontFamily="Inter, sans-serif">8 CABLES SEVERED • 7.0M</text>
        </svg>
      </div>
    );
  }

  // 2. SATELLITE (CROSSED OUT <2%) VS UNDERSEA FIBER (98%+) SCHEMATIC
  if (artId === "satellite_vs_ocean") {
    const xDraw = interpolate(frame, [10, 24], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ width: "100%", background: cardBg, border: `2.5px solid ${stroke}`, borderRadius: 32, padding: 24, boxShadow: "0 26px 65px rgba(0,0,0,0.16)" }}>
        <svg viewBox="0 0 860 520" style={{ width: "100%", height: 500 }}>
          {/* TOP HALF: SPACE & SATELLITE */}
          <rect x="0" y="0" width="860" height="248" rx="22" fill="#0B1020" />
          {/* Orbit Arc */}
          <path d="M 80 210 Q 430 40 780 210" fill="none" stroke="#475569" strokeWidth="3" strokeDasharray="8 8" />
          {/* Detailed Vector Satellite */}
          <g transform={`translate(430, 118) rotate(${Math.sin(frame * 0.08) * 6})`}>
            <rect x="-125" y="-22" width="85" height="44" rx="6" fill="#2563EB" stroke="#93C5FD" strokeWidth="3" />
            <rect x="40" y="-22" width="85" height="44" rx="6" fill="#2563EB" stroke="#93C5FD" strokeWidth="3" />
            <rect x="-32" y="-32" width="64" height="64" rx="12" fill="#E2E8F0" stroke="#94A3B8" strokeWidth="3" />
            <circle cx="0" cy="0" r="14" fill="#38BDF8" />
          </g>
          {/* Animated Hand-Drawn Red X Over Satellite */}
          <line x1="330" y1="44" x2="530" y2="196" stroke={danger} strokeWidth="14" strokeLinecap="round" strokeDasharray="260" strokeDashoffset={260 * (1 - xDraw)} />
          <line x1="530" y1="44" x2="330" y2="196" stroke={danger} strokeWidth="14" strokeLinecap="round" strokeDasharray="260" strokeDashoffset={260 * (1 - xDraw)} />
          <rect x="28" y="24" width="236" height="44" rx="10" fill={danger} />
          <text x="146" y="53" textAnchor="middle" fill="#FFFFFF" fontSize="22" fontWeight="900" fontFamily="Inter, sans-serif">SATELLITES: &lt;2%</text>

          {/* BOTTOM HALF: OCEAN FLOOR FIBER */}
          <rect x="0" y="272" width="860" height="248" rx="22" fill="#06283D" />
          <path d="M 30 430 Q 250 370 440 420 T 830 390" fill="none" stroke={accent} strokeWidth="14" strokeLinecap="round" />
          <path d="M 30 430 Q 250 370 440 420 T 830 390" fill="none" stroke="#FFFFFF" strokeWidth="6" strokeDasharray="20 48" strokeDashoffset={-frame * 11} strokeLinecap="round" />
          <rect x="28" y="296" width="320" height="46" rx="10" fill={accent} />
          <text x="188" y="326" textAnchor="middle" fill="#0B1020" fontSize="22" fontWeight="900" fontFamily="Inter, sans-serif">UNDERSEA FIBER: 98%+</text>
        </svg>
      </div>
    );
  }

  // 3. GLOBAL ASIA -> LONDON/US FIBER NETWORK MAP
  if (artId === "global_fiber_map") {
    const pts = [
      { x: 165, y: 345, lbl: "COLOMBO" },
      { x: 375, y: 390, lbl: "SINGAPORE" },
      { x: 585, y: 175, lbl: "LONDON" },
      { x: 760, y: 235, lbl: "NEW YORK" },
    ];
    return (
      <div style={{ width: "100%", background: "#0B1220", border: `2.5px solid ${accent}66`, borderRadius: 32, padding: 24, boxShadow: "0 26px 65px rgba(0,0,0,0.28)" }}>
        <svg viewBox="0 0 880 500" style={{ width: "100%", height: 480 }}>
          {[100, 200, 300, 400].map((y) => <line key={y} x1="20" y1={y} x2="860" y2={y} stroke="#38BDF8" strokeOpacity="0.14" strokeDasharray="6 8" />)}
          {[180, 360, 540, 720].map((x) => <line key={x} x1={x} y1="20" x2={x} y2="480" stroke="#38BDF8" strokeOpacity="0.14" strokeDasharray="6 8" />)}
          <path d="M 60 220 Q 190 150 310 260 Q 250 390 120 370 Z" fill="#1E293B" stroke="#38BDF8" strokeOpacity="0.3" strokeWidth="3" />
          <path d="M 460 90 Q 620 50 700 165 Q 630 260 500 220 Z" fill="#1E293B" stroke="#38BDF8" strokeOpacity="0.3" strokeWidth="3" />
          <path d="M 690 175 Q 815 155 855 280 Q 775 370 695 295 Z" fill="#1E293B" stroke="#38BDF8" strokeOpacity="0.3" strokeWidth="3" />
          <path d="M 165 345 Q 270 435 375 390 T 585 175 T 760 235" fill="none" stroke={accent} strokeWidth="9" strokeLinecap="round" strokeDasharray="1000" strokeDashoffset={1000 * (1 - draw)} />
          <path d="M 165 345 Q 270 435 375 390 T 585 175 T 760 235" fill="none" stroke="#FFFFFF" strokeWidth="4" strokeDasharray="18 52" strokeDashoffset={-frame * 9} />
          {pts.map((p, i) => {
            const sp = spring({ frame: Math.max(0, frame - i * 6), fps, config: { damping: 12, stiffness: 200 } });
            return (
              <g key={i} transform={`translate(${p.x}, ${p.y}) scale(${sp})`}>
                <circle r={20 * pulse} fill={accent} opacity="0.25" />
                <circle r="11" fill={accent} stroke="#0B1220" strokeWidth="3.5" />
                <rect x="-76" y="18" width="152" height="36" rx="10" fill="#111827" stroke="rgba(255,255,255,0.2)" />
                <text x="0" y="42" textAnchor="middle" fill="#FFFFFF" fontSize="18" fontWeight="900" fontFamily="Inter, sans-serif">{p.lbl}</text>
              </g>
            );
          })}
        </svg>
      </div>
    );
  }


  // 5. MONEY / REMOTE SYSTEM FLOW ART (For work, finance, logistics & tech stories!)
  if (artId === "money_flow_art") {
    return (
      <div style={{ width: "100%", background: isDark ? "#0D1320" : "#FFFFFF", border: `2.5px solid ${stroke}`, borderRadius: 32, padding: 28, boxShadow: "0 26px 65px rgba(0,0,0,0.2)" }}>
        <svg viewBox="0 0 860 440" style={{ width: "100%", height: 420 }}>
          {[
            { x: 140, lbl: "SKILL", col: "#38BDF8" },
            { x: 430, lbl: "SYSTEM", col: accent },
            { x: 720, lbl: "USD PAY", col: "#22C55E" },
          ].map((n, i) => (
            <g key={i} transform={`translate(${n.x}, 220)`}>
              <circle r={92 * (i === 1 ? pulse * 0.96 : 1)} fill={n.col} fillOpacity="0.16" stroke={n.col} strokeWidth="6" />
              <text x="0" y="10" textAnchor="middle" fill={fg} fontSize="28" fontWeight="900" fontFamily="Inter, sans-serif">{n.lbl}</text>
            </g>
          ))}
          <path d="M 240 220 L 330 220" stroke={accent} strokeWidth="10" strokeLinecap="round" strokeDasharray="90" strokeDashoffset={90 * (1 - draw)} />
          <path d="M 530 220 L 620 220" stroke="#22C55E" strokeWidth="10" strokeLinecap="round" strokeDasharray="90" strokeDashoffset={90 * (1 - draw)} />
        </svg>
      </div>
    );
  }

  // 4. SCAM SHIELD RADAR ART
  return (
    <div style={{ width: "100%", background: cardBg, border: `2.5px solid ${stroke}`, borderRadius: 32, padding: 36, display: "flex", justifyContent: "center", alignItems: "center", height: 420 }}>
      <svg viewBox="0 0 360 360" style={{ width: 320, height: 320 }}>
        <circle cx="180" cy="180" r="150" fill="none" stroke={accent} strokeOpacity="0.25" strokeWidth="4" />
        <circle cx="180" cy="180" r={95 * pulse} fill={accent} fillOpacity="0.16" />
        <path d="M180 56 L284 102 V182 C284 252 240 302 180 322 C120 302 76 252 76 182 V102 Z" fill={isDark ? "#0F172A" : "#111317"} stroke={accent} strokeWidth="8" />
        <path d="M134 184 L168 218 L232 146" fill="none" stroke={accent} strokeWidth="14" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="180" strokeDashoffset={180 * (1 - draw)} />
      </svg>
    </div>
  );
};
