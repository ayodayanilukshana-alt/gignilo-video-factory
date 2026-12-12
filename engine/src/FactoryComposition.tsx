import React from "react";
import { AbsoluteFill, Easing, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import {
  AEBlackRings,
  AEBlueTimeline,
  AECaution3D,
  AEChannelsHub,
  AECursorSelect,
  AEDomainScan,
  AEKineticFlip,
  AENeonPills,
  AEOceanCrossSection,
  AEPhone3D,
  AEPolaroidWire,
  AEPurpleMosaic,
  AERedCircleWall,
  AERetroTV,
  AERippedEditorial,
  AESearchCTA,
} from "./components/AEPrimitivesV4";
import { ensureCustomFontsLoaded, resolveFontForMood, SmartText } from "./fonts/fontRegistry";
import type { AlignedWord, FactoryProps, FactoryScene, TransitionType } from "./types";

const FastAETransition: React.FC<{ type?: TransitionType; children: React.ReactNode }> = ({
  type = "whip-left",
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (type === "whip-left") {
    const sp = spring({ frame, fps, config: { damping: 16, stiffness: 360, mass: 0.42 } });
    const blur = interpolate(frame, [0, 4], [7, 0], { extrapolateRight: "clamp" });
    return <AbsoluteFill style={{ transform: `translateX(${interpolate(sp, [0, 1], [1080, 0])}px)`, filter: blur > 0.3 ? `blur(${blur}px)` : "none" }}>{children}</AbsoluteFill>;
  }
  if (type === "whip-up") {
    const sp = spring({ frame, fps, config: { damping: 16, stiffness: 350, mass: 0.42 } });
    const blur = interpolate(frame, [0, 4], [7, 0], { extrapolateRight: "clamp" });
    return <AbsoluteFill style={{ transform: `translateY(${interpolate(sp, [0, 1], [1100, 0])}px)`, filter: blur > 0.3 ? `blur(${blur}px)` : "none" }}>{children}</AbsoluteFill>;
  }
  if (type === "zoom-punch") {
    const sp = spring({ frame, fps, config: { damping: 14, stiffness: 330, mass: 0.45 } });
    return <AbsoluteFill style={{ transform: `scale(${interpolate(sp, [0, 1], [1.2, 1])})` }}>{children}</AbsoluteFill>;
  }
  if (type === "diagonal-wipe") {
    const p = interpolate(frame, [0, Math.round(fps * 0.22)], [0, 140], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return <AbsoluteFill style={{ clipPath: `polygon(0 0, ${p}% 0, ${Math.max(0, p - 35)}% 100%, 0 100%)` }}>{children}</AbsoluteFill>;
  }
  if (type === "flash-cut") {
    const fl = interpolate(frame, [0, 2, 6], [0.85, 0.35, 0], { extrapolateRight: "clamp" });
    return (
      <AbsoluteFill>
        {children}
        {fl > 0.01 && <AbsoluteFill style={{ backgroundColor: "#FFFFFF", opacity: fl, pointerEvents: "none" }} />}
      </AbsoluteFill>
    );
  }
  return <AbsoluteFill>{children}</AbsoluteFill>;
};

const ActLockedCaptions: React.FC<{ words: AlignedWord[]; lang: string; accent: string }> = ({ words, lang, accent }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const now = frame / fps;
  const capFont = resolveFontForMood(lang, "modern", 0);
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
  const pop = spring({ frame: localF, fps, config: { damping: 14, stiffness: 310, mass: 0.45 } });

  return (
    <div style={{ position: "absolute", bottom: 130, left: 48, right: 48, display: "flex", justifyContent: "center", pointerEvents: "none", zIndex: 55, transform: `scale(${interpolate(pop, [0, 1], [0.88, 1])})` }}>
      <div style={{ textAlign: "center", fontFamily: capFont.family, letterSpacing: lang === "si" ? 0 : "-0.01em", lineHeight: 1.32, maxWidth: 960 }}>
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
                WebkitTextStroke: "8px #070B14",
                paintOrder: "stroke fill",
                textShadow: "0 6px 20px rgba(0,0,0,0.9)",
              }}
            >
              <SmartText text={w.disp} font={capFont} />
            </span>
          );
        })}
      </div>
    </div>
  );
};

