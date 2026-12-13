import React from "react";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadSinhala } from "@remotion/google-fonts/NotoSansSinhala";
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { VectorIcon } from "../components/VectorIcons";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";
import { getTheme, type StyleArchetypeId, type StyleTheme } from "./styles";

const { fontFamily: interFont } = loadInter("normal", { weights: ["600", "700", "800", "900"], subsets: ["latin"] });
const { fontFamily: notoSi } = loadSinhala("normal", { weights: ["500", "600", "700", "800"], subsets: ["sinhala"] });

export const KIT_FONT_UI = `${interFont}, ${notoSi}, sans-serif`;
export const KIT_FONT_SI = `${notoSi}, ${interFont}, sans-serif`;
export const KIT_FONT_SERIF = `Georgia, "Times New Roman", ${notoSi}, serif`;

export function kitFont(lang: string, useSerif = false): string {
  if (lang === "si") return KIT_FONT_SI;
  return useSerif ? KIT_FONT_SERIF : KIT_FONT_UI;
}

/**
 * Continuous Living Camera Motion Wrapper:
 * Prevents any shot from ever sitting dead/frozen by applying a smooth 1.00 -> 1.06 (or 1.06 -> 1.00) push/pull drift.
 */
export const CameraDrift: React.FC<{
  seed?: number;
  children: React.ReactNode;
}> = ({ seed = 1, children }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 1], { extrapolateRight: "clamp" });
  const sc = seed % 2 === 0 ? interpolate(p, [0, 1], [1.0, 1.055]) : interpolate(p, [0, 1], [1.055, 1.0]);
  const tx = seed % 3 === 0 ? interpolate(p, [0, 1], [-8, 8]) : interpolate(p, [0, 1], [6, -6]);
  return (
    <AbsoluteFill style={{ transform: `scale(${sc}) translateX(${tx}px)`, willChange: "transform" }}>
      {children}
    </AbsoluteFill>
  );
};

export interface KitWord {
  disp: string;
  act?: number;
  start: number;
  end: number;
}

