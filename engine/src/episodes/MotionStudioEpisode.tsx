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
import { KIT_FONT_UI, kitFont, type KitWord } from "../kit/MotionKit";
import type { AnimStyleId, CustomStoryPalette, FormatArchetypeId } from "../kit/styles";

export type StudioShotType = "cinema_clip" | "photo_focus" | "clean_outro" | string;

export interface StudioShot {
  id: string;
  act: number;
  weight?: number;
  start_s?: number;
  end_s?: number;
  duration_s: number;
  type: StudioShotType;
  mode?: "light" | "dark" | "alert";
  transition?: string;
  sfx?: "boom" | "whoosh" | "pop" | "click" | "none";
  label?: string;
  badge?: string;
  headline?: string;
  subtext?: string;
  entity_name?: string;
  shot_mood?: string;
  spoken_anchor?: string;
  media_query?: string;
  media_kind?: "video" | "photo";
  use_source_image?: boolean;
  media_file?: string;
  media_type?: "video" | "image";
  outro_pill?: string;
  outro_handle?: string;
  outro_sub?: string;
}

export interface MotionStudioProps {
  styleId: string;
  formatId?: FormatArchetypeId;
  animStyle?: AnimStyleId;
  customPalette?: CustomStoryPalette | null;
  designSystem?: Record<string, unknown> | null;
  lang: "si" | "hi" | "en";
  fps: number;
  totalDurationSec: number;
  shots: StudioShot[];
  words: KitWord[];
  footer: string;
}

function detectMediaKind(file?: string, fallback?: "video" | "image"): "video" | "image" {
  const f = (file || "").toLowerCase();
  if (f.endsWith(".mp4") || f.endsWith(".webm") || f.endsWith(".mov")) return "video";
  if (f.endsWith(".jpg") || f.endsWith(".jpeg") || f.endsWith(".png") || f.endsWith(".webp")) return "image";
  return fallback || "image";
}

function cleanLabelText(raw?: string): string {
  const s = (raw || "").trim();
  if (!s || s.includes("{") || s.includes("}") || s.includes("':")) return "";
  return s.slice(0, 44);
}

/**
 * 1. CLEAN FULL-SCREEN CINEMA CLIP (`cinema_clip`):
 *    Pure edge-to-edge 1080x1920 real HD video or real photo with gentle natural Ken Burns motion,
 *    subtle bottom gradient for subtitle legibility, and optional minimal documentary tag.
 */
const CinemaClipShot: React.FC<{
  shot: StudioShot;
  lang: string;
  idx: number;
  fadeIn: boolean;
}> = ({ shot, lang, idx, fadeIn }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const kind = detectMediaKind(shot.media_file, shot.media_type);
  const src = shot.media_file ? staticFile(`cache/${shot.media_file}`) : "";

  // Gentle organic Ken Burns movement (subtle, human-edited pacing)
  const dir = idx % 2 === 0;
  const scale = dir
    ? interpolate(frame, [0, Math.max(1, durationInFrames)], [1.01, 1.08], { extrapolateRight: "clamp" })
    : interpolate(frame, [0, Math.max(1, durationInFrames)], [1.08, 1.01], { extrapolateRight: "clamp" });
  const panX = idx % 3 === 0
    ? interpolate(frame, [0, Math.max(1, durationInFrames)], [-14, 14], { extrapolateRight: "clamp" })
    : idx % 3 === 1
    ? interpolate(frame, [0, Math.max(1, durationInFrames)], [14, -14], { extrapolateRight: "clamp" })
    : 0;

  const opacity = fadeIn ? interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" }) : 1;
  const tagText = cleanLabelText(shot.label || shot.entity_name || "");
  const tagOp = interpolate(frame, [4, 14], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#090B10", opacity, overflow: "hidden" }}>
      {src ? (
        kind === "video" ? (
          <AbsoluteFill style={{ transform: `scale(${scale}) translateX(${panX * 0.4}px)` }}>
            <OffthreadVideo
              src={src}
              muted
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          </AbsoluteFill>
        ) : (
          <AbsoluteFill style={{ transform: `scale(${scale}) translateX(${panX}px)` }}>
            <Img
              src={src}
              style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "center 25%" }}
            />
          </AbsoluteFill>
        )
      ) : (
        <AbsoluteFill style={{ background: "linear-gradient(160deg, #111827 0%, #05070C 100%)" }} />
      )}

      {/* Subtle cinematic vignette (top light edge + clean dark lower-third for subtitles) */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,0.34) 0%, rgba(0,0,0,0.0) 20%, rgba(0,0,0,0.0) 56%, rgba(0,0,0,0.78) 100%)",
          pointerEvents: "none",
        }}
      />

      {/* Minimal, tasteful documentary tag ONLY when a concrete person/place/year is introduced */}
      {tagText && (
        <div
          style={{
            position: "absolute",
            top: 118,
            left: 52,
            opacity: tagOp,
            backgroundColor: "rgba(10, 14, 22, 0.64)",
            backdropFilter: "blur(10px)",
            borderLeft: "4px solid #FDE047",
            padding: "10px 22px",
            borderRadius: "4px 12px 12px 4px",
            fontFamily: kitFont(lang),
            fontSize: 28,
            fontWeight: 700,
            color: "#F8FAFC",
            letterSpacing: 0.3,
            boxShadow: "0 8px 24px rgba(0,0,0,0.35)",
          }}
        >
          {tagText}
        </div>
      )}
    </AbsoluteFill>
  );
};

