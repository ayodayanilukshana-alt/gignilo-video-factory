import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";
import { KIT_FONT_UI, KineticWords, kitFont } from "./MotionKit";
import type { StyleTheme } from "./styles";

export interface Bespoke2DLayer {
  kind:
    | "clock"
    | "orbit_hub"
    | "radar_scan"
    | "vortex"
    | "counter_dial"
    | "badge_burst"
    | "ring"
    | "circle"
    | "rect"
    | "line"
    | "wave"
    | "bolt"
    | "path"
    | "text";
  // Positioning inside 900x700 SVG stage (defaults to center 450, 340)
  x?: number;
  y?: number;
  w?: number;
  h?: number;
  r?: number;
  x2?: number;
  y2?: number;
  d?: string;
  // Colors (supports "accent", "accent2", "danger", "ink", "muted", or #HEX)
  color?: string;
  fill?: string;
  strokeWidth?: number;
  dashed?: boolean;
  opacity?: number;
  // Motion parameters
  speed?: number;        // rotation / sweep multiplier (e.g. 1..6)
  pulse?: boolean;
  floatY?: number;
  delay?: number;        // delay in frames
  // Specialized semantic parameters
  label?: string;        // big focal readout (e.g., "24/7", "96%", "@GigniloBot")
  sublabel?: string;
  items?: string[];      // orbiting nodes or burst badges (e.g. ["Video Editing", "Graphic Design", "Web Dev"])
  targetPct?: number;    // 0..100 for counter_dial
}

export interface Bespoke2DConfig {
  badge?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  layers?: Bespoke2DLayer[];
}

