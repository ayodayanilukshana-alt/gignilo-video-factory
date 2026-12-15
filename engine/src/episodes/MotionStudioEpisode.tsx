import React from "react";
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  CutTransition,
  KIT_FONT_UI,
  SafeCaptionBar,
  kitFont,
  type CutTransitionType,
  type KitWord,
} from "../kit/MotionKit";
import {
  resolveDynamicTheme,
  type AnimStyleId,
  type CustomStoryPalette,
  type FormatArchetypeId,
  type StyleTheme,
} from "../kit/styles";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";

export type StudioShotType =
  | "motion_photo_zoom"
  | "motion_frame_3d"
  | "motion_split_vs"
  | "motion_polaroid_drop"
  | "motion_filmstrip"
  | "motion_social_card"
  | "clean_brand_outro"
  | string;

export interface StudioShot {
  id: string;
  act: number;
  weight?: number;
  start_s?: number;
  end_s?: number;
  duration_s: number;
  type: StudioShotType;
  mode?: "light" | "dark" | "alert";
  transition?: CutTransitionType;
  sfx?: "boom" | "whoosh" | "pop" | "click" | "none";
  badge?: string;
  label?: string;
  headline?: string;
  entity_name?: string;
  shot_mood?: string;
  spoken_anchor?: string;
  spoken_line?: string;
  media_query?: string;
  media_kind?: "video" | "photo";
  media_file?: string;
  media_type?: "video" | "image";
  media_query_2?: string;
  media_file_2?: string;
  media_type_2?: "video" | "image";
  top_label?: string;
  bottom_label?: string;
  outro_pill?: string;
  outro_handle?: string;
  outro_sub?: string;
}

export interface MotionStudioProps {
  styleId: string;
  formatId?: FormatArchetypeId;
  animStyle?: AnimStyleId;
  customPalette?: CustomStoryPalette | null;
  showChrome?: boolean;
  lang: "si" | "hi" | "en";
  fps: number;
  totalDurationSec: number;
  shots: StudioShot[];
  words: KitWord[];
  footer: string;
}

function detectKind(file?: string, fallback?: "video" | "image"): "video" | "image" {
  const f = (file || "").toLowerCase();
  if (f.endsWith(".mp4") || f.endsWith(".webm") || f.endsWith(".mov")) return "video";
  if (f.endsWith(".jpg") || f.endsWith(".jpeg") || f.endsWith(".png") || f.endsWith(".webp")) return "image";
  return fallback || "image";
}

function shortTag(raw?: string): string {
  const s = (raw || "").trim();
  if (!s || s.includes("{") || s.includes("}")) return "";
  return s.slice(0, 34);
}

const MediaSurface: React.FC<{
  file?: string;
  kind?: "video" | "image";
  objectFit?: "cover" | "contain";
  style?: React.CSSProperties;
}> = ({ file, kind, objectFit = "cover", style }) => {
  if (!file) return <AbsoluteFill style={{ background: "linear-gradient(155deg, #111827, #05070C)" }} />;
  const src = staticFile(`cache/${file}`);
  const k = detectKind(file, kind);
  if (k === "video") {
    return <OffthreadVideo src={src} muted style={{ width: "100%", height: "100%", objectFit, ...style }} />;
  }
  return <Img src={src} style={{ width: "100%", height: "100%", objectFit, objectPosition: "center 22%", ...style }} />;
};

const CornerTag: React.FC<{ text: string; acc: string; lang: string }> = ({ text, acc, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!text) return null;
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });
  return (
    <div
      style={{
        position: "absolute",
        top: 108,
        left: 48,
        backgroundColor: "rgba(9, 13, 22, 0.74)",
        backdropFilter: "blur(10px)",
        borderLeft: `5px solid ${acc}`,
        padding: "10px 22px",
        borderRadius: "4px 14px 14px 4px",
        fontFamily: kitFont(lang),
        fontSize: 26,
        fontWeight: 800,
        color: "#FFFFFF",
        letterSpacing: 0.4,
        boxShadow: "0 12px 28px rgba(0,0,0,0.45)",
        transform: `translateX(${interpolate(sp, [0, 1], [-40, 0])}px)`,
        opacity: sp,
        zIndex: 10,
      }}
    >
      {text}
    </div>
  );
};

