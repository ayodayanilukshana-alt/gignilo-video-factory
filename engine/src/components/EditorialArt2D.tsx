import { UNIVERSAL_UI_FONT } from "../fonts/fontRegistry";
import { ensureVividAccent } from "../utils/colorGuard";
import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export type Art2DId =
  | "dynamic_network_nodes"
  | "dynamic_growth_curve"
  | "dynamic_flow_3step"
  | "dynamic_vs_split"
  | "forensic_doc_scan"
  | "brain_bias_scale"
  | "ecosystem_hub_2d"
  | "world_clock_blackout"
  | "satellite_vs_ocean"
  | "subsea_cable"
  | "repair_ship_ocean"
  | "global_fiber_map"
  | "scam_radar_phone"
  | "scam_shield_art"
  | "money_flow_art";

export interface DynamicArtData {
  nodes?: string[];           // 3-5 custom short labels for dynamic_network_nodes or dynamic_flow_3step
  points?: { label: string; value: number }[]; // 3-4 milestones for dynamic_growth_curve (0..100)
  top_label?: string;         // custom crossed-out myth/old way for dynamic_vs_split
  bottom_label?: string;      // custom winning reality for dynamic_vs_split
}

export const EditorialArt2D: React.FC<{
  artId: Art2DId;
  accent: string;
  danger: string;
  isDark: boolean;
  data?: DynamicArtData;
}> = ({ artId, accent, danger, isDark, data }) => {
  const rawAcc = accent;
  accent = ensureVividAccent(rawAcc, "#D4FF00");
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const draw = interpolate(frame, [0, Math.round(fps * 0.85)], [0, 1], { extrapolateRight: "clamp" });
  const pulse = 0.78 + 0.22 * Math.sin(frame * 0.22);
  const fg = isDark ? "#F8FAFC" : "#111317";
  const cardBg = isDark ? "#0F1522" : "#FFFFFF";
  const stroke = isDark ? "rgba(255,255,255,0.16)" : "rgba(17,19,23,0.14)";

  // 0A. UNIVERSAL DYNAMIC 5-NODE NETWORK DIAGRAM (Works for ANY history, tech, supply-chain, or scam story!)
  if (artId === "dynamic_network_nodes") {
    const labels = (data?.nodes && data.nodes.length >= 3 ? data.nodes : ["ORIGIN", "SYSTEM", "BREAKTHROUGH", "GLOBAL", "IMPACT"]).slice(0, 5);
    const coords = [
      { x: 165, y: 145 }, { x: 430, y: 95 }, { x: 695, y: 155 }, { x: 255, y: 335 }, { x: 605, y: 335 },
    ];
    const wave = (frame * 6) % 300;
    return (
      <div style={{ width: "100%", background: "#0A0F1A", border: `2.5px solid ${accent}66`, borderRadius: 32, padding: 22, boxShadow: "0 28px 70px rgba(0,0,0,0.32)" }}>
        <svg viewBox="0 0 860 450" style={{ width: "100%", height: 430 }}>
          {[90, 180, 270, 360].map((y) => <line key={y} x1="20" y1={y} x2="840" y2={y} stroke="#38BDF8" strokeOpacity="0.12" strokeDasharray="6 8" />)}
          <path d="M 165 145 L 430 95 L 695 155 L 605 335 L 255 335 Z" fill="none" stroke={accent} strokeWidth="5" strokeDasharray="1600" strokeDashoffset={1600 * (1 - draw)} />
          <path d="M 165 145 L 605 335 M 695 155 L 255 335" fill="none" stroke="#38BDF8" strokeWidth="3" strokeDasharray="12 10" strokeDashoffset={-frame * 5} opacity="0.55" />
          <circle cx="430" cy="225" r={wave} fill="none" stroke={accent} strokeWidth="3" opacity={1 - wave / 300} />
          {labels.map((lbl, i) => {
            const p = coords[i];
            const sp = spring({ frame: Math.max(0, frame - i * 4), fps, config: { damping: 12, stiffness: 220 } });
            return (
              <g key={i} transform={`translate(${p.x}, ${p.y}) scale(${sp})`}>
                <circle r={24 * pulse} fill={accent} opacity="0.22" />
                <circle r="13" fill={i === 2 ? danger : accent} stroke="#FFFFFF" strokeWidth="3" />
                <rect x="-86" y="20" width="172" height="38" rx="10" fill="#111827" stroke={i === 2 ? danger : accent} strokeWidth="2" />
                <text x="0" y="45" textAnchor="middle" fill="#FFFFFF" fontSize="18" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{String(lbl).slice(0, 14).toUpperCase()}</text>
              </g>
            );
          })}
        </svg>
      </div>
    );
  }

  // 0B. UNIVERSAL DYNAMIC GROWTH / MILESTONE CURVE (Works for ANY economics, tech, or historical shift!)
  if (artId === "dynamic_growth_curve") {
    const pts = (data?.points && data.points.length >= 3 ? data.points : [
      { label: "START", value: 18 }, { label: "SHIFT", value: 52 }, { label: "SCALE", value: 94 },
    ]).slice(0, 4);
    const xs = pts.length === 4 ? [110, 320, 540, 750] : [130, 430, 730];
    const mapped = pts.map((pt, i) => ({
      x: xs[i],
      y: Math.round(370 - Math.max(8, Math.min(96, pt.value)) * 2.9),
      label: String(pt.label).slice(0, 12).toUpperCase(),
      val: pt.value,
    }));
    const dPath = mapped.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x} ${p.y}`).join(" ");
    const areaPath = `${dPath} L ${mapped[mapped.length - 1].x} 390 L ${mapped[0].x} 390 Z`;
    return (
      <div style={{ width: "100%", background: "#0B111C", border: `2.5px solid ${accent}66`, borderRadius: 32, padding: 22, boxShadow: "0 26px 65px rgba(0,0,0,0.28)" }}>
        <svg viewBox="0 0 860 450" style={{ width: "100%", height: 430 }}>
          {[100, 195, 290, 385].map((y) => <line key={y} x1="40" y1={y} x2="820" y2={y} stroke="#FFFFFF" strokeOpacity="0.10" strokeDasharray="6 8" />)}
          <path d={areaPath} fill={accent} opacity={0.14 * draw} />
          <path d={dPath} fill="none" stroke={accent} strokeWidth="11" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="1100" strokeDashoffset={1100 * (1 - draw)} />
          {mapped.map((p, i) => {
            const sp = spring({ frame: Math.max(0, frame - i * 6), fps, config: { damping: 12, stiffness: 220 } });
            return (
              <g key={i} transform={`translate(${p.x}, ${p.y}) scale(${sp})`}>
                <circle r="24" fill={accent} opacity="0.25" />
                <circle r="13" fill="#FFFFFF" stroke={accent} strokeWidth="5" />
                <rect x="-78" y="-56" width="156" height="36" rx="10" fill={i === mapped.length - 1 ? accent : "#1E293B"} />
                <text x="0" y="-32" textAnchor="middle" fill={i === mapped.length - 1 ? "#0B111C" : "#FFFFFF"} fontSize="18" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{p.label}</text>
              </g>
            );
          })}
        </svg>
      </div>
    );
  }

  // 0C. UNIVERSAL DYNAMIC 3-STEP SYSTEM FLOW (Custom 3 glowing vector nodes!)
  if (artId === "dynamic_flow_3step") {
    const nodes = (data?.nodes && data.nodes.length >= 3 ? data.nodes : ["PROBLEM", "BREAKTHROUGH", "RESULT"]).slice(0, 3);
    const cols = ["#38BDF8", accent, "#22C55E"];
    return (
      <div style={{ width: "100%", background: cardBg, border: `2.5px solid ${stroke}`, borderRadius: 32, padding: 24, boxShadow: "0 26px 65px rgba(0,0,0,0.2)" }}>
        <svg viewBox="0 0 860 390" style={{ width: "100%", height: 370 }}>
          {[145, 430, 715].map((x, i) => {
            const sp = spring({ frame: Math.max(0, frame - i * 6), fps, config: { damping: 12, stiffness: 210 } });
            return (
              <g key={i} transform={`translate(${x}, 195) scale(${sp})`}>
                <circle r={92 * (i === 1 ? pulse : 1)} fill={cols[i]} fillOpacity="0.16" stroke={cols[i]} strokeWidth="6" />
                <text x="0" y="9" textAnchor="middle" fill={fg} fontSize="24" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{String(nodes[i]).slice(0, 12).toUpperCase()}</text>
              </g>
            );
          })}
          <path d="M 248 195 L 328 195" stroke={accent} strokeWidth="10" strokeLinecap="round" strokeDasharray="90" strokeDashoffset={90 * (1 - draw)} />
          <path d="M 532 195 L 612 195" stroke="#22C55E" strokeWidth="10" strokeLinecap="round" strokeDasharray="90" strokeDashoffset={90 * (1 - draw)} />
        </svg>
      </div>
    );
  }

  // 0D. UNIVERSAL DYNAMIC MYTH vs REALITY 2D SCHEMATIC
  if (artId === "dynamic_vs_split") {
    const xDraw = interpolate(frame, [7, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ width: "100%", background: cardBg, border: `2.5px solid ${stroke}`, borderRadius: 32, padding: 22, boxShadow: "0 26px 65px rgba(0,0,0,0.18)" }}>
        <svg viewBox="0 0 860 440" style={{ width: "100%", height: 420 }}>
          <rect x="0" y="0" width="860" height="205" rx="22" fill="#230D14" stroke={danger} strokeWidth="3" />
          <text x="430" y="114" textAnchor="middle" fill="#FDA4AF" fontSize="34" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{String(data?.top_label || "OLD ASSUMPTION").slice(0, 34)}</text>
          <line x1="120" y1="102" x2="740" y2="102" stroke={danger} strokeWidth="11" strokeLinecap="round" strokeDasharray="650" strokeDashoffset={650 * (1 - xDraw)} />
          <rect x="0" y="232" width="860" height="205" rx="22" fill="#0B2219" stroke={accent} strokeWidth="4" />
          <text x="430" y="346" textAnchor="middle" fill={accent} fontSize="36" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>✓ {String(data?.bottom_label || "THE REAL BREAKTHROUGH").slice(0, 34)}</text>
        </svg>
      </div>
    );
  }


  // 0E. FORENSIC DOCUMENT / TYPO SCANNER (Great for Heists, History, Tech & Scam Evidence!)
  if (artId === "forensic_doc_scan") {
    const clue = String(data?.bottom_label || "KEY CLUE").slice(0, 22);
    const header = String(data?.top_label || "DOCUMENT ARCHIVE").slice(0, 24);
    const magX = interpolate(frame, [0, 45], [220, 560], { extrapolateRight: "clamp" });
    const magY = 235 + Math.sin(frame * 0.14) * 18;
    const hlPct = interpolate(frame, [8, 26], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ width: "100%", background: "#0B111C", border: `2.5px solid ${accent}66`, borderRadius: 32, padding: 22, boxShadow: "0 28px 70px rgba(0,0,0,0.34)" }}>
        <svg viewBox="0 0 860 440" style={{ width: "100%", height: 420 }}>
          {/* Paper Dossier */}
          <rect x="85" y="28" width="690" height="384" rx="18" fill="#FAF6EE" stroke="#1C1917" strokeWidth="4" />
          <rect x="125" y="62" width="320" height="42" rx="8" fill="#1C1917" />
          <text x="285" y="90" textAnchor="middle" fill={accent} fontSize="20" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{header}</text>
          {/* Redacted doc lines */}
          {[140, 180, 315, 355].map((y, i) => (
            <rect key={y} x="125" y={y} width={560 - (i % 2) * 110} height="16" rx="6" fill="#CBD5E1" />
          ))}
          {/* Highlighted Clue Line */}
          <rect x="125" y="220" width={(520 * hlPct) / 100} height="62" rx="10" fill={accent} />
          <text x="148" y="262" fill="#0B111C" fontSize="34" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{clue}</text>
          {/* Animated Magnifying Glass Scanning Across Clue */}
          <g transform={`translate(${magX}, ${magY})`}>
            <circle r="76" fill="rgba(56,189,248,0.16)" stroke="#111317" strokeWidth="12" />
            <circle r="68" fill="none" stroke={danger} strokeWidth="4" strokeDasharray="16 10" />
            <line x1="54" y1="54" x2="112" y2="112" stroke="#111317" strokeWidth="18" strokeLinecap="round" />
          </g>
        </svg>
      </div>
    );
  }

  // 0F. PSYCHOLOGY / DECISION BALANCE SCALE (Great for Psychology, Business & Career Choices!)
  if (artId === "brain_bias_scale") {
    const tilt = Math.sin(frame * 0.08) * 11;
    const leftLbl = String(data?.top_label || "TRAP").slice(0, 16);
    const rightLbl = String(data?.bottom_label || "LEVERAGE").slice(0, 16);
    return (
      <div style={{ width: "100%", background: "#0B111C", border: `2.5px solid ${accent}66`, borderRadius: 32, padding: 22, boxShadow: "0 28px 70px rgba(0,0,0,0.34)" }}>
        <svg viewBox="0 0 860 440" style={{ width: "100%", height: 420 }}>
          <polygon points="430,380 350,415 510,415" fill="#334155" />
          <rect x="422" y="130" width="16" height="255" rx="6" fill="#64748B" />
          <g transform={`translate(430, 145) rotate(${tilt})`}>
            <rect x="-280" y="-8" width="560" height="16" rx="8" fill={accent} />
            <circle r="22" fill="#FFFFFF" stroke="#0B111C" strokeWidth="6" />
            <g transform={`translate(-240, 10) rotate(${-tilt})`}>
              <line x1="0" y1="0" x2="0" y2="90" stroke="#94A3B8" strokeWidth="4" />
              <rect x="-110" y="90" width="220" height="68" rx="16" fill="#2A0E16" stroke={danger} strokeWidth="4" />
              <text x="0" y="133" textAnchor="middle" fill="#FDA4AF" fontSize="24" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{leftLbl}</text>
            </g>
            <g transform={`translate(240, 10) rotate(${-tilt})`}>
              <line x1="0" y1="0" x2="0" y2="90" stroke="#94A3B8" strokeWidth="4" />
              <rect x="-110" y="90" width="220" height="68" rx="16" fill="#0F291E" stroke={accent} strokeWidth="4" />
              <text x="0" y="133" textAnchor="middle" fill={accent} fontSize="24" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{rightLbl}</text>
            </g>
          </g>
        </svg>
      </div>
    );
  }

  // 0G. GIGNILO 3-CHANNEL ECOSYSTEM HUB 2D ANIMATION (Telegram + WhatsApp + @GigniloBot!)
  if (artId === "ecosystem_hub_2d") {
    const spokes = [
      { x: 165, y: 120, lbl: "TELEGRAM", col: "#38BDF8" },
      { x: 695, y: 120, lbl: "WHATSAPP", col: "#22C55E" },
      { x: 430, y: 365, lbl: "@GigniloBot", col: accent },
    ];
    return (
      <div style={{ width: "100%", background: "#0A0F1A", border: `2.5px solid ${accent}77`, borderRadius: 32, padding: 22, boxShadow: "0 28px 70px rgba(0,0,0,0.34)" }}>
        <svg viewBox="0 0 860 440" style={{ width: "100%", height: 420 }}>
          {spokes.map((s, i) => (
            <g key={i}>
              <line x1="430" y1="210" x2={s.x} y2={s.y} stroke={s.col} strokeWidth="7" strokeDasharray="16 10" strokeDashoffset={-frame * 7} />
              <g transform={`translate(${s.x}, ${s.y})`}>
                <rect x="-105" y="-34" width="210" height="68" rx="18" fill="#111827" stroke={s.col} strokeWidth="4" />
                <text x="0" y="9" textAnchor="middle" fill="#FFFFFF" fontSize="24" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{s.lbl}</text>
              </g>
            </g>
          ))}
          <g transform="translate(430, 210)">
            <circle r={74 * pulse} fill={accent} opacity="0.22" />
            <circle r="56" fill={accent} stroke="#0A0F1A" strokeWidth="6" />
            <text x="0" y="18" textAnchor="middle" fill="#0A0F1A" fontSize="54" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>G</text>
          </g>
        </svg>
      </div>
    );
  }

  // 1. WORLD NETWORK BLACKOUT RADAR (Animated failing server nodes + red shockwave!)
  if (artId === "world_clock_blackout") {
    const wave = (frame * 7) % 340;
    const nodes = [
      { x: 180, y: 150, lbl: "BANKS" },
      { x: 430, y: 110, lbl: "MARKETS" },
      { x: 680, y: 170, lbl: "SERVERS" },
      { x: 260, y: 340, lbl: "COLOMBO" },
      { x: 560, y: 330, lbl: "ASIA HUB" },
    ];
    return (
      <div style={{ width: "100%", background: "#0A0E17", border: `2.5px solid ${danger}77`, borderRadius: 32, padding: 22, boxShadow: "0 28px 70px rgba(0,0,0,0.34)" }}>
        <svg viewBox="0 0 860 470" style={{ width: "100%", height: 450 }}>
          {[95, 190, 285, 380].map((y) => <line key={y} x1="20" y1={y} x2="840" y2={y} stroke="#EF4444" strokeOpacity="0.14" strokeDasharray="6 8" />)}
          {/* Connections turning red */}
          <path d="M 180 150 L 430 110 L 680 170 L 560 330 L 260 340 Z" fill="none" stroke={danger} strokeWidth="5" strokeDasharray="16 10" strokeDashoffset={-frame * 4} opacity="0.7" />
          {/* Expanding red blackout shockwave */}
          <g transform="translate(430, 235)">
            <circle r={wave} fill="none" stroke={danger} strokeWidth="6" opacity={1 - wave / 340} />
            <circle r={(wave + 170) % 340} fill="none" stroke="#FACC15" strokeWidth="3" opacity={1 - ((wave + 170) % 340) / 340} />
          </g>
          {nodes.map((n, i) => {
            const dead = frame > 6 + i * 5;
            return (
              <g key={i} transform={`translate(${n.x}, ${n.y})`}>
                <circle r={dead ? 28 * pulse : 20} fill={dead ? danger : "#22C55E"} opacity="0.24" />
                <circle r="13" fill={dead ? danger : "#22C55E"} stroke="#FFFFFF" strokeWidth="3" />
                <rect x="-66" y="22" width="132" height="34" rx="8" fill="#111827" stroke={dead ? danger : "#22C55E"} strokeWidth="2" />
                <text x="0" y="45" textAnchor="middle" fill="#FFFFFF" fontSize="17" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{dead ? `${n.lbl} ✕` : n.lbl}</text>
              </g>
            );
          })}
        </svg>
      </div>
    );
  }

  // 2. SATELLITE (<2% CROSSED OUT) VS OCEAN FIBER (98%+)
  if (artId === "satellite_vs_ocean") {
    const xDraw = interpolate(frame, [8, 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ width: "100%", background: cardBg, border: `2.5px solid ${stroke}`, borderRadius: 32, padding: 22, boxShadow: "0 26px 65px rgba(0,0,0,0.18)" }}>
        <svg viewBox="0 0 860 480" style={{ width: "100%", height: 460 }}>
          <rect x="0" y="0" width="860" height="226" rx="22" fill="#0B1020" />
          <path d="M 80 195 Q 430 35 780 195" fill="none" stroke="#475569" strokeWidth="3" strokeDasharray="8 8" />
          <g transform={`translate(430, 110) rotate(${Math.sin(frame * 0.08) * 6})`}>
            <rect x="-125" y="-22" width="85" height="44" rx="6" fill="#2563EB" stroke="#93C5FD" strokeWidth="3" />
            <rect x="40" y="-22" width="85" height="44" rx="6" fill="#2563EB" stroke="#93C5FD" strokeWidth="3" />
            <rect x="-32" y="-32" width="64" height="64" rx="12" fill="#E2E8F0" stroke="#94A3B8" strokeWidth="3" />
            <circle cx="0" cy="0" r="14" fill="#38BDF8" />
          </g>
          <line x1="330" y1="38" x2="530" y2="184" stroke={danger} strokeWidth="14" strokeLinecap="round" strokeDasharray="260" strokeDashoffset={260 * (1 - xDraw)} />
          <line x1="530" y1="38" x2="330" y2="184" stroke={danger} strokeWidth="14" strokeLinecap="round" strokeDasharray="260" strokeDashoffset={260 * (1 - xDraw)} />
          <rect x="24" y="22" width="236" height="44" rx="10" fill={danger} />
          <text x="142" y="51" textAnchor="middle" fill="#FFFFFF" fontSize="22" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>SATELLITES: &lt;2%</text>

          <rect x="0" y="254" width="860" height="226" rx="22" fill="#06283D" />
          <path d="M 30 398 Q 250 342 440 390 T 830 362" fill="none" stroke={accent} strokeWidth="14" strokeLinecap="round" />
          <path d="M 30 398 Q 250 342 440 390 T 830 362" fill="none" stroke="#FFFFFF" strokeWidth="6" strokeDasharray="20 48" strokeDashoffset={-frame * 12} strokeLinecap="round" />
          <rect x="24" y="276" width="320" height="46" rx="10" fill={accent} />
          <text x="184" y="306" textAnchor="middle" fill="#0B1020" fontSize="22" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>UNDERSEA FIBER: 98%+</text>
        </svg>
      </div>
    );
  }

  // 3. MULTI-LAYERED SUBMARINE FIBER CABLE CUTAWAY
  if (artId === "subsea_cable") {
    const ring = (frame * 5.5) % 130;
    return (
      <div style={{ width: "100%", background: cardBg, border: `2.5px solid ${stroke}`, borderRadius: 32, padding: 22, boxShadow: "0 26px 65px rgba(0,0,0,0.22)" }}>
        <svg viewBox="0 0 860 480" style={{ width: "100%", height: 460 }}>
          <defs><linearGradient id="sg7" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#08243E" /><stop offset="100%" stopColor="#030D18" /></linearGradient></defs>
          <rect x="0" y="0" width="860" height="480" rx="22" fill="url(#sg7)" />
          {[100, 200, 300, 400].map((y, i) => (
            <g key={y} opacity="0.35">
              <line x1="24" y1={y} x2="836" y2={y} stroke="#38BDF8" strokeDasharray="6 8" />
              <text x="36" y={y - 8} fill="#7DD3FC" fontSize="18" fontWeight="800" fontFamily={UNIVERSAL_UI_FONT}>{(i + 1) * 1000}m</text>
            </g>
          ))}
          <g transform="translate(0, 25)">
            <path d="M 40 230 Q 260 180 440 235 T 820 215" fill="none" stroke="#1E293B" strokeWidth="64" strokeLinecap="round" />
            <path d="M 40 230 Q 260 180 440 235 T 820 215" fill="none" stroke="#64748B" strokeWidth="44" strokeDasharray="12 6" strokeLinecap="round" />
            <path d="M 40 230 Q 260 180 440 235 T 820 215" fill="none" stroke="#D97706" strokeWidth="26" strokeLinecap="round" />
            <path d="M 40 230 Q 260 180 440 235 T 820 215" fill="none" stroke={accent} strokeWidth="10" strokeLinecap="round" />
            <path d="M 40 230 Q 260 180 440 235 T 820 215" fill="none" stroke="#FFFFFF" strokeWidth="5" strokeDasharray="24 58" strokeDashoffset={-frame * 13} strokeLinecap="round" />
            <g transform="translate(440, 235)">
              <circle r={ring} fill="none" stroke={danger} strokeWidth="6" opacity={1 - ring / 130} />
              <circle r={(ring + 65) % 130} fill="none" stroke="#FACC15" strokeWidth="4" opacity={1 - ((ring + 65) % 130) / 130} />
              <circle r="16" fill={danger} />
            </g>
          </g>
          <rect x="490" y="28" width="330" height="52" rx="14" fill="rgba(11,15,23,0.9)" stroke={accent} strokeWidth="2" />
          <text x="655" y="61" textAnchor="middle" fill="#FFFFFF" fontSize="21" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>OPTICAL GLASS CORE (98%)</text>
          <rect x="34" y="396" width="340" height="52" rx="14" fill={danger} />
          <text x="204" y="429" textAnchor="middle" fill="#FFFFFF" fontSize="21" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>8 CABLES SEVERED • 7.0M</text>
        </svg>
      </div>
    );
  }

  // 4. ANIMATED OCEAN REPAIR SHIP LOWERING SUBSEA SPLICE CRANE! (Zero garbage dumps!)
  if (artId === "repair_ship_ocean") {
    const waveX = (frame * 5) % 240;
    const rock = Math.sin(frame * 0.1) * 3.5;
    const craneY = interpolate(frame, [0, 35], [220, 385], { extrapolateRight: "clamp" });
    return (
      <div style={{ width: "100%", background: "#061626", border: `2.5px solid #38BDF866`, borderRadius: 32, padding: 20, boxShadow: "0 28px 70px rgba(0,0,0,0.32)" }}>
        <svg viewBox="0 0 860 480" style={{ width: "100%", height: 460 }}>
          {/* Storm Sky + Rain streaks */}
          <rect width="860" height="480" rx="22" fill="#071929" />
          {[100, 240, 380, 520, 660, 780].map((x, i) => (
            <line key={i} x1={x} y1={(frame * 12 + i * 50) % 180} x2={x - 16} y2={((frame * 12 + i * 50) % 180) + 34} stroke="#93C5FD" strokeOpacity="0.28" strokeWidth="3" />
          ))}
          {/* Ocean Body */}
          <path d={`M ${-240 + waveX} 205 Q ${-120 + waveX} 175 ${waveX} 205 T ${240 + waveX} 205 T ${480 + waveX} 205 T ${720 + waveX} 205 T ${960 + waveX} 205 T ${1200 + waveX} 205 L 1200 480 L -240 480 Z`} fill="#0A3252" />
          {/* Animated Cable Repair Ship */}
          <g transform={`translate(300, 155) rotate(${rock})`}>
            <polygon points="0,56 260,56 296,12 20,12" fill="#E2E8F0" />
            <rect x="22" y="34" width="256" height="10" fill={danger} />
            <rect x="54" y="-36" width="96" height="48" rx="6" fill="#CBD5E1" />
            <rect x="68" y="-22" width="68" height="18" rx="4" fill="#0F172A" />
            <rect x="190" y="-28" width="26" height="40" fill="#FACC15" />
            {/* Crane Arm */}
            <line x1="216" y1="-20" x2="275" y2="-44" stroke="#FACC15" strokeWidth="8" strokeLinecap="round" />
          </g>
          {/* Winch Cable Lowering Splice Drone to Seabed */}
          <line x1="575" y1="120" x2="575" y2={craneY} stroke="#FACC15" strokeWidth="4" strokeDasharray="8 6" />
          <g transform={`translate(575, ${craneY})`}>
            <circle r="22" fill={accent} opacity="0.28" />
            <rect x="-18" y="-12" width="36" height="24" rx="6" fill="#FACC15" stroke="#0B1220" strokeWidth="3" />
          </g>
          {/* Seabed Fiber Being Reconnected */}
          <path d="M 30 410 Q 300 385 575 405 T 830 395" fill="none" stroke={accent} strokeWidth="11" strokeLinecap="round" />
          <path d="M 30 410 Q 300 385 575 405 T 830 395" fill="none" stroke="#FFFFFF" strokeWidth="4" strokeDasharray="16 42" strokeDashoffset={-frame * 10} />
          <rect x="28" y="24" width="286" height="46" rx="12" fill={accent} />
          <text x="171" y="54" textAnchor="middle" fill="#071929" fontSize="22" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>11 SHIPS • 7 WEEKS</text>
        </svg>
      </div>
    );
  }

  // 5. GLOBAL FIBER NETWORK MAP
  if (artId === "global_fiber_map") {
    const pts = [
      { x: 155, y: 330, lbl: "COLOMBO" },
      { x: 365, y: 375, lbl: "SINGAPORE" },
      { x: 585, y: 165, lbl: "LONDON" },
      { x: 760, y: 225, lbl: "NEW YORK" },
    ];
    return (
      <div style={{ width: "100%", background: "#0B1220", border: `2.5px solid ${accent}66`, borderRadius: 32, padding: 22, boxShadow: "0 26px 65px rgba(0,0,0,0.28)" }}>
        <svg viewBox="0 0 880 470" style={{ width: "100%", height: 450 }}>
          {[95, 190, 285, 380].map((y) => <line key={y} x1="20" y1={y} x2="860" y2={y} stroke="#38BDF8" strokeOpacity="0.14" strokeDasharray="6 8" />)}
          {[180, 360, 540, 720].map((x) => <line key={x} x1={x} y1="20" x2={x} y2="450" stroke="#38BDF8" strokeOpacity="0.14" strokeDasharray="6 8" />)}
          <path d="M 60 210 Q 190 140 310 250 Q 250 370 120 355 Z" fill="#1E293B" stroke="#38BDF8" strokeOpacity="0.3" strokeWidth="3" />
          <path d="M 460 80 Q 620 40 700 155 Q 630 250 500 210 Z" fill="#1E293B" stroke="#38BDF8" strokeOpacity="0.3" strokeWidth="3" />
          <path d="M 690 165 Q 815 145 855 270 Q 775 355 695 280 Z" fill="#1E293B" stroke="#38BDF8" strokeOpacity="0.3" strokeWidth="3" />
          <path d="M 155 330 Q 260 420 365 375 T 585 165 T 760 225" fill="none" stroke={accent} strokeWidth="9" strokeLinecap="round" strokeDasharray="1000" strokeDashoffset={1000 * (1 - draw)} />
          <path d="M 155 330 Q 260 420 365 375 T 585 165 T 760 225" fill="none" stroke="#FFFFFF" strokeWidth="4" strokeDasharray="18 52" strokeDashoffset={-frame * 9} />
          {pts.map((p, i) => {
            const sp = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 12, stiffness: 210 } });
            return (
              <g key={i} transform={`translate(${p.x}, ${p.y}) scale(${sp})`}>
                <circle r={20 * pulse} fill={accent} opacity="0.25" />
                <circle r="11" fill={accent} stroke="#0B1220" strokeWidth="3.5" />
                <rect x="-76" y="18" width="152" height="36" rx="10" fill="#111827" stroke="rgba(255,255,255,0.22)" />
                <text x="0" y="42" textAnchor="middle" fill="#FFFFFF" fontSize="18" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{p.lbl}</text>
              </g>
            );
          })}
        </svg>
      </div>
    );
  }

  // 6. SCAM RADAR SCANNER (Blocks Fake Deposits Live!)
  if (artId === "scam_radar_phone") {
    const angle = (frame * 6) % 360;
    return (
      <div style={{ width: "100%", background: "#0B111C", border: `2.5px solid ${accent}66`, borderRadius: 32, padding: 24, display: "flex", justifyContent: "center", alignItems: "center", height: 430 }}>
        <svg viewBox="0 0 820 400" style={{ width: "100%", height: 390 }}>
          <g transform="translate(210, 200)">
            {[60, 110, 160].map((r) => <circle key={r} r={r} fill="none" stroke={accent} strokeOpacity="0.28" strokeWidth="3" />)}
            <line x1="0" y1="0" x2={Math.cos((angle * Math.PI) / 180) * 160} y2={Math.sin((angle * Math.PI) / 180) * 160} stroke={accent} strokeWidth="6" strokeLinecap="round" />
            <circle cx="80" cy="-60" r={12 * pulse} fill={danger} />
            <circle cx="-90" cy="55" r={12 * pulse} fill={danger} />
            <circle r="16" fill={accent} />
          </g>
          {/* Incoming alerts being filtered */}
          <rect x="430" y="75" width="350" height="72" rx="18" fill="#2A0E16" stroke={danger} strokeWidth="3" />
          <text x="605" y="120" textAnchor="middle" fill="#FDA4AF" fontSize="24" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>✕ DEPOSIT SCAM BLOCKED</text>
          <rect x="430" y="175" width="350" height="72" rx="18" fill="#2A0E16" stroke={danger} strokeWidth="3" />
          <text x="605" y="220" textAnchor="middle" fill="#FDA4AF" fontSize="24" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>✕ FAKE TASK BLOCKED</text>
          <rect x="430" y="275" width="350" height="76" rx="18" fill="#0F291E" stroke={accent} strokeWidth="4" />
          <text x="605" y="322" textAnchor="middle" fill={accent} fontSize="25" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>✓ REAL REMOTE PASSED</text>
        </svg>
      </div>
    );
  }

  // 7. MONEY / REMOTE SYSTEM FLOW ART
  if (artId === "money_flow_art") {
    return (
      <div style={{ width: "100%", background: cardBg, border: `2.5px solid ${stroke}`, borderRadius: 32, padding: 26, boxShadow: "0 26px 65px rgba(0,0,0,0.2)" }}>
        <svg viewBox="0 0 860 420" style={{ width: "100%", height: 400 }}>
          {[
            { x: 145, lbl: "SKILL", col: "#38BDF8" },
            { x: 430, lbl: "GIGNILO", col: accent },
            { x: 715, lbl: "USD PAY", col: "#22C55E" },
          ].map((n, i) => (
            <g key={i} transform={`translate(${n.x}, 210)`}>
              <circle r={90 * (i === 1 ? pulse : 1)} fill={n.col} fillOpacity="0.16" stroke={n.col} strokeWidth="6" />
              <text x="0" y="10" textAnchor="middle" fill={fg} fontSize="28" fontWeight="900" fontFamily={UNIVERSAL_UI_FONT}>{n.lbl}</text>
            </g>
          ))}
          <path d="M 245 210 L 330 210" stroke={accent} strokeWidth="10" strokeLinecap="round" strokeDasharray="90" strokeDashoffset={90 * (1 - draw)} />
          <path d="M 530 210 L 615 210" stroke="#22C55E" strokeWidth="10" strokeLinecap="round" strokeDasharray="90" strokeDashoffset={90 * (1 - draw)} />
        </svg>
      </div>
    );
  }

  // 8. SCAM SHIELD RADAR ART
  return (
    <div style={{ width: "100%", background: cardBg, border: `2.5px solid ${stroke}`, borderRadius: 32, padding: 30, display: "flex", justifyContent: "center", alignItems: "center", height: 410 }}>
      <svg viewBox="0 0 360 360" style={{ width: 320, height: 320 }}>
        <circle cx="180" cy="180" r="150" fill="none" stroke={accent} strokeOpacity="0.28" strokeWidth="4" />
        <circle cx="180" cy="180" r={100 * pulse} fill={accent} fillOpacity="0.16" />
        <path d="M180 56 L284 102 V182 C284 252 240 302 180 322 C120 302 76 252 76 182 V102 Z" fill={isDark ? "#0F172A" : "#111317"} stroke={accent} strokeWidth="8" />
        <path d="M134 184 L168 218 L232 146" fill="none" stroke={accent} strokeWidth="14" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="180" strokeDashoffset={180 * (1 - draw)} />
      </svg>
    </div>
  );
};
