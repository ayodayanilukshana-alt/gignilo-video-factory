import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { HighlightText, LATIN_UI_FONT, resolveFontFamily } from "../fonts/fontRegistry";
import type { FactoryScene, StyleDNA } from "../types";
import { EditorialArt2D } from "./EditorialArt2D";
import { VectorIcon } from "./VectorIcons";

/**
 * Cohesive Style-DNA Canvas Background (Strictly uses ONLY the video's active StyleDNA palette!)
 */
const CohesiveCanvas: React.FC<{ dna: StyleDNA; isDark: boolean }> = ({ dna, isDark }) => {
  const frame = useCurrentFrame();
  const bg = isDark ? dna.palette.bg[1] : dna.palette.bg[0];
  const lineCol = isDark ? "rgba(255,255,255,0.06)" : "rgba(17,19,23,0.065)";
  const step = dna.surface?.grid?.step_px || 48;
  const isDot = dna.surface?.grid?.kind === "dot";
  const drift = (frame * 0.4) % step;

  return (
    <AbsoluteFill style={{ backgroundColor: bg, overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          backgroundImage: isDot
            ? `radial-gradient(${lineCol} 2px, transparent 2px)`
            : `linear-gradient(to right, ${lineCol} 1.5px, transparent 1.5px), linear-gradient(to bottom, ${lineCol} 1.5px, transparent 1.5px)`,
          backgroundSize: `${step}px ${step}px`,
          backgroundPosition: `${drift}px ${drift * 0.5}px`,
        }}
      />
      {/* Soft cohesive architectural gradient glow */}
      <div style={{ position: "absolute", top: -220, right: -180, width: 640, height: 640, borderRadius: "50%", background: `radial-gradient(circle, ${dna.palette.accent[0]}1C 0%, transparent 70%)`, filter: "blur(32px)" }} />
    </AbsoluteFill>
  );
};

/**
 * High-Craft Framed Documentary Media Window (Real Video or Photo strictly inside a styled container!)
 */
const FramedMediaWindow: React.FC<{
  file?: string;
  type?: "video" | "image";
  badge?: string;
  accent: string;
  height: number;
  tiltDeg?: number;
}> = ({ file, type, badge, accent, height, tiltDeg = 0 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const kenBurns = interpolate(frame, [0, Math.max(1, durationInFrames)], [1.02, 1.11]);

  return (
    <div
      style={{
        width: "100%",
        height,
        borderRadius: 28,
        overflow: "hidden",
        position: "relative",
        background: "#0B1220",
        border: "3px solid rgba(17,19,23,0.18)",
        boxShadow: "0 30px 70px rgba(0,0,0,0.28)",
        transform: `rotate(${tiltDeg}deg)`,
      }}
    >
      {file && type === "video" ? (
        <OffthreadVideo src={staticFile(`cache/${file}`)} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${kenBurns})` }} />
      ) : file && type === "image" ? (
        <Img src={staticFile(`cache/${file}`)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${kenBurns})` }} />
      ) : (
        <div style={{ width: "100%", height: "100%", background: `linear-gradient(135deg, #0F172A, #1E293B)` }} />
      )}
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(0,0,0,0.08) 0%, rgba(0,0,0,0.28) 100%)", pointerEvents: "none" }} />
      {badge && (
        <div style={{ position: "absolute", top: 20, left: 20, background: "rgba(11,15,23,0.88)", border: `2px solid ${accent}`, color: "#FFFFFF", padding: "8px 18px", borderRadius: 12, fontFamily: LATIN_UI_FONT, fontSize: 20, fontWeight: 900, letterSpacing: 1.4 }}>
          ● {badge}
        </div>
      )}
    </div>
  );
};

