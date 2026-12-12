import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { ChartBarItem, LogoTile, TimelineStep } from "../types";

// 1. ANIMATED SUBMARINE / GLOBAL CONNECTION ROUTE MAP (Pure crisp vector SVG!)
export const MapRouteGraphic: React.FC<{
  nodes: string[];
  badge?: string;
  accent: string;
  accent2: string;
  fg: string;
  isDark: boolean;
}> = ({ nodes, badge, accent, accent2, fg, isDark }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const draw = interpolate(frame, [4, Math.round(fps * 1.1)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const pulse = 1 + Math.sin(frame * 0.22) * 0.22;
  const pts = [
    { x: 130, y: 295, label: nodes[0] || "Colombo" },
    { x: 350, y: 185, label: nodes[1] || "Singapore" },
    { x: 560, y: 120, label: nodes[2] || "London" },
    { x: 760, y: 240, label: nodes[3] || "New York" },
  ];

  return (
    <div style={{ width: "100%", background: isDark ? "rgba(255,255,255,0.04)" : "rgba(13,20,32,0.05)", border: `2px solid ${accent2}44`, borderRadius: 28, padding: "28px 24px", position: "relative" }}>
      <svg viewBox="0 0 880 400" style={{ width: "100%", height: 390 }}>
        {/* Stylized latitude/longitude editorial grid */}
        {[80, 160, 240, 320].map((y) => (
          <line key={y} x1="20" y1={y} x2="860" y2={y} stroke={fg} strokeOpacity="0.09" strokeDasharray="6 8" />
        ))}
        {[140, 300, 460, 620, 780].map((x) => (
          <line key={x} x1={x} y1="20" x2={x} y2="380" stroke={fg} strokeOpacity="0.09" strokeDasharray="6 8" />
        ))}

        {/* Stylized landmass blobs */}
        <path d="M 60 220 Q 160 150 280 230 Q 340 290 200 340 Q 90 330 60 220 Z" fill={accent2} opacity="0.18" />
        <path d="M 460 70 Q 590 40 670 120 Q 640 210 510 190 Q 440 140 460 70 Z" fill={accent2} opacity="0.18" />
        <path d="M 690 170 Q 810 150 850 250 Q 800 340 700 300 Q 650 240 690 170 Z" fill={accent2} opacity="0.18" />

        {/* Animated fiber/route arcs */}
        <path
          d="M 130 295 Q 240 160 350 185 T 560 120 T 760 240"
          fill="none"
          stroke={accent}
          strokeWidth="8"
          strokeLinecap="round"
          strokeDasharray="920"
          strokeDashoffset={920 * (1 - draw)}
        />
        {/* Moving data packet dot */}
        <path
          d="M 130 295 Q 240 160 350 185 T 560 120 T 760 240"
          fill="none"
          stroke="#FFFFFF"
          strokeWidth="4"
          strokeDasharray="18 58"
          strokeDashoffset={-frame * 7}
          opacity="0.75"
        />

        {/* Animated pulsing hub pins */}
        {pts.slice(0, Math.max(2, nodes.length)).map((p, i) => {
          const sp = spring({ frame: Math.max(0, frame - i * 8), fps, config: { damping: 12, stiffness: 190 } });
          return (
            <g key={i} transform={`translate(${p.x}, ${p.y}) scale(${sp})`}>
              <circle r={22 * pulse} fill={accent} opacity="0.24" />
              <circle r="11" fill={accent} stroke="#0D1420" strokeWidth="3.5" />
              <rect x="-74" y="20" width="148" height="38" rx="10" fill={isDark ? "#0D1420" : "#14110F"} />
              <text x="0" y="45" textAnchor="middle" fill="#FFFFFF" fontSize="20" fontWeight="800" fontFamily="Inter, sans-serif">
                {p.label}
              </text>
            </g>
          );
        })}
      </svg>
      {badge && (
        <div style={{ position: "absolute", top: 22, right: 24, background: accent, color: "#0D1420", fontWeight: 900, fontSize: 20, padding: "8px 18px", borderRadius: 10 }}>
          {badge}
        </div>
      )}
    </div>
  );
};

// 2. ANIMATED HORIZONTAL DATA BAR CHART
export const BarChartGraphic: React.FC<{
  bars: ChartBarItem[];
  accent: string;
  accent2: string;
  fg: string;
  isDark: boolean;
}> = ({ bars, accent, accent2, fg, isDark }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const maxVal = Math.max(1, ...bars.map((b) => b.value));

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 24, width: "100%" }}>
      {bars.map((b, i) => {
        const sp = spring({ frame: Math.max(0, frame - i * 7), fps, config: { damping: 14, stiffness: 150 } });
        const pct = Math.max(8, (b.value / maxVal) * 100) * sp;
        return (
          <div key={i} style={{ width: "100%" }}>
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 10, fontSize: 28, fontWeight: 800, color: fg }}>
              <span>{b.label}</span>
              <span style={{ color: b.highlight ? (isDark ? accent : "#1B4332") : accent2 }}>{b.display || `${b.value}%`}</span>
            </div>
            <div style={{ width: "100%", height: 42, borderRadius: 14, background: isDark ? "rgba(255,255,255,0.09)" : "rgba(13,20,32,0.09)", overflow: "hidden" }}>
              <div
                style={{
                  height: "100%",
                  width: `${pct}%`,
                  borderRadius: 14,
                  background: b.highlight ? accent : accent2,
                }}
              />
            </div>
          </div>
        );
      })}
    </div>
  );
};