const RenderV4Scene: React.FC<{ scene: FactoryScene; idx: number; lang: string; accent: string; seed: number }> = ({
  scene,
  idx,
  lang,
  accent,
  seed,
}) => {
  const isSi = lang === "si";
  const mood = scene.font_mood || (idx % 3 === 0 ? "impact" : idx % 3 === 1 ? "editorial" : "modern");
  const font = resolveFontForMood(lang, mood, seed + idx);

  switch (scene.type) {
    case "ae-cursor-select": return <AECursorSelect scene={scene} font={font} isSi={isSi} accent={accent} />;
    case "ae-kinetic-flip": return <AEKineticFlip scene={scene} font={font} isSi={isSi} accent={accent} />;
    case "ae-caution-3d": return <AECaution3D scene={scene} font={font} isSi={isSi} />;
    case "ae-neon-pills": return <AENeonPills scene={scene} font={font} isSi={isSi} />;
    case "ae-blue-timeline": return <AEBlueTimeline scene={scene} font={font} isSi={isSi} />;
    case "ae-ripped-editorial": return <AERippedEditorial scene={scene} font={font} isSi={isSi} />;
    case "ae-red-circle-wall": return <AERedCircleWall scene={scene} font={font} isSi={isSi} />;
    case "ae-polaroid-wire": return <AEPolaroidWire scene={scene} font={font} isSi={isSi} accent={accent} />;
    case "ae-black-rings": return <AEBlackRings scene={scene} font={font} isSi={isSi} accent={accent} />;
    case "ae-purple-mosaic": return <AEPurpleMosaic scene={scene} font={font} isSi={isSi} accent={accent} />;
    case "ae-retro-tv": return <AERetroTV scene={scene} font={font} isSi={isSi} accent={accent} />;
    case "ae-ocean-cross-section": return <AEOceanCrossSection scene={scene} font={font} isSi={isSi} accent={accent} />;
    case "ae-phone-3d": return <AEPhone3D scene={scene} font={font} isSi={isSi} accent={accent} />;
    case "ae-domain-scan": return <AEDomainScan scene={scene} font={font} isSi={isSi} accent={accent} />;
    case "ae-channels-hub": return <AEChannelsHub scene={scene} font={font} isSi={isSi} accent={accent} />;
    case "ae-search-cta":
    default: return <AESearchCTA scene={scene} font={font} isSi={isSi} accent={accent} />;
  }
};

export const FactoryComposition: React.FC<FactoryProps> = (props) => {
  ensureCustomFontsLoaded();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const accent = props.dna?.palette?.roles?.highlight || "#D4FF00";

  let cursor = 0;
  const timeline = (props.scenes || []).map((sc, i) => {
    const start = cursor;
    const isLast = i === props.scenes.length - 1;
    const dur = isLast ? Math.max(24, durationInFrames - start) : Math.max(18, Math.round(sc.duration_s * fps));
    cursor += dur;
    return { sc, start, dur, idx: i };
  });

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 100], { extrapolateRight: "clamp" });
  const showFooter = frame >= Math.max(0, durationInFrames - Math.round(fps * 11.0));

  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0E14" }}>
      {timeline.map(({ sc, start, dur, idx }) => (
        <Sequence key={sc.id || idx} from={start} durationInFrames={dur}>
          <FastAETransition type={idx === 0 ? "hard-cut" : sc.transition || "whip-left"}>
            <RenderV4Scene scene={sc} idx={idx} lang={props.lang} accent={accent} seed={props.seed || 7} />
          </FastAETransition>
        </Sequence>
      ))}

      <ActLockedCaptions words={props.words} lang={props.lang} accent={accent} />

      <AbsoluteFill style={{ pointerEvents: "none", zIndex: 60 }}>
        <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 6, background: "rgba(0,0,0,0.22)" }}>
          <div style={{ height: "100%", width: `${progress}%`, background: accent }} />
        </div>
        {showFooter && props.footer && (
          <div style={{ position: "absolute", bottom: 38, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
            <div style={{ background: "rgba(7,11,20,0.90)", border: "1.5px solid rgba(255,255,255,0.18)", color: "#E2E8F0", padding: "9px 24px", borderRadius: 999, fontFamily: "Inter, sans-serif", fontSize: 18, fontWeight: 700 }}>
              {props.footer}
            </div>
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
