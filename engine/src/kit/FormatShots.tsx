import React from "react";
import { AbsoluteFill, Easing, Img, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { VectorIcon } from "../components/VectorIcons";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";
import { KIT_FONT_UI, KineticWords, kitFont } from "./MotionKit";
import type { FormatArchetypeId, StyleTheme } from "./styles";

const RawMediaBox: React.FC<{ file?: string; kind?: "video" | "image"; zoomStart?: number; zoomEnd?: number }> = ({
  file,
  kind = "image",
  zoomStart = 1.02,
  zoomEnd = 1.1,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const sc = interpolate(frame, [0, Math.max(1, durationInFrames)], [zoomStart, zoomEnd], { extrapolateRight: "clamp" });
  if (file && kind === "video") {
    return <OffthreadVideo src={staticFile(`cache/${file}`)} startFrom={12} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${sc})` }} />;
  }
  if (file && kind === "image") {
    return <Img src={staticFile(`cache/${file}`)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${sc})` }} />;
  }
  return <div style={{ width: "100%", height: "100%", background: "linear-gradient(135deg, #121B2E, #090E18)" }} />;
};

// 1. DUAL 50/50 TOP-BOTTOM SPLIT VIDEO / PHOTO SCREEN (No boxes at all — full edge-to-edge energy!)
export const DualVideoSplitShot: React.FC<{
  topFile?: string;
  topKind?: "video" | "image";
  topLabel?: string;
  bottomFile?: string;
  bottomKind?: "video" | "image";
  bottomLabel?: string;
  centerBadge?: string;
  theme: StyleTheme;
  lang: string;
}> = ({ topFile, topKind, topLabel, bottomFile, bottomKind, bottomLabel, centerBadge = "VS", theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 260 } });
  const isSi = lang === "si";

  return (
    <AbsoluteFill style={{ backgroundColor: "#090D14" }}>
      {/* Top 50% Edge-to-Edge Media */}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: "50%", overflow: "hidden" }}>
        <RawMediaBox file={topFile} kind={topKind} zoomStart={1.03} zoomEnd={1.12} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(9,13,20,0.45) 0%, rgba(9,13,20,0.2) 60%, rgba(9,13,20,0.75) 100%)" }} />
        {topLabel && (
          <div style={{ position: "absolute", top: 170, left: 56, right: 56, fontFamily: kitFont(lang), fontSize: isSi ? 48 : 54, fontWeight: 800, color: "#FFFFFF", textShadow: "0 6px 24px rgba(0,0,0,0.9)" }}>
            {topLabel}
          </div>
        )}
      </div>

      {/* Bottom 50% Edge-to-Edge Media */}
      <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: "50%", overflow: "hidden" }}>
        <RawMediaBox file={bottomFile || topFile} kind={bottomKind || topKind} zoomStart={1.12} zoomEnd={1.03} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(9,13,20,0.72) 0%, rgba(9,13,20,0.22) 45%, rgba(9,13,20,0.86) 100%)" }} />
        {bottomLabel && (
          <div style={{ position: "absolute", top: 96, left: 56, right: 56, fontFamily: kitFont(lang), fontSize: isSi ? 48 : 54, fontWeight: 800, color: acc, textShadow: "0 6px 24px rgba(0,0,0,0.9)" }}>
            {bottomLabel}
          </div>
        )}
      </div>

      {/* Razor Center Divider Line + Pop Badge */}
      <div style={{ position: "absolute", top: "50%", left: 0, right: 0, height: 8, marginTop: -4, backgroundColor: acc, zIndex: 10 }} />
      <div
        style={{
          position: "absolute",
          top: "50%",
          left: "50%",
          transform: `translate(-50%, -50%) scale(${interpolate(sp, [0, 1], [0.4, 1])})`,
          backgroundColor: "#111317",
          border: `5px solid ${acc}`,
          color: acc,
          padding: "14px 36px",
          borderRadius: 999,
          fontFamily: KIT_FONT_UI,
          fontSize: 34,
          fontWeight: 900,
          zIndex: 12,
          boxShadow: "0 14px 40px rgba(0,0,0,0.5)",
        }}
      >
        {centerBadge}
      </div>
    </AbsoluteFill>
  );
};

