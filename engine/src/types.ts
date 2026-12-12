export type FontMood = "impact" | "editorial" | "brush" | "modern";

export interface StyleDNA {
  schema: string;
  id: string;
  name: string;
  archetype?: string;
  font_mood?: FontMood;
  palette: {
    bg: [string, string];
    fg: [string, string];
    accent: string[];
    roles: { highlight: string; danger: string };
  };
  surface: { type: string; grain: number; grid: { kind: string; step_px: number; opacity: number }; vignette: number };
}

export type SceneType =
  | "ae-cursor-select"
  | "ae-kinetic-flip"
  | "ae-caution-3d"
  | "ae-neon-pills"
  | "ae-blue-timeline"
  | "ae-ripped-editorial"
  | "ae-red-circle-wall"
  | "ae-polaroid-wire"
  | "ae-black-rings"
  | "ae-purple-mosaic"
  | "ae-retro-tv"
  | "ae-ocean-cross-section"
  | "ae-phone-3d"
  | "ae-domain-scan"
  | "ae-channels-hub"
  | "ae-search-cta";

export type TransitionType = "whip-left" | "whip-up" | "zoom-punch" | "flash-cut" | "diagonal-wipe" | "hard-cut";

export interface TimelineStep {
  title: string;
  sub?: string;
}

export interface PolaroidItem {
  num: string;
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
  mode?: "light" | "dark" | "brand" | "alert";
  font_mood?: FontMood;
  transition?: TransitionType;
  sfx?: "boom" | "whoosh" | "pop" | "click" | "none";
  duration_s: number;
  kicker?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  source_credit?: string;
  pills?: string[];
  steps?: TimelineStep[];
  polaroids?: PolaroidItem[];
  stat_value?: string;
  stat_label?: string;
  notif_app?: string;
  notif_badge?: string;
  notif_title?: string;
  notif_body?: string;
  bubble_text?: string;
  bad_url?: string;
  bad_note?: string;
  good_url?: string;
  good_note?: string;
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
