import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";
import { KIT_FONT_UI, TactileCard, kitFont } from "./MotionKit";
import type { StyleTheme } from "./styles";

export interface RouteNode {
  label: string;
  sub?: string;
  tone?: "neutral" | "accent" | "danger";
}

export interface BarCompareItem {
  label: string;
  value: number;       // 6..100
  display?: string;    // e.g. "98%", "$81M", "10x"
  highlight?: boolean;
}

export interface CurvePoint {
  label: string;
  value: number;       // 10..95
}

// 1. ANIMATED 2D STORY ROUTE / FLOW MAP (With Travelling Pulse Signal!)
export const RouteMap2D: React.FC<{
  title?: string;
  nodes: RouteNode[];
  theme: StyleTheme;
  isDark: boolean;
}> = ({ title = "TIMELINE & FLOW", nodes, theme, isDark }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const draw = interpolate(frame, [0, 22], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const list = nodes.slice(0, 4);
  const coords =
    list.length === 4
      ? [{ x: 115, y: 120 }, { x: 420, y: 92 }, { x: 725, y: 120 }, { x: 420, y: 278 }]
      : [{ x: 125, y: 185 }, { x: 420, y: 112 }, { x: 715, y: 185 }];

  const pathD =
    list.length === 4
      ? "M 115 120 Q 268 62 420 92 T 725 120 M 420 92 Q 420 185 420 278"
      : "M 125 185 Q 270 92 420 112 T 715 185";

  return (
    <TactileCard
      tilt={-0.7 * theme.tiltScale}
      bg={isDark ? "#0F1726" : "#FFFFFF"}
      borderColor={isDark ? "rgba(255,255,255,0.18)" : "#111317"}
      shadowColor={acc}
      shadowOffset={theme.shadowOffset}
      radius={theme.cardRadius}
      padding="28px 24px"
    >
      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900, color: isDark ? "#94A3B8" : "#475569", marginBottom: 12, letterSpacing: 1.4 }}>
        {title}
      </div>
      <svg viewBox="0 0 840 375" style={{ width: "100%", height: 365 }}>
        <path d={pathD} fill="none" stroke={acc} strokeWidth="9" strokeLinecap="round" strokeDasharray="1150" strokeDashoffset={1150 * (1 - draw)} />
        <path d={pathD} fill="none" stroke="#FFFFFF" strokeWidth="4" strokeDasharray="18 54" strokeDashoffset={-frame * 7} opacity="0.85" />
        {list.map((n, i) => {
          const pt = coords[i];
          const sp = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 12, stiffness: 230 } });
          const col = n.tone === "danger" ? theme.danger : n.tone === "accent" ? acc : "#38BDF8";
          return (
            <g key={i} transform={`translate(${pt.x}, ${pt.y}) scale(${sp})`}>
              <circle r="15" fill={col} stroke={isDark ? "#0F1726" : "#FFFFFF"} strokeWidth="4" />
              <rect x="-104" y="22" width="208" height="70" rx="14" fill={isDark ? "#182235" : "#111317"} stroke={col} strokeWidth="2.5" />
              <text x="0" y="51" textAnchor="middle" fill="#FFFFFF" fontSize="22" fontWeight="900" fontFamily={KIT_FONT_UI}>
                {String(n.label || "").slice(0, 15)}
              </text>
              {n.sub && (
                <text x="0" y="78" textAnchor="middle" fill={col} fontSize="18" fontWeight="800" fontFamily={KIT_FONT_UI}>
                  {String(n.sub).slice(0, 17)}
                </text>
              )}
            </g>
          );
        })}
      </svg>
    </TactileCard>
  );
};

