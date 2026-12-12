import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { type ResolvedFont, SmartText } from "../fonts/fontRegistry";
import type { FactoryScene, StyleDNA } from "../types";
import { VectorIcon } from "./VectorIcons";

// 1. REF 1 (video_2 00:00 & 00:06): Off-white architectural dot-grid + glossy dark corner blobs + dashed cursor box!
export const AECursorSelect: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 230, mass: 0.55 } });
  const click = frame >= 16 && frame <= 21 ? 0.93 : 1.0;
  const cx = interpolate(sp, [0, 1], [-170, 0]);
  const cy = interpolate(sp, [0, 1], [130, 0]);
  const fl = Math.sin(frame * 0.08) * 14;

  return (
    <AbsoluteFill style={{ backgroundColor: "#F4F4F2", backgroundImage: "radial-gradient(rgba(17,19,23,0.18) 2px, transparent 2px)", backgroundSize: "40px 40px", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "150px 58px 250px", overflow: "hidden" }}>
      <div style={{ position: "absolute", top: -110 + fl, left: -90, width: 320, height: 320, borderRadius: "42% 58% 60% 40% / 45% 45% 55% 55%", background: "radial-gradient(circle at 35% 35%, #3F3F46, #111113 72%)", boxShadow: "0 24px 55px rgba(0,0,0,0.24)", transform: "rotate(-18deg)" }} />
      <div style={{ position: "absolute", bottom: -115 - fl, right: -85, width: 340, height: 340, borderRadius: "55% 45% 40% 60% / 50% 60% 40% 50%", background: "radial-gradient(circle at 30% 30%, #3F3F46, #111113 72%)", boxShadow: "0 24px 55px rgba(0,0,0,0.24)", transform: "rotate(22deg)" }} />

      <div style={{ position: "relative", maxWidth: 920, width: "100%", transform: `scale(${interpolate(sp, [0, 1], [0.76, 1]) * click})` }}>
        <div style={{ border: "3.5px dashed #18181B", background: "rgba(255,255,255,0.88)", padding: "46px 40px", textAlign: "center", position: "relative", boxShadow: "0 22px 60px rgba(0,0,0,0.09)" }}>
          {[{ top: -9, left: -9 }, { top: -9, right: -9 }, { bottom: -9, left: -9 }, { bottom: -9, right: -9 }].map((pos, i) => (
            <div key={i} style={{ position: "absolute", width: 16, height: 16, borderRadius: 4, background: "#111317", border: "3px solid #FFFFFF", ...pos }} />
          ))}
          {scene.kicker && <div style={{ fontSize: 24, fontWeight: 800, color: "#52525B", letterSpacing: isSi ? 0 : 3, marginBottom: 14 }}>{scene.kicker}</div>}
          <div style={{ fontSize: isSi ? 60 : 74, fontWeight: 900, color: "#111317", lineHeight: isSi ? 1.36 : 1.06 }}>
            <SmartText text={scene.headline} font={font} highlight={scene.highlight} hlBg={accent} hlFg="#111317" />
          </div>
          {scene.subtext && <div style={{ marginTop: 18, display: "inline-block", background: "#111317", color: accent, fontSize: 27, fontWeight: 900, padding: "9px 24px", borderRadius: 10 }}><SmartText text={scene.subtext} font={font} /></div>}
          <div style={{ position: "absolute", bottom: -36, right: -26, transform: `translate(${cx}px, ${cy}px) scale(${click})` }}>
            <VectorIcon kind="cursor" size={58} />
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 2. REF 5 (video_6 00:00-00:04): High-Contrast White/Black Instant Flip + Glowing Spotlight Circle!
export const AEKineticFlip: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isDark = scene.mode === "dark";
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 280, mass: 0.45 } });
  const bg = isDark ? "#05070A" : "#FFFFFF";
  const fg = isDark ? "#FFFFFF" : "#0A0D12";
  const halo = isDark ? "#14B8A6" : accent;

  return (
    <AbsoluteFill style={{ backgroundColor: bg, fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "150px 58px 260px", textAlign: "center", overflow: "hidden" }}>
      <div style={{ position: "absolute", width: 650, height: 650, borderRadius: "50%", background: isDark ? `${halo}28` : `${halo}32`, border: `3px solid ${halo}77`, transform: `scale(${interpolate(sp, [0, 1], [0.55, 1.05])})` }} />
      <div style={{ position: "relative", zIndex: 5, transform: `scale(${interpolate(sp, [0, 1], [0.82, 1])})` }}>
        {scene.kicker && <div style={{ fontSize: 26, fontWeight: 800, color: isDark ? "#94A3B8" : "#475569", marginBottom: 16 }}>{scene.kicker}</div>}
        <div style={{ fontSize: isSi ? 66 : 86, fontWeight: 900, color: fg, lineHeight: isSi ? 1.34 : 1.02 }}>
          <SmartText text={scene.headline} font={font} />
        </div>
        {scene.highlight && (
          <div style={{ marginTop: 26, display: "inline-block", background: halo, color: "#05070A", fontSize: isSi ? 40 : 46, fontWeight: 900, padding: "12px 34px", borderRadius: 16, transform: "rotate(-2.5deg)" }}>
            <SmartText text={scene.highlight} font={font} />
          </div>
        )}
        {scene.subtext && <div style={{ marginTop: 22, fontSize: 30, fontWeight: 700, color: fg, opacity: 0.76, lineHeight: 1.4 }}><SmartText text={scene.subtext} font={font} /></div>}
      </div>
    </AbsoluteFill>
  );
};

