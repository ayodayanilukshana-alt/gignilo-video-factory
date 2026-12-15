import React from "react";
import { AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import {
  BalanceScale2D,
  BarCompare2D,
  CompareCards2D,
  GrowthCurve2D,
  MagnifierScan2D,
  RouteMap2D,
  ShieldFilter2D,
  type BarCompareItem,
  type CurvePoint,
  type RouteNode,
} from "../kit/Editorial2DArts";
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
import { Bespoke2DStage, type Bespoke2DLayer } from "../kit/Bespoke2DStage";
import {
  AiVectorStageShot,
  ClothespinWireShot,
  CollectorCard3DShot,
  CurtainSplitShot,
  DynamicCaptionBar,
  DynamicOutroShot,
  GallerySpotlightShot,
  GalleryWallGridShot,
  HaloSilhouetteShot,
  LoupeRevealShot,
  OrnateFrameSlashShot,
  RetroCrtTvShot,
  RibbonCutoutShot,
  SelectionBoxShot,
  resolveDesignSystem,
  type AIDesignSystem,
  type AIVectorShape,
} from "../kit/DynamicCanvasEngine";
import {
  CautionSlamShot,
  ChatBubbleZoomShot,
  ClapperFilmstripShot,
  EchoWallShot,
  NeonPillGridShot,
  PlaylistCardShot,
  SocialPostCardShot,
  SparklePopShot,
  StepChecklistShot,
  TypingNotesShot,
} from "../kit/ProMotionShots";
import {
  DualVideoSplitShot,
  FormatBrandOutro,
  KineticMarqueeShot,
  PhoneNotificationShot,
  PolaroidStackShot,
  QuoteSpotlightShot,
} from "../kit/FormatShots";
import {
  resolveDynamicTheme,
  type AnimStyleId,
  type CustomStoryPalette,
  type FormatArchetypeId,
  type StyleTheme,
} from "../kit/styles";
import { ensureVividAccent, inkOnColor } from "../utils/colorGuard";

function detectMediaKind(file?: string, fallback?: "video" | "image"): "video" | "image" {
  const f = (file || "").toLowerCase();
  if (f.endsWith(".mp4") || f.endsWith(".webm") || f.endsWith(".mov")) return "video";
  if (f.endsWith(".jpg") || f.endsWith(".jpeg") || f.endsWith(".png") || f.endsWith(".webp")) return "image";
  return fallback || "image";
}


export type StudioShotType =
  | "sticker_hook"
  | "stat_slam"
  | "media_card"
  | "full_broll"
  | "media_mosaic"
  | "route_map"
  | "bar_compare"
  | "growth_curve"
  | "balance_scale"
  | "magnifier_scan"
  | "shield_filter"
  | "compare_cards"
  | "doc_highlight"
  | "split_impact"
  | "browser_compare"
  | "timeline_steps"
  | "dual_video_split"
  | "polaroid_stack"
  | "phone_notification"
  | "quote_spotlight"
  | "kinetic_marquee"
  | "bespoke_2d"
  | "caution_slam"
  | "playlist_card"
  | "neon_pill_grid"
  | "chat_bubble_zoom"
  | "typing_notes"
  | "step_checklist"
  | "sparkle_pop"
  | "echo_wall"
  | "social_post_card"
  | "clapper_filmstrip"
  | "gallery_spotlight"
  | "loupe_reveal"
  | "selection_box_kinetic"
  | "clothespin_wire"
  | "retro_crt_tv"
  | "collector_card_3d"
  | "curtain_split_reveal"
  | "ribbon_cutout_hero"
  | "halo_silhouette"
  | "ornate_frame_slash"
  | "gallery_wall_grid"
  | "ai_vector_stage"
  | "bot_card"
  | "brand_outro";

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
  // Media slots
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
  // 2D Art payloads
  route_title?: string;
  nodes?: RouteNode[];
  bars?: BarCompareItem[];
  points?: CurvePoint[];
  left_label?: string;
  right_label?: string;
  left_body?: string;
  right_body?: string;
  clue?: string;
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
  // V17 FormatShot fields
  top_label?: string;
  bottom_label?: string;
  center_badge?: string;
  caption_1?: string;
  caption_2?: string;
  app_name?: string;
  bubble_text?: string;
  // V21 AI-Designed Bespoke 2D Motion Graphics Scene Graph
  canvas_layers?: Bespoke2DLayer[];
  spoken_anchor?: string;
  // V26 ProMotionShots fields
  items?: string[];
  entity_name?: string;
  shot_mood?: string;
  // V27 Composable DynamicCanvasEngine fields
  tags?: string[];
  prop_kind?: string;
  prop_label?: string;
  shapes?: AIVectorShape[];
}

