export interface StyleDNA {
  schema: string;
  id: string;
  name: string;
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
  | "hook-type"
  | "stat-hero"
  | "map-route"
  | "chart-bar"
  | "timeline"
  | "domain-compare"
  | "quote-card"
  | "comparison-split"
  | "logo-wall"
  | "telegram-card"
  | "checklist"
  | "outro-brand";

export type TransitionType = "mask-wipe" | "slide-push" | "zoom-through" | "card-flip" | "hard-cut";

export interface ChartBarItem {
  label: string;
  value: number;
  display?: string;
  highlight?: boolean;
}

export interface TimelineStep {
  year: string;
  title: string;
  detail?: string;
  active?: boolean;
}

export interface LogoTile {
  name: string;
  tag: string;
  color?: string;
}

export interface FactoryScene {
  id: string;
  type: SceneType;
  mode?: "light" | "dark";
  transition?: TransitionType;
  duration_s: number;
  kicker?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  source_credit?: string;
  // stat-hero
  stat_value?: string;
  stat_num?: number;
  stat_prefix?: string;
  stat_suffix?: string;
  stat_label?: string;
  // map-route
  nodes?: string[];
  route_badge?: string;
  // chart-bar
  bars?: ChartBarItem[];
  // timeline
  steps?: TimelineStep[];
  // domain-compare
  bad_url?: string;
  bad_note?: string;
  good_url?: string;
  good_note?: string;
  // comparison-split
  top_label?: string;
  top_text?: string;
  bottom_label?: string;
  bottom_text?: string;
  // logo-wall
  logos?: LogoTile[];
  // telegram-card
  job_title?: string;
  company?: string;
  pay?: string;
  skill_tag?: string;
  // checklist
  items?: string[];
  // outro
  handle?: string;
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
  footer: string;
  dna: StyleDNA;
  scenes: FactoryScene[];
  words: AlignedWord[];
}
