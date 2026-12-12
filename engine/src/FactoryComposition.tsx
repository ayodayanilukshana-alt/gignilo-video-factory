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
import { RegionBadge } from "./components/RegionBadge";
import type { FactoryProps, FactoryScene, StyleDNA } from "./types";

const { fontFamily: interFont } = loadInter("normal", { weights: ["500", "700", "800", "900"], subsets: ["latin"] });
const { fontFamily: sinhalaFont } = loadSinhala("normal", { weights: ["500", "700", "800", "900"], subsets: ["sinhala"] });

const SurfaceLayer: React.FC<{ dna: StyleDNA; mode: "light" | "dark" }> = ({ dna, mode }) => {
  const bg = mode === "light" ? dna.palette.bg[0] : dna.palette.bg[1];
  const lineCol = mode === "light" ? "rgba(20,17,15,0.08)" : "rgba(255,255,255,0.07)";
  const step = dna.surface.grid.step_px || 64;
  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        backgroundImage: `linear-gradient(to right, ${lineCol} 1px, transparent 1px), linear-gradient(to bottom, ${lineCol} 1px, transparent 1px)`,
        backgroundSize: `${step}px ${step}px`,
      }}
    />
  );
};

const SceneView: React.FC<{ scene: FactoryScene; dna: StyleDNA; lang: string; regionCode: "LK" | "IN" | "GLOBAL" }> = ({
  scene,
  dna,
  lang,
  regionCode,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const mode = scene.mode || "light";
  const fg = mode === "light" ? dna.palette.fg[0] : dna.palette.fg[1];
  const accent = dna.palette.accent[0] || "#B6F23A";
  const accent2 = dna.palette.accent[1] || "#2E86AB";
  const isSi = lang === "si";
  const fontFam = isSi ? `${sinhalaFont}, ${interFont}, sans-serif` : `${interFont}, sans-serif`;
  const ls = isSi ? 0 : `${dna.type.display.tracking_em}em`;

  const enterEase = Easing.bezier(...dna.motion.easing.enter);
  const tIn = interpolate(frame, [0, Math.round(fps * 0.45)], [0, 1], { extrapolateRight: "clamp", easing: enterEase });
  const push = interpolate(frame, [0, Math.max(1, durationInFrames)], [1, 1 + (dna.motion.camera.push_in_pct || 5) / 100]);
  const safe = dna.layout.safe;

  return (
    <AbsoluteFill style={{ fontFamily: fontFam, letterSpacing: ls, overflow: "hidden" }}>
      <SurfaceLayer dna={dna} mode={mode} />

      <AbsoluteFill
        style={{
          padding: `${safe.top}px ${safe.side}px ${safe.bottom}px`,
          justifyContent: "center",
          transform: `scale(${push})`,
        }}
      >
        {scene.type === "hook-type" && (
          <div style={{ transform: `translateY(${interpolate(tIn, [0, 1], [64, 0])}px)`, opacity: tIn }}>
            {scene.kicker && (
              <div style={{ display: "inline-block", background: accent, color: "#0D1420", fontWeight: 900, fontSize: 24, padding: "10px 22px", borderRadius: 12, marginBottom: 32 }}>
                {scene.kicker}
              </div>
            )}
            <div style={{ fontSize: isSi ? 68 : 82, fontWeight: 900, lineHeight: isSi ? 1.24 : 1.06, color: fg }}>
              {scene.headline}
            </div>
          </div>
        )}

        {scene.type === "stat-hero" && (
          <div style={{ textAlign: "center", transform: `scale(${interpolate(tIn, [0, 1], [0.85, 1])})`, opacity: tIn }}>
            <div style={{ fontSize: 26, fontWeight: 800, color: accent2, marginBottom: 22 }}>{scene.kicker}</div>
            <div style={{ fontSize: 132, fontWeight: 900, color: accent, lineHeight: 1.0, marginBottom: 24 }}>{scene.stat_value}</div>
            <div style={{ fontSize: isSi ? 48 : 54, fontWeight: 800, color: fg, lineHeight: 1.22, marginBottom: 18 }}>{scene.stat_label}</div>
            {scene.subtext && <div style={{ fontSize: 32, fontWeight: 600, color: fg, opacity: 0.78, lineHeight: 1.4 }}>{scene.subtext}</div>}
          </div>
        )}

        {scene.type === "comparison-split" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 28 }}>
            <div style={{ background: "rgba(217,56,41,0.12)", border: "2.5px solid #D93829", borderRadius: dna.layout.card.radius, padding: 36, transform: `translateX(${interpolate(tIn, [0, 1], [-80, 0])}px)`, opacity: tIn }}>
              <div style={{ fontSize: 22, fontWeight: 900, color: "#D93829", marginBottom: 10 }}>{scene.top_label}</div>
              <div style={{ fontSize: 42, fontWeight: 800, color: fg, lineHeight: 1.25 }}>{scene.top_text}</div>
            </div>
            <div style={{ background: "rgba(182,242,58,0.16)", border: `2.5px solid ${accent}`, borderRadius: dna.layout.card.radius, padding: 36, transform: `translateX(${interpolate(tIn, [0, 1], [80, 0])}px)`, opacity: tIn }}>
              <div style={{ fontSize: 22, fontWeight: 900, color: mode === "light" ? "#1B4332" : accent, marginBottom: 10 }}>{scene.bottom_label}</div>
              <div style={{ fontSize: 42, fontWeight: 900, color: fg, lineHeight: 1.25 }}>{scene.bottom_text}</div>
            </div>
          </div>
        )}

        {scene.type === "telegram-card" && (
          <div style={{ background: "#131F33", border: `2.5px solid ${accent}`, borderRadius: dna.layout.card.radius, padding: 42, boxShadow: "0 28px 70px rgba(0,0,0,0.45)", transform: `translateY(${interpolate(tIn, [0, 1], [70, 0])}px)`, opacity: tIn }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24 }}>
              <span style={{ background: accent, color: "#0D1420", fontWeight: 900, fontSize: 22, padding: "8px 18px", borderRadius: 10 }}>{scene.kicker || "SCREENED ROLE"}</span>
              <RegionBadge code={regionCode} />
            </div>
            <div style={{ fontSize: isSi ? 46 : 52, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.2, marginBottom: 14 }}>{scene.job_title}</div>
            <div style={{ fontSize: 28, fontWeight: 700, color: "#94A3B8", marginBottom: 26 }}>{scene.company}</div>
            {scene.pay && (
              <div style={{ display: "inline-block", background: accent, color: "#0D1420", fontWeight: 900, fontSize: 32, padding: "12px 26px", borderRadius: 16, marginBottom: 20 }}>
                {scene.pay}
              </div>
            )}
            {scene.subtext && <div style={{ fontSize: 28, fontWeight: 600, color: "#CBD5E1", lineHeight: 1.4 }}>{scene.subtext}</div>}
          </div>
        )}

        {scene.type === "checklist" && (
          <div style={{ opacity: tIn }}>
            <div style={{ fontSize: 24, fontWeight: 900, color: accent2, marginBottom: 12 }}>{scene.kicker}</div>
            <div style={{ fontSize: isSi ? 52 : 60, fontWeight: 900, color: fg, marginBottom: 32, lineHeight: 1.2 }}>{scene.headline}</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
              {(scene.items || []).map((it, i) => {
                const sp = spring({ frame: Math.max(0, frame - i * 10), fps, config: { damping: 14, stiffness: 180 } });
                return (
                  <div key={i} style={{ display: "flex", gap: 18, alignItems: "center", background: mode === "light" ? "#FFFFFF" : "#152236", border: `2px solid ${accent2}44`, borderRadius: 20, padding: "22px 26px", transform: `translateX(${interpolate(sp, [0, 1], [-40, 0])}px)`, opacity: sp }}>
                    <div style={{ minWidth: 44, height: 44, borderRadius: 12, background: accent, color: "#0D1420", fontWeight: 900, fontSize: 24, display: "flex", alignItems: "center", justifyContent: "center" }}>{i + 1}</div>
                    <div style={{ fontSize: isSi ? 30 : 34, fontWeight: 700, color: fg, lineHeight: 1.35 }}>{it}</div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {scene.type === "outro-brand" && (
          <div style={{ textAlign: "center", transform: `scale(${interpolate(tIn, [0, 1], [0.85, 1])})`, opacity: tIn }}>
            <div style={{ width: 108, height: 108, borderRadius: 28, background: accent, color: "#0D1420", fontWeight: 900, fontSize: 64, display: "flex", alignItems: "center", justifyContent: "center", margin: "0 auto 30px" }}>G</div>
            <div style={{ fontSize: isSi ? 50 : 58, fontWeight: 900, color: fg, lineHeight: 1.2, marginBottom: 20 }}>{scene.headline}</div>
            <div style={{ fontSize: 30, fontWeight: 600, color: fg, opacity: 0.8, marginBottom: 36 }}>{scene.subtext}</div>
            <div style={{ display: "inline-block", background: accent, color: "#0D1420", fontWeight: 900, fontSize: 40, padding: "18px 46px", borderRadius: 999 }}>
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
    const dur = isLast ? Math.max(30, durationInFrames - start) : Math.max(30, Math.round(sc.duration_s * fps));
    cursor += dur;
    return { sc, start, dur };
  });

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 100], { extrapolateRight: "clamp" });
  const showFooter = frame >= Math.max(0, durationInFrames - Math.round(fps * 4));

  return (
    <AbsoluteFill>
      {timeline.map(({ sc, start, dur }) => (
        <Sequence key={sc.id} from={start} durationInFrames={dur}>
          <SceneView scene={sc} dna={props.dna} lang={props.lang} regionCode={props.regionCode} />
        </Sequence>
      ))}

      {/* Minimal Top Brand Header + Progress Bar */}
      <AbsoluteFill style={{ pointerEvents: "none", zIndex: 40 }}>
        <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 6, background: "rgba(0,0,0,0.2)" }}>
          <div style={{ height: "100%", width: `${progress}%`, background: props.dna.palette.accent[0] }} />
        </div>
        <div style={{ position: "absolute", top: 58, left: 48, right: 48, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: "rgba(13,20,32,0.88)", borderRadius: 999, padding: "8px 18px 8px 10px" }}>
            <div style={{ width: 34, height: 34, borderRadius: 9, background: "#B6F23A", color: "#0D1420", fontWeight: 900, fontSize: 22, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Inter, sans-serif" }}>G</div>
            <span style={{ fontFamily: "Inter, sans-serif", fontWeight: 800, fontSize: 19, color: "#FFFFFF", letterSpacing: 1.4 }}>GIGNILO</span>
          </div>
          <RegionBadge code={props.regionCode} />
        </div>
        {showFooter && (
          <div style={{ position: "absolute", bottom: 44, left: 48, right: 48, textAlign: "center", fontSize: 20, fontWeight: 700, color: "#CBD5E1" }}>
            {props.footer}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
