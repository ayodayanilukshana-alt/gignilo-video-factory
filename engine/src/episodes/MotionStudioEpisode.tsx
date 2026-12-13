import React from "react";
import { AbsoluteFill, Easing, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import {
  BrowserCard,
  CutTransition,
  FramedMedia,
  FullBleedBroll,
  KIT_FONT_UI,
  KineticWords,
  SafeCaptionBar,
  SplitImpactBg,
  StageSurface,
  StickerSlam,
  TactileCard,
  TelegramCard,
  ViewfinderOverlay,
  kitFont,
  type CutTransitionType,
  type KitWord,
} from "../kit/MotionKit";
import { getTheme, type StyleArchetypeId, type StyleTheme } from "../kit/styles";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";

export type StudioShotType =
  | "sticker_hook"
  | "stat_slam"
  | "media_card"
  | "full_broll"
  | "media_mosaic"
  | "route_map"
  | "doc_highlight"
  | "split_impact"
  | "browser_compare"
  | "timeline_steps"
  | "bot_card"
  | "brand_outro";

export interface RouteNode {
  label: string;
  sub?: string;
  tone?: "neutral" | "accent" | "danger";
}

export interface TimelineStepItem {
  title: string;
  sub?: string;
}

export interface StudioShot {
  id: string;
  act: number;
  weight?: number;
  start_s?: number;
  end_s?: number;
  duration_s: number;
  type: StudioShotType;
  mode?: "light" | "dark" | "alert";
  transition?: CutTransitionType;
  sfx?: "boom" | "whoosh" | "pop" | "click" | "none";
  bg_word?: string;
  badge?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  // Media slots (vision-screened Pixabay video/photo or official Wikipedia archival photo!)
  media_query?: string;
  media_kind?: "video" | "photo";
  use_source_image?: boolean;
  media_file?: string;
  media_type?: "video" | "image";
  media_query_2?: string;
  media_file_2?: string;
  media_type_2?: "video" | "image";
  media_query_3?: string;
  media_file_3?: string;
  media_type_3?: "video" | "image";
  // Stat slam
  stat_value?: string;
  stat_label?: string;
  // Route map (3-4 story-adaptive nodes!)
  route_title?: string;
  nodes?: RouteNode[];
  // Document highlight
  doc_header?: string;
  doc_excerpt?: string;
  doc_highlight?: string;
  // Browser compare
  bad_url?: string;
  bad_title?: string;
  bad_body?: string;
  good_url?: string;
  good_title?: string;
  good_body?: string;
  // Timeline steps
  steps?: TimelineStepItem[];
  // Bot card
  bot_handle?: string;
  bot_sub?: string;
  f1_title?: string;
  f1_body?: string;
  f2_title?: string;
  f2_body?: string;
  // Outro
  outro_pill?: string;
  outro_handle?: string;
  outro_sub?: string;
}

export interface MotionStudioProps {
  styleId: StyleArchetypeId;
  lang: "si" | "hi" | "en";
  fps: number;
  totalDurationSec: number;
  shots: StudioShot[];
  words: KitWord[];
  footer: string;
}

const StoryRouteDiagram: React.FC<{
  title?: string;
  nodes: RouteNode[];
  theme: StyleTheme;
  isDark: boolean;
}> = ({ title = "TIMELINE & FLOW", nodes, theme, isDark }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const acc = ensureVividAccent(theme.accent);
  const draw = interpolate(frame, [0, 22], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const list = nodes.slice(0, 4);
  const coords =
    list.length === 4
      ? [
          { x: 110, y: 120 },
          { x: 420, y: 95 },
          { x: 720, y: 120 },
          { x: 420, y: 275 },
        ]
      : [
          { x: 125, y: 185 },
          { x: 420, y: 115 },
          { x: 715, y: 185 },
        ];

  const pathD =
    list.length === 4
      ? "M 110 120 Q 265 65 420 95 T 720 120 M 420 95 Q 420 190 420 275"
      : "M 125 185 Q 270 95 420 115 T 715 185";

  return (
    <TactileCard
      tilt={-0.7}
      bg={isDark ? "#0F1726" : "#FFFFFF"}
      borderColor={isDark ? "rgba(255,255,255,0.18)" : "#111317"}
      shadowColor={acc}
      shadowOffset={theme.shadowOffset}
      radius={theme.cardRadius}
      padding="28px 24px"
    >
      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900, color: isDark ? "#94A3B8" : "#475569", marginBottom: 14, letterSpacing: 1.4 }}>
        {title}
      </div>
      <svg viewBox="0 0 840 370" style={{ width: "100%", height: 360 }}>
        <path d={pathD} fill="none" stroke={acc} strokeWidth="9" strokeLinecap="round" strokeDasharray="1100" strokeDashoffset={1100 * (1 - draw)} />
        {list.map((n, i) => {
          const pt = coords[i];
          const sp = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 12, stiffness: 230 } });
          const col = n.tone === "danger" ? theme.danger : n.tone === "accent" ? acc : "#38BDF8";
          return (
            <g key={i} transform={`translate(${pt.x}, ${pt.y}) scale(${sp})`}>
              <circle r="15" fill={col} stroke={isDark ? "#0F1726" : "#FFFFFF"} strokeWidth="4" />
              <rect x="-102" y="22" width="204" height="68" rx="14" fill={isDark ? "#182235" : "#111317"} stroke={col} strokeWidth="2.5" />
              <text x="0" y="50" textAnchor="middle" fill="#FFFFFF" fontSize="22" fontWeight="900" fontFamily={KIT_FONT_UI}>
                {String(n.label || "").slice(0, 14)}
              </text>
              {n.sub && (
                <text x="0" y="76" textAnchor="middle" fill={col} fontSize="18" fontWeight="800" fontFamily={KIT_FONT_UI}>
                  {String(n.sub).slice(0, 16)}
                </text>
              )}
            </g>
          );
        })}
      </svg>
    </TactileCard>
  );
};