// 2. ANIMATED 2D DATA BAR COMPARISON GRAPHIC
export const BarCompare2D: React.FC<{
  title?: string;
  bars: BarCompareItem[];
  theme: StyleTheme;
  isDark: boolean;
  lang: string;
}> = ({ title = "DATA COMPARISON", bars, theme, isDark, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const fg = isDark ? "#F8FAFC" : "#111317";
  const items = (bars && bars.length > 0 ? bars : [{ label: "Data A", value: 85, display: "85%", highlight: true }, { label: "Data B", value: 25, display: "25%" }]).slice(0, 3);

  return (
    <TactileCard
      tilt={0.6 * theme.tiltScale}
      bg={isDark ? "#11192A" : "#FFFFFF"}
      borderColor={isDark ? "rgba(255,255,255,0.18)" : "#111317"}
      shadowColor={acc}
      shadowOffset={theme.shadowOffset}
      radius={theme.cardRadius}
      padding="32px 30px"
    >
      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 23, fontWeight: 900, color: isDark ? acc : theme.danger, marginBottom: 24, letterSpacing: 1.4 }}>
        {title}
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 26, fontFamily: kitFont(lang) }}>
        {items.map((b, i) => {
          const sp = spring({ frame: Math.max(0, frame - i * 6), fps, config: { damping: 14, stiffness: 185 } });
          const val = Math.max(8, Math.min(100, Number(b.value) || 50));
          const barCol = b.highlight ? (isDark ? acc : theme.danger) : theme.accent2;
          return (
            <div key={i}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 10, gap: 12 }}>
                <span style={{ fontSize: 32, fontWeight: 800, color: fg }}>{b.label}</span>
                <span style={{ fontFamily: KIT_FONT_UI, fontSize: 34, fontWeight: 900, color: barCol, flexShrink: 0 }}>
                  {b.display || `${val}%`}
                </span>
              </div>
              <div style={{ width: "100%", height: 42, borderRadius: 12, backgroundColor: isDark ? "rgba(255,255,255,0.10)" : "#E2E8F0", overflow: "hidden", border: isDark ? "1px solid rgba(255,255,255,0.1)" : "2px solid #111317" }}>
                <div style={{ width: `${val * sp}%`, height: "100%", backgroundColor: barCol, borderRadius: 10 }} />
              </div>
            </div>
          );
        })}
      </div>
    </TactileCard>
  );
};

