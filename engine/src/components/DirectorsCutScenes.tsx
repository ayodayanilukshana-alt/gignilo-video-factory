import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { computeHeadlineSize, HighlightText, resolveFontFamily, UNIVERSAL_UI_FONT } from "../fonts/fontRegistry";
import type { FactoryScene, StyleDNA } from "../types";
import { EditorialArt2D } from "./EditorialArt2D";
import { KineticHeadline } from "./KineticType";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";
import { VectorIcon } from "./VectorIcons";

/**
 * Cohesive Style-DNA Backdrop + Giant Drifting Transparent Kinetic Watermark Typography!
 * Gives every frame that unmistakable high-end After Effects layered depth ("ලොකු අකුරු transparency ගැම්ම").
 */
const LayeredBackdrop: React.FC<{ dna: StyleDNA; isDark: boolean; bgWord?: string }> = ({ dna, isDark, bgWord }) => {
  const frame = useCurrentFrame();
  const bg = isDark ? dna.palette.bg[1] : dna.palette.bg[0];
  const fg = isDark ? dna.palette.fg[1] : dna.palette.fg[0];
  const acc0 = ensureVividAccent(dna.palette.accent[0], "#D4FF00");
  const lineCol = isDark ? "rgba(255,255,255,0.06)" : "rgba(17,19,23,0.065)";
  const step = dna.surface?.grid?.step_px || 46;
  const isDot = dna.surface?.grid?.kind === "dot";
  const drift = (frame * 0.55) % step;
  const wmShift = interpolate(frame, [0, 120], [80, -140]);
  const wmText = (bgWord || "GIGNILO").toUpperCase();

  return (
    <AbsoluteFill style={{ backgroundColor: bg, overflow: "hidden" }}>
      {/* Style-DNA architectural grid / dot surface */}
      <AbsoluteFill
        style={{
          backgroundImage: isDot
            ? `radial-gradient(${lineCol} 2.4px, transparent 2.4px)`
            : `linear-gradient(to right, ${lineCol} 1.5px, transparent 1.5px), linear-gradient(to bottom, ${lineCol} 1.5px, transparent 1.5px)`,
          backgroundSize: `${step}px ${step}px`,
          backgroundPosition: `${drift}px ${drift * 0.5}px`,
        }}
      />

      {/* Signature Giant Semi-Transparent Hollow + Solid Watermark Typography Layers! */}
      <div
        style={{
          position: "absolute",
          top: 130,
          left: -120,
          fontFamily: UNIVERSAL_UI_FONT,
          fontSize: 250,
          fontWeight: 900,
          color: "transparent",
          WebkitTextStroke: isDark ? `3px rgba(255,255,255,0.08)` : `3px rgba(17,19,23,0.08)`,
          whiteSpace: "nowrap",
          transform: `translateX(${wmShift}px)`,
          letterSpacing: -6,
          pointerEvents: "none",
        }}
      >
        {wmText} • {wmText}
      </div>
      <div
        style={{
          position: "absolute",
          bottom: 240,
          right: -120,
          fontFamily: UNIVERSAL_UI_FONT,
          fontSize: 220,
          fontWeight: 900,
          color: fg,
          opacity: isDark ? 0.045 : 0.04,
          whiteSpace: "nowrap",
          transform: `translateX(${-wmShift * 0.8}px)`,
          letterSpacing: -4,
          pointerEvents: "none",
        }}
      >
        {wmText} • {wmText}
      </div>

      {/* Style-specific Signature Decorative Accents (Makes all 6 Styles look unmistakably distinct!) */}
      {dna.archetype === "cursor_grid" && (
        <>
          <div style={{ position: "absolute", top: -110, left: -90, width: 290, height: 290, borderRadius: "42% 58% 60% 40%", background: "radial-gradient(circle at 35% 35%, #3F3F46, #111113 72%)", opacity: isDark ? 0.35 : 0.88 }} />
          <div style={{ position: "absolute", bottom: -110, right: -80, width: 310, height: 310, borderRadius: "55% 45% 40% 60%", background: "radial-gradient(circle at 30% 30%, #3F3F46, #111113 72%)", opacity: isDark ? 0.35 : 0.88 }} />
        </>
      )}
      {dna.archetype === "bold_color_mosaic" && (
        <>
          <svg viewBox="0 0 300 300" style={{ position: "absolute", top: -20, right: -20, width: 280, height: 280, opacity: 0.9 }}>
            <polygon points="300,0 130,30 230,90 150,150 260,170 220,280 300,220" fill={isDark ? acc0 : "#7E22CE"} />
          </svg>
        </>
      )}
      <div style={{ position: "absolute", top: -200, right: -160, width: 620, height: 620, borderRadius: "50%", background: `radial-gradient(circle, ${acc0}20 0%, transparent 70%)`, filter: "blur(36px)" }} />
      {/* Subtle After Effects Editorial Viewfinder Brackets */}
      <div style={{ position: "absolute", top: 58, left: 42, width: 28, height: 28, borderTop: `3px solid ${isDark ? "rgba(255,255,255,0.25)" : "rgba(17,19,23,0.22)"}`, borderLeft: `3px solid ${isDark ? "rgba(255,255,255,0.25)" : "rgba(17,19,23,0.22)"}` }} />
      <div style={{ position: "absolute", top: 58, right: 42, width: 28, height: 28, borderTop: `3px solid ${isDark ? "rgba(255,255,255,0.25)" : "rgba(17,19,23,0.22)"}`, borderRight: `3px solid ${isDark ? "rgba(255,255,255,0.25)" : "rgba(17,19,23,0.22)"}` }} />
    </AbsoluteFill>
  );
};

