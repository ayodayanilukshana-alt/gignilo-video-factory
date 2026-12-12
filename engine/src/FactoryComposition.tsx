import React from "react";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadSinhala } from "@remotion/google-fonts/NotoSansSinhala";
import {
  AbsoluteFill,
  Easing,
  Sequence,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { BrollLayer } from "./components/BrollLayer";
import { BarChartGraphic, DomainCompareGraphic, MapRouteGraphic } from "./components/EditorialGraphics";
import { KineticCaptionBar } from "./components/KineticCaptionBar";
import { RegionBadge } from "./components/RegionBadge";
import { ViewfinderChrome } from "./components/ViewfinderChrome";
import type { FactoryProps, FactoryScene, StyleDNA, TransitionType } from "./types";

const { fontFamily: interFont } = loadInter("normal", { weights: ["500", "700", "800", "900"], subsets: ["latin"] });
const { fontFamily: sinhalaFont } = loadSinhala("normal", { weights: ["500", "700", "800", "900"], subsets: ["sinhala"] });

const LIME = "#D4FF00";
const RED = "#E43D40";
const PAPER = "#EFECE6";
const ALERT_BG = "#F6E5E6";
const INK = "#111317";
const DARK = "#0B111C";

const FastTransition: React.FC<{ type?: TransitionType; children: React.ReactNode }> = ({
  type = "whip-left",
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (type === "whip-left") {
    const sp = spring({ frame, fps, config: { damping: 16, stiffness: 320, mass: 0.45 } });
    return <AbsoluteFill style={{ transform: `translateX(${interpolate(sp, [0, 1], [1080, 0])}px)` }}>{children}</AbsoluteFill>;
  }
  if (type === "whip-up") {
    const sp = spring({ frame, fps, config: { damping: 16, stiffness: 300, mass: 0.45 } });
    return <AbsoluteFill style={{ transform: `translateY(${interpolate(sp, [0, 1], [1100, 0])}px)` }}>{children}</AbsoluteFill>;
  }
  if (type === "zoom-punch") {
    const sp = spring({ frame, fps, config: { damping: 14, stiffness: 280, mass: 0.5 } });
    return <AbsoluteFill style={{ transform: `scale(${interpolate(sp, [0, 1], [1.22, 1])})` }}>{children}</AbsoluteFill>;
  }
  if (type === "flash-cut") {
    const fl = interpolate(frame, [0, 2, 7], [0.85, 0.45, 0], { extrapolateRight: "clamp" });
    return (
      <AbsoluteFill>
        {children}
        {fl > 0.01 && <AbsoluteFill style={{ backgroundColor: "#FFFFFF", opacity: fl, pointerEvents: "none" }} />}
      </AbsoluteFill>
    );
  }
  return <AbsoluteFill>{children}</AbsoluteFill>;
};

const PaperGridSurface: React.FC<{ mode: "light" | "dark" | "alert" }> = ({ mode }) => {
  const bg = mode === "dark" ? DARK : mode === "alert" ? ALERT_BG : PAPER;
  const line = mode === "dark" ? "rgba(255,255,255,0.055)" : "rgba(17,19,23,0.065)";
  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        backgroundImage: `linear-gradient(to right, ${line} 1px, transparent 1px), linear-gradient(to bottom, ${line} 1px, transparent 1px)`,
        backgroundSize: "52px 52px",
      }}
    />
  );
};

function renderHighlight(text: string, hl: string | undefined, bgCol: string, txtCol: string) {
  if (!hl || !text.includes(hl)) return text;
  const parts = text.split(hl);
  return (
    <>
      {parts[0]}
      <span style={{ background: bgCol, color: txtCol, padding: "2px 14px", borderRadius: 10, display: "inline-block" }}>
        {hl}
      </span>
      {parts.slice(1).join(hl)}
    </>
  );
}