// Animated Hand-Drawn Curved 2D Arrow
const AnimatedArrow2D: React.FC<{ color: string }> = ({ color }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [6, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <svg width="96" height="96" viewBox="0 0 100 100" style={{ overflow: "visible" }}>
      <path d="M 15 15 Q 75 20 68 82" fill="none" stroke={color} strokeWidth="7" strokeLinecap="round" strokeDasharray="140" strokeDashoffset={140 * (1 - p)} />
      <path d="M 52 68 L 68 85 L 84 66" fill="none" stroke={color} strokeWidth="7" strokeLinecap="round" strokeLinejoin="round" opacity={p > 0.7 ? 1 : 0} />
    </svg>
  );
};

export const MixedMediaSceneView: React.FC<{
  scene: FactoryScene;
  dna: StyleDNA;
  lang: string;
  regionCode: "LK" | "IN" | "GLOBAL";
  idx: number;
  seed: number;
}> = ({ scene, dna, lang, idx, seed }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isSi = lang === "si";
  const isDark = scene.mode === "dark";
  const fg = isDark ? dna.palette.fg[1] : dna.palette.fg[0];
  const accent = dna.palette.accent[0] || "#D4FF00";
  const accent2 = dna.palette.accent[1] || "#2563EB";
  const danger = dna.palette.roles.danger || "#DC2626";
  const hlBg = dna.palette.roles.highlight || accent;
  const fontFam = resolveFontFamily(lang, scene.font_mood || "impact", seed + idx);
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 220, mass: 0.55 } });

  return (
    <AbsoluteFill style={{ fontFamily: fontFam, letterSpacing: isSi ? 0 : "-0.02em", overflow: "hidden" }}>
      <CohesiveCanvas dna={dna} isDark={isDark} />

      <AbsoluteFill style={{ padding: "128px 54px 235px", justifyContent: "center" }}>
        {/* 1. MM-HERO-FRAME: Oversized Headline + Framed Real Documentary Video/Photo + Animated 2D Arrow! */}
        {scene.type === "mm-hero-frame" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 28, width: "100%" }}>
            <div style={{ transform: `translateY(${interpolate(sp, [0, 1], [36, 0])}px)`, opacity: sp }}>
              {scene.kicker && (
                <div style={{ display: "inline-block", background: isDark ? accent : "#111317", color: isDark ? "#111317" : "#FFFFFF", fontFamily: LATIN_UI_FONT, fontSize: 22, fontWeight: 900, padding: "8px 20px", borderRadius: 10, marginBottom: 16, letterSpacing: 1.5 }}>
                  {scene.kicker}
                </div>
              )}
              <div style={{ fontSize: isSi ? 58 : 72, fontWeight: 900, color: fg, lineHeight: isSi ? 1.32 : 1.06 }}>
                <HighlightText text={scene.headline} highlight={scene.highlight} hlBg={hlBg} hlFg="#111317" />
              </div>
            </div>

            <div style={{ position: "relative", transform: `scale(${interpolate(sp, [0, 1], [0.9, 1])})` }}>
              <FramedMediaWindow file={scene.media_file} type={scene.media_type} badge={scene.frame_badge} accent={accent} height={670} />
              <div style={{ position: "absolute", top: -44, right: 20 }}>
                <AnimatedArrow2D color={isDark ? accent : danger} />
              </div>
            </div>

            {scene.subtext && (
              <div style={{ fontSize: 30, fontWeight: 700, color: fg, opacity: 0.82, lineHeight: 1.4, borderLeft: `6px solid ${isDark ? accent : danger}`, paddingLeft: 20 }}>
                {scene.subtext}
              </div>
            )}
          </div>
        )}

        {/* 2. MM-EDITORIAL-CUTOUT: Tilted Documentary Photo Cutout + Torn Highlight + Live Red Circle! */}
        {scene.type === "mm-editorial-cutout" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 28, width: "100%" }}>
            <div style={{ background: "#FFFDF8", color: "#111317", border: "3px solid #111317", borderRadius: 24, padding: 26, boxShadow: "0 28px 65px rgba(0,0,0,0.22)", transform: `rotate(-1.2deg) scale(${interpolate(sp, [0, 1], [0.88, 1])})` }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
                <span style={{ background: hlBg, color: "#111317", fontFamily: LATIN_UI_FONT, fontWeight: 900, fontSize: 21, padding: "7px 18px", clipPath: "polygon(2% 0%, 98% 4%, 100% 96%, 0% 92%)" }}>
                  {scene.kicker || "VERIFIED RECORD"}
                </span>
                <span style={{ fontFamily: LATIN_UI_FONT, fontSize: 18, fontWeight: 800, color: "#64748B" }}>ARCHIVE</span>
              </div>

              <FramedMediaWindow file={scene.media_file} type={scene.media_type} accent={accent} height={470} />

              <div style={{ marginTop: 24, fontSize: isSi ? 44 : 52, fontWeight: 900, color: "#111317", lineHeight: isSi ? 1.34 : 1.12 }}>
                <HighlightText text={scene.headline} highlight={scene.highlight} hlBg={hlBg} hlFg="#111317" />
              </div>
              {scene.source_credit && (
                <div style={{ marginTop: 14, fontFamily: LATIN_UI_FONT, fontSize: 19, fontWeight: 800, color: danger }}>
                  Source: {scene.source_credit}
                </div>
              )}
            </div>
          </div>
        )}

        {/* 3. MM-SPLIT-COMPARE: Two Framed Media Windows (Top Myth vs Bottom Reality) with Animated Connector! */}
        {scene.type === "mm-split-compare" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 22, width: "100%" }}>
            {scene.headline && <div style={{ fontSize: isSi ? 46 : 54, fontWeight: 900, color: fg, textAlign: "center", lineHeight: isSi ? 1.32 : 1.1 }}>{scene.headline}</div>}

            <div style={{ position: "relative", transform: `translateX(${interpolate(sp, [0, 1], [-54, 0])}px)`, opacity: sp }}>
              <FramedMediaWindow file={scene.media_file} type={scene.media_type} badge={scene.top_label || "MYTH"} accent={danger} height={430} />
              {scene.top_text && (
                <div style={{ position: "absolute", bottom: 18, left: 20, right: 20, background: "rgba(17,19,23,0.90)", color: "#FFFFFF", padding: "14px 22px", borderRadius: 16, fontSize: 30, fontWeight: 900, borderLeft: `8px solid ${danger}` }}>
                  {scene.top_text}
                </div>
              )}
            </div>

            <div style={{ position: "relative", transform: `translateX(${interpolate(sp, [0, 1], [54, 0])}px)`, opacity: sp }}>
              <FramedMediaWindow file={scene.media_file_2 || scene.media_file} type={scene.media_type_2 || scene.media_type} badge={scene.bottom_label || "REALITY"} accent={accent} height={430} />
              {scene.bottom_text && (
                <div style={{ position: "absolute", bottom: 18, left: 20, right: 20, background: "rgba(17,19,23,0.90)", color: "#FFFFFF", padding: "14px 22px", borderRadius: 16, fontSize: 30, fontWeight: 900, borderLeft: `8px solid ${accent}` }}>
                  {scene.bottom_text}
                </div>
              )}
            </div>
          </div>
        )}

        {/* 4. MM-2D-ART-FEATURE: Bespoke Vox/Kurzgesagt 2D Animated Vector Art + Oversized Stat/Headline! */}
        {scene.type === "mm-2d-art-feature" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 26, width: "100%" }}>
            <div style={{ textAlign: "center", transform: `translateY(${interpolate(sp, [0, 1], [28, 0])}px)`, opacity: sp }}>
              {scene.kicker && <div style={{ fontFamily: LATIN_UI_FONT, fontSize: 23, fontWeight: 900, color: isDark ? accent : danger, letterSpacing: 2, marginBottom: 8 }}>{scene.kicker}</div>}
              <div style={{ fontSize: isSi ? 52 : 62, fontWeight: 900, color: fg, lineHeight: isSi ? 1.32 : 1.08 }}>
                <HighlightText text={scene.headline} highlight={scene.highlight} hlBg={hlBg} hlFg="#111317" />
              </div>
            </div>

            <div style={{ transform: `scale(${interpolate(sp, [0, 1], [0.9, 1])})` }}>
              <EditorialArt2D artId={scene.art_id || "subsea_cable"} accent={accent} danger={danger} isDark={isDark} />
            </div>

            {(scene.stat_value || scene.subtext) && (
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 20, background: isDark ? "#131926" : "#111317", color: "#FFFFFF", borderRadius: 24, padding: "22px 30px" }}>
                {scene.stat_value && <div style={{ fontFamily: LATIN_UI_FONT, fontSize: 64, fontWeight: 900, color: accent, flexShrink: 0 }}>{scene.stat_value}</div>}
                {scene.subtext && <div style={{ fontSize: 28, fontWeight: 700, color: "#E2E8F0", lineHeight: 1.38 }}>{scene.subtext}</div>}
              </div>
            )}
          </div>
        )}

        {/* 5. MM-STAT-CARD: Framed Real Video/Photo Top + Giant Stat & Animated Bar Chart Bottom! */}
        {scene.type === "mm-stat-card" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 26, width: "100%" }}>
            <FramedMediaWindow file={scene.media_file} type={scene.media_type} badge={scene.kicker || "KEY FACT"} accent={accent} height={500} />

            <div style={{ background: isDark ? "#141B29" : "#FFFFFF", border: `2.5px solid ${isDark ? "rgba(255,255,255,0.14)" : "#111317"}`, borderRadius: 28, padding: "32px 34px", boxShadow: "0 24px 60px rgba(0,0,0,0.16)" }}>
              {scene.stat_value && (
                <div style={{ display: "flex", alignItems: "baseline", gap: 18, marginBottom: 14 }}>
                  <span style={{ fontFamily: LATIN_UI_FONT, fontSize: 88, fontWeight: 900, color: isDark ? accent : danger, lineHeight: 1.0 }}>{scene.stat_value}</span>
                  <span style={{ fontSize: isSi ? 34 : 38, fontWeight: 900, color: fg, lineHeight: 1.25 }}>{scene.stat_label}</span>
                </div>
              )}
              {scene.bars && scene.bars.length > 0 ? (
                <div style={{ display: "flex", flexDirection: "column", gap: 18, marginTop: 12 }}>
                  {scene.bars.map((b, i) => {
                    const bsp = spring({ frame: Math.max(0, frame - i * 6), fps, config: { damping: 14, stiffness: 180 } });
                    return (
                      <div key={i}>
                        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 25, fontWeight: 800, color: fg, marginBottom: 8 }}>
                          <span>{b.label}</span>
                          <span style={{ fontFamily: LATIN_UI_FONT, color: b.highlight ? (isDark ? accent : danger) : "#64748B" }}>{b.display || `${b.value}%`}</span>
                        </div>
                        <div style={{ width: "100%", height: 34, borderRadius: 12, background: isDark ? "rgba(255,255,255,0.1)" : "#E2E8F0", overflow: "hidden" }}>
                          <div style={{ width: `${Math.max(8, b.value) * bsp}%`, height: "100%", borderRadius: 12, background: b.highlight ? (isDark ? accent : danger) : "#64748B" }} />
                        </div>
                      </div>
                    );
                  })}
                </div>
              ) : (
                scene.headline && <div style={{ fontSize: isSi ? 40 : 46, fontWeight: 900, color: fg, lineHeight: 1.32 }}>{scene.headline}</div>
              )}
            </div>
          </div>
        )}

        {/* 6. MM-TIMELINE-IOS: Crisp Apple/iOS Glowing 3-Step Vertical Timeline */}
        {scene.type === "mm-timeline-ios" && (
          <div style={{ width: "100%", background: isDark ? "#131A28" : "#FFFFFF", borderRadius: 36, padding: "44px 38px", boxShadow: "0 30px 75px rgba(0,0,0,0.16)", border: `2px solid ${isDark ? "rgba(255,255,255,0.12)" : "rgba(17,19,23,0.10)"}` }}>
            {scene.kicker && <div style={{ fontFamily: LATIN_UI_FONT, fontSize: 22, fontWeight: 900, color: accent2, letterSpacing: 2, marginBottom: 8 }}>{scene.kicker}</div>}
            {scene.headline && <div style={{ fontSize: isSi ? 44 : 50, fontWeight: 900, color: fg, marginBottom: 34, lineHeight: isSi ? 1.34 : 1.15 }}>{scene.headline}</div>}
            <div style={{ position: "relative", display: "flex", flexDirection: "column", gap: 32 }}>
              <div style={{ position: "absolute", left: 32, top: 32, bottom: 32, width: 6, background: isDark ? "rgba(255,255,255,0.12)" : "#E2E8F0", borderRadius: 4 }}>
                <div style={{ width: "100%", height: `${interpolate(frame, [4, 34], [0, 100], { extrapolateRight: "clamp" })}%`, background: accent2, borderRadius: 4 }} />
              </div>
              {(scene.steps || []).slice(0, 3).map((st, i) => {
                const lit = frame >= 6 + i * 10;
                return (
                  <div key={i} style={{ display: "flex", alignItems: "center", gap: 24, position: "relative", zIndex: 2 }}>
                    <div style={{ width: 68, height: 68, borderRadius: "50%", background: lit ? accent2 : isDark ? "#1E293B" : "#F1F5F9", color: lit ? "#FFFFFF" : "#94A3B8", fontFamily: LATIN_UI_FONT, fontSize: 30, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, boxShadow: lit ? `0 0 28px ${accent2}66` : "none" }}>
                      {i + 1}
                    </div>
                    <div style={{ opacity: lit ? 1 : 0.35 }}>
                      <div style={{ fontSize: isSi ? 34 : 38, fontWeight: 900, color: fg, lineHeight: 1.32 }}>{st.title}</div>
                      {st.sub && <div style={{ fontSize: 25, fontWeight: 600, color: isDark ? "#94A3B8" : "#64748B", marginTop: 4 }}>{st.sub}</div>}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* 7. MM-DOMAIN-FORENSIC: 100% Clean Unicode Safari URL Scam Compare */}
        {scene.type === "mm-domain-forensic" && (
          <div style={{ width: "100%" }}>
            <div style={{ fontFamily: LATIN_UI_FONT, fontSize: 23, fontWeight: 900, color: danger, letterSpacing: 2, marginBottom: 10 }}>{scene.kicker || "SCAM SHIELD"}</div>
            <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: fg, lineHeight: isSi ? 1.34 : 1.12, marginBottom: 34 }}>{scene.headline}</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
              <div style={{ background: isDark ? "#241118" : "#FFFFFF", borderRadius: 26, padding: 32, borderLeft: `10px solid ${danger}`, boxShadow: "0 20px 50px rgba(0,0,0,0.12)" }}>
                <div style={{ position: "relative", display: "inline-block", fontFamily: LATIN_UI_FONT, fontSize: 30, fontWeight: 900, color: danger, marginBottom: 10 }}>
                  {scene.bad_url || "wa-task-bonus.xyz/deposit"}
                  <div style={{ position: "absolute", left: 0, top: "50%", height: 5, width: `${interpolate(frame, [6, 18], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}%`, background: danger }} />
                </div>
                <div style={{ fontSize: 27, fontWeight: 700, color: isDark ? "#FFE4E6" : "#334155", lineHeight: 1.4 }}>{scene.bad_note}</div>
              </div>
              <div style={{ background: "#111317", borderRadius: 26, padding: 32, borderLeft: `10px solid ${accent}`, boxShadow: "0 24px 60px rgba(0,0,0,0.22)" }}>
                <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 10 }}>
                  <VectorIcon kind="shield" size={30} color={accent} />
                  <span style={{ fontFamily: LATIN_UI_FONT, fontSize: 30, fontWeight: 900, color: accent }}>{scene.good_url || "company.com/careers"}</span>
                </div>
                <div style={{ fontSize: 27, fontWeight: 700, color: "#E2E8F0", lineHeight: 1.4 }}>{scene.good_note}</div>
              </div>
            </div>
          </div>
        )}

        {/* 8. MM-PHONE-TELEGRAM: 3D Smartphone with 100% Crisp Unicode English & Sinhala! */}
        {scene.type === "mm-phone-telegram" && (
          <div style={{ display: "flex", justifyContent: "center", alignItems: "center", width: "100%" }}>
            <div style={{ width: 710, height: 1060, borderRadius: 60, background: "#0B0F17", border: "12px solid #27272A", boxShadow: "0 45px 100px rgba(0,0,0,0.38)", overflow: "hidden", transform: `perspective(1300px) rotateY(${interpolate(sp, [0, 1], [18, -5])}deg) rotateX(4deg)` }}>
              <div style={{ width: 156, height: 32, borderRadius: 999, background: "#000000", margin: "20px auto 0" }} />
              <div style={{ textAlign: "center", marginTop: 54 }}>
                <div style={{ fontFamily: LATIN_UI_FONT, fontSize: 21, fontWeight: 800, color: accent, letterSpacing: 2 }}>GIGNILO LIVE FEED</div>
                <div style={{ fontFamily: LATIN_UI_FONT, fontSize: 112, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.0 }}>08:00</div>
              </div>
              <div style={{ margin: "48px 28px 0", background: "#FFFFFF", color: "#111317", borderRadius: 28, padding: 28, boxShadow: "0 20px 50px rgba(0,0,0,0.4)" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <div style={{ width: 40, height: 40, borderRadius: 11, background: "#111317", color: accent, fontFamily: LATIN_UI_FONT, fontWeight: 900, fontSize: 22, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
                    <span style={{ fontFamily: LATIN_UI_FONT, fontSize: 22, fontWeight: 900 }}>{scene.notif_app || "GIGNILO Sri Lanka"}</span>
                  </div>
                  <span style={{ background: accent, color: "#111317", fontFamily: LATIN_UI_FONT, fontSize: 16, fontWeight: 900, padding: "5px 12px", borderRadius: 999 }}>{scene.notif_badge || "SCREENED"}</span>
                </div>
                <div style={{ fontSize: isSi ? 34 : 36, fontWeight: 900, lineHeight: 1.32, marginBottom: 10 }}>{scene.notif_title || scene.headline}</div>
                <div style={{ fontSize: 24, fontWeight: 600, color: "#334155", lineHeight: 1.42 }}>{scene.notif_body || scene.subtext}</div>
              </div>
              {scene.bubble_text && (
                <div style={{ margin: "24px 28px 0 auto", maxWidth: "82%", background: "#2563EB", color: "#FFFFFF", borderRadius: "24px 24px 6px 24px", padding: "18px 26px", fontSize: 25, fontWeight: 800 }}>
                  {scene.bubble_text}
                </div>
              )}
            </div>
          </div>
        )}

        {/* 9. MM-CHANNELS-HUB: Clean Vector Icons + Telegram Channels + @GigniloBot */}
        {scene.type === "mm-channels-hub" && (
          <div style={{ width: "100%" }}>
            <div style={{ display: "inline-flex", alignItems: "center", gap: 12, marginBottom: 14 }}>
              <div style={{ width: 46, height: 46, borderRadius: 12, background: isDark ? accent : "#111317", color: isDark ? "#111317" : accent, fontFamily: LATIN_UI_FONT, fontWeight: 900, fontSize: 28, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
              <span style={{ fontFamily: LATIN_UI_FONT, fontSize: 23, fontWeight: 900, color: isDark ? accent : accent2, letterSpacing: 2 }}>{scene.kicker || "GIGNILO TELEGRAM NETWORK"}</span>
            </div>
            <div style={{ fontSize: isSi ? 44 : 50, fontWeight: 900, color: fg, lineHeight: 1.34, marginBottom: 28 }}>{scene.headline}</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
              {(scene.channels || []).map((ch, i) => {
                const csp = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 13, stiffness: 230 } });
                const isBot = ch.icon === "bot";
                return (
                  <div key={i} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 16, background: isBot ? accent : isDark ? "#151F32" : "#FFFFFF", color: isBot ? "#111317" : fg, border: isBot ? "none" : `2px solid ${isDark ? "rgba(255,255,255,0.14)" : "rgba(17,19,23,0.12)"}`, borderRadius: 24, padding: "22px 24px", boxShadow: "0 18px 40px rgba(0,0,0,0.14)", transform: `translateY(${interpolate(csp, [0, 1], [36, 0])}px)`, opacity: csp }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                      <div style={{ width: 52, height: 52, borderRadius: 14, background: isBot ? "#111317" : isDark ? "rgba(255,255,255,0.08)" : "#F1F5F9", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                        <VectorIcon kind={ch.icon} size={28} color={isBot ? accent : accent2} />
                      </div>
                      <div>
                        <div style={{ fontSize: 28, fontWeight: 900, lineHeight: 1.24 }}>{ch.name}</div>
                        <div style={{ fontSize: 21, fontWeight: 600, opacity: 0.82, marginTop: 4, lineHeight: 1.35 }}>{ch.desc}</div>
                      </div>
                    </div>
                    <span style={{ background: isBot ? "#111317" : isDark ? "rgba(255,255,255,0.12)" : "#111317", color: isBot ? accent : "#FFFFFF", fontFamily: LATIN_UI_FONT, fontSize: 16, fontWeight: 900, padding: "7px 14px", borderRadius: 999, flexShrink: 0 }}>{ch.tag}</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* 10. MM-SEARCH-CTA: Cohesive Closing CTA with Animated Glass Search Bar */}
        {scene.type === "mm-search-cta" && (
          <div style={{ width: "100%", textAlign: "center", transform: `scale(${interpolate(sp, [0, 1], [0.88, 1])})` }}>
            {scene.kicker && <div style={{ display: "inline-block", background: danger, color: "#FFFFFF", fontFamily: LATIN_UI_FONT, fontSize: 22, fontWeight: 900, padding: "8px 24px", borderRadius: 999, marginBottom: 22 }}>{scene.kicker}</div>}
            <div style={{ fontSize: isSi ? 48 : 58, fontWeight: 900, color: fg, lineHeight: 1.34, marginBottom: 34 }}>{scene.headline}</div>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", background: "#FFFFFF", border: "3px solid #111317", borderRadius: 999, padding: "18px 22px 18px 34px", boxShadow: "0 24px 60px rgba(0,0,0,0.28)", maxWidth: 840, margin: "0 auto 24px" }}>
              <span style={{ fontFamily: LATIN_UI_FONT, fontSize: 33, fontWeight: 900, color: "#111317" }}>
                {(scene.search_query || "@GigniloBot • Bio Link").slice(0, Math.floor(interpolate(frame, [3, Math.round(fps * 1.0)], [0, (scene.search_query || "@GigniloBot • Bio Link").length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })))}
              </span>
              <div style={{ width: 60, height: 60, borderRadius: "50%", background: accent, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                <VectorIcon kind="search" size={28} color="#111317" />
              </div>
            </div>
            {scene.cta_sub && <div style={{ fontSize: 26, fontWeight: 800, color: isDark ? accent : accent2, lineHeight: 1.4 }}>{scene.cta_sub}</div>}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
