import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";
import { FramedMedia, KIT_FONT_UI, KineticWords, kitFont, type KitWord } from "./MotionKit";
import type { StyleTheme } from "./styles";

export type SurfaceStyleId =
  | "dot_grid"
  | "gallery_wall"
  | "checker_floor"
  | "luxury_paper"
  | "obsidian_void"
  | "editorial_cream"
  | "aurora_mesh"
  | "vintage_film"
  | "split_ribbon";

export type LightingStyleId =
  | "overhead_lamp"
  | "radial_halo"
  | "diagonal_slash"
  | "soft_studio"
  | "dramatic_vignette"
  | "neon_bloom"
  | "none";

export type TypographyStyleId =
  | "editorial_serif"
  | "swiss_grotesk"
  | "brutal_poster"
  | "clean_tech";

export type CaptionStyleId =
  | "floating_cinema"
  | "minimal_serif"
  | "neon_pill"
  | "bold_stroke"
  | "highlight_strip";

export type OutroStyleId =
  | "editorial_signature"
  | "gallery_curtain"
  | "swiss_poster"
  | "retro_tv_off"
  | "minimal_type"
  | "card_cta";

export interface AIDesignSystem {
  surface?: SurfaceStyleId;
  lighting?: LightingStyleId;
  typography?: TypographyStyleId;
  captionStyle?: CaptionStyleId;
  outroStyle?: OutroStyleId;
  bg?: string;
  bgAlt?: string;
  cardBg?: string;
  ink?: string;
  accent?: string;
  accent2?: string;
  danger?: string;
  isDark?: boolean;
}

export interface AIVectorShape {
  kind: "circle" | "ring" | "rect" | "line" | "path" | "text";
  x?: number;
  y?: number;
  r?: number;
  w?: number;
  h?: number;
  x2?: number;
  y2?: number;
  d?: string;
  label?: string;
  color?: string;
  anim?: "spin" | "swing" | "pulse" | "float" | "none";
  speed?: number;
}

function detectKind(file?: string, fallback?: "video" | "image"): "video" | "image" {
  const f = (file || "").toLowerCase();
  if (f.endsWith(".mp4") || f.endsWith(".webm") || f.endsWith(".mov")) return "video";
  if (f.endsWith(".jpg") || f.endsWith(".jpeg") || f.endsWith(".png") || f.endsWith(".webp")) return "image";
  return fallback || "image";
}

function hexOr(val: string | undefined, fallback: string): string {
  const s = (val || "").trim();
  return /^#[0-9a-f]{6}$/i.test(s) ? s : fallback;
}

export function resolveDesignSystem(ds: AIDesignSystem | null | undefined, theme: StyleTheme): Required<AIDesignSystem> {
  const isDark = typeof ds?.isDark === "boolean" ? ds.isDark : theme.preferDark;
  const bg = hexOr(ds?.bg, isDark ? theme.darkBg : theme.lightBg);
  const bgAlt = hexOr(ds?.bgAlt, isDark ? "#131A29" : "#EAE4D9");
  const cardBg = hexOr(ds?.cardBg, isDark ? "#161E2E" : "#FFFFFF");
  const ink = hexOr(ds?.ink, isDark ? "#F8FAFC" : "#111827");
  const accent = ensureVividAccent(hexOr(ds?.accent, theme.accent));
  const accent2 = ensureVividAccent(hexOr(ds?.accent2, theme.accent2 || "#38BDF8"));
  const danger = hexOr(ds?.danger, theme.danger || "#EF4444");
  return {
    surface: ds?.surface || (isDark ? "obsidian_void" : "dot_grid"),
    lighting: ds?.lighting || (isDark ? "radial_halo" : "soft_studio"),
    typography: ds?.typography || "swiss_grotesk",
    captionStyle: ds?.captionStyle || "floating_cinema",
    outroStyle: ds?.outroStyle || "editorial_signature",
    bg,
    bgAlt,
    cardBg,
    ink,
    accent,
    accent2,
    danger,
    isDark,
  };
}

export function dsHeadlineFont(ds: Required<AIDesignSystem>, lang: string): string {
  if (lang === "si" || lang === "hi") return kitFont(lang);
  if (ds.typography === "editorial_serif") return "Georgia, 'Times New Roman', serif";
  if (ds.typography === "brutal_poster") return "'Impact', 'Arial Black', sans-serif";
  if (ds.typography === "clean_tech") return "'Courier New', 'JetBrains Mono', monospace";
  return KIT_FONT_UI;
}

/**
 * COMPOSABLE STUDIO BACKDROP — Renders ANY AI-invented Surface + Lighting combination!
 */
