import React from "react";
import { AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig } from "remotion";
import {
  ArchivalCutout,
  BrowserCard,
  CameraDrift,
  CautionTapeBanner,
  CursorHighlight,
  CutTransition,
  FramedMedia,
  FullBleedBroll,
  GlassDossier,
  KIT_FONT_UI,
  KineticWords,
  MosaicGrid,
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
import { getTheme, type StyleArchetypeId } from "../kit/styles";

export interface DynamicCut {
  beat: number;
  kind:
    | "sticker"
    | "number"
    | "broll_sticker"
    | "media_card"
    | "split_sticker"
    | "browser_compare"
    | "telegram_card"
    | "archival"
    | "glass_dossier"
    | "cursor_box"
    | "mosaic"
    | "kinetic_words"
    | "outro";
  mode?: "light" | "dark" | "alert";
  transition?: CutTransitionType;
  bgWord?: string;
  title?: string;
  subtitle?: string;
  highlight?: string;
  badge?: string;
  mediaKey?: string;
  bigNumber?: string;
  cautionText?: string;
  browserScam?: { url: string; title: string; body: string };
  browserOfficial?: { url: string; title: string; body: string };
  telegram?: {
    subtitle?: string;
    feature1Title: string;
    feature1Body: string;
    feature2Title?: string;
    feature2Body?: string;
    focusStep?: 1 | 2;
  };
  mosaicItems?: { title: string; badge?: string; mediaKey?: string }[];
}

export interface DynamicMotionEpisodeProps {
  styleId: StyleArchetypeId;
  lang: "si" | "hi" | "en";
  fps: number;
  totalDurationSec: number;
  words: KitWord[];
  beatBounds: number[];
  media: Record<string, { file: string; kind: "video" | "image" }>;
  footer: string;
  cuts: DynamicCut[];
}

const TRANSITION_CYCLE: CutTransitionType[] = [
  "hard",
  "zoom-punch",
  "whip-left",
  "flash",
  "whip-right",
  "whip-up",
];

export const DynamicMotionEpisode: React.FC<DynamicMotionEpisodeProps> = (props) => {
  const { fps, durationInFrames } = useVideoConfig();
  const theme = getTheme(props.styleId);
  const b = props.beatBounds && props.beatBounds.length >= 2 ? props.beatBounds : [0, 6.5, 15.5, 24.0, 33.5, 43.0, 53.5];
  const f = (sec: number) => Math.max(0, Math.round(sec * fps));
  const isSi = props.lang === "si";
  const darkBase = theme.defaultMode === "dark";
  const cardTextCol = theme.personality === "glass" || theme.personality === "tech3d" ? "#F8FAFC" : "#111317";

  const rawCuts = props.cuts && props.cuts.length > 0 ? props.cuts : [];
  const numBeats = Math.max(1, b.length - 1);

  // Group cuts per beat and distribute evenly inside each measured [b[beat], b[beat+1]] window
  const timedCuts: { cut: DynamicCut; start: number; end: number; tr: CutTransitionType; dark: boolean; idx: number }[] = [];
  const byBeat: Record<number, DynamicCut[]> = {};
  for (const c of rawCuts) {
    const bi = Math.max(0, Math.min(numBeats - 1, Number(c.beat || 0)));
    byBeat[bi] = byBeat[bi] || [];
    byBeat[bi].push(c);
  }

  let runningIdx = 0;
  for (let bi = 0; bi < numBeats; bi++) {
    const list = byBeat[bi] || [];
    if (list.length === 0) continue;
    const t0 = b[bi];
    const t1 = b[bi + 1];
    const span = Math.max(1.0, t1 - t0);
    for (let si = 0; si < list.length; si++) {
      const st = f(t0 + (span * si) / list.length);
      const isVeryLast = bi === numBeats - 1 && si === list.length - 1;
      const en = isVeryLast ? durationInFrames : f(t0 + (span * (si + 1)) / list.length);
      const cut = list[si];
      const dark = cut.mode ? cut.mode === "dark" : darkBase ? si % 2 === 0 : si % 2 === 1 || bi === numBeats - 1;
      timedCuts.push({
        cut,
        start: st,
        end: Math.max(st + 20, en),
        tr: runningIdx === 0 ? "hard" : cut.transition || TRANSITION_CYCLE[runningIdx % TRANSITION_CYCLE.length],
        dark,
        idx: runningIdx,
      });
      runningIdx++;
    }
  }

  const frame = useCurrentFrame();
  const activeCut = timedCuts.find((tc) => frame >= tc.start && frame < tc.end) || timedCuts[0];
  const showFooter = frame >= f(b[Math.max(0, b.length - 3)]);

  return (
    <AbsoluteFill style={{ backgroundColor: theme.darkBg }}>
      {timedCuts.map(({ cut, start, end, tr, dark, idx }) => {
        const isLast = idx === timedCuts.length - 1;
        const durFrames = Math.max(20, end - start + (isLast ? 0 : 8));
        const mediaObj = cut.mediaKey ? props.media?.[cut.mediaKey] : Object.values(props.media || {})[idx % Math.max(1, Object.keys(props.media || {}).length)];
        const mode = cut.mode || (dark ? "dark" : "light");
        const fgOnMode = mode === "dark" ? theme.inkDark : mode === "light" ? theme.inkLight : darkBase ? "#FFFFFF" : "#111317";

        return (
          <Sequence key={idx} from={start} durationInFrames={durFrames}>
            <CutTransition type={tr}>
              <CameraDrift seed={idx}>
                {cut.kind === "broll_sticker" && mediaObj?.file ? (
                  <>
                    <FullBleedBroll file={mediaObj.file} kind={mediaObj.kind} darkness={0.5} seed={idx} />
                    <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center" }}>
                      {cut.title ? (
                        <StickerSlam
                          text={cut.title}
                          subtext={cut.subtitle}
                          bg={theme.danger}
                          fg="#FFFFFF"
                          subBg={theme.accent}
                          subFg="#111317"
                          lang={props.lang}
                        />
                      ) : cut.subtitle ? (
                        <KineticWords text={cut.subtitle} highlight={cut.highlight} size={56} color="#FFFFFF" hlBg={theme.accent} hlFg="#111317" lang={props.lang} align="center" />
                      ) : null}
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "split_sticker" ? (
                  <>
                    <SplitImpactBg leftColor={theme.accent} rightColor={theme.lightBg} />
                    <AbsoluteFill style={{ padding: "180px 56px 300px", justifyContent: "center", alignItems: "center" }}>
                      <StickerSlam
                        text={cut.title || "CHECK FIRST"}
                        subtext={cut.subtitle}
                        bg="#111317"
                        fg={theme.accent}
                        subBg="#FFFFFF"
                        subFg="#111317"
                        lang={props.lang}
                      />
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "number" ? (
                  <>
                    <StageSurface theme={theme} mode={mode} bgWord={cut.bgWord || cut.bigNumber || "FACT"} />
                    <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
                      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 168, fontWeight: 900, color: mode === "alert" ? theme.danger : theme.accent, lineHeight: 1.0, marginBottom: 20 }}>
                        {cut.bigNumber || "01"}
                      </div>
                      {cut.title && (
                        <KineticWords text={cut.title} highlight={cut.highlight} size={54} color={fgOnMode} hlBg={theme.accent} hlFg="#111317" lang={props.lang} align="center" />
                      )}
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "archival" ? (
                  <>
                    <StageSurface theme={theme} mode={mode} bgWord={cut.bgWord || "ARCHIVE"} />
                    <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
                      <ArchivalCutout file={mediaObj?.file} kind={mediaObj?.kind || "image"} caption={cut.title || ""} accent={theme.accent} lang={props.lang} />
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "glass_dossier" ? (
                  <>
                    <StageSurface theme={theme} mode="dark" bgWord={cut.bgWord || "DOSSIER"} />
                    <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
                      <GlassDossier kicker={cut.badge || "DOCUMENTARY PROOF"} accent={theme.accent}>
                        {mediaObj?.file && <FramedMedia file={mediaObj.file} kind={mediaObj.kind} height={420} badge={cut.badge} accent={theme.accent} />}
                        {cut.title && (
                          <div style={{ marginTop: mediaObj?.file ? 22 : 0 }}>
                            <KineticWords text={cut.title} highlight={cut.highlight} size={48} color="#FFFFFF" hlBg={theme.accent} hlFg="#111317" lang={props.lang} />
                          </div>
                        )}
                      </GlassDossier>
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "cursor_box" ? (
                  <>
                    <StageSurface theme={theme} mode={mode} bgWord={cut.bgWord || "SELECT"} />
                    <AbsoluteFill style={{ padding: "170px 56px 300px", justifyContent: "center" }}>
                      <CursorHighlight label={cut.title || ""} accent={theme.accent} lang={props.lang} />
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "mosaic" ? (
                  <>
                    <StageSurface theme={theme} mode={mode} bgWord={cut.bgWord || "COLLAGE"} />
                    <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
                      <MosaicGrid
                        accent={theme.accent}
                        lang={props.lang}
                        items={(cut.mosaicItems || []).slice(0, 4).map((it) => {
                          const m = it.mediaKey ? props.media?.[it.mediaKey] : undefined;
                          return { title: it.title, badge: it.badge, file: m?.file, kind: m?.kind };
                        })}
                      />
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "media_card" ? (
                  <>
                    <StageSurface theme={theme} mode={mode} bgWord={cut.bgWord || "EVIDENCE"} />
                    <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
                      <TactileCard theme={theme} tilt={idx % 2 === 0 ? -1.1 : 1.1} bg="#FFFFFF" shadowColor={theme.accent} padding="26px 26px">
                        <FramedMedia file={mediaObj?.file} kind={mediaObj?.kind || "image"} height={470} badge={cut.badge} accent={theme.accent} />
                        {cut.title && (
                          <div style={{ marginTop: 22 }}>
                            <KineticWords text={cut.title} highlight={cut.highlight} size={48} color={cardTextCol} hlBg={theme.accent} hlFg="#111317" lang={props.lang} />
                          </div>
                        )}
                      </TactileCard>
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "browser_compare" ? (
                  <>
                    <StageSurface theme={theme} mode="alert" bgWord={cut.bgWord || "SCAM CHECK"} />
                    <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center", gap: 26 }}>
                      {cut.browserScam && (
                        <BrowserCard url={cut.browserScam.url} status="scam" title={cut.browserScam.title} body={cut.browserScam.body} lang={props.lang} />
                      )}
                      {cut.browserOfficial && (
                        <BrowserCard url={cut.browserOfficial.url} status="official" title={cut.browserOfficial.title} body={cut.browserOfficial.body} lang={props.lang} />
                      )}
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "telegram_card" ? (
                  <>
                    <StageSurface theme={theme} mode="dark" bgWord={cut.bgWord || "@GIGNILOBOT"} />
                    <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
                      <TelegramCard
                        handle="@GigniloBot"
                        subtitle={cut.telegram?.subtitle || "Telegram Channels + WhatsApp + Bot"}
                        feature1Title={cut.telegram?.feature1Title || "STEP 01 • SKILL ALERTS"}
                        feature1Body={cut.telegram?.feature1Body || "Scam-screened remote jobs matched to you"}
                        feature2Title={cut.telegram?.feature2Title}
                        feature2Body={cut.telegram?.feature2Body}
                        accent={theme.accent}
                        lang={props.lang}
                        focusStep={cut.telegram?.focusStep}
                      />
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "kinetic_words" ? (
                  <>
                    <StageSurface theme={theme} mode={mode} bgWord={cut.bgWord || "STORY"} />
                    <AbsoluteFill style={{ padding: "170px 56px 300px", justifyContent: "center" }}>
                      <TactileCard theme={theme} tilt={-1.0} bg="#FFFDF8" shadowColor={theme.accent} padding="36px 34px">
                        {cut.badge && (
                          <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900, color: theme.danger, marginBottom: 16, letterSpacing: 1.4 }}>{cut.badge}</div>
                        )}
                        <KineticWords text={cut.title || ""} highlight={cut.highlight} size={48} color={cardTextCol} hlBg={theme.accent} hlFg="#111317" lang={props.lang} />
                        {cut.subtitle && (
                          <div style={{ marginTop: 22, fontFamily: kitFont(props.lang, theme.useSerifDisplay), fontSize: isSi ? 32 : 34, fontWeight: 600, color: cardTextCol === "#F8FAFC" ? "#CBD5E1" : "#334155", lineHeight: isSi ? 1.4 : 1.28 }}>
                            {cut.subtitle}
                          </div>
                        )}
                      </TactileCard>
                    </AbsoluteFill>
                  </>
                ) : cut.kind === "outro" ? (
                  <>
                    <StageSurface theme={theme} mode="dark" bgWord="GIGNILO" />
                    <AbsoluteFill style={{ padding: "180px 56px 280px", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
                      <div style={{ width: 132, height: 132, borderRadius: 32, backgroundColor: "#FFFFFF", color: "#111317", fontFamily: KIT_FONT_UI, fontSize: 76, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 30, boxShadow: `0 0 48px ${theme.accent}44` }}>G</div>
                      <div style={{ backgroundColor: theme.danger, color: "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 32, fontWeight: 900, padding: "12px 34px", borderRadius: 999, marginBottom: 24 }}>NEVER PAY TO APPLY</div>
                      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 40, fontWeight: 900, color: theme.accent, marginBottom: 14 }}>@GigniloBot • Link in Bio</div>
                      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 30, fontWeight: 700, color: "#CBD5E1" }}>Telegram Channels • WhatsApp Channel • Free Scam Check</div>
                    </AbsoluteFill>
                  </>
                ) : (
                  <>
                    <StageSurface theme={theme} mode={mode} bgWord={cut.bgWord || "KEY POINT"} />
                    <AbsoluteFill style={{ padding: "180px 56px 300px", justifyContent: "center", alignItems: "center", gap: 32 }}>
                      {cut.cautionText && <CautionTapeBanner text={cut.cautionText} bg={theme.accent} fg="#090D14" />}
                      <StickerSlam
                        text={cut.title || "GIGNILO"}
                        subtext={cut.subtitle}
                        bg={mode === "dark" ? theme.accent : theme.danger}
                        fg={mode === "dark" ? "#111317" : "#FFFFFF"}
                        subBg={mode === "dark" ? "#FFFFFF" : theme.accent}
                        subFg="#111317"
                        lang={props.lang}
                      />
                    </AbsoluteFill>
                  </>
                )}
              </CameraDrift>
            </CutTransition>
          </Sequence>
        );
      })}

      <SafeCaptionBar words={props.words} lang={props.lang} accent={theme.accent} />
      <ViewfinderOverlay
        theme={theme}
        isDark={activeCut?.dark ?? true}
        topRight="GIGNILO • STUDIO"
        bottomLeft="SCAM-SCREENED NETWORK"
        footer={props.footer}
        showFooter={showFooter}
      />
    </AbsoluteFill>
  );
};
