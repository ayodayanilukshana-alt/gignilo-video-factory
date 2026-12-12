export interface StyleDNA {
  schema: string;
  id: string;
  name: string;
  archetype?: "broll_documentary" | "editorial_split" | "kinetic_type" | "dark_tech";
  palette: {
    bg: [string, string];
    fg: [string, string];
    accent: string[];
    roles: { highlight: string; danger: string };
  };
  surface: {
    type: string;
    grain: number;
    grid: { kind: string; step_px: number; opacity: number };
    vignette: number;
  };
  type: {
    display: { weight: number; tracking_em: number; line_height: number };
    scale: { hero: number; h1: number; h2: number; body: number; caption: number };
  };
  layout: {
    safe: { top: number; bottom: number; side: number };
    card: { radius: number; border_px: number };
  };
  motion: {
    easing: { enter: [number, number, number, number] };
    camera: { push_in_pct: number; drift_px: number };
  };
}

export type SceneType =
  | "broll-hook"
  | "broll-story"
  | "broll-stat"
  | "split-impact"
  | "sticker-alert"
  | "quote-card"
  | "chart-bar"
  | "map-route"
  | "domain-compare"
  | "telegram-card"
  | "channels-hub"
  | "outro-brand";

export type TransitionType = "whip-left" | "whip-up" | "zoom-punch" | "flash-cut" | "hard-cut";

export interface ChartBarItem {
  label: string;
  value: number;
  display?: string;
  highlight?: boolean;
}

export interface ChannelItem {
  tag: string;
  name: string;
  desc: string;
}

export interface FactoryScene {
  id: string;
  type: SceneType;
  mode?: "light" | "dark" | "alert";
  transition?: TransitionType;
  duration_s: number;
  corner_top?: string;
  corner_bottom?: string;
  // Real B-Roll media fields (auto-populated by factory/media.py)
  visual_query?: string;
  media_hint?: "video" | "photo" | "nasa";
  media_file?: string;
  media_type?: "video" | "image";
  // Editorial text fields
  kicker?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  stamp_text?: string;
  source_credit?: string;
  // stat
  stat_num?: number;
  stat_value?: string;
  stat_prefix?: string;
  stat_suffix?: string;
  stat_label?: string;
  // map / chart
  nodes?: string[];
  route_badge?: string;
  bars?: ChartBarItem[];
  // domain compare
  bad_url?: string;
  bad_note?: string;
  good_url?: string;
  good_note?: string;
  // job card
  job_title?: string;
  company?: string;
  pay?: string;
  skill_tag?: string;
  // channels hub (explains WHAT GIGNILO IS + Channels + Bot!)
  channels?: ChannelItem[];
  // outro
  handle?: string;
  channels_note?: string;
}

export interface AlignedWord {
  disp: string;
  start: number;
  end: number;
}

export interface FactoryProps {
  lang: "en" | "si" | "hi";
  regionCode: "LK" | "IN" | "GLOBAL";
  fps: number;
  totalDurationSec: number;
  showBottomCaptions?: boolean;
  footer: string;
  dna: StyleDNA;
  scenes: FactoryScene[];
  words: AlignedWord[];
}