export interface MotionStudioProps {
  styleId: string;
  formatId?: FormatArchetypeId;
  animStyle?: AnimStyleId;
  customPalette?: CustomStoryPalette | null;
  designSystem?: AIDesignSystem | null;
  lang: "si" | "hi" | "en";
  fps: number;
  totalDurationSec: number;
  shots: StudioShot[];
  words: KitWord[];
  footer: string;
}

const StudioShotRenderer: React.FC<{
  shot: StudioShot;
  theme: StyleTheme;
  ds: Required<AIDesignSystem>;
  formatId?: FormatArchetypeId;
  lang: "si" | "hi" | "en";
  idx: number;
}> = ({ shot, theme, ds, formatId, lang, idx }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const isSi = lang === "si";
  const mode = shot.mode || (theme.preferDark ? (idx % 3 === 1 ? "light" : "dark") : idx % 2 === 1 ? "dark" : "light");
  const isDark = mode === "dark";
  const fg = isDark ? theme.inkDark : theme.inkLight;
  const acc = ensureVividAccent(theme.accent);
  const accInk = inkOnColor(acc);
  const sp = spring({ frame, fps, config: { damping: 12, stiffness: 300, mass: 0.44 } });

  const camScale =
    idx % 2 === 0
      ? interpolate(frame, [0, Math.max(1, durationInFrames)], [1.0, 1.055], { extrapolateRight: "clamp" })
      : interpolate(frame, [0, Math.max(1, durationInFrames)], [1.055, 1.0], { extrapolateRight: "clamp" });

  // 00. V27 ZERO-TEMPLATE COMPOSABLE DESIGN ENGINE SHOTS (100% dynamically skinned by AI `ds`!)
  if (shot.type === "gallery_spotlight") {
    return <GallerySpotlightShot headline={shot.headline || ""} subtext={shot.subtext} tags={shot.tags || shot.items} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} ds={ds} lang={lang} />;
  }
  if (shot.type === "loupe_reveal") {
    return <LoupeRevealShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} ds={ds} lang={lang} />;
  }
  if (shot.type === "selection_box_kinetic") {
    return <SelectionBoxShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} ds={ds} lang={lang} />;
  }
  if (shot.type === "clothespin_wire") {
    return <ClothespinWireShot badge={shot.badge} headline={shot.headline || ""} items={shot.items} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} ds={ds} lang={lang} />;
  }
  if (shot.type === "retro_crt_tv") {
    return <RetroCrtTvShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} ds={ds} lang={lang} />;
  }
  if (shot.type === "collector_card_3d") {
    return <CollectorCard3DShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} ds={ds} lang={lang} />;
  }
  if (shot.type === "curtain_split_reveal") {
    return <CurtainSplitShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} ds={ds} lang={lang} />;
  }
  if (shot.type === "ribbon_cutout_hero") {
    return <RibbonCutoutShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} ds={ds} lang={lang} />;
  }
  if (shot.type === "halo_silhouette") {
    return <HaloSilhouetteShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} ds={ds} lang={lang} />;
  }
  if (shot.type === "ornate_frame_slash") {
    return <OrnateFrameSlashShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} ds={ds} lang={lang} />;
  }
  if (shot.type === "gallery_wall_grid") {
    return <GalleryWallGridShot headline={shot.headline || ""} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} mediaFile2={shot.media_file_2} mediaType2={detectMediaKind(shot.media_file_2, shot.media_type_2)} mediaFile3={shot.media_file_3} mediaType3={detectMediaKind(shot.media_file_3, shot.media_type_3)} ds={ds} lang={lang} />;
  }
  if (shot.type === "ai_vector_stage") {
    return <AiVectorStageShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} propKind={shot.prop_kind} label={shot.prop_label} shapes={shot.shapes} ds={ds} lang={lang} />;
  }
  if (shot.type === "brand_outro") {
    return <DynamicOutroShot outroPill={shot.outro_pill} outroHandle={shot.outro_handle} outroSub={shot.outro_sub} ds={ds} lang={lang} />;
  }

  // 0. V26 AFTER-EFFECTS PRO MOTION GRAPHICS SHOTS (Full-bleed dynamic scenes!)
  if (shot.type === "caution_slam") {
    return <CautionSlamShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} bgWord={shot.bg_word} theme={theme} lang={lang} />;
  }
  if (shot.type === "playlist_card") {
    return <PlaylistCardShot badge={shot.badge} headline={shot.headline || ""} items={shot.items} theme={theme} lang={lang} />;
  }
  if (shot.type === "neon_pill_grid") {
    return <NeonPillGridShot headline={shot.headline || ""} items={shot.items} theme={theme} lang={lang} />;
  }
  if (shot.type === "chat_bubble_zoom") {
    return <ChatBubbleZoomShot appName={shot.app_name || shot.badge} headline={shot.headline || shot.bubble_text || ""} subtext={shot.subtext} theme={theme} lang={lang} />;
  }
  if (shot.type === "typing_notes") {
    return <TypingNotesShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} theme={theme} lang={lang} />;
  }
  if (shot.type === "step_checklist") {
    return <StepChecklistShot badge={shot.badge} headline={shot.headline} items={shot.items} theme={theme} lang={lang} />;
  }
  if (shot.type === "sparkle_pop") {
    return <SparklePopShot headline={shot.headline || ""} subtext={shot.subtext} theme={theme} lang={lang} />;
  }
  if (shot.type === "echo_wall") {
    return <EchoWallShot headline={shot.headline || ""} highlight={shot.highlight} theme={theme} lang={lang} />;
  }
  if (shot.type === "social_post_card") {
    return <SocialPostCardShot badge={shot.badge} headline={shot.headline || ""} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} theme={theme} lang={lang} />;
  }
  if (shot.type === "clapper_filmstrip") {
    return <ClapperFilmstripShot badge={shot.badge} headline={shot.headline || ""} subtext={shot.subtext} mediaFile={shot.media_file} mediaType={detectMediaKind(shot.media_file, shot.media_type)} mediaFile2={shot.media_file_2} mediaType2={detectMediaKind(shot.media_file_2, shot.media_type_2)} theme={theme} lang={lang} />;
  }

  // 1. FULL-BLEED CINEMA B-ROLL
  if (shot.type === "full_broll") {
    return (
      <AbsoluteFill>
        <FullBleedBroll file={shot.media_file} kind={detectMediaKind(shot.media_file, shot.media_type || "video")} darkness={0.48} seed={idx} />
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

  // 1B. DUAL 50/50 TOP-BOTTOM SPLIT VIDEO / PHOTO SCREEN (Full edge-to-edge!)
  if (shot.type === "dual_video_split") {
    return (
      <DualVideoSplitShot
        topFile={shot.media_file}
        topKind={detectMediaKind(shot.media_file, shot.media_type || "video")}
        topLabel={shot.top_label || shot.left_label || shot.headline}
        bottomFile={shot.media_file_2 || shot.media_file}
        bottomKind={detectMediaKind(shot.media_file_2 || shot.media_file, shot.media_type_2 || shot.media_type)}
        bottomLabel={shot.bottom_label || shot.right_label || shot.subtext}
        centerBadge={shot.center_badge || shot.badge || "VS"}
        theme={theme}
        lang={lang}
      />
    );
  }

  // 1C. HIGH-ENERGY SWISS KINETIC MARQUEE SLAM
  if (shot.type === "kinetic_marquee") {
    return (
      <AbsoluteFill>
        <StageSurface theme={theme} mode={mode} bgWord="" />
        <KineticMarqueeShot
          bgWord={shot.bg_word || "STORY"}
          badge={shot.badge}
          headline={shot.headline || ""}
          highlight={shot.highlight}
          subtext={shot.subtext}
          theme={theme}
          isDark={isDark}
          lang={lang}
        />
      </AbsoluteFill>
    );
  }

  // 2. 50/50 SPLIT IMPACT
  if (shot.type === "split_impact") {
    return (
      <AbsoluteFill>
        <SplitImpactBg leftColor={acc} rightColor={theme.lightBg} />
        <AbsoluteFill style={{ padding: "180px 56px 320px", justifyContent: "center", alignItems: "center", transform: `scale(${camScale})` }}>
          <StickerSlam text={shot.headline || "KEY TWIST"} subtext={shot.subtext} bg="#111317" fg={acc} subBg="#FFFFFF" subFg="#111317" lang={lang} />
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }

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
            <StickerSlam text={shot.headline || ""} subtext={shot.subtext} bg={idx === 0 ? theme.danger : "#111317"} fg={idx === 0 ? "#FFFFFF" : acc} subBg={acc} subFg={accInk} lang={lang} />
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

        {/* 5. FRAMED MEDIA CARD */}
        {shot.type === "media_card" && (
          <TactileCard
            tilt={(idx % 2 === 0 ? -1.2 : 1.1) * theme.tiltScale}
            bg={isDark ? "#121A2B" : "#FFFFFF"}
            borderColor={isDark ? "rgba(255,255,255,0.18)" : "#111317"}
            shadowColor={idx % 2 === 0 ? acc : theme.danger}
            shadowOffset={theme.shadowOffset}
            radius={theme.cardRadius}
            padding="24px 24px"
          >
            <FramedMedia file={shot.media_file} kind={detectMediaKind(shot.media_file, shot.media_type)} height={490} badge={shot.badge} accent={acc} />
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

        {/* 6. 3-PANEL MEDIA MOSAIC */}
        {shot.type === "media_mosaic" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22 }}>
            {shot.headline && <KineticWords text={shot.headline} highlight={shot.highlight} size={isSi ? 50 : 56} color={fg} hlBg={acc} hlFg={accInk} lang={lang} />}
            <div style={{ display: "grid", gridTemplateColumns: "1.15fr 0.85fr", gap: 18, width: "100%" }}>
              <div style={{ transform: `rotate(${-1.1 * theme.tiltScale}deg)` }}>
                <FramedMedia file={shot.media_file} kind={detectMediaKind(shot.media_file, shot.media_type || "video")} height={540} badge={shot.badge || "LIVE"} accent={acc} />
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 18, transform: `rotate(${1.0 * theme.tiltScale}deg)` }}>
                <FramedMedia file={shot.media_file_2 || shot.media_file} kind={detectMediaKind(shot.media_file_2 || shot.media_file, shot.media_type_2 || shot.media_type)} height={261} accent={theme.accent2} />
                <FramedMedia file={shot.media_file_3 || shot.media_file_2 || shot.media_file} kind={detectMediaKind(shot.media_file_3 || shot.media_file_2 || shot.media_file, shot.media_type_3 || shot.media_type_2 || shot.media_type)} height={261} accent={theme.danger} />
              </div>
            </div>
          </div>
        )}

        {/* 7-13. SEVEN BESPOKE 2D ANIMATED EDITORIAL GRAPHICS! */}
        {shot.type === "route_map" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22 }}>
            {shot.headline && <KineticWords text={shot.headline} highlight={shot.highlight} size={isSi ? 50 : 56} color={fg} hlBg={acc} hlFg={accInk} lang={lang} />}
            <RouteMap2D title={shot.route_title || shot.badge} nodes={shot.nodes || [{ label: "START", tone: "neutral" }, { label: "SHIFT", tone: "accent" }, { label: "IMPACT", tone: "danger" }]} theme={theme} isDark={isDark} />
          </div>
        )}

        {shot.type === "bar_compare" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22 }}>
            {shot.headline && <KineticWords text={shot.headline} highlight={shot.highlight} size={isSi ? 50 : 56} color={fg} hlBg={acc} hlFg={accInk} lang={lang} />}
            <BarCompare2D title={shot.badge || "BY THE NUMBERS"} bars={shot.bars || []} theme={theme} isDark={isDark} lang={lang} />
          </div>
        )}

        {shot.type === "growth_curve" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22 }}>
            {shot.headline && <KineticWords text={shot.headline} highlight={shot.highlight} size={isSi ? 50 : 56} color={fg} hlBg={acc} hlFg={accInk} lang={lang} />}
            <GrowthCurve2D title={shot.badge || "THE CURVE"} points={shot.points || []} theme={theme} isDark={isDark} />
          </div>
        )}

        {shot.type === "balance_scale" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22 }}>
            {shot.headline && <KineticWords text={shot.headline} highlight={shot.highlight} size={isSi ? 50 : 56} color={fg} hlBg={acc} hlFg={accInk} lang={lang} />}
            <BalanceScale2D title={shot.badge || "THE BALANCE"} leftLabel={shot.left_label || "ILLUSION"} rightLabel={shot.right_label || "REAL SKILL"} theme={theme} isDark={isDark} />
          </div>
        )}

        {shot.type === "magnifier_scan" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22 }}>
            {shot.headline && <KineticWords text={shot.headline} highlight={shot.highlight} size={isSi ? 50 : 56} color={fg} hlBg={acc} hlFg={accInk} lang={lang} />}
            <MagnifierScan2D header={shot.doc_header || shot.badge || "KEY CLUE"} clue={shot.clue || shot.doc_highlight || shot.subtext || "HIDDEN DETAIL"} theme={theme} />
          </div>
        )}

        {shot.type === "shield_filter" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22 }}>
            <KineticWords
              text={shot.headline || (isSi ? "GIGNILO වැඩ කරන විදිහ" : "How GIGNILO Protects You")}
              highlight={shot.highlight || "GIGNILO"}
              size={isSi ? 50 : 56}
              color={fg}
              hlBg={acc}
              hlFg={accInk}
              lang={lang}
            />
            <ShieldFilter2D title={shot.badge || "GIGNILO • FREE JOB NETWORK"} theme={theme} lang={lang} />
          </div>
        )}

        {shot.type === "compare_cards" && (
          <div style={{ width: "100%", display: "flex", flexDirection: "column", gap: 22 }}>
            {shot.headline && <KineticWords text={shot.headline} highlight={shot.highlight} size={isSi ? 48 : 54} color={fg} hlBg={acc} hlFg={accInk} lang={lang} />}
            <CompareCards2D
              leftTitle={shot.left_label || "TRAP"}
              leftBody={shot.left_body || shot.bad_body || ""}
              rightTitle={shot.right_label || "REALITY"}
              rightBody={shot.right_body || shot.good_body || ""}
              theme={theme}
              isDark={isDark}
              lang={lang}
            />
          </div>
        )}

        {/* 14. ARCHIVAL DOCUMENT HIGHLIGHT */}
        {shot.type === "doc_highlight" && (
          <TactileCard tilt={-1.2 * theme.tiltScale} bg="#FFFDF8" borderColor="#111317" shadowColor={acc} shadowOffset={theme.shadowOffset || 8} radius={theme.cardRadius} padding="36px 34px">
            <div style={{ fontFamily: KIT_FONT_UI, fontSize: 24, fontWeight: 900, color: theme.danger, marginBottom: 16, letterSpacing: 1.4 }}>
              {shot.doc_header || shot.badge || "PRIMARY ARCHIVE"}
            </div>
            {shot.media_file && (
              <div style={{ marginBottom: 22 }}>
                <FramedMedia file={shot.media_file} kind={detectMediaKind(shot.media_file, shot.media_type)} height={280} accent={acc} />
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

        {/* 15. FAKE vs OFFICIAL BROWSER URL CHECK */}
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

        {/* 16. STAGGERED GLOWING TIMELINE STEPS */}
        {shot.type === "timeline_steps" && (
          <TactileCard tilt={0} bg={isDark ? "#121A2B" : "#FFFFFF"} borderColor={isDark ? "rgba(255,255,255,0.16)" : "#111317"} shadowColor={theme.accent2} shadowOffset={theme.shadowOffset} radius={theme.cardRadius} padding="36px 32px">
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

        {/* 17. CRYSTAL-CLEAR GIGNILO ECOSYSTEM CARD (ZERO "skill ප්‍රශ්න"!) */}
        {shot.type === "bot_card" && (
          <TelegramCard
            handle={shot.bot_handle || "GIGNILO • @GigniloBot"}
            subtitle={shot.bot_sub || "Free Scam-Screened Job Network"}
            feature1Title={shot.f1_title || "JOBS • TASKS • GIGS • BOUNTIES"}
            feature1Body={shot.f1_body || (isSi ? "දිනපතා scam-screen කරපු remote jobs, local jobs, gigs සහ bounties" : "Daily scam-screened remote jobs, freelance gigs & bounties")}
            feature2Title={shot.f2_title || "@GIGNILOBOT • PERSONAL ALERTS & SCAM CHECK"}
            feature2Body={shot.f2_body || (isSi ? "ඔයාට ගැළපෙන job alerts සහ සැක offer නොමිලේ Scam Check කරගන්න" : "Personal job alerts matched to you + Free Scam Check on any offer")}
            accent={acc}
            lang={lang}
          />
        )}

        {/* 17B. POLAROID EVIDENCE STACK */}
        {shot.type === "polaroid_stack" && (
          <PolaroidStackShot
            headline={shot.headline}
            highlight={shot.highlight}
            file1={shot.media_file}
            kind1={detectMediaKind(shot.media_file, shot.media_type)}
            caption1={shot.caption_1 || shot.badge}
            file2={shot.media_file_2}
            kind2={detectMediaKind(shot.media_file_2, shot.media_type_2)}
            caption2={shot.caption_2 || shot.subtext}
            theme={theme}
            isDark={isDark}
            lang={lang}
          />
        )}

        {/* 17C. SLEEK SMARTPHONE NOTIFICATION ALERT */}
        {shot.type === "phone_notification" && (
          <PhoneNotificationShot
            appName={shot.app_name || "GIGNILO"}
            badge={shot.badge || "ALERT"}
            title={shot.headline}
            body={shot.subtext}
            bubbleText={shot.bubble_text}
            theme={theme}
            lang={lang}
          />
        )}

        {/* 17D. EDITORIAL MAGAZINE PULL-QUOTE SPOTLIGHT */}
        {shot.type === "quote_spotlight" && (
          <QuoteSpotlightShot
            badge={shot.badge}
            headline={shot.headline || ""}
            highlight={shot.highlight}
            subtext={shot.subtext}
            theme={theme}
            isDark={isDark}
            lang={lang}
          />
        )}

        {/* 17E. V21 AI-DESIGNED BESPOKE 2D MOTION GRAPHICS SCENE */}
        {shot.type === "bespoke_2d" && (
          <Bespoke2DStage
            config={{
              badge: shot.badge,
              headline: shot.headline,
              highlight: shot.highlight,
              subtext: shot.subtext,
              layers: shot.canvas_layers,
            }}
            theme={theme}
            isDark={isDark}
            lang={lang}
          />
        )}

        {/* 18. FORMAT-AWARE MULTI-STYLE BRAND OUTRO */}
        {shot.type === "brand_outro" && (
          <FormatBrandOutro
            formatId={formatId}
            outroPill={shot.outro_pill}
            outroHandle={shot.outro_handle}
            outroSub={shot.outro_sub}
            theme={theme}
            isDark={isDark}
            lang={lang}
          />
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const MotionStudioEpisode: React.FC<MotionStudioProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const theme = resolveDynamicTheme(props.styleId, props.formatId, props.customPalette);
  const ds = resolveDesignSystem(props.designSystem, theme);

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
      : start + Math.max(36, Math.round(shot.duration_s * fps));
    const dur = Math.max(26, end - start); // Snappy V26 After-Effects fast cuts (min 0.87s)!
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
        const holdUnder = isLast ? dur : dur + 8;
        return (
          <Sequence key={shot.id || idx} from={start} durationInFrames={holdUnder}>
            <CutTransition type={idx === 0 ? "hard" : shot.transition || "whip-left"}>
              <StudioShotRenderer shot={shot} theme={theme} ds={ds} formatId={props.formatId} lang={props.lang} idx={idx} />
            </CutTransition>
          </Sequence>
        );
      })}

      <DynamicCaptionBar words={props.words} lang={props.lang} ds={ds} />
      {showFooter && props.footer && (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: 52,
            textAlign: "center",
            fontFamily: KIT_FONT_UI,
            fontSize: 21,
            fontWeight: 700,
            color: "rgba(255,255,255,0.72)",
            textShadow: "0 2px 10px rgba(0,0,0,0.85)",
            pointerEvents: "none",
            zIndex: 45,
          }}
        >
          {props.footer}
        </div>
      )}
    </AbsoluteFill>
  );
};
