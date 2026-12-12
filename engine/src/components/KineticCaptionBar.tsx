import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { AlignedWord } from "../types";

/**
 * Word-synced kinetic phrase bursts (3-4 words at a time, NO bulky black box!).
 * Displays exact ground-truth script tokens with zero Sinhala vowel clipping.
 */
export const KineticCaptionBar: React.FC<{
  words: AlignedWord[];
  lang: string;
  accent: string;
  isDark: boolean;
  fontFamily: string;
}> = ({ words, lang, accent, isDark, fontFamily }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const now = frame / fps;

  if (!words || words.length === 0) return null;

  // Group words into crisp 3-word chunks
  const chunkSize = lang === "si" ? 3 : 4;
  let activeChunkIdx = -1;
  for (let i = 0; i < words.length; i++) {
    if (now >= words[i].start && now <= words[i].end + 0.15) {
      activeChunkIdx = Math.floor(i / chunkSize);
      break;
    }
  }
  if (activeChunkIdx < 0) return null;

  const chunk = words.slice(activeChunkIdx * chunkSize, (activeChunkIdx + 1) * chunkSize);
  const chunkStart = chunk[0]?.start ?? now;
  const localF = Math.max(0, Math.round((now - chunkStart) * fps));
  const pop = spring({ frame: localF, fps, config: { damping: 14, stiffness: 260, mass: 0.5 } });

  return (
    <div
      style={{
        position: "absolute",
        bottom: 132,
        left: 56,
        right: 56,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 45,
        transform: `translateY(${interpolate(pop, [0, 1], [16, 0])}px) scale(${interpolate(pop, [0, 1], [0.9, 1])})`,
      }}
    >
      <div
        style={{
          textAlign: "center",
          lineHeight: 1.32,
          fontFamily,
          letterSpacing: lang === "si" ? 0 : "-0.01em",
          maxWidth: 940,
        }}
      >
        {chunk.map((w, idx) => {
          const isLit = now >= w.start && now <= w.end + 0.12;
          return (
            <span
              key={idx}
              style={{
                display: "inline-block",
                marginRight: 12,
                padding: isLit ? "2px 10px" : "2px 4px",
                borderRadius: 10,
                background: isLit ? accent : "transparent",
                color: isLit ? "#0D1420" : isDark ? "#F8FAFC" : "#14110F",
                fontSize: lang === "si" ? 38 : 42,
                fontWeight: 900,
                textShadow: isLit
                  ? "none"
                  : isDark
                  ? "0 4px 18px rgba(0,0,0,0.85)"
                  : "0 2px 10px rgba(242,237,228,0.95)",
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
