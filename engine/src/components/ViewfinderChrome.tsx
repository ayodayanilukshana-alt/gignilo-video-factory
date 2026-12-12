import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

/**
 * Editorial Corner Viewfinder Brackets + Subtle Telemetry Labels (Exact video_2.mp4 Craft!)
 */
export const ViewfinderChrome: React.FC<{
  topRight?: string;
  bottomLeft?: string;
  isDark: boolean;
  accent: string;
  footer?: string;
  showFooter?: boolean;
}> = ({ topRight = "GIGNILO • SCREENED FEED", bottomLeft = "REAL DATA • ZERO HYPE", isDark, accent, footer, showFooter }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const progress = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 100], { extrapolateRight: "clamp" });
  const brkCol = isDark ? "rgba(255,255,255,0.28)" : "rgba(20,17,15,0.26)";
  const txtCol = isDark ? "rgba(255,255,255,0.48)" : "rgba(20,17,15,0.45)";

  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 55 }}>
      {/* Razor progress bar */}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 6, background: "rgba(0,0,0,0.18)" }}>
        <div style={{ height: "100%", width: `${progress}%`, background: accent }} />
      </div>

      {/* 4 Editorial Corner Viewfinder Brackets */}
      <div style={{ position: "absolute", top: 72, left: 48, width: 34, height: 34, borderTop: `3px solid ${brkCol}`, borderLeft: `3px solid ${brkCol}` }} />
      <div style={{ position: "absolute", top: 72, right: 48, width: 34, height: 34, borderTop: `3px solid ${brkCol}`, borderRight: `3px solid ${brkCol}` }} />
      <div style={{ position: "absolute", bottom: 112, left: 48, width: 34, height: 34, borderBottom: `3px solid ${brkCol}`, borderLeft: `3px solid ${brkCol}` }} />
      <div style={{ position: "absolute", bottom: 112, right: 48, width: 34, height: 34, borderBottom: `3px solid ${brkCol}`, borderRight: `3px solid ${brkCol}` }} />

      {/* Micro Corner Labels */}
      <div style={{ position: "absolute", top: 82, right: 94, fontFamily: "Inter, monospace", fontSize: 16, fontWeight: 800, letterSpacing: 1.8, color: txtCol, textTransform: "uppercase" }}>
        {topRight}
      </div>
      <div style={{ position: "absolute", bottom: 122, left: 94, fontFamily: "Inter, monospace", fontSize: 15, fontWeight: 700, letterSpacing: 1.4, color: txtCol, textTransform: "uppercase" }}>
        {bottomLeft}
      </div>

      {/* Sleek Pill Disclaimer Footer (exact video_2.mp4 bottom pill!) */}
      {showFooter && footer && (
        <div style={{ position: "absolute", bottom: 44, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
          <div style={{ background: "#141B29", border: "1.5px solid rgba(255,255,255,0.18)", color: "#E2E8F0", padding: "10px 26px", borderRadius: 999, fontFamily: "Inter, sans-serif", fontSize: 19, fontWeight: 700 }}>
            {footer}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
