export type StyleArchetypeId =
  | "tactile_editorial"
  | "cinema_documentary"
  | "swiss_kinetic"
  | "archival_dossier"
  | "dark_tech_3d"
  | "cursor_blueprint"
  | "royal_collage";

export type StyleCardPersonality =
  | "tactile"
  | "glass"
  | "swiss"
  | "archival"
  | "tech3d"
  | "blueprint"
  | "collage";

export interface StyleTheme {
  id: StyleArchetypeId;
  name: string;
  personality: StyleCardPersonality;
  defaultMode: "light" | "dark";
  lightBg: string;
  darkBg: string;
  alertBg: string;
  inkLight: string;
  inkDark: string;
  accent: string;
  accent2: string;
  danger: string;
  gridKind: "ruled" | "dot" | "none";
  gridStep: number;
  showViewfinder: boolean;
  cardRadius: number;
  shadowOffset: number;
  useSerifDisplay: boolean;
}

export const STYLE_THEMES: Record<StyleArchetypeId, StyleTheme> = {
  // 1. Warm paper grid + tilted hard-offset lime (#D4FF00) / crimson (#E11D48) sticker cards + 50/50 splits
  tactile_editorial: {
    id: "tactile_editorial",
    name: "Tactile Editorial (Paper & Lime)",
    personality: "tactile",
    defaultMode: "light",
    lightBg: "#F1EFEA",
    darkBg: "#0D131F",
    alertBg: "#F8E8EA",
    inkLight: "#111317",
    inkDark: "#F8FAFC",
    accent: "#D4FF00",
    accent2: "#2563EB",
    danger: "#E11D48",
    gridKind: "ruled",
    gridStep: 52,
    showViewfinder: true,
    cardRadius: 24,
    shadowOffset: 10,
    useSerifDisplay: false,
  },
  // 2. Deep obsidian (#080C14) + full-bleed dark-graded B-roll + frosted glass dossiers + warm amber gold (#F59E0B)
  cinema_documentary: {
    id: "cinema_documentary",
    name: "Cinema Documentary (Obsidian & Amber)",
    personality: "glass",
    defaultMode: "dark",
    lightBg: "#0E1420",
    darkBg: "#080C14",
    alertBg: "#1A0D12",
    inkLight: "#F8FAFC",
    inkDark: "#F8FAFC",
    accent: "#F59E0B",
    accent2: "#38BDF8",
    danger: "#EF4444",
    gridKind: "none",
    gridStep: 56,
    showViewfinder: true,
    cardRadius: 22,
    shadowOffset: 0,
    useSerifDisplay: false,
  },
  // 3. Ultra-crisp Pure White <-> Pitch Black instant flips + oversized bold Swiss type + electric cyan (#06B6D4) spotlights
  swiss_kinetic: {
    id: "swiss_kinetic",
    name: "Swiss Kinetic (Pure Contrast & Cyan)",
    personality: "swiss",
    defaultMode: "light",
    lightBg: "#FFFFFF",
    darkBg: "#06080C",
    alertBg: "#ECFEFF",
    inkLight: "#0A0D12",
    inkDark: "#FFFFFF",
    accent: "#06B6D4",
    accent2: "#14B8A6",
    danger: "#F43F5E",
    gridKind: "none",
    gridStep: 60,
    showViewfinder: false,
    cardRadius: 12,
    shadowOffset: 0,
    useSerifDisplay: false,
  },
  // 4. Warm vintage parchment (#EFE9DC) + torn paper strips + sweeping red scanner line + classic serif contrast
  archival_dossier: {
    id: "archival_dossier",
    name: "Archival Dossier (Parchment & Scanner)",
    personality: "archival",
    defaultMode: "light",
    lightBg: "#EFE9DC",
    darkBg: "#1C1814",
    alertBg: "#F5E4E0",
    inkLight: "#1A1614",
    inkDark: "#FAF6EE",
    accent: "#FACC15",
    accent2: "#0EA5E9",
    danger: "#DC2626",
    gridKind: "ruled",
    gridStep: 48,
    showViewfinder: true,
    cardRadius: 14,
    shadowOffset: 8,
    useSerifDisplay: true,
  },
  // 5. Matte charcoal (#0A0D12) + 3D perspective-tilted UI cards + glowing emerald (#10B981) / cobalt (#3B82F6) + caution tape
  dark_tech_3d: {
    id: "dark_tech_3d",
    name: "Dark Tech 3D (Charcoal & Neon)",
    personality: "tech3d",
    defaultMode: "dark",
    lightBg: "#111622",
    darkBg: "#0A0D12",
    alertBg: "#1C0C10",
    inkLight: "#F8FAFC",
    inkDark: "#FFFFFF",
    accent: "#10B981",
    accent2: "#3B82F6",
    danger: "#EF4444",
    gridKind: "dot",
    gridStep: 46,
    showViewfinder: false,
    cardRadius: 26,
    shadowOffset: 0,
    useSerifDisplay: false,
  },
  // 6. Crisp architectural dot-grid (#F4F4F2) + sculpted glossy dark corners + dashed selection boxes + animated cursor
  cursor_blueprint: {
    id: "cursor_blueprint",
    name: "Cursor Blueprint (Dot Grid & Cursor)",
    personality: "blueprint",
    defaultMode: "light",
    lightBg: "#F4F4F2",
    darkBg: "#111216",
    alertBg: "#FEF2F2",
    inkLight: "#111317",
    inkDark: "#F4F4F2",
    accent: "#D4FF00",
    accent2: "#10B981",
    danger: "#E11D48",
    gridKind: "dot",
    gridStep: 40,
    showViewfinder: true,
    cardRadius: 20,
    shadowOffset: 8,
    useSerifDisplay: false,
  },
  // 7. Deep royal violet (#2E1065) & clean white + geometric starburst corners + 2x2 mosaic + vibrant electric lime (#A3E635)
  royal_collage: {
    id: "royal_collage",
    name: "Royal Collage (Violet & Lime)",
    personality: "collage",
    defaultMode: "dark",
    lightBg: "#FFFFFF",
    darkBg: "#2E1065",
    alertBg: "#FAF5FF",
    inkLight: "#141118",
    inkDark: "#FFFFFF",
    accent: "#A3E635",
    accent2: "#A855F7",
    danger: "#E11D48",
    gridKind: "ruled",
    gridStep: 56,
    showViewfinder: false,
    cardRadius: 26,
    shadowOffset: 10,
    useSerifDisplay: false,
  },
};

export function getTheme(id?: string): StyleTheme {
  return STYLE_THEMES[(id as StyleArchetypeId) || "tactile_editorial"] || STYLE_THEMES.tactile_editorial;
}
