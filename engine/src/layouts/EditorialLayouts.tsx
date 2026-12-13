import React from "react";
import { AbsoluteFill, Easing, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { VectorIcon } from "../components/VectorIcons";
import { FONT_LATIN, fontForLang, TYPE_SCALE } from "../fonts/fontRegistry";
import type { FactoryScene, ProofCardData, StyleDNA } from "../types";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";

/**
 * Clean Editorial Media Surface — subtle 1.00 -> 1.06 ease-in-out push-in (alternating direction),
 * ZERO neon borders, ZERO spinning rings, ZERO random background blur!
 */
const EditorialMedia: React.FC<{
  file?: string;
  type?: "video" | "image";
  idx: number;
  rounded?: boolean;
}> = ({ file, type, idx, rounded = false }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 1], {
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.quad),
  });
  const scale = idx % 2 === 0 ? interpolate(t, [0, 1], [1.0, 1.06]) : interpolate(t, [0, 1], [1.06, 1.0]);

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        borderRadius: rounded ? 24 : 0,
        overflow: "hidden",
        backgroundColor: "#12161F",
        position: "relative",
      }}
    >
      {file && type === "video" ? (
        <OffthreadVideo
          src={staticFile(`cache/${file}`)}
          startFrom={12}
          muted
          style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})` }}
        />
      ) : file && type === "image" ? (
        <Img
          src={staticFile(`cache/${file}`)}
          style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})` }}
        />
      ) : (
        <div style={{ width: "100%", height: "100%", backgroundColor: "#141923" }} />
      )}
    </div>
  );
};

/**
 * Clean Word-Reveal Headline (Blueprint 5.4: reveal by word/line, never muddy strokes or jitter!).
 */
const CleanHeadline: React.FC<{
  text?: string;
  highlight?: string;
  fontSize: number;
  color: string;
  accent: string;
  isSi: boolean;
  align?: "left" | "center";
}> = ({ text = "", highlight, fontSize, color, accent, isSi, align = "left" }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  const dy = interpolate(frame, [0, 10], [22, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });

  const renderInner = () => {
    if (!highlight || !text.includes(highlight)) return text;
    const parts = text.split(highlight);
    return (
      <>
        {parts[0]}
        <span style={{ color: accent }}>{highlight}</span>
        {parts.slice(1).join(highlight)}
      </>
    );
  };

  return (
    <div
      style={{
        fontSize,
        fontWeight: isSi ? 600 : 700,
        lineHeight: isSi ? 1.38 : 1.14,
        letterSpacing: isSi ? 0 : "-0.02em",
        color,
        textAlign: align,
        opacity,
        transform: `translateY(${dy}px)`,
      }}
    >
      {renderInner()}
    </div>
  );
};

/**
 * Hand-Built L4 Proof & UI Components (Strictly contained inside Region M: width 900, y 200..1060).
 * ZERO inline SVG slop, ZERO radar rings, ZERO collisions!
 */