export const DynamicBackdrop: React.FC<{
  ds: Required<AIDesignSystem>;
  forceDark?: boolean;
  seed?: number;
}> = ({ ds, forceDark, seed = 0 }) => {
  const frame = useCurrentFrame();
  const dark = typeof forceDark === "boolean" ? forceDark : ds.isDark;
  const baseBg = dark ? (ds.isDark ? ds.bg : "#0C1018") : (ds.isDark ? "#F5F2EB" : ds.bg);
  const drift = Math.sin(frame * 0.03 + seed) * 28;

  return (
    <AbsoluteFill style={{ backgroundColor: baseBg, overflow: "hidden" }}>
      {/* SURFACE LAYER */}
      {ds.surface === "dot_grid" && (
        <AbsoluteFill
          style={{
            backgroundImage: `radial-gradient(${dark ? "rgba(255,255,255,0.14)" : "rgba(15,23,42,0.14)"} 2px, transparent 2px)`,
            backgroundSize: "36px 36px",
          }}
        />
      )}

      {ds.surface === "gallery_wall" && (
        <AbsoluteFill
          style={{
            background: dark
              ? `linear-gradient(180deg, #271E18 0%, #15100D 55%, #0B0807 100%)`
              : `linear-gradient(180deg, #EDE7DC 0%, #DFD7C8 65%, #C9BFAE 100%)`,
          }}
        >
          {/* Subtle architectural wall molding lines */}
          <div style={{ position: "absolute", top: 140, left: 68, right: 68, bottom: 260, border: `3px solid ${dark ? "rgba(255,235,205,0.08)" : "rgba(40,30,20,0.09)"}`, borderRadius: 4 }} />
          <div style={{ position: "absolute", top: 158, left: 86, right: 86, bottom: 278, border: `1px solid ${dark ? "rgba(255,235,205,0.05)" : "rgba(40,30,20,0.06)"}` }} />
        </AbsoluteFill>
      )}

      {ds.surface === "checker_floor" && (
        <AbsoluteFill style={{ backgroundColor: dark ? "#0D0B0E" : "#EFECE6" }}>
          {/* 3D Perspective Checkerboard Floor */}
          <div
            style={{
              position: "absolute",
              left: -340,
              right: -340,
              bottom: -120,
              height: 740,
              backgroundImage: `conic-gradient(${dark ? "#1B181E" : "#18181B"} 90deg, ${dark ? "#E8E2D6" : "#FAF8F4"} 90deg 180deg, ${dark ? "#1B181E" : "#18181B"} 180deg 270deg, ${dark ? "#E8E2D6" : "#FAF8F4"} 270deg)`,
              backgroundSize: "110px 110px",
              transform: `perspective(680px) rotateX(62deg) translateY(${(frame * 2.2) % 110}px)`,
              opacity: dark ? 0.55 : 0.42,
            }}
          />
          <AbsoluteFill style={{ background: `linear-gradient(180deg, ${baseBg} 0%, ${baseBg}EE 48%, transparent 78%, rgba(0,0,0,0.65) 100%)` }} />
        </AbsoluteFill>
      )}

      {ds.surface === "luxury_paper" && (
        <AbsoluteFill
          style={{
            background: dark
              ? `radial-gradient(circle at 50% 25%, #231F1B 0%, #100E0C 75%)`
              : `radial-gradient(circle at 50% 22%, #FFFFFF 0%, #EFECE6 62%, #DDD7CB 100%)`,
          }}
        >
          {/* Sweeping subtle geometric luxury arcs */}
          <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", opacity: 0.16 }}>
            <circle cx="960" cy="360" r="560" fill="none" stroke={ds.accent} strokeWidth="2" />
            <circle cx="120" cy="1420" r="620" fill="none" stroke={dark ? "#FFFFFF" : "#111827"} strokeWidth="1.5" />
          </svg>
        </AbsoluteFill>
      )}

      {ds.surface === "aurora_mesh" && (
        <AbsoluteFill>
          <div style={{ position: "absolute", top: -180 + drift, left: -120, width: 780, height: 780, borderRadius: 999, background: `radial-gradient(circle, ${ds.accent}42 0%, transparent 68%)`, filter: "blur(55px)" }} />
          <div style={{ position: "absolute", bottom: 140 - drift, right: -160, width: 820, height: 820, borderRadius: 999, background: `radial-gradient(circle, ${ds.accent2}3D 0%, transparent 68%)`, filter: "blur(60px)" }} />
        </AbsoluteFill>
      )}

      {ds.surface === "split_ribbon" && (
        <AbsoluteFill>
          <div
            style={{
              position: "absolute",
              top: 610,
              left: 0,
              right: 0,
              height: 290,
              backgroundColor: ds.accent,
              opacity: dark ? 0.24 : 0.9,
            }}
          />
        </AbsoluteFill>
      )}

      {ds.surface === "editorial_cream" && (
        <AbsoluteFill style={{ backgroundColor: dark ? "#141210" : "#FAF6EE" }}>
          <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 12, backgroundColor: ds.accent }} />
        </AbsoluteFill>
      )}

      {ds.surface === "vintage_film" && (
        <AbsoluteFill style={{ backgroundColor: "#121110" }}>
          <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 45%, rgba(245,180,90,0.14) 0%, rgba(0,0,0,0.72) 85%)" }} />
        </AbsoluteFill>
      )}

      {/* LIGHTING LAYER */}
      {ds.lighting === "overhead_lamp" && (
        <div
          style={{
            position: "absolute",
            top: -80,
            left: "50%",
            width: 960,
            height: 1120,
            transform: "translateX(-50%)",
            background: `conic-gradient(from 180deg at 50% 0%, transparent 132deg, rgba(255,214,140,0.34) 172deg, rgba(255,232,185,0.42) 180deg, rgba(255,214,140,0.34) 188deg, transparent 228deg)`,
            filter: "blur(18px)",
            pointerEvents: "none",
          }}
        />
      )}

      {ds.lighting === "radial_halo" && (
        <div
          style={{
            position: "absolute",
            top: 320 + drift * 0.5,
            left: "50%",
            width: 740,
            height: 740,
            transform: "translateX(-50%)",
            borderRadius: 999,
            background: `radial-gradient(circle, ${ds.accent}35 0%, ${ds.accent2}12 52%, transparent 74%)`,
            filter: "blur(36px)",
            pointerEvents: "none",
          }}
        />
      )}

      {ds.lighting === "diagonal_slash" && (
        <div
          style={{
            position: "absolute",
            top: 480,
            left: -260,
            width: 1620,
            height: 360,
            backgroundColor: dark ? "rgba(255,255,255,0.06)" : "rgba(15,23,42,0.88)",
            transform: "rotate(26deg)",
            boxShadow: "0 30px 70px rgba(0,0,0,0.38)",
            pointerEvents: "none",
          }}
        />
      )}

      {ds.lighting === "dramatic_vignette" && (
        <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 44%, transparent 32%, rgba(0,0,0,0.72) 100%)", pointerEvents: "none" }} />
      )}
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 1. GALLERY SPOTLIGHT (`gallery_spotlight`) — Museum frame + overhead brass lamp + floating callout words!
 * ============================================================================ */
