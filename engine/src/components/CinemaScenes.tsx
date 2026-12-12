import React from "react";
import { AbsoluteFill, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import type { FactoryScene } from "../types";
import { VectorIcon } from "./VectorIcons";

const LIME = "#D4FF00";
const RED = "#FF334B";
const CYAN = "#38BDF8";

/**
 * Full-bleed continuously moving live video with cinema color grade + handheld drift (NEVER static/empty!)
 */
const CinemaVideoBG: React.FC<{
  file?: string;
  darkness?: number;
  blurPx?: number;
  danger?: boolean;
  seed?: number;
}> = ({ file, darkness = 0.50, blurPx = 0, danger = false, seed = 1 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 1], { extrapolateRight: "clamp" });
  const sc = seed % 2 === 0 ? interpolate(p, [0, 1], [1.04, 1.15]) : interpolate(p, [0, 1], [1.14, 1.04]);
  const dx = Math.sin(frame * 0.05 + seed) * 10;
  const dy = Math.cos(frame * 0.04 + seed) * 8;

  return (
    <AbsoluteFill style={{ backgroundColor: danger ? "#19060B" : "#070B14", overflow: "hidden" }}>
      {file ? (
        <AbsoluteFill style={{ transform: `scale(${sc}) translate(${dx}px, ${dy}px)` }}>
          <OffthreadVideo
            src={staticFile(`cache/${file}`)}
            muted
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              filter: `${blurPx > 0 ? `blur(${blurPx}px) ` : ""}${danger ? "contrast(1.22) saturate(0.75) hue-rotate(-12deg)" : "contrast(1.14) saturate(1.1)"}`,
            }}
          />
        </AbsoluteFill>
      ) : (
        <AbsoluteFill>
          <div style={{ position: "absolute", width: 820, height: 820, borderRadius: "50%", background: danger ? "radial-gradient(circle, rgba(255,51,75,0.42), transparent 68%)" : "radial-gradient(circle, rgba(56,189,248,0.34), transparent 68%)", top: -120 + dy * 8, left: -120 + dx * 8, filter: "blur(36px)" }} />
          <div style={{ position: "absolute", width: 780, height: 780, borderRadius: "50%", background: "radial-gradient(circle, rgba(212,255,0,0.26), transparent 68%)", bottom: -140 - dy * 8, right: -120 - dx * 8, filter: "blur(38px)" }} />
          {/* Moving dark architectural grid so even non-video fallbacks feel kinetic */}
          <AbsoluteFill
            style={{
              backgroundImage: "linear-gradient(to right, rgba(255,255,255,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(255,255,255,0.06) 1px, transparent 1px)",
              backgroundSize: "54px 54px",
              backgroundPosition: `${(frame * 1.6) % 54}px ${(frame * 0.8) % 54}px`,
            }}
          />
        </AbsoluteFill>
      )}
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, rgba(7,11,20,${Math.min(0.86, darkness + 0.14)}) 0%, rgba(7,11,20,${darkness * 0.65}) 42%, rgba(7,11,20,${Math.min(0.94, darkness + 0.30)}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};

function renderHighlight(text: string, hl: string | undefined, bgCol: string, txtCol: string) {
  if (!hl || !text.includes(hl)) return text;
  const parts = text.split(hl);
  return (
    <>
      {parts[0]}
      <span style={{ background: bgCol, color: txtCol, padding: "2px 14px", borderRadius: 12, display: "inline-block" }}>{hl}</span>
      {parts.slice(1).join(hl)}
    </>
  );
}