// ==============================================================================
// 1. STAGE SURFACE & VIEWFINDER CHROME (Exact video_2.mp4 Editorial Polish!)
// ==============================================================================
export const StageSurface: React.FC<{
  theme: StyleTheme;
  mode?: "light" | "dark" | "alert";
  bgWord?: string;
}> = ({ theme, mode, bgWord }) => {
  const frame = useCurrentFrame();
  const effectiveMode = mode || theme.defaultMode;
  const bg = effectiveMode === "dark" ? theme.darkBg : effectiveMode === "alert" ? theme.alertBg : theme.lightBg;
  const isDark = effectiveMode === "dark" || (effectiveMode === "alert" && (theme.id === "cinema_documentary" || theme.id === "dark_tech_3d"));
  const lineCol = isDark ? "rgba(255,255,255,0.06)" : "rgba(17,19,23,0.065)";
  const step = theme.gridStep || 52;
  const drift = (frame * 0.45) % step;
  const wmShift = interpolate(frame, [0, 90], [45, -75]);
  const scanY = interpolate((frame * 9) % 1920, [0, 1920], [160, 1680]);

  return (
    <AbsoluteFill style={{ backgroundColor: bg, overflow: "hidden" }}>
      {theme.gridKind !== "none" && (
        <AbsoluteFill
          style={{
            backgroundImage:
              theme.gridKind === "dot"
                ? `radial-gradient(${lineCol} 2.2px, transparent 2.2px)`
                : `linear-gradient(to right, ${lineCol} 1.5px, transparent 1.5px), linear-gradient(to bottom, ${lineCol} 1.5px, transparent 1.5px)`,
            backgroundSize: `${step}px ${step}px`,
            backgroundPosition: `${drift}px ${drift * 0.5}px`,
          }}
        />
      )}
      {theme.id === "swiss_kinetic" && (
        <>
          <div style={{ position: "absolute", top: 220, right: -140, width: 520, height: 520, borderRadius: "50%", background: `radial-gradient(circle, ${theme.accent}33 0%, transparent 68%)`, pointerEvents: "none" }} />
          <div style={{ position: "absolute", bottom: 280, left: -160, width: 460, height: 460, borderRadius: "50%", border: `3px solid ${theme.accent}44`, pointerEvents: "none" }} />
        </>
      )}
      {theme.id === "dark_tech_3d" && (
        <>
          <div style={{ position: "absolute", top: -120, left: -120, width: 560, height: 560, borderRadius: "50%", background: `radial-gradient(circle, ${theme.accent2}26 0%, transparent 70%)`, pointerEvents: "none" }} />
          <div style={{ position: "absolute", bottom: 180, right: -120, width: 520, height: 520, borderRadius: "50%", background: `radial-gradient(circle, ${theme.accent}24 0%, transparent 70%)`, pointerEvents: "none" }} />
        </>
      )}
      {theme.id === "archival_dossier" && (
        <>
          <div style={{ position: "absolute", left: 0, right: 0, top: scanY, height: 4, backgroundColor: `${theme.danger}66`, boxShadow: `0 0 18px ${theme.danger}88`, pointerEvents: "none" }} />
          <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 45%, transparent 45%, rgba(65,45,25,0.12) 100%)", pointerEvents: "none" }} />
        </>
      )}
      {bgWord && (
        <div
          style={{
            position: "absolute",
            top: 155,
            left: -80,
            fontFamily: theme.useSerifDisplay ? KIT_FONT_SERIF : KIT_FONT_UI,
            fontSize: 210,
            fontWeight: 900,
            color: isDark ? "rgba(255,255,255,0.048)" : "rgba(17,19,23,0.055)",
            whiteSpace: "nowrap",
            transform: `translateX(${wmShift}px)`,
            letterSpacing: theme.useSerifDisplay ? 2 : -4,
            pointerEvents: "none",
          }}
        >
          {bgWord.toUpperCase()}
        </div>
      )}
      {theme.id === "royal_collage" && (
        <>
          <svg viewBox="0 0 300 300" style={{ position: "absolute", top: -20, right: -20, width: 270, height: 270, opacity: 0.9, pointerEvents: "none" }}>
            <polygon points="300,0 130,30 230,90 150,150 260,170 220,280 300,220" fill={isDark ? theme.accent : "#2E1065"} />
          </svg>
          <svg viewBox="0 0 220 220" style={{ position: "absolute", bottom: 140, left: -40, width: 210, height: 210, opacity: 0.75, pointerEvents: "none" }}>
            <circle cx="110" cy="110" r="88" fill="none" stroke={theme.accent} strokeWidth="14" strokeDasharray="24 14" />
          </svg>
        </>
      )}
      {theme.id === "cursor_blueprint" && (
        <>
          <div style={{ position: "absolute", top: -110, left: -90, width: 260, height: 260, borderRadius: "42% 58% 60% 40%", background: "radial-gradient(circle at 35% 35%, #3F3F46, #111113 72%)", opacity: isDark ? 0.32 : 0.85, pointerEvents: "none" }} />
          <div style={{ position: "absolute", bottom: -110, right: -80, width: 280, height: 280, borderRadius: "55% 45% 40% 60%", background: "radial-gradient(circle at 30% 30%, #3F3F46, #111113 72%)", opacity: isDark ? 0.32 : 0.85, pointerEvents: "none" }} />
        </>
      )}
      {theme.id === "cinema_documentary" && (
        <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at 50% 36%, ${theme.accent}20 0%, transparent 65%)`, pointerEvents: "none" }} />
      )}
    </AbsoluteFill>
  );
};

export const ViewfinderOverlay: React.FC<{
  theme: StyleTheme;
  isDark?: boolean;
  topRight?: string;
  bottomLeft?: string;
  footer?: string;
  showFooter?: boolean;
}> = ({ theme, isDark = false, topRight = "GIGNILO", bottomLeft = "SCREENED NETWORK", footer, showFooter = false }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const progress = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 100], { extrapolateRight: "clamp" });
  const brk = isDark ? "rgba(255,255,255,0.28)" : "rgba(17,19,23,0.24)";
  const lbl = isDark ? "rgba(255,255,255,0.46)" : "rgba(17,19,23,0.44)";

  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 60 }}>
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 6, background: "rgba(0,0,0,0.18)" }}>
        <div style={{ height: "100%", width: `${progress}%`, background: ensureVividAccent(theme.accent) }} />
      </div>
      {theme.showViewfinder && (
        <>
          <div style={{ position: "absolute", top: 68, left: 46, width: 32, height: 32, borderTop: `3px solid ${brk}`, borderLeft: `3px solid ${brk}` }} />
          <div style={{ position: "absolute", top: 68, right: 46, width: 32, height: 32, borderTop: `3px solid ${brk}`, borderRight: `3px solid ${brk}` }} />
          <div style={{ position: "absolute", bottom: 112, left: 46, width: 32, height: 32, borderBottom: `3px solid ${brk}`, borderLeft: `3px solid ${brk}` }} />
          <div style={{ position: "absolute", bottom: 112, right: 46, width: 32, height: 32, borderBottom: `3px solid ${brk}`, borderRight: `3px solid ${brk}` }} />
          <div style={{ position: "absolute", top: 76, right: 90, fontFamily: KIT_FONT_UI, fontSize: 18, fontWeight: 800, letterSpacing: 1.6, color: lbl }}>{topRight}</div>
          <div style={{ position: "absolute", bottom: 120, left: 90, fontFamily: KIT_FONT_UI, fontSize: 17, fontWeight: 700, letterSpacing: 1.4, color: lbl }}>{bottomLeft}</div>
        </>
      )}
      {showFooter && footer && (
        <div style={{ position: "absolute", bottom: 38, left: 48, right: 48, display: "flex", justifyContent: "center" }}>
          <div style={{ backgroundColor: "#111622", border: "1.5px solid rgba(255,255,255,0.18)", color: "#E2E8F0", padding: "10px 26px", borderRadius: 999, fontFamily: KIT_FONT_UI, fontSize: 20, fontWeight: 700 }}>
            {footer}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ==============================================================================
// 2. FAST SNAPPY TRANSITIONS (ZERO BLACK FLASHES!)
// ==============================================================================
export type CutTransitionType = "hard" | "whip-left" | "whip-right" | "whip-up" | "zoom-punch" | "flash";

export const CutTransition: React.FC<{ type?: CutTransitionType; children: React.ReactNode }> = ({
  type = "whip-left",
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const blur = interpolate(frame, [0, 4], [7, 0], { extrapolateRight: "clamp" });
  const bf = blur > 0.4 ? `blur(${blur}px)` : "none";

  if (type === "whip-left") {
    const sp = spring({ frame, fps, config: { damping: 15, stiffness: 380, mass: 0.4 } });
    return <AbsoluteFill style={{ transform: `translateX(${interpolate(sp, [0, 1], [1080, 0])}px)`, filter: bf }}>{children}</AbsoluteFill>;
  }
  if (type === "whip-right") {
    const sp = spring({ frame, fps, config: { damping: 15, stiffness: 380, mass: 0.4 } });
    return <AbsoluteFill style={{ transform: `translateX(${interpolate(sp, [0, 1], [-1080, 0])}px)`, filter: bf }}>{children}</AbsoluteFill>;
  }
  if (type === "whip-up") {
    const sp = spring({ frame, fps, config: { damping: 15, stiffness: 370, mass: 0.4 } });
    return <AbsoluteFill style={{ transform: `translateY(${interpolate(sp, [0, 1], [1150, 0])}px)`, filter: bf }}>{children}</AbsoluteFill>;
  }
  if (type === "zoom-punch") {
    const sp = spring({ frame, fps, config: { damping: 13, stiffness: 340, mass: 0.42 } });
    return <AbsoluteFill style={{ transform: `scale(${interpolate(sp, [0, 1], [1.2, 1])})`, filter: bf }}>{children}</AbsoluteFill>;
  }
  if (type === "flash") {
    const fl = interpolate(frame, [0, 2, 6], [0.85, 0.38, 0], { extrapolateRight: "clamp" });
    return (
      <AbsoluteFill>
        {children}
        {fl > 0.01 && <AbsoluteFill style={{ backgroundColor: "#FFFFFF", opacity: fl, pointerEvents: "none" }} />}
      </AbsoluteFill>
    );
  }
  return <AbsoluteFill>{children}</AbsoluteFill>;
};

// ==============================================================================
// 3. TACTILE PRO BUILDING BLOCKS (Exact video_2.mp4 Craft + Real B-Roll + 2D Art!)
// ==============================================================================
export const TactileCard: React.FC<{
  tilt?: number;
  bg?: string;
  borderColor?: string;
  shadowColor?: string;
  shadowOffset?: number;
  radius?: number;
  padding?: string | number;
  theme?: StyleTheme;
  children: React.ReactNode;
}> = ({
  tilt = -1.2,
  bg = "#FFFFFF",
  borderColor = "#111317",
  shadowColor = "#D4FF00",
  shadowOffset = 10,
  radius = 24,
  padding = "32px 34px",
  theme,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 260, mass: 0.5 } });
  const drift = interpolate(frame, [0, Math.max(1, durationInFrames)], [1.0, 1.035], { extrapolateRight: "clamp" });

  // Adapt card surface dynamically to the active Style Archetype so all 7 styles feel distinct!
  let effBg = bg;
  let effBorder = `3.5px solid ${borderColor}`;
  let effShadow = shadowOffset > 0 ? `${shadowOffset}px ${shadowOffset}px 0px ${shadowColor}, 0 24px 55px rgba(0,0,0,0.16)` : "0 28px 65px rgba(0,0,0,0.28)";
  let effTransform = `rotate(${tilt}deg) scale(${interpolate(sp, [0, 1], [0.86, 1]) * drift}) translateY(${interpolate(sp, [0, 1], [36, 0])}px)`;
  let effRadius = radius;

  if (theme) {
    effRadius = theme.cardRadius;
    if (theme.personality === "glass") {
      effBg = "rgba(12, 18, 30, 0.86)";
      effBorder = `1.5px solid ${ensureVividAccent(theme.accent)}77`;
      effShadow = "0 28px 70px rgba(0,0,0,0.52), inset 0 1px 0 rgba(255,255,255,0.12)";
      effTransform = `scale(${interpolate(sp, [0, 1], [0.92, 1]) * drift}) translateY(${interpolate(sp, [0, 1], [26, 0])}px)`;
    } else if (theme.personality === "tech3d") {
      effBg = "#111827";
      effBorder = `2px solid ${theme.accent2}88`;
      effShadow = `0 24px 60px ${theme.accent2}33, 0 0 28px ${theme.accent}22`;
      effTransform = `perspective(1100px) rotateY(${tilt >= 0 ? -4 : 4}deg) rotateX(2deg) scale(${interpolate(sp, [0, 1], [0.88, 1]) * drift})`;
    } else if (theme.personality === "swiss") {
      effBorder = `3px solid ${theme.accent}`;
      effShadow = "0 18px 42px rgba(0,0,0,0.14)";
      effTransform = `scale(${interpolate(sp, [0, 1], [0.92, 1]) * drift}) translateY(${interpolate(sp, [0, 1], [22, 0])}px)`;
    } else if (theme.personality === "blueprint") {
      effBorder = "3px dashed #111317";
      effShadow = `8px 8px 0px ${theme.accent}`;
    } else if (theme.personality === "archival") {
      effBg = "#FAF6EE";
      effBorder = "2.5px solid #1A1614";
      effShadow = `8px 8px 0px rgba(26,22,20,0.22)`;
    }
  }

  return (
    <div
      style={{
        width: "100%",
        boxSizing: "border-box",
        backgroundColor: effBg,
        border: effBorder,
        borderRadius: effRadius,
        padding,
        boxShadow: effShadow,
        transform: effTransform,
        opacity: interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
      }}
    >
      {children}
    </div>
  );
};

export const SplitImpactBg: React.FC<{
  leftColor: string;
  rightColor?: string;
}> = ({ leftColor, rightColor = "#F1EFEA" }) => {
  const frame = useCurrentFrame();
  const w = interpolate(frame, [0, 9], [0, 50], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill style={{ flexDirection: "row", display: "flex" }}>
      <div style={{ width: `${w}%`, height: "100%", backgroundColor: leftColor }} />
      <div
        style={{
          flex: 1,
          height: "100%",
          backgroundColor: rightColor,
          backgroundImage: "linear-gradient(to right, rgba(17,19,23,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(17,19,23,0.06) 1px, transparent 1px)",
          backgroundSize: "52px 52px",
        }}
      />
    </AbsoluteFill>
  );
};

export const FullBleedBroll: React.FC<{
  file?: string;
  kind?: "video" | "image";
  darkness?: number;
  seed?: number;
}> = ({ file, kind = "video", darkness = 0.46, seed = 1 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 1], { extrapolateRight: "clamp" });
  const sc = seed % 2 === 0 ? interpolate(p, [0, 1], [1.02, 1.12]) : interpolate(p, [0, 1], [1.12, 1.02]);

  return (
    <AbsoluteFill style={{ backgroundColor: "#090D14", overflow: "hidden" }}>
      {file && kind === "video" ? (
        <OffthreadVideo src={staticFile(`cache/${file}`)} startFrom={12} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${sc})` }} />
      ) : file && kind === "image" ? (
        <Img src={staticFile(`cache/${file}`)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${sc})` }} />
      ) : null}
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(9,13,20,${darkness * 0.7}) 0%, rgba(9,13,20,${darkness * 0.35}) 42%, rgba(9,13,20,${Math.min(0.92, darkness + 0.36)}) 100%)` }} />
    </AbsoluteFill>
  );
};