// 3. ANIMATED EDITORIAL TIMELINE
export const TimelineGraphic: React.FC<{
  steps: TimelineStep[];
  accent: string;
  accent2: string;
  fg: string;
  isDark: boolean;
}> = ({ steps, accent, accent2, fg, isDark }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const linePct = interpolate(frame, [0, Math.round(fps * 1.1)], [0, 100], { extrapolateRight: "clamp" });

  return (
    <div style={{ position: "relative", paddingLeft: 54, display: "flex", flexDirection: "column", gap: 26 }}>
      {/* Vertical Spine */}
      <div style={{ position: "absolute", left: 19, top: 14, bottom: 14, width: 6, background: isDark ? "rgba(255,255,255,0.12)" : "rgba(13,20,32,0.12)", borderRadius: 4 }}>
        <div style={{ width: "100%", height: `${linePct}%`, background: accent, borderRadius: 4 }} />
      </div>
      {steps.map((st, i) => {
        const sp = spring({ frame: Math.max(0, frame - i * 9), fps, config: { damping: 14, stiffness: 170 } });
        return (
          <div key={i} style={{ position: "relative", transform: `translateX(${interpolate(sp, [0, 1], [48, 0])}px)`, opacity: sp }}>
            <div
              style={{
                position: "absolute",
                left: -46,
                top: 14,
                width: 24,
                height: 24,
                borderRadius: "50%",
                background: st.active ? accent : accent2,
                border: `4px solid ${isDark ? "#0D1420" : "#F2EDE4"}`,
              }}
            />
            <div
              style={{
                background: isDark ? "rgba(255,255,255,0.06)" : "#FFFFFF",
                border: `2px solid ${st.active ? accent : `${accent2}44`}`,
                borderRadius: 22,
                padding: "22px 28px",
              }}
            >
              <div style={{ fontSize: 22, fontWeight: 900, color: st.active ? (isDark ? accent : "#1B4332") : accent2, marginBottom: 6 }}>{st.year}</div>
              <div style={{ fontSize: 34, fontWeight: 900, color: fg, lineHeight: 1.24 }}>{st.title}</div>
              {st.detail && <div style={{ fontSize: 24, fontWeight: 600, color: fg, opacity: 0.78, marginTop: 6, lineHeight: 1.35 }}>{st.detail}</div>}
            </div>
          </div>
        );
      })}
    </div>
  );
};