// 1. CINEMA HOOK: Full-bleed live HD video + massive kinetic slam + micro camera shake
export const CinemaHookScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 11, stiffness: 250, mass: 0.55 } });
  const shakeX = frame < 9 ? Math.sin(frame * 3.8) * (9 - frame) * 1.1 : 0;

  return (
    <AbsoluteFill style={{ fontFamily: fontFam, transform: `translateX(${shakeX}px)` }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.46} danger={scene.mode === "alert"} seed={idx + 1} />
      <AbsoluteFill style={{ padding: "170px 58px 280px", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
        {scene.kicker && (
          <div style={{ display: "inline-block", background: scene.mode === "alert" ? RED : LIME, color: scene.mode === "alert" ? "#FFFFFF" : "#0B0F17", fontSize: 25, fontWeight: 900, padding: "10px 26px", borderRadius: 12, marginBottom: 28, letterSpacing: isSi ? 0 : 2, transform: `scale(${interpolate(sp, [0, 1], [0.65, 1])}) rotate(-2deg)` }}>
            {scene.kicker}
          </div>
        )}
        <div style={{ fontSize: isSi ? 66 : 84, fontWeight: 900, lineHeight: isSi ? 1.32 : 1.06, color: "#FFFFFF", textShadow: "0 14px 44px rgba(0,0,0,0.95)", transform: `scale(${interpolate(sp, [0, 1], [0.84, 1])})` }}>
          {renderHighlight(scene.headline || "", scene.highlight, LIME, "#0B0F17")}
        </div>
        {scene.subtext && (
          <div style={{ marginTop: 26, background: "rgba(11,15,23,0.78)", border: `2px solid ${LIME}88`, color: "#F8FAFC", padding: "14px 28px", borderRadius: 16, fontSize: 30, fontWeight: 800, backdropFilter: "blur(10px)" }}>
            {scene.subtext}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 2. BROLL-FULL: Full-bleed live moving video + sleek floating editorial headline (ZERO empty space!)
export const BrollFullScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });
  const accent = scene.mode === "alert" ? RED : LIME;

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.40} danger={scene.mode === "alert"} seed={idx + 3} />
      <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "flex-end" }}>
        <div style={{ transform: `translateY(${interpolate(sp, [0, 1], [54, 0])}px)`, opacity: sp }}>
          {scene.kicker && (
            <div style={{ display: "inline-block", background: accent, color: scene.mode === "alert" ? "#FFFFFF" : "#0B0F17", fontSize: 22, fontWeight: 900, padding: "7px 20px", borderRadius: 10, marginBottom: 16 }}>
              {scene.kicker}
            </div>
          )}
          <div style={{ fontSize: isSi ? 56 : 66, fontWeight: 900, lineHeight: isSi ? 1.32 : 1.1, color: "#FFFFFF", textShadow: "0 10px 36px rgba(0,0,0,0.95)" }}>
            {renderHighlight(scene.headline || "", scene.highlight, accent, scene.mode === "alert" ? "#FFFFFF" : "#0B0F17")}
          </div>
          {scene.subtext && (
            <div style={{ marginTop: 14, fontSize: 29, fontWeight: 700, color: "#E2E8F0", textShadow: "0 4px 18px rgba(0,0,0,0.95)", lineHeight: 1.38 }}>
              {scene.subtext}
            </div>
          )}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 3. SPLIT-BROLL: DUAL Moving HD Videos (Top vs Bottom) + Neon Divider (100% Full-Frame Energy!)
