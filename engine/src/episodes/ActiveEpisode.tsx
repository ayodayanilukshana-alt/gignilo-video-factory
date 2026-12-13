import React from "react";
import { AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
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
  type KitWord,
} from "../kit/MotionKit";
import { getTheme, type StyleArchetypeId } from "../kit/styles";

export interface ActiveEpisodeProps {
  styleId: StyleArchetypeId;
  lang: "si" | "hi" | "en";
  fps: number;
  totalDurationSec: number;
  words: KitWord[];
  beatBounds: number[]; // [0, b1, b2, b3, b4, b5, end]
  media: Record<string, { file: string; kind: "video" | "image" }>;
  footer: string;
}

const COPY: Record<
  "si" | "hi" | "en",
  {
    hookSub: string;
    savedLine: string;
    savedHl: string;
    bankHeadline: string;
    bankHl: string;
    stolenLabel: string;
    colomboHeadline: string;
    colomboHl: string;
    mistakeSlam: string;
    typoNote: string;
    frozenSlam: string;
    splitSub: string;
    scamTitle: string;
    scamBody: string;
    officialTitle: string;
    officialBody: string;
    noPaySub: string;
    botF1Title: string;
    botF1Body: string;
    botF2Title: string;
    botF2Body: string;
    endChannels: string;
  }
> = {
  si: {
    hookSub: "ඩොලර් මිලියන 20ක් බේරුණා",
    savedLine: "එක වැරදි ඉංග්‍රීසි අකුරකින් බේරුණු මුදල",
    savedHl: "බේරුණු",
    bankHeadline: "බංග්ලාදේශ මහ බැංකු SWIFT හැක් එක",
    bankHl: "SWIFT",
    stolenLabel: "පිලිපීනයට ගිය මුදල",
    colomboHeadline: "ලංකාවේ NGO එකක නමට එවන්න හැදුවා",
    colomboHl: "NGO",
    mistakeSlam: "එක පොඩි අකුරක් වැරදුණා",
    typoNote: "Foundation → \"Fandation\" වැරදි අකුරෙන් මුළු transfer එකම නැවතුණා.",
    frozenSlam: "තත්පරයකින් wire එක නැවැත්තුවා",
    splitSub: "තත්පරයක් නතර වෙලා බලන්න",
    scamTitle: "Fake Job Deposit Trap",
    scamBody: "Apply කරන්න හෝ registration fee ඉල්ලනවා නම් එය scam එකක්.",
    officialTitle: "Official Employer Portal",
    officialBody: "ඇත්ත සමාගම් කවදාවත් apply කරන්න සල්ලි ඉල්ලන්නේ නෑ.",
    noPaySub: "apply කරන්න සල්ලි යවන්න එපා",
    botF1Title: "STEP 01 • PERSONAL FEED",
    botF1Body: "ඔයාගේ skills දීලා scam-screen කරපු remote jobs ගන්න",
    botF2Title: "STEP 02 • FREE TOOL",
    botF2Body: "Scam Check button එකෙන් ඕනෑම offer එකක් නොමිලේ බලාගන්න",
    endChannels: "Telegram Channels • WhatsApp Channel • Free Scam Check",
  },
  hi: {
    hookSub: "20 Million Dollar Bach Gaye",
    savedLine: "Sirf ek galat spelling se bacha poora transfer",
    savedHl: "spelling",
    bankHeadline: "Bangladesh Bank ka SWIFT Heist",
    bankHl: "SWIFT",
    stolenLabel: "Philippines gaya paisa",
    colomboHeadline: "Sri Lanka NGO ke naam $20M bhejne ki koshish",
    colomboHl: "$20M",
    mistakeSlam: "Ek chhoti si galti ho gayi",
    typoNote: "Foundation ke bajaye \"Fandation\" type hote hi poora wire ruk gaya.",
    frozenSlam: "Bank officer ne wire turant rok diya",
    splitSub: "Ek second ruk kar check zaroor karo",
    scamTitle: "Fake WFH Deposit Trap",
    scamBody: "Apply karne ya task unlock karne ke liye paisa maange toh scam hai.",
    officialTitle: "Official Employer Portal",
    officialBody: "Asli companies kabhi bhi apply karne ki fees nahi maangti.",
    noPaySub: "Apply karne ka paisa mat do",
    botF1Title: "STEP 01 • SKILL MATCH",
    botF1Body: "Apni skills batakar scam-screened remote jobs pao",
    botF2Title: "STEP 02 • FREE TOOL",
    botF2Body: "Kisi bhi suspicious offer par free Scam Check button dabao",
    endChannels: "Telegram Channels • WhatsApp Channel • Free Scam Check",
  },
  en: {
    hookSub: "$20 Million Halted Mid-Wire",
    savedLine: "Stopped by a single misspelled letter",
    savedHl: "misspelled",
    bankHeadline: "The 2016 Bangladesh Bank SWIFT Breach",
    bankHl: "SWIFT",
    stolenLabel: "Wired out before anyone noticed",
    colomboHeadline: "Next $20M Wire Bound for Colombo",
    colomboHl: "$20M",
    mistakeSlam: "One tiny typo changed everything",
    typoNote: "Misspelling Foundation as \"Fandation\" flagged and froze the wire.",
    frozenSlam: "Frozen mid-route in one second",
    splitSub: "Pause for one second and verify",
    scamTitle: "Fake Job Deposit Trap",
    scamBody: "Any recruiter demanding upfront fees or crypto deposits is a scam.",
    officialTitle: "Official Employer Portal",
    officialBody: "Legitimate employers never ask applicants to pay to apply.",
    noPaySub: "Never pay to apply for a job",
    botF1Title: "STEP 01 • SKILL ALERTS",
    botF1Body: "Share your skills to get scam-screened remote openings",
    botF2Title: "STEP 02 • FREE TOOL",
    botF2Body: "Tap the free Scam Check button on any suspicious offer",
    endChannels: "Telegram Channels • WhatsApp Channel • Free Scam Check",
  },
};