export const GallerySpotlightShot: React.FC<{
  headline: string;
  subtext?: string;
  tags?: string[];
  mediaFile?: string;
  mediaType?: "video" | "image";
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ headline, subtext, tags, mediaFile, mediaType, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 170 } });
  const sway = Math.sin(frame * 0.045) * 1.8;
  const fHead = dsHeadlineFont(ds, lang);
  const tagList = (tags && tags.length > 0 ? tags : []).slice(0, 3);
  const tagPos = [
    { top: 430, left: 78 },
    { top: 640, right: 78 },
    { top: 880, left: 108 },
  ];

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={{ ...ds, surface: "gallery_wall", lighting: "overhead_lamp" }} forceDark={true} />
      {/* Brass Gallery Lamp Fixture */}
      <div style={{ position: "absolute", top: 148, left: "50%", transform: "translateX(-50%)", display: "flex", flexDirection: "column", alignItems: "center" }}>
        <div style={{ width: 220, height: 22, borderRadius: 12, background: "linear-gradient(90deg, #8C6239, #E8C078, #8C6239)", boxShadow: "0 8px 34px rgba(255,210,120,0.65)" }} />
        <div style={{ width: 18, height: 42, backgroundColor: "#5C4026" }} />
      </div>

      {/* Hanging Framed Artwork / Real Photo */}
      <div
        style={{
          position: "absolute",
          top: 250,
          left: "50%",
          width: 790,
          transform: `translateX(-50%) rotate(${sway}deg) scale(${interpolate(sp, [0, 1], [0.84, 1])})`,
          padding: 24,
          background: "linear-gradient(135deg, #D9B068 0%, #8E632A 48%, #F0D18D 100%)",
          borderRadius: 10,
          boxShadow: "0 42px 92px rgba(0,0,0,0.82), inset 0 0 18px rgba(0,0,0,0.45)",
        }}
      >
        <div style={{ backgroundColor: "#111317", padding: 10 }}>
          {mediaFile ? (
            <FramedMedia file={mediaFile} kind={detectKind(mediaFile, mediaType)} height={690} accent={ds.accent} />
          ) : (
            <div style={{ height: 640, display: "flex", alignItems: "center", justifyContent: "center", padding: 40, background: `linear-gradient(155deg, #1E1815, #0B0908)` }}>
              <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 54 : 64, fontWeight: 900, color: "#F8F1E5", textAlign: "center", lineHeight: 1.2 }}>
                {headline}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Floating Editorial Callout Tags over Frame */}
      {tagList.map((tg, i) => {
        const tsp = spring({ frame: Math.max(0, frame - 8 - i * 8), fps, config: { damping: 14, stiffness: 220 } });
        const pos = tagPos[i % tagPos.length];
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              ...pos,
              fontFamily: fHead,
              fontStyle: lang === "en" ? "italic" : "normal",
              fontSize: lang === "si" ? 36 : 44,
              fontWeight: 800,
              color: "#FFFFFF",
              textShadow: "0 6px 26px rgba(0,0,0,0.95)",
              backgroundColor: "rgba(12,10,8,0.58)",
              padding: "8px 22px",
              borderRadius: 12,
              borderLeft: `5px solid ${ds.accent}`,
              opacity: tsp,
              transform: `translateY(${interpolate(tsp, [0, 1], [24, 0])}px)`,
            }}
          >
            {tg}
          </div>
        );
      })}

      {/* Bottom Museum Placard Headline */}
      <div style={{ position: "absolute", top: 1060, left: 72, right: 72, textAlign: "center" }}>
        <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 50 : 58, fontWeight: 900, color: "#FFFDF7", textShadow: "0 8px 30px rgba(0,0,0,0.85)", lineHeight: 1.2 }}>
          {headline}
        </div>
        {subtext && (
          <div style={{ marginTop: 14, fontFamily: kitFont(lang), fontSize: 32, fontWeight: 600, color: "#E7DAC6", lineHeight: 1.38 }}>
            {subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 2. LOUPE REVEAL (`loupe_reveal`) — Photo with glowing red/accent horizontal magnifier strip!
 * ============================================================================ */
export const LoupeRevealShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  mediaFile?: string;
  mediaType?: "video" | "image";
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ badge, headline, subtext, mediaFile, mediaType, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  const scanY = interpolate(frame, [6, 52], [390, 740], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const glowCol = ds.danger || "#EF4444";
  const fHead = dsHeadlineFont(ds, lang);

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={ds} />
      <div style={{ position: "absolute", top: 185, left: 68, right: 68, textAlign: "center" }}>
        {badge && (
          <div style={{ display: "inline-block", padding: "8px 24px", borderRadius: 999, backgroundColor: glowCol, color: "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900, letterSpacing: 2, marginBottom: 14 }}>
            {badge.toUpperCase()}
          </div>
        )}
        <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 48 : 54, fontWeight: 900, color: ds.ink, lineHeight: 1.2 }}>
          {headline}
        </div>
      </div>

      {/* Main Framed Real Photo */}
      <div style={{ position: "absolute", top: 380, left: "50%", width: 760, transform: `translateX(-50%) scale(${interpolate(sp, [0, 1], [0.9, 1])})`, padding: 14, backgroundColor: ds.cardBg, borderRadius: 16, boxShadow: "0 34px 80px rgba(0,0,0,0.45)" }}>
        {mediaFile ? (
          <FramedMedia file={mediaFile} kind={detectKind(mediaFile, mediaType)} height={680} accent={glowCol} />
        ) : (
          <div style={{ height: 640, backgroundColor: "#111827", borderRadius: 12 }} />
        )}
      </div>

      {/* Glowing Animated Red/Accent Magnifier Loupe Bar */}
      <div
        style={{
          position: "absolute",
          top: scanY,
          left: "50%",
          width: 920,
          transform: "translateX(-50%) rotate(-3deg)",
          background: `linear-gradient(90deg, rgba(15,15,20,0.92), rgba(28,16,20,0.95), rgba(15,15,20,0.92))`,
          border: `4px solid ${glowCol}`,
          borderRadius: 999,
          padding: "24px 44px",
          boxShadow: `0 0 55px ${glowCol}99, 0 24px 60px rgba(0,0,0,0.75)`,
          textAlign: "center",
        }}
      >
        <div style={{ fontFamily: kitFont(lang), fontSize: lang === "si" ? 36 : 40, fontWeight: 900, color: "#FFFFFF", letterSpacing: 0.4 }}>
          {subtext || headline}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 3. SELECTION BOX KINETIC (`selection_box_kinetic`) — Dashed Figma box + 4 handles + gliding cursor!
 * ============================================================================ */
export const SelectionBoxShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ badge, headline, subtext, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 240 } });
  const boxScale = interpolate(sp, [0, 1], [0.78, 1]);
  const curX = interpolate(frame, [4, 24], [840, 620], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const curY = interpolate(frame, [4, 24], [1160, 860], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const clickPulse = frame >= 22 && frame <= 30 ? 0.88 : 1.0;
  const fHead = dsHeadlineFont(ds, lang);
  const ink = ds.isDark ? "#F8FAFC" : "#111827";

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={{ ...ds, surface: "dot_grid" }} />
      {/* Decorative Giant Organic Corner Silhouettes */}
      <div style={{ position: "absolute", top: -150, left: -120, width: 380, height: 380, borderRadius: 999, backgroundColor: ds.accent, opacity: 0.16 }} />
      <div style={{ position: "absolute", bottom: 180, right: -140, width: 420, height: 420, borderRadius: 999, backgroundColor: ds.accent2, opacity: 0.16 }} />

      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "120px 64px 320px" }}>
        <div
          style={{
            position: "relative",
            padding: "46px 56px",
            border: `4px dashed ${ink}`,
            backgroundColor: ds.isDark ? "rgba(255,255,255,0.04)" : "rgba(255,255,255,0.75)",
            transform: `scale(${boxScale * clickPulse})`,
            maxWidth: 920,
            textAlign: "center",
          }}
        >
          {/* 4 Corner Selection Anchor Handles */}
          {[
            { top: -12, left: -12 },
            { top: -12, right: -12 },
            { bottom: -12, left: -12 },
            { bottom: -12, right: -12 },
          ].map((pos, idx) => (
            <div
              key={idx}
              style={{
                position: "absolute",
                ...pos,
                width: 22,
                height: 22,
                borderRadius: 999,
                backgroundColor: ds.accent,
                border: `4px solid ${ink}`,
              }}
            />
          ))}
          {badge && (
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 800, color: ds.accent, letterSpacing: 3, textTransform: "uppercase", marginBottom: 14 }}>
              {badge}
            </div>
          )}
          <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 60 : 72, fontWeight: 900, color: ink, lineHeight: 1.15 }}>
            {headline}
          </div>
          {subtext && (
            <div style={{ marginTop: 18, fontFamily: kitFont(lang), fontSize: 34, fontWeight: 600, color: ds.isDark ? "#CBD5E1" : "#475569" }}>
              {subtext}
            </div>
          )}
        </div>
      </AbsoluteFill>

      {/* Animated Vector Mouse Pointer */}
      <svg
        width="74"
        height="74"
        viewBox="0 0 24 24"
        style={{
          position: "absolute",
          left: curX,
          top: curY,
          filter: "drop-shadow(0 12px 22px rgba(0,0,0,0.45))",
          transform: `scale(${clickPulse})`,
        }}
      >
        <path d="M4 2 L4 20 L9.5 14.8 L14 22 L16.8 20.6 L12.3 13.4 L19.5 13.4 Z" fill={ds.accent} stroke="#0B0F17" strokeWidth="1.6" />
      </svg>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 4. CLOTHESPIN WIRE (`clothespin_wire`) — Swaying cards clipped on a wire string with wooden pins!
 * ============================================================================ */
