import React from "react";
import { loadFont as loadAbhaya } from "@remotion/google-fonts/AbhayaLibre";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadSinhala } from "@remotion/google-fonts/NotoSansSinhala";
import { AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import {
  BarCinemaScene,
  BreakingCardScene,
  BrollFullScene,
  ChannelsHubScene,
  CinemaHookScene,
  DomainForensicScene,
  JobShowcaseScene,
  KineticBurstScene,
  Phone3DAlertScene,
  QuakeMapScene,
  SearchCTAScene,
  SplitBrollScene,
  StatHudScene,
  VideoCard3DScene,
  VideoMosaic4Scene,
} from "./components/CinemaScenes";
import type { AlignedWord, FactoryProps, FactoryScene, TransitionType } from "./types";

const { fontFamily: interFont } = loadInter("normal", { weights: ["500", "700", "800", "900"], subsets: ["latin"] });
const { fontFamily: sinhalaFont } = loadSinhala("normal", { weights: ["500", "700", "800", "900"], subsets: ["sinhala"] });
const { fontFamily: abhayaFont } = loadAbhaya("normal", { weights: ["700", "800"], subsets: ["sinhala"] });

const LIME = "#D4FF00";

const FastTransition: React.FC<{ type?: TransitionType; children: React.ReactNode }> = ({
  type = "whip-left",
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (type === "whip-left") {
    const sp = spring({ frame, fps, config: { damping: 16, stiffness: 360, mass: 0.42 } });
    return <AbsoluteFill style={{ transform: `translateX(${interpolate(sp, [0, 1], [1080, 0])}px)` }}>{children}</AbsoluteFill>;
  }
  if (type === "whip-up") {
    const sp = spring({ frame, fps, config: { damping: 16, stiffness: 350, mass: 0.42 } });
    return <AbsoluteFill style={{ transform: `translateY(${interpolate(sp, [0, 1], [1100, 0])}px)` }}>{children}</AbsoluteFill>;
  }
  if (type === "zoom-punch") {
    const sp = spring({ frame, fps, config: { damping: 14, stiffness: 320, mass: 0.45 } });
    return <AbsoluteFill style={{ transform: `scale(${interpolate(sp, [0, 1], [1.22, 1])})` }}>{children}</AbsoluteFill>;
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

// Sleek 2-3 Word Punchy Kinetic Subtitles (MrBeast / High-Retention Shorts Polish — ZERO heavy box!)
const PunchyCaptions: React.FC<{ words: AlignedWord[]; lang: string; fontFam: string }> = ({ words, lang, fontFam }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const now = frame / fps;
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
    <div style={{ position: "absolute", bottom: 132, left: 48, right: 48, display: "flex", justifyContent: "center", pointerEvents: "none", zIndex: 55, transform: `scale(${interpolate(pop, [0, 1], [0.88, 1])})` }}>
      <div style={{ textAlign: "center", fontFamily: fontFam, letterSpacing: lang === "si" ? 0 : "-0.01em", lineHeight: 1.32, maxWidth: 960 }}>
        {chunk.map((w, i) => {
          const lit = now >= w.start && now <= w.end + 0.12;
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                marginRight: 12,
                fontSize: lit ? (lang === "si" ? 44 : 48) : (lang === "si" ? 40 : 44),
                fontWeight: 900,
                color: lit ? LIME : "#FFFFFF",
                WebkitTextStroke: "8px #070B14",
                paintOrder: "stroke fill",
                textShadow: "0 6px 20px rgba(0,0,0,0.95)",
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

const RenderScene: React.FC<{ scene: FactoryScene; idx: number; fontFam: string; isSi: boolean; regionCode: "LK" | "IN" | "GLOBAL" }> = ({
  scene,
  idx,
  fontFam,
  isSi,
  regionCode,
}) => {
  switch (scene.type) {
    case "cinema-hook":
      return <CinemaHookScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "broll-full":
      return <BrollFullScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "split-broll":
      return <SplitBrollScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "quake-map":
      return <QuakeMapScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "kinetic-burst":
      return <KineticBurstScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "video-card-3d":
      return <VideoCard3DScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "video-mosaic-4":
      return <VideoMosaic4Scene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "stat-hud":
      return <StatHudScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "bar-cinema":
      return <BarCinemaScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "breaking-card":
      return <BreakingCardScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "phone-3d-alert":
      return <Phone3DAlertScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "domain-forensic":
      return <DomainForensicScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "job-showcase":
      return <JobShowcaseScene scene={scene} fontFam={fontFam} isSi={isSi} regionCode={regionCode} idx={idx} />;
    case "channels-hub":
      return <ChannelsHubScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
    case "search-cta":
    default:
      return <SearchCTAScene scene={scene} fontFam={fontFam} isSi={isSi} idx={idx} />;
  }
};

export const FactoryComposition: React.FC<FactoryProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const isSi = props.lang === "si";
  const fontFam = isSi ? `${sinhalaFont}, ${abhayaFont}, ${interFont}, sans-serif` : `${interFont}, sans-serif`;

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
  const grainSeed = Math.floor(frame / 2);
  const gx = ((grainSeed * 37) % 100) - 50;
  const gy = ((grainSeed * 53) % 100) - 50;

  return (
    <AbsoluteFill style={{ backgroundColor: "#070B14" }}>
      {timeline.map(({ sc, start, dur, idx }) => (
        <Sequence key={sc.id || idx} from={start} durationInFrames={dur}>
          <FastTransition type={idx === 0 ? "hard-cut" : sc.transition || "whip-left"}>
            <RenderScene scene={sc} idx={idx} fontFam={fontFam} isSi={isSi} regionCode={props.regionCode} />
          </FastTransition>
        </Sequence>
      ))}

      {/* Punchy Word-Synced Kinetic Subtitles */}
      <PunchyCaptions words={props.words} lang={props.lang} fontFam={fontFam} />

      {/* Cinema Finishing Layer: 35mm Grain + Subtle Vignette + Razor Progress + Footer */}
      <AbsoluteFill style={{ pointerEvents: "none", zIndex: 60 }}>
        <div
          style={{
            position: "absolute",
            inset: -60,
            opacity: 0.045,
            transform: `translate(${gx}px, ${gy}px)`,
            backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")`,
            backgroundSize: "220px 220px",
          }}
        />
        <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 6, background: "rgba(0,0,0,0.22)" }}>
          <div style={{ height: "100%", width: `${progress}%`, background: LIME }} />
        </div>
        {showFooter && props.footer && (
          <div style={{ position: "absolute", bottom: 38, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
            <div style={{ background: "rgba(7,11,20,0.88)", border: "1.5px solid rgba(255,255,255,0.16)", color: "#E2E8F0", padding: "9px 24px", borderRadius: 999, fontFamily: interFont, fontSize: 18, fontWeight: 700 }}>
              {props.footer}
            </div>
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