/* 1. FULL-BLEED MOTION PHOTO/VIDEO ZOOM (`motion_photo_zoom`) */
const MotionPhotoZoomShot: React.FC<{ shot: StudioShot; acc: string; lang: string; idx: number }> = ({ shot, acc, lang, idx }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const dir = idx % 2 === 0;
  const sc = dir
    ? interpolate(frame, [0, Math.max(1, durationInFrames)], [1.02, 1.12], { extrapolateRight: "clamp" })
    : interpolate(frame, [0, Math.max(1, durationInFrames)], [1.12, 1.02], { extrapolateRight: "clamp" });
  const pan = idx % 3 === 0
    ? interpolate(frame, [0, Math.max(1, durationInFrames)], [-22, 22], { extrapolateRight: "clamp" })
    : interpolate(frame, [0, Math.max(1, durationInFrames)], [22, -22], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A10", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${sc}) translateX(${pan}px)` }}>
        <MediaSurface file={shot.media_file} kind={shot.media_type} objectFit="cover" />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.32) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 58%, rgba(0,0,0,0.82) 100%)", pointerEvents: "none" }} />
      <CornerTag text={shortTag(shot.label || shot.entity_name)} acc={acc} lang={lang} />
    </AbsoluteFill>
  );
};

/* 2. 3D FLOATING MOTION FRAME (`motion_frame_3d`) */
const MotionFrame3DShot: React.FC<{ shot: StudioShot; acc: string; lang: string; idx: number }> = ({ shot, acc, lang, idx }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 190 } });
  const rotY = interpolate(frame, [0, Math.max(1, durationInFrames)], [idx % 2 === 0 ? -9 : 9, idx % 2 === 0 ? 4 : -4], { extrapolateRight: "clamp" });
  const rotX = interpolate(frame, [0, Math.max(1, durationInFrames)], [6, -2], { extrapolateRight: "clamp" });
  const isImg = detectKind(shot.media_file, shot.media_type) === "image";

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A10", overflow: "hidden" }}>
      {shot.media_file && isImg && (
        <AbsoluteFill style={{ transform: "scale(1.22)", filter: "blur(34px) brightness(0.30)" }}>
          <MediaSurface file={shot.media_file} kind="image" objectFit="cover" />
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "140px 56px 390px" }}>
        <div
          style={{
            width: "100%",
            maxWidth: 940,
            height: 1120,
            borderRadius: 30,
            overflow: "hidden",
            border: `5px solid ${acc}`,
            boxShadow: `0 38px 90px rgba(0,0,0,0.82), 0 0 42px ${acc}44`,
            transform: `perspective(1200px) rotateY(${rotY}deg) rotateX(${rotX}deg) scale(${interpolate(sp, [0, 1], [0.84, 1])})`,
            backgroundColor: "#0B0F18",
          }}
        >
          <MediaSurface file={shot.media_file} kind={shot.media_type} objectFit="cover" />
        </div>
      </AbsoluteFill>
      <CornerTag text={shortTag(shot.label || shot.entity_name)} acc={acc} lang={lang} />
    </AbsoluteFill>
  );
};

/* 3. DYNAMIC 50/50 SPLIT VS (`motion_split_vs`) */
const MotionSplitVsShot: React.FC<{ shot: StudioShot; acc: string; acc2: string; lang: string }> = ({ shot, acc, acc2, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });
  const topFile = shot.media_file;
  const botFile = shot.media_file_2 || shot.media_file;

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A10", overflow: "hidden" }}>
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: "50%", overflow: "hidden", transform: `translateY(${interpolate(sp, [0, 1], [-80, 0])}px)` }}>
        <MediaSurface file={topFile} kind={shot.media_type} objectFit="cover" />
      </div>
      <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: "50%", overflow: "hidden", transform: `translateY(${interpolate(sp, [0, 1], [80, 0])}px)` }}>
        <MediaSurface file={botFile} kind={shot.media_type_2 || shot.media_type} objectFit="cover" />
      </div>
      {/* Glowing Center Divider */}
      <div style={{ position: "absolute", top: "50%", left: 0, right: 0, height: 8, marginTop: -4, backgroundColor: acc, boxShadow: `0 0 28px ${acc}` }} />
      <div
        style={{
          position: "absolute",
          top: "50%",
          left: "50%",
          transform: `translate(-50%, -50%) scale(${sp})`,
          backgroundColor: acc,
          color: inkOnColor(acc),
          fontFamily: KIT_FONT_UI,
          fontSize: 36,
          fontWeight: 900,
          padding: "12px 30px",
          borderRadius: 999,
          boxShadow: "0 14px 36px rgba(0,0,0,0.65)",
        }}
      >
        {shortTag(shot.badge) || "VS"}
      </div>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0) 68%, rgba(0,0,0,0.78) 100%)", pointerEvents: "none" }} />
    </AbsoluteFill>
  );
};