export const SplitBrollScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 230 } });

  return (
    <AbsoluteFill style={{ fontFamily: fontFam, backgroundColor: "#070B14" }}>
      {/* TOP VIDEO */}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: "50%", overflow: "hidden", borderBottom: `6px solid ${LIME}` }}>
        <CinemaVideoBG file={scene.media_file} darkness={0.38} danger={scene.mode === "alert"} seed={idx + 2} />
        <div style={{ position: "absolute", top: 150, left: 48, right: 48, textAlign: "center" }}>
          <span style={{ display: "inline-block", background: RED, color: "#FFFFFF", fontSize: 26, fontWeight: 900, padding: "10px 26px", borderRadius: 12, boxShadow: "0 12px 30px rgba(0,0,0,0.5)" }}>
            {scene.top_label || "MYTH"}
          </span>
        </div>
      </div>

      {/* BOTTOM VIDEO */}
      <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: "50%", overflow: "hidden" }}>
        <CinemaVideoBG file={scene.media_file_2 || scene.media_file} darkness={0.42} seed={idx + 7} />
        <div style={{ position: "absolute", bottom: 290, left: 48, right: 48, textAlign: "center" }}>
          <span style={{ display: "inline-block", background: LIME, color: "#0B0F17", fontSize: 26, fontWeight: 900, padding: "10px 26px", borderRadius: 12, boxShadow: "0 12px 30px rgba(0,0,0,0.5)" }}>
            {scene.bottom_label || "REALITY"}
          </span>
        </div>
      </div>

      {/* CENTER FLOATING HEADLINE BADGE */}
      {scene.headline && (
        <div style={{ position: "absolute", inset: 0, display: "flex", justifyContent: "center", alignItems: "center", padding: "0 48px", pointerEvents: "none" }}>
          <div style={{ background: "#0B0F17", border: `3px solid ${LIME}`, color: "#FFFFFF", padding: "22px 38px", borderRadius: 22, textAlign: "center", fontSize: isSi ? 44 : 52, fontWeight: 900, lineHeight: isSi ? 1.32 : 1.12, boxShadow: "0 24px 60px rgba(0,0,0,0.85)", transform: `scale(${interpolate(sp, [0, 1], [0.75, 1])})` }}>
            {scene.headline}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// 4. QUAKE-MAP: Animated Dark Ocean Tactical Map + Expanding Red Earthquake Shockwave + Snapping Fiber Cables!
export const QuakeMapScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const draw = interpolate(frame, [0, Math.round(fps * 0.9)], [0, 1], { extrapolateRight: "clamp" });
  const ring1 = (frame * 4.5) % 180;
  const ring2 = ((frame * 4.5) + 90) % 180;
  const nodes = scene.nodes || ["Colombo", "Singapore", "Taiwan", "US / EU"];

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.74} seed={idx + 4} />
      <AbsoluteFill style={{ padding: "155px 46px 260px", justifyContent: "space-between" }}>
        <div style={{ textAlign: "center" }}>
          {scene.kicker && <div style={{ fontSize: 24, fontWeight: 900, color: scene.mode === "alert" ? RED : LIME, letterSpacing: 2, marginBottom: 10 }}>{scene.kicker}</div>}
          <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.34 : 1.12 }}>{scene.headline}</div>
        </div>

        {/* Full-Width Tactical Ocean Map SVG */}
        <div style={{ width: "100%", background: "rgba(11,17,28,0.78)", border: `2px solid ${scene.mode === "alert" ? RED : CYAN}66`, borderRadius: 30, padding: "24px 16px", backdropFilter: "blur(10px)" }}>
          <svg viewBox="0 0 920 620" style={{ width: "100%", height: 600 }}>
            {[100, 200, 300, 400, 500].map((y) => (
              <line key={y} x1="20" y1={y} x2="900" y2={y} stroke="#38BDF8" strokeOpacity="0.12" strokeDasharray="8 10" />
            ))}
            {[160, 340, 520, 700].map((x) => (
              <line key={x} x1={x} y1="20" x2={x} y2="600" stroke="#38BDF8" strokeOpacity="0.12" strokeDasharray="8 10" />
            ))}
            {/* Stylized Asia / Indian Ocean Landmasses */}
            <path d="M 60 180 Q 210 110 340 220 Q 280 390 140 360 Z" fill="#1E293B" stroke="#38BDF8" strokeOpacity="0.35" strokeWidth="3" />
            <path d="M 410 120 Q 650 60 800 190 Q 740 330 560 300 Q 440 250 410 120 Z" fill="#1E293B" stroke="#38BDF8" strokeOpacity="0.35" strokeWidth="3" />
            <path d="M 390 390 Q 520 360 600 470 Q 490 560 370 500 Z" fill="#1E293B" stroke="#38BDF8" strokeOpacity="0.35" strokeWidth="3" />

            {/* Subsea Fiber Cables */}
            <path d="M 180 355 Q 320 470 465 450 T 680 285 T 860 160" fill="none" stroke={scene.mode === "alert" ? RED : LIME} strokeWidth="9" strokeLinecap="round" strokeDasharray="1100" strokeDashoffset={1100 * (1 - draw)} />
            <path d="M 180 355 Q 320 470 465 450 T 680 285 T 860 160" fill="none" stroke="#FFFFFF" strokeWidth="4" strokeDasharray="20 60" strokeDashoffset={-frame * 9} opacity="0.85" />

            {/* Expanding Red Shockwave Rings if Alert Mode */}
            {scene.mode === "alert" && (
              <g transform="translate(680, 285)">
                <circle r={ring1} fill="none" stroke={RED} strokeWidth="6" opacity={1 - ring1 / 180} />
                <circle r={ring2} fill="none" stroke={RED} strokeWidth="4" opacity={1 - ring2 / 180} />
                <circle r="18" fill={RED} />
              </g>
            )}

            {/* Live Hub Pins */}
            {[
              { x: 180, y: 355, lbl: nodes[0] || "Colombo" },
              { x: 465, y: 450, lbl: nodes[1] || "Singapore" },
              { x: 680, y: 285, lbl: nodes[2] || "Taiwan" },
              { x: 840, y: 165, lbl: nodes[3] || "Global" },
            ].map((p, i) => (
              <g key={i} transform={`translate(${p.x}, ${p.y})`}>
                <circle r="13" fill={i === 2 && scene.mode === "alert" ? RED : LIME} stroke="#0B0F17" strokeWidth="4" />
                <rect x="-78" y="22" width="156" height="40" rx="10" fill="#0B0F17" stroke="rgba(255,255,255,0.22)" strokeWidth="2" />
                <text x="0" y="48" textAnchor="middle" fill="#FFFFFF" fontSize="21" fontWeight="900" fontFamily="Inter, sans-serif">{p.lbl}</text>
              </g>
            ))}
          </svg>
        </div>

        {scene.subtext && <div style={{ textAlign: "center", fontSize: 28, fontWeight: 700, color: "#CBD5E1" }}>{scene.subtext}</div>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 5. KINETIC-BURST: Ultra-Fast 1.3s High-Impact Typographic Cut (Over Dark Live Motion Texture!)
export const KineticBurstScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 11, stiffness: 300, mass: 0.45 } });
  const isAlert = scene.mode === "alert";
  const accent = isAlert ? RED : LIME;

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.72} blurPx={4} danger={isAlert} seed={idx + 5} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "140px 56px 260px", textAlign: "center" }}>
        <div style={{ position: "absolute", width: 660, height: 660, borderRadius: "50%", background: `${accent}24`, border: `3px solid ${accent}66`, transform: `scale(${interpolate(sp, [0, 1], [0.5, 1.05])})` }} />
        <div style={{ position: "relative", zIndex: 5, transform: `scale(${interpolate(sp, [0, 1], [1.35, 1])})` }}>
          {scene.kicker && <div style={{ fontSize: 26, fontWeight: 900, color: accent, letterSpacing: 2.5, marginBottom: 14 }}>{scene.kicker}</div>}
          <div style={{ fontSize: isSi ? 70 : 90, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.30 : 1.02, textShadow: "0 12px 40px rgba(0,0,0,0.9)" }}>
            {scene.headline}
          </div>
          {scene.highlight && (
            <div style={{ marginTop: 24, display: "inline-block", background: accent, color: isAlert ? "#FFFFFF" : "#0B0F17", fontSize: isSi ? 38 : 44, fontWeight: 900, padding: "12px 32px", borderRadius: 14, transform: "rotate(-2deg)" }}>
              {scene.highlight}
            </div>
          )}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 6. VIDEO-CARD-3D: Blurred Live Video Backdrop + Crisp 3D Floating Live Video Window (ZERO White Void!)
