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

export interface FactoryScene {
  id: string;
  type: "hook-type" | "stat-hero" | "comparison-split" | "telegram-card" | "checklist" | "outro-brand";
  mode?: "light" | "dark";
  duration_s: number;
  kicker?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  stat_value?: string;
  stat_label?: string;
  top_label?: string;
  top_text?: string;
  bottom_label?: string;
  bottom_text?: string;
  job_title?: string;
  company?: string;
  pay?: string;
  items?: string[];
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