// 3. ANIMATED 2D SMOOTH CURVE / TREND CHART (Great for Psychology, Finance, History & Tech!)
export const GrowthCurve2D: React.FC<{
  title?: string;
  points: CurvePoint[];
  theme: StyleTheme;
  isDark: boolean;
}> = ({ title = "KEY CURVE", points, theme, isDark }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const draw = interpolate(frame, [0, 24], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });

  const pts = (points && points.length >= 3 ? points : [{ label: "START", value: 22 }, { label: "PEAK", value: 88 }, { label: "REALITY", value: 58 }]).slice(0, 4);
  const xs = pts.length === 4 ? [95, 310, 530, 745] : [120, 420, 720];
  const mapped = pts.map((p, i) => ({
    x: xs[i],
    y: Math.round(335 - Math.max(10, Math.min(94, Number(p.value) || 50)) * 2.55),
    label: String(p.label || "").slice(0, 13),
  }));

  const dLine = mapped.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x} ${p.y}`).join(" ");
  const dArea = `${dLine} L ${mapped[mapped.length - 1].x} 355 L ${mapped[0].x} 355 Z`;

  return (
    <TactileCard
      tilt={-0.6 * theme.tiltScale}
      bg="#0C1322"
      borderColor="#111317"
      shadowColor={acc}
      shadowOffset={theme.shadowOffset}
      radius={theme.cardRadius}
      padding="26px 24px"
    >
      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 23, fontWeight: 900, color: acc, marginBottom: 12, letterSpacing: 1.4 }}>
        {title}
      </div>
      <svg viewBox="0 0 840 390" style={{ width: "100%", height: 375 }}>
        {[85, 175, 265, 355].map((y) => (
          <line key={y} x1="35" y1={y} x2="805" y2={y} stroke="#FFFFFF" strokeOpacity="0.11" strokeDasharray="6 8" />
        ))}
        <path d={dArea} fill={acc} opacity={0.16 * draw} />
        <path d={dLine} fill="none" stroke={acc} strokeWidth="10" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="1100" strokeDashoffset={1100 * (1 - draw)} />
        {mapped.map((p, i) => {
          const sp = spring({ frame: Math.max(0, frame - i * 6), fps, config: { damping: 12, stiffness: 220 } });
          const isLast = i === mapped.length - 1;
          return (
            <g key={i} transform={`translate(${p.x}, ${p.y}) scale(${sp})`}>
              <circle r="22" fill={acc} opacity="0.24" />
              <circle r="12" fill="#FFFFFF" stroke={acc} strokeWidth="5" />
              <rect x="-86" y="-56" width="172" height="38" rx="10" fill={isLast ? acc : "#1E293B"} />
              <text x="0" y="-31" textAnchor="middle" fill={isLast ? accInk : "#FFFFFF"} fontSize="19" fontWeight="900" fontFamily={KIT_FONT_UI}>
                {p.label}
              </text>
            </g>
          );
        })}
      </svg>
    </TactileCard>
  );
};

// 4. ANIMATED 2D EDITORIAL BALANCE SCALE (Great for Illusion vs Skill, Risk vs Safety!)
export const BalanceScale2D: React.FC<{
  title?: string;
  leftLabel: string;
  rightLabel: string;
  theme: StyleTheme;
  isDark: boolean;
}> = ({ title = "THE IMBALANCE", leftLabel, rightLabel, theme, isDark }) => {
  const frame = useCurrentFrame();
  const acc = ensureVividAccent(theme.accent);
  const tilt = interpolate(frame, [0, 26], [-10, 8], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) }) + Math.sin(frame * 0.1) * 3;

  return (
    <TactileCard
      tilt={0}
      bg={isDark ? "#0D1524" : "#FFFFFF"}
      borderColor={isDark ? "rgba(255,255,255,0.18)" : "#111317"}
      shadowColor={theme.danger}
      shadowOffset={theme.shadowOffset}
      radius={theme.cardRadius}
      padding="26px 24px"
    >
      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 23, fontWeight: 900, color: isDark ? "#94A3B8" : "#475569", marginBottom: 10, letterSpacing: 1.4 }}>
        {title}
      </div>
      <svg viewBox="0 0 840 390" style={{ width: "100%", height: 370 }}>
        <polygon points="420,335 340,375 500,375" fill={isDark ? "#334155" : "#111317"} />
        <rect x="411" y="108" width="18" height="232" rx="8" fill={isDark ? "#64748B" : "#334155"} />
        <g transform={`translate(420, 125) rotate(${tilt})`}>
          <rect x="-280" y="-8" width="560" height="16" rx="8" fill={acc} stroke="#111317" strokeWidth="2.5" />
          <circle r="20" fill="#FFFFFF" stroke="#111317" strokeWidth="6" />
          <g transform={`translate(-235, 10) rotate(${-tilt})`}>
            <line x1="0" y1="0" x2="0" y2="85" stroke="#94A3B8" strokeWidth="4" />
            <rect x="-132" y="85" width="264" height="76" rx="16" fill="#2A0E16" stroke={theme.danger} strokeWidth="4" />
            <text x="0" y="131" textAnchor="middle" fill="#FFE4E6" fontSize="24" fontWeight="900" fontFamily={KIT_FONT_UI}>
              {String(leftLabel || "TRAP").slice(0, 18)}
            </text>
          </g>
          <g transform={`translate(235, 10) rotate(${-tilt})`}>
            <line x1="0" y1="0" x2="0" y2="85" stroke="#94A3B8" strokeWidth="4" />
            <rect x="-132" y="85" width="264" height="76" rx="16" fill="#0F291E" stroke={acc} strokeWidth="4" />
            <text x="0" y="131" textAnchor="middle" fill={acc} fontSize="24" fontWeight="900" fontFamily={KIT_FONT_UI}>
              {String(rightLabel || "TRUTH").slice(0, 18)}
            </text>
          </g>
        </g>
      </svg>
    </TactileCard>
  );
};

// 5. ANIMATED 2D MAGNIFYING GLASS CLUE SCANNER (Scans Fine Print / Typos / Red Flags!)
export const MagnifierScan2D: React.FC<{
  header?: string;
  clue: string;
  theme: StyleTheme;
}> = ({ header = "CLOSER LOOK", clue, theme }) => {
  const frame = useCurrentFrame();
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const magX = interpolate(frame, [0, 38], [210, 560], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.quad) });
  const magY = 205 + Math.sin(frame * 0.14) * 14;
  const hlW = interpolate(frame, [6, 22], [0, 560], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <TactileCard tilt={-1.0 * theme.tiltScale} bg="#0E1524" borderColor="#111317" shadowColor={acc} shadowOffset={theme.shadowOffset} radius={theme.cardRadius} padding="22px 22px">
      <svg viewBox="0 0 840 390" style={{ width: "100%", height: 375 }}>
        <rect x="64" y="22" width="712" height="346" rx="18" fill="#FAF6EE" stroke="#111317" strokeWidth="4" />
        <rect x="104" y="54" width="330" height="44" rx="10" fill="#111317" />
        <text x="269" y="84" textAnchor="middle" fill={acc} fontSize="22" fontWeight="900" fontFamily={KIT_FONT_UI}>{header.slice(0, 22)}</text>
        {[128, 162, 286, 320].map((y, i) => (
          <rect key={y} x="104" y={y} width={580 - (i % 2) * 120} height="16" rx="6" fill="#CBD5E1" />
        ))}
        <rect x="104" y="198" width={hlW} height="64" rx="12" fill={acc} />
        <text x="128" y="241" fill={accInk} fontSize="34" fontWeight="900" fontFamily={KIT_FONT_UI}>{String(clue || "KEY DETAIL").slice(0, 26)}</text>
        <g transform={`translate(${magX}, ${magY})`}>
          <circle r="72" fill="rgba(56,189,248,0.16)" stroke="#111317" strokeWidth="11" />
          <circle r="63" fill="none" stroke={theme.danger} strokeWidth="4" strokeDasharray="14 10" />
          <line x1="50" y1="50" x2="104" y2="104" stroke="#111317" strokeWidth="16" strokeLinecap="round" />
        </g>
      </svg>
    </TactileCard>
  );
};

// 6. ANIMATED 2D GIGNILO SCAM-FILTER ECOSYSTEM EXPLAINER (Makes WHAT GIGNILO DOES 100% Crystal Clear!)
export const ShieldFilter2D: React.FC<{
  title?: string;
  theme: StyleTheme;
  lang: string;
}> = ({ title = "HOW GIGNILO WORKS", theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const isSi = lang === "si";
  const sp1 = spring({ frame, fps, config: { damping: 12, stiffness: 230 } });
  const sp2 = spring({ frame: Math.max(0, frame - 8), fps, config: { damping: 12, stiffness: 230 } });
  const sp3 = spring({ frame: Math.max(0, frame - 16), fps, config: { damping: 12, stiffness: 230 } });

  return (
    <TactileCard tilt={0} bg="#0C1322" borderColor="#111317" shadowColor={acc} shadowOffset={theme.shadowOffset} radius={theme.cardRadius} padding="26px 24px">
      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 23, fontWeight: 900, color: acc, marginBottom: 14, letterSpacing: 1.5 }}>
        {title}
      </div>
      <svg viewBox="0 0 840 420" style={{ width: "100%", height: 405 }}>
        {/* Left: Raw Internet Offers */}
        <g transform={`translate(118, 210) scale(${sp1})`}>
          <rect x="-102" y="-110" width="204" height="82" rx="16" fill="#2A0E16" stroke={theme.danger} strokeWidth="3" />
          <text x="0" y="-74" textAnchor="middle" fill="#FDA4AF" fontSize="20" fontWeight="900" fontFamily={KIT_FONT_UI}>FAKE SCAMS</text>
          <text x="0" y="-46" textAnchor="middle" fill="#FFFFFF" fontSize="17" fontWeight="700" fontFamily={KIT_FONT_UI}>{isSi ? "බොරු Deposit" : "Blocked Out"}</text>

          <rect x="-102" y="28" width="204" height="82" rx="16" fill="#132238" stroke="#38BDF8" strokeWidth="3" />
          <text x="0" y="64" textAnchor="middle" fill="#7DD3FC" fontSize="20" fontWeight="900" fontFamily={KIT_FONT_UI}>REAL JOBS</text>
          <text x="0" y="92" textAnchor="middle" fill="#FFFFFF" fontSize="17" fontWeight="700" fontFamily={KIT_FONT_UI}>Remote • Gigs</text>
        </g>

        {/* Flow arrows into Shield */}
        <line x1="224" y1="142" x2="330" y2="188" stroke={theme.danger} strokeWidth="5" strokeDasharray="10 8" />
        <line x1="224" y1="278" x2="330" y2="232" stroke="#38BDF8" strokeWidth="6" strokeDasharray="12 8" strokeDashoffset={-frame * 6} />

        {/* Center: GIGNILO Shield Filter */}
        <g transform={`translate(420, 210) scale(${sp2})`}>
          <path d="M0 -98 L82 -60 V10 C82 68 48 106 0 122 C-48 106 -82 68 -82 10 V-60 Z" fill={acc} stroke="#0C1322" strokeWidth="6" />
          <text x="0" y="2" textAnchor="middle" fill={accInk} fontSize="54" fontWeight="900" fontFamily={KIT_FONT_UI}>G</text>
          <text x="0" y="42" textAnchor="middle" fill={accInk} fontSize="18" fontWeight="900" fontFamily={KIT_FONT_UI}>SCREENED</text>
          <text x="0" y="66" textAnchor="middle" fill={accInk} fontSize="17" fontWeight="800" fontFamily={KIT_FONT_UI}>100% FREE</text>
        </g>

        {/* Clean output arrows to Channels & Bot */}
        <line x1="508" y1="184" x2="606" y2="112" stroke="#22C55E" strokeWidth="6" strokeDasharray="12 8" strokeDashoffset={-frame * 6} />
        <line x1="508" y1="236" x2="606" y2="306" stroke={acc} strokeWidth="6" strokeDasharray="12 8" strokeDashoffset={-frame * 6} />

        {/* Right: Telegram + WhatsApp Channels & @GigniloBot */}
        <g transform={`translate(720, 210) scale(${sp3})`}>
          <rect x="-108" y="-138" width="216" height="96" rx="18" fill="#0F291E" stroke="#22C55E" strokeWidth="3.5" />
          <text x="0" y="-94" textAnchor="middle" fill="#86EFAC" fontSize="20" fontWeight="900" fontFamily={KIT_FONT_UI}>TG + WHATSAPP</text>
          <text x="0" y="-64" textAnchor="middle" fill="#FFFFFF" fontSize="17" fontWeight="700" fontFamily={KIT_FONT_UI}>{isSi ? "දිනපතා Jobs" : "Daily Channels"}</text>

          <rect x="-108" y="42" width="216" height="96" rx="18" fill="#182338" stroke={acc} strokeWidth="3.5" />
          <text x="0" y="86" textAnchor="middle" fill={acc} fontSize="21" fontWeight="900" fontFamily={KIT_FONT_UI}>@GigniloBot</text>
          <text x="0" y="116" textAnchor="middle" fill="#FFFFFF" fontSize="17" fontWeight="700" fontFamily={KIT_FONT_UI}>{isSi ? "Alerts + Scam Check" : "Alerts + Scam Check"}</text>
        </g>
      </svg>
    </TactileCard>
  );
};

// 7. ANIMATED 2D CONTRAST PANEL (Two Clean Editorial Columns with Animated Arrow!)
export const CompareCards2D: React.FC<{
  leftTitle: string;
  leftBody: string;
  rightTitle: string;
  rightBody: string;
  theme: StyleTheme;
  isDark: boolean;
  lang: string;
}> = ({ leftTitle, leftBody, rightTitle, rightBody, theme, isDark, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const spL = spring({ frame, fps, config: { damping: 13, stiffness: 250 } });
  const spR = spring({ frame: Math.max(0, frame - 7), fps, config: { damping: 13, stiffness: 250 } });

  return (
    <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22, fontFamily: kitFont(lang) }}>
      <div style={{ transform: `translateX(${interpolate(spL, [0, 1], [-60, 0])}px)`, opacity: spL }}>
        <TactileCard tilt={-0.8 * theme.tiltScale} bg={isDark ? "#231218" : "#FFF1F2"} borderColor={theme.danger} shadowColor={theme.danger} shadowOffset={theme.shadowOffset} radius={theme.cardRadius} padding="28px 30px">
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900, color: theme.danger, marginBottom: 8 }}>{leftTitle}</div>
          <div style={{ fontSize: 34, fontWeight: 800, color: isDark ? "#FFE4E6" : "#111317", lineHeight: 1.35 }}>{leftBody}</div>
        </TactileCard>
      </div>
      <div style={{ transform: `translateX(${interpolate(spR, [0, 1], [60, 0])}px)`, opacity: spR }}>
        <TactileCard tilt={0.8 * theme.tiltScale} bg={isDark ? "#0F261D" : "#ECFDF5"} borderColor={acc} shadowColor={acc} shadowOffset={theme.shadowOffset} radius={theme.cardRadius} padding="28px 30px">
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900, color: isDark ? acc : "#15803D", marginBottom: 8 }}>{rightTitle}</div>
          <div style={{ fontSize: 34, fontWeight: 800, color: isDark ? "#ECFDF5" : "#111317", lineHeight: 1.35 }}>{rightBody}</div>
        </TactileCard>
      </div>
    </div>
  );
};