const FramedMedia: React.FC<{
  file?: string;
  type?: "video" | "image";
  badge?: string;
  accent: string;
  height: number;
}> = ({ file, type, badge, accent, height }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const zoom = interpolate(frame, [0, Math.max(1, durationInFrames)], [1.03, 1.13]);

  return (
    <div style={{ width: "100%", height, borderRadius: 28, overflow: "hidden", position: "relative", background: "#0B1220", border: "3px solid rgba(255,255,255,0.16)", boxShadow: "0 30px 72px rgba(0,0,0,0.32)" }}>
      {file && type === "video" ? (
        <OffthreadVideo src={staticFile(`cache/${file}`)} startFrom={15} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
      ) : file && type === "image" ? (
        <Img src={staticFile(`cache/${file}`)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
      ) : (
        <div style={{ width: "100%", height: "100%", background: "linear-gradient(135deg, #0D1526, #182640)", display: "flex", justifyContent: "center", alignItems: "center", position: "relative" }}>
          <svg viewBox="0 0 400 400" style={{ width: "75%", height: "75%", opacity: 0.9 }}>
            <circle cx="200" cy="200" r="150" fill="none" stroke={accent} strokeOpacity="0.25" strokeWidth="4" strokeDasharray="18 12" />
            <circle cx="200" cy="200" r="105" fill={accent} fillOpacity="0.12" stroke={accent} strokeWidth="6" />
            <path d="M 140 220 L 185 165 L 220 200 L 268 140" fill="none" stroke={accent} strokeWidth="10" strokeLinecap="round" strokeLinejoin="round" />
            <circle cx="268" cy="140" r="10" fill="#FFFFFF" />
          </svg>
        </div>
      )}
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(0,0,0,0.06) 0%, rgba(0,0,0,0.30) 100%)", pointerEvents: "none" }} />
      {badge && (
        <div style={{ position: "absolute", top: 20, left: 20, background: "rgba(11,15,23,0.92)", border: `2px solid ${accent}`, color: "#FFFFFF", padding: "9px 20px", borderRadius: 12, fontFamily: UNIVERSAL_UI_FONT, fontSize: 29, fontWeight: 900 }}>
          ● {badge}
        </div>
      )}
    </div>
  );
};

const AnimatedArrow: React.FC<{ color: string }> = ({ color }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [5, 19], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <svg width="96" height="96" viewBox="0 0 100 100" style={{ overflow: "visible" }}>
      <path d="M 15 15 Q 75 20 68 82" fill="none" stroke={color} strokeWidth="8" strokeLinecap="round" strokeDasharray="140" strokeDashoffset={140 * (1 - p)} />
      <path d="M 52 68 L 68 85 L 84 66" fill="none" stroke={color} strokeWidth="8" strokeLinecap="round" strokeLinejoin="round" opacity={p > 0.7 ? 1 : 0} />
    </svg>
  );
};