const StudioShotRenderer: React.FC<{
  shot: StudioShot;
  theme: StyleTheme;
  lang: "si" | "hi" | "en";
  idx: number;
}> = ({ shot, theme, lang, idx }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const isSi = lang === "si";
  const mode = shot.mode || (theme.preferDark ? (idx % 3 === 1 ? "light" : "dark") : idx % 2 === 1 ? "dark" : "light");
  const isDark = mode === "dark";
  const fg = isDark ? theme.inkDark : theme.inkLight;
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 300, mass: 0.44 } });

  // Living continuous camera motion inside every shot so nothing EVER looks frozen!
  const camScale =
    idx % 2 === 0
      ? interpolate(frame, [0, Math.max(1, durationInFrames)], [1.0, 1.055], { extrapolateRight: "clamp" })
      : interpolate(frame, [0, Math.max(1, durationInFrames)], [1.055, 1.0], { extrapolateRight: "clamp" });

  // 1. FULL-BLEED CINEMA B-ROLL
  if (shot.type === "full_broll") {
    return (
      <AbsoluteFill>
        <FullBleedBroll file={shot.media_file} kind={shot.media_type || "video"} darkness={0.48} seed={idx} />
        <AbsoluteFill style={{ padding: "150px 56px 320px", justifyContent: "space-between" }}>
          <div>
            {shot.badge && (
              <div style={{ display: "inline-block", backgroundColor: acc, color: accInk, fontFamily: KIT_FONT_UI, fontSize: 26, fontWeight: 900, padding: "10px 24px", borderRadius: 12 }}>
                {shot.badge}
              </div>
            )}
          </div>
          <div style={{ textShadow: "0 8px 32px rgba(0,0,0,0.85)" }}>
            <KineticWords text={shot.headline || ""} highlight={shot.highlight} size={isSi ? 58 : 66} color="#FFFFFF" hlBg={acc} hlFg={accInk} lang={lang} />
            {shot.subtext && (
              <div style={{ marginTop: 14, fontFamily: kitFont(lang), fontSize: isSi ? 34 : 36, fontWeight: 700, color: "#E2E8F0", lineHeight: 1.35 }}>
                {shot.subtext}
              </div>
            )}
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }

  // 2. SIGNATURE 50/50 SPLIT IMPACT
  if (shot.type === "split_impact") {
    return (
      <AbsoluteFill>
        <SplitImpactBg leftColor={acc} rightColor={theme.lightBg} />
        <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center", transform: `scale(${camScale})` }}>
          <StickerSlam
            text={shot.headline || "KEY TWIST"}
            subtext={shot.subtext}
            bg="#111317"
            fg={acc}
            subBg="#FFFFFF"
            subFg="#111317"
            lang={lang}
          />
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }

  // All remaining shots share the style-native StageSurface + subtle living camera zoom!
  return (
    <AbsoluteFill>
      <StageSurface theme={theme} mode={mode} bgWord={shot.bg_word} />
      <AbsoluteFill style={{ padding: "155px 56px 310px", justifyContent: "center", transform: `scale(${camScale})` }}>
        {/* 3. STICKER HOOK SLAM */}
        {shot.type === "sticker_hook" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", alignItems: "center", gap: 24 }}>
            {shot.badge && (
              <div style={{ backgroundColor: isDark ? acc : "#111317", color: isDark ? accInk : "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 28, fontWeight: 900, padding: "10px 26px", borderRadius: 999 }}>
                {shot.badge}
              </div>
            )}
            <StickerSlam
              text={shot.headline || ""}
              subtext={shot.subtext}
              bg={idx === 0 ? theme.danger : "#111317"}
              fg={idx === 0 ? "#FFFFFF" : acc}
              subBg={acc}
              subFg={accInk}
              lang={lang}
            />
          </div>
        )}

        {/* 4. GIANT TABULAR STAT SLAM */}
        {shot.type === "stat_slam" && (
          <div style={{ width: "100%", textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center", gap: 22 }}>
            {shot.badge && (
              <div style={{ backgroundColor: isDark ? "rgba(255,255,255,0.12)" : "#111317", color: isDark ? acc : "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 26, fontWeight: 900, padding: "10px 24px", borderRadius: 12 }}>
                {shot.badge}
              </div>
            )}
            <div style={{ fontFamily: KIT_FONT_UI, fontVariantNumeric: "tabular-nums", fontSize: 164, fontWeight: 900, color: isDark ? acc : theme.danger, lineHeight: 0.98, transform: `scale(${interpolate(sp, [0, 1], [0.72, 1])})` }}>
              {shot.stat_value || shot.headline || "98%"}
            </div>
            <KineticWords text={shot.stat_label || shot.subtext || shot.headline || ""} highlight={shot.highlight} size={isSi ? 54 : 60} color={fg} hlBg={acc} hlFg={accInk} lang={lang} align="center" />
          </div>
        )}

        {/* 5. FRAMED MEDIA CARD (Real Video/Photo inside Style-Native Tactile/Glass Card!) */}
        {shot.type === "media_card" && (
          <TactileCard
            tilt={theme.shadowOffset > 0 ? (idx % 2 === 0 ? -1.2 : 1.1) : 0}
            bg={isDark ? "#121A2B" : "#FFFFFF"}
            borderColor={isDark ? "rgba(255,255,255,0.18)" : "#111317"}
            shadowColor={idx % 2 === 0 ? acc : theme.danger}
            shadowOffset={theme.shadowOffset}
            radius={theme.cardRadius}
            padding="24px 24px"
          >
            <FramedMedia file={shot.media_file} kind={shot.media_type || "image"} height={490} badge={shot.badge} accent={acc} />
            <div style={{ marginTop: 22 }}>
              <KineticWords text={shot.headline || ""} highlight={shot.highlight} size={isSi ? 48 : 54} color={isDark ? "#FFFFFF" : "#111317"} hlBg={acc} hlFg={accInk} lang={lang} />
            </div>
            {shot.subtext && (
              <div style={{ marginTop: 10, fontFamily: kitFont(lang), fontSize: isSi ? 30 : 32, fontWeight: 600, color: isDark ? "#CBD5E1" : "#475569", lineHeight: 1.38 }}>
                {shot.subtext}
              </div>
            )}
          </TactileCard>
        )}

        {/* 6. 2-3 PANEL MEDIA MOSAIC COLLAGE */}
        {shot.type === "media_mosaic" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22 }}>
            {shot.headline && <KineticWords text={shot.headline} highlight={shot.highlight} size={isSi ? 50 : 56} color={fg} hlBg={acc} hlFg={accInk} lang={lang} />}
            <div style={{ display: "grid", gridTemplateColumns: "1.15fr 0.85fr", gap: 18, width: "100%" }}>
              <div style={{ transform: `rotate(${theme.shadowOffset > 0 ? -1.2 : 0}deg)` }}>
                <FramedMedia file={shot.media_file} kind={shot.media_type || "video"} height={540} badge={shot.badge || "LIVE"} accent={acc} />
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 18, transform: `rotate(${theme.shadowOffset > 0 ? 1.1 : 0}deg)` }}>
                <FramedMedia file={shot.media_file_2 || shot.media_file} kind={shot.media_type_2 || shot.media_type || "image"} height={261} accent={theme.accent2} />
                <FramedMedia file={shot.media_file_3 || shot.media_file_2 || shot.media_file} kind={shot.media_type_3 || shot.media_type_2 || "image"} height={261} accent={theme.danger} />
              </div>
            </div>
          </div>
        )}

        {/* 7. CUSTOM STORY-ADAPTIVE 2D ROUTE / FLOW MAP */}
        {shot.type === "route_map" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22 }}>
            {shot.headline && <KineticWords text={shot.headline} highlight={shot.highlight} size={isSi ? 50 : 56} color={fg} hlBg={acc} hlFg={accInk} lang={lang} />}
            <StoryRouteDiagram title={shot.route_title || shot.badge} nodes={shot.nodes || [{ label: "START", tone: "neutral" }, { label: "SHIFT", tone: "accent" }, { label: "IMPACT", tone: "danger" }]} theme={theme} isDark={isDark} />
          </div>
        )}

        {/* 8. ARCHIVAL DOCUMENT HIGHLIGHT SWEEP */}
        {shot.type === "doc_highlight" && (
          <TactileCard
            tilt={-1.3}
            bg="#FFFDF8"
            borderColor="#111317"
            shadowColor={acc}
            shadowOffset={theme.shadowOffset || 8}
            radius={theme.cardRadius}
            padding="36px 34px"
          >
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900, color: theme.danger, marginBottom: 16, letterSpacing: 1.4 }}>
              {shot.doc_header || shot.badge || "PRIMARY ARCHIVE"}
            </div>
            {shot.media_file && (
              <div style={{ marginBottom: 22 }}>
                <FramedMedia file={shot.media_file} kind={shot.media_type || "image"} height={280} accent={acc} />
              </div>
            )}
            <div style={{ fontFamily: kitFont(lang), fontSize: isSi ? 42 : 46, fontWeight: 800, color: "#111317", lineHeight: isSi ? 1.4 : 1.28 }}>
              {shot.doc_highlight && shot.doc_excerpt && shot.doc_excerpt.includes(shot.doc_highlight) ? (
                <>
                  {shot.doc_excerpt.split(shot.doc_highlight)[0]}
                  <span style={{ backgroundColor: acc, color: accInk, padding: "2px 12px", borderRadius: 8, border: "2.5px solid #111317" }}>
                    {shot.doc_highlight}
                  </span>
                  {shot.doc_excerpt.split(shot.doc_highlight).slice(1).join(shot.doc_highlight)}
                </>
              ) : (
                shot.doc_excerpt || shot.headline || ""
              )}
            </div>
            {shot.subtext && (
              <div style={{ marginTop: 20, fontFamily: kitFont(lang), fontSize: isSi ? 32 : 34, fontWeight: 700, color: "#334155", lineHeight: 1.38 }}>
                {shot.subtext}
              </div>
            )}
          </TactileCard>
        )}

        {/* 9. FAKE vs OFFICIAL BROWSER URL CHECK */}
        {shot.type === "browser_compare" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 24 }}>
            <BrowserCard
              url={shot.bad_url || "wa-easy-task.xyz/deposit"}
              status="scam"
              title={shot.bad_title || (isSi ? "Fake Deposit Trap" : "Fake Job Deposit Trap")}
              body={shot.bad_body || (isSi ? "Apply කරන්න හෝ registration fee ඉල්ලනවා නම් Scam." : "Asking for a registration or deposit fee is always a scam.")}
              lang={lang}
            />
            <BrowserCard
              url={shot.good_url || "company.com/careers"}
              status="official"
              title={shot.good_title || (isSi ? "Official Employer Portal" : "Official Employer Portal")}
              body={shot.good_body || (isSi ? "ඇත්ත සමාගම් කවදාවත් apply කරන්න සල්ලි ඉල්ලන්නේ නෑ." : "Legitimate employers never ask applicants to pay to apply.")}
              lang={lang}
            />
          </div>
        )}

        {/* 10. STAGGERED GLOWING TIMELINE STEPS */}
        {shot.type === "timeline_steps" && (
          <TactileCard
            tilt={0}
            bg={isDark ? "#121A2B" : "#FFFFFF"}
            borderColor={isDark ? "rgba(255,255,255,0.16)" : "#111317"}
            shadowColor={theme.accent2}
            shadowOffset={theme.shadowOffset}
            radius={theme.cardRadius}
            padding="36px 32px"
          >
            {shot.headline && (
              <div style={{ marginBottom: 28 }}>
                <KineticWords text={shot.headline} highlight={shot.highlight} size={isSi ? 46 : 52} color={isDark ? "#FFFFFF" : "#111317"} hlBg={acc} hlFg={accInk} lang={lang} />
              </div>
            )}
            <div style={{ display: "flex", flexDirection: "column", gap: 24, fontFamily: kitFont(lang) }}>
              {(shot.steps || []).slice(0, 3).map((st, i) => {
                const lit = frame >= i * 10;
                const ssp = spring({ frame: Math.max(0, frame - i * 10), fps, config: { damping: 13, stiffness: 260 } });
                return (
                  <div key={i} style={{ display: "flex", alignItems: "center", gap: 20, opacity: lit ? 1 : 0.35, transform: `translateX(${interpolate(ssp, [0, 1], [30, 0])}px)` }}>
                    <div style={{ width: 64, height: 64, borderRadius: 18, backgroundColor: lit ? acc : "#1E293B", color: lit ? accInk : "#94A3B8", fontFamily: KIT_FONT_UI, fontSize: 32, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                      {i + 1}
                    </div>
                    <div>
                      <div style={{ fontSize: isSi ? 36 : 38, fontWeight: 800, color: isDark ? "#FFFFFF" : "#111317", lineHeight: 1.28 }}>{st.title}</div>
                      {st.sub && <div style={{ fontSize: isSi ? 28 : 30, fontWeight: 600, color: isDark ? "#CBD5E1" : "#475569", marginTop: 4 }}>{st.sub}</div>}
                    </div>
                  </div>
                );
              })}
            </div>
          </TactileCard>
        )}

        {/* 11. GIGNILO BOT + TELEGRAM & WHATSAPP CHANNELS CARD */}
        {shot.type === "bot_card" && (
          <TelegramCard
            handle={shot.bot_handle || "@GigniloBot"}
            subtitle={shot.bot_sub || "Telegram Channels + WhatsApp + Bot"}
            feature1Title={shot.f1_title || "STEP 01 • PERSONAL FEED"}
            feature1Body={shot.f1_body || (isSi ? "ඔයාගේ skills දීලා scam-screen කරපු remote jobs ගන්න" : "Answer quick skill questions for matched remote alerts")}
            feature2Title={shot.f2_title || "STEP 02 • FREE SCAM CHECK"}
            feature2Body={shot.f2_body || (isSi ? "Scam Check button එකෙන් ඕනෑම offer එකක් නොමිලේ බලාගන්න" : "Tap Scam Check inside the bot to screen any offer free")}
            accent={acc}
            lang={lang}
          />
        )}

        {/* 12. CRISP BRAND OUTRO */}
        {shot.type === "brand_outro" && (
          <div style={{ width: "100%", textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center" }}>
            <div style={{ width: 132, height: 132, borderRadius: 32, backgroundColor: "#FFFFFF", color: "#111317", fontFamily: KIT_FONT_UI, fontSize: 78, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 28, boxShadow: `0 0 48px ${acc}55` }}>
              G
            </div>
            <div style={{ backgroundColor: theme.danger, color: "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 32, fontWeight: 900, padding: "12px 34px", borderRadius: 999, marginBottom: 22 }}>
              {shot.outro_pill || "NEVER PAY TO APPLY"}
            </div>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 42, fontWeight: 900, color: isDark ? acc : "#111317", marginBottom: 14 }}>
              {shot.outro_handle || "@GigniloBot • Link in Bio"}
            </div>
            <div style={{ fontFamily: kitFont(lang), fontSize: 30, fontWeight: 700, color: isDark ? "#CBD5E1" : "#334155", lineHeight: 1.35 }}>
              {shot.outro_sub || "Telegram Channels • WhatsApp Channel • Free Scam Check"}
            </div>
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const MotionStudioEpisode: React.FC<MotionStudioProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const theme = getTheme(props.styleId);
  const acc = ensureVividAccent(theme.accent);

  let cursor = 0;
  const timeline = (props.shots || []).map((shot, i) => {
    const isLast = i === props.shots.length - 1;
    const start = typeof shot.start_s === "number" ? Math.round(shot.start_s * fps) : cursor;
    const nextShot = props.shots[i + 1];
    const end = isLast
      ? durationInFrames
      : typeof nextShot?.start_s === "number"
      ? Math.round(nextShot.start_s * fps)
      : typeof shot.end_s === "number"
      ? Math.round(shot.end_s * fps)
      : start + Math.max(24, Math.round(shot.duration_s * fps));
    const dur = Math.max(18, end - start);
    cursor = start + dur;
    return { shot, start, dur, idx: i };
  });

  const activeEntry = timeline.find((t) => frame >= t.start && frame < t.start + t.dur) || timeline[0];
  const activeIsDark = activeEntry ? (activeEntry.shot.mode ? activeEntry.shot.mode === "dark" : theme.preferDark) : true;
  const showFooter = frame >= Math.max(0, durationInFrames - Math.round(fps * 12.0));

  return (
    <AbsoluteFill style={{ backgroundColor: theme.darkBg }}>
      {timeline.map(({ shot, start, dur, idx }) => {
        const isLast = idx === timeline.length - 1;
        // 8-frame overlap eliminates black flashes between transitions!
        const holdUnder = isLast ? dur : dur + 8;
        return (
          <Sequence key={shot.id || idx} from={start} durationInFrames={holdUnder}>
            <CutTransition type={idx === 0 ? "hard" : shot.transition || "whip-left"}>
              <StudioShotRenderer shot={shot} theme={theme} lang={props.lang} idx={idx} />
            </CutTransition>
          </Sequence>
        );
      })}

      <SafeCaptionBar words={props.words} lang={props.lang} accent={acc} />
      <ViewfinderOverlay theme={theme} isDark={activeIsDark} topRight="GIGNILO • STUDIO" bottomLeft="SCAM-SCREENED NETWORK" footer={props.footer} showFooter={showFooter} />
    </AbsoluteFill>
  );
};