// 2. POLAROID EVIDENCE STACK (Archival Photos Dropping Onto Desk One-by-One!)
export const PolaroidStackShot: React.FC<{
  headline?: string;
  highlight?: string;
  file1?: string;
  kind1?: "video" | "image";
  caption1?: string;
  file2?: string;
  kind2?: "video" | "image";
  caption2?: string;
  theme: StyleTheme;
  isDark: boolean;
  lang: string;
}> = ({ headline, highlight, file1, kind1, caption1, file2, kind2, caption2, theme, isDark, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const fg = isDark ? theme.inkDark : theme.inkLight;
  const sp1 = spring({ frame, fps, config: { damping: 12, stiffness: 220 } });
  const sp2 = spring({ frame: Math.max(0, frame - 10), fps, config: { damping: 12, stiffness: 220 } });
  const isSi = lang === "si";

  return (
    <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 26, alignItems: "center" }}>
      {headline && <KineticWords text={headline} highlight={highlight} size={isSi ? 50 : 56} color={fg} hlBg={acc} hlFg={accInk} lang={lang} align="center" />}
      <div style={{ position: "relative", width: "100%", height: 760 }}>
        {/* Polaroid #1 */}
        <div
          style={{
            position: "absolute",
            top: 10,
            left: 16,
            width: 610,
            backgroundColor: "#FFFDF8",
            padding: "20px 20px 58px",
            borderRadius: 8,
            boxShadow: "0 24px 55px rgba(0,0,0,0.32)",
            border: "2px solid rgba(0,0,0,0.12)",
            transform: `translateY(${interpolate(sp1, [0, 1], [-180, 0])}px) rotate(${interpolate(sp1, [0, 1], [-14, -5])}deg)`,
            opacity: sp1,
          }}
        >
          <div style={{ width: "100%", height: 390, overflow: "hidden", backgroundColor: "#111622" }}>
            <RawMediaBox file={file1} kind={kind1} />
          </div>
          <div style={{ marginTop: 18, fontFamily: kitFont(lang), fontSize: 30, fontWeight: 800, color: "#1C1917", textAlign: "center" }}>
            {caption1 || "ARCHIVE #01"}
          </div>
        </div>

        {/* Polaroid #2 dropping diagonally over bottom right */}
        <div
          style={{
            position: "absolute",
            bottom: 0,
            right: 12,
            width: 590,
            backgroundColor: "#FFFDF8",
            padding: "20px 20px 58px",
            borderRadius: 8,
            boxShadow: "0 28px 65px rgba(0,0,0,0.38)",
            border: "2px solid rgba(0,0,0,0.12)",
            transform: `translateY(${interpolate(sp2, [0, 1], [190, 0])}px) rotate(${interpolate(sp2, [0, 1], [15, 4.5])}deg)`,
            opacity: sp2,
          }}
        >
          <div style={{ width: "100%", height: 370, overflow: "hidden", backgroundColor: "#111622" }}>
            <RawMediaBox file={file2 || file1} kind={kind2 || kind1} />
          </div>
          <div style={{ marginTop: 18, fontFamily: kitFont(lang), fontSize: 30, fontWeight: 800, color: "#1C1917", textAlign: "center" }}>
            {caption2 || "EVIDENCE #02"}
          </div>
        </div>
      </div>
    </div>
  );
};

