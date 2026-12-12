import React from "react";
import { loadFont as loadAbhaya } from "@remotion/google-fonts/AbhayaLibre";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadSinhala } from "@remotion/google-fonts/NotoSansSinhala";
import { loadFont as loadPlayfair } from "@remotion/google-fonts/PlayfairDisplay";
import { AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import {
  AEBarMinimalScene,
  AEChannelsGridScene,
  AECursorBoxScene,
  AEDomainBarScene,
  AEHangingPolaroidsScene,
  AEKineticFlipScene,
  AEMaskedStatScene,
  AENotesTypingScene,
  AEPhone3DNotifScene,
  AESearchCTAScene,
  AEVideoCard3DScene,
  AEVideoMosaic4Scene,
} from "./components/AEMotionPrimitives";
import type { FactoryProps, FactoryScene, TransitionType } from "./types";

const { fontFamily: interFont } = loadInter("normal", { weights: ["500", "700", "800", "900"], subsets: ["latin"] });
const { fontFamily: sinhalaFont } = loadSinhala("normal", { weights: ["500", "700", "800", "900"], subsets: ["sinhala"] });
const { fontFamily: abhayaFont } = loadAbhaya("normal", { weights: ["700", "800"], subsets: ["sinhala"] });
const { fontFamily: playfairFont } = loadPlayfair("italic", { weights: ["700", "900"], subsets: ["latin"] });

const FastTransition: React.FC<{ type?: TransitionType; children: React.ReactNode }> = ({
  type = "whip-left",
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (type === "whip-left") {
    const sp = spring({ frame, fps, config: { damping: 16, stiffness: 330, mass: 0.45 } });
    return <AbsoluteFill style={{ transform: `translateX(${interpolate(sp, [0, 1], [1080, 0])}px)` }}>{children}</AbsoluteFill>;
  }
  if (type === "whip-up") {
    const sp = spring({ frame, fps, config: { damping: 16, stiffness: 320, mass: 0.45 } });
    return <AbsoluteFill style={{ transform: `translateY(${interpolate(sp, [0, 1], [1100, 0])}px)` }}>{children}</AbsoluteFill>;
  }
  if (type === "zoom-punch") {
    const sp = spring({ frame, fps, config: { damping: 14, stiffness: 290, mass: 0.5 } });
    return <AbsoluteFill style={{ transform: `scale(${interpolate(sp, [0, 1], [1.22, 1])})` }}>{children}</AbsoluteFill>;
  }
  if (type === "flash-cut") {
    const fl = interpolate(frame, [0, 2, 7], [0.82, 0.4, 0], { extrapolateRight: "clamp" });
    return (
      <AbsoluteFill>
        {children}
        {fl > 0.01 && <AbsoluteFill style={{ backgroundColor: "#FFFFFF", opacity: fl, pointerEvents: "none" }} />}
      </AbsoluteFill>
    );
  }
  return <AbsoluteFill>{children}</AbsoluteFill>;
};

const RenderAEScene: React.FC<{
  scene: FactoryScene;
  fontFam: string;
  serifFam: string;
  isSi: boolean;
  accent: string;
}> = ({ scene, fontFam, serifFam, isSi, accent }) => {
  switch (scene.type) {
    case "ae-cursor-box":
      return <AECursorBoxScene scene={scene} fontFam={fontFam} isSi={isSi} accent={accent} />;
    case "ae-video-card-3d":
      return <AEVideoCard3DScene scene={scene} fontFam={fontFam} serifFam={serifFam} isSi={isSi} accent={accent} />;
    case "ae-video-mosaic-4":
      return <AEVideoMosaic4Scene scene={scene} fontFam={fontFam} isSi={isSi} accent={accent} />;
    case "ae-kinetic-flip":
      return <AEKineticFlipScene scene={scene} fontFam={fontFam} isSi={isSi} accent={accent} />;
    case "ae-notes-typing":
      return <AENotesTypingScene scene={scene} fontFam={fontFam} isSi={isSi} />;
    case "ae-phone-3d-notif":
      return <AEPhone3DNotifScene scene={scene} fontFam={fontFam} isSi={isSi} accent={accent} />;
    case "ae-hanging-polaroids":
      return <AEHangingPolaroidsScene scene={scene} fontFam={fontFam} isSi={isSi} accent={accent} />;
    case "ae-masked-stat":
      return <AEMaskedStatScene scene={scene} fontFam={fontFam} isSi={isSi} accent={accent} />;
    case "ae-bar-minimal":
      return <AEBarMinimalScene scene={scene} fontFam={fontFam} isSi={isSi} accent={accent} />;
    case "ae-domain-bar":
      return <AEDomainBarScene scene={scene} fontFam={fontFam} isSi={isSi} accent={accent} />;
    case "ae-channels-grid":
      return <AEChannelsGridScene scene={scene} fontFam={fontFam} isSi={isSi} accent={accent} />;
    case "ae-search-cta":
    default:
      return <AESearchCTAScene scene={scene} fontFam={fontFam} isSi={isSi} accent={accent} />;
  }
};

export const FactoryComposition: React.FC<FactoryProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const isSi = props.lang === "si";
  const fontFam = isSi ? `${sinhalaFont}, ${abhayaFont}, ${interFont}, sans-serif` : `${interFont}, sans-serif`;
  const serifFam = isSi ? `${abhayaFont}, ${sinhalaFont}, serif` : `${playfairFont}, ${interFont}, serif`;
  const accent = props.dna?.palette?.roles?.highlight || "#D4FF00";

  let cursor = 0;
  const timeline = (props.scenes || []).map((sc, i) => {
    const start = cursor;
    const isLast = i === props.scenes.length - 1;
    const dur = isLast ? Math.max(24, durationInFrames - start) : Math.max(20, Math.round(sc.duration_s * fps));
    cursor += dur;
    return { sc, start, dur, idx: i };
  });

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 100], { extrapolateRight: "clamp" });
  const showFooter = frame >= Math.max(0, durationInFrames - Math.round(fps * 8.0));

  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0E14" }}>
      {timeline.map(({ sc, start, dur, idx }) => (
        <Sequence key={sc.id || idx} from={start} durationInFrames={dur}>
          <FastTransition type={idx === 0 ? "hard-cut" : sc.transition || "whip-left"}>
            <RenderAEScene scene={sc} fontFam={fontFam} serifFam={serifFam} isSi={isSi} accent={accent} />
          </FastTransition>
        </Sequence>
      ))}

      {/* Minimal razor progress line + subtle honest footer during CTA only */}
      <AbsoluteFill style={{ pointerEvents: "none", zIndex: 60 }}>
        <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 6, background: "rgba(0,0,0,0.16)" }}>
          <div style={{ height: "100%", width: `${progress}%`, background: accent }} />
        </div>
        {showFooter && props.footer && (
          <div style={{ position: "absolute", bottom: 42, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
            <div style={{ background: "rgba(11,14,20,0.88)", border: "1.5px solid rgba(255,255,255,0.16)", color: "#E2E8F0", padding: "10px 26px", borderRadius: 999, fontFamily: interFont, fontSize: 18, fontWeight: 700 }}>
              {props.footer}
            </div>
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
