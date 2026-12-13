import React from "react";
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import {
  BrowserCard,
  CutTransition,
  FramedMedia,
  KIT_FONT_UI,
  KineticWords,
  SafeCaptionBar,
  SplitImpactBg,
  StageSurface,
  StickerSlam,
  TactileCard,
  TelegramCard,
  ViewfinderOverlay,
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

/**
 * Bespoke Custom SVG 2D Route Animation for the 2016 SWIFT Heist (Dhaka -> NY -> Manila -> Colombo STOPPED!)
 * Notice: NO generic radar slop, NO green ✓ on stolen money! Clean editorial storytelling!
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
        {/* Dhaka -> NY -> Manila ($81M stolen) */}
        <path d="M 90 190 Q 250 70 410 120 T 730 95" fill="none" stroke={danger} strokeWidth="8" strokeLinecap="round" strokeDasharray="760" strokeDashoffset={760 * (1 - draw1)} />
        {/* NY -> Colombo ($20M HALTED by typo!) */}
        <path d="M 410 120 Q 560 260 720 275" fill="none" stroke={accent} strokeWidth="8" strokeDasharray="14 10" strokeDashoffset={400 * (1 - draw2)} />

        {[
          { x: 90, y: 190, lbl: "DHAKA", sub: "Origin", col: "#38BDF8" },
          { x: 410, y: 120, lbl: "NEW YORK", sub: "Fed Reserve", col: "#FFFFFF" },
          { x: 730, y: 95, lbl: "MANILA", sub: "$81M Lost", col: danger },
          { x: 720, y: 275, lbl: "COLOMBO", sub: "$20M STOPPED", col: accent },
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
  const b = props.beatBounds && props.beatBounds.length >= 7 ? props.beatBounds : [0, 6.5, 15.5, 24.0, 33.5, 43.0, 53.5];
  const f = (sec: number) => Math.max(0, Math.round(sec * fps));
  const mBank = props.media?.bank;
  const mColombo = props.media?.colombo;

  // 11 Fast Tactile Cuts locked strictly to the 6 measured audio beats!
  const cuts = [
    { start: f(b[0]), end: f(b[0] + (b[1] - b[0]) * 0.52), tr: "hard" as const, dark: false },
    { start: f(b[0] + (b[1] - b[0]) * 0.52), end: f(b[1]), tr: "zoom-punch" as const, dark: true },
    { start: f(b[1]), end: f(b[1] + (b[2] - b[1]) * 0.55), tr: "whip-left" as const, dark: false },
    { start: f(b[1] + (b[2] - b[1]) * 0.55), end: f(b[2]), tr: "flash" as const, dark: true },
    { start: f(b[2]), end: f(b[3]), tr: "whip-up" as const, dark: false },
    { start: f(b[3]), end: f(b[3] + (b[4] - b[3]) * 0.6), tr: "whip-right" as const, dark: false },
    { start: f(b[3] + (b[4] - b[3]) * 0.6), end: f(b[4]), tr: "zoom-punch" as const, dark: false },
    { start: f(b[4]), end: f(b[4] + (b[5] - b[4]) * 0.5), tr: "whip-left" as const, dark: false },
    { start: f(b[4] + (b[5] - b[4]) * 0.5), end: f(b[5]), tr: "whip-up" as const, dark: false },
    { start: f(b[5]), end: f(b[5] + (b[6] - b[5]) * 0.55), tr: "flash" as const, dark: true },
    { start: f(b[5] + (b[6] - b[5]) * 0.55), end: durationInFrames, tr: "zoom-punch" as const, dark: true },
  ];

  const frame = useCurrentFrame();
  const activeCut = cuts.find((c) => frame >= c.start && frame < c.end) || cuts[0];
  const showFooter = frame >= f(b[4]);

  return (
    <AbsoluteFill style={{ backgroundColor: theme.darkBg }}>
      {/* CUT 0: Scroll-Stop Tactile Hook (Paper + Lime Tag + Giant Ghost Type) */}
      <Sequence from={cuts[0].start} durationInFrames={Math.max(20, cuts[0].end - cuts[0].start + 8)}>
        <StageSurface theme={theme} mode="light" bgWord="ONE LETTER" />
        <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center" }}>
          <StickerSlam text="ONE WRONG LETTER" subtext="ඩොලර් මිලියන 20ක් බේරුණා!" bg={theme.danger} fg="#FFFFFF" subBg={theme.accent} subFg="#111317" lang={props.lang} />
        </AbsoluteFill>
      </Sequence>

      {/* CUT 1: Massive $20M Number Reveal */}
      <Sequence from={cuts[1].start} durationInFrames={Math.max(20, cuts[1].end - cuts[1].start + 8)}>
        <CutTransition type={cuts[1].tr}>
          <StageSurface theme={theme} mode="dark" bgWord="$20 MILLION" />
          <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 176, fontWeight: 900, color: theme.accent, lineHeight: 1.0, marginBottom: 20 }}>$20M</div>
            <KineticWords text="එක වැරදි ඉංග්‍රීසි අකුරකින් බේරුණු මුදල" highlight="බේරුණු" size={56} color="#FFFFFF" hlBg={theme.accent} hlFg="#111317" lang={props.lang} align="center" />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 2: Real Bank Architecture Framed Inside Tactile Offset Card */}
      <Sequence from={cuts[2].start} durationInFrames={Math.max(20, cuts[2].end - cuts[2].start + 8)}>
        <CutTransition type={cuts[2].tr}>
          <StageSurface theme={theme} mode="light" bgWord="FEB 2016" />
          <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
            <TactileCard tilt={-1.2} bg="#FFFFFF" shadowColor={theme.accent} padding="26px 26px">
              <FramedMedia file={mBank?.file} kind={mBank?.kind || "image"} height={490} badge="FEB 2016 • BANK HEIST" accent={theme.accent} />
              <div style={{ marginTop: 22 }}>
                <KineticWords text="බංග්ලාදේශ මහ බැංකු SWIFT හැක් එක" highlight="SWIFT" size={50} color="#111317" hlBg={theme.accent} hlFg="#111317" lang={props.lang} />
              </div>
            </TactileCard>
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

      {/* CUT 4: Real Colombo Skyline Framed Inside Tactile Card */}
      <Sequence from={cuts[4].start} durationInFrames={Math.max(20, cuts[4].end - cuts[4].start + 8)}>
        <CutTransition type={cuts[4].tr}>
          <StageSurface theme={theme} mode="light" bgWord="COLOMBO" />
          <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
            <TactileCard tilt={1.1} bg="#FFFFFF" shadowColor={theme.danger} padding="26px 26px">
              <FramedMedia file={mColombo?.file} kind={mColombo?.kind || "image"} height={490} badge="NEXT TARGET • $20M" accent={theme.danger} />
              <div style={{ marginTop: 22 }}>
                <KineticWords text="ලංකාවේ NGO එකක නමට එවන්න හැදුවා" highlight="NGO" size={48} color="#111317" hlBg={theme.accent} hlFg="#111317" lang={props.lang} />
              </div>
            </TactileCard>
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 5: Typo Document Reveal — Highlighting "Fandation"! */}
      <Sequence from={cuts[5].start} durationInFrames={Math.max(20, cuts[5].end - cuts[5].start + 8)}>
        <CutTransition type={cuts[5].tr}>
          <StageSurface theme={theme} mode="light" bgWord="FANDATION" />
          <AbsoluteFill style={{ padding: "170px 56px 300px", justifyContent: "center" }}>
            <TactileCard tilt={-1.5} bg="#FFFDF8" shadowColor={theme.accent} padding="38px 36px">
              <div style={{ fontFamily: KIT_FONT_UI, fontSize: 22, fontWeight: 900, color: theme.danger, marginBottom: 18, letterSpacing: 1.5 }}>SWIFT WIRE INSTRUCTION</div>
              <div style={{ fontFamily: KIT_FONT_UI, fontSize: 44, fontWeight: 800, color: "#111317", lineHeight: 1.38 }}>
                Beneficiary: Shalika{" "}
                <span style={{ backgroundColor: theme.accent, padding: "4px 14px", borderRadius: 10, border: "3px solid #111317" }}>Fandation</span>
              </div>
              <div style={{ marginTop: 24, fontSize: 32, fontWeight: 700, color: "#334155" }}>
                Foundation → &quot;Fandation&quot; වැරදි අකුරෙන් මුළු transfer එකම නැවතුණා!
              </div>
            </TactileCard>
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 6: Exact video_2.mp4 50/50 Electric Lime Split-Impact! */}
      <Sequence from={cuts[6].start} durationInFrames={Math.max(20, cuts[6].end - cuts[6].start + 8)}>
        <CutTransition type={cuts[6].tr}>
          <SplitImpactBg leftColor={theme.accent} rightColor={theme.lightBg} />
          <AbsoluteFill style={{ padding: "180px 56px 300px", justifyContent: "center", alignItems: "center" }}>
            <StickerSlam text="1-SECOND CHECK" subtext="තත්පරයක් නතර වෙලා බලන්න!" bg="#111317" fg={theme.accent} subBg="#FFFFFF" subFg="#111317" lang={props.lang} />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 7: Fake vs Official Browser Mockup (Exact video_2.mp4 00:24 style!) */}
      <Sequence from={cuts[7].start} durationInFrames={Math.max(20, cuts[7].end - cuts[7].start + 8)}>
        <CutTransition type={cuts[7].tr}>
          <StageSurface theme={theme} mode="alert" bgWord="SCAM CHECK" />
          <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center", gap: 26 }}>
            <BrowserCard url="wa-easy-task.xyz/deposit" status="scam" title="Fake Job Deposit Trap" body="Apply කරන්න හෝ registration fee ඉල්ලනවා නම් 100% Scam." lang={props.lang} />
            <BrowserCard url="company.com/careers" status="official" title="Official Employer Portal" body="ඇත්ත සමාගම් කවදාවත් apply කරන්න සල්ලි ඉල්ලන්නේ නෑ." lang={props.lang} />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 8: Tilted Crimson Sticker Slam (Exact video_2.mp4 00:36!) */}
      <Sequence from={cuts[8].start} durationInFrames={Math.max(20, cuts[8].end - cuts[8].start + 8)}>
        <CutTransition type={cuts[8].tr}>
          <StageSurface theme={theme} mode="alert" bgWord="NO PAYMENT" />
          <AbsoluteFill style={{ padding: "180px 56px 300px", justifyContent: "center", alignItems: "center" }}>
            <StickerSlam text="NO PAYMENT" subtext="සල්ලි යවන්න එපා!" bg={theme.danger} fg="#FFFFFF" subBg={theme.accent} subFg="#111317" lang={props.lang} />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 9: GIGNILO Bot + Channels Card (Exact video_2.mp4 01:00 style!) */}
      <Sequence from={cuts[9].start} durationInFrames={Math.max(20, cuts[9].end - cuts[9].start + 8)}>
        <CutTransition type={cuts[9].tr}>
          <StageSurface theme={theme} mode="dark" bgWord="@GIGNILOBOT" />
          <AbsoluteFill style={{ padding: "160px 56px 300px", justifyContent: "center" }}>
            <TelegramCard
              handle="@GigniloBot"
              subtitle="Telegram + WhatsApp Channels + Bot"
              feature1Title="STEP 01 • PERSONAL FEED"
              feature1Body="ඔයාගේ skills දීලා scam-screen කරපු remote jobs ගන්න"
              feature2Title="STEP 02 • FREE TOOL"
              feature2Body="Scam Check button එකෙන් ඕනෑම offer එකක් නොමිලේ බලාගන්න"
              accent={theme.accent}
              lang={props.lang}
            />
          </AbsoluteFill>
        </CutTransition>
      </Sequence>

      {/* CUT 10: Crisp Dark Brand Outro (Exact video_2.mp4 01:08!) */}
      <Sequence from={cuts[10].start} durationInFrames={Math.max(24, cuts[10].end - cuts[10].start)}>
        <CutTransition type={cuts[10].tr}>
          <StageSurface theme={theme} mode="dark" bgWord="GIGNILO" />
          <AbsoluteFill style={{ padding: "180px 56px 280px", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
            <div style={{ width: 132, height: 132, borderRadius: 32, backgroundColor: "#FFFFFF", color: "#111317", fontFamily: KIT_FONT_UI, fontSize: 76, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 30, boxShadow: `0 0 48px ${theme.accent}44` }}>G</div>
            <div style={{ backgroundColor: theme.danger, color: "#FFFFFF", fontFamily: KIT_FONT_UI, fontSize: 32, fontWeight: 900, padding: "12px 34px", borderRadius: 999, marginBottom: 24 }}>NEVER PAY TO APPLY</div>
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 40, fontWeight: 900, color: theme.accent, marginBottom: 14 }}>@GigniloBot • Link in Bio</div>
            <div style={{ fontSize: 30, fontWeight: 700, color: "#CBD5E1" }}>Telegram Channels • WhatsApp Channel • Free Scam Check</div>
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