export const DirectorsCutSceneView: React.FC<{
  scene: FactoryScene;
  dna: StyleDNA;
  lang: string;
  regionCode: "LK" | "IN" | "GLOBAL";
  idx: number;
  seed: number;
}> = ({ scene, dna, lang, idx, seed }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const isSi = lang === "si";
  const isDark = scene.mode === "dark";
  const fg = isDark ? dna.palette.fg[1] : dna.palette.fg[0];
  const accent = ensureVividAccent(dna.palette.accent[0], "#D4FF00");
  const accent2 = ensureVividAccent(dna.palette.accent[1], "#38BDF8");
  const danger = dna.palette.roles.danger || "#E11D48";
  const hlBg = ensureVividAccent(dna.palette.roles.highlight || accent, "#D4FF00");
  const accInk = inkOnColor(accent);
  const hlInk = inkOnColor(hlBg);
  const fontFam = resolveFontFamily(lang, scene.font_mood || "impact", seed + idx);
  const sp = spring({ frame, fps, config: { damping: 11, stiffness: 330, mass: 0.42 } });
  const liveZoom = idx % 2 === 0
    ? interpolate(frame, [0, Math.max(1, durationInFrames)], [1.0, 1.075], { extrapolateRight: "clamp" })
    : interpolate(frame, [0, Math.max(1, durationInFrames)], [1.075, 1.0], { extrapolateRight: "clamp" });
  const liveFloatY = Math.sin(frame * 0.14 + idx) * 6;

  const hSize = computeHeadlineSize(scene.headline, lang, scene.text_scale || "large", false);
  const hCompact = computeHeadlineSize(scene.headline, lang, scene.text_scale || "large", true);

  return (
    <AbsoluteFill style={{ fontFamily: fontFam, letterSpacing: isSi ? 0 : "-0.02em", overflow: "hidden" }}>
      <LayeredBackdrop dna={dna} isDark={isDark} bgWord={scene.bg_word} />

      <AbsoluteFill style={{ padding: "118px 52px 260px", justifyContent: "center", transform: `scale(${liveZoom}) translateY(${liveFloatY}px)` }}>
        {/* 000. DC-HOOK-BURST: Explosive 0.0s–1.8s Scroll-Stop Viral Hook Opener! */}
        {scene.type === "dc-hook-burst" && (
          <div style={{ width: "100%", textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center", gap: 28, position: "relative" }}>
            {/* Rotating Starburst Focus Rings (Instant Frame 0 Visual Magnet!) */}
            <svg viewBox="0 0 900 900" style={{ position: "absolute", width: 960, height: 960, top: "50%", left: "50%", marginLeft: -480, marginTop: -480, opacity: 0.28, transform: `rotate(${frame * 1.4}deg)`, pointerEvents: "none" }}>
              <circle cx="450" cy="450" r="260" fill="none" stroke={accent} strokeWidth="6" strokeDasharray="44 26" />
              <circle cx="450" cy="450" r="360" fill="none" stroke={danger} strokeWidth="4" strokeDasharray="80 40" />
              <circle cx="450" cy="450" r="430" fill="none" stroke={fg} strokeWidth="2.5" strokeDasharray="16 24" />
            </svg>
            {scene.kicker && (
              <div style={{ display: "inline-block", background: danger, color: "#FFFFFF", fontFamily: UNIVERSAL_UI_FONT, fontSize: 32, fontWeight: 900, padding: "12px 32px", borderRadius: 999, boxShadow: `0 12px 36px ${danger}66`, transform: `scale(${interpolate(sp, [0, 1], [1.45, 1])}) rotate(-2deg)` }}>
                ● {scene.kicker}
              </div>
            )}
            <div style={{ position: "relative", zIndex: 5 }}>
              <KineticHeadline text={scene.headline} highlight={scene.highlight} fontSize={Math.min(138, Math.round(hSize * 1.06))} color={fg} hlBg={hlBg} hlFg={hlInk} isSi={isSi} align="center" />
            </div>
            {scene.subtext && (
              <div style={{ background: isDark ? "rgba(255,255,255,0.12)" : "#111317", color: isDark ? accent : "#FFFFFF", padding: "14px 32px", borderRadius: 16, fontSize: 36, fontWeight: 900, transform: `translateY(${interpolate(sp, [0, 1], [44, 0])}px)` }}>
                {scene.subtext}
              </div>
            )}
          </div>
        )}

        {/* 00A. DC-FULL-BROLL-CUT: Full-Bleed Moving Cinema HD B-Roll + Editorial Lower-Third Kinetic Punch! */}
        {scene.type === "dc-full-broll-cut" && (
          <AbsoluteFill>
            {scene.media_file && scene.media_type === "video" ? (
              <OffthreadVideo
                src={staticFile(`cache/${scene.media_file}`)}
                startFrom={15}
                muted
                style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${interpolate(frame, [0, 90], [1.03, 1.14], { extrapolateRight: "clamp" })})` }}
              />
            ) : scene.media_file && scene.media_type === "image" ? (
              <Img
                src={staticFile(`cache/${scene.media_file}`)}
                style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${interpolate(frame, [0, 90], [1.03, 1.15], { extrapolateRight: "clamp" })})` }}
              />
            ) : (
              <LayeredBackdrop dna={dna} isDark={true} bgWord={scene.bg_word} />
            )}
            {/* Cinematic documentary vignette scrim */}
            <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(7,11,20,0.48) 0%, rgba(7,11,20,0.18) 38%, rgba(7,11,20,0.88) 100%)" }} />
            <AbsoluteFill style={{ padding: "140px 54px 290px", justifyContent: "flex-end" }}>
              {scene.kicker && (
                <div style={{ display: "inline-block", alignSelf: "flex-start", background: accent, color: "#0B0F17", fontFamily: UNIVERSAL_UI_FONT, fontSize: 31, fontWeight: 900, padding: "8px 22px", borderRadius: 10, marginBottom: 16 }}>
                  ● {scene.kicker}
                </div>
              )}
              <div style={{ textShadow: "0 10px 36px rgba(0,0,0,0.95)" }}>
                <KineticHeadline text={scene.headline} highlight={scene.highlight} fontSize={hCompact} color="#FFFFFF" hlBg={hlBg} hlFg="#0B0F17" isSi={isSi} />
              </div>
              {scene.subtext && (
                <div style={{ marginTop: 14, fontSize: 38, fontWeight: 800, color: "#E2E8F0", textShadow: "0 4px 20px rgba(0,0,0,0.95)", lineHeight: 1.35 }}>
                  {scene.subtext}
                </div>
              )}
            </AbsoluteFill>
          </AbsoluteFill>
        )}

        {/* 00B. DC-DOC-CUTOUT: Tilted Archival Documentary Photo Card (Official Wiki Photo!) + Torn Highlight + Laser Sweep! */}
        {scene.type === "dc-doc-cutout" && (
          <div style={{ width: "100%", background: "#FFFDF8", color: "#111317", border: "3.5px solid #111317", borderRadius: 26, padding: 28, boxShadow: "0 30px 72px rgba(0,0,0,0.28)", position: "relative", overflow: "hidden", transform: `rotate(-1.2deg) scale(${interpolate(sp, [0, 1], [0.88, 1])})` }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
              <span style={{ background: hlBg, color: "#111317", fontFamily: UNIVERSAL_UI_FONT, fontWeight: 900, fontSize: 23, padding: "8px 20px", clipPath: "polygon(2% 0%, 98% 4%, 100% 96%, 0% 92%)" }}>
                {scene.kicker || "VERIFIED ARCHIVE"}
              </span>
              <span style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 24, fontWeight: 900, color: "#64748B" }}>PRIMARY SOURCE</span>
            </div>
            <FramedMedia file={scene.media_file} type={scene.media_type} badge={scene.frame_badge} accent={accent} height={510} />
            <div style={{ marginTop: 24 }}>
              <KineticHeadline text={scene.headline} highlight={scene.highlight} fontSize={hCompact} color="#111317" hlBg={hlBg} hlFg="#111317" isSi={isSi} />
            </div>
            {scene.source_credit && (
              <div style={{ marginTop: 14, fontFamily: UNIVERSAL_UI_FONT, fontSize: 26, fontWeight: 800, color: danger }}>
                Source: {scene.source_credit}
              </div>
            )}
          </div>
        )}

        {/* 0A. DC-KINETIC-SLAM: Ultra-Fast Multi-Scale Kinetic Typography Punch (Small setup -> GIANT bouncing hero word!) */}
        {scene.type === "dc-kinetic-slam" && (
          <div style={{ width: "100%", textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center", gap: 26, position: "relative" }}>
            <svg viewBox="0 0 800 800" style={{ position: "absolute", width: 880, height: 880, top: "50%", left: "50%", marginLeft: -440, marginTop: -440, opacity: 0.22, transform: `rotate(${frame * 0.5}deg)`, pointerEvents: "none" }}>
              <circle cx="400" cy="400" r="240" fill="none" stroke={accent} strokeWidth="4" strokeDasharray="110 40" />
              <circle cx="400" cy="400" r="340" fill="none" stroke={fg} strokeWidth="3" strokeDasharray="160 60" />
            </svg>
            {scene.kicker && (
              <div style={{ display: "inline-block", background: isDark ? accent : "#111317", color: isDark ? "#111317" : "#FFFFFF", fontFamily: UNIVERSAL_UI_FONT, fontSize: 34, fontWeight: 900, padding: "10px 28px", borderRadius: 12, transform: `scale(${interpolate(sp, [0, 1], [0.6, 1])}) rotate(-1.5deg)` }}>
                {scene.kicker}
              </div>
            )}
            <KineticHeadline text={scene.headline} highlight={scene.highlight} fontSize={hSize} color={fg} hlBg={hlBg} hlFg="#111317" isSi={isSi} align="center" />
            {scene.subtext && (
              <div style={{ marginTop: 12, background: isDark ? "rgba(255,255,255,0.10)" : "#111317", color: isDark ? accent : "#FFFFFF", padding: "14px 30px", borderRadius: 16, fontSize: 42, fontWeight: 900, transform: `translateY(${interpolate(sp, [0, 1], [34, 0])}px)` }}>
                {scene.subtext}
              </div>
            )}
          </div>
        )}

        {/* 0B. DC-MEDIA-COLLAGE: Multi-Card Overlapping Real Video/Photo Collage + Kinetic Headline! */}
        {scene.type === "dc-media-collage" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 24 }}>
            <div>
              {scene.kicker && <div style={{ display: "inline-block", background: isDark ? accent : "#111317", color: isDark ? "#111317" : "#FFFFFF", fontFamily: UNIVERSAL_UI_FONT, fontSize: 30, fontWeight: 900, padding: "8px 20px", borderRadius: 10, marginBottom: 14 }}>{scene.kicker}</div>}
              <KineticHeadline text={scene.headline} highlight={scene.highlight} fontSize={hCompact} color={fg} hlBg={hlBg} hlFg="#111317" isSi={isSi} />
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1.15fr 0.85fr", gap: 18, width: "100%" }}>
              <div style={{ transform: `rotate(-1.5deg) scale(${interpolate(sp, [0, 1], [0.88, 1])})` }}>
                <FramedMedia file={scene.media_file} type={scene.media_type} badge={scene.frame_badge || "LIVE"} accent={accent} height={580} />
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 18, transform: `rotate(1.2deg) translateY(${interpolate(sp, [0, 1], [40, 0])}px)` }}>
                <FramedMedia file={scene.media_file_2 || scene.media_file} type={scene.media_type_2 || scene.media_type} accent={accent2} height={280} />
                <FramedMedia file={scene.media_file_3 || scene.media_file_2 || scene.media_file} type={scene.media_type_3 || scene.media_type_2 || scene.media_type} accent={danger} height={280} />
              </div>
            </div>
            {scene.subtext && <div style={{ fontSize: 38, fontWeight: 800, color: fg, lineHeight: 1.36, borderLeft: `7px solid ${accent}`, paddingLeft: 18 }}>{scene.subtext}</div>}
          </div>
        )}

        {/* 1. DC-GIANT-TYPE: Massive Screen-Filling Kinetic Typography Slam + Spotlight Halo! */}
        {scene.type === "dc-giant-type" && (
          <div style={{ width: "100%", textAlign: "center", position: "relative" }}>
            <div style={{ position: "absolute", top: "50%", left: "50%", width: 680, height: 680, marginLeft: -340, marginTop: -340, borderRadius: "50%", background: `${accent}24`, border: `3px solid ${accent}66`, transform: `scale(${interpolate(sp, [0, 1], [0.55, 1.04])})` }} />
            <div style={{ position: "relative", zIndex: 5, transform: `scale(${interpolate(sp, [0, 1], [0.8, 1])})` }}>
              {scene.kicker && (
                <div style={{ display: "inline-block", background: isDark ? accent : "#111317", color: isDark ? "#111317" : "#FFFFFF", fontFamily: UNIVERSAL_UI_FONT, fontSize: 33, fontWeight: 900, padding: "10px 26px", borderRadius: 12, marginBottom: 28 }}>
                  {scene.kicker}
                </div>
              )}
              <KineticHeadline text={scene.headline} highlight={scene.highlight} fontSize={hSize} color={fg} hlBg={hlBg} hlFg="#111317" isSi={isSi} align="center" />
              {scene.subtext && (
                <div style={{ marginTop: 28, display: "inline-block", background: isDark ? "rgba(255,255,255,0.08)" : "rgba(17,19,23,0.08)", padding: "16px 30px", borderRadius: 18, fontSize: 40, fontWeight: 800, color: fg, lineHeight: 1.38 }}>
                  {scene.subtext}
                </div>
              )}
            </div>
          </div>
        )}

        {/* 2. DC-CINEMA-WINDOW: Giant Punchy Headline + Framed Live HD Video + Animated 2D Arrow! */}
        {scene.type === "dc-cinema-window" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 26, width: "100%" }}>
            <div style={{ transform: `translateY(${interpolate(sp, [0, 1], [32, 0])}px)`, opacity: sp }}>
              {scene.kicker && (
                <div style={{ display: "inline-block", background: isDark ? accent : "#111317", color: isDark ? "#111317" : "#FFFFFF", fontFamily: UNIVERSAL_UI_FONT, fontSize: 31, fontWeight: 900, padding: "9px 22px", borderRadius: 10, marginBottom: 16 }}>
                  {scene.kicker}
                </div>
              )}
              <KineticHeadline text={scene.headline} highlight={scene.highlight} fontSize={hCompact} color={fg} hlBg={hlBg} hlFg="#111317" isSi={isSi} />
            </div>

            <div style={{ position: "relative", transform: `scale(${interpolate(sp, [0, 1], [0.9, 1])})` }}>
              <FramedMedia file={scene.media_file} type={scene.media_type} badge={scene.frame_badge} accent={accent} height={630} />
              <div style={{ position: "absolute", top: -44, right: 16 }}>
                <AnimatedArrow color={isDark ? accent : danger} />
              </div>
            </div>

            {scene.subtext && (
              <div style={{ fontSize: 40, fontWeight: 800, color: fg, lineHeight: 1.36, borderLeft: `7px solid ${isDark ? accent : danger}`, paddingLeft: 20 }}>
                {scene.subtext}
              </div>
            )}
          </div>
        )}

        {/* 3. DC-SPLIT-CLASH: Bold Top vs Bottom Contrast Cards with Framed Video! */}
        {scene.type === "dc-split-clash" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 22, width: "100%" }}>
            {scene.headline && <div style={{ fontSize: hCompact, fontWeight: 900, color: fg, textAlign: "center", lineHeight: isSi ? 1.28 : 1.08 }}>{scene.headline}</div>}

            <div style={{ position: "relative", transform: `translateX(${interpolate(sp, [0, 1], [-50, 0])}px)`, opacity: sp }}>
              <FramedMedia file={scene.media_file} type={scene.media_type} badge={scene.top_label || "OLD WAY"} accent={danger} height={410} />
              <div style={{ position: "absolute", bottom: 18, left: 18, right: 18, background: "rgba(11,15,23,0.92)", color: "#FFFFFF", padding: "18px 24px", borderRadius: 16, fontSize: 35, fontWeight: 900, borderLeft: `8px solid ${danger}`, lineHeight: 1.32 }}>
                {scene.top_text || scene.headline || "Old limits & slow delays"}
              </div>
            </div>

            <div style={{ position: "relative", transform: `translateX(${interpolate(sp, [0, 1], [50, 0])}px)`, opacity: sp }}>
              <FramedMedia file={scene.media_file_2 || scene.media_file} type={scene.media_type_2 || scene.media_type} badge={scene.bottom_label || "REALITY"} accent={accent} height={410} />
              <div style={{ position: "absolute", bottom: 18, left: 18, right: 18, background: "rgba(11,15,23,0.92)", color: "#FFFFFF", padding: "18px 24px", borderRadius: 16, fontSize: 35, fontWeight: 900, borderLeft: `8px solid ${accent}`, lineHeight: 1.32 }}>
                {scene.bottom_text || scene.subtext || "Fast global remote access"}
              </div>
            </div>
          </div>
        )}

        {/* 4. DC-RED-CIRCLE: Bold Editorial Cutout + Live Hand-Drawn Red Marker Oval! */}
        {scene.type === "dc-red-circle" && (
          <div style={{ width: "100%", textAlign: "center", transform: `scale(${interpolate(sp, [0, 1], [0.86, 1])})` }}>
            {scene.kicker && (
              <div style={{ display: "inline-block", background: hlBg, color: "#111317", fontFamily: UNIVERSAL_UI_FONT, fontSize: 32, fontWeight: 900, padding: "9px 24px", marginBottom: 24, clipPath: "polygon(2% 0%, 98% 4%, 100% 96%, 0% 92%)" }}>
                {scene.kicker}
              </div>
            )}
            <div style={{ fontSize: hCompact, fontWeight: 900, color: fg, lineHeight: isSi ? 1.30 : 1.08, marginBottom: 34 }}>
              {scene.headline}
            </div>
            <div style={{ position: "relative", display: "inline-block", padding: "30px 64px" }}>
              <div style={{ fontSize: isSi ? 64 : 76, fontWeight: 900, color: isDark ? accent : "#111317", position: "relative", zIndex: 2 }}>
                {scene.highlight || scene.subtext}
              </div>
              <svg viewBox="0 0 600 190" style={{ position: "absolute", inset: -16, width: "calc(100% + 32px)", height: "calc(100% + 32px)", zIndex: 3, pointerEvents: "none" }}>
                <ellipse cx="300" cy="95" rx="275" ry="74" fill="none" stroke={danger} strokeWidth="12" strokeLinecap="round" strokeDasharray="1300" strokeDashoffset={1300 * (1 - interpolate(frame, [5, 23], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }))} transform="rotate(-2 300 95)" />
              </svg>
            </div>
            {scene.subtext && scene.highlight && (
              <div style={{ marginTop: 28, fontSize: 40, fontWeight: 800, color: fg, opacity: 0.85, lineHeight: 1.38 }}>{scene.subtext}</div>
            )}
            {scene.source_credit && (
              <div style={{ marginTop: 18, fontFamily: UNIVERSAL_UI_FONT, fontSize: 22, fontWeight: 800, color: danger }}>Source: {scene.source_credit}</div>
            )}
          </div>
        )}

        {/* 5. DC-CAUTION-SLAM: Dark 3D Warning Card + Sliding Blurred Yellow/Black Caution Tape! */}
        {scene.type === "dc-caution-slam" && (
          <div style={{ width: "100%", display: "flex", justifyContent: "center", alignItems: "center", position: "relative" }}>
            <div style={{ width: "100%", background: "linear-gradient(155deg, #B91C1C, #DC2626 50%, #7F1D1D)", borderRadius: 36, padding: "58px 44px", boxShadow: "0 45px 100px rgba(220,38,38,0.45)", transform: `perspective(1200px) rotateY(${interpolate(sp, [0, 1], [-18, -4])}deg) scale(${interpolate(sp, [0, 1], [0.82, 1])})`, textAlign: "center", zIndex: 5 }}>
              {scene.kicker && <div style={{ display: "inline-block", background: "#111317", color: "#FACC15", fontFamily: UNIVERSAL_UI_FONT, fontSize: 32, fontWeight: 900, padding: "9px 26px", borderRadius: 999, marginBottom: 24 }}>{scene.kicker}</div>}
              <div style={{ fontSize: hSize, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.28 : 1.04, marginBottom: 20, textShadow: "0 8px 24px rgba(0,0,0,0.4)" }}>
                {scene.headline}
              </div>
              {scene.subtext && <div style={{ fontSize: 40, fontWeight: 800, color: "#FEF08A", lineHeight: 1.38 }}>{scene.subtext}</div>}
            </div>
            <div style={{ position: "absolute", left: -560, top: -90, width: 1400, height: 68, background: "repeating-linear-gradient(-45deg, #FACC15 0px, #FACC15 38px, #111317 38px, #111317 76px)", backgroundPosition: `${(frame * 5) % 108}px 0`, transform: "rotate(-16deg)", filter: "blur(2.5px)", opacity: 0.9, zIndex: 10 }} />
            <div style={{ position: "absolute", right: -560, bottom: -90, width: 1400, height: 68, background: "repeating-linear-gradient(-45deg, #FACC15 0px, #FACC15 38px, #111317 38px, #111317 76px)", backgroundPosition: `${-(frame * 5) % 108}px 0`, transform: "rotate(-14deg)", filter: "blur(2.5px)", opacity: 0.9, zIndex: 10 }} />
          </div>
        )}

        {/* 6. DC-STAT-SLAM: Framed Video Top + Giant 110px Stat & Safe 0-100% Bars Bottom! */}
        {scene.type === "dc-stat-slam" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 26, width: "100%" }}>
            {scene.media_file && <FramedMedia file={scene.media_file} type={scene.media_type} badge={scene.kicker || "DATA"} accent={accent} height={470} />}
            <div style={{ background: isDark ? "#131A28" : "#FFFFFF", border: `3px solid ${isDark ? "rgba(255,255,255,0.16)" : "#111317"}`, borderRadius: 30, padding: "36px 36px", boxShadow: "0 26px 65px rgba(0,0,0,0.18)" }}>
              {scene.stat_value && (
                <div style={{ display: "flex", alignItems: "baseline", flexWrap: "wrap", gap: 18, marginBottom: 16 }}>
                  <span style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 106, fontWeight: 900, color: isDark ? accent : danger, lineHeight: 0.96 }}>{scene.stat_value}</span>
                  <span style={{ fontSize: 40, fontWeight: 900, color: fg, lineHeight: 1.25 }}>{scene.stat_label}</span>
                </div>
              )}
              {scene.bars && scene.bars.length > 0 && (
                <div style={{ display: "flex", flexDirection: "column", gap: 20, marginTop: 14 }}>
                  {scene.bars.map((b, i) => {
                    const bsp = spring({ frame: Math.max(0, frame - i * 6), fps, config: { damping: 14, stiffness: 190 } });
                    const clamped = Math.max(6, Math.min(100, Number(b.value) || 50));
                    return (
                      <div key={i}>
                        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 31, fontWeight: 900, color: fg, marginBottom: 8 }}>
                          <span>{b.label}</span>
                          <span style={{ fontFamily: UNIVERSAL_UI_FONT, color: b.highlight ? (isDark ? accent : danger) : "#64748B" }}>{b.display || `${clamped}%`}</span>
                        </div>
                        <div style={{ width: "100%", height: 38, borderRadius: 12, background: isDark ? "rgba(255,255,255,0.12)" : "#E2E8F0", overflow: "hidden" }}>
                          <div style={{ width: `${clamped * bsp}%`, height: "100%", borderRadius: 12, background: b.highlight ? (isDark ? accent : danger) : "#64748B" }} />
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        )}

        {/* 7. DC-TIMELINE-GLOW: Big Legible 3-Step Glowing Timeline! */}
        {scene.type === "dc-timeline-glow" && (
          <div style={{ width: "100%", background: isDark ? "#131A28" : "#FFFFFF", borderRadius: 36, padding: "46px 40px", boxShadow: "0 30px 75px rgba(0,0,0,0.18)", border: `2.5px solid ${isDark ? "rgba(255,255,255,0.14)" : "#111317"}` }}>
            {scene.kicker && <div style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 31, fontWeight: 900, color: accent2, marginBottom: 10 }}>{scene.kicker}</div>}
            {scene.headline && <div style={{ fontSize: hCompact, fontWeight: 900, color: fg, marginBottom: 34, lineHeight: 1.28 }}>{scene.headline}</div>}
            <div style={{ position: "relative", display: "flex", flexDirection: "column", gap: 34 }}>
              <div style={{ position: "absolute", left: 36, top: 36, bottom: 36, width: 7, background: isDark ? "rgba(255,255,255,0.14)" : "#E2E8F0", borderRadius: 4 }}>
                <div style={{ width: "100%", height: `${interpolate(frame, [4, 30], [0, 100], { extrapolateRight: "clamp" })}%`, background: accent2, borderRadius: 4 }} />
              </div>
              {(scene.steps || []).slice(0, 3).map((st, i) => {
                const lit = frame >= 5 + i * 9;
                return (
                  <div key={i} style={{ display: "flex", alignItems: "center", gap: 24, position: "relative", zIndex: 2 }}>
                    <div style={{ width: 76, height: 76, borderRadius: "50%", background: lit ? accent2 : isDark ? "#1E293B" : "#F1F5F9", color: lit ? "#FFFFFF" : "#94A3B8", fontFamily: UNIVERSAL_UI_FONT, fontSize: 34, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, boxShadow: lit ? `0 0 28px ${accent2}77` : "none" }}>
                      {i + 1}
                    </div>
                    <div style={{ opacity: lit ? 1 : 0.4 }}>
                      <div style={{ fontSize: 40, fontWeight: 900, color: fg, lineHeight: 1.26 }}>{st.title}</div>
                      {st.sub && <div style={{ fontSize: 40, fontWeight: 800, color: isDark ? "#CBD5E1" : "#475569", marginTop: 4 }}>{st.sub}</div>}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* 8. DC-2D-DIAGRAM: Bespoke Animated 2D Editorial Art + Giant Stat Strip */}
        {scene.type === "dc-2d-diagram" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 26, width: "100%" }}>
            <div style={{ textAlign: "center" }}>
              {scene.kicker && <div style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 31, fontWeight: 900, color: isDark ? accent : danger, marginBottom: 8 }}>{scene.kicker}</div>}
              <div style={{ fontSize: hCompact, fontWeight: 900, color: fg, lineHeight: isSi ? 1.28 : 1.08 }}>
                <HighlightText text={scene.headline} highlight={scene.highlight} hlBg={hlBg} hlFg="#111317" />
              </div>
            </div>
            <EditorialArt2D artId={scene.art_id || "dynamic_network_nodes"} accent={accent} danger={danger} isDark={isDark} data={scene.art_data} />
            {(scene.stat_value || scene.subtext) && (
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 20, background: "#111317", color: "#FFFFFF", borderRadius: 24, padding: "24px 30px" }}>
                {scene.stat_value && <div style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 66, fontWeight: 900, color: accent, flexShrink: 0 }}>{scene.stat_value}</div>}
                {scene.subtext && <div style={{ fontSize: 38, fontWeight: 800, color: "#F8FAFC", lineHeight: 1.35 }}>{scene.subtext}</div>}
              </div>
            )}
          </div>
        )}

        {/* 9. DC-DOMAIN-SCAN: Bold Forensic Scam Check */}
        {scene.type === "dc-domain-scan" && (
          <div style={{ width: "100%" }}>
            <div style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 32, fontWeight: 900, color: danger, marginBottom: 10 }}>{scene.kicker || "SCAM SHIELD"}</div>
            <div style={{ fontSize: hCompact, fontWeight: 900, color: fg, lineHeight: 1.28, marginBottom: 34 }}>{scene.headline}</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 26 }}>
              <div style={{ background: isDark ? "#241118" : "#FFFFFF", borderRadius: 28, padding: 34, borderLeft: `10px solid ${danger}`, boxShadow: "0 20px 50px rgba(0,0,0,0.14)" }}>
                <div style={{ position: "relative", display: "inline-block", fontFamily: UNIVERSAL_UI_FONT, fontSize: 34, fontWeight: 900, color: danger, marginBottom: 12 }}>
                  {scene.bad_url || "wa-task-bonus.xyz/deposit"}
                  <div style={{ position: "absolute", left: 0, top: "50%", height: 6, width: `${interpolate(frame, [6, 18], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}%`, background: danger }} />
                </div>
                <div style={{ fontSize: 38, fontWeight: 800, color: isDark ? "#FFE4E6" : "#1E293B", lineHeight: 1.38 }}>{scene.bad_note}</div>
              </div>
              <div style={{ background: "#111317", borderRadius: 28, padding: 34, borderLeft: `10px solid ${accent}`, boxShadow: "0 24px 60px rgba(0,0,0,0.24)" }}>
                <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 12 }}>
                  <VectorIcon kind="shield" size={34} color={accent} />
                  <span style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 34, fontWeight: 900, color: accent }}>{scene.good_url || "company.com/careers"}</span>
                </div>
                <div style={{ fontSize: 38, fontWeight: 800, color: "#F8FAFC", lineHeight: 1.38 }}>{scene.good_note}</div>
              </div>
            </div>
          </div>
        )}

        {/* 10. DC-PHONE-3D: Crisp 3D Smartphone Job Alert */}
        {scene.type === "dc-phone-3d" && (
          <div style={{ display: "flex", justifyContent: "center", alignItems: "center", width: "100%" }}>
            <div style={{ width: 730, height: 1050, borderRadius: 60, background: "#0B0F17", border: "12px solid #27272A", boxShadow: "0 45px 100px rgba(0,0,0,0.38)", overflow: "hidden", transform: `perspective(1300px) rotateY(${interpolate(sp, [0, 1], [16, -4])}deg) rotateX(4deg)` }}>
              <div style={{ width: 156, height: 32, borderRadius: 999, background: "#000000", margin: "20px auto 0" }} />
              <div style={{ textAlign: "center", marginTop: 48 }}>
                <div style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 30, fontWeight: 900, color: accent, letterSpacing: 2 }}>GIGNILO LIVE FEED</div>
                <div style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 112, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.0 }}>08:00</div>
              </div>
              <div style={{ margin: "44px 26px 0", background: "#FFFFFF", color: "#111317", borderRadius: 28, padding: 30, boxShadow: "0 20px 50px rgba(0,0,0,0.4)" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <div style={{ width: 42, height: 42, borderRadius: 12, background: "#111317", color: accent, fontFamily: UNIVERSAL_UI_FONT, fontWeight: 900, fontSize: 24, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
                    <span style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 31, fontWeight: 900 }}>{scene.notif_app || "GIGNILO Sri Lanka"}</span>
                  </div>
                  <span style={{ background: accent, color: "#111317", fontFamily: UNIVERSAL_UI_FONT, fontSize: 24, fontWeight: 900, padding: "6px 14px", borderRadius: 999 }}>{scene.notif_badge || "SCREENED"}</span>
                </div>
                <div style={{ fontSize: 38, fontWeight: 900, lineHeight: 1.28, marginBottom: 12 }}>{scene.notif_title || scene.headline || "Live Remote Opening"}</div>
                <div style={{ fontSize: 40, fontWeight: 800, color: "#334155", lineHeight: 1.38 }}>{scene.notif_body || scene.subtext || "Scam-screened direct employer link • $0 to apply."}</div>
              </div>
              {scene.bubble_text && (
                <div style={{ margin: "24px 26px 0 auto", maxWidth: "85%", background: "#2563EB", color: "#FFFFFF", borderRadius: "24px 24px 6px 24px", padding: "20px 28px", fontSize: 29, fontWeight: 900 }}>
                  {scene.bubble_text}
                </div>
              )}
            </div>
          </div>
        )}

        {/* 11. DC-CHANNELS-HUB: Large, Ultra-Clear GIGNILO Channels + Bot Hub */}
        {scene.type === "dc-channels-hub" && (
          <div style={{ width: "100%" }}>
            <div style={{ display: "inline-flex", alignItems: "center", gap: 14, marginBottom: 16 }}>
              <div style={{ width: 52, height: 52, borderRadius: 14, background: isDark ? accent : "#111317", color: isDark ? "#111317" : accent, fontFamily: UNIVERSAL_UI_FONT, fontWeight: 900, fontSize: 32, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
              <span style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 32, fontWeight: 900, color: isDark ? accent : accent2 }}>{scene.kicker || "GIGNILO TELEGRAM NETWORK"}</span>
            </div>
            <div style={{ fontSize: hCompact, fontWeight: 900, color: fg, lineHeight: 1.28, marginBottom: 30 }}>{scene.headline}</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
              {(scene.channels || []).map((ch, i) => {
                const csp = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 13, stiffness: 230 } });
                const isBot = ch.icon === "bot";
                return (
                  <div key={i} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 16, background: isBot ? accent : isDark ? "#151F32" : "#FFFFFF", color: isBot ? accInk : fg, border: isBot ? "none" : `2.5px solid ${isDark ? "rgba(255,255,255,0.16)" : "#111317"}`, borderRadius: 26, padding: "24px 26px", boxShadow: "0 18px 42px rgba(0,0,0,0.15)", transform: `translateY(${interpolate(csp, [0, 1], [34, 0])}px)`, opacity: csp }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
                      <div style={{ width: 58, height: 58, borderRadius: 16, background: isBot ? "#111317" : isDark ? "rgba(255,255,255,0.08)" : "#F1F5F9", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                        <VectorIcon kind={ch.icon} size={32} color={isBot ? accent : ch.icon === "whatsapp" ? "#22C55E" : accent2} />
                      </div>
                      <div>
                        <div style={{ fontSize: 34, fontWeight: 900, lineHeight: 1.22 }}>{ch.name || "GIGNILO Channel"}</div>
                        <div style={{ fontSize: 31, fontWeight: 700, opacity: 0.88, marginTop: 4, lineHeight: 1.32 }}>{ch.desc || "Free daily scam-screened alerts"}</div>
                      </div>
                    </div>
                    <span style={{ background: isBot ? "#111317" : isDark ? "rgba(255,255,255,0.14)" : "#111317", color: isBot ? accent : "#FFFFFF", fontFamily: UNIVERSAL_UI_FONT, fontSize: 24, fontWeight: 900, padding: "8px 16px", borderRadius: 999, flexShrink: 0 }}>{ch.tag}</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* 12. DC-SEARCH-CTA: Bold Closing Search Pill CTA */}
        {scene.type === "dc-search-cta" && (
          <div style={{ width: "100%", textAlign: "center", transform: `scale(${interpolate(sp, [0, 1], [0.88, 1])})` }}>
            {scene.kicker && <div style={{ display: "inline-block", background: danger, color: "#FFFFFF", fontFamily: UNIVERSAL_UI_FONT, fontSize: 31, fontWeight: 900, padding: "10px 26px", borderRadius: 999, marginBottom: 24 }}>{scene.kicker}</div>}
            <div style={{ marginBottom: 34 }}><KineticHeadline text={scene.headline || (isSi ? "Bio Link එකෙන් දැන්ම Join වෙන්න" : "Join Free Via Bio Link")} highlight={scene.highlight} fontSize={hSize} color={fg} hlBg={hlBg} hlFg={hlInk} isSi={isSi} align="center" /></div>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", background: "#FFFFFF", border: "4px solid #111317", borderRadius: 999, padding: "20px 24px 20px 38px", boxShadow: "0 26px 65px rgba(0,0,0,0.32)", maxWidth: 880, margin: "0 auto 26px" }}>
              <span style={{ fontFamily: UNIVERSAL_UI_FONT, fontSize: 38, fontWeight: 900, color: "#111317" }}>
                {(scene.search_query || "@GigniloBot • Bio Link").slice(0, Math.floor(interpolate(frame, [3, Math.round(fps * 1.0)], [0, (scene.search_query || "@GigniloBot • Bio Link").length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })))}
              </span>
              <div style={{ width: 66, height: 66, borderRadius: "50%", background: accent, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                <VectorIcon kind="search" size={32} color="#111317" />
              </div>
            </div>
            {scene.cta_sub && <div style={{ display: "inline-block", background: isDark ? "rgba(255,255,255,0.08)" : "#111317", color: isDark ? accent : "#FFFFFF", padding: "12px 26px", borderRadius: 14, fontSize: 30, fontWeight: 900, lineHeight: 1.35 }}>{scene.cta_sub}</div>}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