export const FramedMedia: React.FC<{
  file?: string;
  kind?: "video" | "image";
  height?: number;
  badge?: string;
  accent?: string;
}> = ({ file, kind = "image", height = 500, badge, accent = "#D4FF00" }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const zoom = interpolate(frame, [0, Math.max(1, durationInFrames)], [1.02, 1.09], { extrapolateRight: "clamp" });

  return (
    <div style={{ width: "100%", height, borderRadius: 20, overflow: "hidden", position: "relative", backgroundColor: "#111622" }}>
      {file && kind === "video" ? (
        <OffthreadVideo src={staticFile(`cache/${file}`)} startFrom={12} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
      ) : file && kind === "image" ? (
        <Img src={staticFile(`cache/${file}`)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
      ) : (
        <div style={{ width: "100%", height: "100%", background: "linear-gradient(135deg, #131B2E, #0B101B)" }} />
      )}
      {badge && (
        <div style={{ position: "absolute", top: 18, left: 18, backgroundColor: "rgba(11,15,23,0.9)", border: `2px solid ${accent}`, color: "#FFFFFF", padding: "8px 18px", borderRadius: 10, fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 800 }}>
          {badge}
        </div>
      )}
    </div>
  );
};

export const KineticWords: React.FC<{
  text: string;
  highlight?: string;
  size?: number;
  color?: string;
  hlBg?: string;
  hlFg?: string;
  lang?: string;
  align?: "left" | "center";
}> = ({ text, highlight, size = 68, color = "#111317", hlBg = "#D4FF00", hlFg = "#111317", lang = "si", align = "left" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isSi = lang === "si";
  const words = (text || "").trim().split(/\s+/).filter(Boolean);
  const hlLower = (highlight || "").trim().toLowerCase();
  const hlTokens = hlLower.split(/\s+/).filter((t) => t.length >= 2);

  return (
    <div
      style={{
        width: "100%",
        boxSizing: "border-box",
        display: "flex",
        flexWrap: "wrap",
        justifyContent: align === "center" ? "center" : "flex-start",
        alignItems: "baseline",
        columnGap: 14,
        rowGap: isSi ? 12 : 8,
        fontFamily: kitFont(lang),
        letterSpacing: isSi ? 0 : "-0.02em",
        lineHeight: isSi ? 1.32 : 1.08,
      }}
    >
      {words.map((w, i) => {
        const delay = Math.min(12, i * 2);
        const fL = Math.max(0, frame - delay);
        const sp = spring({ frame: fL, fps, config: { damping: 12, stiffness: 320, mass: 0.42 } });
        const wClean = w.toLowerCase().replace(/[.,!?;:"'()]/g, "");
        const isHl = Boolean(wClean.length >= 2 && hlLower && (wClean === hlLower || (hlLower.length >= 3 && wClean.includes(hlLower)) || hlTokens.includes(wClean)));
        const sweep = interpolate(fL - 1, [0, 8], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              position: "relative",
              fontSize: isHl ? Math.round(size * 1.1) : size,
              fontWeight: isSi ? 700 : 900,
              color: isHl ? hlFg : color,
              padding: isHl ? "2px 14px" : "0 2px",
              borderRadius: 10,
              transform: `translateY(${interpolate(sp, [0, 1], [28, 0])}px) scale(${interpolate(sp, [0, 1], [0.8, 1])})`,
              opacity: interpolate(sp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
              overflow: "hidden",
              maxWidth: "100%",
            }}
          >
            {isHl && <span style={{ position: "absolute", inset: 0, width: `${sweep}%`, backgroundColor: hlBg, borderRadius: 10, zIndex: -1 }} />}
            {w}
          </span>
        );
      })}
    </div>
  );
};

export const StickerSlam: React.FC<{
  text: string;
  subtext?: string;
  bg?: string;
  fg?: string;
  subBg?: string;
  subFg?: string;
  lang?: string;
}> = ({ text, subtext, bg = "#E11D48", fg = "#FFFFFF", subBg = "#D4FF00", subFg = "#111317", lang = "si" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 11, stiffness: 290, mass: 0.45 } });
  const isSi = lang === "si";

  return (
    <div style={{ width: "100%", display: "flex", flexDirection: "column", alignItems: "center", gap: 20, fontFamily: kitFont(lang) }}>
      <div
        style={{
          backgroundColor: bg,
          color: fg,
          border: "4px solid #111317",
          boxShadow: "10px 10px 0px #111317",
          borderRadius: 20,
          padding: "26px 44px",
          fontSize: isSi ? 64 : 78,
          fontWeight: isSi ? 700 : 900,
          lineHeight: isSi ? 1.34 : 1.06,
          letterSpacing: isSi ? 0 : "-0.02em",
          textAlign: "center",
          maxWidth: "100%",
          boxSizing: "border-box",
          transform: `rotate(-3deg) scale(${interpolate(sp, [0, 1], [1.35, 1])})`,
        }}
      >
        {text}
      </div>
      {subtext && (
        <div
          style={{
            backgroundColor: subBg,
            color: subFg,
            border: "3.5px solid #111317",
            boxShadow: "7px 7px 0px #111317",
            borderRadius: 14,
            padding: "14px 30px",
            fontSize: isSi ? 38 : 42,
            fontWeight: isSi ? 700 : 900,
            lineHeight: isSi ? 1.34 : 1.18,
            letterSpacing: isSi ? 0 : undefined,
            textAlign: "center",
            maxWidth: "100%",
            boxSizing: "border-box",
            transform: `rotate(1.5deg) translateY(${interpolate(sp, [0, 1], [34, 0])}px)`,
          }}
        >
          {subtext}
        </div>
      )}
    </div>
  );
};

export const BrowserCard: React.FC<{
  url: string;
  status: "scam" | "official";
  title: string;
  body: string;
  lang?: string;
}> = ({ url, status, title, body, lang = "si" }) => {
  const isOfficial = status === "official";
  const accent = isOfficial ? "#16A34A" : "#E11D48";
  const isSi = lang === "si";

  return (
    <TactileCard tilt={isOfficial ? 0.8 : -1.2} bg="#FFFFFF" shadowColor={isOfficial ? "#D4FF00" : "#E11D48"} padding={0}>
      <div style={{ backgroundColor: "#141923", padding: "16px 24px", borderTopLeftRadius: 20, borderTopRightRadius: 20, display: "flex", alignItems: "center", gap: 14 }}>
        <div style={{ display: "flex", gap: 8 }}>
          <span style={{ width: 14, height: 14, borderRadius: "50%", backgroundColor: "#EF4444" }} />
          <span style={{ width: 14, height: 14, borderRadius: "50%", backgroundColor: "#FACC15" }} />
          <span style={{ width: 14, height: 14, borderRadius: "50%", backgroundColor: "#22C55E" }} />
        </div>
        <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 700, color: isOfficial ? "#D4FF00" : "#FDA4AF", overflowWrap: "anywhere" }}>
          {url}
        </div>
      </div>
      <div style={{ padding: "30px 32px", fontFamily: kitFont(lang) }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 16, marginBottom: 14 }}>
          <div style={{ fontSize: isSi ? 38 : 40, fontWeight: isSi ? 700 : 800, color: "#111317", lineHeight: isSi ? 1.34 : 1.24, letterSpacing: isSi ? 0 : undefined }}>{title}</div>
          <div style={{ width: 48, height: 48, borderRadius: "50%", backgroundColor: accent, color: "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 28, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
            {isOfficial ? "✓" : "✕"}
          </div>
        </div>
        <div style={{ fontSize: isSi ? 32 : 34, fontWeight: 600, color: "#334155", lineHeight: isSi ? 1.42 : 1.34, letterSpacing: isSi ? 0 : undefined }}>{body}</div>
      </div>
    </TactileCard>
  );
};