/* 4. TACTILE POLAROID DROP (`motion_polaroid_drop`) */
const MotionPolaroidDropShot: React.FC<{ shot: StudioShot; acc: string; lang: string }> = ({ shot, acc, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp1 = spring({ frame, fps, config: { damping: 12, stiffness: 200 } });
  const sp2 = spring({ frame: Math.max(0, frame - 6), fps, config: { damping: 12, stiffness: 200 } });
  const isImg = detectKind(shot.media_file, shot.media_type) === "image";

  return (
    <AbsoluteFill style={{ backgroundColor: "#0A0E17", overflow: "hidden" }}>
      {shot.media_file && isImg && (
        <AbsoluteFill style={{ transform: "scale(1.2)", filter: "blur(30px) brightness(0.28)" }}>
          <MediaSurface file={shot.media_file} kind="image" objectFit="cover" />
        </AbsoluteFill>
      )}
      {/* Polaroid #1 */}
      <div
        style={{
          position: "absolute",
          top: 230,
          left: 74,
          width: 720,
          padding: "20px 20px 64px",
          backgroundColor: "#FAF8F4",
          borderRadius: 10,
          boxShadow: "0 34px 74px rgba(0,0,0,0.72)",
          transform: `rotate(-5deg) translateY(${interpolate(sp1, [0, 1], [-140, 0])}px) scale(${interpolate(sp1, [0, 1], [0.85, 1])})`,
        }}
      >
        <div style={{ width: "100%", height: 560, overflow: "hidden", backgroundColor: "#111317" }}>
          <MediaSurface file={shot.media_file} kind={shot.media_type} objectFit="cover" />
        </div>
      </div>
      {/* Polaroid #2 */}
      {shot.media_file_2 && shot.media_file_2 !== shot.media_file && (
        <div
          style={{
            position: "absolute",
            top: 660,
            right: 64,
            width: 660,
            padding: "18px 18px 56px",
            backgroundColor: "#FAF8F4",
            borderRadius: 10,
            boxShadow: "0 34px 74px rgba(0,0,0,0.78)",
            transform: `rotate(6deg) translateY(${interpolate(sp2, [0, 1], [160, 0])}px) scale(${interpolate(sp2, [0, 1], [0.85, 1])})`,
          }}
        >
          <div style={{ width: "100%", height: 500, overflow: "hidden", backgroundColor: "#111317" }}>
            <MediaSurface file={shot.media_file_2} kind={shot.media_type_2} objectFit="cover" />
          </div>
        </div>
      )}
      <CornerTag text={shortTag(shot.label || shot.entity_name)} acc={acc} lang={lang} />
    </AbsoluteFill>
  );
};

/* 5. CINEMA 35MM FILMSTRIP FRAME (`motion_filmstrip`) */
const MotionFilmstripShot: React.FC<{ shot: StudioShot; acc: string; lang: string }> = ({ shot, acc, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 190 } });
  const drift = interpolate(frame, [0, 75], [-18, 18], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#0A0B0E", justifyContent: "center", alignItems: "center", padding: "120px 36px 380px" }}>
      <div
        style={{
          width: "100%",
          maxWidth: 980,
          backgroundColor: "#14161B",
          borderRadius: 22,
          padding: "30px 26px",
          border: `3px solid rgba(255,255,255,0.14)`,
          boxShadow: "0 36px 84px rgba(0,0,0,0.8)",
          transform: `scale(${interpolate(sp, [0, 1], [0.9, 1])}) translateY(${drift * 0.4}px)`,
        }}
      >
        {/* Top Sprocket Holes */}
        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 20 }}>
          {Array.from({ length: 9 }).map((_, i) => (
            <div key={i} style={{ width: 54, height: 22, borderRadius: 5, backgroundColor: "#050608" }} />
          ))}
        </div>
        <div style={{ width: "100%", height: 960, borderRadius: 12, overflow: "hidden", backgroundColor: "#050608" }}>
          <MediaSurface file={shot.media_file} kind={shot.media_type} objectFit="cover" />
        </div>
        {/* Bottom Sprocket Holes */}
        <div style={{ display: "flex", justifyContent: "space-between", marginTop: 20 }}>
          {Array.from({ length: 9 }).map((_, i) => (
            <div key={i} style={{ width: 54, height: 22, borderRadius: 5, backgroundColor: "#050608" }} />
          ))}
        </div>
      </div>
      <CornerTag text={shortTag(shot.label || shot.entity_name)} acc={acc} lang={lang} />
    </AbsoluteFill>
  );
};

