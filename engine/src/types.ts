export type FontMood = "impact" | "editorial" | "brush" | "modern";

export interface StyleDNA {
  schema: string;
  id: string;
  name: string;
  archetype?: string;
  palette: {
    bg: [string, string];      // [lightCanvas, darkCanvas]
    fg: [string, string];      // [inkOnLight, inkOnDark]
    accent: [string, string];  // [primaryAccent, secondaryAccent]
    roles: { highlight: string; danger: string };
  };
  surface: { type: string; grid: { kind: string; step_px: number; opacity: number } };
}

export type SceneType =
  | "mm-hero-frame"
  | "mm-editorial-cutout"
  | "mm-split-compare"
  | "mm-2d-art-feature"
  | "mm-stat-card"
  | "mm-timeline-ios"
  | "mm-domain-forensic"
  | "mm-phone-telegram"
  | "mm-channels-hub"
  | "mm-search-cta";

export type TransitionType = "whip-left" | "whip-up" | "zoom-punch" | "flash-cut" | "diagonal-wipe" | "hard-cut";

export interface BarItem {
  label: string;
  value: number;
  display?: string;
  highlight?: boolean;
}

export interface TimelineStep {
  title: string;
  sub?: string;
}

export interface ChannelItem {
  icon: "lk" | "in" | "globe" | "bot" | "shield";
  tag: string;
  name: string;
  desc: string;
}

export interface FactoryScene {
  id: string;
  act?: number;
  weight?: number;
  type: SceneType;
  mode?: "light" | "dark";
  font_mood?: FontMood;
  transition?: TransitionType;
  sfx?: "boom" | "whoosh" | "pop" | "click" | "none";
  duration_s: number;
  // Curated Framed Media (placed inside sleek cards — NEVER raw full-bleed wallpaper!)
  media_query?: string;
  media_kind?: "video" | "photo" | "wiki";
  media_file?: string;
  media_type?: "video" | "image";
  media_query_2?: string;
  media_file_2?: string;
  media_type_2?: "video" | "image";
  frame_badge?: string;
  // Bespoke 2D Vector Art ID
  art_id?: "subsea_cable" | "satellite_vs_ocean" | "global_fiber_map" | "scam_shield_art";
  // Editorial Copy
  kicker?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  source_credit?: string;
  // Split compare
  top_label?: string;
  top_text?: string;
  bottom_label?: string;
  bottom_text?: string;
  // Stat / Bars
  stat_value?: string;
  stat_label?: string;
  bars?: BarItem[];
  // Timeline
  steps?: TimelineStep[];
  // Domain forensic
  bad_url?: string;
  bad_note?: string;
  good_url?: string;
  good_note?: string;
  // Phone Telegram
  notif_app?: string;
  notif_badge?: string;
  notif_title?: string;
  notif_body?: string;
  bubble_text?: string;
  // Channels & CTA
  channels?: ChannelItem[];
  search_query?: string;
  cta_sub?: string;
}

export interface AlignedWord {
  disp: string;
  act?: number;
  start: number;
  end: number;
}

export interface FactoryProps {
  lang: "en" | "si" | "hi";
  regionCode: "LK" | "IN" | "GLOBAL";
  fps: number;
  totalDurationSec: number;
  seed?: number;
  footer: string;
  dna: StyleDNA;
  scenes: FactoryScene[];
  words: AlignedWord[];
}