// 3. SLEEK SMARTPHONE NOTIFICATION / LIVE ALERT MOCKUP
export const PhoneNotificationShot: React.FC<{
  appName?: string;
  badge?: string;
  title?: string;
  body?: string;
  bubbleText?: string;
  theme: StyleTheme;
  lang: string;
}> = ({ appName = "GIGNILO", badge = "NEW ALERT", title, body, bubbleText, theme, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const isSi = lang === "si";
  const spPhone = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  const spNotif = spring({ frame: Math.max(0, frame - 8), fps, config: { damping: 12, stiffness: 280 } });
  const spBubble = spring({ frame: Math.max(0, frame - 16), fps, config: { damping: 12, stiffness: 260 } });

  return (
    <div style={{ width: "100%", display: "flex", justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          width: 760,
          height: 980,
          borderRadius: 58,
          backgroundColor: "#0A0E17",
          border: "10px solid #272E3D",
          boxShadow: `0 40px 90px rgba(0,0,0,0.45), 0 0 0 2px ${acc}33`,
          overflow: "hidden",
          padding: "26px 28px",
          boxSizing: "border-box",
          transform: `perspective(1200px) rotateY(${interpolate(spPhone, [0, 1], [14, -3])}deg) scale(${interpolate(spPhone, [0, 1], [0.88, 1])})`,
        }}
      >
        {/* Dynamic Island */}
        <div style={{ width: 150, height: 30, borderRadius: 999, backgroundColor: "#000000", margin: "0 auto 42px" }} />

        {/* Clock */}
        <div style={{ textAlign: "center", marginBottom: 42 }}>
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900, color: acc, letterSpacing: 2 }}>{appName.toUpperCase()}</div>
          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 108, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.0 }}>09:41</div>
        </div>

        {/* Animated Notification Card */}
        <div
          style={{
            backgroundColor: "rgba(255,255,255,0.96)",
            borderRadius: 28,
            padding: "28px 28px",
            boxShadow: "0 18px 45px rgba(0,0,0,0.4)",
            transform: `translateY(${interpolate(spNotif, [0, 1], [60, 0])}px) scale(${interpolate(spNotif, [0, 1], [0.9, 1])})`,
            opacity: spNotif,
            fontFamily: kitFont(lang),
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <div style={{ width: 42, height: 42, borderRadius: 12, backgroundColor: "#111317", color: acc, fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
              <span style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900, color: "#111317" }}>{appName}</span>
            </div>
            <span style={{ backgroundColor: acc, color: accInk, fontFamily: KIT_FONT_UI, fontSize: 19, fontWeight: 900, padding: "6px 14px", borderRadius: 999 }}>
              {badge}
            </span>
          </div>
          <div style={{ fontSize: isSi ? 36 : 38, fontWeight: 800, color: "#111317", lineHeight: 1.3, marginBottom: 10 }}>
            {title || (isSi ? "අලුත් Scam-Screened Alert එකක්" : "New Scam-Screened Alert")}
          </div>
          <div style={{ fontSize: isSi ? 29 : 31, fontWeight: 600, color: "#334155", lineHeight: 1.4 }}>
            {body || (isSi ? "Skill එකක් තිබුණත් නැතත් ඇත්ත jobs, tasks, gigs සහ bounties." : "Real jobs, starter tasks, gigs & bounties — $0 to apply.")}
          </div>
        </div>

        {/* Incoming Action Bubble */}
        {bubbleText && (
          <div
            style={{
              marginTop: 26,
              marginLeft: "auto",
              maxWidth: "86%",
              backgroundColor: theme.accent2 || "#2563EB",
              color: "#FFFFFF",
              borderRadius: "24px 24px 6px 24px",
              padding: "20px 26px",
              fontFamily: kitFont(lang),
              fontSize: isSi ? 29 : 31,
              fontWeight: 800,
              lineHeight: 1.35,
              transform: `translateY(${interpolate(spBubble, [0, 1], [40, 0])}px)`,
              opacity: spBubble,
            }}
          >
            {bubbleText}
          </div>
        )}
      </div>
    </div>
  );
};

