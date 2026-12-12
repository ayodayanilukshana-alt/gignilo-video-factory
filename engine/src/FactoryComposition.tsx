import React from "react";
import { AbsoluteFill, Easing, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { MixedMediaSceneView } from "./components/MixedMediaScenes";
import { ensureCustomFontsLoaded, LATIN_UI_FONT, resolveFontFamily } from "./fonts/fontRegistry";
import type { AlignedWord, FactoryProps, TransitionType } from "./types";

const SmoothTransition: React.FC<{ type?: TransitionType; children: React.ReactNode }> = ({
  type = "whip-left",
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (type === "whip-left") {
    const sp = spring({ frame, fps, config: { damping: 17, stiffness: 330, mass: 0.45 } });
    return <AbsoluteFill style={{ transform: `translateX(${interpolate(sp, [0, 1], [1080, 0])}px)` }}>{children}</AbsoluteFill>;
  }
  if (type === "whip-up") {
    const sp = spring({ frame, fps, config: { damping: 17, stiffness: 320, mass: 0.45 } });
    return <AbsoluteFill style={{ transform: `translateY(${interpolate(sp, [0, 1], [1100, 0])}px)` }}>{children}</AbsoluteFill>;
  }
  if (type === "zoom-punch") {
    const sp = spring({ frame, fps, config: { damping: 15, stiffness: 300, mass: 0.45 } });
    return <AbsoluteFill style={{ transform: `scale(${interpolate(sp, [0, 1], [1.14, 1])})` }}>{children}</AbsoluteFill>;
  }
  if (type === "diagonal-wipe") {
    const p = interpolate(frame, [0, Math.round(fps * 0.22)], [0, 140], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return <AbsoluteFill style={{ clipPath: `polygon(0 0, ${p}% 0, ${Math.max(0, p - 35)}% 100%, 0 100%)` }}>{children}</AbsoluteFill>;
  }
  if (type === "flash-cut") {
    const fl = interpolate(frame, [0, 2, 6], [0.7, 0.3, 0], { extrapolateRight: "clamp" });
    return (
      <AbsoluteFill>
        {children}
        {fl > 0.01 && <AbsoluteFill style={{ backgroundColor: "#FFFFFF", opacity: fl, pointerEvents: "none" }} />}
      </AbsoluteFill>
    );
  }
  return <AbsoluteFill>{children}</AbsoluteFill>;
};

const BeatSyncedCaptions: React.FC<{ words: AlignedWord[]; lang: string; accent: string }> = ({ words, lang, accent }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const now = frame / fps;
  const capFont = resolveFontFamily(lang, "impact", 0);
  if (!words || words.length === 0) return null;

  const chunkSize = lang === "si" ? 3 : 4;
  let cIdx = -1;
  for (let i = 0; i < words.length; i++) {
    if (now >= words[i].start && now <= words[i].end + 0.14) {
      cIdx = Math.floor(i / chunkSize);
      break;
    }
  }
  if (cIdx < 0) return null;
  const chunk = words.slice(cIdx * chunkSize, (cIdx + 1) * chunkSize);
  const localF = Math.max(0, Math.round((now - (chunk[0]?.start ?? now)) * fps));
  const pop = spring({ frame: localF, fps, config: { damping: 14, stiffness: 300, mass: 0.45 } });

  return (
    <div style={{ position: "absolute", bottom: 118, left: 48, right: 48, display: "flex", justifyContent: "center", pointerEvents: "none", zIndex: 55, transform: `scale(${interpolate(pop, [0, 1], [0.9, 1])})` }}>
      <div style={{ textAlign: "center", fontFamily: capFont, letterSpacing: lang === "si" ? 0 : "-0.01em", lineHeight: 1.34, maxWidth: 960 }}>
        {chunk.map((w, i) => {
          const lit = now >= w.start && now <= w.end + 0.12;
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                marginRight: 12,
                fontSize: lit ? (lang === "si" ? 42 : 46) : (lang === "si" ? 38 : 42),
                fontWeight: 900,
                color: lit ? accent : "#FFFFFF",
                WebkitTextStroke: "8px #0B0F17",
                paintOrder: "stroke fill",
                textShadow: "0 6px 20px rgba(0,0,0,0.85)",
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
  const accent = props.dna?.palette?.accent?.[0] || "#D4FF00";

  let cursor = 0;
  const timeline = (props.scenes || []).map((sc, i) => {
    const start = cursor;
    const isLast = i === props.scenes.length - 1;
    const dur = isLast ? Math.max(24, durationInFrames - start) : Math.max(20, Math.round(sc.duration_s * fps));
    cursor += dur;
    return { sc, start, dur, idx: i };
  });

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 100], { extrapolateRight: "clamp" });
  const showFooter = frame >= Math.max(0, durationInFrames - Math.round(fps * 10.0));

  return (
    <AbsoluteFill style={{ backgroundColor: props.dna?.palette?.bg?.[1] || "#0E1117" }}>
      {timeline.map(({ sc, start, dur, idx }) => (
        <Sequence key={sc.id || idx} from={start} durationInFrames={dur}>
          <SmoothTransition type={idx === 0 ? "hard-cut" : sc.transition || "whip-left"}>
            <MixedMediaSceneView scene={sc} dna={props.dna} lang={props.lang} regionCode={props.regionCode} idx={idx} seed={props.seed || 7} />
          </SmoothTransition>
        </Sequence>
      ))}

      <BeatSyncedCaptions words={props.words} lang={props.lang} accent={accent} />

      <AbsoluteFill style={{ pointerEvents: "none", zIndex: 60 }}>
        <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 6, background: "rgba(0,0,0,0.18)" }}>
          <div style={{ height: "100%", width: `${progress}%`, background: accent }} />
        </div>
        {showFooter && props.footer && (
          <div style={{ position: "absolute", bottom: 34, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
            <div style={{ background: "rgba(11,15,23,0.92)", border: "1.5px solid rgba(255,255,255,0.18)", color: "#E2E8F0", padding: "9px 24px", borderRadius: 999, fontFamily: LATIN_UI_FONT, fontSize: 18, fontWeight: 700 }}>
              {props.footer}
            </div>
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
