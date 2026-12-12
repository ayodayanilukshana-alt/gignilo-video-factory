import type { Art2DId, DynamicArtData } from "./components/EditorialArt2D";

export type FontMood = "impact" | "editorial" | "poster" | "modern";
export type TextScale = "massive" | "large" | "medium";

export interface StyleDNA {
  schema: string;
  id: string;
  name: string;
  archetype?: string;
  palette: {
    bg: [string, string];
    fg: [string, string];
    accent: [string, string];
    roles: { highlight: string; danger: string };
  };
  surface: { type: string; grid: { kind: string; step_px: number; opacity: number } };
}

export type SceneType =
  | "dc-hook-burst"
  | "dc-full-broll-cut"
  | "dc-doc-cutout"
  | "dc-kinetic-slam"     // NEW! Multi-scale fast kinetic typography slam (small setup -> GIANT bouncing hero word!)
  | "dc-media-collage"    // NEW! 2-3 Floating overlapping framed real video/photo cards + kinetic badge!
  | "dc-giant-type"
  | "dc-cinema-window"
  | "dc-split-clash"
  | "dc-red-circle"
  | "dc-caution-slam"
  | "dc-stat-slam"
  | "dc-timeline-glow"
  | "dc-2d-diagram"
  | "dc-domain-scan"
  | "dc-phone-3d"
  | "dc-channels-hub"
  | "dc-search-cta";

export type TransitionType = "whip-left" | "whip-right" | "whip-up" | "whip-down" | "zoom-punch" | "zoom-out" | "flash-cut" | "diagonal-wipe" | "hard-cut";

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
  icon: "lk" | "in" | "globe" | "bot" | "whatsapp" | "shield";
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
  text_scale?: TextScale;
  bg_word?: string;
  font_mood?: FontMood;
  transition?: TransitionType;
  sfx?: "boom" | "whoosh" | "pop" | "click" | "none";
  start_s?: number;
  end_s?: number;
  duration_s: number;
  media_query?: string;
  media_kind?: "video" | "photo";
  media_file?: string;
  media_type?: "video" | "image";
  media_query_2?: string;
  media_file_2?: string;
  media_type_2?: "video" | "image";
  media_query_3?: string;
  media_file_3?: string;
  media_type_3?: "video" | "image";
  frame_badge?: string;
  art_id?: Art2DId;
  art_data?: DynamicArtData;
  use_source_image?: boolean;
  kicker?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  source_credit?: string;
  top_label?: string;
  top_text?: string;
  bottom_label?: string;
  bottom_text?: string;
  stat_value?: string;
  stat_label?: string;
  bars?: BarItem[];
  steps?: TimelineStep[];
  bad_url?: string;
  bad_note?: string;
  good_url?: string;
  good_note?: string;
  notif_app?: string;
  notif_badge?: string;
  notif_title?: string;
  notif_body?: string;
  bubble_text?: string;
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