export const TelegramCard: React.FC<{
  handle?: string;
  subtitle?: string;
  feature1Title: string;
  feature1Body: string;
  feature2Title?: string;
  feature2Body?: string;
  accent?: string;
  lang?: string;
  focusStep?: 1 | 2;
}> = ({
  handle = "@GigniloBot",
  subtitle = "Telegram Channels + WhatsApp + Bot",
  feature1Title,
  feature1Body,
  feature2Title,
  feature2Body,
  accent = "#D4FF00",
  lang = "si",
  focusStep,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isSi = lang === "si";
  const accInk = inkOnColor(accent);
  // Staggered internal animations: step 1 pops immediately, step 2 lights up after 12 frames!
  const step1Sp = spring({ frame, fps, config: { damping: 13, stiffness: 280 } });
  const step2Sp = spring({ frame: Math.max(0, frame - 12), fps, config: { damping: 13, stiffness: 280 } });
  const step2Active = focusStep === 2 || (focusStep !== 1 && frame >= 18);

  return (
    <TactileCard tilt={0} bg="#FFFFFF" shadowColor={accent} padding="34px 32px">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24, paddingBottom: 18, borderBottom: "2px solid #E2E8F0" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <div style={{ width: 56, height: 56, borderRadius: 14, backgroundColor: "#111317", color: accent, fontFamily: KIT_FONT_UI, fontSize: 34, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
          <div>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 32, fontWeight: 900, color: "#111317" }}>{handle}</div>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 700, color: "#64748B" }}>{subtitle}</div>
          </div>
        </div>
        <div style={{ display: "flex", gap: 10 }}>
          <VectorIcon kind="bot" size={34} color="#0284C7" />
          <VectorIcon kind="whatsapp" size={34} color="#16A34A" />
        </div>
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 18, fontFamily: kitFont(lang) }}>
        <div
          style={{
            backgroundColor: step2Active ? "#F8FAFC" : accent,
            color: step2Active ? "#111317" : accInk,
            border: step2Active ? "2.5px solid #CBD5E1" : "2.5px solid #111317",
            borderRadius: 18,
            padding: "22px 24px",
            transform: `translateY(${interpolate(step1Sp, [0, 1], [24, 0])}px) scale(${step2Active ? 0.985 : 1.01})`,
            opacity: interpolate(step1Sp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
          }}
        >
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 20, fontWeight: 800, opacity: 0.78, marginBottom: 6 }}>{feature1Title}</div>
          <div style={{ fontSize: isSi ? 34 : 36, fontWeight: isSi ? 700 : 800, lineHeight: isSi ? 1.38 : 1.28, letterSpacing: isSi ? 0 : undefined }}>{feature1Body}</div>
        </div>
        {feature2Title && feature2Body && (
          <div
            style={{
              backgroundColor: step2Active ? accent : "#F8FAFC",
              color: step2Active ? accInk : "#111317",
              border: step2Active ? "2.5px solid #111317" : "2.5px solid #CBD5E1",
              borderRadius: 18,
              padding: "22px 24px",
              transform: `translateY(${interpolate(step2Sp, [0, 1], [28, 0])}px) scale(${step2Active ? 1.01 : 0.985})`,
              opacity: interpolate(step2Sp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 20, fontWeight: 800, opacity: 0.78, marginBottom: 6 }}>{feature2Title}</div>
            <div style={{ fontSize: isSi ? 34 : 36, fontWeight: isSi ? 700 : 800, lineHeight: isSi ? 1.38 : 1.28, letterSpacing: isSi ? 0 : undefined }}>{feature2Body}</div>
          </div>
        )}
      </div>
    </TactileCard>
  );
};