export const ClothespinWireShot: React.FC<{
  badge?: string;
  headline: string;
  items?: string[];
  mediaFile?: string;
  mediaType?: "video" | "image";
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ badge, headline, items, mediaFile, mediaType, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 160 } });
  const sway = Math.sin(frame * 0.08) * 3.5;
  const fHead = dsHeadlineFont(ds, lang);
  const subItems = (items && items.length > 0 ? items : [headline]).slice(0, 3);

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={{ ...ds, surface: "luxury_paper" }} forceDark={true} />
      {/* Background Giant Serif Title */}
      <div style={{ position: "absolute", top: 140, left: 0, right: 0, textAlign: "center", fontFamily: fHead, fontStyle: lang === "en" ? "italic" : "normal", fontSize: 126, fontWeight: 700, color: "rgba(255,255,255,0.12)", letterSpacing: -2 }}>
        {(badge || "STORY").slice(0, 14)}
      </div>

      {/* Hanging Wire Line */}
      <svg width="1080" height="220" viewBox="0 0 1080 220" style={{ position: "absolute", top: 410 }}>
        <path d="M -20 40 Q 540 120 1100 30" fill="none" stroke="rgba(255,255,255,0.45)" strokeWidth="4" />
      </svg>

      {/* Center Swaying Clipped Card */}
      <div
        style={{
          position: "absolute",
          top: 470,
          left: "50%",
          width: 720,
          transformOrigin: "top center",
          transform: `translateX(-50%) rotate(${sway}deg) scale(${interpolate(sp, [0, 1], [0.82, 1])})`,
        }}
      >
        {/* Wooden Clothespin */}
        <div style={{ width: 42, height: 118, margin: "-54px auto -24px", borderRadius: 8, background: "linear-gradient(90deg, #B88746, #E5B977, #A87638)", boxShadow: "0 12px 24px rgba(0,0,0,0.5)", position: "relative", zIndex: 4 }} />
        <div style={{ backgroundColor: "#FAF7F0", padding: "32px 32px 44px", borderRadius: 8, boxShadow: "0 38px 86px rgba(0,0,0,0.72)", textAlign: "center" }}>
          {mediaFile ? (
            <div style={{ marginBottom: 24 }}>
              <FramedMedia file={mediaFile} kind={detectKind(mediaFile, mediaType)} height={470} accent={ds.accent} />
            </div>
          ) : (
            <div style={{ fontFamily: fHead, fontSize: 132, fontWeight: 900, color: "#141414", lineHeight: 1.0, marginBottom: 14 }}>
              01
            </div>
          )}
          <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 44 : 50, fontWeight: 900, color: "#141414", lineHeight: 1.25 }}>
            {headline}
          </div>
          {subItems.length > 1 && (
            <div style={{ marginTop: 18, display: "flex", justifyContent: "center", gap: 14, flexWrap: "wrap" }}>
              {subItems.map((it, idx) => (
                <span key={idx} style={{ backgroundColor: "#141414", color: ds.accent, padding: "8px 18px", borderRadius: 999, fontFamily: kitFont(lang), fontSize: 24, fontWeight: 800 }}>
                  {it}
                </span>
              ))}
            </div>
          )}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 5. RETRO CRT TV (`retro_crt_tv`) — Mid-century vintage TV playing REAL video/photo inside CRT screen!
 * ============================================================================ */
export const RetroCrtTvShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  mediaFile?: string;
  mediaType?: "video" | "image";
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ badge, headline, subtext, mediaFile, mediaType, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 200 } });
  const fHead = dsHeadlineFont(ds, lang);
  const ink = ds.isDark ? "#F8FAFC" : "#111827";

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={{ ...ds, surface: "editorial_cream" }} />
      <div style={{ position: "absolute", top: 190, left: 68, right: 68, textAlign: "center" }}>
        {badge && (
          <div style={{ fontFamily: fHead, fontStyle: lang === "en" ? "italic" : "normal", fontSize: 34, fontWeight: 700, color: ds.accent, marginBottom: 10 }}>
            {badge}
          </div>
        )}
        <div style={{ fontFamily: fHead, fontStyle: lang === "en" ? "italic" : "normal", fontSize: lang === "si" ? 56 : 70, fontWeight: 900, color: ink, lineHeight: 1.15 }}>
          {headline}
        </div>
      </div>

      {/* Vintage Mid-Century TV Cabinet */}
      <div style={{ position: "absolute", top: 560, left: "50%", width: 880, transform: `translateX(-50%) scale(${interpolate(sp, [0, 1], [0.84, 1])})` }}>
        <div
          style={{
            background: `linear-gradient(155deg, ${ds.danger} 0%, #991B1B 100%)`,
            borderRadius: 44,
            padding: "36px 36px 38px",
            boxShadow: "0 40px 85px rgba(0,0,0,0.42), inset 0 4px 14px rgba(255,255,255,0.28)",
            display: "flex",
            gap: 28,
            alignItems: "center",
          }}
        >
          {/* Curved CRT Screen */}
          <div style={{ flex: 1, backgroundColor: "#0A0C10", borderRadius: 34, padding: 14, border: "8px solid #E5E7EB", overflow: "hidden", position: "relative" }}>
            {mediaFile ? (
              <FramedMedia file={mediaFile} kind={detectKind(mediaFile, mediaType)} height={430} accent={ds.accent} />
            ) : (
              <div style={{ height: 430, display: "flex", alignItems: "center", justifyContent: "center", background: `radial-gradient(circle, ${ds.accent}33, #090D16)` }}>
                <div style={{ fontFamily: KIT_FONT_UI, fontSize: 54, fontWeight: 900, color: "#FFFFFF" }}>ON AIR</div>
              </div>
            )}
            {/* Subtle CRT Scanlines */}
            <div style={{ position: "absolute", inset: 0, backgroundImage: "repeating-linear-gradient(0deg, rgba(0,0,0,0.12) 0px, rgba(0,0,0,0.12) 2px, transparent 2px, transparent 5px)", pointerEvents: "none" }} />
          </div>

          {/* Right Retro Dials & Speaker Grille */}
          <div style={{ width: 118, display: "flex", flexDirection: "column", alignItems: "center", gap: 22 }}>
            <div style={{ width: 76, height: 76, borderRadius: 999, backgroundColor: "#F8FAFC", border: "6px solid #1E293B", display: "flex", alignItems: "center", justifyContent: "center", transform: `rotate(${frame * 2.5}deg)` }}>
              <div style={{ width: 8, height: 42, backgroundColor: "#1E293B", borderRadius: 4 }} />
            </div>
            <div style={{ width: 64, height: 64, borderRadius: 999, backgroundColor: "#F8FAFC", border: "5px solid #1E293B" }} />
            <div style={{ width: 92, height: 150, borderRadius: 12, backgroundImage: "repeating-linear-gradient(0deg, #1E1B18 0px, #1E1B18 7px, #7F1D1D 7px, #7F1D1D 14px)" }} />
          </div>
        </div>
        {/* Wooden TV Stand Legs */}
        <div style={{ display: "flex", justifyContent: "space-between", padding: "0 110px" }}>
          <div style={{ width: 28, height: 135, backgroundColor: "#6B4226", transform: "rotate(10deg)", borderRadius: 6 }} />
          <div style={{ width: 28, height: 135, backgroundColor: "#6B4226", transform: "rotate(-10deg)", borderRadius: 6 }} />
        </div>
        {subtext && (
          <div style={{ marginTop: 18, textAlign: "center", fontFamily: kitFont(lang), fontSize: 34, fontWeight: 700, color: ink }}>
            {subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 6. COLLECTOR CARD 3D (`collector_card_3d`) — 3D flipping card over 3D checkerboard floor!
 * ============================================================================ */
export const CollectorCard3DShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  mediaFile?: string;
  mediaType?: "video" | "image";
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ badge, headline, subtext, mediaFile, mediaType, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 180 } });
  const rotY = interpolate(sp, [0, 1], [85, -4]) + Math.sin(frame * 0.06) * 4;
  const fHead = dsHeadlineFont(ds, lang);

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={{ ...ds, surface: "checker_floor", lighting: "dramatic_vignette" }} forceDark={true} />
      {/* Giant Display Typography Behind Card */}
      <div style={{ position: "absolute", top: 340, left: 0, right: 0, textAlign: "center", fontFamily: fHead, fontSize: 162, fontWeight: 900, color: "rgba(255,255,255,0.16)", letterSpacing: 6, textTransform: "uppercase" }}>
        {(badge || "SECRET").slice(0, 10)}
      </div>

      {/* 3D Floating Collector / Tarot Card */}
      <div
        style={{
          position: "absolute",
          top: 230,
          left: "50%",
          width: 680,
          transform: `translateX(-50%) perspective(1200px) rotateY(${rotY}deg) scale(${interpolate(sp, [0, 1], [0.76, 1])})`,
          backgroundColor: "#F6EFE2",
          borderRadius: 24,
          padding: "24px 24px 36px",
          border: `6px solid ${ds.accent}`,
          boxShadow: "0 45px 95px rgba(0,0,0,0.82)",
        }}
      >
        <div style={{ border: "3px solid #1E293B", borderRadius: 14, padding: 14, backgroundColor: "#111317" }}>
          <div style={{ textAlign: "center", fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900, color: ds.accent, letterSpacing: 4, marginBottom: 12 }}>
            ✦ {(badge || "XI").toUpperCase()} ✦
          </div>
          {mediaFile ? (
            <FramedMedia file={mediaFile} kind={detectKind(mediaFile, mediaType)} height={610} accent={ds.accent} />
          ) : (
            <div style={{ height: 560, display: "flex", alignItems: "center", justifyContent: "center", padding: 30 }}>
              <div style={{ fontFamily: fHead, fontSize: 64, fontWeight: 900, color: "#FFFFFF", textAlign: "center" }}>{headline}</div>
            </div>
          )}
        </div>
        <div style={{ marginTop: 22, textAlign: "center", fontFamily: fHead, fontSize: lang === "si" ? 44 : 52, fontWeight: 900, color: "#111827", letterSpacing: 1 }}>
          {headline}
        </div>
        {subtext && (
          <div style={{ marginTop: 8, textAlign: "center", fontFamily: kitFont(lang), fontSize: 28, fontWeight: 700, color: "#475569" }}>
            {subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 7. CURTAIN SPLIT REVEAL (`curtain_split_reveal`) — Sliding dark curtains revealing center hero!
 * ============================================================================ */
export const CurtainSplitShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  mediaFile?: string;
  mediaType?: "video" | "image";
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ badge, headline, subtext, mediaFile, mediaType, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const open = spring({ frame, fps, config: { damping: 14, stiffness: 170 } });
  const curtainW = interpolate(open, [0, 1], [540, 175]);
  const fHead = dsHeadlineFont(ds, lang);

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={{ ...ds, surface: "dot_grid" }} forceDark={false} />
      {/* Center Revealed Content */}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "140px 205px 310px", textAlign: "center", gap: 28 }}>
        {badge && (
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900, color: ds.danger, letterSpacing: 3, textTransform: "uppercase" }}>
            {badge}
          </div>
        )}
        <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 56 : 68, fontWeight: 900, color: "#111827", lineHeight: 1.12 }}>
          {headline}
        </div>
        {mediaFile && (
          <div style={{ width: "100%", borderRadius: 24, overflow: "hidden", boxShadow: "0 24px 60px rgba(0,0,0,0.28)" }}>
            <FramedMedia file={mediaFile} kind={detectKind(mediaFile, mediaType)} height={520} accent={ds.accent} />
          </div>
        )}
        {subtext && (
          <div style={{ fontFamily: kitFont(lang), fontSize: 32, fontWeight: 700, color: "#334155", lineHeight: 1.38 }}>
            {subtext}
          </div>
        )}
      </AbsoluteFill>

      {/* Left & Right Sliding Dark Curtains */}
      <div style={{ position: "absolute", top: 0, bottom: 0, left: 0, width: curtainW, backgroundColor: "#0A0D12", boxShadow: "24px 0 60px rgba(0,0,0,0.65)" }} />
      <div style={{ position: "absolute", top: 0, bottom: 0, right: 0, width: curtainW, backgroundColor: "#0A0D12", boxShadow: "-24px 0 60px rgba(0,0,0,0.65)" }} />
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 8. RIBBON CUTOUT HERO (`ribbon_cutout_hero`) — Crisp light/dark canvas + bold color band + tilted sticker!
 * ============================================================================ */
