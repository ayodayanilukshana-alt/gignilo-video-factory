import React from "react";
import { AbsoluteFill, Easing, Sequence, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_LATIN, fontForLang, TYPE_SCALE } from "./fonts/fontRegistry";
import { EditorialLayoutView } from "./layouts/EditorialLayouts";
import type { AlignedWord, FactoryProps } from "./types";
import { ensureVividAccent } from "./utils/colorGuard";

/**
 * Blueprint Section 5.5: Hard cuts ~80% of the time; clean slide transition ~20% (never chaotic spins!).
 */
const SceneTransition: React.FC<{ type?: string; children: React.ReactNode }> = ({ type = "hard-cut", children }) => {
  const frame = useCurrentFrame();
  if (type === "slide-left") {
    const x = interpolate(frame, [0, 8], [1080, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return <AbsoluteFill style={{ transform: `translateX(${x}px)` }}>{children}</AbsoluteFill>;
  }
  if (type === "slide-up") {
    const y = interpolate(frame, [0, 8], [1200, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return <AbsoluteFill style={{ transform: `translateY(${y}px)` }}>{children}</AbsoluteFill>;
  }
  return <AbsoluteFill>{children}</AbsoluteFill>;
};

/**
 * Blueprint Section 5.4 Broadcast Caption Bar (Region C: y 1280..1480):
 * - Solid black bar at 84% opacity, 20px radius, 22/36 padding, max 2 lines
 * - Sinhala: Noto Sans Sinhala 600, 62px, line-height 1.42
 * - Latin:   Inter 600, 56px, line-height 1.30
 * - ZERO stroke, ZERO shadow, ZERO blur, ZERO scale/weight jitter! Active word changes colour ONLY (#FFD60A).
 */
const BroadcastCaptionBar: React.FC<{ words: AlignedWord[]; lang: string; accent: string }> = ({
  words,
  lang,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const now = frame / fps;
  if (!words || words.length === 0) return null;

  const isSi = lang === "si";
  const maxChars = isSi ? 48 : 56; // Guarantees <= 2 clean lines per phrase!
  const chunks: AlignedWord[][] = [];
  let cur: AlignedWord[] = [];
  let curLen = 0;

  for (const w of words) {
    const wLen = w.disp.length + 1;
    if (cur.length >= 6 || (cur.length >= 2 && curLen + wLen > maxChars) || (cur.length > 0 && cur[cur.length - 1].act !== w.act)) {
      chunks.push(cur);
      cur = [w];
      curLen = wLen;
    } else {
      cur.push(w);
      curLen += wLen;
    }
  }
  if (cur.length > 0) chunks.push(cur);

  const activeChunk = chunks.find((ch) => now >= ch[0].start && now <= ch[ch.length - 1].end + 0.08);
  if (!activeChunk) return null;

  const highlightColor = ensureVividAccent(accent, "#FFD60A");

  return (
    <div
      style={{
        position: "absolute",
        top: 1280,
        left: 72,
        width: 900,
        minHeight: 140,
        maxHeight: 220,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        pointerEvents: "none",
        zIndex: 50,
      }}
    >
      <div
        style={{
          backgroundColor: "rgba(10, 12, 16, 0.84)",
          borderRadius: 20,
          padding: "22px 34px",
          fontFamily: fontForLang(lang),
          fontSize: isSi ? TYPE_SCALE.captionSinhala : TYPE_SCALE.captionLatin,
          fontWeight: 600,
          lineHeight: isSi ? 1.42 : 1.3,
          letterSpacing: 0,
          textAlign: "center",
          maxWidth: 900,
        }}
      >
        {activeChunk.map((w, idx) => {
          const isLit = now >= w.start && now <= w.end + 0.08;
          return (
            <span
              key={idx}
              style={{
                color: isLit ? highlightColor : "#FFFFFF",
                marginRight: idx < activeChunk.length - 1 ? 14 : 0,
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

export const FactoryComposition: React.FC<FactoryProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const accent = ensureVividAccent(props.dna?.palette?.accent?.[0], "#FFD60A");

  let cursor = 0;
  const timeline = (props.scenes || []).map((sc, i) => {
    const isLast = i === props.scenes.length - 1;
    const start = typeof sc.start_s === "number" ? Math.round(sc.start_s * fps) : cursor;
    const nextSc = props.scenes[i + 1];
    const end = isLast
      ? durationInFrames
      : typeof nextSc?.start_s === "number"
      ? Math.round(nextSc.start_s * fps)
      : typeof sc.end_s === "number"
      ? Math.round(sc.end_s * fps)
      : start + Math.max(24, Math.round(sc.duration_s * fps));
    const dur = Math.max(20, end - start);
    cursor = start + dur;
    return { sc, start, dur, idx: i };
  });

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 100], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: props.dna?.palette?.bg?.[1] || "#0D1017" }}>
      {timeline.map(({ sc, start, dur, idx }) => {
        const isLast = idx === timeline.length - 1;
        const holdUnder = isLast ? dur : dur + 9;
        return (
          <Sequence key={sc.id || idx} from={start} durationInFrames={holdUnder}>
            <SceneTransition type={idx === 0 ? "hard-cut" : sc.transition || "hard-cut"}>
              <EditorialLayoutView scene={sc} dna={props.dna} lang={props.lang} idx={idx} />
            </SceneTransition>
          </Sequence>
        );
      })}

      {/* Broadcast Safe-Zone Caption Bar (Region C: y 1280..1480) */}
      <BroadcastCaptionBar words={props.words} lang={props.lang} accent={accent} />

      {/* Minimal razor progress line at top only (zero bottom UI clutter!) */}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 6, background: "rgba(0,0,0,0.22)", zIndex: 60 }}>
        <div style={{ height: "100%", width: `${progress}%`, background: accent }} />
      </div>
    </AbsoluteFill>
  );
};