const L4CardSurface: React.FC<{
  card: ProofCardData;
  scene: FactoryScene;
  isDark: boolean;
  isSi: boolean;
  accent: string;
  danger: string;
  idx: number;
}> = ({ card, scene, isDark, isSi, accent, danger, idx }) => {
  const frame = useCurrentFrame();
  const hlSweep = interpolate(frame, [6, 22], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const accInk = inkOnColor(accent);

  // 1) DOCUMENT HIGHLIGHT CARD (Archival crop + clean highlighter sweep strictly inside M!)
  if (card.kind === "document_highlight") {
    return (
      <div style={{ width: "100%", height: "100%", backgroundColor: "#FAF7F2", borderRadius: 24, padding: 38, display: "flex", flexDirection: "column", justifyContent: "space-between", boxShadow: "0 20px 50px rgba(0,0,0,0.22)" }}>
        <div>
          {card.doc_header && (
            <div style={{ fontSize: isSi ? 52 : 48, fontWeight: 700, color: "#52525B", borderBottom: "3px solid #E4E4E7", paddingBottom: 16, marginBottom: 28 }}>
              {card.doc_header}
            </div>
          )}
          {scene.media_file && (
            <div style={{ width: "100%", height: 340, marginBottom: 26 }}>
              <EditorialMedia file={scene.media_file} type={scene.media_type} idx={idx} rounded />
            </div>
          )}
          <div style={{ fontSize: isSi ? 58 : 54, fontWeight: 600, color: "#18181B", lineHeight: isSi ? 1.44 : 1.28 }}>
            {card.doc_highlight && card.doc_excerpt && card.doc_excerpt.includes(card.doc_highlight) ? (
              <>
                {card.doc_excerpt.split(card.doc_highlight)[0]}
                <span style={{ position: "relative", display: "inline", background: `linear-gradient(90deg, ${accent} ${hlSweep}%, transparent ${hlSweep}%)`, color: "#111317", padding: "2px 8px", borderRadius: 6 }}>
                  {card.doc_highlight}
                </span>
                {card.doc_excerpt.split(card.doc_highlight).slice(1).join(card.doc_highlight)}
              </>
            ) : (
              card.doc_excerpt || scene.subtext || ""
            )}
          </div>
        </div>
      </div>
    );
  }

  // 2) TYPED MYTH vs REALITY CLAIM CARD (ONLY place ✕ / ✓ is ever allowed!)
  if (card.kind === "myth_reality") {
    return (
      <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", gap: 32 }}>
        <div style={{ backgroundColor: isDark ? "#231216" : "#FFF1F2", borderLeft: `10px solid ${danger}`, borderRadius: 22, padding: "36px 38px" }}>
          <div style={{ fontFamily: FONT_LATIN, fontSize: 48, fontWeight: 700, color: danger, marginBottom: 14 }}>MYTH</div>
          <div style={{ fontSize: isSi ? 56 : 52, fontWeight: 600, color: isDark ? "#FFE4E6" : "#18181B", lineHeight: isSi ? 1.4 : 1.24 }}>
            {card.myth}
          </div>
        </div>
        <div style={{ backgroundColor: isDark ? "#10231B" : "#ECFDF5", borderLeft: "10px solid #16A34A", borderRadius: 22, padding: "36px 38px" }}>
          <div style={{ fontFamily: FONT_LATIN, fontSize: 48, fontWeight: 700, color: "#16A34A", marginBottom: 14 }}>REALITY</div>
          <div style={{ fontSize: isSi ? 56 : 52, fontWeight: 600, color: isDark ? "#ECFDF5" : "#18181B", lineHeight: isSi ? 1.4 : 1.24 }}>
            {card.reality}
          </div>
        </div>
      </div>
    );
  }

  // 3) CLEAN GIGNILO TELEGRAM / WHATSAPP / BOT PHONE MOCKUP (Real UX: Skill Qs + Free Scam Check + Channels!)
  if (card.kind === "phone_ui") {
    return (
      <div style={{ width: "100%", height: "100%", backgroundColor: "#11151E", borderRadius: 36, border: "8px solid #272B36", padding: 38, display: "flex", flexDirection: "column", justifyContent: "space-between", boxShadow: "0 24px 60px rgba(0,0,0,0.35)" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 18, borderBottom: "2px solid rgba(255,255,255,0.12)", paddingBottom: 22 }}>
          <div style={{ width: 64, height: 64, borderRadius: 16, backgroundColor: accent, color: accInk, fontFamily: FONT_LATIN, fontSize: 40, fontWeight: 800, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
          <div style={{ fontFamily: FONT_LATIN, fontSize: 48, fontWeight: 700, color: "#FFFFFF" }}>{card.app_name || "@GigniloBot"}</div>
        </div>

        <div style={{ backgroundColor: "#1B2230", borderRadius: 24, padding: 34 }}>
          <div style={{ fontSize: isSi ? 56 : 54, fontWeight: 600, color: "#FFFFFF", lineHeight: isSi ? 1.38 : 1.22, marginBottom: 18 }}>
            {card.msg_title || "Free Scam Check & Job Alerts"}
          </div>
          <div style={{ fontSize: isSi ? 50 : 48, fontWeight: 500, color: "#CBD5E1", lineHeight: isSi ? 1.42 : 1.28 }}>
            {card.msg_body || "Answer quick skill questions or tap Scam Check free."}
          </div>
        </div>

        <div style={{ backgroundColor: accent, color: accInk, borderRadius: 20, padding: "24px 32px", textAlign: "center", fontSize: isSi ? 52 : 48, fontWeight: 700 }}>
          {card.action_pill || "Scam Check • Free"}
        </div>
      </div>
    );
  }

  // 4) TABULAR HERO NUMBER REVEAL (168px strictly per Blueprint 5.4!)
  if (card.kind === "number_reveal") {
    return (
      <div style={{ width: "100%", height: "100%", backgroundColor: isDark ? "#131720" : "#FFFFFF", borderRadius: 28, padding: 48, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
        <div style={{ fontFamily: FONT_LATIN, fontVariantNumeric: "tabular-nums", fontSize: TYPE_SCALE.heroNumber, fontWeight: 800, color: accent, lineHeight: 1.0, marginBottom: 28 }}>
          {card.hero_number || "$20M"}
        </div>
        <div style={{ fontSize: isSi ? 62 : 56, fontWeight: 600, color: isDark ? "#F8FAFC" : "#111317", lineHeight: isSi ? 1.4 : 1.24 }}>
          {card.hero_label || scene.subtext || ""}
        </div>
      </div>
    );
  }

  // 5) CLEAN CHECKLIST (Max 3 short items, >=52px!)
  if (card.kind === "checklist") {
    return (
      <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", gap: 26 }}>
        {(card.items || []).slice(0, 3).map((item, i) => (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 24, backgroundColor: isDark ? "#151B26" : "#FFFFFF", borderRadius: 22, padding: "28px 32px" }}>
            <div style={{ width: 64, height: 64, borderRadius: 16, backgroundColor: accent, color: accInk, fontFamily: FONT_LATIN, fontSize: 40, fontWeight: 800, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
              {i + 1}
            </div>
            <div style={{ fontSize: isSi ? 52 : 48, fontWeight: 600, color: isDark ? "#F8FAFC" : "#111317", lineHeight: isSi ? 1.38 : 1.24 }}>
              {item}
            </div>
          </div>
        ))}
      </div>
    );
  }

  // 6) CLEAN END CARD (Telegram Channels + WhatsApp Channel + @GigniloBot Scam Check!)
  return (
    <div style={{ width: "100%", height: "100%", backgroundColor: "#11151E", borderRadius: 32, padding: 44, display: "flex", flexDirection: "column", justifyContent: "space-between", alignItems: "center", textAlign: "center" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
        <div style={{ width: 76, height: 76, borderRadius: 20, backgroundColor: accent, color: accInk, fontFamily: FONT_LATIN, fontSize: 48, fontWeight: 800, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
        <div style={{ fontFamily: FONT_LATIN, fontSize: 56, fontWeight: 800, color: "#FFFFFF" }}>GIGNILO</div>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 22, width: "100%" }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 18, backgroundColor: "#1B2333", borderRadius: 20, padding: "22px 28px" }}>
          <VectorIcon kind="globe" size={44} color="#38BDF8" />
          <VectorIcon kind="whatsapp" size={44} color="#22C55E" />
          <span style={{ fontSize: isSi ? 52 : 48, fontWeight: 600, color: "#FFFFFF" }}>
            {card.channels_line || "Telegram + WhatsApp"}
          </span>
        </div>

        <div style={{ backgroundColor: accent, color: accInk, borderRadius: 22, padding: "24px 32px", fontFamily: FONT_LATIN, fontSize: 54, fontWeight: 800 }}>
          {card.bot_handle || "@GigniloBot"}
        </div>
      </div>

      <div style={{ fontSize: isSi ? 52 : 48, fontWeight: 600, color: "#E2E8F0", lineHeight: isSi ? 1.38 : 1.24 }}>
        {card.cta_benefit || "Free Scam Check • Link in Bio"}
      </div>
    </div>
  );
};

/**
 * Master L1–L4 Zero-Collision Scene Renderer (Blueprint Section 5.3).
 * Safe Zones locked:
 *   Region M (Media / Card): x 72..972 (width 900), y 200..1060 (height 860)
 *   Region H (Headline):     x 72..972 (width 900), y 1085..1255 (L2/L4) OR y 420..1180 (L3)
 *   Region C (Caption Bar):  y 1280..1480 (rendered cleanly on top by FactoryComposition!)
 */
export const EditorialLayoutView: React.FC<{
  scene: FactoryScene;
  dna: StyleDNA;
  lang: string;
  idx: number;
}> = ({ scene, dna, lang, idx }) => {
  const isSi = lang === "si";
  const isDark = scene.mode !== "light";
  const bg = isDark ? (dna.palette?.bg?.[1] || "#0D1017") : (dna.palette?.bg?.[0] || "#F4F1EA");
  const fg = isDark ? (dna.palette?.fg?.[1] || "#F8FAFC") : (dna.palette?.fg?.[0] || "#141416");
  const accent = ensureVividAccent(dna.palette?.accent?.[0], "#FFD60A");
  const danger = dna.palette?.roles?.danger || "#DC2626";
  const fontFam = fontForLang(lang);

  // L1: FULL-BLEED MEDIA + CLEAN LOWER SCRIM (ZERO overlapping headline box!)
  if (scene.layout === "L1") {
    return (
      <AbsoluteFill style={{ fontFamily: fontFam, backgroundColor: "#0D1017" }}>
        <EditorialMedia file={scene.media_file} type={scene.media_type} idx={idx} rounded={false} />
        {/* Blueprint 5.4: 0 -> 68% lower scrim over bottom 45% for effortless caption legibility */}
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.18) 0%, rgba(0,0,0,0.0) 48%, rgba(0,0,0,0.72) 100%)", pointerEvents: "none" }} />
        {scene.badge && (
          <div style={{ position: "absolute", top: 200, left: 72, backgroundColor: "rgba(10,12,16,0.84)", color: "#FFFFFF", padding: "14px 28px", borderRadius: 14, fontSize: isSi ? TYPE_SCALE.badgeSinhala : TYPE_SCALE.badgeLatin, fontWeight: 600 }}>
            {scene.badge}
          </div>
        )}
      </AbsoluteFill>
    );
  }

  // L2: EDITORIAL PANEL (Media strictly in M: y 200..1040, Headline strictly in H: y 1075..1255)
  if (scene.layout === "L2") {
    return (
      <AbsoluteFill style={{ fontFamily: fontFam, backgroundColor: bg }}>
        {scene.badge && (
          <div style={{ position: "absolute", top: 112, left: 72, fontSize: isSi ? TYPE_SCALE.badgeSinhala : TYPE_SCALE.badgeLatin, fontWeight: 600, color: isDark ? accent : danger }}>
            {scene.badge}
          </div>
        )}
        <div style={{ position: "absolute", top: 200, left: 72, width: 900, height: 840 }}>
          <EditorialMedia file={scene.media_file} type={scene.media_type} idx={idx} rounded />
        </div>
        {scene.headline && (
          <div style={{ position: "absolute", top: 1075, left: 72, width: 900, height: 185, display: "flex", alignItems: "center" }}>
            <CleanHeadline
              text={scene.headline}
              highlight={scene.highlight}
              fontSize={isSi ? TYPE_SCALE.panelHeadlineSinhala : TYPE_SCALE.panelHeadlineLatin}
              color={fg}
              accent={isDark ? accent : danger}
              isSi={isSi}
            />
          </div>
        )}
      </AbsoluteFill>
    );
  }

  // L4: STRUCTURED PROOF / CLAIM / UI CARD (Strictly in M: y 200..1050, optional 1-line headline in H)
  if (scene.layout === "L4" && scene.card) {
    return (
      <AbsoluteFill style={{ fontFamily: fontFam, backgroundColor: bg }}>
        {scene.badge && (
          <div style={{ position: "absolute", top: 112, left: 72, fontSize: isSi ? TYPE_SCALE.badgeSinhala : TYPE_SCALE.badgeLatin, fontWeight: 600, color: isDark ? accent : danger }}>
            {scene.badge}
          </div>
        )}
        <div style={{ position: "absolute", top: 200, left: 72, width: 900, height: 850 }}>
          <L4CardSurface card={scene.card} scene={scene} isDark={isDark} isSi={isSi} accent={accent} danger={danger} idx={idx} />
        </div>
        {scene.headline && (
          <div style={{ position: "absolute", top: 1080, left: 72, width: 900, height: 180, display: "flex", alignItems: "center" }}>
            <CleanHeadline
              text={scene.headline}
              highlight={scene.highlight}
              fontSize={isSi ? TYPE_SCALE.panelHeadlineSinhala : TYPE_SCALE.panelHeadlineLatin}
              color={fg}
              accent={isDark ? accent : danger}
              isSi={isSi}
            />
          </div>
        )}
      </AbsoluteFill>
    );
  }

  // L3: CLEAN TYPOGRAPHIC SCENE (Matte solid editorial canvas, oversized headline centered in H: y 380..1180)
  return (
    <AbsoluteFill style={{ fontFamily: fontFam, backgroundColor: bg }}>
      <div style={{ position: "absolute", top: 320, left: 72, width: 900, height: 880, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 36 }}>
        {scene.badge && (
          <div style={{ fontSize: isSi ? TYPE_SCALE.badgeSinhala : TYPE_SCALE.badgeLatin, fontWeight: 600, color: isDark ? accent : danger }}>
            {scene.badge}
          </div>
        )}
        <CleanHeadline
          text={scene.headline || ""}
          highlight={scene.highlight}
          fontSize={isSi ? TYPE_SCALE.headlineSinhala : TYPE_SCALE.headlineLatin}
          color={fg}
          accent={isDark ? accent : danger}
          isSi={isSi}
          align="center"
        />
        {scene.subtext && (
          <div style={{ fontSize: isSi ? 56 : 52, fontWeight: 500, color: fg, opacity: 0.78, textAlign: "center", lineHeight: isSi ? 1.42 : 1.28 }}>
            {scene.subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