export const RibbonCutoutShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  mediaFile?: string;
  mediaType?: "video" | "image";
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ badge, headline, subtext, mediaFile, mediaType, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 220 } });
  const fHead = dsHeadlineFont(ds, lang);
  const ink = ds.isDark ? "#F8FAFC" : "#0F172A";

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={{ ...ds, surface: "split_ribbon" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "140px 64px 310px", gap: 26 }}>
        <div style={{ position: "relative", textAlign: "center", maxWidth: 920 }}>
          <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 58 : 72, fontWeight: 900, color: ink, lineHeight: 1.12 }}>
            {headline}
          </div>
          {badge && (
            <div
              style={{
                display: "inline-block",
                marginTop: 14,
                backgroundColor: ds.accent2,
                color: inkOnColor(ds.accent2),
                fontFamily: KIT_FONT_UI,
                fontSize: 30,
                fontWeight: 900,
                padding: "10px 28px",
                borderRadius: 16,
                transform: `rotate(-4deg) scale(${sp})`,
                boxShadow: "0 14px 30px rgba(0,0,0,0.22)",
              }}
            >
              {badge}
            </div>
          )}
        </div>

        {mediaFile && (
          <div
            style={{
              width: 820,
              borderRadius: 28,
              overflow: "hidden",
              border: `6px solid ${ds.cardBg}`,
              boxShadow: "0 34px 74px rgba(0,0,0,0.35)",
              transform: `scale(${interpolate(sp, [0, 1], [0.85, 1])})`,
            }}
          >
            <FramedMedia file={mediaFile} kind={detectKind(mediaFile, mediaType)} height={580} accent={ds.accent} />
          </div>
        )}

        {subtext && (
          <div style={{ fontFamily: kitFont(lang), fontSize: 34, fontWeight: 700, color: ink, textAlign: "center", maxWidth: 880, lineHeight: 1.35 }}>
            {subtext}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 9. HALO SILHOUETTE (`halo_silhouette`) — Deep obsidian canvas + glowing circular aura + light streaks!
 * ============================================================================ */
export const HaloSilhouetteShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  mediaFile?: string;
  mediaType?: "video" | "image";
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ badge, headline, subtext, mediaFile, mediaType, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 190 } });
  const pulse = 1 + Math.sin(frame * 0.14) * 0.04;
  const fHead = dsHeadlineFont(ds, lang);

  return (
    <AbsoluteFill style={{ backgroundColor: "#04060A", overflow: "hidden", justifyContent: "center", alignItems: "center", padding: "120px 64px 310px" }}>
      {/* Giant Glowing Neon Aura Circle */}
      <div
        style={{
          position: "absolute",
          top: 430,
          width: 640,
          height: 640,
          borderRadius: 999,
          backgroundColor: ds.accent,
          boxShadow: `0 0 130px ${ds.accent}AA, 0 0 220px ${ds.accent2}66`,
          transform: `scale(${sp * pulse})`,
          opacity: 0.88,
        }}
      />

      {/* Drifting Luminous Streaks */}
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            top: 260 + i * 195,
            left: ((frame * (12 + i * 3) + i * 240) % 1300) - 180,
            width: 86 + i * 14,
            height: 6,
            borderRadius: 99,
            backgroundColor: "#FFFFFF",
            opacity: 0.55,
            boxShadow: `0 0 18px ${ds.accent}`,
          }}
        />
      ))}

      {/* Foreground Media + Luminous Headline */}
      <div style={{ position: "relative", zIndex: 2, width: "100%", maxWidth: 880, display: "flex", flexDirection: "column", alignItems: "center", gap: 28, textAlign: "center" }}>
        {badge && (
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900, color: ds.accent, letterSpacing: 3, textTransform: "uppercase" }}>
            {badge}
          </div>
        )}
        {mediaFile && (
          <div style={{ width: 560, height: 560, borderRadius: 999, overflow: "hidden", border: "8px solid #04060A", boxShadow: "0 30px 70px rgba(0,0,0,0.85)" }}>
            <FramedMedia file={mediaFile} kind={detectKind(mediaFile, mediaType)} height={560} accent={ds.accent} />
          </div>
        )}
        <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 60 : 72, fontWeight: 900, color: "#FFFFFF", textShadow: "0 10px 36px rgba(0,0,0,0.92)", lineHeight: 1.15 }}>
          {headline}
        </div>
        {subtext && (
          <div style={{ fontFamily: kitFont(lang), fontSize: 34, fontWeight: 600, color: "#E2E8F0", lineHeight: 1.38 }}>
            {subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 10. ORNATE FRAME SLASH (`ornate_frame_slash`) — Diagonal slash + baroque/editorial tilted frame!
 * ============================================================================ */
export const OrnateFrameSlashShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  mediaFile?: string;
  mediaType?: "video" | "image";
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ badge, headline, subtext, mediaFile, mediaType, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 190 } });
  const fHead = dsHeadlineFont(ds, lang);
  const ink = ds.isDark ? "#F8FAFC" : "#111827";

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={{ ...ds, surface: "dot_grid", lighting: "diagonal_slash" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "140px 64px 310px", gap: 36 }}>
        <div style={{ textAlign: "center", maxWidth: 880 }}>
          {badge && (
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 800, color: ds.accent, letterSpacing: 2.5, textTransform: "uppercase", marginBottom: 10 }}>
              {badge}
            </div>
          )}
          <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 56 : 68, fontWeight: 900, color: ink, lineHeight: 1.14 }}>
            {headline}
          </div>
        </div>

        {/* Ornate Double-Border Tilted Frame */}
        <div
          style={{
            width: 720,
            padding: 26,
            backgroundColor: "#FAF7F0",
            border: `8px solid ${ds.accent}`,
            borderRadius: 12,
            boxShadow: "0 38px 86px rgba(0,0,0,0.45)",
            transform: `rotate(${interpolate(sp, [0, 1], [-12, 4])}deg) scale(${interpolate(sp, [0, 1], [0.8, 1])})`,
          }}
        >
          <div style={{ border: "3px solid #1E293B", padding: 8, backgroundColor: "#111317" }}>
            {mediaFile ? (
              <FramedMedia file={mediaFile} kind={detectKind(mediaFile, mediaType)} height={540} accent={ds.accent} />
            ) : (
              <div style={{ height: 420, display: "flex", alignItems: "center", justifyContent: "center", padding: 30, color: "#FFFFFF", fontFamily: fHead, fontSize: 48, fontWeight: 900, textAlign: "center" }}>
                {subtext || headline}
              </div>
            )}
          </div>
        </div>

        {subtext && mediaFile && (
          <div style={{ fontFamily: kitFont(lang), fontSize: 34, fontWeight: 700, color: "#FFFFFF", backgroundColor: "rgba(10,14,22,0.82)", padding: "14px 30px", borderRadius: 16 }}>
            {subtext}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 11. GALLERY WALL GRID (`gallery_wall_grid`) — 2x2 hanging frames with smooth staggered parallax!
 * ============================================================================ */
export const GalleryWallGridShot: React.FC<{
  headline: string;
  mediaFile?: string;
  mediaType?: "video" | "image";
  mediaFile2?: string;
  mediaType2?: "video" | "image";
  mediaFile3?: string;
  mediaType3?: "video" | "image";
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ headline, mediaFile, mediaType, mediaFile2, mediaType2, mediaFile3, mediaType3, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fHead = dsHeadlineFont(ds, lang);
  const ink = ds.isDark ? "#F8FAFC" : "#111827";
  const slots = [
    { f: mediaFile, t: mediaType },
    { f: mediaFile2 || mediaFile, t: mediaType2 || mediaType },
    { f: mediaFile3 || mediaFile2 || mediaFile, t: mediaType3 || mediaType2 || mediaType },
    { f: mediaFile, t: mediaType },
  ];

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={ds} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "140px 56px 310px", gap: 30 }}>
        <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 50 : 58, fontWeight: 900, color: ink, textAlign: "center", lineHeight: 1.2 }}>
          {headline}
        </div>
        <div style={{ width: "100%", maxWidth: 920, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 26 }}>
          {slots.map((sl, i) => {
            const sp = spring({ frame: Math.max(0, frame - i * 4), fps, config: { damping: 14, stiffness: 200 } });
            return (
              <div
                key={i}
                style={{
                  padding: 12,
                  backgroundColor: "#FAF7F0",
                  border: `4px solid ${i % 2 === 0 ? ds.accent : ds.accent2}`,
                  borderRadius: 10,
                  boxShadow: "0 24px 55px rgba(0,0,0,0.32)",
                  transform: `scale(${interpolate(sp, [0, 1], [0.76, 1])}) rotate(${i % 2 === 0 ? -1.5 : 1.5}deg)`,
                }}
              >
                {sl.f ? (
                  <FramedMedia file={sl.f} kind={detectKind(sl.f, sl.t)} height={340} accent={ds.accent} />
                ) : (
                  <div style={{ height: 340, backgroundColor: ds.cardBg }} />
                )}
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * 12. AI VECTOR STAGE (`ai_vector_stage`) — Bespoke animated SVG props (hourglass, pocket_watch, crown, eye, globe, clock_247, compass, lightbulb, trophy, custom shapes!)
 * ============================================================================ */
export const AiVectorStageShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  propKind?: string;
  label?: string;
  shapes?: AIVectorShape[];
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ badge, headline, subtext, propKind, label, shapes, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 190 } });
  const fHead = dsHeadlineFont(ds, lang);
  const ink = ds.isDark ? "#F8FAFC" : "#111827";
  const kind = (propKind || "hourglass").toLowerCase();

  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={ds} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "130px 64px 310px", gap: 26, textAlign: "center" }}>
        {badge && (
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900, color: ds.accent, letterSpacing: 3, textTransform: "uppercase" }}>
            {badge}
          </div>
        )}
        <div style={{ fontFamily: fHead, fontSize: lang === "si" ? 54 : 64, fontWeight: 900, color: ink, lineHeight: 1.16, maxWidth: 900 }}>
          {headline}
        </div>

        {/* 680x560 Animated Bespoke SVG Prop Stage */}
        <svg width="680" height="540" viewBox="0 0 680 540" style={{ overflow: "visible", transform: `scale(${sp})` }}>
          {/* HOURGLASS */}
          {kind === "hourglass" && (
            <g transform={`translate(340,270) rotate(${Math.sin(frame * 0.05) * 10})`}>
              <rect x="-125" y="-195" width="250" height="24" rx="12" fill={ds.accent} />
              <rect x="-125" y="171" width="250" height="24" rx="12" fill={ds.accent} />
              <path d="M -98 -171 C -98 -60 -18 -20 -18 0 C -18 20 -98 60 -98 171 L 98 171 C 98 60 18 20 18 0 C 18 -20 98 -60 98 -171 Z" fill={ds.isDark ? "rgba(255,255,255,0.08)" : "rgba(15,23,42,0.06)"} stroke={ds.accent} strokeWidth="9" />
              {/* Flowing Sand */}
              <polygon points={`-70,-150 70,-150 0,${interpolate(frame, [0, 75], [-10, -140], { extrapolateRight: "clamp" })}`} fill={ds.accent2} opacity="0.85" />
              <line x1="0" y1="0" x2="0" y2="162" stroke={ds.accent2} strokeWidth="5" strokeDasharray="8 6" strokeDashoffset={-frame * 4} />
              <polygon points={`-78,164 78,164 0,${interpolate(frame, [0, 75], [150, 58], { extrapolateRight: "clamp" })}`} fill={ds.accent2} opacity="0.9" />
            </g>
          )}

          {/* POCKET WATCH / 24-7 CLOCK */}
          {(kind === "pocket_watch" || kind === "clock_247") && (
            <g transform="translate(340,255)">
              <circle r="196" fill="none" stroke={ds.accent} strokeWidth="5" strokeDasharray="16 12" transform={`rotate(${frame * 3})`} opacity="0.7" />
              <circle r="168" fill={ds.cardBg} stroke={ds.accent} strokeWidth="12" />
              <line x1="0" y1="12" x2="0" y2="-88" stroke={ink} strokeWidth="11" strokeLinecap="round" transform={`rotate(${frame * 4})`} />
              <line x1="0" y1="16" x2="0" y2="-130" stroke={ds.accent} strokeWidth="8" strokeLinecap="round" transform={`rotate(${frame * 22})`} />
              <line x1="0" y1="20" x2="0" y2="-142" stroke={ds.danger} strokeWidth="4" strokeLinecap="round" transform={`rotate(${frame * 38})`} />
              <circle r="14" fill={ds.accent} />
              {label && (
                <g transform="translate(0, 224)">
                  <rect x="-140" y="-38" width="280" height="72" rx="36" fill={ds.accent} />
                  <text x="0" y="14" textAnchor="middle" fill={inkOnColor(ds.accent)} fontFamily={KIT_FONT_UI} fontSize="46" fontWeight="900">{label}</text>
                </g>
              )}
            </g>
          )}

          {/* HYPNOTIC EYE / MYSTERY */}
          {kind === "eye" && (
            <g transform="translate(340,270)">
              <path d="M -260 0 Q 0 -205 260 0 Q 0 205 -260 0 Z" fill={ds.cardBg} stroke={ds.accent} strokeWidth="10" />
              <circle cx={Math.sin(frame * 0.1) * 38} cy={Math.cos(frame * 0.08) * 14} r="88" fill={ds.accent2} />
              <circle cx={Math.sin(frame * 0.1) * 38} cy={Math.cos(frame * 0.08) * 14} r="44" fill="#05070B" />
              <circle cx={Math.sin(frame * 0.1) * 38 - 18} cy={Math.cos(frame * 0.08) * 14 - 18} r="14" fill="#FFFFFF" />
            </g>
          )}

          {/* GLOBE / WORLD DISCOVERY */}
          {kind === "globe" && (
            <g transform={`translate(340,270) rotate(${Math.sin(frame * 0.06) * 8})`}>
              <circle r="185" fill={ds.accent2} opacity="0.22" />
              <circle r="165" fill="none" stroke={ds.accent} strokeWidth="10" />
              <ellipse rx="82" ry="165" fill="none" stroke={ds.accent} strokeWidth="6" />
              <ellipse rx="165" ry="62" fill="none" stroke={ds.accent2} strokeWidth="6" />
              <line x1="-165" y1="0" x2="165" y2="0" stroke={ds.accent} strokeWidth="6" />
              <circle cx={Math.cos(frame * 0.12) * 195} cy={Math.sin(frame * 0.12) * 90} r="18" fill={ds.danger} />
            </g>
          )}

          {/* COMPASS / RADAR / TROPHY / CROWN / LIGHTBULB / DEFAULT */}
          {!["hourglass", "pocket_watch", "clock_247", "eye", "globe"].includes(kind) && (
            <g transform="translate(340,270)">
              <circle r="190" fill="none" stroke={ds.accent} strokeWidth="6" strokeDasharray="24 14" transform={`rotate(${frame * 2.5})`} />
              <circle r="135" fill="none" stroke={ds.accent2} strokeWidth="5" strokeDasharray="16 12" transform={`rotate(${-frame * 3.5})`} />
              <polygon points="0,-135 34,-34 135,0 34,34 0,135 -34,34 -135,0 -34,-34" fill={ds.accent} transform={`rotate(${frame * 1.4}) scale(${0.92 + Math.sin(frame * 0.18) * 0.08})`} />
              {label && (
                <text x="0" y="238" textAnchor="middle" fill={ink} fontFamily={KIT_FONT_UI} fontSize="48" fontWeight="900">{label}</text>
              )}
            </g>
          )}

          {/* OPTIONAL AI CUSTOM SHAPES OVERLAY */}
          {(shapes || []).slice(0, 6).map((sh, i) => {
            const sx = sh.x ?? 340;
            const sy = sh.y ?? 270;
            const col = hexOr(sh.color, i % 2 === 0 ? ds.accent : ds.accent2);
            const rot = sh.anim === "spin" ? frame * (sh.speed || 3) : sh.anim === "swing" ? Math.sin(frame * 0.1) * 12 : 0;
            if (sh.kind === "ring" || sh.kind === "circle") {
              return <circle key={i} cx={sx} cy={sy} r={sh.r || 60} fill={sh.kind === "circle" ? col : "none"} stroke={col} strokeWidth={6} opacity={0.85} />;
            }
            if (sh.kind === "path" && sh.d) {
              return <path key={i} d={sh.d} fill="none" stroke={col} strokeWidth={7} strokeLinecap="round" transform={`rotate(${rot} ${sx} ${sy})`} />;
            }
            if (sh.kind === "text" && sh.label) {
              return <text key={i} x={sx} y={sy} textAnchor="middle" fill={col} fontFamily={fHead} fontSize={sh.r || 42} fontWeight="900">{sh.label}</text>;
            }
            return null;
          })}
        </svg>

        {subtext && (
          <div style={{ fontFamily: kitFont(lang), fontSize: 34, fontWeight: 700, color: ds.isDark ? "#CBD5E1" : "#334155", maxWidth: 880, lineHeight: 1.38 }}>
            {subtext}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ============================================================================
 * DYNAMIC CAPTION BAR — 5 Distinct Modern Subtitle Aesthetics Chosen Per Video!
 * ============================================================================ */
export const DynamicCaptionBar: React.FC<{
  words: KitWord[];
  lang: string;
  ds: Required<AIDesignSystem>;
}> = ({ words, lang, ds }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  if (!words || words.length === 0) return null;

  const phrases: KitWord[][] = [];
  let buf: KitWord[] = [];
  for (const w of words) {
    buf.push(w);
    const endP = /[.,!?;:।]$/.test(w.disp || "");
    if (buf.length >= 4 || (endP && buf.length >= 2)) {
      phrases.push(buf);
      buf = [];
    }
  }
  if (buf.length) phrases.push(buf);

  const activePhrase = phrases.find((p) => t >= p[0].start - 0.05 && t <= p[p.length - 1].end + 0.16);
  if (!activePhrase) return null;

  const cStyle = ds.captionStyle;
  const isSi = lang === "si";
  const fontFam = cStyle === "minimal_serif" && lang === "en" ? "Georgia, serif" : kitFont(lang);
  const fSize = isSi ? 42 : 46;

  return (
    <div style={{ position: "absolute", left: 44, right: 44, bottom: 195, display: "flex", justifyContent: "center", pointerEvents: "none", zIndex: 40 }}>
      <div
        style={{
          display: "inline-flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "8px 12px",
          padding: cStyle === "bold_stroke" ? "10px 18px" : "16px 28px",
          borderRadius: cStyle === "highlight_strip" ? 12 : cStyle === "minimal_serif" ? 8 : 26,
          backgroundColor:
            cStyle === "bold_stroke"
              ? "transparent"
              : cStyle === "minimal_serif"
              ? "rgba(12,12,14,0.82)"
              : cStyle === "neon_pill"
              ? "rgba(7,11,18,0.92)"
              : "rgba(9,13,22,0.86)",
          border:
            cStyle === "neon_pill"
              ? `3px solid ${ds.accent}`
              : cStyle === "highlight_strip"
              ? `2px solid rgba(255,255,255,0.18)`
              : "none",
          borderBottom: cStyle === "minimal_serif" ? `4px solid ${ds.accent}` : undefined,
          boxShadow: cStyle === "bold_stroke" ? "none" : "0 14px 38px rgba(0,0,0,0.48)",
          maxWidth: 960,
        }}
      >
        {activePhrase.map((w, wi) => {
          const isAct = t >= w.start - 0.04 && t <= w.end + 0.08;
          return (
            <span
              key={wi}
              style={{
                fontFamily: fontFam,
                fontSize: fSize,
                fontWeight: 900,
                lineHeight: 1.28,
                padding: isAct && cStyle === "highlight_strip" ? "2px 12px" : "0 2px",
                borderRadius: 10,
                backgroundColor: isAct && cStyle === "highlight_strip" ? ds.accent : "transparent",
                color: isAct ? (cStyle === "highlight_strip" ? inkOnColor(ds.accent) : ds.accent) : "#FFFFFF",
                textShadow: cStyle === "bold_stroke" ? "0 4px 14px rgba(0,0,0,0.98), 0 0 6px rgba(0,0,0,0.98)" : "0 2px 8px rgba(0,0,0,0.5)",
                transform: isAct ? "scale(1.06)" : "scale(1)",
              }}
            >
              {w.disp}
            </span>
          );
        })}
      </div>
    </div>
  );
};

/* ============================================================================
 * DYNAMIC OUTRO SHOT — 6 Distinct Zero-Repeat Brand Closings!
 * ============================================================================ */
export const DynamicOutroShot: React.FC<{
  outroPill?: string;
  outroHandle?: string;
  outroSub?: string;
  ds: Required<AIDesignSystem>;
  lang: string;
}> = ({ outroPill, outroHandle, outroSub, ds, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 190 } });
  const fHead = dsHeadlineFont(ds, lang);
  const handle = outroHandle || "@GigniloBot • Link in Bio";
  const sub = outroSub || "24/7 Remote Jobs • Freelance Tasks • Bounties";
  const pill = outroPill || "NEVER PAY TO APPLY";
  const style = ds.outroStyle;

  if (style === "editorial_signature") {
    return (
      <AbsoluteFill>
        <DynamicBackdrop ds={{ ...ds, surface: "luxury_paper" }} forceDark={false} />
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "120px 72px 260px", textAlign: "center", gap: 28 }}>
          <div style={{ fontFamily: "Georgia, serif", fontStyle: "italic", fontSize: 38, color: "#8C6D32", letterSpacing: 2, opacity: sp }}>
            — GIGNILO —
          </div>
          <div style={{ fontFamily: fHead, fontSize: 66, fontWeight: 900, color: "#141414", transform: `scale(${interpolate(sp, [0, 1], [0.88, 1])})` }}>
            {handle}
          </div>
          <div style={{ width: 220, height: 4, backgroundColor: ds.accent }} />
          <div style={{ fontFamily: kitFont(lang), fontSize: 34, fontWeight: 700, color: "#334155", maxWidth: 840 }}>{sub}</div>
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 800, color: ds.danger, letterSpacing: 2 }}>{pill}</div>
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }

  if (style === "swiss_poster") {
    return (
      <AbsoluteFill style={{ backgroundColor: ds.accent }}>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "120px 64px 260px", textAlign: "center", gap: 30 }}>
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 132, fontWeight: 900, color: inkOnColor(ds.accent), letterSpacing: -4, lineHeight: 0.95 }}>
            GIGNILO
          </div>
          <div style={{ backgroundColor: "#0A0D12", color: "#FFFFFF", padding: "22px 44px", borderRadius: 14, fontFamily: KIT_FONT_UI, fontSize: 46, fontWeight: 900, transform: `scale(${sp})` }}>
            {handle}
          </div>
          <div style={{ fontFamily: kitFont(lang), fontSize: 34, fontWeight: 800, color: inkOnColor(ds.accent), maxWidth: 860 }}>{sub}</div>
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 26, fontWeight: 900, color: inkOnColor(ds.accent), opacity: 0.8 }}>{pill}</div>
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }

  if (style === "gallery_curtain") {
    return (
      <CurtainSplitShot badge="JOIN FREE 24/7" headline={handle} subtext={`${sub} • ${pill}`} ds={ds} lang={lang} />
    );
  }

  if (style === "retro_tv_off") {
    return (
      <RetroCrtTvShot badge="GIGNILO • 24/7" headline={handle} subtext={`${sub} (${pill})`} ds={ds} lang={lang} />
    );
  }

  // minimal_type / card_cta
  return (
    <AbsoluteFill>
      <DynamicBackdrop ds={ds} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "120px 64px 260px", textAlign: "center", gap: 28 }}>
        <div
          style={{
            width: "100%",
            maxWidth: 880,
            padding: "54px 44px",
            borderRadius: 32,
            backgroundColor: ds.cardBg,
            border: `4px solid ${ds.accent}`,
            boxShadow: "0 36px 84px rgba(0,0,0,0.45)",
            transform: `scale(${interpolate(sp, [0, 1], [0.85, 1])})`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 24,
          }}
        >
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900, color: ds.accent, letterSpacing: 4 }}>GIGNILO NETWORK</div>
          <div style={{ fontFamily: fHead, fontSize: 56, fontWeight: 900, color: ds.ink, lineHeight: 1.15 }}>{handle}</div>
          <div style={{ fontFamily: kitFont(lang), fontSize: 32, fontWeight: 700, color: ds.isDark ? "#CBD5E1" : "#475569", lineHeight: 1.4 }}>{sub}</div>
          <div style={{ padding: "10px 26px", borderRadius: 999, backgroundColor: `${ds.danger}22`, border: `2px solid ${ds.danger}`, color: ds.danger, fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900 }}>
            {pill}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
