import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

/**
 * After-Effects-Grade Word-by-Word Kinetic Headline:
 * - Words pop in sequentially every 3 frames with elastic overshoot (`0.72 -> 1.08 -> 1.0`)
 * - The highlight keyword scales BIGGER (`1.14x`) with a live-sweeping marker background (`0% -> 100%`)!
 * - Subtle rhythmic breathing motion keeps text alive instead of freezing!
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
        rowGap: isSi ? 14 : 10,
        lineHeight: isSi ? 1.24 : 1.04,
      }}
    >
      {words.map((w, i) => {
        const delay = Math.min(20, i * 3);
        const sp = spring({ frame: Math.max(0, frame - delay), fps, config: { damping: 11, stiffness: 290, mass: 0.45 } });
        const isHl = Boolean(hlLower && (w.toLowerCase().includes(hlLower) || hlLower.includes(w.toLowerCase())));
        const sweep = interpolate(frame - delay - 2, [0, 10], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        const breathe = isHl ? 1 + Math.sin(frame * 0.14) * 0.03 : 1;

        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              position: "relative",
              fontSize: isHl ? Math.round(fontSize * 1.14) : fontSize,
              fontWeight: 900,
              color: isHl ? hlFg : color,
              padding: isHl ? "3px 16px" : "0 2px",
              borderRadius: 12,
              transform: `translateY(${interpolate(sp, [0, 1], [38, 0])}px) scale(${interpolate(sp, [0, 1], [0.74, 1]) * breathe})`,
              opacity: interpolate(sp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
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