export const VideoCard3DScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 210 } });
  const rotY = interpolate(sp, [0, 1], [-16, -2.5]) + Math.sin(frame * 0.05) * 1.5;

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.74} blurPx={18} seed={idx + 6} />
      <AbsoluteFill style={{ padding: "145px 54px 270px", justifyContent: "space-between", alignItems: "center" }}>
        <div style={{ textAlign: "center", opacity: sp }}>
          {scene.kicker && <div style={{ fontSize: 23, fontWeight: 900, color: LIME, letterSpacing: 2, marginBottom: 8 }}>{scene.kicker}</div>}
          <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.34 : 1.12 }}>{scene.headline}</div>
        </div>

        <div style={{ width: 820, height: 880, borderRadius: 34, overflow: "hidden", border: `3px solid ${LIME}88`, boxShadow: "0 40px 90px rgba(0,0,0,0.85)", transform: `perspective(1300px) rotateY(${rotY}deg) scale(${interpolate(sp, [0, 1], [0.85, 1])})`, position: "relative" }}>
          <CinemaVideoBG file={scene.media_file} darkness={0.12} seed={idx + 9} />
          {scene.highlight && (
            <div style={{ position: "absolute", bottom: 26, left: 26, background: LIME, color: "#0B0F17", padding: "10px 24px", borderRadius: 12, fontSize: 30, fontWeight: 900 }}>
              {scene.highlight}
            </div>
          )}
        </div>

        {scene.subtext ? <div style={{ textAlign: "center", fontSize: 28, fontWeight: 700, color: "#E2E8F0" }}>{scene.subtext}</div> : <div />}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 7. VIDEO-MOSAIC-4: 2x2 4 Live Moving Videos Filling 100% Frame!
export const VideoMosaic4Scene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });
  const mfiles = scene.mosaic_files || (scene.media_file ? [scene.media_file] : []);

  return (
    <AbsoluteFill style={{ backgroundColor: "#090D16", fontFamily: fontFam, padding: "110px 26px 260px" }}>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 18, width: "100%", height: "100%" }}>
        {[0, 1, 2, 3].map((i) => {
          const tsp = spring({ frame: Math.max(0, frame - i * 3), fps, config: { damping: 13, stiffness: 240 } });
          const f = mfiles[i % Math.max(1, mfiles.length)];
          return (
            <div key={i} style={{ borderRadius: 28, overflow: "hidden", position: "relative", transform: `scale(${interpolate(tsp, [0, 1], [0.84, 1])})`, opacity: tsp, border: "2px solid rgba(255,255,255,0.14)" }}>
              <CinemaVideoBG file={f} darkness={0.22} seed={idx + i * 3} />
            </div>
          );
        })}
      </div>
      {scene.headline && (
        <div style={{ position: "absolute", inset: "0 0 150px 0", display: "flex", justifyContent: "center", alignItems: "center", padding: "0 52px", pointerEvents: "none" }}>
          <div style={{ background: "rgba(11,15,23,0.92)", border: `3px solid ${LIME}`, padding: "26px 40px", borderRadius: 26, textAlign: "center", boxShadow: "0 30px 70px rgba(0,0,0,0.85)", transform: `scale(${interpolate(sp, [0, 1], [0.78, 1])})` }}>
            {scene.kicker && <div style={{ fontSize: 22, fontWeight: 900, color: LIME, letterSpacing: 2, marginBottom: 8 }}>{scene.kicker}</div>}
            <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.32 : 1.1 }}>{scene.headline}</div>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// 8. STAT-HUD: Giant Rolling Number + Animated Circular Ring Over Live Video!