function resolveColor(c: string | undefined, theme: StyleTheme, isDark: boolean): string {
  const acc = ensureVividAccent(theme.accent);
  const fg = isDark ? theme.inkDark : theme.inkLight;
  if (!c) return acc;
  const low = c.trim().toLowerCase();
  if (low === "accent") return acc;
  if (low === "accent2") return theme.accent2 || "#38BDF8";
  if (low === "danger") return theme.danger || "#F43F5E";
  if (low === "ink" || low === "fg") return fg;
  if (low === "muted") return isDark ? "#94A3B8" : "#64748B";
  if (low === "none" || low === "transparent") return "none";
  if (/^#[0-9a-f]{6}$/i.test(low) || /^rgba?\(/i.test(low)) return c.trim();
  return acc;
}

function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

export const Bespoke2DStage: React.FC<{
  config: Bespoke2DConfig;
  theme: StyleTheme;
  isDark: boolean;
  lang: string;
}> = ({ config, theme, isDark, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const acc2 = theme.accent2 || "#38BDF8";
  const accInk = inkOnColor(acc);
  const fg = isDark ? theme.inkDark : theme.inkLight;
  const muted = isDark ? "#CBD5E1" : "#334155";
  const isSi = lang === "si";

  const layers: Bespoke2DLayer[] =
    Array.isArray(config.layers) && config.layers.length > 0
      ? config.layers.slice(0, 12)
      : [{ kind: "orbit_hub", x: 450, y: 330, r: 170, label: "GIGNILO", items: ["JOBS", "TASKS", "GIGS", "24/7"] }];

  return (
    <div style={{ width: "100%", display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
      {config.badge && (
        <div
          style={{
            backgroundColor: acc,
            color: accInk,
            fontFamily: KIT_FONT_UI,
            fontSize: 24,
            fontWeight: 900,
            padding: "8px 24px",
            borderRadius: 999,
            letterSpacing: 1.5,
            textTransform: "uppercase",
          }}
        >
          {config.badge}
        </div>
      )}

      {config.headline && (
        <div style={{ width: "100%", padding: "0 8px", boxSizing: "border-box" }}>
          <KineticWords
            text={config.headline}
            highlight={config.highlight}
            size={isSi ? 48 : 54}
            color={fg}
            hlBg={acc}
            hlFg={accInk}
            lang={lang}
            align="center"
          />
        </div>
      )}

      {/* 900x660 BESPOKE AI 2D ANIMATION CANVAS */}
      <div style={{ width: "100%", maxWidth: 920 }}>
        <svg viewBox="0 0 900 660" style={{ width: "100%", height: "auto", overflow: "visible" }}>
          <defs>
            <filter id="b2dGlow" x="-30%" y="-30%" width="160%" height="160%">
              <feGaussianBlur stdDeviation="8" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
            <radialGradient id="b2dCoreGrad" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor={acc} stopOpacity="0.34" />
              <stop offset="70%" stopColor={acc2} stopOpacity="0.08" />
              <stop offset="100%" stopColor={acc} stopOpacity="0" />
            </radialGradient>
          </defs>

          {layers.map((layer, idx) => {
            const delay = clamp(Number(layer.delay || 0), 0, 40);
            const f = Math.max(0, frame - delay);
            const sp = spring({ frame: f, fps, config: { damping: 12, stiffness: 220 } });
            const cx = clamp(Number(layer.x ?? 450), 60, 840);
            const cy = clamp(Number(layer.y ?? 300), 60, 600);
            const col = resolveColor(layer.color, theme, isDark);
            const fillCol = layer.fill ? resolveColor(layer.fill, theme, isDark) : "none";
            const speed = clamp(Number(layer.speed ?? 1.8), 0.2, 8);
            const floatOff = layer.floatY ? Math.sin((f / fps) * 3.2 + idx) * layer.floatY : 0;
            const pulseSc = layer.pulse ? 1 + Math.sin((f / fps) * 5.0 + idx) * 0.05 : 1;

            // 1. SPINNING 2D ANALOG CLOCK (e.g. "24/7" fast-whirling hands + bold label below!)
            if (layer.kind === "clock") {
              const radius = clamp(Number(layer.r ?? 168), 90, 220);
              const minAngle = f * 18 * speed; // Fast energetic spin!
              const hrAngle = f * 3.6 * speed;
              const ringRot = f * 1.8 * speed;
              const ticks = Array.from({ length: 12 });
              return (
                <g key={idx} transform={`translate(${cx}, ${cy - 30 + floatOff}) scale(${sp * pulseSc})`}>
                  <circle r={radius + 52} fill="url(#b2dCoreGrad)" />
                  <circle
                    r={radius + 26}
                    fill="none"
                    stroke={col}
                    strokeWidth={5}
                    strokeDasharray="18 14"
                    opacity={0.7}
                    transform={`rotate(${ringRot})`}
                  />
                  <circle
                    r={radius}
                    fill={isDark ? "#0D1526" : "#FFFFFF"}
                    stroke={col}
                    strokeWidth={10}
                    filter="url(#b2dGlow)"
                  />
                  {ticks.map((_, ti) => {
                    const ang = (ti * 30 * Math.PI) / 180;
                    const isMaj = ti % 3 === 0;
                    const r1 = radius - (isMaj ? 30 : 18);
                    const r2 = radius - 10;
                    return (
                      <line
                        key={ti}
                        x1={Math.cos(ang) * r1}
                        y1={Math.sin(ang) * r1}
                        x2={Math.cos(ang) * r2}
                        y2={Math.sin(ang) * r2}
                        stroke={isMaj ? col : muted}
                        strokeWidth={isMaj ? 7 : 3.5}
                        strokeLinecap="round"
                      />
                    );
                  })}
                  {/* Fast-spinning Hour Hand */}
                  <line
                    x1={0}
                    y1={12}
                    x2={0}
                    y2={-radius * 0.52}
                    stroke={fg}
                    strokeWidth={11}
                    strokeLinecap="round"
                    transform={`rotate(${hrAngle})`}
                  />
                  {/* Super-fast Spinning Minute Hand */}
                  <line
                    x1={0}
                    y1={18}
                    x2={0}
                    y2={-radius * 0.76}
                    stroke={col}
                    strokeWidth={8}
                    strokeLinecap="round"
                    transform={`rotate(${minAngle})`}
                  />
                  {/* Second sweep tail */}
                  <line
                    x1={0}
                    y1={24}
                    x2={0}
                    y2={-radius * 0.84}
                    stroke={theme.danger || "#F43F5E"}
                    strokeWidth={4}
                    strokeLinecap="round"
                    transform={`rotate(${minAngle * 1.9})`}
                  />
                  <circle r={14} fill={col} stroke={isDark ? "#0D1526" : "#FFFFFF"} strokeWidth={4} />
                  {/* Giant Kinetic Label Below Clock (e.g. "24/7") */}
                  {layer.label && (
                    <g transform={`translate(0, ${radius + 94})`}>
                      <rect
                        x={-165}
                        y={-46}
                        width={330}
                        height={82}
                        rx={41}
                        fill={col}
                      />
                      <text
                        x={0}
                        y={13}
                        textAnchor="middle"
                        fill={inkOnColor(col)}
                        fontFamily={KIT_FONT_UI}
                        fontSize={52}
                        fontWeight={900}
                      >
                        {layer.label}
                      </text>
                    </g>
                  )}
                  {layer.sublabel && (
                    <text
                      x={0}
                      y={radius + 174}
                      textAnchor="middle"
                      fill={muted}
                      fontFamily={kitFont(lang)}
                      fontSize={28}
                      fontWeight={700}
                    >
                      {layer.sublabel}
                    </text>
                  )}
                </g>
              );
            }

            // 2. ORBIT HUB (Central Glowing Core + Orbiting Skills / Planets / Ideas!)
            if (layer.kind === "orbit_hub") {
              const orbitR = clamp(Number(layer.r ?? 205), 130, 240);
              const items = (layer.items && layer.items.length > 0 ? layer.items : ["REMOTE JOBS", "VIDEO EDIT", "DESIGN", "WEB DEV"]).slice(0, 5);
              return (
                <g key={idx} transform={`translate(${cx}, ${cy + floatOff}) scale(${sp})`}>
                  <circle r={orbitR + 55} fill="url(#b2dCoreGrad)" />
                  <circle r={orbitR} fill="none" stroke={col} strokeWidth={3.5} strokeDasharray="10 10" opacity={0.55} transform={`rotate(${f * 0.7 * speed})`} />
                  <circle r={orbitR * 0.62} fill="none" stroke={acc2} strokeWidth={2.5} opacity={0.35} />
                  {/* Center Core */}
                  <circle r={82 * pulseSc} fill={col} filter="url(#b2dGlow)" />
                  <text
                    x={0}
                    y={10}
                    textAnchor="middle"
                    fill={inkOnColor(col)}
                    fontFamily={KIT_FONT_UI}
                    fontSize={28}
                    fontWeight={900}
                  >
                    {(layer.label || "GIGNILO").slice(0, 14)}
                  </text>
                  {/* Orbiting Nodes */}
                  {items.map((it, ii) => {
                    const baseAng = (ii * 2 * Math.PI) / items.length - Math.PI / 2;
                    const ang = baseAng + (f / fps) * 0.65 * speed;
                    const nx = Math.cos(ang) * orbitR;
                    const ny = Math.sin(ang) * (orbitR * 0.82);
                    const pillW = Math.max(150, Math.min(250, it.length * 14 + 44));
                    return (
                      <g key={ii} transform={`translate(${nx}, ${ny})`}>
                        <line x1={-nx * 0.52} y1={-ny * 0.52} x2={0} y2={0} stroke={col} strokeWidth={2} opacity={0.35} />
                        <rect
                          x={-pillW / 2}
                          y={-28}
                          width={pillW}
                          height={56}
                          rx={28}
                          fill={isDark ? "#111A2E" : "#FFFFFF"}
                          stroke={ii % 2 === 0 ? col : acc2}
                          strokeWidth={4}
                        />
                        <text
                          x={0}
                          y={8}
                          textAnchor="middle"
                          fill={fg}
                          fontFamily={kitFont(lang)}
                          fontSize={22}
                          fontWeight={800}
                        >
                          {it.slice(0, 18)}
                        </text>
                      </g>
                    );
                  })}
                </g>
              );
            }

            // 3. RADAR SCAN (360-degree sweeping detector beam + pulsing blips!)
            if (layer.kind === "radar_scan") {
              const rad = clamp(Number(layer.r ?? 200), 120, 240);
              const sweepDeg = (f * 6.5 * speed) % 360;
              const blips = [
                { x: 75, y: -62, label: (layer.items || [])[0] || "SIGNAL" },
                { x: -95, y: 45, label: (layer.items || [])[1] || "" },
                { x: 40, y: 105, label: (layer.items || [])[2] || "" },
              ];
              return (
                <g key={idx} transform={`translate(${cx}, ${cy}) scale(${sp})`}>
                  <circle r={rad} fill={isDark ? "#08121E" : "#0F172A"} stroke={col} strokeWidth={6} />
                  {[0.33, 0.66].map((k, ki) => (
                    <circle key={ki} r={rad * k} fill="none" stroke={col} strokeWidth={2} opacity={0.3} />
                  ))}
                  <line x1={-rad} y1={0} x2={rad} y2={0} stroke={col} strokeWidth={1.8} opacity={0.25} />
                  <line x1={0} y1={-rad} x2={0} y2={rad} stroke={col} strokeWidth={1.8} opacity={0.25} />
                  {/* Rotating Sweep Wedge */}
                  <g transform={`rotate(${sweepDeg})`}>
                    <path d={`M 0 0 L 0 ${-rad} A ${rad} ${rad} 0 0 1 ${rad * 0.72} ${-rad * 0.69} Z`} fill={col} opacity={0.28} />
                    <line x1={0} y1={0} x2={0} y2={-rad} stroke={col} strokeWidth={5} filter="url(#b2dGlow)" />
                  </g>
                  {blips.map((b, bi) => {
                    const p = 0.55 + 0.45 * Math.sin(f * 0.25 + bi * 2.1);
                    return (
                      <g key={bi} transform={`translate(${b.x}, ${b.y})`}>
                        <circle r={12 + p * 8} fill={theme.danger || "#F43F5E"} opacity={0.25 * p} />
                        <circle r={7} fill={theme.danger || "#F43F5E"} />
                        {b.label && (
                          <text x={14} y={5} fill="#FFFFFF" fontFamily={KIT_FONT_UI} fontSize={20} fontWeight={800}>
                            {b.label.slice(0, 14)}
                          </text>
                        )}
                      </g>
                    );
                  })}
                  {layer.label && (
                    <text x={0} y={rad + 56} textAnchor="middle" fill={col} fontFamily={KIT_FONT_UI} fontSize={36} fontWeight={900}>
                      {layer.label}
                    </text>
                  )}
                </g>
              );
            }

            // 4. VORTEX / SWIRLING COSMIC RINGS (Black holes, mysteries, illusions, storms!)
            if (layer.kind === "vortex") {
              const rad = clamp(Number(layer.r ?? 200), 110, 240);
              const rings = [1.0, 0.82, 0.64, 0.48, 0.32];
              return (
                <g key={idx} transform={`translate(${cx}, ${cy}) scale(${sp})`}>
                  <circle r={rad + 50} fill="url(#b2dCoreGrad)" />
                  {rings.map((k, ri) => (
                    <ellipse
                      key={ri}
                      rx={rad * k}
                      ry={rad * k * (0.62 + ri * 0.07)}
                      fill="none"
                      stroke={ri % 2 === 0 ? col : acc2}
                      strokeWidth={6 - ri * 0.7}
                      strokeDasharray={`${48 - ri * 5} ${22 + ri * 4}`}
                      opacity={0.9 - ri * 0.1}
                      transform={`rotate(${f * (ri % 2 === 0 ? 1 : -1.25) * (2.2 + ri * 0.9) * speed})`}
                    />
                  ))}
                  <circle r={44 * pulseSc} fill="#05070D" stroke={col} strokeWidth={5} filter="url(#b2dGlow)" />
                  {layer.label && (
                    <text x={0} y={rad + 54} textAnchor="middle" fill={fg} fontFamily={KIT_FONT_UI} fontSize={40} fontWeight={900}>
                      {layer.label}
                    </text>
                  )}
                </g>
              );
            }

            // 5. COUNTER DIAL (Sweeping Radial Percentage / Stat Gauge!)
            if (layer.kind === "counter_dial") {
              const rad = clamp(Number(layer.r ?? 175), 100, 220);
              const pct = clamp(Number(layer.targetPct ?? 88), 5, 100);
              const prog = interpolate(f, [0, 28], [0, pct / 100], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
              const circ = 2 * Math.PI * rad;
              return (
                <g key={idx} transform={`translate(${cx}, ${cy}) scale(${sp})`}>
                  <circle r={rad} fill="none" stroke={isDark ? "rgba(255,255,255,0.12)" : "rgba(15,23,42,0.12)"} strokeWidth={24} />
                  <circle
                    r={rad}
                    fill="none"
                    stroke={col}
                    strokeWidth={24}
                    strokeLinecap="round"
                    strokeDasharray={circ}
                    strokeDashoffset={circ * (1 - prog)}
                    transform="rotate(-90)"
                    filter="url(#b2dGlow)"
                  />
                  <text x={0} y={14} textAnchor="middle" fill={fg} fontFamily={KIT_FONT_UI} fontSize={78} fontWeight={900}>
                    {layer.label || `${Math.round(prog * 100)}%`}
                  </text>
                  {layer.sublabel && (
                    <text x={0} y={62} textAnchor="middle" fill={muted} fontFamily={kitFont(lang)} fontSize={26} fontWeight={700}>
                      {layer.sublabel.slice(0, 28)}
                    </text>
                  )}
                </g>
              );
            }

            // 6. BADGE BURST (Staggered Popping 2D Cards around a Center Anchor!)
            if (layer.kind === "badge_burst") {
              const items = (layer.items && layer.items.length > 0 ? layer.items : ["Remote Jobs", "Video Editing", "Graphic Design", "Web Dev", "Tasks", "Bounties"]).slice(0, 6);
              const positions = [
                { dx: -220, dy: -130, rot: -4 },
                { dx: 220, dy: -120, rot: 4 },
                { dx: -240, dy: 25, rot: 3 },
                { dx: 240, dy: 30, rot: -3 },
                { dx: -175, dy: 165, rot: -2 },
                { dx: 185, dy: 165, rot: 3 },
              ];
              return (
                <g key={idx} transform={`translate(${cx}, ${cy})`}>
                  <circle r={185} fill="url(#b2dCoreGrad)" />
                  {/* Center Focal Circle */}
                  <g transform={`scale(${sp * pulseSc})`}>
                    <rect x={-145} y={-58} width={290} height={116} rx={30} fill={col} filter="url(#b2dGlow)" />
                    <text x={0} y={14} textAnchor="middle" fill={inkOnColor(col)} fontFamily={KIT_FONT_UI} fontSize={40} fontWeight={900}>
                      {(layer.label || "GIGNILO").slice(0, 14)}
                    </text>
                  </g>
                  {items.map((it, bi) => {
                    const bsp = spring({ frame: Math.max(0, f - 4 - bi * 4), fps, config: { damping: 11, stiffness: 260 } });
                    const pos = positions[bi % positions.length];
                    const bw = Math.max(180, Math.min(270, it.length * 14 + 48));
                    return (
                      <g
                        key={bi}
                        transform={`translate(${pos.dx * bsp}, ${pos.dy * bsp}) rotate(${pos.rot}) scale(${bsp})`}
                        opacity={bsp}
                      >
                        <rect
                          x={-bw / 2}
                          y={-32}
                          width={bw}
                          height={64}
                          rx={20}
                          fill={isDark ? "#131D31" : "#FFFFFF"}
                          stroke={bi % 2 === 0 ? col : acc2}
                          strokeWidth={4}
                        />
                        <text x={0} y={9} textAnchor="middle" fill={fg} fontFamily={kitFont(lang)} fontSize={24} fontWeight={800}>
                          {it.slice(0, 20)}
                        </text>
                      </g>
                    );
                  })}
                </g>
              );
            }

            // 7. ANIMATED WAVE / SIGNAL PULSE
            if (layer.kind === "wave") {
              const pts: string[] = [];
              for (let x = 60; x <= 840; x += 20) {
                const y = cy + Math.sin(x * 0.022 + f * 0.22 * speed) * clamp(Number(layer.h ?? 65), 20, 140);
                pts.push(`${x === 60 ? "M" : "L"} ${x} ${y.toFixed(1)}`);
              }
              return (
                <path
                  key={idx}
                  d={pts.join(" ")}
                  fill="none"
                  stroke={col}
                  strokeWidth={clamp(Number(layer.strokeWidth ?? 8), 3, 18)}
                  strokeLinecap="round"
                  opacity={clamp(Number(layer.opacity ?? 0.9), 0.1, 1)}
                  filter="url(#b2dGlow)"
                />
              );
            }

            // 8. LIGHTNING BOLT / IMPACT SYMBOL
            if (layer.kind === "bolt") {
              const sc = clamp(Number(layer.r ?? 120) / 100, 0.5, 2.2) * sp * pulseSc;
              return (
                <g key={idx} transform={`translate(${cx}, ${cy + floatOff}) scale(${sc})`}>
                  <polygon
                    points="12,-95 -52,8 -6,8 -24,95 56,-14 8,-14"
                    fill={col}
                    stroke={fg}
                    strokeWidth={4}
                    filter="url(#b2dGlow)"
                  />
                </g>
              );
            }

            // 9. BASIC VECTOR PRIMITIVES (ring, circle, rect, line, path, text)
            if (layer.kind === "ring" || layer.kind === "circle") {
              const r = clamp(Number(layer.r ?? 110), 12, 290);
              return (
                <circle
                  key={idx}
                  cx={cx}
                  cy={cy + floatOff}
                  r={r * sp * pulseSc}
                  fill={layer.kind === "circle" ? (fillCol === "none" ? col : fillCol) : "none"}
                  stroke={col}
                  strokeWidth={clamp(Number(layer.strokeWidth ?? 6), 2, 22)}
                  strokeDasharray={layer.dashed ? "14 10" : undefined}
                  opacity={clamp(Number(layer.opacity ?? 0.9), 0.08, 1)}
                  transform={`rotate(${f * speed * 1.4} ${cx} ${cy + floatOff})`}
                />
              );
            }

            if (layer.kind === "rect") {
              const rw = clamp(Number(layer.w ?? 260), 20, 760);
              const rh = clamp(Number(layer.h ?? 110), 16, 440);
              return (
                <rect
                  key={idx}
                  x={cx - rw / 2}
                  y={cy - rh / 2 + floatOff}
                  width={rw * sp}
                  height={rh}
                  rx={20}
                  fill={fillCol === "none" ? (isDark ? "#131D31" : "#FFFFFF") : fillCol}
                  stroke={col}
                  strokeWidth={clamp(Number(layer.strokeWidth ?? 4), 1, 14)}
                  opacity={clamp(Number(layer.opacity ?? 0.95), 0.1, 1)}
                />
              );
            }

            if (layer.kind === "line") {
              const x2 = clamp(Number(layer.x2 ?? cx + 180), 20, 880);
              const y2 = clamp(Number(layer.y2 ?? cy), 20, 640);
              const lx = interpolate(sp, [0, 1], [cx, x2]);
              const ly = interpolate(sp, [0, 1], [cy, y2]);
              return (
                <line
                  key={idx}
                  x1={cx}
                  y1={cy}
                  x2={lx}
                  y2={ly}
                  stroke={col}
                  strokeWidth={clamp(Number(layer.strokeWidth ?? 6), 2, 18)}
                  strokeLinecap="round"
                  strokeDasharray={layer.dashed ? "12 10" : undefined}
                />
              );
            }

            if (layer.kind === "path" && layer.d) {
              return (
                <path
                  key={idx}
                  d={String(layer.d).slice(0, 600)}
                  fill={fillCol}
                  stroke={col}
                  strokeWidth={clamp(Number(layer.strokeWidth ?? 6), 2, 18)}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  opacity={clamp(Number(layer.opacity ?? 0.95), 0.1, 1)}
                  transform={`translate(0, ${floatOff})`}
                />
              );
            }

            if (layer.kind === "text" && layer.label) {
              return (
                <text
                  key={idx}
                  x={cx}
                  y={cy + floatOff}
                  textAnchor="middle"
                  fill={col}
                  fontFamily={kitFont(lang)}
                  fontSize={clamp(Number(layer.r ?? 44), 20, 108)}
                  fontWeight={900}
                  opacity={sp}
                >
                  {String(layer.label).slice(0, 42)}
                </text>
              );
            }

            return null;
          })}
        </svg>
      </div>

      {config.subtext && (
        <div
          style={{
            fontFamily: kitFont(lang),
            fontSize: isSi ? 33 : 35,
            fontWeight: 700,
            color: muted,
            textAlign: "center",
            lineHeight: 1.4,
            maxWidth: "92%",
          }}
        >
          {config.subtext}
        </div>
      )}
    </div>
  );
};
