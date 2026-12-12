import React from "react";
import { AbsoluteFill, Easing, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { DirectorsCutSceneView } from "./components/DirectorsCutScenes";
import { ensureCustomFontsLoaded, resolveFontFamily, UNIVERSAL_UI_FONT } from "./fonts/fontRegistry";
import { ensureVividAccent, inkOnColor } from "./utils/colorGuard";
import type { AlignedWord, FactoryProps, TransitionType } from "./types";

const SmoothTransition: React.FC<{ type?: TransitionType; children: React.ReactNode }> = ({
  type = "whip-left",
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const blur = interpolate(frame, [0, 4], [8, 0], { extrapolateRight: "clamp" });
  const bf = blur > 0.4 ? `blur(${blur}px)` : "none";

  if (type === "whip-left") {
    const sp = spring({ frame, fps, config: { damping: 15, stiffness: 420, mass: 0.38 } });
    return <AbsoluteFill style={{ transform: `translateX(${interpolate(sp, [0, 1], [1080, 0])}px)`, filter: bf }}>{children}</AbsoluteFill>;
  }
  if (type === "whip-right") {
    const sp = spring({ frame, fps, config: { damping: 15, stiffness: 420, mass: 0.38 } });
    return <AbsoluteFill style={{ transform: `translateX(${interpolate(sp, [0, 1], [-1080, 0])}px)`, filter: bf }}>{children}</AbsoluteFill>;
  }
  if (type === "whip-up") {
    const sp = spring({ frame, fps, config: { damping: 15, stiffness: 410, mass: 0.38 } });
    return <AbsoluteFill style={{ transform: `translateY(${interpolate(sp, [0, 1], [1150, 0])}px)`, filter: bf }}>{children}</AbsoluteFill>;
  }
  if (type === "whip-down") {
    const sp = spring({ frame, fps, config: { damping: 15, stiffness: 410, mass: 0.38 } });
    return <AbsoluteFill style={{ transform: `translateY(${interpolate(sp, [0, 1], [-1150, 0])}px)`, filter: bf }}>{children}</AbsoluteFill>;
  }
  if (type === "zoom-punch") {
    const sp = spring({ frame, fps, config: { damping: 13, stiffness: 380, mass: 0.4 } });
    return <AbsoluteFill style={{ transform: `scale(${interpolate(sp, [0, 1], [1.24, 1])})`, filter: bf }}>{children}</AbsoluteFill>;
  }
  if (type === "zoom-out") {
    const sp = spring({ frame, fps, config: { damping: 13, stiffness: 370, mass: 0.4 } });
    return <AbsoluteFill style={{ transform: `scale(${interpolate(sp, [0, 1], [0.76, 1])})`, filter: bf }}>{children}</AbsoluteFill>;
  }
  if (type === "diagonal-wipe") {
    const p = interpolate(frame, [0, Math.round(fps * 0.18)], [0, 145], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return <AbsoluteFill style={{ clipPath: `polygon(0 0, ${p}% 0, ${Math.max(0, p - 35)}% 100%, 0 100%)` }}>{children}</AbsoluteFill>;
  }
  if (type === "flash-cut") {
    const fl = interpolate(frame, [0, 2, 6], [0.95, 0.45, 0], { extrapolateRight: "clamp" });
    const sc = interpolate(frame, [0, 4], [1.11, 1], { extrapolateRight: "clamp" });
    return (
      <AbsoluteFill style={{ transform: `scale(${sc})` }}>
        {children}
        {fl > 0.01 && <AbsoluteFill style={{ backgroundColor: "#FFFFFF", opacity: fl, pointerEvents: "none" }} />}
      </AbsoluteFill>
    );
  }
  return <AbsoluteFill>{children}</AbsoluteFill>;
};

/**
 * 100% READABLE HIGH-CONTRAST ADAPTIVE KINETIC CAPTIONS!
 * Uses a sleek dark frosted cinema pill behind active 3-word phrases so yellow/white captions
 * are NEVER invisible on light paper scenes and NEVER collide with the bottom footer!
 */
const HighContrastCaptions: React.FC<{ words: AlignedWord[]; lang: string; accent: string }> = ({
  words,
  lang,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const now = frame / fps;
  const capFont = resolveFontFamily(lang, "impact", 0);
  if (!words || words.length === 0) return null;

  const chunkSize = lang === "si" ? 3 : 4;
  let cIdx = -1;
  for (let i = 0; i < words.length; i++) {
    if (now >= words[i].start && now <= words[i].end + 0.16) {
      cIdx = Math.floor(i / chunkSize);
      break;
    }
  }
  if (cIdx < 0) return null;
  const chunk = words.slice(cIdx * chunkSize, (cIdx + 1) * chunkSize);
  const localF = Math.max(0, Math.round((now - (chunk[0]?.start ?? now)) * fps));
  const pop = spring({ frame: localF, fps, config: { damping: 14, stiffness: 320, mass: 0.45 } });

  return (
    <div style={{ position: "absolute", bottom: 112, left: 40, right: 40, display: "flex", justifyContent: "center", pointerEvents: "none", zIndex: 55, transform: `scale(${interpolate(pop, [0, 1], [0.88, 1])})` }}>
      <div
        style={{
          background: "rgba(9, 13, 22, 0.90)",
          border: `2px solid rgba(255,255,255,0.16)`,
          boxShadow: "0 16px 42px rgba(0,0,0,0.55)",
          borderRadius: 22,
          padding: "14px 28px",
          textAlign: "center",
          fontFamily: capFont,
          letterSpacing: lang === "si" ? 0 : "-0.01em",
          lineHeight: 1.32,
          maxWidth: 960,
        }}
      >
        {chunk.map((w, i) => {
          const lit = now >= w.start && now <= w.end + 0.14;
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                margin: "0 7px",
                padding: lit ? "2px 12px" : "2px 4px",
                borderRadius: 10,
                background: lit ? ensureVividAccent(accent, "#D4FF00") : "transparent",
                color: lit ? inkOnColor(ensureVividAccent(accent, "#D4FF00")) : "#FFFFFF",
                fontSize: lit ? (lang === "si" ? 48 : 52) : (lang === "si" ? 44 : 48),
                fontWeight: 900,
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
  ensureCustomFontsLoaded();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const accent = ensureVividAccent(props.dna?.palette?.accent?.[0], "#D4FF00");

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
      : start + Math.max(20, Math.round(sc.duration_s * fps));
    const dur = Math.max(18, end - start);
    cursor = start + dur;
    return { sc, start, dur, idx: i };
  });

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 100], { extrapolateRight: "clamp" });
  const showFooter = frame >= Math.max(0, durationInFrames - Math.round(fps * 11.0));

  return (
    <AbsoluteFill style={{ backgroundColor: props.dna?.palette?.bg?.[1] || "#0E1117" }}>
      {/* OVERLAPPING SEQUENCES (+10 frames underneath incoming wipe) -> ZERO BLACK FLASHES! */}
      {timeline.map(({ sc, start, dur, idx }) => {
        const isLast = idx === timeline.length - 1;
        const holdUnder = isLast ? dur : dur + 10;
        return (
          <Sequence key={sc.id || idx} from={start} durationInFrames={holdUnder}>
            <SmoothTransition type={idx === 0 ? "hard-cut" : sc.transition || "whip-left"}>
              <DirectorsCutSceneView scene={sc} dna={props.dna} lang={props.lang} regionCode={props.regionCode} idx={idx} seed={props.seed || 7} />
            </SmoothTransition>
          </Sequence>
        );
      })}

      <HighContrastCaptions words={props.words} lang={props.lang} accent={accent} />

      <AbsoluteFill style={{ pointerEvents: "none", zIndex: 60 }}>
        <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 6, background: "rgba(0,0,0,0.2)" }}>
          <div style={{ height: "100%", width: `${progress}%`, background: accent }} />
        </div>
        {showFooter && props.footer && (
          <div style={{ position: "absolute", bottom: 30, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
            <div style={{ background: "rgba(9,13,22,0.92)", border: "1.5px solid rgba(255,255,255,0.18)", color: "#E2E8F0", padding: "8px 24px", borderRadius: 999, fontFamily: UNIVERSAL_UI_FONT, fontSize: 19, fontWeight: 700 }}>
              {props.footer}
            </div>
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