const SceneRenderer: React.FC<{
  scene: FactoryScene;
  idx: number;
  dna: StyleDNA;
  lang: string;
  regionCode: "LK" | "IN" | "GLOBAL";
}> = ({ scene, idx, dna, lang, regionCode }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const isSi = lang === "si";
  const fontFam = isSi ? `${sinhalaFont}, ${interFont}, sans-serif` : `${interFont}, sans-serif`;
  const mode = scene.mode || "light";
  const isDark = mode === "dark" || scene.type.startsWith("broll-");
  const fg = isDark ? "#FFFFFF" : INK;
  const accent = dna.palette.accent[0] || LIME;
  const accent2 = dna.palette.accent[1] || "#2E86AB";

  const pop = spring({ frame, fps, config: { damping: 13, stiffness: 240, mass: 0.55 } });
  const push = interpolate(frame, [0, Math.max(1, durationInFrames)], [1, 1.055]);
  const shakeX = frame < 8 && (scene.type === "broll-hook" || scene.type === "sticker-alert") ? Math.sin(frame * 3.4) * (8 - frame) * 1.1 : 0;

  const rollNum =
    typeof scene.stat_num === "number"
      ? Math.round(interpolate(frame, [2, Math.round(fps * 0.7)], [0, scene.stat_num], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })).toLocaleString()
      : null;

  return (
    <AbsoluteFill style={{ fontFamily: fontFam, letterSpacing: isSi ? 0 : "-0.02em", overflow: "hidden", transform: `translateX(${shakeX}px)` }}>
      {/* BACKGROUND: Real B-Roll for documentary shots, Tactile Editorial Paper/Dark Grid for graphic shots */}
      {scene.type.startsWith("broll-") ? (
        <BrollLayer mediaFile={scene.media_file} mediaType={scene.media_type} darkness={0.54} danger={mode === "alert"} seed={idx + 1} />
      ) : scene.type === "split-impact" ? (
        <AbsoluteFill style={{ display: "flex", flexDirection: "row" }}>
          <div style={{ width: "50%", height: "100%", backgroundColor: mode === "alert" ? RED : LIME }} />
          <div style={{ width: "50%", height: "100%", backgroundColor: PAPER, backgroundImage: "linear-gradient(to right, rgba(17,19,23,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(17,19,23,0.06) 1px, transparent 1px)", backgroundSize: "52px 52px" }} />
        </AbsoluteFill>
      ) : (
        <PaperGridSurface mode={mode} />
      )}

      {/* FOREGROUND STAGE */}
      <AbsoluteFill style={{ padding: "175px 62px 210px", justifyContent: "center", alignItems: "center", transform: `scale(${push})` }}>
        {/* 1. BROLL-HOOK: Punchy Cinema Documentary Hook with Sticker Kicker */}
        {scene.type === "broll-hook" && (
          <div style={{ width: "100%", textAlign: "center", transform: `scale(${interpolate(pop, [0, 1], [0.84, 1])})` }}>
            {scene.kicker && (
              <div style={{ display: "inline-block", background: LIME, color: INK, border: `3px solid ${INK}`, boxShadow: `6px 6px 0px ${INK}`, fontWeight: 900, fontSize: 24, padding: "10px 24px", borderRadius: 12, marginBottom: 30, transform: "rotate(-2deg)" }}>
                {scene.kicker}
              </div>
            )}
            <div style={{ fontSize: isSi ? 66 : 80, fontWeight: 900, lineHeight: isSi ? 1.24 : 1.08, color: "#FFFFFF", textShadow: "0 12px 36px rgba(0,0,0,0.92)" }}>
              {renderHighlight(scene.headline || "", scene.highlight, LIME, INK)}
            </div>
            {scene.subtext && (
              <div style={{ marginTop: 26, display: "inline-block", background: "rgba(11,17,28,0.82)", border: `2px solid ${LIME}`, color: "#F8FAFC", padding: "14px 26px", borderRadius: 16, fontSize: 30, fontWeight: 800 }}>
                {scene.subtext}
              </div>
            )}
          </div>
        )}

        {/* 2. BROLL-STORY: Real Documentary Footage + Tactile Floating Editorial Strip */}
        {scene.type === "broll-story" && (
          <div style={{ width: "100%", transform: `translateY(${interpolate(pop, [0, 1], [48, 0])}px)` }}>
            {scene.kicker && (
              <div style={{ display: "inline-block", background: RED, color: "#FFFFFF", fontWeight: 900, fontSize: 22, padding: "8px 20px", borderRadius: 10, marginBottom: 22 }}>
                {scene.kicker}
              </div>
            )}
            <div style={{ background: "rgba(11,17,28,0.84)", border: `3px solid ${LIME}`, boxShadow: `10px 10px 0px ${LIME}`, borderRadius: 26, padding: "36px 38px", backdropFilter: "blur(8px)" }}>
              <div style={{ fontSize: isSi ? 50 : 58, fontWeight: 900, lineHeight: 1.24, color: "#FFFFFF" }}>
                {renderHighlight(scene.headline || "", scene.highlight, LIME, INK)}
              </div>
              {scene.subtext && <div style={{ marginTop: 18, fontSize: 28, fontWeight: 700, color: "#CBD5E1", lineHeight: 1.38 }}>{scene.subtext}</div>}
            </div>
          </div>
        )}

        {/* 3. BROLL-STAT: Massive Rolling Stat Directly Over Live Footage */}
        {scene.type === "broll-stat" && (
          <div style={{ width: "100%", textAlign: "center", transform: `scale(${interpolate(pop, [0, 1], [0.82, 1])})` }}>
            <div style={{ display: "inline-block", background: "rgba(11,17,28,0.84)", border: `3px solid ${LIME}`, boxShadow: `10px 10px 0px ${LIME}`, borderRadius: 34, padding: "46px 52px" }}>
              <div style={{ fontSize: 24, fontWeight: 900, color: "#94A3B8", letterSpacing: 2, marginBottom: 12 }}>{scene.kicker}</div>
              <div style={{ fontSize: 132, fontWeight: 900, color: LIME, lineHeight: 1.0, fontFamily: interFont, marginBottom: 16 }}>
                {rollNum !== null ? `${scene.stat_prefix || ""}${rollNum}${scene.stat_suffix || ""}` : scene.stat_value}
              </div>
              <div style={{ fontSize: isSi ? 44 : 50, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.22 }}>{scene.stat_label}</div>
              {scene.subtext && <div style={{ marginTop: 12, fontSize: 26, fontWeight: 700, color: "#CBD5E1" }}>{scene.subtext}</div>}
            </div>
          </div>
        )}

        {/* 4. SPLIT-IMPACT: Exact video_2.mp4 50/50 Electric Lime & Paper Dramatic Typography Cut! */}
        {scene.type === "split-impact" && (
          <div style={{ width: "100%", textAlign: "center", transform: `scale(${interpolate(pop, [0, 1], [0.82, 1])})` }}>
            {scene.kicker && (
              <div style={{ display: "inline-block", background: INK, color: LIME, fontFamily: interFont, fontWeight: 900, fontSize: 26, padding: "10px 26px", borderRadius: 10, marginBottom: 26, letterSpacing: 1.5 }}>
                {scene.kicker}
              </div>
            )}
            <div style={{ fontSize: isSi ? 72 : 94, fontWeight: 900, lineHeight: isSi ? 1.18 : 0.98, color: INK, textTransform: isSi ? "none" : "uppercase", marginBottom: 28 }}>
              {scene.headline}
            </div>
            {scene.subtext && (
              <div style={{ display: "inline-block", background: "#FFFFFF", color: INK, border: `3.5px solid ${INK}`, boxShadow: `8px 8px 0px ${INK}`, padding: "14px 30px", borderRadius: 14, fontSize: 32, fontWeight: 900 }}>
                {scene.subtext}
              </div>
            )}
          </div>
        )}

        {/* 5. STICKER-ALERT: Exact video_2.mp4 Tilted Crimson/Lime Offset-Shadow Sticker Slam! */}
        {scene.type === "sticker-alert" && (
          <div style={{ width: "100%", textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
            <div
              style={{
                transform: `rotate(-3.5deg) scale(${interpolate(pop, [0, 1], [1.4, 1])})`,
                background: RED,
                color: "#FFFFFF",
                border: `4px solid ${INK}`,
                boxShadow: `10px 10px 0px ${INK}`,
                borderRadius: 22,
                padding: "28px 46px",
                fontSize: isSi ? 60 : 76,
                fontWeight: 900,
                lineHeight: 1.12,
              }}
            >
              {scene.headline}
            </div>
            {scene.subtext && (
              <div
                style={{
                  transform: `rotate(1.5deg) translateY(${interpolate(pop, [0, 1], [34, 0])}px)`,
                  background: LIME,
                  color: INK,
                  border: `3.5px solid ${INK}`,
                  boxShadow: `8px 8px 0px ${INK}`,
                  borderRadius: 14,
                  padding: "14px 30px",
                  fontSize: 34,
                  fontWeight: 900,
                }}
              >
                {scene.subtext}
              </div>
            )}
          </div>
        )}

        {/* 6. QUOTE-CARD: Crisp Tactile Editorial Fact Card with Neon Offset Shadow */}
        {scene.type === "quote-card" && (
          <div style={{ width: "100%", transform: `rotate(-1.2deg) scale(${interpolate(pop, [0, 1], [0.88, 1])})`, background: "#FFFFFF", color: INK, border: `3.5px solid ${INK}`, boxShadow: `12px 12px 0px ${LIME}`, borderRadius: 28, padding: "40px 38px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: `3px solid ${INK}`, paddingBottom: 14, marginBottom: 22 }}>
              <span style={{ background: RED, color: "#FFFFFF", fontWeight: 900, fontSize: 20, padding: "6px 14px", borderRadius: 8 }}>{scene.kicker || "VERIFIED FACT"}</span>
              <span style={{ fontFamily: interFont, fontSize: 18, fontWeight: 800, color: "#64748B" }}>DOCUMENTED RECORD</span>
            </div>
            <div style={{ fontSize: isSi ? 44 : 50, fontWeight: 900, lineHeight: 1.28, color: INK }}>
              {renderHighlight(scene.headline || "", scene.highlight, LIME, INK)}
            </div>
            {scene.subtext && <div style={{ marginTop: 18, fontSize: 26, fontWeight: 700, color: "#334155", lineHeight: 1.38 }}>{scene.subtext}</div>}
            {scene.source_credit && <div style={{ marginTop: 18, fontSize: 20, fontWeight: 800, color: accent2 }}>Source: {scene.source_credit}</div>}
          </div>
        )}

        {/* 7. CHART-BAR */}
        {scene.type === "chart-bar" && (
          <div style={{ width: "100%", background: "#FFFFFF", border: `3.5px solid ${INK}`, boxShadow: `12px 12px 0px ${LIME}`, borderRadius: 28, padding: "38px 36px" }}>
            <div style={{ fontSize: 22, fontWeight: 900, color: RED, marginBottom: 8 }}>{scene.kicker}</div>
            <div style={{ fontSize: isSi ? 44 : 50, fontWeight: 900, color: INK, lineHeight: 1.2, marginBottom: 28 }}>{scene.headline}</div>
            <BarChartGraphic bars={scene.bars || []} accent={LIME} accent2="#2563EB" fg={INK} isDark={false} />
          </div>
        )}

        {/* 8. MAP-ROUTE */}
        {scene.type === "map-route" && (
          <div style={{ width: "100%" }}>
            <div style={{ fontSize: 22, fontWeight: 900, color: isDark ? LIME : accent2, marginBottom: 8 }}>{scene.kicker}</div>
            <div style={{ fontSize: isSi ? 44 : 50, fontWeight: 900, color: fg, lineHeight: 1.2, marginBottom: 22 }}>{scene.headline}</div>
            <MapRouteGraphic nodes={scene.nodes || ["Colombo", "Singapore", "London", "US"]} badge={scene.route_badge} accent={LIME} accent2="#38BDF8" fg={fg} isDark={isDark} />
          </div>
        )}

        {/* 9. DOMAIN-COMPARE */}
        {scene.type === "domain-compare" && (
          <div style={{ width: "100%" }}>
            <div style={{ fontSize: 22, fontWeight: 900, color: RED, marginBottom: 8 }}>{scene.kicker}</div>
            <div style={{ fontSize: isSi ? 44 : 50, fontWeight: 900, color: fg, lineHeight: 1.2, marginBottom: 24 }}>{scene.headline}</div>
            <DomainCompareGraphic
              badUrl={scene.bad_url || "wa-task-bonus.xyz/pay"}
              badNote={scene.bad_note || "Registration / deposit fee = 100% SCAM"}
              goodUrl={scene.good_url || "company.com/careers"}
              goodNote={scene.good_note || "Official employer careers portal — $0 fee"}
              accent={LIME}
              danger={RED}
              fg={fg}
              isDark={isDark}
            />
          </div>
        )}

        {/* 10. TELEGRAM-CARD: Crisp High-Contrast Job Card (Exact video_2.mp4 Twilio/Afresh Card Style!) */}
        {scene.type === "telegram-card" && (
          <div style={{ width: "100%", transform: `translateY(${interpolate(pop, [0, 1], [54, 0])}px)`, background: "#FFFFFF", color: INK, border: `4px solid ${INK}`, boxShadow: `12px 12px 0px ${LIME}`, borderRadius: 30, padding: "36px 34px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
              <span style={{ background: LIME, color: INK, border: `2.5px solid ${INK}`, fontWeight: 900, fontSize: 19, padding: "6px 16px", borderRadius: 999 }}>{scene.kicker || "SCREENED OPENING"}</span>
              <RegionBadge code={regionCode} />
            </div>
            <div style={{ fontSize: 24, fontWeight: 800, color: "#64748B", marginBottom: 6 }}>{scene.company}</div>
            <div style={{ fontSize: isSi ? 44 : 48, fontWeight: 900, color: INK, lineHeight: 1.18, marginBottom: 22 }}>{scene.job_title}</div>
            {scene.pay && (
              <div style={{ background: INK, color: LIME, borderRadius: 18, padding: "20px 26px", marginBottom: 18 }}>
                <div style={{ fontSize: 17, fontWeight: 800, color: "#94A3B8", letterSpacing: 1.4, marginBottom: 4 }}>LISTED COMPENSATION / LANE</div>
                <div style={{ fontSize: 38, fontWeight: 900, fontFamily: interFont }}>{scene.pay}</div>
              </div>
            )}
            {scene.subtext && <div style={{ fontSize: 25, fontWeight: 700, color: "#334155", lineHeight: 1.38 }}>{scene.subtext}</div>}
          </div>
        )}

        {/* 11. CHANNELS-HUB (NEW!): Explains WHAT GIGNILO IS + Shows Telegram Channels + @GigniloBot! */}
        {scene.type === "channels-hub" && (
          <div style={{ width: "100%", transform: `scale(${interpolate(pop, [0, 1], [0.9, 1])})`, background: "#FFFFFF", color: INK, border: `4px solid ${INK}`, boxShadow: `12px 12px 0px ${LIME}`, borderRadius: 32, padding: "34px 32px" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 14 }}>
              <div style={{ width: 54, height: 54, borderRadius: 14, background: INK, color: LIME, fontWeight: 900, fontSize: 32, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: interFont }}>G</div>
              <div>
                <div style={{ fontSize: 32, fontWeight: 900, color: INK, fontFamily: interFont }}>GIGNILO NETWORK</div>
                <div style={{ fontSize: 20, fontWeight: 800, color: "#0284C7" }}>{scene.kicker || "FREE TELEGRAM CHANNELS + BOT"}</div>
              </div>
            </div>
            {scene.headline && <div style={{ fontSize: isSi ? 30 : 32, fontWeight: 800, color: "#1E293B", lineHeight: 1.32, marginBottom: 20 }}>{scene.headline}</div>}
            <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
              {(scene.channels || []).map((ch, i) => {
                const sp = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 14, stiffness: 220 } });
                return (
                  <div key={i} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12, background: i === 0 ? LIME : "#F1F5F9", border: `2.5px solid ${INK}`, borderRadius: 16, padding: "16px 20px", transform: `translateX(${interpolate(sp, [0, 1], [-36, 0])}px)`, opacity: sp }}>
                    <div>
                      <div style={{ fontSize: 26, fontWeight: 900, color: INK }}>{ch.name}</div>
                      <div style={{ fontSize: 20, fontWeight: 700, color: "#334155" }}>{ch.desc}</div>
                    </div>
                    <span style={{ background: INK, color: LIME, fontWeight: 900, fontSize: 18, padding: "6px 14px", borderRadius: 999, fontFamily: interFont, flexShrink: 0 }}>{ch.tag}</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* 12. OUTRO-BRAND: Crisp Dark Closing with BOTH Channels + Bot Links Clear! */}
        {scene.type === "outro-brand" && (
          <div style={{ width: "100%", textAlign: "center", transform: `scale(${interpolate(pop, [0, 1], [0.86, 1])})` }}>
            <div style={{ width: 126, height: 126, borderRadius: 30, background: "#FFFFFF", border: `4px solid ${LIME}`, color: INK, fontWeight: 900, fontSize: 72, display: "flex", alignItems: "center", justifyContent: "center", margin: "0 auto 26px", boxShadow: `0 0 46px ${LIME}44`, fontFamily: interFont }}>G</div>
            <div style={{ display: "inline-block", background: RED, color: "#FFFFFF", fontWeight: 900, fontSize: 30, padding: "10px 30px", borderRadius: 999, marginBottom: 22 }}>
              {scene.kicker || "NEVER PAY TO APPLY"}
            </div>
            <div style={{ fontSize: isSi ? 44 : 52, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.2, marginBottom: 16 }}>{scene.headline}</div>
            <div style={{ fontSize: 28, fontWeight: 700, color: "#CBD5E1", lineHeight: 1.4, marginBottom: 28 }}>{scene.subtext}</div>
            <div style={{ display: "inline-block", background: LIME, color: INK, fontWeight: 900, fontSize: 36, padding: "16px 40px", borderRadius: 999, fontFamily: interFont, marginBottom: 16 }}>
              {scene.handle || "@GigniloBot • Links Below"}
            </div>
            {scene.channels_note && <div style={{ fontSize: 24, fontWeight: 800, color: LIME }}>{scene.channels_note}</div>}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const FactoryComposition: React.FC<FactoryProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  let cursor = 0;
  const timeline = (props.scenes || []).map((sc, i) => {
    const start = cursor;
    const isLast = i === props.scenes.length - 1;
    const dur = isLast ? Math.max(24, durationInFrames - start) : Math.max(20, Math.round(sc.duration_s * fps));
    cursor += dur;
    return { sc, start, dur, idx: i };
  });

  const active = timeline.find((t) => frame >= t.start && frame < t.start + t.dur) || timeline[0];
  const activeScene = active?.sc;
  const isDark = Boolean(activeScene && (activeScene.mode === "dark" || activeScene.type.startsWith("broll-")));
  const showFooter = Boolean(activeScene && ["telegram-card", "channels-hub", "outro-brand"].includes(activeScene.type));
  const fontFam = props.lang === "si" ? `${sinhalaFont}, ${interFont}, sans-serif` : `${interFont}, sans-serif`;

  return (
    <AbsoluteFill style={{ backgroundColor: DARK }}>
      {timeline.map(({ sc, start, dur, idx }) => (
        <Sequence key={sc.id || idx} from={start} durationInFrames={dur}>
          <FastTransition type={idx === 0 ? "hard-cut" : sc.transition || "whip-left"}>
            <SceneRenderer scene={sc} idx={idx} dna={props.dna} lang={props.lang} regionCode={props.regionCode} />
          </FastTransition>
        </Sequence>
      ))}

      {props.showBottomCaptions && (
        <KineticCaptionBar words={props.words} lang={props.lang} accent={LIME} isDark={isDark} fontFamily={fontFam} />
      )}

      <ViewfinderChrome
        topRight={activeScene?.corner_top || "GIGNILO • SCREENED NETWORK"}
        bottomLeft={activeScene?.corner_bottom || "FREE TELEGRAM CHANNELS + BOT"}
        isDark={isDark}
        accent={LIME}
        footer={props.footer}
        showFooter={showFooter}
      />
    </AbsoluteFill>
  );
};