// 4. BROWSER URL / SCAM DOMAIN COMPARE MOCKUP (Editorial Forensic UI!)
export const DomainCompareGraphic: React.FC<{
  badUrl: string;
  badNote: string;
  goodUrl: string;
  goodNote: string;
  accent: string;
  danger: string;
  fg: string;
  isDark: boolean;
}> = ({ badUrl, badNote, goodUrl, goodNote, accent, danger, fg, isDark }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s1 = spring({ frame, fps, config: { damping: 13, stiffness: 170 } });
  const s2 = spring({ frame: Math.max(0, frame - 14), fps, config: { damping: 13, stiffness: 170 } });
  const stamp = spring({ frame: Math.max(0, frame - 10), fps, config: { damping: 10, stiffness: 260 } });

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 28, width: "100%" }}>
      {/* Fake / Scam Browser Bar */}
      <div style={{ transform: `translateY(${interpolate(s1, [0, 1], [44, 0])}px)`, opacity: s1, background: isDark ? "#231017" : "#FFF1F2", border: `3px solid ${danger}`, borderRadius: 26, padding: 30, position: "relative" }}>
        <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
          <span style={{ width: 13, height: 13, borderRadius: "50%", background: danger }} />
          <span style={{ width: 13, height: 13, borderRadius: "50%", background: "#F59E0B" }} />
          <span style={{ width: 13, height: 13, borderRadius: "50%", background: "#64748B" }} />
        </div>
        <div style={{ background: isDark ? "#13080C" : "#FFFFFF", border: `2px solid ${danger}66`, borderRadius: 14, padding: "16px 20px", fontFamily: "Inter, monospace", fontSize: 26, fontWeight: 800, color: danger, wordBreak: "break-all" }}>
          ⚠ {badUrl}
        </div>
        <div style={{ marginTop: 14, fontSize: 26, fontWeight: 700, color: fg }}>{badNote}</div>
        <div style={{ position: "absolute", top: 20, right: 24, transform: `rotate(-7deg) scale(${interpolate(stamp, [0, 1], [1.9, 1])})`, border: `4px solid ${danger}`, color: danger, fontWeight: 900, fontSize: 22, padding: "6px 14px", borderRadius: 10 }}>
          SCAM TRAP
        </div>
      </div>

      {/* Official Legit Browser Bar */}
      <div style={{ transform: `translateY(${interpolate(s2, [0, 1], [44, 0])}px)`, opacity: s2, background: isDark ? "#0E241E" : "#F0FDF4", border: `3px solid ${isDark ? accent : "#16A34A"}`, borderRadius: 26, padding: 30 }}>
        <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
          <span style={{ width: 13, height: 13, borderRadius: "50%", background: "#22C55E" }} />
          <span style={{ width: 13, height: 13, borderRadius: "50%", background: "#22C55E" }} />
          <span style={{ width: 13, height: 13, borderRadius: "50%", background: "#22C55E" }} />
        </div>
        <div style={{ background: isDark ? "#081713" : "#FFFFFF", border: "2px solid #22C55E66", borderRadius: 14, padding: "16px 20px", fontFamily: "Inter, monospace", fontSize: 26, fontWeight: 800, color: isDark ? accent : "#15803D", wordBreak: "break-all" }}>
          🔒 {goodUrl}
        </div>
        <div style={{ marginTop: 14, fontSize: 26, fontWeight: 700, color: fg }}>{goodNote}</div>
      </div>
    </div>
  );
};

// 5. LOGO WALL / COMPANY GRID
export const LogoWallGraphic: React.FC<{
  logos: LogoTile[];
  accent: string;
  fg: string;
  isDark: boolean;
}> = ({ logos, accent, fg, isDark }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(2, 1fr)", gap: 22, width: "100%" }}>
      {logos.slice(0, 4).map((lg, i) => {
        const sp = spring({ frame: Math.max(0, frame - i * 6), fps, config: { damping: 12, stiffness: 180 } });
        const badgeCol = lg.color || accent;
        return (
          <div
            key={i}
            style={{
              transform: `scale(${interpolate(sp, [0, 1], [0.75, 1])})`,
              opacity: sp,
              background: isDark ? "rgba(255,255,255,0.06)" : "#FFFFFF",
              border: `2px solid ${badgeCol}66`,
              borderRadius: 24,
              padding: "28px 24px",
              display: "flex",
              flexDirection: "column",
              gap: 14,
            }}
          >
            <div style={{ width: 58, height: 58, borderRadius: 16, background: badgeCol, color: "#0D1420", fontWeight: 900, fontSize: 30, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Inter, sans-serif" }}>
              {lg.name.slice(0, 2).toUpperCase()}
            </div>
            <div style={{ fontSize: 32, fontWeight: 900, color: fg }}>{lg.name}</div>
            <div style={{ fontSize: 22, fontWeight: 700, color: fg, opacity: 0.72 }}>{lg.tag}</div>
          </div>
        );
      })}
    </div>
  );
};