export const StatHudScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 220 } });
  const roll =
    typeof scene.stat_num === "number"
      ? Math.round(interpolate(frame, [2, Math.round(fps * 0.65)], [0, scene.stat_num], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })).toLocaleString()
      : scene.stat_value || "";
  const ringPct = interpolate(frame, [2, Math.round(fps * 0.85)], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.58} seed={idx + 8} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "150px 56px 280px", textAlign: "center" }}>
        <div style={{ position: "relative", width: 640, height: 640, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", transform: `scale(${interpolate(sp, [0, 1], [0.8, 1])})` }}>
          <svg width="640" height="640" viewBox="0 0 640 640" style={{ position: "absolute", inset: 0, transform: "rotate(-90deg)" }}>
            <circle cx="320" cy="320" r="290" fill="rgba(11,15,23,0.68)" stroke="rgba(255,255,255,0.16)" strokeWidth="14" />
            <circle cx="320" cy="320" r="290" fill="none" stroke={LIME} strokeWidth="14" strokeLinecap="round" strokeDasharray="1822" strokeDashoffset={1822 * (1 - ringPct)} />
          </svg>
          <div style={{ position: "relative", zIndex: 5, padding: "0 40px" }}>
            {scene.kicker && <div style={{ fontSize: 24, fontWeight: 900, color: CYAN, letterSpacing: 2, marginBottom: 10 }}>{scene.kicker}</div>}
            <div style={{ fontSize: 138, fontWeight: 900, color: LIME, lineHeight: 0.98 }}>{roll}{scene.stat_suffix || ""}</div>
            {scene.stat_label && <div style={{ marginTop: 18, fontSize: isSi ? 38 : 42, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.35 : 1.15 }}>{scene.stat_label}</div>}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 9. BAR-CINEMA: Animated Neon Data Bars Over Dark Live Footage (Zero Empty White Space!)
export const BarCinemaScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const bars = scene.bars || [];
  const maxV = Math.max(1, ...bars.map((b) => b.value));

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.74} blurPx={6} seed={idx + 11} />
      <AbsoluteFill style={{ padding: "170px 58px 280px", justifyContent: "center" }}>
        <div style={{ background: "rgba(11,17,28,0.86)", border: "2px solid rgba(255,255,255,0.16)", borderRadius: 34, padding: "44px 40px", backdropFilter: "blur(12px)", boxShadow: "0 32px 80px rgba(0,0,0,0.65)" }}>
          {scene.kicker && <div style={{ fontSize: 23, fontWeight: 900, color: CYAN, letterSpacing: 2, marginBottom: 10 }}>{scene.kicker}</div>}
          <div style={{ fontSize: isSi ? 48 : 54, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.34 : 1.12, marginBottom: 38 }}>{scene.headline}</div>
          <div style={{ display: "flex", flexDirection: "column", gap: 30 }}>
            {bars.map((b, i) => {
              const sp = spring({ frame: Math.max(0, frame - i * 7), fps, config: { damping: 14, stiffness: 180 } });
              const pct = Math.max(8, (b.value / maxV) * 100) * sp;
              return (
                <div key={i}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 12 }}>
                    <span style={{ fontSize: 30, fontWeight: 800, color: "#F8FAFC" }}>{b.label}</span>
                    <span style={{ fontSize: 42, fontWeight: 900, color: b.highlight ? LIME : "#94A3B8" }}>{b.display || `${b.value}%`}</span>
                  </div>
                  <div style={{ width: "100%", height: 48, borderRadius: 14, background: "rgba(255,255,255,0.10)", overflow: "hidden" }}>
                    <div style={{ height: "100%", width: `${pct}%`, borderRadius: 14, background: b.highlight ? `linear-gradient(90deg, ${LIME}, #4ADE80)` : "#64748B" }} />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 10. BREAKING-CARD: Documentary Newsroom Breaking Card + Animated Red Ribbon Over Live Video!
export const BreakingCardScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 220 } });
  const tickerX = -(frame * 6) % 900;

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.48} danger seed={idx + 12} />
      <AbsoluteFill style={{ padding: "180px 54px 300px", justifyContent: "center" }}>
        <div style={{ background: "rgba(15,10,16,0.90)", border: `3px solid ${RED}`, borderRadius: 28, overflow: "hidden", boxShadow: "0 30px 80px rgba(0,0,0,0.8)", transform: `scale(${interpolate(sp, [0, 1], [0.88, 1])})` }}>
          <div style={{ background: RED, color: "#FFFFFF", padding: "12px 24px", fontSize: 22, fontWeight: 900, letterSpacing: 2, overflow: "hidden", whiteSpace: "nowrap" }}>
            <div style={{ transform: `translateX(${tickerX}px)`, display: "inline-block" }}>
              {scene.kicker || "BREAKING ARCHIVE"}  •  {scene.kicker || "BREAKING ARCHIVE"}  •  {scene.kicker || "BREAKING ARCHIVE"}  •  {scene.kicker || "BREAKING ARCHIVE"}
            </div>
          </div>
          <div style={{ padding: "36px 36px" }}>
            <div style={{ fontSize: isSi ? 48 : 54, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.34 : 1.15, marginBottom: 16 }}>
              {renderHighlight(scene.headline || "", scene.highlight, RED, "#FFFFFF")}
            </div>
            {scene.subtext && <div style={{ fontSize: 28, fontWeight: 700, color: "#FECDD3", lineHeight: 1.4 }}>{scene.subtext}</div>}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 11. PHONE-3D-ALERT: 3D Tilted iPhone Over Live Blurred Backdrop with Popping Notification