/**
 * 2. CLEAN PORTRAIT / ARCHIVAL PHOTO SHOWCASE (`photo_focus`):
 *    Shows real uncropped portraits (e.g. cricketers, historical figures, square archival photos)
 *    floating cleanly over a softly blurred dark version of itself — ZERO cartoon frames or gimmicks!
 */
const PhotoFocusShot: React.FC<{
  shot: StudioShot;
  lang: string;
  idx: number;
  fadeIn: boolean;
}> = ({ shot, lang, idx, fadeIn }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const kind = detectMediaKind(shot.media_file, shot.media_type);
  const src = shot.media_file ? staticFile(`cache/${shot.media_file}`) : "";

  if (!src || kind === "video") {
    return <CinemaClipShot shot={shot} lang={lang} idx={idx} fadeIn={fadeIn} />;
  }

  const opacity = fadeIn ? interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" }) : 1;
  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 150 } });
  const slowZoom = interpolate(frame, [0, Math.max(1, durationInFrames)], [1.0, 1.045], { extrapolateRight: "clamp" });
  const captionTag = cleanLabelText(shot.label || shot.entity_name || "");

  return (
    <AbsoluteFill style={{ backgroundColor: "#090B10", opacity, overflow: "hidden" }}>
      {/* Soft blurred ambient background */}
      <AbsoluteFill style={{ transform: "scale(1.18)", filter: "blur(32px) brightness(0.32)" }}>
        <Img src={src} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>

      {/* Clean floating uncropped real photograph */}
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          padding: "160px 64px 410px",
        }}
      >
        <div
          style={{
            width: "100%",
            maxWidth: 920,
            maxHeight: 1080,
            borderRadius: 20,
            overflow: "hidden",
            boxShadow: "0 32px 80px rgba(0,0,0,0.72)",
            transform: `scale(${interpolate(enter, [0, 1], [0.95, 1]) * slowZoom})`,
            backgroundColor: "#0B0E14",
          }}
        >
          <Img
            src={src}
            style={{
              width: "100%",
              height: "100%",
              maxHeight: 1040,
              objectFit: "contain",
              display: "block",
            }}
          />
        </div>

        {captionTag && (
          <div
            style={{
              marginTop: 26,
              fontFamily: kitFont(lang),
              fontSize: 32,
              fontWeight: 800,
              color: "#F8FAFC",
              textShadow: "0 4px 18px rgba(0,0,0,0.9)",
              letterSpacing: 0.4,
            }}
          >
            {captionTag}
          </div>
        )}
      </AbsoluteFill>

      {/* Bottom readability vignette */}
      <AbsoluteFill
        style={{
          background: "linear-gradient(180deg, rgba(0,0,0,0) 62%, rgba(0,0,0,0.72) 100%)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};

/**
 * 3. MINIMAL HUMAN-STYLE OUTRO (`clean_outro`):
 *    Simple, tasteful typography over dark blurred backdrop — appears ONLY at the very end!
 */
const CleanOutroShot: React.FC<{
  shot: StudioShot;
  lang: string;
}> = ({ shot, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fade = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" });
  const rise = spring({ frame, fps, config: { damping: 18, stiffness: 160 } });
  const kind = detectMediaKind(shot.media_file, shot.media_type);
  const src = shot.media_file && kind === "image" ? staticFile(`cache/${shot.media_file}`) : "";
  const handle = cleanLabelText(shot.outro_handle) || "@GigniloBot";
  const sub = cleanLabelText(shot.outro_sub) || (lang === "si" ? "Telegram Bot & Channels • 24/7 Free" : "Telegram Bot & Channels • 24/7 Free");
  const pill = cleanLabelText(shot.outro_pill) || (lang === "si" ? "Apply කරන්න සල්ලි ගෙවන්න එපා" : "Never pay to apply");

  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 35%, #111827 0%, #07090F 78%)", opacity: fade, overflow: "hidden" }}>
      {src && (
        <AbsoluteFill style={{ transform: "scale(1.15)", filter: "blur(28px) brightness(0.22)" }}>
          <Img src={src} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </AbsoluteFill>
      )}
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          padding: "120px 72px 260px",
          textAlign: "center",
          gap: 24,
          transform: `translateY(${interpolate(rise, [0, 1], [24, 0])}px)`,
        }}
      >
        <div style={{ fontFamily: KIT_FONT_UI, fontSize: 28, fontWeight: 800, color: "#FDE047", letterSpacing: 6 }}>
          GIGNILO
        </div>
        <div style={{ fontFamily: KIT_FONT_UI, fontSize: 68, fontWeight: 900, color: "#FFFFFF", letterSpacing: -1 }}>
          {handle}
        </div>
        <div style={{ width: 96, height: 4, borderRadius: 4, backgroundColor: "#FDE047", opacity: 0.9 }} />
        <div style={{ fontFamily: kitFont(lang), fontSize: 34, fontWeight: 700, color: "#E2E8F0", maxWidth: 840, lineHeight: 1.4 }}>
          {sub}
        </div>
        <div style={{ marginTop: 10, fontFamily: kitFont(lang), fontSize: 26, fontWeight: 600, color: "#94A3B8" }}>
          {pill}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * CLEAN CAPCUT / HUMAN-CREATOR SUBTITLES:
 * Simple, crisp, zero heavy boxes — white text with clean dark outline + soft gold word highlight!
 */
const CleanHumanCaptions: React.FC<{
  words: KitWord[];
  lang: string;
}> = ({ words, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  if (!words || words.length === 0) return null;

  const phrases: KitWord[][] = [];
  let buf: KitWord[] = [];
  for (const w of words) {
    const clean = (w.disp || "").trim();
    if (!clean) continue;
    buf.push({ ...w, disp: clean });
    const endP = /[.,!?;:।]$/.test(clean);
    if (buf.length >= 4 || (endP && buf.length >= 2)) {
      phrases.push(buf);
      buf = [];
    }
  }
  if (buf.length) phrases.push(buf);

  const activePhrase = phrases.find((p) => t >= p[0].start - 0.04 && t <= p[p.length - 1].end + 0.14);
  if (!activePhrase) return null;

  const isSi = lang === "si";
  const fontSize = isSi ? 48 : 54;

  return (
    <div
      style={{
        position: "absolute",
        left: 52,
        right: 52,
        bottom: 245,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 40,
      }}
    >
      <div
        style={{
          display: "inline-flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "8px 14px",
          maxWidth: 960,
          textAlign: "center",
        }}
      >
        {activePhrase.map((w, wi) => {
          const isAct = t >= w.start - 0.04 && t <= w.end + 0.08;
          return (
            <span
              key={wi}
              style={{
                fontFamily: kitFont(lang),
                fontSize,
                fontWeight: 900,
                lineHeight: 1.28,
                color: isAct ? "#FDE047" : "#FFFFFF",
                textShadow:
                  "0 4px 16px rgba(0,0,0,0.96), 0 0 6px rgba(0,0,0,0.96), 2px 2px 0 rgba(0,0,0,0.92), -2px -2px 0 rgba(0,0,0,0.92)",
                transform: isAct ? "scale(1.06)" : "scale(1)",
                display: "inline-block",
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

export const MotionStudioEpisode: React.FC<MotionStudioProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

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
      : start + Math.max(45, Math.round(shot.duration_s * fps));
    const dur = Math.max(42, end - start);
    cursor = start + dur;
    return { shot, start, dur, idx: i };
  });

  const showFooter = frame >= Math.max(0, durationInFrames - Math.round(fps * 8.0));

  return (
    <AbsoluteFill style={{ backgroundColor: "#07090F" }}>
      {timeline.map(({ shot, start, dur, idx }) => {
        const isLast = idx === timeline.length - 1;
        const holdUnder = isLast ? dur : dur + 6;
        const fadeIn = idx > 0 && idx % 3 === 0;
        return (
          <Sequence key={shot.id || idx} from={start} durationInFrames={holdUnder}>
            {shot.type === "clean_outro" || shot.type === "brand_outro" ? (
              <CleanOutroShot shot={shot} lang={props.lang} />
            ) : shot.type === "photo_focus" && detectMediaKind(shot.media_file, shot.media_type) === "image" ? (
              <PhotoFocusShot shot={shot} lang={props.lang} idx={idx} fadeIn={fadeIn} />
            ) : (
              <CinemaClipShot shot={shot} lang={props.lang} idx={idx} fadeIn={fadeIn} />
            )}
          </Sequence>
        );
      })}

      <CleanHumanCaptions words={props.words} lang={props.lang} />

      {showFooter && props.footer && (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: 64,
            textAlign: "center",
            fontFamily: KIT_FONT_UI,
            fontSize: 20,
            fontWeight: 600,
            color: "rgba(255,255,255,0.62)",
            textShadow: "0 2px 8px rgba(0,0,0,0.9)",
            pointerEvents: "none",
            zIndex: 45,
          }}
        >
          {props.footer}
        </div>
      )}
    </AbsoluteFill>
  );
};
