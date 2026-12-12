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
  surface: { type: string; grain: number; grid: { kind: string; step_px: number; opacity: number }; vignette: number };
  type: { display: { weight: number; tracking_em: number; line_height: number }; scale: { hero: number; h1: number; h2: number; body: number; caption: number } };
  layout: { safe: { top: number; bottom: number; side: number }; card: { radius: number; border_px: number } };
  motion: { easing: { enter: [number, number, number, number] }; camera: { push_in_pct: number; drift_px: number } };
}

export type SceneType =
  | "cinema-hook"      // Full-bleed live HD video + massive masked headline + subtle camera shake
  | "broll-full"       // Full-bleed live HD video + dynamic editorial lower/mid impact graphic (ZERO empty void!)
  | "split-broll"      // DUAL live HD videos (Top vs Bottom) with neon kinetic divider badge!
  | "quake-map"        // Animated tactical dark ocean map + pulsing red shockwave rings + snapping fiber arcs!
  | "kinetic-burst"    // 1.3s ultra-fast kinetic typography punch over live dark video texture!
  | "video-card-3d"    // Blurred live video backdrop + crisp 3D floating foreground HD video card!
  | "video-mosaic-4"   // 2x2 4 live moving HD videos + floating bold title pill!
  | "stat-hud"         // Giant rolling stat + animated circular HUD ring over live video!
  | "bar-cinema"       // Animated data bars over dark cinema video + glowing progress tips!
  | "breaking-card"    // Documentary breaking-news ticker + live background footage!
  | "phone-3d-alert"   // 3D tilted iPhone over blurred live footage with popping Telegram alerts!
  | "domain-forensic"  // Animated laser-scan URL compare over dark footage!
  | "job-showcase"     // High-craft GIGNILO screened job card floating over live workspace video!
  | "channels-hub"     // Full-height rich GIGNILO Channels + @GigniloBot hub over animated motion mesh!
  | "search-cta";      // Floating glowing G tiles + animated glass Search Bar CTA over live motion backdrop!

export type TransitionType = "whip-left" | "whip-up" | "zoom-punch" | "flash-cut" | "hard-cut";

export interface ChartBarItem {
  label: string;
  value: number;
  display?: string;
  highlight?: boolean;
}

export interface ChannelItem {
  icon: "lk" | "in" | "globe" | "bot" | "shield";
  tag: string;
  name: string;
  desc: string;
}

export interface FactoryScene {
  id: string;
  type: SceneType;
  mode?: "light" | "dark" | "alert" | "brand";
  transition?: TransitionType;
  sfx?: "boom" | "whoosh" | "pop" | "click" | "none";
  duration_s: number;
  video_query?: string;
  video_query_2?: string;
  mosaic_queries?: string[];
  media_file?: string;
  media_file_2?: string;
  mosaic_files?: string[];
  // Content fields
  kicker?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  top_label?: string;
  bottom_label?: string;
  // Stat
  stat_num?: number;
  stat_value?: string;
  stat_suffix?: string;
  stat_label?: string;
  // Map / Chart
  nodes?: string[];
  bars?: ChartBarItem[];
  // Phone / Job
  notif_app?: string;
  notif_badge?: string;
  notif_title?: string;
  notif_body?: string;
  job_title?: string;
  company?: string;
  pay?: string;
  skill_tag?: string;
  // Domain
  bad_url?: string;
  bad_note?: string;
  good_url?: string;
  good_note?: string;
  // Channels & CTA
  channels?: ChannelItem[];
  search_query?: string;
  cta_sub?: string;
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