// 3. REF 2 (video_3 00:00): Dark 3D Tilted Glowing Card + Foreground Depth-Blurred Yellow/Black Caution Tape!
export const AECaution3D: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean }> = ({
  scene,
  font,
  isSi,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 210 } });
  const tapeSlide = (frame * 5) % 120;

  const TapeBar = ({ rot, left, top }: { rot: number; left: number; top: number }) => (
    <div
      style={{
        position: "absolute",
        left,
        top,
        width: 1400,
        height: 76,
        background: `repeating-linear-gradient(-45deg, #FACC15 0px, #FACC15 40px, #111317 40px, #111317 80px)`,
        backgroundPosition: `${tapeSlide}px 0px`,
        transform: `rotate(${rot}deg)`,
        filter: "blur(3.5px)",
        opacity: 0.9,
        boxShadow: "0 20px 45px rgba(0,0,0,0.7)",
        zIndex: 15,
      }}
    />
  );

  return (
    <AbsoluteFill style={{ backgroundColor: "#06080C", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "160px 64px 270px", overflow: "hidden" }}>
      <div style={{ width: "100%", maxWidth: 820, background: "linear-gradient(155deg, #991B1B, #DC2626 48%, #7F1D1D)", borderRadius: 34, padding: "58px 46px", boxShadow: "0 45px 100px rgba(220,38,38,0.45)", transform: `perspective(1200px) rotateY(${interpolate(sp, [0, 1], [-22, -6])}deg) rotateX(6deg) scale(${interpolate(sp, [0, 1], [0.8, 1])})`, textAlign: "center", zIndex: 5 }}>
        {scene.kicker && <div style={{ display: "inline-block", background: "#111317", color: "#FACC15", fontSize: 22, fontWeight: 900, padding: "8px 22px", borderRadius: 999, marginBottom: 22 }}>{scene.kicker}</div>}
        <div style={{ fontSize: isSi ? 58 : 74, fontWeight: 900, color: "#111317", lineHeight: isSi ? 1.32 : 1.04, marginBottom: 18 }}>
          <SmartText text={scene.headline} font={font} />
        </div>
        {scene.subtext && <div style={{ fontSize: 30, fontWeight: 800, color: "#FFF1F2", lineHeight: 1.4 }}><SmartText text={scene.subtext} font={font} /></div>}
      </div>
      <TapeBar rot={-66} left={-520} top={760} />
      <TapeBar rot={62} left={120} top={840} />
    </AbsoluteFill>
  );
};

