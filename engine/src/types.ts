export interface StyleDNA {
  schema: string;
  id: string;
  name: string;
  archetype?: string;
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
  | "ae-cursor-box"       // Ref 1 (video_2): Dot-grid + dashed selection bounding box + animated mouse cursor!
  | "ae-video-card-3d"    // Ref 7 (video_8): Crisp minimalist canvas + floating 3D drop-shadow LIVE video card!
  | "ae-video-mosaic-4"   // Ref 7 (video_8): 2x2 rounded-corner live video mosaic zoom!
  | "ae-kinetic-flip"     // Ref 5 (video_6): High-contrast white/black instant flip + glowing circle spotlight!
  | "ae-notes-typing"     // Ref 2 (video_3): 3D tilted Apple Notes live typing with blinking yellow cursor!
  | "ae-phone-3d-notif"   // Ref 2 (video_3) & Ref 1: 3D tilted smartphone with live Telegram/iOS notification pop!
  | "ae-hanging-polaroids"// Ref 6 (video_7): Clothespins + 3 swinging Polaroid cards on a wire!
  | "ae-masked-stat"      // Ref 2 (video_3): Dark cinema matte + giant rolling stat over live video!
  | "ae-bar-minimal"      // Swiss minimalist animated data bars (zero clunky borders!)
  | "ae-domain-bar"       // Sleek Safari URL comparison (scam vs official) with animated strike-through
  | "ae-channels-grid"    // Clean vector-icon GIGNILO Telegram Channels + Bot explainer card!
  | "ae-search-cta";      // Ref 3 (video_4): Floating glowing UI tiles + animated glass Search Bar CTA!

export type TransitionType = "whip-left" | "whip-up" | "zoom-punch" | "flash-cut" | "hard-cut";

export interface ChartBarItem {
  label: string;
  value: number;
  display?: string;
  highlight?: boolean;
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
  type: SceneType;
  mode?: "light" | "dark" | "brand";
  transition?: TransitionType;
  duration_s: number;
  // Video-only B-roll (NEVER static photos!)
  video_query?: string;
  mosaic_queries?: string[];
  media_file?: string;
  media_type?: "video";
  mosaic_files?: string[];
  // Editorial text
  kicker?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  // Stat
  stat_num?: number;
  stat_value?: string;
  stat_suffix?: string;
  stat_label?: string;
  // Notes typing
  note_title?: string;
  note_body?: string;
  // Phone 3D notification
  notif_app?: string;
  notif_title?: string;
  notif_body?: string;
  notif_badge?: string;
  // Hanging polaroids
  polaroids?: PolaroidItem[];
  // Bar minimal
  bars?: ChartBarItem[];
  // Domain bar
  bad_url?: string;
  bad_note?: string;
  good_url?: string;
  good_note?: string;
  // Channels hub
  channels?: ChannelItem[];
  // Search CTA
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
