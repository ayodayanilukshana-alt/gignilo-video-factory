import React from "react";
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import {
  ArchivalCutout,
  BrowserCard,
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
    colomboHeadline: string;
    colomboHl: string;
    typoNote: string;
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
    colomboHeadline: "ලංකාවේ NGO එකක නමට එවන්න හැදුවා",
    colomboHl: "NGO",
    typoNote: "Foundation → \"Fandation\" වැරදි අකුරෙන් මුළු transfer එකම නැවතුණා.",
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
    colomboHeadline: "Sri Lanka NGO ke naam $20M bhejne ki koshish",
    colomboHl: "$20M",
    typoNote: "Foundation ke bajaye \"Fandation\" type hote hi poora wire ruk gaya.",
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
    colomboHeadline: "Next $20M Wire Bound for Colombo",
    colomboHl: "$20M",
    typoNote: "Misspelling Foundation as \"Fandation\" flagged and froze the wire.",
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
 * Zero generic radar slop, zero green checkmarks on stolen money.
 */
const SwiftRouteDiagram: React.FC<{ accent: string; danger: string }> = ({ accent, danger }) => {
  const frame = useCurrentFrame();
  const draw1 = interpolate(frame, [0, 18], [0, 1], { extrapolateRight: "clamp" });
  const draw2 = interpolate(frame, [14, 34], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <TactileCard tilt={-0.8} bg="#0E1524" borderColor="#111317" shadowColor={accent} padding="26px 24px">
      <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 800, color: "#94A3B8", marginBottom: 14, letterSpacing: 1.5 }}>
        FEB 2016 • SWIFT WIRE ROUTE
      </div>
      <svg viewBox="0 0 840 380" style={{ width: "100%", height: 360 }}>
        <path d="M 90 190 Q 250 70 410 120 T 730 95" fill="none" stroke={danger} strokeWidth="8" strokeLinecap="round" strokeDasharray="760" strokeDashoffset={760 * (1 - draw1)} />
        <path d="M 410 120 Q 560 260 720 275" fill="none" stroke={accent} strokeWidth="8" strokeDasharray="14 10" strokeDashoffset={400 * (1 - draw2)} />

        {[
          { x: 90, y: 190, lbl: "DHAKA", sub: "Origin", col: "#38BDF8" },
          { x: 410, y: 120, lbl: "NEW YORK", sub: "Fed Reserve", col: "#FFFFFF" },
          { x: 730, y: 95, lbl: "MANILA", sub: "$81M Lost", col: danger },
          { x: 720, y: 275, lbl: "COLOMBO", sub: "$20M HALTED", col: accent },
        ].map((n, i) => (
          <g key={i} transform={`translate(${n.x}, ${n.y})`}>
            <circle r="14" fill={n.col} stroke="#0E1524" strokeWidth="4" />
            <rect x="-86" y="22" width="172" height="58" rx="12" fill="#162033" stroke={n.col} strokeWidth="2" />
            <text x="0" y="47" textAnchor="middle" fill="#FFFFFF" fontSize="19" fontWeight="900" fontFamily={KIT_FONT_UI}>{n.lbl}</text>
            <text x="0" y="70" textAnchor="middle" fill={n.col} fontSize="16" fontWeight="800" fontFamily={KIT_FONT_UI}>{n.sub}</text>
          </g>
        ))}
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

  const cuts = [
    { start: f(b[0]), end: f(b[0] + (b[1] - b[0]) * 0.52), tr: "hard" as const, dark: theme.id === "cinema_documentary" || theme.id === "dark_tech_3d" },
    { start: f(b[0] + (b[1] - b[0]) * 0.52), end: f(b[1]), tr: "zoom-punch" as const, dark: true },
    { start: f(b[1]), end: f(b[1] + (b[2] - b[1]) * 0.55), tr: "whip-left" as const, dark: theme.id === "cinema_documentary" },
    { start: f(b[1] + (b[2] - b[1]) * 0.55), end: f(b[2]), tr: "flash" as const, dark: true },
    { start: f(b[2]), end: f(b[3]), tr: "whip-up" as const, dark: theme.id === "dark_tech_3d" },
    { start: f(b[3]), end: f(b[3] + (b[4] - b[3]) * 0.6), tr: "whip-right" as const, dark: false },
    { start: f(b[3] + (b[4] - b[3]) * 0.6), end: f(b[4]), tr: "zoom-punch" as const, dark: false },
    { start: f(b[4]), end: f(b[4] + (b[5] - b[4]) * 0.5), tr: "whip-left" as const, dark: false },
    { start: f(b[4] + (b[5] - b[4]) * 0.5), end: f(b[5]), tr: "whip-up" as const, dark: theme.id === "dark_tech_3d" },
    { start: f(b[5]), end: f(b[5] + (b[6] - b[5]) * 0.55), tr: "flash" as const, dark: true },
    { start: f(b[5] + (b[6] - b[5]) * 0.55), end: durationInFrames, tr: "zoom-punch" as const, dark: true },
  ];

  const frame = useCurrentFrame();
  const activeCut = cuts.find((ct) => frame >= ct.start && frame < ct.end) || cuts[0];
  const showFooter = frame >= f(b[4]);

  return (
    <AbsoluteFill style={{ backgroundColor: theme.darkBg }}>
      {/* CUT 0: Scroll-Stop Hook adapted to Style Archetype */}
      <Sequence from={cuts[0].start} durationInFrames={Math.max(20, cuts[0].end - cuts[0].start + 8)}>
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
      </Sequence>

      {/* CUT 1: Massive $20M Number Reveal */}
      <Sequence from={cuts[1].start} durationInFrames={Math.max(20, cuts[1].end - cuts[1].start + 8)}>
        <CutTransition type={cuts[1].tr}>
          <StageSurface theme={theme} mode="dark" bgWord="$20 MILLION" />
          <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 176, fontWeight: 900, color: theme.accent, lineHeight: 1.0, marginBottom: 20 }}>$20M</div>
            <KineticWords text={c.savedLine} highlight={c.savedHl} size={56} color="#FFFFFF" hlBg={theme.accent} hlFg="#111317" lang={props.lang} align="center" />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 2: Real Bank Architecture — adapts between ArchivalCutout, GlassDossier, MosaicGrid, TactileCard */}
      <Sequence from={cuts[2].start} durationInFrames={Math.max(20, cuts[2].end - cuts[2].start + 8)}>
        <CutTransition type={cuts[2].tr}>
          <StageSurface theme={theme} mode={cuts[2].dark ? "dark" : "light"} bgWord="FEB 2016" />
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
              <TactileCard tilt={-1.2} bg="#FFFFFF" shadowColor={theme.accent} radius={theme.cardRadius} shadowOffset={theme.shadowOffset} padding="26px 26px">
                <FramedMedia file={mBank?.file} kind={mBank?.kind || "image"} height={490} badge="FEB 2016 • BANK HEIST" accent={theme.accent} />
                <div style={{ marginTop: 22 }}>
                  <KineticWords text={c.bankHeadline} highlight={c.bankHl} size={50} color="#111317" hlBg={theme.accent} hlFg="#111317" lang={props.lang} />
                </div>
              </TactileCard>
            )}
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 3: Custom Animated 2D SWIFT Wire Route Map */}
      <Sequence from={cuts[3].start} durationInFrames={Math.max(20, cuts[3].end - cuts[3].start + 8)}>
        <CutTransition type={cuts[3].tr}>
          <StageSurface theme={theme} mode="dark" bgWord="$81M STOLEN" />
          <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
            <SwiftRouteDiagram accent={theme.accent} danger={theme.danger} />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 4: Real Colombo Skyline Framed / Mosaic */}
      <Sequence from={cuts[4].start} durationInFrames={Math.max(20, cuts[4].end - cuts[4].start + 8)}>
        <CutTransition type={cuts[4].tr}>
          <StageSurface theme={theme} mode={cuts[4].dark ? "dark" : "light"} bgWord="COLOMBO" />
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
              <TactileCard tilt={1.1} bg="#FFFFFF" shadowColor={theme.danger} radius={theme.cardRadius} shadowOffset={theme.shadowOffset} padding="26px 26px">
                <FramedMedia file={mColombo?.file} kind={mColombo?.kind || "image"} height={490} badge="NEXT TARGET • $20M" accent={theme.danger} />
                <div style={{ marginTop: 22 }}>
                  <KineticWords text={c.colomboHeadline} highlight={c.colomboHl} size={48} color="#111317" hlBg={theme.accent} hlFg="#111317" lang={props.lang} />
                </div>
              </TactileCard>
            )}
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 5: Typo Document Reveal — Highlighting "Fandation"! */}
      <Sequence from={cuts[5].start} durationInFrames={Math.max(20, cuts[5].end - cuts[5].start + 8)}>
        <CutTransition type={cuts[5].tr}>
          <StageSurface theme={theme} mode="light" bgWord="FANDATION" />
          <AbsoluteFill style={{ padding: "170px 56px 300px", justifyContent: "center" }}>
            <TactileCard tilt={-1.5} bg="#FFFDF8" shadowColor={theme.accent} radius={theme.cardRadius} shadowOffset={theme.shadowOffset} padding="38px 36px">
              <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900, color: theme.danger, marginBottom: 18, letterSpacing: 1.5 }}>SWIFT WIRE INSTRUCTION</div>
              <div style={{ fontFamily: KIT_FONT_UI, fontSize: 44, fontWeight: 800, color: "#111317", lineHeight: 1.38 }}>
                Beneficiary: Shalika{" "}
                <span style={{ backgroundColor: theme.accent, color: "#111317", padding: "4px 14px", borderRadius: 10, border: "3px solid #111317" }}>Fandation</span>
              </div>
              <div style={{ marginTop: 24, fontFamily: kitFont(props.lang), fontSize: isSi ? 32 : 34, fontWeight: 600, color: "#334155", lineHeight: isSi ? 1.42 : 1.3, letterSpacing: isSi ? 0 : undefined }}>
                {c.typoNote}
              </div>
            </TactileCard>
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 6: 50/50 Split-Impact Transition */}
      <Sequence from={cuts[6].start} durationInFrames={Math.max(20, cuts[6].end - cuts[6].start + 8)}>
        <CutTransition type={cuts[6].tr}>
          <SplitImpactBg leftColor={theme.accent} rightColor={theme.lightBg} />
          <AbsoluteFill style={{ padding: "180px 56px 300px", justifyContent: "center", alignItems: "center" }}>
            <StickerSlam text="1-SECOND CHECK" subtext={c.splitSub} bg="#111317" fg={theme.accent} subBg="#FFFFFF" subFg="#111317" lang={props.lang} />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 7: Fake vs Official Browser Mockup */}
      <Sequence from={cuts[7].start} durationInFrames={Math.max(20, cuts[7].end - cuts[7].start + 8)}>
        <CutTransition type={cuts[7].tr}>
          <StageSurface theme={theme} mode="alert" bgWord="SCAM CHECK" />
          <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center", gap: 26 }}>
            <BrowserCard url="wa-easy-task.xyz/deposit" status="scam" title={c.scamTitle} body={c.scamBody} lang={props.lang} />
            <BrowserCard url="company.com/careers" status="official" title={c.officialTitle} body={c.officialBody} lang={props.lang} />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 8: Tilted Crimson Sticker Slam + Optional Caution Tape */}
      <Sequence from={cuts[8].start} durationInFrames={Math.max(20, cuts[8].end - cuts[8].start + 8)}>
        <CutTransition type={cuts[8].tr}>
          <StageSurface theme={theme} mode={cuts[8].dark ? "dark" : "alert"} bgWord="NO PAYMENT" />
          <AbsoluteFill style={{ padding: "180px 56px 300px", justifyContent: "center", alignItems: "center", gap: 36 }}>
            {theme.id === "dark_tech_3d" && <CautionTapeBanner text="SCAM ALERT • NEVER PAY FEES" bg={theme.accent} fg="#090D14" />}
            <StickerSlam text="NO PAYMENT" subtext={c.noPaySub} bg={theme.danger} fg="#FFFFFF" subBg={theme.accent} subFg="#111317" lang={props.lang} />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 9: GIGNILO Bot + Channels Card */}
      <Sequence from={cuts[9].start} durationInFrames={Math.max(20, cuts[9].end - cuts[9].start + 8)}>
        <CutTransition type={cuts[9].tr}>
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
            />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 10: Crisp Dark Brand Outro */}
      <Sequence from={cuts[10].start} durationInFrames={Math.max(24, cuts[10].end - cuts[10].start)}>
        <CutTransition type={cuts[10].tr}>
          <StageSurface theme={theme} mode="dark" bgWord="GIGNILO" />
          <AbsoluteFill style={{ padding: "180px 56px 280px", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
            <div style={{ width: 132, height: 132, borderRadius: 32, backgroundColor: "#FFFFFF", color: "#111317", fontFamily: KIT_FONT_UI, fontSize: 76, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 30, boxShadow: `0 0 48px ${theme.accent}44` }}>G</div>
            <div style={{ backgroundColor: theme.danger, color: "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 32, fontWeight: 900, padding: "12px 34px", borderRadius: 999, marginBottom: 24 }}>NEVER PAY TO APPLY</div>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 40, fontWeight: 900, color: theme.accent, marginBottom: 14 }}>@GigniloBot • Link in Bio</div>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 30, fontWeight: 700, color: "#CBD5E1" }}>{c.endChannels}</div>
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* ZERO-OVERFLOW CENTERED CAPTION BAR */}
      <SafeCaptionBar words={props.words} lang={props.lang} accent={theme.accent} />

      {/* SUBTLE VIEWFINDER CHROME + DISCLAIMER */}
      <ViewfinderOverlay theme={theme} isDark={activeCut.dark} topRight="GIGNILO • STUDIO" bottomLeft="SCAM-SCREENED NETWORK" footer={props.footer} showFooter={showFooter} />
    </AbsoluteFill>
  );
};
