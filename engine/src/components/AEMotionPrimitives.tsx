import React from "react";
import { AbsoluteFill, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import type { FactoryScene, StyleDNA } from "../types";
import { VectorIcon } from "./VectorIcons";

/**
 * Pure moving video element with graceful animated gradient mesh fallback (ZERO static ugly photos!).
 */
const LiveVideoSurface: React.FC<{ file?: string; style?: React.CSSProperties; accent?: string }> = ({
  file,
  style,
  accent = "#0EA5E9",
}) => {
  const frame = useCurrentFrame();
  if (file) {
    return (
      <OffthreadVideo
        src={staticFile(`cache/${file}`)}
        muted
        style={{ width: "100%", height: "100%", objectFit: "cover", ...style }}
      />
    );
  }
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: `radial-gradient(circle at ${35 + Math.sin(frame * 0.05) * 20}% ${40 + Math.cos(frame * 0.04) * 20}%, ${accent}66, #090E18 75%)`,
        ...style,
      }}
    />
  );
};

// 1. REF 1 (video_2.mp4): Dot-Grid + Dashed Selection Bounding Box + Animated Mouse Cursor!
export const AECursorBoxScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const boxGrow = spring({ frame, fps, config: { damping: 14, stiffness: 210, mass: 0.6 } });
  const clickBeat = frame >= 18 && frame <= 23 ? 0.92 : 1.0;
  const cursorX = interpolate(boxGrow, [0, 1], [-180, 0]);
  const cursorY = interpolate(boxGrow, [0, 1], [140, 0]);
  const blobFloat = Math.sin(frame * 0.07) * 14;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#F5F5F3",
        backgroundImage: "radial-gradient(rgba(17,19,23,0.18) 2px, transparent 2px)",
        backgroundSize: "42px 42px",
        fontFamily: fontFam,
        justifyContent: "center",
        alignItems: "center",
        padding: "160px 64px",
        overflow: "hidden",
      }}
    >
      {/* Sculpted glossy dark organic corner blobs (Signature video_2.mp4 framing!) */}
      <div style={{ position: "absolute", top: -110 + blobFloat, left: -90, width: 320, height: 320, borderRadius: "42% 58% 60% 40% / 45% 45% 55% 55%", background: "radial-gradient(circle at 35% 35%, #3F3F46, #111113 70%)", boxShadow: "0 24px 50px rgba(0,0,0,0.22)", transform: "rotate(-18deg)" }} />
      <div style={{ position: "absolute", bottom: -120 - blobFloat, right: -80, width: 340, height: 340, borderRadius: "55% 45% 40% 60% / 50% 60% 40% 50%", background: "radial-gradient(circle at 30% 30%, #3F3F46, #111113 72%)", boxShadow: "0 24px 50px rgba(0,0,0,0.22)", transform: "rotate(22deg)" }} />

      <div style={{ position: "relative", maxWidth: 920, width: "100%", transform: `scale(${interpolate(boxGrow, [0, 1], [0.76, 1]) * clickBeat})` }}>
        {/* Dashed Selection Bounding Box with 4 corner anchor dots */}
        <div
          style={{
            border: "3px dashed #18181B",
            background: "rgba(255,255,255,0.84)",
            padding: "44px 42px",
            textAlign: "center",
            position: "relative",
            boxShadow: "0 20px 55px rgba(0,0,0,0.08)",
          }}
        >
          {/* 4 anchor squares */}
          {[
            { top: -9, left: -9 },
            { top: -9, right: -9 },
            { bottom: -9, left: -9 },
            { bottom: -9, right: -9 },
          ].map((pos, i) => (
            <div key={i} style={{ position: "absolute", width: 16, height: 16, borderRadius: 4, background: "#111317", border: "3px solid #FFFFFF", ...pos }} />
          ))}

          {scene.kicker && (
            <div style={{ fontSize: 24, fontWeight: 800, color: "#52525B", letterSpacing: isSi ? 0 : 3, marginBottom: 14, textTransform: isSi ? "none" : "uppercase" }}>
              {scene.kicker}
            </div>
          )}
          <div style={{ fontSize: isSi ? 60 : 74, fontWeight: 900, color: "#111317", lineHeight: isSi ? 1.36 : 1.06 }}>
            {scene.headline}
          </div>
          {scene.subtext && (
            <div style={{ marginTop: 18, display: "inline-block", background: accent, color: "#111317", fontSize: 28, fontWeight: 900, padding: "8px 22px", borderRadius: 10 }}>
              {scene.subtext}
            </div>
          )}

          {/* Animated Mouse Cursor gliding to bottom-right corner handle */}
          <div style={{ position: "absolute", bottom: -36, right: -26, transform: `translate(${cursorX}px, ${cursorY}px) scale(${clickBeat})` }}>
            <VectorIcon kind="cursor" size={56} />
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 2. REF 7 (video_8.mp4 00:10): Floating 3D Drop-Shadow LIVE Video Frame over Pure Clean Canvas!
export const AEVideoCard3DScene: React.FC<{ scene: FactoryScene; fontFam: string; serifFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  serifFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 190, mass: 0.6 } });
  const isDark = scene.mode === "dark";
  const bg = isDark ? "#0A0E17" : "#FAFAFA";
  const fg = isDark ? "#FFFFFF" : "#111317";
  const rotY = interpolate(enter, [0, 1], [-18, -3]) + Math.sin(frame * 0.04) * 1.6;
  const scale = interpolate(frame, [0, Math.max(1, durationInFrames)], [1, 1.045]);

  return (
    <AbsoluteFill style={{ backgroundColor: bg, fontFamily: fontFam, padding: "150px 64px 160px", justifyContent: "space-between", alignItems: "center" }}>
      {/* Clean Editorial Header ABOVE video (never covering footage!) */}
      <div style={{ textAlign: "center", opacity: enter, transform: `translateY(${interpolate(enter, [0, 1], [30, 0])}px)` }}>
        {scene.kicker && (
          <div style={{ fontSize: 23, fontWeight: 800, color: isDark ? accent : "#6D28D9", letterSpacing: isSi ? 0 : 2.5, marginBottom: 8 }}>
            {scene.kicker}
          </div>
        )}
        <div style={{ fontFamily: isSi ? fontFam : serifFam, fontStyle: isSi ? "normal" : "italic", fontSize: isSi ? 48 : 62, fontWeight: 900, color: fg, lineHeight: isSi ? 1.35 : 1.08 }}>
          {scene.headline}
        </div>
      </div>

      {/* Crisp 3D Floating Video Window with Deep Studio Shadow */}
      <div
        style={{
          width: 780,
          height: 980,
          borderRadius: 34,
          overflow: "hidden",
          transform: `perspective(1400px) rotateY(${rotY}deg) scale(${interpolate(enter, [0, 1], [0.86, 1]) * scale})`,
          boxShadow: isDark ? "0 45px 100px rgba(0,0,0,0.85), 0 0 0 2px rgba(255,255,255,0.12)" : "0 40px 85px rgba(17,19,23,0.28)",
          position: "relative",
        }}
      >
        <LiveVideoSurface file={scene.media_file} accent={accent} />
        {scene.highlight && (
          <div style={{ position: "absolute", bottom: 28, left: 28, background: "rgba(11,15,24,0.86)", color: accent, padding: "12px 24px", borderRadius: 14, fontSize: 32, fontWeight: 900, backdropFilter: "blur(10px)" }}>
            {scene.highlight}
          </div>
        )}
      </div>

      {/* Clean Minimal Caption BELOW video */}
      {scene.subtext ? (
        <div style={{ textAlign: "center", fontSize: isSi ? 30 : 32, fontWeight: 700, color: fg, opacity: 0.78, lineHeight: 1.38, maxWidth: 860 }}>
          {scene.subtext}
        </div>
      ) : (
        <div style={{ height: 24 }} />
      )}
    </AbsoluteFill>
  );
};