/**
 * Bespoke Custom SVG 2D Route Animation for the 2016 SWIFT Heist (Dhaka -> NY -> Manila -> Colombo HALTED).
 */
const SwiftRouteDiagram: React.FC<{ accent: string; danger: string; focusColombo?: boolean; themeId: StyleArchetypeId }> = ({
  accent,
  danger,
  focusColombo = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const draw1 = interpolate(frame, [0, 18], [0, 1], { extrapolateRight: "clamp" });
  const draw2 = interpolate(frame, [4, 24], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const pulse = 1 + 0.08 * Math.sin(frame * 0.25);

  return (
    <TactileCard tilt={focusColombo ? 0.8 : -0.8} bg="#0E1524" borderColor="#111317" shadowColor={focusColombo ? accent : danger} padding="26px 24px">
      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 800, color: "#94A3B8", marginBottom: 14, letterSpacing: 1.5 }}>
        {focusColombo ? "SECOND WIRE • TARGET COLOMBO" : "FEB 2016 • SWIFT WIRE ROUTE"}
      </div>
      <svg viewBox="0 0 840 380" style={{ width: "100%", height: 360 }}>
        <path d="M 90 190 Q 250 70 410 120 T 730 95" fill="none" stroke={danger} strokeWidth="8" strokeLinecap="round" strokeDasharray="760" strokeDashoffset={focusColombo ? 0 : 760 * (1 - draw1)} opacity={focusColombo ? 0.35 : 1} />
        <path d="M 410 120 Q 560 260 720 275" fill="none" stroke={accent} strokeWidth={focusColombo ? "10" : "7"} strokeDasharray="14 10" strokeDashoffset={400 * (1 - draw2)} />

        {[
          { x: 90, y: 190, lbl: "DHAKA", sub: "Origin", col: "#38BDF8" },
          { x: 410, y: 120, lbl: "NEW YORK", sub: "Fed Reserve", col: "#FFFFFF" },
          { x: 730, y: 95, lbl: "MANILA", sub: "$81M Lost", col: danger },
          { x: 720, y: 275, lbl: "COLOMBO", sub: "$20M HALTED", col: accent },
        ].map((n, i) => {
          const sp = spring({ frame: Math.max(0, frame - i * 3), fps, config: { damping: 12, stiffness: 260 } });
          const isHot = (focusColombo && i === 3) || (!focusColombo && i === 2);
          return (
            <g key={i} transform={`translate(${n.x}, ${n.y}) scale(${sp * (isHot ? pulse : 1)})`}>
              <circle r="14" fill={n.col} stroke="#0E1524" strokeWidth="4" />
              <rect x="-88" y="22" width="176" height="58" rx="12" fill="#162033" stroke={n.col} strokeWidth={isHot ? "3.5" : "2"} />
              <text x="0" y="47" textAnchor="middle" fill="#FFFFFF" fontSize="19" fontWeight="900" fontFamily={KIT_FONT_UI}>{n.lbl}</text>
              <text x="0" y="70" textAnchor="middle" fill={n.col} fontSize="16" fontWeight="800" fontFamily={KIT_FONT_UI}>{n.sub}</text>
            </g>
          );
        })}
      </svg>
    </TactileCard>
  );
};