// ==============================================================================
// 4. STYLE-SPECIFIC ARCHETYPE CARDS (7 Distinct Broadcast Visual Worlds!)
// ==============================================================================
export const GlassDossier: React.FC<{
  kicker?: string;
  accent?: string;
  children: React.ReactNode;
}> = ({ kicker, accent = "#FACC15", children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 250, mass: 0.5 } });
  const vivid = ensureVividAccent(accent, "#FACC15");

  return (
    <div
      style={{
        width: "100%",
        boxSizing: "border-box",
        backgroundColor: "rgba(11, 16, 26, 0.82)",
        border: `2px solid ${vivid}88`,
        borderRadius: 24,
        padding: "32px 34px",
        backdropFilter: "blur(14px)",
        boxShadow: `0 24px 64px rgba(0,0,0,0.46), inset 0 1px 0 rgba(255,255,255,0.12)`,
        transform: `translateY(${interpolate(sp, [0, 1], [28, 0])}px) scale(${interpolate(sp, [0, 1], [0.94, 1])})`,
        opacity: interpolate(sp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
      }}
    >
      {kicker && (
        <div style={{ fontFamily: KIT_FONT_UI, fontSize: 20, fontWeight: 900, color: vivid, letterSpacing: 1.6, marginBottom: 14 }}>
          {kicker}
        </div>
      )}
      {children}
    </div>
  );
};