export const Phone3DAlertScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pIn = spring({ frame, fps, config: { damping: 14, stiffness: 190 } });
  const nPop = spring({ frame: Math.max(0, frame - 7), fps, config: { damping: 11, stiffness: 260, mass: 0.5 } });

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.72} blurPx={14} seed={idx + 14} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "120px 50px 230px" }}>
        <div style={{ width: 730, height: 1140, borderRadius: 64, background: "#0B0F17", border: "12px solid #27272A", boxShadow: "0 45px 100px rgba(0,0,0,0.75)", position: "relative", overflow: "hidden", transform: `perspective(1300px) rotateY(${interpolate(pIn, [0, 1], [20, -6])}deg) rotateX(5deg) translateY(${interpolate(pIn, [0, 1], [70, 0])}px)` }}>
          <div style={{ width: 160, height: 34, borderRadius: 999, background: "#000000", margin: "20px auto 0", position: "relative", zIndex: 10 }} />
          <CinemaVideoBG file={scene.media_file} darkness={0.55} seed={idx + 15} />
          <div style={{ position: "relative", zIndex: 6, textAlign: "center", marginTop: 64 }}>
            <div style={{ fontSize: 22, fontWeight: 800, color: LIME, letterSpacing: 2 }}>GIGNILO LIVE RADAR</div>
            <div style={{ fontSize: 122, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.0 }}>08:00</div>
          </div>
          <div style={{ position: "relative", zIndex: 10, margin: "64px 28px 0", background: "rgba(255,255,255,0.97)", color: "#111317", borderRadius: 28, padding: 28, boxShadow: "0 24px 60px rgba(0,0,0,0.5)", transform: `scale(${interpolate(nPop, [0, 1], [0.68, 1])})`, opacity: nPop }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <div style={{ width: 40, height: 40, borderRadius: 11, background: "#111317", color: LIME, fontWeight: 900, fontSize: 23, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
                <span style={{ fontSize: 22, fontWeight: 900 }}>{scene.notif_app || "GIGNILO Telegram"}</span>
              </div>
              <span style={{ background: LIME, color: "#111317", fontSize: 16, fontWeight: 900, padding: "5px 12px", borderRadius: 999 }}>{scene.notif_badge || "SCREENED"}</span>
            </div>
            <div style={{ fontSize: isSi ? 34 : 36, fontWeight: 900, lineHeight: isSi ? 1.36 : 1.18, marginBottom: 10 }}>{scene.notif_title || scene.headline}</div>
            <div style={{ fontSize: 24, fontWeight: 600, color: "#334155", lineHeight: 1.4 }}>{scene.notif_body || scene.subtext}</div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 12. DOMAIN-FORENSIC: Animated Laser-Scan URL Compare Over Dark Live Footage
export const DomainForensicScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s1 = spring({ frame, fps, config: { damping: 14, stiffness: 210 } });
  const s2 = spring({ frame: Math.max(0, frame - 8), fps, config: { damping: 14, stiffness: 210 } });
  const strikePct = interpolate(frame, [6, 18], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.76} blurPx={8} danger seed={idx + 16} />
      <AbsoluteFill style={{ padding: "170px 54px 280px", justifyContent: "center" }}>
        <div style={{ fontSize: 23, fontWeight: 900, color: RED, letterSpacing: 2, marginBottom: 8 }}>{scene.kicker || "SCAM SHIELD"}</div>
        <div style={{ fontSize: isSi ? 48 : 54, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.34 : 1.12, marginBottom: 32 }}>{scene.headline}</div>
        <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
          <div style={{ background: "rgba(35,10,18,0.92)", border: `2.5px solid ${RED}`, borderRadius: 26, padding: 30, transform: `translateX(${interpolate(s1, [0, 1], [-60, 0])}px)`, opacity: s1 }}>
            <div style={{ position: "relative", display: "inline-block", fontSize: 30, fontWeight: 900, color: "#FDA4AF", marginBottom: 10 }}>
              {scene.bad_url || "wa-task-bonus.xyz/fee"}
              <div style={{ position: "absolute", left: 0, top: "50%", height: 5, width: `${strikePct}%`, background: RED }} />
            </div>
            <div style={{ fontSize: 26, fontWeight: 700, color: "#FFE4E6", lineHeight: 1.4 }}>{scene.bad_note}</div>
          </div>
          <div style={{ background: "rgba(12,26,22,0.92)", border: `2.5px solid ${LIME}`, borderRadius: 26, padding: 30, transform: `translateX(${interpolate(s2, [0, 1], [60, 0])}px)`, opacity: s2 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 10 }}>
              <VectorIcon kind="shield" size={30} color={LIME} />
              <span style={{ fontSize: 30, fontWeight: 900, color: LIME }}>{scene.good_url || "company.com/careers"}</span>
            </div>
            <div style={{ fontSize: 26, fontWeight: 700, color: "#ECFDF5", lineHeight: 1.4 }}>{scene.good_note}</div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 13. JOB-SHOWCASE: Screened Opening Floating Over Live Workspace Footage
export const JobShowcaseScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; regionCode: "LK" | "IN" | "GLOBAL"; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  regionCode,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 210 } });

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.62} blurPx={5} seed={idx + 17} />
      <AbsoluteFill style={{ padding: "170px 52px 280px", justifyContent: "center" }}>
        <div style={{ background: "rgba(12,19,32,0.92)", border: `3px solid ${LIME}`, borderRadius: 34, padding: "38px 36px", boxShadow: "0 36px 90px rgba(0,0,0,0.8)", transform: `scale(${interpolate(sp, [0, 1], [0.84, 1])})` }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 22 }}>
            <span style={{ background: LIME, color: "#0B0F17", fontSize: 20, fontWeight: 900, padding: "7px 18px", borderRadius: 999 }}>{scene.kicker || "LIVE SCREENED"}</span>
            <VectorIcon kind={regionCode === "LK" ? "lk" : regionCode === "IN" ? "in" : "globe"} size={28} color={CYAN} />
          </div>
          <div style={{ fontSize: 25, fontWeight: 800, color: "#94A3B8", marginBottom: 6 }}>{scene.company}</div>
          <div style={{ fontSize: isSi ? 44 : 48, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.32 : 1.15, marginBottom: 24 }}>{scene.job_title}</div>
          {scene.pay && (
            <div style={{ display: "inline-block", background: LIME, color: "#0B0F17", fontSize: 32, fontWeight: 900, padding: "12px 26px", borderRadius: 16, marginBottom: 20 }}>
              {scene.pay}
            </div>
          )}
          {scene.subtext && <div style={{ fontSize: 26, fontWeight: 700, color: "#CBD5E1", lineHeight: 1.4 }}>{scene.subtext}</div>}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 14. CHANNELS-HUB: Full-Energy GIGNILO Telegram Channels + @GigniloBot Hub Over Live Video Mesh