// 4. EDITORIAL MAGAZINE PULL-QUOTE SPOTLIGHT (No box! Clean vertical bar + giant quotation!)
export const QuoteSpotlightShot: React.FC<{
  badge?: string;
  headline: string;
  highlight?: string;
  subtext?: string;
  theme: StyleTheme;
  isDark: boolean;
  lang: string;
}> = ({ badge, headline, highlight, subtext, theme, isDark, lang }) => {
  const frame = useCurrentFrame();
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const fg = isDark ? theme.inkDark : theme.inkLight;
  const barH = interpolate(frame, [0, 16], [0, 100], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const isSi = lang === "si";

  return (
    <div style={{ width: "100%", padding: "0 14px", boxSizing: "border-box" }}>
      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 160, fontWeight: 900, color: acc, lineHeight: 0.65, marginBottom: 18 }}>&ldquo;</div>
      <div style={{ display: "flex", gap: 28, alignItems: "stretch" }}>
        <div style={{ width: 10, borderRadius: 99, backgroundColor: isDark ? "rgba(255,255,255,0.12)" : "rgba(17,19,23,0.12)", flexShrink: 0, overflow: "hidden" }}>
          <div style={{ width: "100%", height: `${barH}%`, backgroundColor: acc }} />
        </div>
        <div style={{ flex: 1 }}>
          {badge && (
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 25, fontWeight: 900, color: isDark ? acc : theme.danger, letterSpacing: 1.5, marginBottom: 16 }}>
              {badge}
            </div>
          )}
          <KineticWords text={headline} highlight={highlight} size={isSi ? 60 : 68} color={fg} hlBg={acc} hlFg={accInk} lang={lang} />
          {subtext && (
            <div style={{ marginTop: 26, fontFamily: kitFont(lang), fontSize: isSi ? 34 : 36, fontWeight: 700, color: isDark ? "#CBD5E1" : "#475569", lineHeight: 1.4 }}>
              — {subtext}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// 5. HIGH-ENERGY SWISS KINETIC MARQUEE SLAM (Scrolling Diagonal Ticker Bands + Giant Hero Typography!)
export const KineticMarqueeShot: React.FC<{
  bgWord?: string;
  badge?: string;
  headline: string;
  highlight?: string;
  subtext?: string;
  theme: StyleTheme;
  isDark: boolean;
  lang: string;
}> = ({ bgWord = "FACT", badge, headline, highlight, subtext, theme, isDark, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const fg = isDark ? theme.inkDark : theme.inkLight;
  const shift = (frame * 9) % 520;
  const sp = spring({ frame, fps, config: { damping: 11, stiffness: 320 } });
  const isSi = lang === "si";
  const bandTxt = `${bgWord.toUpperCase()}  •  ${bgWord.toUpperCase()}  •  ${bgWord.toUpperCase()}  •  ${bgWord.toUpperCase()}  •  `;

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", overflow: "hidden" }}>
      {/* Top Scrolling Kinetic Ribbon */}
      <div
        style={{
          position: "absolute",
          top: 230,
          left: -120,
          right: -120,
          backgroundColor: acc,
          color: accInk,
          padding: "12px 0",
          transform: "rotate(-4deg)",
          fontFamily: KIT_FONT_UI,
          fontSize: 30,
          fontWeight: 900,
          whiteSpace: "nowrap",
          letterSpacing: 3,
        }}
      >
        <div style={{ transform: `translateX(-${shift}px)` }}>{bandTxt}{bandTxt}</div>
      </div>

      {/* Center Giant Explosive Kinetic Headline */}
      <div style={{ width: "100%", padding: "0 56px", boxSizing: "border-box", textAlign: "center", zIndex: 5, transform: `scale(${interpolate(sp, [0, 1], [0.8, 1])})` }}>
        {badge && (
          <div style={{ display: "inline-block", backgroundColor: theme.danger, color: "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 26, fontWeight: 900, padding: "9px 26px", borderRadius: 8, marginBottom: 24 }}>
            {badge}
          </div>
        )}
        <KineticWords text={headline} highlight={highlight} size={isSi ? 66 : 78} color={fg} hlBg={acc} hlFg={accInk} lang={lang} align="center" />
        {subtext && (
          <div style={{ marginTop: 24, fontFamily: kitFont(lang), fontSize: isSi ? 34 : 36, fontWeight: 700, color: isDark ? "#CBD5E1" : "#334155", lineHeight: 1.38 }}>
            {subtext}
          </div>
        )}
      </div>

      {/* Bottom Scrolling Opposite Ribbon */}
      <div
        style={{
          position: "absolute",
          bottom: 330,
          left: -120,
          right: -120,
          backgroundColor: isDark ? "#1E293B" : "#111317",
          color: "#FFFFFF",
          padding: "12px 0",
          transform: "rotate(3deg)",
          fontFamily: KIT_FONT_UI,
          fontSize: 28,
          fontWeight: 900,
          whiteSpace: "nowrap",
          letterSpacing: 3,
          opacity: 0.9,
        }}
      >
        <div style={{ transform: `translateX(${shift - 520}px)` }}>{bandTxt}{bandTxt}</div>
      </div>
    </AbsoluteFill>
  );
};

// 6. FOUR VISUALLY DISTINCT CLOSING / OUTRO STYLES (Never the exact same ending twice!)
export const FormatBrandOutro: React.FC<{
  formatId?: FormatArchetypeId;
  outroPill?: string;
  outroHandle?: string;
  outroSub?: string;
  theme: StyleTheme;
  isDark: boolean;
  lang: string;
}> = ({ formatId = "editorial_zine", outroPill, outroHandle, outroSub, theme, isDark, lang }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 260 } });
  const isSi = lang === "si";
  const handle = outroHandle || "@GigniloBot • Link in Bio";
  const sub = outroSub || (isSi ? "Jobs • Tasks • Gigs • Bounties • Free Scam Check" : "Jobs • Tasks • Gigs • Bounties • Free Scam Check");

  // Variant A: Swiss / Tech Search-Bar Typing CTA
  if (formatId === "swiss_poster" || formatId === "tech_terminal") {
    const typedLen = Math.floor(interpolate(frame, [2, 24], [0, handle.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
    return (
      <div style={{ width: "100%", textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center", gap: 28, transform: `scale(${interpolate(sp, [0, 1], [0.88, 1])})` }}>
        <div style={{ backgroundColor: acc, color: accInk, fontFamily: KIT_FONT_UI, fontSize: 28, fontWeight: 900, padding: "10px 28px", borderRadius: 999 }}>
          {outroPill || "GIGNILO • 100% FREE"}
        </div>
        <div style={{ fontFamily: kitFont(lang), fontSize: isSi ? 54 : 62, fontWeight: 900, color: isDark ? "#FFFFFF" : "#111317", lineHeight: 1.28 }}>
          {isSi ? "Bio Link එකෙන් දැන්ම Join වෙන්න" : "Start Free Via Link In Bio"}
        </div>
        <div style={{ width: "100%", backgroundColor: "#FFFFFF", border: `4px solid ${isDark ? acc : "#111317"}`, borderRadius: 999, padding: "18px 22px 18px 34px", display: "flex", justifyContent: "space-between", alignItems: "center", boxSizing: "border-box", boxShadow: "0 20px 55px rgba(0,0,0,0.3)" }}>
          <span style={{ fontFamily: KIT_FONT_UI, fontSize: 36, fontWeight: 900, color: "#111317" }}>{handle.slice(0, typedLen)}</span>
          <div style={{ width: 60, height: 60, borderRadius: "50%", backgroundColor: acc, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
            <VectorIcon kind="search" size={30} color={accInk} />
          </div>
        </div>
        <div style={{ fontFamily: kitFont(lang), fontSize: 30, fontWeight: 700, color: isDark ? "#CBD5E1" : "#334155" }}>{sub}</div>
      </div>
    );
  }

  // Variant B: Cinema Vox Sleek Frosted Glass Banner
  if (formatId === "cinema_vox" || formatId === "vibrant_creator") {
    return (
      <div style={{ width: "100%", backgroundColor: "rgba(15, 23, 42, 0.86)", border: `2.5px solid ${acc}`, borderRadius: 34, padding: "48px 38px", textAlign: "center", boxShadow: `0 30px 80px rgba(0,0,0,0.5), 0 0 60px ${acc}28`, transform: `translateY(${interpolate(sp, [0, 1], [50, 0])}px)` }}>
        <div style={{ display: "inline-flex", alignItems: "center", gap: 16, marginBottom: 24 }}>
          <div style={{ width: 68, height: 68, borderRadius: 18, backgroundColor: acc, color: accInk, fontFamily: KIT_FONT_UI, fontSize: 42, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
          <span style={{ fontFamily: KIT_FONT_UI, fontSize: 44, fontWeight: 900, color: "#FFFFFF", letterSpacing: 2 }}>GIGNILO</span>
        </div>
        <div style={{ fontFamily: kitFont(lang), fontSize: isSi ? 40 : 44, fontWeight: 800, color: "#FFFFFF", lineHeight: 1.35, marginBottom: 26 }}>
          {isSi ? "Skill එකක් තිබුණත් නැතත් — ඇත්ත jobs, tasks, gigs & bounties" : "Skill or no skill — real screened jobs, tasks, gigs & bounties"}
        </div>
        <div style={{ display: "inline-block", backgroundColor: acc, color: accInk, fontFamily: KIT_FONT_UI, fontSize: 34, fontWeight: 900, padding: "16px 36px", borderRadius: 999, marginBottom: 18 }}>
          {handle}
        </div>
        <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 800, color: "#94A3B8" }}>Telegram Channels • WhatsApp Channel • Free Scam Check</div>
      </div>
    );
  }

  // Variant C: Archival / Editorial Bold Monogram Badge
  return (
    <div style={{ width: "100%", textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${interpolate(sp, [0, 1], [0.88, 1])})` }}>
      <div style={{ width: 132, height: 132, borderRadius: 32, backgroundColor: "#FFFFFF", color: "#111317", fontFamily: KIT_FONT_UI, fontSize: 78, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 26, border: "4px solid #111317", boxShadow: `10px 10px 0px ${acc}` }}>
        G
      </div>
      <div style={{ backgroundColor: theme.danger, color: "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 30, fontWeight: 900, padding: "12px 34px", borderRadius: 999, marginBottom: 22 }}>
        {outroPill || "NEVER PAY TO APPLY"}
      </div>
      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 42, fontWeight: 900, color: isDark ? acc : "#111317", marginBottom: 14 }}>
        {handle}
      </div>
      <div style={{ fontFamily: kitFont(lang), fontSize: 30, fontWeight: 700, color: isDark ? "#CBD5E1" : "#334155", lineHeight: 1.35 }}>
        {sub}
      </div>
    </div>
  );
};