export const ActiveEpisode: React.FC<ActiveEpisodeProps> = (props) => {
  const { fps, durationInFrames } = useVideoConfig();
  const theme = getTheme(props.styleId);
  const c = COPY[props.lang] || COPY.en;
  const isSi = props.lang === "si";
  const b = props.beatBounds && props.beatBounds.length >= 7 ? props.beatBounds : [0, 6.5, 15.5, 24.0, 33.5, 43.0, 53.5];
  const f = (sec: number) => Math.max(0, Math.round(sec * fps));
  const mBank = props.media?.bank;
  const mColombo = props.media?.colombo;
  const darkBase = theme.defaultMode === "dark";

  // 18 High-Velocity Cuts (3 rapid cuts per beat — ZERO shots held > 2.8s!)
  const cuts: { start: number; end: number; tr: "hard" | "whip-left" | "whip-right" | "whip-up" | "zoom-punch" | "flash"; dark: boolean }[] = [];
  const trCycle: ("hard" | "whip-left" | "zoom-punch" | "whip-right" | "whip-up" | "flash")[] = [
    "hard", "zoom-punch", "whip-left",
    "flash", "whip-right", "zoom-punch",
    "whip-up", "whip-left", "flash",
    "whip-right", "zoom-punch", "whip-up",
    "whip-left", "flash", "whip-right",
    "whip-up", "flash", "zoom-punch",
  ];
  for (let bi = 0; bi < 6; bi++) {
    const t0 = b[bi];
    const t1 = b[bi + 1];
    const span = t1 - t0;
    const splits = bi === 0 ? [0, 0.36, 0.7, 1] : [0, 0.34, 0.68, 1];
    for (let si = 0; si < 3; si++) {
      const idx = bi * 3 + si;
      const st = f(t0 + span * splits[si]);
      const en = idx === 17 ? durationInFrames : f(t0 + span * splits[si + 1]);
      cuts.push({
        start: st,
        end: Math.max(st + 24, en),
        tr: trCycle[idx],
        dark: darkBase ? si !== 1 : si === 1 || bi === 5,
      });
    }
  }

  const frame = useCurrentFrame();
  const activeCut = cuts.find((ct) => frame >= ct.start && frame < ct.end) || cuts[0];
  const showFooter = frame >= f(b[4]);

  const cardTextCol = theme.personality === "glass" || theme.personality === "tech3d" ? "#F8FAFC" : "#111317";

  return (
    <AbsoluteFill style={{ backgroundColor: theme.darkBg }}>
      {/* BEAT 0 / CUT 0: Scroll-Stop Hook */}
      <Sequence from={cuts[0].start} durationInFrames={Math.max(20, cuts[0].end - cuts[0].start + 8)}>
        <CameraDrift seed={0}>
          {theme.id === "cinema_documentary" && mBank?.file ? (
            <FullBleedBroll file={mBank.file} kind={mBank.kind} darkness={0.54} seed={1} />
          ) : (
            <StageSurface theme={theme} mode={cuts[0].dark ? "dark" : "light"} bgWord="ONE LETTER" />
          )}
          <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center" }}>
            {theme.id === "cursor_blueprint" ? (
              <CursorHighlight label={`ONE WRONG LETTER • ${c.hookSub}`} accent={theme.accent} lang={props.lang} />
            ) : (
              <StickerSlam text="ONE WRONG LETTER" subtext={c.hookSub} bg={theme.danger} fg="#FFFFFF" subBg={theme.accent} subFg="#111317" lang={props.lang} />
            )}
          </AbsoluteFill>
        </CameraDrift>
      </Sequence>

      {/* BEAT 0 / CUT 1: Massive $20M Kinetic Reveal */}
      <Sequence from={cuts[1].start} durationInFrames={Math.max(20, cuts[1].end - cuts[1].start + 8)}>
        <CutTransition type={cuts[1].tr}>
          <CameraDrift seed={1}>
            <StageSurface theme={theme} mode="dark" bgWord="$20 MILLION" />
            <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
              <div style={{ fontFamily: KIT_FONT_UI, fontSize: 176, fontWeight: 900, color: theme.accent, lineHeight: 1.0, marginBottom: 20 }}>$20M</div>
              <KineticWords text={c.savedLine} highlight={c.savedHl} size={56} color="#FFFFFF" hlBg={theme.accent} hlFg="#111317" lang={props.lang} align="center" />
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 0 / CUT 2: Fast B-Roll Flash Cutaway */}
      <Sequence from={cuts[2].start} durationInFrames={Math.max(20, cuts[2].end - cuts[2].start + 8)}>
        <CutTransition type={cuts[2].tr}>
          <FullBleedBroll file={mBank?.file} kind={mBank?.kind || "image"} darkness={0.44} seed={2} />
          <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center" }}>
            <StickerSlam text="FEB 2016" subtext="SWIFT HEIST" bg="#111317" fg={theme.accent} subBg={theme.danger} subFg="#FFFFFF" lang={props.lang} />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* BEAT 1 / CUT 3: Bank Architecture Style Card */}
      <Sequence from={cuts[3].start} durationInFrames={Math.max(20, cuts[3].end - cuts[3].start + 8)}>
        <CutTransition type={cuts[3].tr}>
          <CameraDrift seed={3}>
            <StageSurface theme={theme} mode={cuts[3].dark ? "dark" : "light"} bgWord="FEB 2016" />
            <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
              {theme.id === "archival_dossier" ? (
                <ArchivalCutout file={mBank?.file} kind={mBank?.kind || "image"} caption={c.bankHeadline} accent={theme.accent} lang={props.lang} />
              ) : theme.id === "cinema_documentary" ? (
                <GlassDossier kicker="FEB 2016 • BANK HEIST" accent={theme.accent}>
                  <FramedMedia file={mBank?.file} kind={mBank?.kind || "image"} height={450} badge="DHAKA • $81M" accent={theme.accent} />
                  <div style={{ marginTop: 22 }}>
                    <KineticWords text={c.bankHeadline} highlight={c.bankHl} size={48} color="#FFFFFF" hlBg={theme.accent} hlFg="#111317" lang={props.lang} />
                  </div>
                </GlassDossier>
              ) : (
                <TactileCard theme={theme} tilt={-1.2} bg="#FFFFFF" shadowColor={theme.accent} padding="26px 26px">
                  <FramedMedia file={mBank?.file} kind={mBank?.kind || "image"} height={490} badge="FEB 2016 • BANK HEIST" accent={theme.accent} />
                  <div style={{ marginTop: 22 }}>
                    <KineticWords text={c.bankHeadline} highlight={c.bankHl} size={50} color={cardTextCol} hlBg={theme.accent} hlFg="#111317" lang={props.lang} />
                  </div>
                </TactileCard>
              )}
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 1 / CUT 4: Animated 2D SWIFT Wire Route Map */}
      <Sequence from={cuts[4].start} durationInFrames={Math.max(20, cuts[4].end - cuts[4].start + 8)}>
        <CutTransition type={cuts[4].tr}>
          <CameraDrift seed={4}>
            <StageSurface theme={theme} mode="dark" bgWord="$81M STOLEN" />
            <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
              <SwiftRouteDiagram accent={theme.accent} danger={theme.danger} themeId={theme.id} />
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 1 / CUT 5: $81M Lost Big Stat Slam */}
      <Sequence from={cuts[5].start} durationInFrames={Math.max(20, cuts[5].end - cuts[5].start + 8)}>
        <CutTransition type={cuts[5].tr}>
          <CameraDrift seed={5}>
            <StageSurface theme={theme} mode="alert" bgWord="$81M LOST" />
            <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
              <div style={{ fontFamily: KIT_FONT_UI, fontSize: 176, fontWeight: 900, color: theme.danger, lineHeight: 1.0, marginBottom: 20 }}>$81M</div>
              <KineticWords text={c.stolenLabel} size={54} color={theme.defaultMode === "dark" ? "#FFFFFF" : "#111317"} hlBg={theme.accent} hlFg="#111317" lang={props.lang} align="center" />
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 2 / CUT 6: Colombo Skyline / Mosaic Cutaway */}
      <Sequence from={cuts[6].start} durationInFrames={Math.max(20, cuts[6].end - cuts[6].start + 8)}>
        <CutTransition type={cuts[6].tr}>
          <CameraDrift seed={6}>
            <StageSurface theme={theme} mode={cuts[6].dark ? "dark" : "light"} bgWord="COLOMBO" />
            <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
              {theme.id === "royal_collage" ? (
                <MosaicGrid
                  accent={theme.accent}
                  lang={props.lang}
                  items={[
                    { title: "Dhaka SWIFT Breach", badge: "01 • ORIGIN", file: mBank?.file, kind: mBank?.kind },
                    { title: c.colomboHeadline, badge: "02 • $20M TARGET", file: mColombo?.file, kind: mColombo?.kind },
                    { title: "Routing Bank Flagged", badge: "03 • ALERT" },
                    { title: "Wire Frozen Mid-Route", badge: "04 • SAVED" },
                  ]}
                />
              ) : (
                <TactileCard theme={theme} tilt={1.1} bg="#FFFFFF" shadowColor={theme.danger} padding="26px 26px">
                  <FramedMedia file={mColombo?.file} kind={mColombo?.kind || "image"} height={490} badge="NEXT TARGET • $20M" accent={theme.danger} />
                  <div style={{ marginTop: 22 }}>
                    <KineticWords text={c.colomboHeadline} highlight={c.colomboHl} size={48} color={cardTextCol} hlBg={theme.accent} hlFg="#111317" lang={props.lang} />
                  </div>
                </TactileCard>
              )}
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 2 / CUT 7: Route Branch Focusing on Colombo $20M */}
      <Sequence from={cuts[7].start} durationInFrames={Math.max(20, cuts[7].end - cuts[7].start + 8)}>
        <CutTransition type={cuts[7].tr}>
          <CameraDrift seed={7}>
            <StageSurface theme={theme} mode="dark" bgWord="$20M TARGET" />
            <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
              <SwiftRouteDiagram accent={theme.accent} danger={theme.danger} focusColombo themeId={theme.id} />
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 2 / CUT 8: Tension Pivot Cut */}
      <Sequence from={cuts[8].start} durationInFrames={Math.max(20, cuts[8].end - cuts[8].start + 8)}>
        <CutTransition type={cuts[8].tr}>
          <FullBleedBroll file={mColombo?.file} kind={mColombo?.kind || "image"} darkness={0.55} seed={8} />
          <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center" }}>
            <StickerSlam text="ONE MISTAKE" subtext={c.mistakeSlam} bg={theme.danger} fg="#FFFFFF" subBg={theme.accent} subFg="#111317" lang={props.lang} />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* BEAT 3 / CUT 9: Typo Document Reveal — Highlighting "Fandation"! */}
      <Sequence from={cuts[9].start} durationInFrames={Math.max(20, cuts[9].end - cuts[9].start + 8)}>
        <CutTransition type={cuts[9].tr}>
          <CameraDrift seed={9}>
            <StageSurface theme={theme} mode="light" bgWord="FANDATION" />
            <AbsoluteFill style={{ padding: "170px 56px 300px", justifyContent: "center" }}>
              <TactileCard theme={theme} tilt={-1.5} bg="#FFFDF8" shadowColor={theme.accent} padding="38px 36px">
                <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900, color: theme.danger, marginBottom: 18, letterSpacing: 1.5 }}>SWIFT WIRE INSTRUCTION</div>
                <div style={{ fontFamily: KIT_FONT_UI, fontSize: 44, fontWeight: 800, color: cardTextCol, lineHeight: 1.38 }}>
                  Beneficiary: Shalika{" "}
                  <span style={{ backgroundColor: theme.accent, color: "#111317", padding: "4px 14px", borderRadius: 10, border: "3px solid #111317" }}>Fandation</span>
                </div>
                <div style={{ marginTop: 24, fontFamily: kitFont(props.lang, theme.useSerifDisplay), fontSize: isSi ? 32 : 34, fontWeight: 600, color: cardTextCol === "#F8FAFC" ? "#CBD5E1" : "#334155", lineHeight: isSi ? 1.42 : 1.3, letterSpacing: isSi ? 0 : undefined }}>
                  {c.typoNote}
                </div>
              </TactileCard>
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 3 / CUT 10: Alert Slam "WIRE FROZEN" */}
      <Sequence from={cuts[10].start} durationInFrames={Math.max(20, cuts[10].end - cuts[10].start + 8)}>
        <CutTransition type={cuts[10].tr}>
          <CameraDrift seed={10}>
            <StageSurface theme={theme} mode="dark" bgWord="HALTED" />
            <AbsoluteFill style={{ padding: "180px 56px 300px", justifyContent: "center", alignItems: "center" }}>
              <StickerSlam text="WIRE FROZEN" subtext={c.frozenSlam} bg={theme.accent} fg="#111317" subBg="#FFFFFF" subFg="#111317" lang={props.lang} />
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 3 / CUT 11: Real Bank B-Roll Relief Cutaway */}
      <Sequence from={cuts[11].start} durationInFrames={Math.max(20, cuts[11].end - cuts[11].start + 8)}>
        <CutTransition type={cuts[11].tr}>
          <FullBleedBroll file={mBank?.file} kind={mBank?.kind || "image"} darkness={0.48} seed={11} />
          <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center" }}>
            <KineticWords text={c.savedLine} highlight={c.savedHl} size={58} color="#FFFFFF" hlBg={theme.accent} hlFg="#111317" lang={props.lang} align="center" />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* BEAT 4 / CUT 12: 50/50 Split-Impact Transition */}
      <Sequence from={cuts[12].start} durationInFrames={Math.max(20, cuts[12].end - cuts[12].start + 8)}>
        <CutTransition type={cuts[12].tr}>
          <SplitImpactBg leftColor={theme.accent} rightColor={theme.lightBg} />
          <AbsoluteFill style={{ padding: "180px 56px 300px", justifyContent: "center", alignItems: "center" }}>
            <StickerSlam text="1-SECOND CHECK" subtext={c.splitSub} bg="#111317" fg={theme.accent} subBg="#FFFFFF" subFg="#111317" lang={props.lang} />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* BEAT 4 / CUT 13: Fake vs Official Browser Mockup */}
      <Sequence from={cuts[13].start} durationInFrames={Math.max(20, cuts[13].end - cuts[13].start + 8)}>
        <CutTransition type={cuts[13].tr}>
          <CameraDrift seed={13}>
            <StageSurface theme={theme} mode="alert" bgWord="SCAM CHECK" />
            <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center", gap: 26 }}>
              <BrowserCard url="wa-easy-task.xyz/deposit" status="scam" title={c.scamTitle} body={c.scamBody} lang={props.lang} />
              <BrowserCard url="company.com/careers" status="official" title={c.officialTitle} body={c.officialBody} lang={props.lang} />
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 4 / CUT 14: Tilted Crimson Sticker Slam + Caution Tape */}
      <Sequence from={cuts[14].start} durationInFrames={Math.max(20, cuts[14].end - cuts[14].start + 8)}>
        <CutTransition type={cuts[14].tr}>
          <CameraDrift seed={14}>
            <StageSurface theme={theme} mode={cuts[14].dark ? "dark" : "alert"} bgWord="NO PAYMENT" />
            <AbsoluteFill style={{ padding: "180px 56px 300px", justifyContent: "center", alignItems: "center", gap: 36 }}>
              {theme.id === "dark_tech_3d" && <CautionTapeBanner text="SCAM ALERT • NEVER PAY FEES" bg={theme.accent} fg="#090D14" />}
              <StickerSlam text="NO PAYMENT" subtext={c.noPaySub} bg={theme.danger} fg="#FFFFFF" subBg={theme.accent} subFg="#111317" lang={props.lang} />
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 5 / CUT 15: @GigniloBot Step 1 (Skill Onboarding) */}
      <Sequence from={cuts[15].start} durationInFrames={Math.max(20, cuts[15].end - cuts[15].start + 8)}>
        <CutTransition type={cuts[15].tr}>
          <CameraDrift seed={15}>
            <StageSurface theme={theme} mode="dark" bgWord="@GIGNILOBOT" />
            <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
              <TelegramCard
                handle="@GigniloBot"
                subtitle="Telegram Channels + WhatsApp + Bot"
                feature1Title={c.botF1Title}
                feature1Body={c.botF1Body}
                feature2Title={c.botF2Title}
                feature2Body={c.botF2Body}
                accent={theme.accent}
                lang={props.lang}
                focusStep={1}
              />
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 5 / CUT 16: @GigniloBot Step 2 (Free Scam Check Highlighted!) */}
      <Sequence from={cuts[16].start} durationInFrames={Math.max(20, cuts[16].end - cuts[16].start + 8)}>
        <CutTransition type={cuts[16].tr}>
          <CameraDrift seed={16}>
            <StageSurface theme={theme} mode="dark" bgWord="SCAM CHECK" />
            <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
              <TelegramCard
                handle="@GigniloBot"
                subtitle="Free Scam Check + Daily Channels"
                feature1Title={c.botF1Title}
                feature1Body={c.botF1Body}
                feature2Title={c.botF2Title}
                feature2Body={c.botF2Body}
                accent={theme.accent}
                lang={props.lang}
                focusStep={2}
              />
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* BEAT 5 / CUT 17: Crisp Dark Brand Outro */}
      <Sequence from={cuts[17].start} durationInFrames={Math.max(24, cuts[17].end - cuts[17].start)}>
        <CutTransition type={cuts[17].tr}>
          <CameraDrift seed={17}>
            <StageSurface theme={theme} mode="dark" bgWord="GIGNILO" />
            <AbsoluteFill style={{ padding: "180px 56px 280px", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
              <div style={{ width: 132, height: 132, borderRadius: 32, backgroundColor: "#FFFFFF", color: "#111317", fontFamily: KIT_FONT_UI, fontSize: 76, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 30, boxShadow: `0 0 48px ${theme.accent}44` }}>G</div>
              <div style={{ backgroundColor: theme.danger, color: "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 32, fontWeight: 900, padding: "12px 34px", borderRadius: 999, marginBottom: 24 }}>NEVER PAY TO APPLY</div>
              <div style={{ fontFamily: KIT_FONT_UI, fontSize: 40, fontWeight: 900, color: theme.accent, marginBottom: 14 }}>@GigniloBot • Link in Bio</div>
              <div style={{ fontFamily: KIT_FONT_UI, fontSize: 30, fontWeight: 700, color: "#CBD5E1" }}>{c.endChannels}</div>
            </AbsoluteFill>
          </CameraDrift>
        </CutTransition>
      </Sequence>

      {/* ZERO-OVERFLOW CENTERED CAPTION BAR */}
      <SafeCaptionBar words={props.words} lang={props.lang} accent={theme.accent} />

      {/* SUBTLE VIEWFINDER CHROME + DISCLAIMER */}
      <ViewfinderOverlay theme={theme} isDark={activeCut.dark} topRight="GIGNILO • STUDIO" bottomLeft="SCAM-SCREENED NETWORK" footer={props.footer} showFooter={showFooter} />
    </AbsoluteFill>
  );
};
