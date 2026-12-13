import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

/**
 * V12 High-Velocity After-Effects Word-by-Word Kinetic Headline:
 * - Words whip/pop in every 2 frames with elastic overshoot + alternating directional fly-in!
 * - Highlight keyword pops 1.16x larger with a 6-frame live-sweeping marker bar & subtle living pulse!
 */
export const KineticHeadline: React.FC<{
  text?: string;
  highlight?: string;
  fontSize: number;
  color: string;
  hlBg: string;
  hlFg: string;
  isSi: boolean;
  align?: "left" | "center";
}> = ({ text = "", highlight, fontSize, color, hlBg, hlFg, isSi, align = "left" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.trim().split(/\s+/).filter(Boolean);
  const hlLower = (highlight || "").trim().toLowerCase();

  return (
    <div
      style={{
        display: "flex",
        flexWrap: "wrap",
        justifyContent: align === "center" ? "center" : "flex-start",
        alignItems: "baseline",
        columnGap: isSi ? 16 : 18,
        rowGap: isSi ? 12 : 10,
        lineHeight: isSi ? 1.24 : 1.04,
      }}
    >
      {words.map((w, i) => {
        const delay = Math.min(12, i * 2);
        const fLocal = Math.max(0, frame - delay);
        const sp = spring({ frame: fLocal, fps, config: { damping: 10, stiffness: 390, mass: 0.4 } });
        const wClean = w.toLowerCase().replace(/[.,!?;:"'()]/g, "");
        const hlTokens = hlLower.split(/\s+/).filter((t) => t.length >= 2);
        const isHl = Boolean(
          wClean.length >= 2 &&
          hlLower &&
          (wClean === hlLower || (hlLower.length >= 3 && wClean.includes(hlLower)) || hlTokens.includes(wClean))
        );
        const sweep = interpolate(fLocal - 1, [0, 7], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        const breathe = isHl ? 1 + Math.sin(frame * 0.19) * 0.035 : 1;
        const fromX = i % 3 === 0 ? -42 : i % 3 === 1 ? 42 : 0;
        const fromY = i % 3 === 2 ? 44 : 20;
        const tilt = interpolate(sp, [0, 1], [i % 2 === 0 ? -4 : 4, 0]);

        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              position: "relative",
              fontSize: isHl ? Math.round(fontSize * 1.16) : fontSize,
              fontWeight: 900,
              color: isHl ? hlFg : color,
              padding: isHl ? "3px 18px" : "0 2px",
              borderRadius: 12,
              transform: `translate(${interpolate(sp, [0, 1], [fromX, 0])}px, ${interpolate(sp, [0, 1], [fromY, 0])}px) rotate(${tilt}deg) scale(${interpolate(sp, [0, 1], [0.68, 1]) * breathe})`,
              opacity: interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
              overflow: "hidden",
            }}
          >
            {isHl && (
              <span
                style={{
                  position: "absolute",
                  inset: 0,
                  width: `${sweep}%`,
                  background: hlBg,
                  borderRadius: 12,
                  zIndex: -1,
                }}
              />
            )}
            {w}
          </span>
        );
      })}
    </div>
  );
};