export const ChannelsHubScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.78} blurPx={10} seed={idx + 18} />
      <AbsoluteFill style={{ padding: "155px 52px 260px", justifyContent: "center" }}>
        <div style={{ opacity: pop, marginBottom: 28 }}>
          <div style={{ display: "inline-flex", alignItems: "center", gap: 12, marginBottom: 14 }}>
            <div style={{ width: 46, height: 46, borderRadius: 12, background: LIME, color: "#0B0F17", fontWeight: 900, fontSize: 28, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
            <span style={{ fontSize: 23, fontWeight: 900, color: LIME, letterSpacing: 2 }}>{scene.kicker || "GIGNILO TELEGRAM NETWORK"}</span>
          </div>
          <div style={{ fontSize: isSi ? 44 : 50, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.34 : 1.14 }}>{scene.headline}</div>
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          {(scene.channels || []).map((ch, i) => {
            const sp = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 13, stiffness: 230 } });
            const isBot = ch.icon === "bot";
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 16, background: isBot ? LIME : "rgba(18,28,46,0.92)", color: isBot ? "#0B0F17" : "#FFFFFF", border: isBot ? "none" : "1.5px solid rgba(255,255,255,0.16)", borderRadius: 24, padding: "22px 24px", boxShadow: "0 20px 50px rgba(0,0,0,0.5)", transform: `translateY(${interpolate(sp, [0, 1], [40, 0])}px)`, opacity: sp }}>
                <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                  <div style={{ width: 52, height: 52, borderRadius: 14, background: isBot ? "#0B0F17" : "rgba(255,255,255,0.08)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                    <VectorIcon kind={ch.icon} size={28} color={isBot ? LIME : CYAN} />
                  </div>
                  <div>
                    <div style={{ fontSize: 28, fontWeight: 900, lineHeight: 1.24 }}>{ch.name}</div>
                    <div style={{ fontSize: 21, fontWeight: 600, opacity: 0.84, marginTop: 4, lineHeight: 1.35 }}>{ch.desc}</div>
                  </div>
                </div>
                <span style={{ background: isBot ? "#0B0F17" : "rgba(255,255,255,0.12)", color: isBot ? LIME : "#E2E8F0", fontSize: 16, fontWeight: 900, padding: "7px 14px", borderRadius: 999, flexShrink: 0 }}>
                  {ch.tag}
                </span>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 15. SEARCH-CTA: Floating Glowing G Tiles + Animated Glass Search Pill Over Live Backdrop!
export const SearchCTAScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; idx: number }> = ({
  scene,
  fontFam,
  isSi,
  idx,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 13, stiffness: 200 } });
  const q = scene.search_query || "@GigniloBot • Bio Link";
  const typed = Math.min(q.length, Math.floor(interpolate(frame, [3, Math.round(fps * 1.0)], [0, q.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })));
  const fl = Math.sin(frame * 0.09) * 14;

  return (
    <AbsoluteFill style={{ fontFamily: fontFam }}>
      <CinemaVideoBG file={scene.media_file} darkness={0.78} blurPx={12} seed={idx + 19} />
      {[
        { top: 210 + fl, left: 60, rot: -15 },
        { top: 220 - fl, right: 60, rot: 14 },
        { bottom: 290 - fl, left: 75, rot: 12 },
        { bottom: 270 + fl, right: 75, rot: -14 },
      ].map((pos, i) => (
        <div key={i} style={{ position: "absolute", width: 144, height: 144, borderRadius: 32, background: "rgba(18,28,46,0.9)", border: `2.5px solid ${LIME}99`, boxShadow: `0 20px 50px ${LIME}22`, display: "flex", alignItems: "center", justifyContent: "center", transform: `rotate(${pos.rot}deg)`, top: pos.top, bottom: pos.bottom, left: pos.left, right: pos.right }}>
          <span style={{ fontSize: 66, fontWeight: 900, color: LIME }}>G</span>
        </div>
      ))}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "150px 54px 250px", textAlign: "center", zIndex: 10 }}>
        <div style={{ width: "100%", transform: `scale(${interpolate(pop, [0, 1], [0.85, 1])})` }}>
          {scene.kicker && <div style={{ display: "inline-block", background: RED, color: "#FFFFFF", fontSize: 22, fontWeight: 900, padding: "8px 22px", borderRadius: 999, marginBottom: 22 }}>{scene.kicker}</div>}
          <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.34 : 1.14, marginBottom: 32 }}>{scene.headline}</div>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", background: "rgba(255,255,255,0.97)", borderRadius: 999, padding: "18px 24px 18px 36px", boxShadow: `0 24px 70px rgba(0,0,0,0.7), 0 0 42px ${LIME}44`, maxWidth: 840, margin: "0 auto 24px" }}>
            <span style={{ fontSize: 33, fontWeight: 900, color: "#111317" }}>{q.slice(0, typed)}</span>
            <div style={{ width: 60, height: 60, borderRadius: "50%", background: LIME, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
              <VectorIcon kind="search" size={28} color="#111317" />
            </div>
          </div>
          {scene.cta_sub && <div style={{ fontSize: 26, fontWeight: 800, color: LIME, lineHeight: 1.4 }}>{scene.cta_sub}</div>}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
