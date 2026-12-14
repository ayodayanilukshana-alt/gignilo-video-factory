import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";
import { FramedMedia, KIT_FONT_UI, KineticWords, kitFont } from "./MotionKit";
import type { StyleTheme } from "./styles";

function detectMediaKind(file?: string, fallback?: "video" | "image"): "video" | "image" {
  const f = (file || "").toLowerCase();
  if (f.endsWith(".mp4") || f.endsWith(".webm") || f.endsWith(".mov")) return "video";
  if (f.endsWith(".jpg") || f.endsWith(".jpeg") || f.endsWith(".png") || f.endsWith(".webp")) return "image";
  return fallback || "image";
}


/**
 * 1. CAUTION SLAM (`caution_slam`):
 *    3D tilted hero poster card + diagonal animated yellow/black caution tape bars sweeping across!
 */
export const CautionSlamShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  bgWord?: string;
  theme: StyleTheme;
  lang: string;
}> = ({ badge, headline, subtext, bgWord, theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 220 } });
  const rotY = interpolate(frame, [0, 70], [-14, -4], { extrapolateRight: "clamp" });
  const rotX = interpolate(frame, [0, 70], [10, 3], { extrapolateRight: "clamp" });
  const tapeShift = frame * 10;
  const isSi = lang === "si";
  const tapeTxt = ((bgWord || badge || "BREAKING • ALERT").toUpperCase() + "  ///  ").repeat(12);

  return (
    <AbsoluteFill style={{ backgroundColor: "#06080D", overflow: "hidden", justifyContent: "center", alignItems: "center" }}>
      {/* Radial red/accent backlight */}
      <div
        style={{
          position: "absolute",
          width: 900,
          height: 900,
          borderRadius: 999,
          background: `radial-gradient(circle, ${theme.danger}55 0%, ${acc}22 45%, transparent 72%)`,
          filter: "blur(30px)",
        }}
      />

      {/* 3D Tilted Poster Card */}
      <div
        style={{
          width: 820,
          minHeight: 740,
          borderRadius: 34,
          background: `linear-gradient(150deg, ${theme.danger} 0%, #991B1B 52%, #1A080C 100%)`,
          border: `5px solid ${acc}`,
          boxShadow: "0 45px 95px rgba(0,0,0,0.78)",
          padding: "56px 48px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          gap: 26,
          transform: `perspective(1100px) rotateY(${rotY}deg) rotateX(${rotX}deg) scale(${interpolate(sp, [0, 1], [0.78, 1])})`,
        }}
      >
        {badge && (
          <div
            style={{
              alignSelf: "flex-start",
              backgroundColor: "#0A0C10",
              color: acc,
              fontFamily: KIT_FONT_UI,
              fontSize: 24,
              fontWeight: 900,
              padding: "10px 24px",
              borderRadius: 12,
              letterSpacing: 2,
              textTransform: "uppercase",
            }}
          >
            {badge}
          </div>
        )}
        <div
          style={{
            fontFamily: kitFont(lang),
            fontSize: isSi ? 64 : 76,
            fontWeight: 900,
            color: "#FFFFFF",
            lineHeight: 1.12,
            letterSpacing: -1,
            textShadow: "0 10px 28px rgba(0,0,0,0.45)",
          }}
        >
          {headline}
        </div>
        {subtext && (
          <div style={{ fontFamily: kitFont(lang), fontSize: 32, fontWeight: 700, color: "rgba(255,255,255,0.88)", lineHeight: 1.4 }}>
            {subtext}
          </div>
        )}
      </div>

      {/* Foreground Animated Diagonal Caution Tape #1 */}
      <div
        style={{
          position: "absolute",
          top: 255,
          left: -260,
          width: 1700,
          height: 64,
          transform: `rotate(-18deg) translateX(${interpolate(sp, [0, 1], [-420, 0])}px)`,
          background: `repeating-linear-gradient(45deg, #FACC15 0px, #FACC15 36px, #111317 36px, #111317 72px)`,
          boxShadow: "0 16px 40px rgba(0,0,0,0.7)",
          display: "flex",
          alignItems: "center",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            backgroundColor: "#FACC15",
            color: "#111317",
            fontFamily: KIT_FONT_UI,
            fontSize: 26,
            fontWeight: 900,
            whiteSpace: "nowrap",
            padding: "4px 0",
            transform: `translateX(${-(tapeShift % 360)}px)`,
          }}
        >
          {tapeTxt}
        </div>
      </div>

      {/* Foreground Animated Diagonal Caution Tape #2 */}
      <div
        style={{
          position: "absolute",
          bottom: 430,
          left: -260,
          width: 1700,
          height: 58,
          transform: `rotate(14deg) translateX(${interpolate(sp, [0, 1], [420, 0])}px)`,
          background: `repeating-linear-gradient(-45deg, #FACC15 0px, #FACC15 34px, #111317 34px, #111317 68px)`,
          boxShadow: "0 16px 40px rgba(0,0,0,0.7)",
        }}
      />
    </AbsoluteFill>
  );
};