export const ArchivalCutout: React.FC<{
  file?: string;
  kind?: "video" | "image";
  caption?: string;
  accent?: string;
  lang?: string;
}> = ({ file, kind = "image", caption, accent = "#FDE047", lang = "si" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 240 } });
  const isSi = lang === "si";
  const sweep = interpolate(frame, [6, 22], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <div
      style={{
        width: "100%",
        boxSizing: "border-box",
        backgroundColor: "#FAF6EE",
        border: "3px solid #1A1614",
        boxShadow: "12px 12px 0px #1A1614",
        borderRadius: 16,
        padding: "24px 24px 30px",
        position: "relative",
        transform: `rotate(-1.4deg) scale(${interpolate(sp, [0, 1], [0.9, 1])})`,
      }}
    >
      <div style={{ position: "absolute", top: -18, left: "42%", width: 130, height: 34, backgroundColor: "rgba(253,224,71,0.78)", border: "1.5px solid rgba(26,22,20,0.25)", transform: "rotate(-2deg)" }} />
      <FramedMedia file={file} kind={kind} height={460} accent={accent} />
      {caption && (
        <div style={{ marginTop: 22, fontFamily: kitFont(lang), fontSize: isSi ? 38 : 40, fontWeight: isSi ? 700 : 800, color: "#1A1614", lineHeight: isSi ? 1.38 : 1.24, letterSpacing: isSi ? 0 : undefined }}>
          <span style={{ background: `linear-gradient(90deg, ${accent} ${sweep}%, transparent ${sweep}%)`, padding: "2px 8px", borderRadius: 6 }}>
            {caption}
          </span>
        </div>
      )}
    </div>
  );
};