// 4. REF 2 (video_3 00:02): Glowing Neon Dark-Glass Pill & Arrow Matrix!
export const AENeonPills: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean }> = ({
  scene,
  font,
  isSi,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pills = scene.pills || ["SPEED", "PROOF", "ZERO FEE", "REMOTE"];
  const colors = ["#84CC16", "#EF4444", "#F97316", "#38BDF8"];

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070B", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "160px 54px 270px" }}>
      {scene.headline && <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#FFFFFF", textAlign: "center", marginBottom: 42, lineHeight: isSi ? 1.34 : 1.12 }}><SmartText text={scene.headline} font={font} /></div>}
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 24, maxWidth: 920 }}>
        {pills.slice(0, 4).map((txt, i) => {
          const sp = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 12, stiffness: 250 } });
          const col = colors[i % colors.length];
          const filled = i === 0 || i === 2;
          return (
            <div key={i} style={{ display: "inline-flex", alignItems: "center", gap: 16, padding: "24px 40px", borderRadius: 999, background: filled ? col : "rgba(255,255,255,0.03)", border: `4px solid ${col}`, color: filled ? "#05070B" : col, boxShadow: `0 0 36px ${col}55`, fontSize: isSi ? 38 : 44, fontWeight: 900, transform: `scale(${interpolate(sp, [0, 1], [0.65, 1])})`, opacity: sp }}>
              <span>{i % 2 === 1 ? "→" : "●"}</span>
              <SmartText text={txt} font={font} />
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// 5. REF 2 (video_3 00:14-00:17): Clean Apple/iOS White Card with Glowing Blue Step Nodes!
export const AEBlueTimeline: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean }> = ({
  scene,
  font,
  isSi,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const steps = scene.steps || [
    { title: "Scam-Screened Daily", sub: "Zero pay-to-apply spam" },
    { title: "Direct Employer Links", sub: "Verified career portals" },
    { title: "Free Telegram Alerts", sub: "Instant skill matching" },
  ];
  const cardSp = spring({ frame, fps, config: { damping: 14, stiffness: 190 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "#F2F3F7", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "155px 52px 260px" }}>
      <div style={{ width: "100%", background: "#FFFFFF", borderRadius: 42, padding: "48px 42px", boxShadow: "0 35px 85px rgba(15,23,42,0.10)", transform: `scale(${interpolate(cardSp, [0, 1], [0.88, 1])})` }}>
        {scene.headline && <div style={{ fontSize: isSi ? 42 : 48, fontWeight: 900, color: "#0F172A", marginBottom: 38, lineHeight: isSi ? 1.35 : 1.15 }}><SmartText text={scene.headline} font={font} /></div>}
        <div style={{ position: "relative", display: "flex", flexDirection: "column", gap: 34 }}>
          <div style={{ position: "absolute", left: 32, top: 34, bottom: 34, width: 6, background: "#E2E8F0", borderRadius: 4 }}>
            <div style={{ width: "100%", height: `${interpolate(frame, [4, 34], [0, 100], { extrapolateRight: "clamp" })}%`, background: "#2563EB", borderRadius: 4 }} />
          </div>
          {steps.slice(0, 3).map((st, i) => {
            const lit = frame >= 6 + i * 11;
            const nSp = spring({ frame: Math.max(0, frame - (6 + i * 11)), fps, config: { damping: 12, stiffness: 240 } });
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", gap: 26, position: "relative", zIndex: 2 }}>
                <div style={{ width: 68, height: 68, borderRadius: "50%", background: lit ? "#2563EB" : "#F1F5F9", color: lit ? "#FFFFFF" : "#94A3B8", boxShadow: lit ? "0 0 28px rgba(37,99,235,0.55)" : "none", fontSize: 30, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, transform: `scale(${lit ? interpolate(nSp, [0, 1], [0.75, 1]) : 1})` }}>
                  {i + 1}
                </div>
                <div style={{ opacity: lit ? 1 : 0.35 }}>
                  <div style={{ fontSize: isSi ? 34 : 38, fontWeight: 900, color: "#0F172A", lineHeight: isSi ? 1.34 : 1.18 }}><SmartText text={st.title} font={font} /></div>
                  {st.sub && <div style={{ fontSize: 25, fontWeight: 600, color: "#64748B", marginTop: 4 }}><SmartText text={st.sub} font={font} /></div>}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 6. REF 3 (video_4 00:03 & 00:26): Warm Paper Editorial + Torn Yellow Highlight Strip + Sweeping Red Laser Scanner!
export const AERippedEditorial: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean }> = ({
  scene,
  font,
  isSi,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 190 } });
  const scanY = interpolate(frame, [4, Math.max(20, durationInFrames * 0.78)], [10, 88], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#EBE5DA", backgroundImage: "linear-gradient(to right, rgba(26,22,20,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(26,22,20,0.06) 1px, transparent 1px)", backgroundSize: "48px 48px", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "150px 54px 260px" }}>
      <div style={{ width: "100%", background: "#FFFDF8", border: "3px solid #1C1917", borderRadius: 20, padding: "48px 42px", boxShadow: "0 30px 70px rgba(28,25,23,0.18)", position: "relative", overflow: "hidden", transform: `rotate(-1.2deg) scale(${interpolate(sp, [0, 1], [0.88, 1])})` }}>
        {/* Torn Yellow Paper Kicker Strip (video_4 00:03!) */}
        <div style={{ display: "inline-block", background: "#FDE047", color: "#1C1917", padding: "10px 26px", fontWeight: 900, fontSize: 24, marginBottom: 24, clipPath: "polygon(2% 0%, 98% 4%, 100% 96%, 0% 92%)" }}>
          {scene.kicker || "DOCUMENTED EVIDENCE"}
        </div>
        <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#1C1917", lineHeight: isSi ? 1.36 : 1.15, marginBottom: 20 }}>
          <SmartText text={scene.headline} font={font} highlight={scene.highlight} hlBg="#FDE047" hlFg="#1C1917" />
        </div>
        {scene.subtext && <div style={{ fontSize: 28, fontWeight: 700, color: "#44403C", lineHeight: 1.44 }}><SmartText text={scene.subtext} font={font} /></div>}
        {scene.source_credit && <div style={{ marginTop: 22, fontSize: 20, fontWeight: 800, color: "#B91C1C" }}>Source: {scene.source_credit}</div>}

        {/* Sweeping Red X-Ray Laser Scanner Beam (video_4 00:26!) */}
        <div style={{ position: "absolute", left: 0, right: 0, top: `${scanY}%`, height: 6, background: "#EF4444", boxShadow: "0 0 28px 10px rgba(239,68,68,0.45)" }} />
      </div>
    </AbsoluteFill>
  );
};

// 7. REF 4 (video_5 00:07 & 00:25): Cutting-Mat Grid + Angled Card + Live Hand-Drawn Red Marker Oval!
export const AERedCircleWall: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean }> = ({
  scene,
  font,
  isSi,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  const drawPct = interpolate(frame, [6, 26], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#F0EFEA", backgroundImage: "linear-gradient(to right, rgba(14,116,144,0.12) 1.5px, transparent 1.5px), linear-gradient(to bottom, rgba(14,116,144,0.12) 1.5px, transparent 1.5px)", backgroundSize: "48px 48px", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "155px 54px 260px" }}>
      <div style={{ width: "100%", textAlign: "center", position: "relative", transform: `scale(${interpolate(sp, [0, 1], [0.86, 1])})` }}>
        {scene.kicker && <div style={{ fontSize: 24, fontWeight: 900, color: "#0E7490", letterSpacing: 2, marginBottom: 14 }}>{scene.kicker}</div>}
        <div style={{ fontSize: isSi ? 52 : 64, fontWeight: 900, color: "#111317", lineHeight: isSi ? 1.35 : 1.1, marginBottom: 34 }}>
          <SmartText text={scene.headline} font={font} />
        </div>

        {/* Highlight Pill Circled Live by Hand-Drawn Red Marker Stroke! */}
        <div style={{ position: "relative", display: "inline-block", padding: "32px 62px" }}>
          <div style={{ fontSize: isSi ? 50 : 62, fontWeight: 900, color: "#111317", position: "relative", zIndex: 2 }}>
            <SmartText text={scene.highlight || scene.subtext} font={font} />
          </div>
          <svg viewBox="0 0 600 180" style={{ position: "absolute", inset: -16, width: "calc(100% + 32px)", height: "calc(100% + 32px)", zIndex: 3, pointerEvents: "none" }}>
            <ellipse cx="300" cy="90" rx="275" ry="70" fill="none" stroke="#DC2626" strokeWidth="11" strokeLinecap="round" strokeDasharray="1300" strokeDashoffset={1300 * (1 - drawPct)} transform="rotate(-2.5 300 90)" />
          </svg>
        </div>

        {scene.subtext && scene.highlight && (
          <div style={{ marginTop: 28, fontSize: 29, fontWeight: 700, color: "#334155", lineHeight: 1.4 }}><SmartText text={scene.subtext} font={font} /></div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// 8. REF 6 (video_7 00:02-00:04): Moody Tile Studio + Wire + Wooden Clothespins + 3 Swinging Polaroids!
export const AEPolaroidWire: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const cards = scene.polaroids || [
    { num: "01", title: "Screened Daily", sub: "Zero deposit traps" },
    { num: "02", title: "Free Channels", sub: "SL • IN • Remote" },
    { num: "03", title: "Free Scam Check", sub: "Inside @GigniloBot" },
  ];
  const panX = interpolate(frame, [0, Math.max(1, durationInFrames)], [160, -160]);

  return (
    <AbsoluteFill style={{ backgroundColor: "#141312", backgroundImage: "linear-gradient(to right, rgba(255,255,255,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(255,255,255,0.06) 1px, transparent 1px)", backgroundSize: "74px 74px", fontFamily: font.family, justifyContent: "center", overflow: "hidden" }}>
      {scene.headline && (
        <div style={{ position: "absolute", top: 185, left: 56, right: 56, textAlign: "center", fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#F5F2EB", lineHeight: isSi ? 1.35 : 1.12 }}>
          <SmartText text={scene.headline} font={font} />
        </div>
      )}
      <div style={{ position: "absolute", top: 610, left: -100, right: -100, height: 4, background: "rgba(255,255,255,0.34)", transform: "rotate(-1.5deg)" }} />
      <div style={{ display: "flex", gap: 48, paddingLeft: 100, transform: `translateX(${panX}px)`, marginTop: 90 }}>
        {cards.slice(0, 3).map((c, i) => {
          const swing = Math.sin(frame * 0.09 + i * 1.3) * 3.5 + (i % 2 === 0 ? -3 : 3);
          return (
            <div key={i} style={{ position: "relative", minWidth: 430, transformOrigin: "top center", transform: `rotate(${swing}deg)` }}>
              <div style={{ width: 26, height: 74, borderRadius: 6, background: "linear-gradient(90deg, #C89B63, #A37641)", margin: "0 auto -20px", position: "relative", zIndex: 5, boxShadow: "0 8px 18px rgba(0,0,0,0.45)" }} />
              <div style={{ background: "#FAF8F4", padding: "36px 30px 52px", borderRadius: 10, boxShadow: "0 30px 70px rgba(0,0,0,0.6)", textAlign: "center" }}>
                <div style={{ display: "inline-block", background: accent, color: "#111317", fontWeight: 900, fontSize: 34, padding: "6px 22px", borderRadius: 10, marginBottom: 20 }}>{c.num}</div>
                <div style={{ fontSize: isSi ? 36 : 40, fontWeight: 900, color: "#171514", lineHeight: isSi ? 1.38 : 1.18, marginBottom: 12 }}><SmartText text={c.title} font={font} /></div>
                {c.sub && <div style={{ fontSize: 24, fontWeight: 700, color: "#57534E", lineHeight: 1.4 }}><SmartText text={c.sub} font={font} /></div>}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// 9. REF 6 (video_7 00:08): Pure Matte Black + Rotating Concentric Architectural Rings + Bold Display Slam!
export const AEBlackRings: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 250 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "#050506", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "150px 58px 260px", textAlign: "center", overflow: "hidden" }}>
      <svg viewBox="0 0 1000 1000" style={{ position: "absolute", width: 1120, height: 1120, opacity: 0.28, transform: `rotate(${frame * 0.45}deg)` }}>
        {[180, 240, 300, 360, 420, 480].map((r, i) => (
          <circle key={i} cx="500" cy="500" r={r} fill="none" stroke="#FFFFFF" strokeWidth="2.5" strokeDasharray={i % 2 === 0 ? "180 60" : "none"} />
        ))}
      </svg>
      <div style={{ position: "relative", zIndex: 5, transform: `scale(${interpolate(sp, [0, 1], [1.28, 1])})` }}>
        {scene.kicker && <div style={{ fontSize: 24, fontWeight: 900, color: accent, letterSpacing: 3, marginBottom: 16 }}>{scene.kicker}</div>}
        <div style={{ fontSize: isSi ? 72 : 96, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.32 : 1.0 }}>
          <SmartText text={scene.headline} font={font} />
        </div>
        {scene.highlight && <div style={{ marginTop: 24, fontSize: 34, fontWeight: 800, color: accent }}><SmartText text={scene.highlight} font={font} /></div>}
      </div>
    </AbsoluteFill>
  );
};

// 10. REF 7 (video_8 00:02-00:16): Giant Ghost Watermark Type + Bold Deep-Purple Starburst Corners!
export const AEPurpleMosaic: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isBrand = scene.mode === "brand";
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });
  const bg = isBrand ? "#6D1B9E" : "#FFFFFF";
  const fg = isBrand ? "#FFFFFF" : "#141118";

  return (
    <AbsoluteFill style={{ backgroundColor: bg, backgroundImage: `linear-gradient(to right, ${isBrand ? "rgba(255,255,255,0.12)" : "rgba(109,27,158,0.10)"} 1.5px, transparent 1.5px), linear-gradient(to bottom, ${isBrand ? "rgba(255,255,255,0.12)" : "rgba(109,27,158,0.10)"} 1.5px, transparent 1.5px)`, backgroundSize: "58px 58px", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "150px 58px 260px", overflow: "hidden" }}>
      {/* Sharp Geometric Corner Starburst Spikes (video_8 00:08 & 00:16!) */}
      <svg viewBox="0 0 300 300" style={{ position: "absolute", top: -20, right: -20, width: 320, height: 320 }}>
        <polygon points="300,0 130,30 230,90 150,150 260,170 220,280 300,220" fill={isBrand ? "#FFFFFF" : "#7E22CE"} />
      </svg>
      <svg viewBox="0 0 300 300" style={{ position: "absolute", bottom: 120, left: -20, width: 290, height: 290, transform: "rotate(180deg)" }}>
        <polygon points="300,0 140,35 230,95 160,155 260,175 230,275 300,220" fill={isBrand ? accent : "#7E22CE"} />
      </svg>

      {/* Giant Semi-Transparent Ghost Watermark Typography behind foreground (video_8 00:02!) */}
      <div style={{ position: "absolute", fontSize: isSi ? 140 : 180, fontWeight: 900, color: fg, opacity: 0.09, whiteSpace: "nowrap", transform: `translateX(${interpolate(frame, [0, 90], [60, -80])}px)` }}>
        <SmartText text={scene.highlight || scene.headline} font={font} />
      </div>

      <div style={{ position: "relative", zIndex: 5, textAlign: "center", transform: `scale(${interpolate(sp, [0, 1], [0.84, 1])})` }}>
        {scene.kicker && <div style={{ fontSize: 25, fontWeight: 900, color: isBrand ? accent : "#7E22CE", letterSpacing: 2, marginBottom: 14 }}>{scene.kicker}</div>}
        <div style={{ fontSize: isSi ? 60 : 76, fontWeight: 900, color: fg, lineHeight: isSi ? 1.34 : 1.06 }}>
          <SmartText text={scene.headline} font={font} highlight={scene.highlight} hlBg={isBrand ? accent : "#7E22CE"} hlFg={isBrand ? "#111317" : "#FFFFFF"} />
        </div>
        {scene.subtext && <div style={{ marginTop: 22, fontSize: 30, fontWeight: 700, color: fg, opacity: 0.82, lineHeight: 1.4 }}><SmartText text={scene.subtext} font={font} /></div>}
      </div>
    </AbsoluteFill>
  );
};

// 11. REF 7 (video_8 00:06): Warm Cream Backdrop + Illustrated Vintage Red TV Set with Animated Glowing Screen!
export const AERetroTV: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 200 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "#FBF7EF", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "145px 56px 260px" }}>
      {scene.kicker && <div style={{ fontSize: 26, fontWeight: 900, color: "#7E22CE", marginBottom: 12 }}>{scene.kicker}</div>}
      {scene.headline && <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#1C1917", textAlign: "center", marginBottom: 38, lineHeight: isSi ? 1.34 : 1.12 }}><SmartText text={scene.headline} font={font} /></div>}

      {/* Illustrated Vintage Red CRT TV */}
      <div style={{ width: 780, transform: `scale(${interpolate(sp, [0, 1], [0.78, 1])})` }}>
        <div style={{ background: "#C8232C", border: "7px solid #1C1917", borderRadius: 42, padding: "30px 30px 34px", boxShadow: "0 30px 70px rgba(28,25,23,0.22)", display: "flex", gap: 24, alignItems: "center" }}>
          {/* Glowing Dark CRT Screen */}
          <div style={{ flex: 1, height: 420, background: "#090D16", border: "6px solid #1C1917", borderRadius: 30, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", padding: 26, textAlign: "center", position: "relative", overflow: "hidden" }}>
            <div style={{ fontSize: 112, fontWeight: 900, color: accent, lineHeight: 1.0, textShadow: `0 0 32px ${accent}66` }}>{scene.stat_value || "98%"}</div>
            {scene.stat_label && <div style={{ marginTop: 14, fontSize: isSi ? 30 : 32, fontWeight: 800, color: "#FFFFFF", lineHeight: 1.35 }}><SmartText text={scene.stat_label} font={font} /></div>}
          </div>
          {/* Retro Dials */}
          <div style={{ width: 96, display: "flex", flexDirection: "column", gap: 22, alignItems: "center" }}>
            <div style={{ width: 64, height: 64, borderRadius: "50%", background: "#FBF7EF", border: "5px solid #1C1917" }} />
            <div style={{ width: 64, height: 64, borderRadius: "50%", background: "#FBF7EF", border: "5px solid #1C1917" }} />
            <div style={{ width: 68, height: 110, borderRadius: 12, background: "#7F1D1D", border: "4px solid #1C1917" }} />
          </div>
        </div>
        {/* Wooden TV Legs */}
        <div style={{ display: "flex", justifyContent: "space-between", padding: "0 90px" }}>
          <div style={{ width: 24, height: 90, background: "#92400E", border: "5px solid #1C1917", transform: "rotate(10deg)" }} />
          <div style={{ width: 24, height: 90, background: "#92400E", border: "5px solid #1C1917", transform: "rotate(-10deg)" }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 12. CUSTOM VECTOR DOCUMENTARY SCENE: Animated Ocean Cross-Section + 4,000m Subsea Fiber Cables + Shockwave!
export const AEOceanCrossSection: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isAlert = scene.mode === "alert";
  const waveX = (frame * 4) % 360;
  const ring1 = (frame * 5) % 160;
  const ring2 = ((frame * 5) + 80) % 160;
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });

  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #071929 0%, #052B47 30%, #031526 75%, #020A12 100%)", fontFamily: font.family, overflow: "hidden" }}>
      <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}>
        {/* Animated Ocean Surface Waves */}
        <path d={`M ${-360 + waveX} 520 Q ${-180 + waveX} 470 ${waveX} 520 T ${360 + waveX} 520 T ${720 + waveX} 520 T ${1080 + waveX} 520 T ${1440 + waveX} 520 L 1440 1920 L -360 1920 Z`} fill="#073B5C" opacity="0.55" />
        {/* Stylized Repair Ship Silhouette on Surface */}
        <g transform={`translate(${420 + Math.sin(frame * 0.06) * 28}, ${482 + Math.cos(frame * 0.09) * 8}) rotate(${Math.sin(frame * 0.08) * 3})`}>
          <polygon points="0,38 220,38 248,6 18,6" fill="#E2E8F0" />
          <rect x="64" y="-34" width="76" height="40" rx="4" fill="#94A3B8" />
          <rect x="112" y="-58" width="18" height="26" fill="#EF4444" />
        </g>

        {/* Left Depth Gauge Markers (0m -> 4,000m) */}
        {[650, 920, 1190, 1460].map((y, idx) => (
          <g key={y} opacity="0.55">
            <line x1="48" y1={y} x2="96" y2={y} stroke="#38BDF8" strokeWidth="4" />
            <text x="112" y={y + 8} fill="#7DD3FC" fontSize="24" fontWeight="800" fontFamily="Inter, monospace">{(idx + 1) * 1000}m</text>
          </g>
        ))}

        {/* Seabed Terrain + Glowing Subsea Fiber Cables */}
        <path d="M 0 1440 Q 280 1370 540 1450 T 1080 1400 L 1080 1920 L 0 1920 Z" fill="#0B1926" stroke="#1E3A5F" strokeWidth="6" />
        <path d="M -20 1480 Q 280 1410 540 1490 T 1100 1440" fill="none" stroke={isAlert ? "#EF4444" : accent} strokeWidth="14" strokeLinecap="round" />
        <path d="M -20 1480 Q 280 1410 540 1490 T 1100 1440" fill="none" stroke="#FFFFFF" strokeWidth="6" strokeDasharray="24 64" strokeDashoffset={-frame * 10} strokeLinecap="round" />

        {/* Earthquake Shockwave Rings if Alert Mode */}
        {isAlert && (
          <g transform="translate(540, 1480)">
            <circle r={ring1} fill="none" stroke="#EF4444" strokeWidth="7" opacity={1 - ring1 / 160} />
            <circle r={ring2} fill="none" stroke="#FACC15" strokeWidth="5" opacity={1 - ring2 / 160} />
            <circle r="22" fill="#EF4444" />
          </g>
        )}
      </svg>

      {/* Crisp Floating Editorial Content in Upper-Middle Zone */}
      <AbsoluteFill style={{ padding: "170px 58px 460px", justifyContent: "space-between", textAlign: "center" }}>
        <div style={{ transform: `scale(${interpolate(sp, [0, 1], [0.86, 1])})` }}>
          {scene.kicker && <div style={{ display: "inline-block", background: isAlert ? "#EF4444" : accent, color: isAlert ? "#FFFFFF" : "#071929", fontSize: 23, fontWeight: 900, padding: "8px 22px", borderRadius: 999, marginBottom: 16 }}>{scene.kicker}</div>}
          <div style={{ fontSize: isSi ? 54 : 64, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.34 : 1.1, textShadow: "0 10px 30px rgba(0,0,0,0.8)" }}>
            <SmartText text={scene.headline} font={font} />
          </div>
        </div>
        {scene.stat_value && (
          <div style={{ fontSize: 132, fontWeight: 900, color: isAlert ? "#FACC15" : accent, textShadow: "0 10px 40px rgba(0,0,0,0.85)", lineHeight: 1.0 }}>
            {scene.stat_value}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 13. REF 1 & REF 2 (video_2 00:08 & video_3 00:08): 3D Angled iPhone + Popping Telegram Alert + Blue Chat Bubble!
export const AEPhone3D: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isDark = scene.mode === "dark";
  const pSp = spring({ frame, fps, config: { damping: 14, stiffness: 185 } });
  const nSp = spring({ frame: Math.max(0, frame - 7), fps, config: { damping: 11, stiffness: 260 } });

  return (
    <AbsoluteFill style={{ background: isDark ? "linear-gradient(155deg, #090D16, #162238)" : "linear-gradient(155deg, #F3EEE6, #E4DACB)", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "120px 52px 240px" }}>
      <div style={{ width: 700, height: 1100, borderRadius: 62, background: "#0B0F17", border: "12px solid #27272A", boxShadow: "0 46px 100px rgba(0,0,0,0.45)", position: "relative", overflow: "hidden", transform: `perspective(1300px) rotateY(${interpolate(pSp, [0, 1], [22, -7])}deg) rotateX(5deg) translateY(${interpolate(pSp, [0, 1], [70, 0])}px)` }}>
        <div style={{ width: 158, height: 34, borderRadius: 999, background: "#000000", margin: "20px auto 0" }} />
        <div style={{ textAlign: "center", marginTop: 64 }}>
          <div style={{ fontSize: 22, fontWeight: 800, color: accent, letterSpacing: 2 }}>GIGNILO LIVE FEED</div>
          <div style={{ fontSize: 120, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.0 }}>08:00</div>
        </div>
        <div style={{ margin: "56px 28px 0", background: "#FFFFFF", color: "#111317", borderRadius: 28, padding: 28, boxShadow: "0 20px 50px rgba(0,0,0,0.4)", transform: `scale(${interpolate(nSp, [0, 1], [0.68, 1])})`, opacity: nSp }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <div style={{ width: 40, height: 40, borderRadius: 11, background: "#111317", color: accent, fontWeight: 900, fontSize: 22, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
              <span style={{ fontSize: 22, fontWeight: 900 }}>{scene.notif_app || "GIGNILO Telegram"}</span>
            </div>
            <span style={{ background: accent, color: "#111317", fontSize: 16, fontWeight: 900, padding: "5px 12px", borderRadius: 999 }}>{scene.notif_badge || "SCREENED"}</span>
          </div>
          <div style={{ fontSize: isSi ? 34 : 36, fontWeight: 900, lineHeight: isSi ? 1.36 : 1.18, marginBottom: 8 }}><SmartText text={scene.notif_title || scene.headline} font={font} /></div>
          <div style={{ fontSize: 24, fontWeight: 600, color: "#334155", lineHeight: 1.4 }}><SmartText text={scene.notif_body || scene.subtext} font={font} /></div>
        </div>
        {scene.bubble_text && (
          <div style={{ margin: "24px 28px 0 auto", maxWidth: "82%", background: "#2563EB", color: "#FFFFFF", borderRadius: "24px 24px 6px 24px", padding: "18px 26px", fontSize: 26, fontWeight: 800, boxShadow: "0 14px 36px rgba(37,99,235,0.4)", transform: `translateY(${interpolate(nSp, [0, 1], [30, 0])}px)`, opacity: nSp }}>
            <SmartText text={scene.bubble_text} font={font} />
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// 14. FORENSIC SAFARI DOMAIN SCANNER
export const AEDomainScan: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s1 = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });
  const s2 = spring({ frame: Math.max(0, frame - 8), fps, config: { damping: 14, stiffness: 220 } });
  const strike = interpolate(frame, [6, 18], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#F8FAFC", fontFamily: font.family, padding: "160px 54px 260px", justifyContent: "center" }}>
      <div style={{ fontSize: 23, fontWeight: 900, color: "#E11D48", letterSpacing: 2, marginBottom: 10 }}>{scene.kicker || "SCAM CHECK"}</div>
      <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#111317", lineHeight: isSi ? 1.35 : 1.12, marginBottom: 38 }}><SmartText text={scene.headline} font={font} /></div>
      <div style={{ display: "flex", flexDirection: "column", gap: 26 }}>
        <div style={{ background: "#FFFFFF", borderRadius: 28, padding: 34, boxShadow: "0 20px 50px rgba(225,29,72,0.12)", borderLeft: "10px solid #E11D48", transform: `translateX(${interpolate(s1, [0, 1], [-60, 0])}px)`, opacity: s1 }}>
          <div style={{ position: "relative", display: "inline-block", fontSize: 30, fontWeight: 900, color: "#E11D48", marginBottom: 10 }}>
            {scene.bad_url || "wa-task-bonus.xyz/fee"}
            <div style={{ position: "absolute", left: 0, top: "50%", height: 5, width: `${strike}%`, background: "#E11D48" }} />
          </div>
          <div style={{ fontSize: 26, fontWeight: 700, color: "#334155", lineHeight: 1.4 }}><SmartText text={scene.bad_note} font={font} /></div>
        </div>
        <div style={{ background: "#111317", borderRadius: 28, padding: 34, boxShadow: "0 24px 60px rgba(0,0,0,0.22)", borderLeft: `10px solid ${accent}`, transform: `translateX(${interpolate(s2, [0, 1], [60, 0])}px)`, opacity: s2 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 10 }}>
            <VectorIcon kind="shield" size={30} color={accent} />
            <span style={{ fontSize: 30, fontWeight: 900, color: accent }}>{scene.good_url || "company.com/careers"}</span>
          </div>
          <div style={{ fontSize: 26, fontWeight: 700, color: "#E2E8F0", lineHeight: 1.4 }}><SmartText text={scene.good_note} font={font} /></div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 15. GIGNILO CHANNELS HUB (Explains WHAT GIGNILO IS + Shows Free Channels + @GigniloBot!)
export const AEChannelsHub: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "#0B101B", fontFamily: font.family, padding: "150px 52px 260px", justifyContent: "center" }}>
      <div style={{ opacity: pop, marginBottom: 28 }}>
        <div style={{ display: "inline-flex", alignItems: "center", gap: 12, marginBottom: 14 }}>
          <div style={{ width: 46, height: 46, borderRadius: 12, background: accent, color: "#0B101B", fontWeight: 900, fontSize: 28, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
          <span style={{ fontSize: 23, fontWeight: 900, color: accent, letterSpacing: 2 }}>{scene.kicker || "GIGNILO TELEGRAM NETWORK"}</span>
        </div>
        <div style={{ fontSize: isSi ? 44 : 50, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.35 : 1.14 }}><SmartText text={scene.headline} font={font} /></div>
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
        {(scene.channels || []).map((ch, i) => {
          const sp = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 13, stiffness: 230 } });
          const isBot = ch.icon === "bot";
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 16, background: isBot ? accent : "#151F32", color: isBot ? "#0B101B" : "#FFFFFF", border: isBot ? "none" : "1.5px solid rgba(255,255,255,0.16)", borderRadius: 24, padding: "22px 24px", boxShadow: "0 20px 50px rgba(0,0,0,0.45)", transform: `translateY(${interpolate(sp, [0, 1], [40, 0])}px)`, opacity: sp }}>
              <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                <div style={{ width: 52, height: 52, borderRadius: 14, background: isBot ? "#0B101B" : "rgba(255,255,255,0.08)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                  <VectorIcon kind={ch.icon} size={28} color={isBot ? accent : "#38BDF8"} />
                </div>
                <div>
                  <div style={{ fontSize: 28, fontWeight: 900, lineHeight: 1.24 }}><SmartText text={ch.name} font={font} /></div>
                  <div style={{ fontSize: 21, fontWeight: 600, opacity: 0.84, marginTop: 4, lineHeight: 1.35 }}><SmartText text={ch.desc} font={font} /></div>
                </div>
              </div>
              <span style={{ background: isBot ? "#0B101B" : "rgba(255,255,255,0.12)", color: isBot ? accent : "#E2E8F0", fontSize: 16, fontWeight: 900, padding: "7px 14px", borderRadius: 999, flexShrink: 0 }}>{ch.tag}</span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// 16. REF 3 (video_4 00:40): Dark Tactile Studio + 4 Floating Tilted Glowing G Tiles + Animated Glass Search Pill!
export const AESearchCTA: React.FC<{ scene: FactoryScene; font: ResolvedFont; isSi: boolean; accent: string }> = ({
  scene,
  font,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 13, stiffness: 200 } });
  const q = scene.search_query || "@GigniloBot • Bio Link";
  const typed = Math.min(q.length, Math.floor(interpolate(frame, [3, Math.round(fps * 1.0)], [0, q.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })));
  const fl = Math.sin(frame * 0.09) * 14;

  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0E14", fontFamily: font.family, justifyContent: "center", alignItems: "center", padding: "150px 54px 250px", overflow: "hidden" }}>
      {[{ top: 210 + fl, left: 60, rot: -15 }, { top: 220 - fl, right: 60, rot: 14 }, { bottom: 290 - fl, left: 75, rot: 12 }, { bottom: 270 + fl, right: 75, rot: -14 }].map((pos, i) => (
        <div key={i} style={{ position: "absolute", width: 144, height: 144, borderRadius: 32, background: "linear-gradient(145deg, #1E293B, #0F172A)", border: `2.5px solid ${accent}99`, boxShadow: `0 20px 50px ${accent}22`, display: "flex", alignItems: "center", justifyContent: "center", transform: `rotate(${pos.rot}deg)`, top: pos.top, bottom: pos.bottom, left: pos.left, right: pos.right }}>
          <span style={{ fontSize: 66, fontWeight: 900, color: accent }}>G</span>
        </div>
      ))}
      <div style={{ position: "relative", zIndex: 10, width: "100%", textAlign: "center", transform: `scale(${interpolate(pop, [0, 1], [0.85, 1])})` }}>
        {scene.kicker && <div style={{ display: "inline-block", background: "#E11D48", color: "#FFFFFF", fontSize: 22, fontWeight: 900, padding: "8px 22px", borderRadius: 999, marginBottom: 22 }}>{scene.kicker}</div>}
        <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.35 : 1.14, marginBottom: 32 }}><SmartText text={scene.headline} font={font} /></div>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", background: "rgba(255,255,255,0.97)", borderRadius: 999, padding: "18px 24px 18px 36px", boxShadow: `0 24px 70px rgba(0,0,0,0.7), 0 0 42px ${accent}44`, maxWidth: 840, margin: "0 auto 24px" }}>
          <span style={{ fontSize: 33, fontWeight: 900, color: "#111317" }}>{q.slice(0, typed)}</span>
          <div style={{ width: 60, height: 60, borderRadius: "50%", background: accent, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
            <VectorIcon kind="search" size={28} color="#111317" />
          </div>
        </div>
        {scene.cta_sub && <div style={{ fontSize: 26, fontWeight: 800, color: accent, lineHeight: 1.4 }}><SmartText text={scene.cta_sub} font={font} /></div>}
      </div>
    </AbsoluteFill>
  );
};
