export type LayoutId = "L1" | "L2" | "L3" | "L4";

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
  surface?: { type?: string };
}

export interface ProofCardData {
  kind: "document_highlight" | "myth_reality" | "phone_ui" | "number_reveal" | "checklist" | "end_card";
  // document_highlight
  doc_header?: string;
  doc_excerpt?: string;
  doc_highlight?: string;
  // myth_reality (ONLY place X / check is ever allowed!)
  myth?: string;
  reality?: string;
  // phone_ui (Real GIGNILO UX: Onboarding + Free Scam Check Button + Channels!)
  app_name?: string;
  msg_title?: string;
  msg_body?: string;
  action_pill?: string;
  // number_reveal
  hero_number?: string;
  hero_label?: string;
  // checklist
  items?: string[];
  // end_card
  bot_handle?: string;
  channels_line?: string;
  cta_benefit?: string;
}

export interface FactoryScene {
  id: string;
  act?: number;
  weight?: number;
  layout: LayoutId;
  mode?: "light" | "dark";
  transition?: "hard-cut" | "slide-left" | "slide-up";
  sfx?: "boom" | "whoosh" | "pop" | "click" | "none";
  start_s?: number;
  end_s?: number;
  duration_s: number;
  // Media (real archival photos or screened video clips ONLY!)
  media_query?: string;
  media_kind?: "video" | "photo";
  use_source_image?: boolean;
  media_file?: string;
  media_type?: "video" | "image";
  // Editorial typography (Strictly 48..168px scale!)
  badge?: string;
  headline?: string;
  highlight?: string;
  subtext?: string;
  // Structured L4 card
  card?: ProofCardData | null;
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