export const CursorHighlight: React.FC<{
  label: string;
  accent?: string;
  lang?: string;
}> = ({ label, accent = "#D4FF00", lang = "si" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isSi = lang === "si";
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 280 } });
  const cx = interpolate(frame, [4, 22], [720, 480], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cy = interpolate(frame, [4, 22], [220, 120], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const clickPulse = frame >= 22 && frame <= 28 ? 0.85 : 1;

  return (
    <div style={{ position: "relative", width: "100%", boxSizing: "border-box", border: "3px dashed #111317", borderRadius: 20, padding: "34px 36px", backgroundColor: "#FFFFFF", transform: `scale(${interpolate(sp, [0, 1], [0.92, 1])})` }}>
      {[
        { top: -7, left: -7 }, { top: -7, right: -7 },
        { bottom: -7, left: -7 }, { bottom: -7, right: -7 },
      ].map((pos, i) => (
        <div key={i} style={{ position: "absolute", ...pos, width: 14, height: 14, backgroundColor: accent, border: "2.5px solid #111317" }} />
      ))}
      <div style={{ fontFamily: kitFont(lang), fontSize: isSi ? 44 : 48, fontWeight: isSi ? 700 : 900, color: "#111317", lineHeight: isSi ? 1.36 : 1.18, letterSpacing: isSi ? 0 : "-0.02em", textAlign: "center" }}>
        {label}
      </div>
      <div style={{ position: "absolute", left: cx, top: cy, transform: `scale(${clickPulse})`, pointerEvents: "none" }}>
        <VectorIcon kind="cursor" size={52} />
      </div>
    </div>
  );
};

export const CautionTapeBanner: React.FC<{ text: string; bg?: string; fg?: string }> = ({
  text,
  bg = "#FACC15",
  fg = "#090D14",
}) => (
  <div
    style={{
      width: "110%",
      marginLeft: "-5%",
      backgroundColor: bg,
      color: fg,
      borderTop: "4px solid #090D14",
      borderBottom: "4px solid #090D14",
      padding: "14px 28px",
      fontFamily: KIT_FONT_UI,
      fontSize: 28,
      fontWeight: 900,
      letterSpacing: 2.4,
      textAlign: "center",
      transform: "rotate(-2.2deg)",
      boxShadow: "0 12px 30px rgba(0,0,0,0.35)",
    }}
  >
    {text.toUpperCase()}
  </div>
);

export const MosaicGrid: React.FC<{
  items: { title: string; badge?: string; file?: string; kind?: "video" | "image" }[];
  accent?: string;
  lang?: string;
}> = ({ items, accent = "#D4FF00", lang = "si" }) => {
  const isSi = lang === "si";
  return (
    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20, width: "100%", boxSizing: "border-box" }}>
      {items.slice(0, 4).map((it, idx) => (
        <div key={idx} style={{ backgroundColor: "#FFFFFF", border: "3px solid #141118", borderRadius: 20, overflow: "hidden", boxShadow: `7px 7px 0px ${accent}`, padding: 14 }}>
          {it.file ? (
            <FramedMedia file={it.file} kind={it.kind || "image"} height={210} badge={it.badge} accent={accent} />
          ) : (
            <div style={{ height: 150, borderRadius: 14, backgroundColor: idx % 2 === 0 ? "#3B0764" : "#141118", display: "flex", alignItems: "center", justifyContent: "center", padding: 14 }}>
              <span style={{ fontFamily: KIT_FONT_UI, fontSize: 26, fontWeight: 900, color: accent, textAlign: "center" }}>{it.badge || `0${idx + 1}`}</span>
            </div>
          )}
          <div style={{ marginTop: 12, fontFamily: kitFont(lang), fontSize: isSi ? 28 : 30, fontWeight: isSi ? 700 : 800, color: "#141118", lineHeight: isSi ? 1.34 : 1.2 }}>
            {it.title}
          </div>
        </div>
      ))}
    </div>
  );
};