/* 6. CLEAN BRAND OUTRO (`clean_brand_outro`) */
const CleanBrandOutroShot: React.FC<{ shot: StudioShot; acc: string; lang: string }> = ({ shot, acc, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 16, stiffness: 180 } });
  const isImg = shot.media_file && detectKind(shot.media_file, shot.media_type) === "image";

  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 35%, #121A2B 0%, #070A10 78%)", overflow: "hidden" }}>
      {isImg && (
        <AbsoluteFill style={{ transform: "scale(1.16)", filter: "blur(28px) brightness(0.22)" }}>
          <MediaSurface file={shot.media_file} kind="image" objectFit="cover" />
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "120px 64px 260px", textAlign: "center", gap: 26 }}>
        <div style={{ width: 112, height: 112, borderRadius: 28, backgroundColor: acc, color: inkOnColor(acc), fontFamily: KIT_FONT_UI, fontSize: 66, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${sp})`, boxShadow: `0 0 48px ${acc}77` }}>
          G
        </div>
        <div style={{ fontFamily: KIT_FONT_UI, fontSize: 66, fontWeight: 900, color: "#FFFFFF", letterSpacing: -1 }}>
          {shortTag(shot.outro_handle) || "@GigniloBot"}
        </div>
        <div style={{ fontFamily: kitFont(lang), fontSize: 34, fontWeight: 700, color: "#E2E8F0", maxWidth: 860, lineHeight: 1.4 }}>
          {shot.outro_sub || "Telegram Bot & Channels • 24/7 Free"}
        </div>
        <div style={{ padding: "10px 28px", borderRadius: 999, backgroundColor: "rgba(244,63,94,0.18)", border: "2px solid #F43F5E", color: "#FDA4AF", fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900 }}>
          {shot.outro_pill || "NEVER PAY TO APPLY"}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const MotionStudioEpisode: React.FC<MotionStudioProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const theme = resolveDynamicTheme(props.styleId, props.formatId, props.customPalette);
  const acc = ensureVividAccent(theme.accent);
  const acc2 = ensureVividAccent(theme.accent2 || "#38BDF8");

  let cursor = 0;
  const timeline = (props.shots || []).map((shot, i) => {
    const isLast = i === props.shots.length - 1;
    const start = typeof shot.start_s === "number" ? Math.round(shot.start_s * fps) : cursor;
    const nextShot = props.shots[i + 1];
    const end = isLast
      ? durationInFrames
      : typeof nextShot?.start_s === "number"
      ? Math.round(nextShot.start_s * fps)
      : typeof shot.end_s === "number"
      ? Math.round(shot.end_s * fps)
      : start + Math.max(32, Math.round(shot.duration_s * fps));
    const dur = Math.max(28, end - start);
    cursor = start + dur;
    return { shot, start, dur, idx: i };
  });

  const showFooter = frame >= Math.max(0, durationInFrames - Math.round(fps * 9.0));

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A10" }}>
      {timeline.map(({ shot, start, dur, idx }) => {
        const isLast = idx === timeline.length - 1;
        const holdUnder = isLast ? dur : dur + 6;
        const st = shot.type || "motion_photo_zoom";
        return (
          <Sequence key={shot.id || idx} from={start} durationInFrames={holdUnder}>
            <CutTransition type={idx === 0 ? "hard" : (shot.transition as CutTransitionType) || "whip-left"}>
              {st === "clean_brand_outro" || st === "brand_outro" ? (
                <CleanBrandOutroShot shot={shot} acc={acc} lang={props.lang} />
              ) : st === "motion_frame_3d" ? (
                <MotionFrame3DShot shot={shot} acc={acc} lang={props.lang} idx={idx} />
              ) : st === "motion_split_vs" ? (
                <MotionSplitVsShot shot={shot} acc={acc} acc2={acc2} lang={props.lang} />
              ) : st === "motion_polaroid_drop" ? (
                <MotionPolaroidDropShot shot={shot} acc={acc} lang={props.lang} />
              ) : st === "motion_filmstrip" ? (
                <MotionFilmstripShot shot={shot} acc={acc} lang={props.lang} />
              ) : (
                <MotionPhotoZoomShot shot={shot} acc={acc} lang={props.lang} idx={idx} />
              )}
            </CutTransition>
          </Sequence>
        );
      })}

      {/* ONLY bottom synchronized subtitles — ZERO redundant center text walls! */}
      <SafeCaptionBar words={props.words} lang={props.lang} accent={acc} />

      {showFooter && props.footer && (
        <div style={{ position: "absolute", left: 0, right: 0, bottom: 52, textAlign: "center", fontFamily: KIT_FONT_UI, fontSize: 20, fontWeight: 700, color: "rgba(255,255,255,0.68)", textShadow: "0 2px 8px rgba(0,0,0,0.9)", pointerEvents: "none", zIndex: 45 }}>
          {props.footer}
        </div>
      )}
    </AbsoluteFill>
  );
};