/**
 * 2. PLAYLIST CARD (`playlist_card`):
 *    3D tilted dark Spotify/tracklist UI with glowing active row & play button pulse!
 */
export const PlaylistCardShot: React.FC<{
  badge?: string;
  headline: string;
  items?: string[];
  theme: StyleTheme;
  lang: string;
}> = ({ badge, headline, items, theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  const rotY = interpolate(frame, [0, 75], [14, 4], { extrapolateRight: "clamp" });
  const rotX = interpolate(frame, [0, 75], [8, 2], { extrapolateRight: "clamp" });
  const rows = (items && items.length > 0 ? items : [headline, "The Real Twist", "What Happened Next", "Why It Matters"]).slice(0, 5);
  const activeIdx = Math.min(rows.length - 1, Math.floor(frame / 16));

  return (
    <AbsoluteFill style={{ backgroundColor: "#090D14", justifyContent: "center", alignItems: "center", padding: "120px 56px 320px" }}>
      <div
        style={{
          width: "100%",
          maxWidth: 880,
          borderRadius: 34,
          background: "linear-gradient(165deg, #161E2C 0%, #0A0E16 100%)",
          border: "2px solid rgba(255,255,255,0.14)",
          boxShadow: "0 45px 95px rgba(0,0,0,0.75)",
          padding: "42px 40px",
          transform: `perspective(1200px) rotateY(${rotY}deg) rotateX(${rotX}deg) scale(${interpolate(sp, [0, 1], [0.86, 1])})`,
          display: "flex",
          flexDirection: "column",
          gap: 24,
        }}
      >
        {/* Top Play Header */}
        <div style={{ display: "flex", alignItems: "center", gap: 24, borderBottom: "1px solid rgba(255,255,255,0.1)", paddingBottom: 24 }}>
          <div
            style={{
              width: 82,
              height: 82,
              borderRadius: 999,
              backgroundColor: acc,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              boxShadow: `0 0 32px ${acc}88`,
              transform: `scale(${1 + Math.sin(frame * 0.25) * 0.05})`,
            }}
          >
            <svg width="34" height="34" viewBox="0 0 24 24" fill={accInk}>
              <polygon points="6,4 20,12 6,20" />
            </svg>
          </div>
          <div style={{ flex: 1 }}>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 20, fontWeight: 800, color: acc, letterSpacing: 2, textTransform: "uppercase" }}>
              {badge || "PLAYING NOW"}
            </div>
            <div style={{ fontFamily: kitFont(lang), fontSize: 38, fontWeight: 900, color: "#FFFFFF", marginTop: 4, lineHeight: 1.2 }}>
              {headline}
            </div>
          </div>
        </div>

        {/* Track Rows */}
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          {rows.map((row, idx) => {
            const isAct = idx === activeIdx;
            const rSp = spring({ frame: Math.max(0, frame - idx * 4), fps, config: { damping: 14, stiffness: 220 } });
            return (
              <div
                key={idx}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 22,
                  padding: "18px 22px",
                  borderRadius: 18,
                  backgroundColor: isAct ? `${acc}20` : "rgba(255,255,255,0.03)",
                  border: isAct ? `2px solid ${acc}` : "1px solid rgba(255,255,255,0.06)",
                  transform: `translateX(${interpolate(rSp, [0, 1], [45, 0])}px)`,
                  opacity: isAct ? 1 : 0.62,
                }}
              >
                <div style={{ fontFamily: KIT_FONT_UI, fontSize: 26, fontWeight: 900, color: isAct ? acc : "#64748B", width: 34 }}>
                  {idx + 1}
                </div>
                <div style={{ fontFamily: kitFont(lang), fontSize: lang === "si" ? 31 : 34, fontWeight: 800, color: isAct ? "#FFFFFF" : "#CBD5E1", flex: 1 }}>
                  {row}
                </div>
                {isAct && (
                  <div style={{ width: 14, height: 14, borderRadius: 999, backgroundColor: acc, boxShadow: `0 0 16px ${acc}` }} />
                )}
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * 3. NEON PILL GRID (`neon_pill_grid`):
 *    High-energy glowing neon capsules + spinning circular directional arrow buttons (`video_3` 00:03)!
 */
export const NeonPillGridShot: React.FC<{
  headline: string;
  items?: string[];
  theme: StyleTheme;
  lang: string;
}> = ({ headline, items, theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const acc2 = theme.accent2 || "#38BDF8";
  const danger = theme.danger || "#F43F5E";
  const words = (items && items.length >= 2 ? items : headline.split(/\s+/).filter(Boolean)).slice(0, 5);
  const sp = spring({ frame, fps, config: { damping: 11, stiffness: 260 } });
  const arrowRot1 = interpolate(sp, [0, 1], [-120, -45]) + Math.sin(frame * 0.18) * 14;
  const arrowRot2 = interpolate(sp, [0, 1], [120, 45]) - Math.sin(frame * 0.18) * 14;

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070B", justifyContent: "center", alignItems: "center", padding: "120px 44px 320px" }}>
      <div style={{ width: "100%", maxWidth: 940, display: "flex", flexDirection: "column", gap: 28, alignItems: "center" }}>
        {/* Row 1: Outlined Neon Capsule + Solid Glowing Circle */}
        <div style={{ display: "flex", gap: 24, alignItems: "center", justifyContent: "center", flexWrap: "wrap" }}>
          <div
            style={{
              padding: "24px 48px",
              borderRadius: 999,
              border: `5px solid ${acc}`,
              backgroundColor: `${acc}18`,
              boxShadow: `0 0 38px ${acc}55`,
              fontFamily: kitFont(lang),
              fontSize: lang === "si" ? 44 : 52,
              fontWeight: 900,
              color: acc,
              transform: `scale(${sp})`,
            }}
          >
            {words[0] || "FAST"}
          </div>
          <div
            style={{
              width: 148,
              height: 148,
              borderRadius: 999,
              backgroundColor: acc,
              boxShadow: `0 0 46px ${acc}88`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontFamily: kitFont(lang),
              fontSize: 34,
              fontWeight: 900,
              color: inkOnColor(acc),
              transform: `scale(${spring({ frame: Math.max(0, frame - 4), fps, config: { damping: 10, stiffness: 280 } })})`,
            }}
          >
            {(words[1] || "GO").slice(0, 8)}
          </div>
        </div>

        {/* Row 2: Glowing Red Arrow Circle + Danger Pill */}
        <div style={{ display: "flex", gap: 24, alignItems: "center", justifyContent: "center", flexWrap: "wrap" }}>
          <div
            style={{
              width: 136,
              height: 136,
              borderRadius: 999,
              backgroundColor: danger,
              boxShadow: `0 0 44px ${danger}99`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              transform: `rotate(${arrowRot1}deg) scale(${sp})`,
            }}
          >
            <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
              <line x1="5" y1="12" x2="19" y2="12" />
              <polyline points="12 5 19 12 12 19" />
            </svg>
          </div>
          <div
            style={{
              padding: "24px 46px",
              borderRadius: 999,
              border: `5px solid ${danger}`,
              backgroundColor: `${danger}22`,
              boxShadow: `0 0 36px ${danger}66`,
              fontFamily: kitFont(lang),
              fontSize: lang === "si" ? 42 : 50,
              fontWeight: 900,
              color: "#FFFFFF",
              transform: `scale(${spring({ frame: Math.max(0, frame - 6), fps, config: { damping: 11, stiffness: 250 } })})`,
            }}
          >
            {words[2] || headline}
          </div>
        </div>

        {/* Row 3: Accent2 Pill + Spinning Arrow */}
        <div style={{ display: "flex", gap: 24, alignItems: "center", justifyContent: "center", flexWrap: "wrap" }}>
          {words[3] && (
            <div
              style={{
                padding: "20px 42px",
                borderRadius: 999,
                border: `4px solid ${acc2}`,
                backgroundColor: `${acc2}1E`,
                boxShadow: `0 0 32px ${acc2}55`,
                fontFamily: kitFont(lang),
                fontSize: lang === "si" ? 38 : 44,
                fontWeight: 900,
                color: acc2,
              }}
            >
              {words.slice(3).join(" ")}
            </div>
          )}
          <div
            style={{
              width: 120,
              height: 120,
              borderRadius: 999,
              border: `5px solid ${acc2}`,
              backgroundColor: `${acc2}24`,
              boxShadow: `0 0 36px ${acc2}77`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              transform: `rotate(${arrowRot2}deg) scale(${sp})`,
            }}
          >
            <svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
              <line x1="5" y1="12" x2="19" y2="12" />
              <polyline points="12 5 19 12 12 19" />
            </svg>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * 4. CHAT BUBBLE ZOOM (`chat_bubble_zoom`):
 *    Blurred 3D smartphone lockscreen backdrop with crisp popping blue/accent chat bubble (`video_3` 00:08-00:10)!
 */
export const ChatBubbleZoomShot: React.FC<{
  appName?: string;
  headline: string;
  subtext?: string;
  theme: StyleTheme;
  lang: string;
}> = ({ appName, headline, subtext, theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 11, stiffness: 260 } });
  const zoom = interpolate(frame, [0, 65], [0.96, 1.07], { extrapolateRight: "clamp" });
  const bubbleCol = theme.accent2 || "#0EA5E9";

  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(145deg, #2A2018 0%, #141117 55%, #090C14 100%)",
        justifyContent: "center",
        alignItems: "center",
        overflow: "hidden",
      }}
    >
      {/* Blurred Background Phone Silhouette */}
      <div
        style={{
          position: "absolute",
          width: 680,
          height: 1320,
          borderRadius: 72,
          border: "14px solid rgba(255,255,255,0.12)",
          background: "linear-gradient(180deg, #1E293B 0%, #0B1120 100%)",
          transform: `translateX(-140px) rotate(-6deg) scale(${zoom})`,
          filter: "blur(7px)",
          opacity: 0.65,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          paddingTop: 120,
        }}
      >
        <div style={{ fontFamily: KIT_FONT_UI, fontSize: 168, fontWeight: 900, color: "rgba(255,255,255,0.22)", letterSpacing: -6 }}>
          11:54
        </div>
      </div>

      {/* Crisp Popping Foreground Chat Message */}
      <div
        style={{
          width: "88%",
          maxWidth: 880,
          display: "flex",
          flexDirection: "column",
          alignItems: "flex-end",
          gap: 18,
          transform: `scale(${interpolate(sp, [0, 1], [0.7, 1])}) translateY(${interpolate(sp, [0, 1], [60, 0])}px)`,
        }}
      >
        <div
          style={{
            alignSelf: "flex-start",
            backgroundColor: "rgba(255,255,255,0.94)",
            color: "#0F172A",
            padding: "16px 28px",
            borderRadius: "28px 28px 28px 8px",
            fontFamily: KIT_FONT_UI,
            fontSize: 24,
            fontWeight: 800,
            boxShadow: "0 18px 40px rgba(0,0,0,0.45)",
          }}
        >
          {appName || "GIGNILO LIVE"} • now
        </div>
        <div
          style={{
            background: `linear-gradient(135deg, ${bubbleCol} 0%, #2563EB 100%)`,
            color: "#FFFFFF",
            padding: "34px 44px",
            borderRadius: "38px 38px 10px 38px",
            boxShadow: `0 28px 64px rgba(37,99,235,0.48)`,
            fontFamily: kitFont(lang),
            fontSize: lang === "si" ? 48 : 54,
            fontWeight: 900,
            lineHeight: 1.24,
            maxWidth: "96%",
          }}
        >
          {headline}
        </div>
        {subtext && (
          <div
            style={{
              backgroundColor: "rgba(15,23,42,0.88)",
              border: `2px solid ${ensureVividAccent(theme.accent)}`,
              color: "#F8FAFC",
              padding: "16px 30px",
              borderRadius: 24,
              fontFamily: kitFont(lang),
              fontSize: 30,
              fontWeight: 700,
            }}
          >
            {subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/**
 * 5. TYPING NOTES (`typing_notes`):
 *    Clean light Apple Notes UI typing live with blinking amber cursor (`video_3` 00:13)!
 */
export const TypingNotesShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  theme: StyleTheme;
  lang: string;
}> = ({ badge, headline, subtext, theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 16, stiffness: 200 } });
  const body = subtext || headline;
  const chars = Math.max(2, Math.min(body.length, Math.floor(frame * 1.45)));
  const typed = body.slice(0, chars);
  const blink = Math.floor(frame / 10) % 2 === 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#FBFBFD", padding: "120px 64px 310px", justifyContent: "space-between" }}>
      {/* Top iOS Notes Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", opacity: sp }}>
        <div
          style={{
            width: 68,
            height: 68,
            borderRadius: 999,
            backgroundColor: "#F1F5F9",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: KIT_FONT_UI,
            fontSize: 34,
            fontWeight: 900,
            color: "#0F172A",
          }}
        >
          ‹
        </div>
        <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 800, color: "#D97706", letterSpacing: 1.5, textTransform: "uppercase" }}>
          {badge || "NOTES • LIVE"}
        </div>
        <div
          style={{
            padding: "12px 24px",
            borderRadius: 999,
            backgroundColor: "#F1F5F9",
            fontFamily: KIT_FONT_UI,
            fontSize: 22,
            fontWeight: 900,
            color: "#0F172A",
          }}
        >
          •••
        </div>
      </div>

      {/* Main Note Canvas */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column", justifyContent: "center", gap: 28, padding: "20px 10px" }}>
        <div style={{ fontFamily: kitFont(lang), fontSize: lang === "si" ? 64 : 74, fontWeight: 900, color: "#0B0F17", lineHeight: 1.15 }}>
          {headline}
        </div>
        {subtext && (
          <div style={{ fontFamily: kitFont(lang), fontSize: lang === "si" ? 44 : 48, fontWeight: 600, color: "#334155", lineHeight: 1.45 }}>
            {typed}
            <span
              style={{
                display: "inline-block",
                width: 6,
                height: 50,
                backgroundColor: "#F59E0B",
                marginLeft: 6,
                verticalAlign: "middle",
                opacity: blink ? 1 : 0,
              }}
            />
          </div>
        )}
      </div>

      {/* Bottom Floating Toolbar Pill */}
      <div
        style={{
          alignSelf: "center",
          backgroundColor: "#FFFFFF",
          border: "1px solid #E2E8F0",
          boxShadow: "0 16px 38px rgba(15,23,42,0.08)",
          borderRadius: 999,
          padding: "20px 48px",
          display: "flex",
          gap: 54,
          fontFamily: KIT_FONT_UI,
          fontSize: 30,
          fontWeight: 800,
          color: "#0F172A",
        }}
      >
        <span>Aa</span>
        <span>☑</span>
        <span>✎</span>
        <span style={{ color: "#D97706" }}>✦</span>
      </div>
    </AbsoluteFill>
  );
};

/**
 * 6. STEP CHECKLIST (`step_checklist`):
 *    Clean white vertical stepper card with glowing circular SVG icon nodes lighting up sequentially (`video_3` 00:15-00:18)!
 */
export const StepChecklistShot: React.FC<{
  badge?: string;
  headline?: string;
  items?: string[];
  theme: StyleTheme;
  lang: string;
}> = ({ badge, headline, items, theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const blue = "#0EA5E9";
  const rows = (items && items.length >= 2 ? items : [headline || "Fast Screen", "Zero Scams", "24/7 Live"]).slice(0, 4);
  const panX = interpolate(frame, [0, 70], [22, -14], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#F4F5F7", justifyContent: "center", alignItems: "center", padding: "120px 56px 310px" }}>
      <div
        style={{
          width: "100%",
          maxWidth: 920,
          backgroundColor: "#FFFFFF",
          borderRadius: 42,
          padding: "54px 48px",
          boxShadow: "0 30px 75px rgba(15,23,42,0.10)",
          border: "1px solid rgba(15,23,42,0.06)",
          transform: `translateX(${panX}px)`,
          display: "flex",
          flexDirection: "column",
          gap: 38,
        }}
      >
        {badge && (
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900, color: blue, letterSpacing: 2, textTransform: "uppercase" }}>
            {badge}
          </div>
        )}
        <div style={{ position: "relative", display: "flex", flexDirection: "column", gap: 42 }}>
          {/* Vertical Connecting Line */}
          <div
            style={{
              position: "absolute",
              left: 41,
              top: 36,
              bottom: 36,
              width: 6,
              backgroundColor: "#E2E8F0",
              borderRadius: 99,
            }}
          />
          <div
            style={{
              position: "absolute",
              left: 41,
              top: 36,
              height: `${interpolate(frame, [0, 46], [0, 82], { extrapolateRight: "clamp" })}%`,
              width: 6,
              backgroundColor: blue,
              borderRadius: 99,
            }}
          />
          {rows.map((txt, idx) => {
            const lit = frame >= idx * 11;
            const rSp = spring({ frame: Math.max(0, frame - idx * 11), fps, config: { damping: 12, stiffness: 250 } });
            return (
              <div key={idx} style={{ display: "flex", alignItems: "center", gap: 28, position: "relative", zIndex: 2 }}>
                <div
                  style={{
                    width: 86,
                    height: 86,
                    borderRadius: 999,
                    backgroundColor: lit ? blue : "#F1F5F9",
                    boxShadow: lit ? `0 12px 30px ${blue}66` : "none",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    flexShrink: 0,
                    transform: `scale(${lit ? interpolate(rSp, [0, 1], [0.75, 1]) : 0.92})`,
                  }}
                >
                  <svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke={lit ? "#FFFFFF" : "#94A3B8"} strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
                    {idx === 0 ? (
                      <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
                    ) : idx === 1 ? (
                      <polyline points="20 6 9 17 4 12" />
                    ) : (
                      <circle cx="12" cy="12" r="7" />
                    )}
                  </svg>
                </div>
                <div
                  style={{
                    fontFamily: kitFont(lang),
                    fontSize: lang === "si" ? 38 : 42,
                    fontWeight: 800,
                    color: lit ? "#0F172A" : "#94A3B8",
                    lineHeight: 1.25,
                    opacity: lit ? 1 : 0.45,
                  }}
                >
                  {txt}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * 7. SPARKLE POP (`sparkle_pop`):
 *    High-energy bright white flash with giant rotating 4-point neon sparkles around punchy text (`video_3` 00:20)!
 */
export const SparklePopShot: React.FC<{
  headline: string;
  subtext?: string;
  theme: StyleTheme;
  lang: string;
}> = ({ headline, subtext, theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const sp = spring({ frame, fps, config: { damping: 10, stiffness: 280 } });
  const rot1 = frame * 2.4;
  const rot2 = -frame * 3.1;
  const starPath = "M50 0 C54 34 66 46 100 50 C66 54 54 66 50 100 C46 66 34 54 0 50 C34 46 46 34 50 0 Z";

  return (
    <AbsoluteFill style={{ backgroundColor: "#F8FAFC", justifyContent: "center", alignItems: "center", overflow: "hidden", padding: "120px 64px 310px" }}>
      {/* Giant Top-Left 4-Point Neon Sparkle */}
      <svg
        width="480"
        height="480"
        viewBox="0 0 100 100"
        style={{ position: "absolute", top: 120, left: -110, transform: `rotate(${rot1}deg) scale(${sp})` }}
      >
        <path d={starPath} fill={acc} />
      </svg>

      {/* Giant Bottom-Right 4-Point Neon Sparkle */}
      <svg
        width="460"
        height="460"
        viewBox="0 0 100 100"
        style={{ position: "absolute", bottom: 320, right: -95, transform: `rotate(${rot2}deg) scale(${sp})` }}
      >
        <path d={starPath} fill={acc} />
      </svg>

      {/* Small Accent Sparkle */}
      <svg
        width="130"
        height="130"
        viewBox="0 0 100 100"
        style={{ position: "absolute", top: 520, right: 170, transform: `rotate(${rot1 * 1.4}deg) scale(${sp})` }}
      >
        <path d={starPath} fill={theme.accent2 || "#10B981"} />
      </svg>

      {/* Punchy Center Black Typography */}
      <div style={{ position: "relative", zIndex: 2, textAlign: "center", transform: `scale(${interpolate(sp, [0, 1], [0.74, 1])})` }}>
        <div
          style={{
            fontFamily: kitFont(lang),
            fontSize: lang === "si" ? 68 : 80,
            fontWeight: 900,
            color: "#090D16",
            lineHeight: 1.15,
            letterSpacing: -1.5,
          }}
        >
          {headline}
        </div>
        {subtext && (
          <div style={{ fontFamily: kitFont(lang), fontSize: 36, fontWeight: 700, color: "#334155", marginTop: 22 }}>
            {subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/**
 * 8. ECHO WALL (`echo_wall`):
 *    Repeating faded kinetic typography matrix wall where ONLY the active words flash bold (`video_3` 00:21)!
 */
export const EchoWallShot: React.FC<{
  headline: string;
  highlight?: string;
  theme: StyleTheme;
  lang: string;
}> = ({ headline, highlight, theme, lang }) => {
  const frame = useCurrentFrame();
  const acc = ensureVividAccent(theme.accent);
  const hlCol = "#15803D";
  const words = headline.split(/\s+/).filter(Boolean);
  const focus = highlight || words.slice(0, 2).join(" ");
  const rows = Array.from({ length: 11 });

  return (
    <AbsoluteFill style={{ backgroundColor: "#F6F7F9", justifyContent: "center", overflow: "hidden", padding: "60px 0 260px" }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        {rows.map((_, ri) => {
          const isHeroRow = ri === 4 || ri === 6;
          const shift = ((ri % 2 === 0 ? 1 : -1) * frame * 3.5) % 180;
          return (
            <div
              key={ri}
              style={{
                display: "flex",
                whiteSpace: "nowrap",
                gap: 28,
                justifyContent: "center",
                transform: `translateX(${shift}px)`,
                fontFamily: kitFont(lang),
                fontSize: lang === "si" ? 68 : 78,
                fontWeight: 900,
                lineHeight: 1.08,
                letterSpacing: -2,
              }}
            >
              <span style={{ color: "rgba(15,23,42,0.14)" }}>{headline}</span>
              <span
                style={{
                  color: isHeroRow ? (theme.preferDark ? hlCol : "#059669") : "rgba(15,23,42,0.16)",
                  textShadow: isHeroRow ? `0 0 28px ${acc}66` : "none",
                }}
              >
                {focus}
              </span>
              <span style={{ color: "rgba(15,23,42,0.14)" }}>{headline}</span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/**
 * 9. SOCIAL POST CARD (`social_post_card`):
 *    Dark X/Social composer card with live typing headline + embedded REAL photo/video + counters (`video_3` 00:26-00:28)!
 */
export const SocialPostCardShot: React.FC<{
  badge?: string;
  headline: string;
  mediaFile?: string;
  mediaType?: "video" | "image";
  theme: StyleTheme;
  lang: string;
}> = ({ badge, headline, mediaFile, mediaType, theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });
  const typedLen = Math.max(3, Math.min(headline.length, Math.floor(frame * 1.7)));
  const typed = headline.slice(0, typedLen);
  const likes = Math.floor(interpolate(frame, [0, 60], [1420, 3890], { extrapolateRight: "clamp" }));

  return (
    <AbsoluteFill style={{ backgroundColor: "#060B10", justifyContent: "center", alignItems: "center", padding: "110px 44px 310px" }}>
      <div
        style={{
          width: "100%",
          maxWidth: 960,
          borderRadius: 34,
          backgroundColor: "#0B1219",
          border: "2px solid rgba(255,255,255,0.14)",
          boxShadow: "0 36px 84px rgba(0,0,0,0.75)",
          padding: "36px 36px 28px",
          transform: `scale(${interpolate(sp, [0, 1], [0.88, 1])})`,
          display: "flex",
          flexDirection: "column",
          gap: 24,
        }}
      >
        {/* Top Row */}
        <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
          <div
            style={{
              width: 62,
              height: 62,
              borderRadius: 999,
              backgroundColor: acc,
              color: inkOnColor(acc),
              fontFamily: KIT_FONT_UI,
              fontSize: 32,
              fontWeight: 900,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            G
          </div>
          <div style={{ flex: 1 }}>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 26, fontWeight: 900, color: "#FFFFFF" }}>
              GIGNILO <span style={{ color: "#38BDF8" }}>●</span>
            </div>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 20, color: "#64748B" }}>{badge || "@gignilo • LIVE"}</div>
          </div>
          <div style={{ padding: "10px 26px", borderRadius: 999, backgroundColor: "#38BDF8", color: "#090D16", fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900 }}>
            Post
          </div>
        </div>

        {/* Live Typing Caption */}
        <div style={{ fontFamily: kitFont(lang), fontSize: lang === "si" ? 40 : 44, fontWeight: 800, color: "#F8FAFC", lineHeight: 1.3 }}>
          {typed}
          <span style={{ color: "#38BDF8", opacity: Math.floor(frame / 8) % 2 === 0 ? 1 : 0 }}>|</span>
        </div>

        {/* Embedded REAL Verified Photo / Video */}
        {mediaFile && (
          <div style={{ borderRadius: 24, overflow: "hidden" }}>
            <FramedMedia file={mediaFile} kind={detectMediaKind(mediaFile, mediaType)} height={520} accent={acc} />
          </div>
        )}

        {/* Animated Engagement Bar */}
        <div style={{ display: "flex", justifyContent: "space-between", paddingTop: 12, borderTop: "1px solid rgba(255,255,255,0.1)", fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 700, color: "#94A3B8" }}>
          <span>♥ {likes.toLocaleString()}</span>
          <span>↻ {Math.floor(likes * 0.14)}</span>
          <span>💬 {Math.floor(likes * 0.06)}</span>
          <span style={{ color: acc }}>LIVE</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * 10. CLAPPER FILMSTRIP (`clapper_filmstrip`):
 *     Camera viewfinder + animated film clapperboard + dropping 35mm film-negative frames + red underline (`video_3` 00:30-00:35)!
 */
export const ClapperFilmstripShot: React.FC<{
  badge?: string;
  headline: string;
  subtext?: string;
  mediaFile?: string;
  mediaType?: "video" | "image";
  mediaFile2?: string;
  mediaType2?: "video" | "image";
  theme: StyleTheme;
  lang: string;
}> = ({ badge, headline, subtext, mediaFile, mediaType, mediaFile2, mediaType2, theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 210 } });
  const clapAngle = interpolate(frame, [0, 8, 16], [-18, 0, 0], { extrapolateRight: "clamp" });
  const lineW = interpolate(frame, [10, 32], [0, 100], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });

  return (
    <AbsoluteFill style={{ backgroundColor: "#0E0F12", justifyContent: "space-between", padding: "95px 46px 300px" }}>
      {/* Camera Top Bar */}
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 800, color: "rgba(255,255,255,0.65)", letterSpacing: 2 }}>
        <span>● REC 4K 30FPS</span>
        <span style={{ color: acc }}>{badge || "SCENE TAKE 01"}</span>
      </div>

      {/* Film Clapperboard Card */}
      <div style={{ width: "100%", maxWidth: 960, alignSelf: "center", display: "flex", flexDirection: "column", gap: 36 }}>
        <div
          style={{
            borderRadius: 24,
            overflow: "hidden",
            backgroundColor: "#F3EFE6",
            boxShadow: "0 36px 80px rgba(0,0,0,0.72)",
            border: "4px solid #1E293B",
          }}
        >
          {/* Animated Clapper Top Bar */}
          <div
            style={{
              height: 62,
              background: "repeating-linear-gradient(-55deg, #111317 0px, #111317 34px, #F8FAFC 34px, #F8FAFC 68px)",
              transformOrigin: "left bottom",
              transform: `rotate(${clapAngle}deg)`,
            }}
          />
          {/* Slate Body with Dropping 35mm Film Frames */}
          <div style={{ padding: "34px 36px 40px", position: "relative" }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontFamily: KIT_FONT_UI, fontSize: 20, fontWeight: 900, color: "#475569", borderBottom: "2px solid #CBD5E1", paddingBottom: 12 }}>
              <span>PROD: GIGNILO</span>
              <span>ROLL: 24</span>
              <span>SCENE: LIVE</span>
            </div>

            {/* Highlighted Red Tape Label */}
            <div style={{ marginTop: 22, display: "inline-block", position: "relative" }}>
              <div
                style={{
                  backgroundColor: "#991B1B",
                  color: "#FFFFFF",
                  padding: "10px 26px",
                  fontFamily: kitFont(lang),
                  fontSize: lang === "si" ? 42 : 46,
                  fontWeight: 900,
                  borderRadius: 6,
                }}
              >
                {headline}
              </div>
              <div style={{ height: 6, width: `${lineW}%`, backgroundColor: "#EF4444", marginTop: 8, borderRadius: 99 }} />
            </div>

            {/* Dropping 35mm Film Frame Cutouts */}
            {(mediaFile || mediaFile2) && (
              <div style={{ display: "flex", gap: 22, marginTop: 28, justifyContent: "center" }}>
                {mediaFile && (
                  <div
                    style={{
                      width: 390,
                      padding: "18px 14px",
                      backgroundColor: "#111317",
                      borderRadius: 10,
                      transform: `rotate(-4deg) scale(${sp})`,
                      boxShadow: "0 18px 36px rgba(0,0,0,0.45)",
                    }}
                  >
                    <FramedMedia file={mediaFile} kind={detectMediaKind(mediaFile, mediaType)} height={240} accent={acc} />
                  </div>
                )}
                {mediaFile2 && mediaFile2 !== mediaFile && (
                  <div
                    style={{
                      width: 390,
                      padding: "18px 14px",
                      backgroundColor: "#111317",
                      borderRadius: 10,
                      transform: `rotate(5deg) scale(${spring({ frame: Math.max(0, frame - 6), fps, config: { damping: 12, stiffness: 220 } })})`,
                      boxShadow: "0 18px 36px rgba(0,0,0,0.45)",
                    }}
                  >
                    <FramedMedia file={mediaFile2} kind={detectMediaKind(mediaFile2, mediaType2)} height={240} accent={theme.accent2} />
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {subtext && (
          <div style={{ textAlign: "center" }}>
            <KineticWords text={subtext} size={lang === "si" ? 46 : 52} color="#FFFFFF" hlBg={acc} hlFg={inkOnColor(acc)} lang={lang} align="center" />
          </div>
        )}
      </div>

      {/* Camera Bottom Mode Strip */}
      <div style={{ display: "flex", justifyContent: "center", gap: 38, fontFamily: KIT_FONT_UI, fontSize: 20, fontWeight: 800, color: "rgba(255,255,255,0.45)" }}>
        <span>SLO-MO</span>
        <span>VIDEO</span>
        <span style={{ color: "#FACC15" }}>PHOTO</span>
        <span>PORTRAIT</span>
      </div>
    </AbsoluteFill>
  );
};