// ==============================================================================
// 5. ZERO-OVERFLOW CENTERED CAPTION PILL (Fixes video_1.mp4 right-edge clipping 100%!)
// ==============================================================================
export const SafeCaptionBar: React.FC<{
  words: KitWord[];
  lang: string;
  accent?: string;
}> = ({ words, lang, accent = "#D4FF00" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const now = frame / fps;
  if (!words || words.length === 0) return null;

  const isSi = lang === "si";
  const maxChars = isSi ? 34 : 42;
  const chunks: KitWord[][] = [];
  let cur: KitWord[] = [];
  let curLen = 0;

  for (const w of words) {
    const wLen = w.disp.length + 1;
    if (cur.length >= 4 || (cur.length >= 2 && curLen + wLen > maxChars) || (cur.length > 0 && cur[cur.length - 1].act !== w.act)) {
      chunks.push(cur);
      cur = [w];
      curLen = wLen;
    } else {
      cur.push(w);
      curLen += wLen;
    }
  }
  if (cur.length > 0) chunks.push(cur);

  const active =
    chunks.find((ch) => now >= ch[0].start && now <= ch[ch.length - 1].end) ||
    chunks.find((ch) => now >= ch[0].start && now <= ch[ch.length - 1].end + 0.12);
  if (!active) return null;

  const litCol = ensureVividAccent(accent, "#D4FF00");

  return (
    <div
      style={{
        position: "absolute",
        bottom: 148,
        left: 52,
        right: 52,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 58,
        boxSizing: "border-box",
      }}
    >
      <div
        style={{
          backgroundColor: "rgba(10, 13, 20, 0.90)",
          border: "1.5px solid rgba(255,255,255,0.16)",
          borderRadius: 20,
          padding: "16px 26px",
          maxWidth: "100%",
          boxSizing: "border-box",
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "center",
          columnGap: 12,
          rowGap: 6,
          fontFamily: kitFont(lang),
          fontSize: isSi ? 42 : 44,
          fontWeight: isSi ? 700 : 800,
          lineHeight: isSi ? 1.36 : 1.24,
          letterSpacing: 0,
        }}
      >
        {active.map((w, idx) => {
          const lit = now >= w.start && now <= w.end + 0.1;
          return (
            <span key={idx} style={{ color: lit ? litCol : "#FFFFFF", overflowWrap: "break-word" }}>
              {w.disp}
            </span>
          );
        })}
      </div>
    </div>
  );
};