// 3. REF 7 (video_8.mp4 00:00): Bold Color-Block 2x2 Rounded Live Video Mosaic!
export const AEVideoMosaic4Scene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  const mfiles = scene.mosaic_files || (scene.media_file ? [scene.media_file] : []);
  const bg = scene.mode === "brand" ? "#6D1B9E" : "#0D1320";

  return (
    <AbsoluteFill style={{ backgroundColor: bg, fontFamily: fontFam, padding: "170px 44px 180px", justifyContent: "center", alignItems: "center" }}>
      {/* 2x2 Rounded Live Video Grid */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 22, width: "100%", height: 1120, transform: `scale(${interpolate(sp, [0, 1], [1.14, 1])})` }}>
        {[0, 1, 2, 3].map((i) => {
          const tileSp = spring({ frame: Math.max(0, frame - i * 4), fps, config: { damping: 14, stiffness: 220 } });
          const f = mfiles[i % Math.max(1, mfiles.length)];
          return (
            <div key={i} style={{ borderRadius: 32, overflow: "hidden", background: "#111827", boxShadow: "0 20px 50px rgba(0,0,0,0.45)", transform: `scale(${interpolate(tileSp, [0, 1], [0.82, 1])})`, opacity: tileSp }}>
              <LiveVideoSurface file={f} accent={i % 2 === 0 ? accent : "#38BDF8"} />
            </div>
          );
        })}
      </div>

      {/* Floating Center Typography Pill */}
      {scene.headline && (
        <div style={{ position: "absolute", background: "#FFFFFF", color: "#111317", padding: "24px 44px", borderRadius: 24, boxShadow: "0 30px 70px rgba(0,0,0,0.55)", textAlign: "center", maxWidth: 880, transform: `scale(${interpolate(sp, [0, 1], [0.75, 1])})` }}>
          {scene.kicker && <div style={{ fontSize: 22, fontWeight: 900, color: "#7E22CE", marginBottom: 6 }}>{scene.kicker}</div>}
          <div style={{ fontSize: isSi ? 48 : 58, fontWeight: 900, lineHeight: isSi ? 1.35 : 1.08 }}>{scene.headline}</div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// 4. REF 5 (video_6.mp4): Ultra-High-Contrast Instant Color-Flip + Glowing Circle Spotlight!
export const AEKineticFlipScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isDark = scene.mode === "dark";
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 260, mass: 0.5 } });
  const glow = isDark ? "#14B8A6" : accent;
  const bg = isDark ? "#05070A" : "#FFFFFF";
  const fg = isDark ? "#FFFFFF" : "#0A0D12";

  return (
    <AbsoluteFill style={{ backgroundColor: bg, fontFamily: fontFam, justifyContent: "center", alignItems: "center", padding: "160px 64px", textAlign: "center", overflow: "hidden" }}>
      {/* Signature glowing concentric circle behind focal typography (video_6.mp4 00:04!) */}
      <div style={{ position: "absolute", width: 640, height: 640, borderRadius: "50%", background: isDark ? `${glow}28` : `${glow}35`, border: `3px solid ${glow}66`, transform: `scale(${interpolate(sp, [0, 1], [0.55, 1.05])})` }} />

      <div style={{ position: "relative", zIndex: 5, transform: `scale(${interpolate(sp, [0, 1], [0.8, 1])})` }}>
        {scene.kicker && (
          <div style={{ fontSize: 28, fontWeight: 800, color: isDark ? "#94A3B8" : "#475569", marginBottom: 18 }}>
            {scene.kicker}
          </div>
        )}
        <div style={{ fontSize: isSi ? 68 : 88, fontWeight: 900, color: fg, lineHeight: isSi ? 1.34 : 1.02 }}>
          {scene.headline}
        </div>
        {scene.highlight && (
          <div style={{ marginTop: 26, display: "inline-block", background: isDark ? "#14B8A6" : "#D4FF00", color: "#05070A", fontSize: isSi ? 42 : 48, fontWeight: 900, padding: "12px 34px", borderRadius: 16, transform: "rotate(-2deg)" }}>
            {scene.highlight}
          </div>
        )}
        {scene.subtext && (
          <div style={{ marginTop: 26, fontSize: 30, fontWeight: 700, color: fg, opacity: 0.72, maxWidth: 820, marginInline: "auto", lineHeight: 1.4 }}>
            {scene.subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// 5. REF 2 (video_3.mp4 00:12): 3D-Tilted Apple Notes Live Typing with Blinking Yellow Cursor!
export const AENotesTypingScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean }> = ({
  scene,
  fontFam,
  isSi,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 180 } });
  const body = scene.note_body || scene.subtext || "";
  const typedLen = Math.min(body.length, Math.floor(interpolate(frame, [6, Math.max(18, durationInFrames * 0.72)], [0, body.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })));
  const cursorOn = Math.floor(frame / 10) % 2 === 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#F2F2F7", fontFamily: fontFam, justifyContent: "center", alignItems: "center", padding: "160px 54px" }}>
      <div
        style={{
          width: "100%",
          background: "#FFFFFF",
          borderRadius: 40,
          padding: "44px 44px 36px",
          boxShadow: "0 38px 90px rgba(0,0,0,0.14)",
          transform: `perspective(1200px) rotateX(${interpolate(sp, [0, 1], [14, 3])}deg) rotateY(${interpolate(sp, [0, 1], [-12, -2])}deg) scale(${interpolate(sp, [0, 1], [0.88, 1])})`,
        }}
      >
        {/* iOS Notes Top Bar */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 30, color: "#EAB308", fontWeight: 800, fontSize: 24 }}>
          <span>‹ Notes</span>
          <div style={{ width: 42, height: 42, borderRadius: "50%", background: "#FACC15", color: "#FFFFFF", display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 900 }}>✓</div>
        </div>

        <div style={{ fontSize: isSi ? 46 : 54, fontWeight: 900, color: "#111317", lineHeight: isSi ? 1.36 : 1.15, marginBottom: 22 }}>
          {scene.note_title || scene.headline}
        </div>

        <div style={{ fontSize: isSi ? 34 : 38, fontWeight: 600, color: "#334155", lineHeight: 1.48, minHeight: 210 }}>
          {body.slice(0, typedLen)}
          <span style={{ display: "inline-block", width: 5, height: 38, background: "#EAB308", marginLeft: 4, verticalAlign: "middle", opacity: cursorOn ? 1 : 0 }} />
        </div>

        {/* Floating iOS Formatting Pill */}
        <div style={{ marginTop: 34, display: "flex", justifyContent: "space-around", alignItems: "center", background: "#F8FAFC", border: "1.5px solid #E2E8F0", borderRadius: 999, padding: "16px 26px", color: "#475569", fontWeight: 800, fontSize: 24 }}>
          <span>Aa</span>
          <span>✓</span>
          <span>📎</span>
          <span>✎</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 6. REF 2 (video_3.mp4 00:08) + REF 1: 3D Perspective Angled Smartphone + Live Notification Pop!
export const AEPhone3DNotifScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const phoneIn = spring({ frame, fps, config: { damping: 14, stiffness: 170 } });
  const notifPop = spring({ frame: Math.max(0, frame - 10), fps, config: { damping: 11, stiffness: 260, mass: 0.55 } });
  const isDark = scene.mode === "dark";

  return (
    <AbsoluteFill style={{ background: isDark ? "linear-gradient(155deg, #090D16, #142033)" : "linear-gradient(155deg, #ECE8E1, #DFD8CC)", fontFamily: fontFam, justifyContent: "center", alignItems: "center", padding: "140px 54px" }}>
      {/* 3D Tilted iPhone Mockup */}
      <div
        style={{
          width: 720,
          height: 1180,
          borderRadius: 68,
          background: "#0B0F17",
          border: "14px solid #27272A",
          boxShadow: "0 50px 110px rgba(0,0,0,0.45)",
          position: "relative",
          overflow: "hidden",
          transform: `perspective(1300px) rotateY(${interpolate(phoneIn, [0, 1], [24, -8])}deg) rotateX(6deg) translateY(${interpolate(phoneIn, [0, 1], [90, 0])}px)`,
        }}
      >
        {/* Dynamic Island */}
        <div style={{ width: 170, height: 38, borderRadius: 999, background: "#000000", margin: "22px auto 0", position: "relative", zIndex: 10 }} />

        {/* Live Video Wallpaper inside Phone Screen! */}
        <AbsoluteFill style={{ opacity: 0.45 }}>
          <LiveVideoSurface file={scene.media_file} accent={accent} />
        </AbsoluteFill>

        {/* Lockscreen Clock */}
        <div style={{ position: "relative", zIndex: 5, textAlign: "center", marginTop: 72 }}>
          <div style={{ fontSize: 24, fontWeight: 700, color: "#CBD5E1" }}>GIGNILO LIVE RADAR</div>
          <div style={{ fontSize: 132, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.0, letterSpacing: -3 }}>08:00</div>
        </div>

        {/* Popping Notification Card */}
        <div
          style={{
            position: "relative",
            zIndex: 10,
            margin: "72px 32px 0",
            background: "rgba(255,255,255,0.96)",
            color: "#111317",
            borderRadius: 30,
            padding: "30px 30px",
            boxShadow: "0 24px 60px rgba(0,0,0,0.45)",
            transform: `scale(${interpolate(notifPop, [0, 1], [0.65, 1])}) translateY(${interpolate(notifPop, [0, 1], [50, 0])}px)`,
            opacity: notifPop,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <div style={{ width: 42, height: 42, borderRadius: 12, background: "#111317", color: accent, fontWeight: 900, fontSize: 24, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
              <span style={{ fontSize: 22, fontWeight: 900, color: "#111317" }}>{scene.notif_app || "GIGNILO Telegram"}</span>
            </div>
            <span style={{ background: accent, color: "#111317", fontWeight: 900, fontSize: 17, padding: "5px 12px", borderRadius: 999 }}>{scene.notif_badge || "NOW"}</span>
          </div>
          <div style={{ fontSize: isSi ? 34 : 36, fontWeight: 900, lineHeight: isSi ? 1.36 : 1.18, marginBottom: 10 }}>{scene.notif_title || scene.headline}</div>
          <div style={{ fontSize: 24, fontWeight: 600, color: "#475569", lineHeight: 1.4 }}>{scene.notif_body || scene.subtext}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 7. REF 6 (video_7.mp4 00:02-00:04): Hanging Polaroids on Wire with Wooden Clothespins!
export const AEHangingPolaroidsScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const cards = scene.polaroids || [
    { num: "01", title: "Step One", sub: "Verify domain" },
    { num: "02", title: "Step Two", sub: "Never pay fee" },
    { num: "03", title: "Step Three", sub: "Join GIGNILO" },
  ];
  const panX = interpolate(frame, [0, Math.max(1, durationInFrames)], [180, -180]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#141312",
        backgroundImage: "linear-gradient(to right, rgba(255,255,255,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(255,255,255,0.06) 1px, transparent 1px)",
        backgroundSize: "76px 76px",
        fontFamily: fontFam,
        justifyContent: "center",
        overflow: "hidden",
      }}
    >
      {/* Subtle Top Editorial Title */}
      {scene.headline && (
        <div style={{ position: "absolute", top: 200, left: 60, right: 60, textAlign: "center", fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#F5F2EB", lineHeight: isSi ? 1.35 : 1.12 }}>
          {scene.headline}
        </div>
      )}

      {/* Horizontal Wire Line */}
      <div style={{ position: "absolute", top: 650, left: -100, right: -100, height: 4, background: "rgba(255,255,255,0.35)", transform: "rotate(-1.5deg)" }} />

      {/* Swinging Polaroid Strip Panning Horizontally */}
      <div style={{ display: "flex", gap: 52, paddingLeft: 120, transform: `translateX(${panX}px)`, marginTop: 120 }}>
        {cards.map((c, i) => {
          const swing = Math.sin(frame * 0.08 + i * 1.4) * 3.5 + (i % 2 === 0 ? -3 : 3);
          return (
            <div key={i} style={{ position: "relative", minWidth: 440, transformOrigin: "top center", transform: `rotate(${swing}deg)` }}>
              {/* Wooden Clothespin */}
              <div style={{ width: 26, height: 76, borderRadius: 6, background: "linear-gradient(90deg, #C89B63, #A37641)", margin: "0 auto -22px", position: "relative", zIndex: 5, boxShadow: "0 8px 18px rgba(0,0,0,0.4)" }} />
              {/* Polaroid Card */}
              <div style={{ background: "#FAF8F4", padding: "36px 32px 54px", borderRadius: 10, boxShadow: "0 32px 70px rgba(0,0,0,0.55)", textAlign: "center" }}>
                <div style={{ display: "inline-block", background: accent, color: "#111317", fontWeight: 900, fontSize: 36, padding: "6px 22px", borderRadius: 10, marginBottom: 22 }}>
                  {c.num}
                </div>
                <div style={{ fontSize: isSi ? 36 : 40, fontWeight: 900, color: "#171514", lineHeight: isSi ? 1.38 : 1.18, marginBottom: 14 }}>
                  {c.title}
                </div>
                {c.sub && <div style={{ fontSize: 25, fontWeight: 700, color: "#57534E", lineHeight: 1.4 }}>{c.sub}</div>}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// 8. REF 2 (video_3.mp4 00:28): Dark Cinema Matte + Giant Rolling Stat Over Live Video!
export const AEMaskedStatScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 13, stiffness: 210 } });
  const roll =
    typeof scene.stat_num === "number"
      ? Math.round(interpolate(frame, [2, Math.round(fps * 0.7)], [0, scene.stat_num], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })).toLocaleString()
      : scene.stat_value || "";

  return (
    <AbsoluteFill style={{ backgroundColor: "#06090F", fontFamily: fontFam, justifyContent: "center", alignItems: "center", padding: "160px 60px", textAlign: "center" }}>
      <AbsoluteFill style={{ opacity: 0.42 }}>
        <LiveVideoSurface file={scene.media_file} accent={accent} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 50%, rgba(6,9,15,0.28), rgba(6,9,15,0.88) 85%)" }} />

      <div style={{ position: "relative", zIndex: 5, transform: `scale(${interpolate(sp, [0, 1], [0.8, 1])})` }}>
        {scene.kicker && <div style={{ fontSize: 26, fontWeight: 900, color: accent, letterSpacing: 2.5, marginBottom: 14 }}>{scene.kicker}</div>}
        <div style={{ fontSize: 164, fontWeight: 900, color: "#FFFFFF", lineHeight: 0.96, textShadow: `0 12px 50px ${accent}55` }}>
          {roll}
          {scene.stat_suffix || ""}
        </div>
        {scene.stat_label && (
          <div style={{ marginTop: 22, fontSize: isSi ? 46 : 52, fontWeight: 900, color: accent, lineHeight: isSi ? 1.35 : 1.15 }}>
            {scene.stat_label}
          </div>
        )}
        {scene.subtext && <div style={{ marginTop: 14, fontSize: 28, fontWeight: 600, color: "#E2E8F0", lineHeight: 1.4 }}>{scene.subtext}</div>}
      </div>
    </AbsoluteFill>
  );
};

// 9. SWISS MINIMALIST BAR CHART (Zero clunky borders!)
export const AEBarMinimalScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const bars = scene.bars || [];
  const maxVal = Math.max(1, ...bars.map((b) => b.value));

  return (
    <AbsoluteFill style={{ backgroundColor: "#FFFFFF", fontFamily: fontFam, padding: "180px 68px", justifyContent: "center" }}>
      {scene.kicker && <div style={{ fontSize: 24, fontWeight: 900, color: "#0284C7", letterSpacing: 2, marginBottom: 10 }}>{scene.kicker}</div>}
      <div style={{ fontSize: isSi ? 50 : 60, fontWeight: 900, color: "#111317", lineHeight: isSi ? 1.35 : 1.1, marginBottom: 52 }}>{scene.headline}</div>
      <div style={{ display: "flex", flexDirection: "column", gap: 36 }}>
        {bars.map((b, i) => {
          const sp = spring({ frame: Math.max(0, frame - i * 8), fps, config: { damping: 14, stiffness: 160 } });
          const pct = Math.max(8, (b.value / maxVal) * 100) * sp;
          return (
            <div key={i}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 14 }}>
                <span style={{ fontSize: 32, fontWeight: 800, color: "#111317" }}>{b.label}</span>
                <span style={{ fontSize: 44, fontWeight: 900, color: b.highlight ? "#0F172A" : "#64748B" }}>{b.display || `${b.value}%`}</span>
              </div>
              <div style={{ width: "100%", height: 52, borderRadius: 16, background: "#F1F5F9", overflow: "hidden" }}>
                <div style={{ height: "100%", width: `${pct}%`, borderRadius: 16, background: b.highlight ? accent : "#94A3B8" }} />
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// 10. SLEEK SAFARI DOMAIN COMPARE (Clean UI forensic compare!)
export const AEDomainBarScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s1 = spring({ frame, fps, config: { damping: 14, stiffness: 190 } });
  const s2 = spring({ frame: Math.max(0, frame - 10), fps, config: { damping: 14, stiffness: 190 } });
  const strikePct = interpolate(frame, [10, 22], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#F8FAFC", fontFamily: fontFam, padding: "170px 60px", justifyContent: "center" }}>
      <div style={{ fontSize: 24, fontWeight: 900, color: "#E11D48", letterSpacing: 2, marginBottom: 10 }}>{scene.kicker || "SCAM CHECK"}</div>
      <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#111317", lineHeight: isSi ? 1.35 : 1.12, marginBottom: 40 }}>{scene.headline}</div>

      <div style={{ display: "flex", flexDirection: "column", gap: 28 }}>
        <div style={{ background: "#FFFFFF", borderRadius: 28, padding: 34, boxShadow: "0 20px 50px rgba(225,29,72,0.10)", borderLeft: "10px solid #E11D48", transform: `translateX(${interpolate(s1, [0, 1], [-60, 0])}px)`, opacity: s1 }}>
          <div style={{ position: "relative", display: "inline-block", fontSize: 30, fontWeight: 900, color: "#E11D48", marginBottom: 10 }}>
            {scene.bad_url || "wa-task-bonus.xyz/fee"}
            <div style={{ position: "absolute", left: 0, top: "50%", height: 5, width: `${strikePct}%`, background: "#E11D48" }} />
          </div>
          <div style={{ fontSize: 27, fontWeight: 700, color: "#334155", lineHeight: 1.4 }}>{scene.bad_note}</div>
        </div>

        <div style={{ background: "#111317", borderRadius: 28, padding: 34, boxShadow: "0 24px 60px rgba(0,0,0,0.22)", borderLeft: `10px solid ${accent}`, transform: `translateX(${interpolate(s2, [0, 1], [60, 0])}px)`, opacity: s2 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 10 }}>
            <VectorIcon kind="shield" size={30} color={accent} />
            <span style={{ fontSize: 30, fontWeight: 900, color: accent }}>{scene.good_url || "company.com/careers"}</span>
          </div>
          <div style={{ fontSize: 27, fontWeight: 700, color: "#E2E8F0", lineHeight: 1.4 }}>{scene.good_note}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 11. CLEAN VECTOR GIGNILO CHANNELS + BOT EXPLAINER (ZERO BROKEN EMOJIS!)
export const AEChannelsGridScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "#0B101B", fontFamily: fontFam, padding: "160px 58px 180px", justifyContent: "center" }}>
      <div style={{ opacity: pop, marginBottom: 34 }}>
        <div style={{ display: "inline-flex", alignItems: "center", gap: 12, marginBottom: 16 }}>
          <div style={{ width: 46, height: 46, borderRadius: 12, background: accent, color: "#0B101B", fontWeight: 900, fontSize: 28, display: "flex", alignItems: "center", justifyContent: "center" }}>G</div>
          <span style={{ fontSize: 24, fontWeight: 900, color: accent, letterSpacing: 2 }}>{scene.kicker || "GIGNILO TELEGRAM NETWORK"}</span>
        </div>
        <div style={{ fontSize: isSi ? 44 : 52, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.35 : 1.14 }}>{scene.headline}</div>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
        {(scene.channels || []).map((ch, i) => {
          const sp = spring({ frame: Math.max(0, frame - i * 6), fps, config: { damping: 13, stiffness: 220 } });
          const isBot = ch.icon === "bot";
          return (
            <div
              key={i}
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 18,
                background: isBot ? accent : "#151F32",
                color: isBot ? "#0B101B" : "#FFFFFF",
                borderRadius: 24,
                padding: "24px 26px",
                boxShadow: "0 18px 40px rgba(0,0,0,0.35)",
                transform: `translateY(${interpolate(sp, [0, 1], [44, 0])}px)`,
                opacity: sp,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
                <div style={{ width: 54, height: 54, borderRadius: 16, background: isBot ? "#0B101B" : "rgba(255,255,255,0.08)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                  <VectorIcon kind={ch.icon} size={28} color={isBot ? accent : "#38BDF8"} />
                </div>
                <div>
                  <div style={{ fontSize: 29, fontWeight: 900, lineHeight: 1.25 }}>{ch.name}</div>
                  <div style={{ fontSize: 21, fontWeight: 600, opacity: 0.82, marginTop: 4, lineHeight: 1.35 }}>{ch.desc}</div>
                </div>
              </div>
              <span style={{ background: isBot ? "#0B101B" : "rgba(255,255,255,0.12)", color: isBot ? accent : "#E2E8F0", fontSize: 17, fontWeight: 900, padding: "7px 14px", borderRadius: 999, flexShrink: 0 }}>
                {ch.tag}
              </span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// 12. REF 3 (video_4.mp4 00:40): Dark Tactile Studio + Floating Brand Tiles + Animated Glass Search Bar CTA!
export const AESearchCTAScene: React.FC<{ scene: FactoryScene; fontFam: string; isSi: boolean; accent: string }> = ({
  scene,
  fontFam,
  isSi,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 13, stiffness: 190 } });
  const q = scene.search_query || "@GigniloBot • Bio Link";
  const typed = Math.min(q.length, Math.floor(interpolate(frame, [4, Math.round(fps * 1.1)], [0, q.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })));
  const float1 = Math.sin(frame * 0.08) * 14;

  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0E14", fontFamily: fontFam, justifyContent: "center", alignItems: "center", padding: "160px 56px", overflow: "hidden" }}>
      {/* Floating glowing GIGNILO tiles in corners (Signature video_4.mp4 00:40 Ae-tile framing!) */}
      {[
        { top: 240 + float1, left: 70, rot: -16 },
        { top: 260 - float1, right: 70, rot: 14 },
        { bottom: 280 - float1, left: 85, rot: 12 },
        { bottom: 260 + float1, right: 85, rot: -14 },
      ].map((pos, i) => (
        <div key={i} style={{ position: "absolute", width: 156, height: 156, borderRadius: 34, background: "linear-gradient(145deg, #1E293B, #0F172A)", border: `2.5px solid ${accent}88`, boxShadow: `0 20px 50px ${accent}22`, display: "flex", alignItems: "center", justifyContent: "center", transform: `rotate(${pos.rot}deg)`, top: pos.top, bottom: pos.bottom, left: pos.left, right: pos.right }}>
          <span style={{ fontSize: 72, fontWeight: 900, color: accent }}>G</span>
        </div>
      ))}

      <div style={{ position: "relative", zIndex: 10, width: "100%", textAlign: "center", transform: `scale(${interpolate(pop, [0, 1], [0.85, 1])})` }}>
        {scene.kicker && (
          <div style={{ display: "inline-block", background: "#E11D48", color: "#FFFFFF", fontSize: 22, fontWeight: 900, padding: "8px 22px", borderRadius: 999, marginBottom: 24 }}>
            {scene.kicker}
          </div>
        )}
        <div style={{ fontSize: isSi ? 48 : 56, fontWeight: 900, color: "#FFFFFF", lineHeight: isSi ? 1.35 : 1.15, marginBottom: 34 }}>
          {scene.headline}
        </div>

        {/* Animated Glass Search Pill */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", background: "rgba(255,255,255,0.96)", borderRadius: 999, padding: "20px 26px 20px 38px", boxShadow: `0 25px 70px rgba(0,0,0,0.65), 0 0 40px ${accent}44`, maxWidth: 840, margin: "0 auto 28px" }}>
          <span style={{ fontSize: 34, fontWeight: 900, color: "#111317" }}>{q.slice(0, typed)}</span>
          <div style={{ width: 64, height: 64, borderRadius: "50%", background: accent, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
            <VectorIcon kind="search" size={30} color="#111317" />
          </div>
        </div>

        {scene.cta_sub && <div style={{ fontSize: 26, fontWeight: 700, color: accent, lineHeight: 1.4 }}>{scene.cta_sub}</div>}
      </div>
    </AbsoluteFill>
  );
};
