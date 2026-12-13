export type StyleArchetypeId =
  | "tactile_editorial"
  | "cinema_documentary"
  | "swiss_kinetic"
  | "archival_dossier"
  | "dark_tech_3d"
  | "cursor_blueprint"
  | "royal_collage";

export interface StyleTheme {
  id: StyleArchetypeId;
  name: string;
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
}

export const STYLE_THEMES: Record<StyleArchetypeId, StyleTheme> = {
  // 1. Exact video_2.mp4 Tactile Paper + Electric Lime + Crimson Offset-Shadow Craft!
  tactile_editorial: {
    id: "tactile_editorial",
    name: "Tactile Editorial (Lime & Paper)",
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
  },
  // 2. Netflix / Vox Dark Cinema Documentary (Warm Gold + Deep Obsidian)
  cinema_documentary: {
    id: "cinema_documentary",
    name: "Cinema Documentary (Vox Gold)",
    lightBg: "#F4F0E8",
    darkBg: "#090D14",
    alertBg: "#1F0D12",
    inkLight: "#141210",
    inkDark: "#F8FAFC",
    accent: "#FACC15",
    accent2: "#38BDF8",
    danger: "#EF4444",
    gridKind: "none",
    gridStep: 56,
    showViewfinder: true,
    cardRadius: 22,
    shadowOffset: 0,
  },
  // 3. Swiss High-Contrast White/Black Kinetic Flip + Electric Teal
  swiss_kinetic: {
    id: "swiss_kinetic",
    name: "Swiss Kinetic (Teal & Contrast)",
    lightBg: "#FFFFFF",
    darkBg: "#06080C",
    alertBg: "#FFF1F2",
    inkLight: "#0A0D12",
    inkDark: "#FFFFFF",
    accent: "#14B8A6",
    accent2: "#FACC15",
    danger: "#F43F5E",
    gridKind: "none",
    gridStep: 60,
    showViewfinder: false,
    cardRadius: 20,
    shadowOffset: 8,
  },
  // 4. Warm Archival Magazine Cutout + Crimson Marker + Yellow Highlighter
  archival_dossier: {
    id: "archival_dossier",
    name: "Archival Dossier (Warm Paper)",
    lightBg: "#EFEAE0",
    darkBg: "#161412",
    alertBg: "#F6E7E4",
    inkLight: "#1A1614",
    inkDark: "#FAF6EE",
    accent: "#FDE047",
    accent2: "#0EA5E9",
    danger: "#DC2626",
    gridKind: "ruled",
    gridStep: 48,
    showViewfinder: true,
    cardRadius: 18,
    shadowOffset: 10,
  },
  // 5. Dark 3D Tech UI + Neon Green/Blue + Caution Tape
  dark_tech_3d: {
    id: "dark_tech_3d",
    name: "Dark Tech 3D (Obsidian Neon)",
    lightBg: "#F5F7FA",
    darkBg: "#070A10",
    alertBg: "#1C0C10",
    inkLight: "#0F172A",
    inkDark: "#FFFFFF",
    accent: "#22C55E",
    accent2: "#3B82F6",
    danger: "#EF4444",
    gridKind: "dot",
    gridStep: 46,
    showViewfinder: false,
    cardRadius: 28,
    shadowOffset: 0,
  },
  // 6. Minimal Dot-Grid + Dashed Selection Box + Animated Cursor
  cursor_blueprint: {
    id: "cursor_blueprint",
    name: "Cursor Blueprint (Dot Grid)",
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
  },
  // 7. Bold Royal Purple & White Starburst Mosaic
  royal_collage: {
    id: "royal_collage",
    name: "Royal Collage (Purple & Lime)",
    lightBg: "#FFFFFF",
    darkBg: "#3B0764",
    alertBg: "#FDF2F8",
    inkLight: "#141118",
    inkDark: "#FFFFFF",
    accent: "#D4FF00",
    accent2: "#A855F7",
    danger: "#E11D48",
    gridKind: "ruled",
    gridStep: 56,
    showViewfinder: false,
    cardRadius: 26,
    shadowOffset: 10,
  },
};

export function getTheme(id?: string): StyleTheme {
  return STYLE_THEMES[(id as StyleArchetypeId) || "tactile_editorial"] || STYLE_THEMES.tactile_editorial;
}
