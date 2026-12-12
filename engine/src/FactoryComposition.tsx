import React from "react";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadSinhala } from "@remotion/google-fonts/NotoSansSinhala";
import {
  AbsoluteFill,
  Easing,
  Sequence,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  BarChartGraphic,
  DomainCompareGraphic,
  LogoWallGraphic,
  MapRouteGraphic,
  TimelineGraphic,
} from "./components/EditorialGraphics";
import { KineticCaptionBar } from "./components/KineticCaptionBar";
import { RegionBadge } from "./components/RegionBadge";
import type { FactoryProps, FactoryScene, StyleDNA, TransitionType } from "./types";

const { fontFamily: interFont } = loadInter("normal", { weights: ["500", "700", "800", "900"], subsets: ["latin"] });
const { fontFamily: sinhalaFont } = loadSinhala("normal", { weights: ["500", "700", "800", "900"], subsets: ["sinhala"] });

const TransitionShell: React.FC<{ type?: TransitionType; children: React.ReactNode }> = ({
  type = "mask-wipe",
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (type === "slide-push") {
    const sp = spring({ frame, fps, config: { damping: 15, stiffness: 240, mass: 0.6 } });
    return <AbsoluteFill style={{ transform: `translateX(${interpolate(sp, [0, 1], [1080, 0])}px)` }}>{children}</AbsoluteFill>;
  }
  if (type === "zoom-through") {
    const sp = spring({ frame, fps, config: { damping: 14, stiffness: 210, mass: 0.6 } });
    return <AbsoluteFill style={{ transform: `scale(${interpolate(sp, [0, 1], [1.18, 1])})`, opacity: interpolate(frame, [0, 5], [0.2, 1], { extrapolateRight: "clamp" }) }}>{children}</AbsoluteFill>;
  }
  if (type === "card-flip") {
    const sp = spring({ frame, fps, config: { damping: 15, stiffness: 190 } });
    return <AbsoluteFill style={{ transform: `perspective(1200px) rotateY(${interpolate(sp, [0, 1], [-24, 0])}deg)` }}>{children}</AbsoluteFill>;
  }
  if (type === "mask-wipe") {
    const pct = interpolate(frame, [0, Math.round(fps * 0.24)], [100, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return <AbsoluteFill style={{ clipPath: `inset(${pct}% 0 0 0)` }}>{children}</AbsoluteFill>;
  }
  return <AbsoluteFill>{children}</AbsoluteFill>;
};

const SurfaceLayer: React.FC<{ dna: StyleDNA; mode: "light" | "dark"; seed: number }> = ({ dna, mode, seed }) => {
  const frame = useCurrentFrame();
  const bg = mode === "light" ? dna.palette.bg[0] : dna.palette.bg[1];
  const accent = dna.palette.accent[0] || "#B6F23A";
  const accent2 = dna.palette.accent[1] || "#2E86AB";
  const lineCol = mode === "light" ? "rgba(20,17,15,0.075)" : "rgba(255,255,255,0.065)";
  const step = dna.surface.grid.step_px || 64;
  const drift = (frame * 0.5) % step;

  return (
    <AbsoluteFill style={{ backgroundColor: bg, overflow: "hidden" }}>
      {/* Subtle animated editorial grid / dot surface */}
      <AbsoluteFill
        style={{
          backgroundImage:
            dna.surface.grid.kind === "dot"
              ? `radial-gradient(${lineCol} 2px, transparent 2px)`
              : `linear-gradient(to right, ${lineCol} 1px, transparent 1px), linear-gradient(to bottom, ${lineCol} 1px, transparent 1px)`,
          backgroundSize: `${step}px ${step}px`,
          backgroundPosition: `${drift}px ${drift * 0.5}px`,
        }}
      />
      {/* Subtle architectural accent orb */}
      <div
        style={{
          position: "absolute",
          width: 680,
          height: 680,
          borderRadius: "50%",
          top: seed % 2 === 0 ? -180 : 1220,
          right: seed % 2 === 0 ? -180 : 520,
          background: `radial-gradient(circle, ${mode === "dark" ? accent : accent2}22 0%, transparent 68%)`,
          filter: "blur(32px)",
        }}
      />
    </AbsoluteFill>
  );
};

function renderHighlight(headline: string, highlight: string | undefined, accent: string, isDark: boolean) {
  if (!highlight || !headline.includes(highlight)) return headline;
  const parts = headline.split(highlight);
  return (
    <>
      {parts[0]}
      <span
        style={{
          background: accent,
          color: "#0D1420",
          padding: "2px 14px",
          borderRadius: 12,
          display: "inline-block",
        }}
      >
        {highlight}
      </span>
      {parts.slice(1).join(highlight)}
    </>
  );
}

const SceneView: React.FC<{
  scene: FactoryScene;
  idx: number;
  dna: StyleDNA;
  lang: string;
  regionCode: "LK" | "IN" | "GLOBAL";
}> = ({ scene, idx, dna, lang, regionCode }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const mode = scene.mode || (idx % 2 === 0 ? "light" : "dark");
  const isDark = mode === "dark";
  const fg = isDark ? dna.palette.fg[1] : dna.palette.fg[0];
  const accent = dna.palette.accent[0] || "#B6F23A";
  const accent2 = dna.palette.accent[1] || "#2E86AB";
  const danger = dna.palette.roles.danger || "#D93829";
  const isSi = lang === "si";
  const fontFam = isSi ? `${sinhalaFont}, ${interFont}, sans-serif` : `${interFont}, sans-serif`;
  const ls = isSi ? 0 : `${dna.type.display.tracking_em}em`;

  const enterEase = Easing.bezier(...dna.motion.easing.enter);
  const tIn = interpolate(frame, [0, Math.round(fps * 0.36)], [0, 1], { extrapolateRight: "clamp", easing: enterEase });
  const push = interpolate(frame, [0, Math.max(1, durationInFrames)], [1, 1 + (dna.motion.camera.push_in_pct || 5) / 100]);
  const safe = dna.layout.safe;

  // Rolling counter for stat-hero
  const rollNum =
    typeof scene.stat_num === "number"
      ? Math.round(interpolate(frame, [2, Math.round(fps * 0.85)], [0, scene.stat_num], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })).toLocaleString()
      : null;

  return (
    <AbsoluteFill style={{ fontFamily: fontFam, letterSpacing: ls, overflow: "hidden" }}>
      <SurfaceLayer dna={dna} mode={mode} seed={idx} />

      <AbsoluteFill
        style={{
          padding: `${safe.top - 10}px ${safe.side}px ${safe.bottom - 10}px`,
          justifyContent: "center",
          transform: `scale(${push})`,
        }}
      >
        {/* 1. HOOK-TYPE: Masked Kinetic Editorial Opener */}
        {scene.type === "hook-type" && (
          <div style={{ transform: `translateY(${interpolate(tIn, [0, 1], [54, 0])}px)`, opacity: tIn }}>
            {scene.kicker && (
              <div style={{ display: "inline-block", background: isDark ? accent : "#14110F", color: isDark ? "#0D1420" : "#FFFFFF", fontWeight: 900, fontSize: 23, padding: "10px 22px", borderRadius: 10, marginBottom: 28, letterSpacing: 1 }}>
                {scene.kicker}
              </div>
            )}
            <div style={{ fontSize: isSi ? 66 : 82, fontWeight: 900, lineHeight: isSi ? 1.24 : 1.08, color: fg }}>
              {renderHighlight(scene.headline || "", scene.highlight, accent, isDark)}
            </div>
            {scene.subtext && (
              <div style={{ marginTop: 26, fontSize: 32, fontWeight: 700, color: fg, opacity: 0.78, lineHeight: 1.4, borderLeft: `6px solid ${accent}`, paddingLeft: 22 }}>
                {scene.subtext}
              </div>
            )}
          </div>
        )}

        {/* 2. STAT-HERO: Rolling Telemetry Number + Ring */}
        {scene.type === "stat-hero" && (
          <div style={{ textAlign: "center", transform: `scale(${interpolate(tIn, [0, 1], [0.86, 1])})`, opacity: tIn }}>
            <div style={{ fontSize: 25, fontWeight: 900, color: accent2, letterSpacing: 1.5, marginBottom: 18 }}>{scene.kicker}</div>
            <div style={{ fontSize: 138, fontWeight: 900, color: isDark ? accent : "#14110F", lineHeight: 1.0, marginBottom: 22, fontFamily: interFont }}>
              {rollNum !== null ? `${scene.stat_prefix || ""}${rollNum}${scene.stat_suffix || ""}` : scene.stat_value}
            </div>
            <div style={{ fontSize: isSi ? 48 : 54, fontWeight: 900, color: fg, lineHeight: 1.22, marginBottom: 16 }}>{scene.stat_label}</div>
            {scene.subtext && <div style={{ fontSize: 30, fontWeight: 600, color: fg, opacity: 0.76, lineHeight: 1.4 }}>{scene.subtext}</div>}
          </div>
        )}

        {/* 3. MAP-ROUTE: Animated Global Submarine / Remote Connection Map */}
        {scene.type === "map-route" && (
          <div style={{ opacity: tIn }}>
            {scene.kicker && <div style={{ fontSize: 24, fontWeight: 900, color: accent2, marginBottom: 10 }}>{scene.kicker}</div>}
            {scene.headline && <div style={{ fontSize: isSi ? 48 : 54, fontWeight: 900, color: fg, lineHeight: 1.2, marginBottom: 26 }}>{scene.headline}</div>}
            <MapRouteGraphic nodes={scene.nodes || ["Colombo", "Singapore", "London", "US"]} badge={scene.route_badge} accent={accent} accent2={accent2} fg={fg} isDark={isDark} />
          </div>
        )}

        {/* 4. CHART-BAR: Animated Editorial Data Bars */}
        {scene.type === "chart-bar" && (
          <div style={{ opacity: tIn }}>
            {scene.kicker && <div style={{ fontSize: 24, fontWeight: 900, color: accent2, marginBottom: 10 }}>{scene.kicker}</div>}
            {scene.headline && <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: fg, lineHeight: 1.2, marginBottom: 34 }}>{scene.headline}</div>}
            <BarChartGraphic bars={scene.bars || []} accent={accent} accent2={accent2} fg={fg} isDark={isDark} />
          </div>
        )}

        {/* 5. TIMELINE: Animated Historical / Career Progression */}
        {scene.type === "timeline" && (
          <div style={{ opacity: tIn }}>
            {scene.kicker && <div style={{ fontSize: 24, fontWeight: 900, color: accent2, marginBottom: 10 }}>{scene.kicker}</div>}
            {scene.headline && <div style={{ fontSize: isSi ? 46 : 52, fontWeight: 900, color: fg, lineHeight: 1.2, marginBottom: 28 }}>{scene.headline}</div>}
            <TimelineGraphic steps={scene.steps || []} accent={accent} accent2={accent2} fg={fg} isDark={isDark} />
          </div>
        )}

        {/* 6. DOMAIN-COMPARE: Forensic Browser Scam Check UI */}
        {scene.type === "domain-compare" && (
          <div style={{ opacity: tIn }}>
            {scene.kicker && <div style={{ fontSize: 24, fontWeight: 900, color: danger, marginBottom: 10 }}>{scene.kicker}</div>}
            {scene.headline && <div style={{ fontSize: isSi ? 46 : 52, fontWeight: 900, color: fg, lineHeight: 1.2, marginBottom: 28 }}>{scene.headline}</div>}
            <DomainCompareGraphic
              badUrl={scene.bad_url || "whatsapp-bonus-task.xyz/pay"}
              badNote={scene.bad_note || "Asks for deposit / registration fee"}
              goodUrl={scene.good_url || "company.com/careers"}
              goodNote={scene.good_note || "Official employer domain — $0 to apply"}
              accent={accent}
              danger={danger}
              fg={fg}
              isDark={isDark}
            />
          </div>
        )}

        {/* 7. QUOTE-CARD: 3D Editorial Documentary Fact File + Animated Marker */}
        {scene.type === "quote-card" && (
          <div
            style={{
              background: "#FFFDF8",
              color: "#14110F",
              borderRadius: 28,
              padding: "44px 42px",
              border: "3px solid #14110F",
              boxShadow: "0 24px 60px rgba(0,0,0,0.28)",
              transform: `perspective(1100px) rotateY(${interpolate(tIn, [0, 1], [-14, -2])}deg) scale(${interpolate(tIn, [0, 1], [0.9, 1])})`,
              opacity: tIn,
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", borderBottom: "3px solid #14110F", paddingBottom: 14, marginBottom: 26, fontSize: 20, fontWeight: 900, color: "#475569" }}>
              <span>{scene.kicker || "VERIFIED RECORD"}</span>
              <span>FACT FILE</span>
            </div>
            <div style={{ fontSize: isSi ? 42 : 48, fontWeight: 900, lineHeight: 1.3, color: "#14110F", marginBottom: 22 }}>
              {renderHighlight(scene.headline || "", scene.highlight, accent, false)}
            </div>
            {scene.subtext && <div style={{ fontSize: 28, fontWeight: 600, color: "#334155", lineHeight: 1.4 }}>{scene.subtext}</div>}
            {scene.source_credit && <div style={{ marginTop: 22, fontSize: 21, fontWeight: 800, color: accent2 }}>Source: {scene.source_credit}</div>}
          </div>
        )}

        {/* 8. COMPARISON-SPLIT: High-Contrast Trap vs Reality */}
        {scene.type === "comparison-split" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
            {scene.headline && <div style={{ fontSize: isSi ? 46 : 52, fontWeight: 900, color: fg, lineHeight: 1.2, marginBottom: 6 }}>{scene.headline}</div>}
            <div style={{ background: isDark ? "rgba(217,56,41,0.16)" : "rgba(217,56,41,0.10)", border: `3px solid ${danger}`, borderRadius: dna.layout.card.radius, padding: 34, transform: `translateX(${interpolate(tIn, [0, 1], [-70, 0])}px)`, opacity: tIn }}>
              <div style={{ fontSize: 22, fontWeight: 900, color: danger, marginBottom: 10 }}>{scene.top_label}</div>
              <div style={{ fontSize: isSi ? 38 : 42, fontWeight: 800, color: fg, lineHeight: 1.28 }}>{scene.top_text}</div>
            </div>
            <div style={{ background: isDark ? "rgba(182,242,58,0.14)" : "rgba(182,242,58,0.22)", border: `3px solid ${isDark ? accent : "#15803D"}`, borderRadius: dna.layout.card.radius, padding: 34, transform: `translateX(${interpolate(tIn, [0, 1], [70, 0])}px)`, opacity: tIn }}>
              <div style={{ fontSize: 22, fontWeight: 900, color: isDark ? accent : "#15803D", marginBottom: 10 }}>{scene.bottom_label}</div>
              <div style={{ fontSize: isSi ? 38 : 42, fontWeight: 900, color: fg, lineHeight: 1.28 }}>{scene.bottom_text}</div>
            </div>
          </div>
        )}

        {/* 9. LOGO-WALL: Real Employer / Skill Category Cards */}
        {scene.type === "logo-wall" && (
          <div style={{ opacity: tIn }}>
            {scene.kicker && <div style={{ fontSize: 24, fontWeight: 900, color: accent2, marginBottom: 10 }}>{scene.kicker}</div>}
            {scene.headline && <div style={{ fontSize: isSi ? 48 : 54, fontWeight: 900, color: fg, lineHeight: 1.2, marginBottom: 30 }}>{scene.headline}</div>}
            <LogoWallGraphic logos={scene.logos || []} accent={accent} fg={fg} isDark={isDark} />
          </div>
        )}

        {/* 10. TELEGRAM-CARD: Sleek Phone Frame Showing Real GIGNILO Job Alert */}
        {scene.type === "telegram-card" && (
          <div style={{ transform: `translateY(${interpolate(tIn, [0, 1], [64, 0])}px)`, opacity: tIn }}>
            <div style={{ background: "#0E1726", border: "4px solid #334155", borderRadius: 42, padding: 26, boxShadow: "0 32px 80px rgba(0,0,0,0.55)" }}>
              {/* Phone Telegram Header Bar */}
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", paddingBottom: 18, marginBottom: 22, borderBottom: "1.5px solid rgba(255,255,255,0.12)" }}>
                <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                  <div style={{ width: 42, height: 42, borderRadius: 12, background: accent, color: "#0D1420", fontWeight: 900, fontSize: 24, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: interFont }}>G</div>
                  <div>
                    <div style={{ color: "#FFFFFF", fontSize: 22, fontWeight: 900 }}>GIGNILO Alerts</div>
                    <div style={{ color: accent, fontSize: 16, fontWeight: 700 }}>Scam-Screened Live Feed</div>
                  </div>
                </div>
                <RegionBadge code={regionCode} />
              </div>

              {/* Message Bubble */}
              <div style={{ background: "#162338", border: `2px solid ${accent}88`, borderRadius: 26, padding: 30 }}>
                <div style={{ display: "inline-block", background: accent, color: "#0D1420", fontWeight: 900, fontSize: 20, padding: "6px 16px", borderRadius: 8, marginBottom: 16 }}>
                  {scene.kicker || "LIVE OPENING"}
                </div>
                <div style={{ fontSize: isSi ? 42 : 46, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.2, marginBottom: 10 }}>{scene.job_title}</div>
                <div style={{ fontSize: 26, fontWeight: 700, color: "#94A3B8", marginBottom: 22 }}>{scene.company}</div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 12, marginBottom: 20 }}>
                  {scene.pay && <span style={{ background: accent, color: "#0D1420", fontWeight: 900, fontSize: 28, padding: "10px 22px", borderRadius: 14 }}>{scene.pay}</span>}
                  {scene.skill_tag && <span style={{ background: "rgba(56,189,248,0.18)", color: "#7DD3FC", fontWeight: 800, fontSize: 24, padding: "10px 20px", borderRadius: 14 }}>{scene.skill_tag}</span>}
                </div>
                {scene.subtext && <div style={{ fontSize: 26, fontWeight: 600, color: "#CBD5E1", lineHeight: 1.38 }}>{scene.subtext}</div>}
              </div>
            </div>
          </div>
        )}

        {/* 11. CHECKLIST: Staggered Editorial Action / Safety Checklist */}
        {scene.type === "checklist" && (
          <div style={{ opacity: tIn }}>
            <div style={{ fontSize: 24, fontWeight: 900, color: accent2, marginBottom: 10 }}>{scene.kicker}</div>
            <div style={{ fontSize: isSi ? 50 : 58, fontWeight: 900, color: fg, marginBottom: 28, lineHeight: 1.2 }}>{scene.headline}</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
              {(scene.items || []).map((it, i) => {
                const sp = spring({ frame: Math.max(0, frame - i * 8), fps, config: { damping: 14, stiffness: 190 } });
                return (
                  <div key={i} style={{ display: "flex", gap: 18, alignItems: "center", background: isDark ? "#152236" : "#FFFFFF", border: `2px solid ${accent2}44`, borderRadius: 20, padding: "22px 26px", transform: `translateX(${interpolate(sp, [0, 1], [-46, 0])}px)`, opacity: sp }}>
                    <div style={{ minWidth: 46, height: 46, borderRadius: 12, background: accent, color: "#0D1420", fontWeight: 900, fontSize: 24, display: "flex", alignItems: "center", justifyContent: "center" }}>{i + 1}</div>
                    <div style={{ fontSize: isSi ? 30 : 34, fontWeight: 800, color: fg, lineHeight: 1.34 }}>{it}</div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* 12. OUTRO-BRAND: Crisp High-Impact GIGNILO CTA */}
        {scene.type === "outro-brand" && (
          <div style={{ textAlign: "center", transform: `scale(${interpolate(tIn, [0, 1], [0.86, 1])})`, opacity: tIn }}>
            <div style={{ width: 112, height: 112, borderRadius: 28, background: accent, color: "#0D1420", fontWeight: 900, fontSize: 66, display: "flex", alignItems: "center", justifyContent: "center", margin: "0 auto 28px", boxShadow: `0 0 42px ${accent}55`, fontFamily: interFont }}>G</div>
            <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: fg, lineHeight: 1.2, marginBottom: 18 }}>{scene.headline}</div>
            <div style={{ fontSize: 30, fontWeight: 600, color: fg, opacity: 0.82, marginBottom: 34 }}>{scene.subtext}</div>
            <div style={{ display: "inline-block", background: accent, color: "#0D1420", fontWeight: 900, fontSize: 42, padding: "18px 48px", borderRadius: 999, fontFamily: interFont }}>
              {scene.handle || "@GigniloBot"}
            </div>
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const FactoryComposition: React.FC<FactoryProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  let cursor = 0;
  const timeline = (props.scenes || []).map((sc, i) => {
    const start = cursor;
    const isLast = i === props.scenes.length - 1;
    const dur = isLast ? Math.max(30, durationInFrames - start) : Math.max(24, Math.round(sc.duration_s * fps));
    cursor += dur;
    return { sc, start, dur, idx: i };
  });

  const activeEntry = timeline.find((t) => frame >= t.start && frame < t.start + t.dur);
  const activeMode = activeEntry?.sc.mode || (activeEntry && activeEntry.idx % 2 === 1 ? "dark" : "light");
  const isDark = activeMode === "dark";
  const fontFam = props.lang === "si" ? `${sinhalaFont}, ${interFont}, sans-serif` : `${interFont}, sans-serif`;

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 100], { extrapolateRight: "clamp" });
  const showFooter = frame >= Math.max(0, durationInFrames - Math.round(fps * 4.5));

  return (
    <AbsoluteFill>
      {timeline.map(({ sc, start, dur, idx }) => (
        <Sequence key={sc.id || idx} from={start} durationInFrames={dur}>
          <TransitionShell type={idx === 0 ? "hard-cut" : sc.transition || "mask-wipe"}>
            <SceneView scene={sc} idx={idx} dna={props.dna} lang={props.lang} regionCode={props.regionCode} />
          </TransitionShell>
        </Sequence>
      ))}

      {/* Word-synced Kinetic Caption Bursts (No boxy bars!) */}
      <KineticCaptionBar
        words={props.words}
        lang={props.lang}
        accent={props.dna.palette.accent[0] || "#B6F23A"}
        isDark={isDark}
        fontFamily={fontFam}
      />

      {/* Minimal Top Brand Header + Progress Bar + Honest Disclaimer */}
      <AbsoluteFill style={{ pointerEvents: "none", zIndex: 50 }}>
        <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 6, background: "rgba(0,0,0,0.2)" }}>
          <div style={{ height: "100%", width: `${progress}%`, background: props.dna.palette.accent[0] }} />
        </div>
        <div style={{ position: "absolute", top: 56, left: 48, right: 48, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: "rgba(13,20,32,0.88)", borderRadius: 999, padding: "8px 18px 8px 10px" }}>
            <div style={{ width: 34, height: 34, borderRadius: 9, background: "#B6F23A", color: "#0D1420", fontWeight: 900, fontSize: 22, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Inter, sans-serif" }}>G</div>
            <span style={{ fontFamily: "Inter, sans-serif", fontWeight: 800, fontSize: 19, color: "#FFFFFF", letterSpacing: 1.4 }}>GIGNILO</span>
          </div>
          <RegionBadge code={props.regionCode} />
        </div>
        {showFooter && (
          <div style={{ position: "absolute", bottom: 40, left: 48, right: 48, textAlign: "center", fontSize: 20, fontWeight: 700, color: isDark ? "#CBD5E1" : "#334155" }}>
            {props.footer}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
