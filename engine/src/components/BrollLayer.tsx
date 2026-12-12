import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

export const BrollLayer: React.FC<{
  mediaFile?: string;
  mediaType?: "video" | "image";
  darkness?: number;
  danger?: boolean;
  seed?: number;
}> = ({ mediaFile, mediaType, darkness = 0.56, danger = false, seed = 1 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 1], { extrapolateRight: "clamp" });
  const scale = seed % 2 === 0 ? interpolate(p, [0, 1], [1.05, 1.18]) : interpolate(p, [0, 1], [1.18, 1.05]);
  const dx = Math.sin(frame * 0.04 + seed) * 12;
  const dy = Math.cos(frame * 0.03 + seed) * 8;

  return (
    <AbsoluteFill style={{ backgroundColor: danger ? "#1A070C" : "#08101C", overflow: "hidden" }}>
      {mediaFile && mediaType === "video" ? (
        <AbsoluteFill style={{ transform: `scale(${scale}) translate(${dx}px, ${dy}px)` }}>
          <OffthreadVideo
            src={staticFile(`cache/${mediaFile}`)}
            muted
            style={{ width: "100%", height: "100%", objectFit: "cover", filter: danger ? "contrast(1.2) saturate(0.7)" : "contrast(1.12) saturate(1.06)" }}
          />
        </AbsoluteFill>
      ) : mediaFile && mediaType === "image" ? (
        <AbsoluteFill style={{ transform: `scale(${scale + 0.03}) translate(${dx * 1.3}px, ${dy * 1.2}px)` }}>
          <Img
            src={staticFile(`cache/${mediaFile}`)}
            style={{ width: "100%", height: "100%", objectFit: "cover", filter: danger ? "contrast(1.18) saturate(0.65)" : "contrast(1.12) saturate(1.08)" }}
          />
        </AbsoluteFill>
      ) : (
        <AbsoluteFill>
          <div style={{ position: "absolute", width: 760, height: 760, borderRadius: "50%", background: danger ? "radial-gradient(circle, rgba(228,61,64,0.34), transparent 70%)" : "radial-gradient(circle, rgba(56,189,248,0.28), transparent 70%)", top: -120 + dy * 5, left: -120 + dx * 5, filter: "blur(40px)" }} />
          <div style={{ position: "absolute", width: 720, height: 720, borderRadius: "50%", background: "radial-gradient(circle, rgba(212,255,0,0.22), transparent 70%)", bottom: -140 - dy * 5, right: -120 - dx * 5, filter: "blur(40px)" }} />
        </AbsoluteFill>
      )}

      {/* Cinema editorial gradient scrim so typography pops at 100% contrast */}
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, rgba(8,14,24,${Math.min(0.84, darkness + 0.14)}) 0%, rgba(8,14,24,${darkness * 0.72}) 45%, rgba(8,14,24,${Math.min(0.92, darkness + 0.28)}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
