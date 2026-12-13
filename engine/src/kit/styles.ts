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
  cardBorderPx: number;
  preferDark: boolean;
}

export const STYLE_THEMES: Record<StyleArchetypeId, StyleTheme> = {
  // 1. Tactile Paper + Electric Lime & Crimson Offset-Shadow Cards (Signature video_2.mp4 Craft!)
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
    cardBorderPx: 3.5,
    preferDark: false,
  },
  // 2. Vox / Netflix Dark Cinema Documentary (Deep Obsidian + Warm Amber Gold + Glass Dossiers)
  cinema_documentary: {
    id: "cinema_documentary",
    name: "Cinema Documentary (Vox Gold)",
    lightBg: "#F3EFE6",
    darkBg: "#080C14",
    alertBg: "#1F0D12",
    inkLight: "#141210",
    inkDark: "#F8FAFC",
    accent: "#F59E0B",
    accent2: "#38BDF8",
    danger: "#EF4444",
    gridKind: "none",
    gridStep: 56,
    showViewfinder: true,
    cardRadius: 20,
    shadowOffset: 0,
    cardBorderPx: 2,
    preferDark: true,
  },
  // 3. Swiss High-Contrast Pure White <-> Pitch Black + Electric Cyan/Teal
  swiss_kinetic: {
    id: "swiss_kinetic",
    name: "Swiss Kinetic (Teal & Contrast)",
    lightBg: "#FFFFFF",
    darkBg: "#05070B",
    alertBg: "#FFF1F2",
    inkLight: "#0A0D12",
    inkDark: "#FFFFFF",
    accent: "#14B8A6",
    accent2: "#FACC15",
    danger: "#F43F5E",
    gridKind: "none",
    gridStep: 60,
    showViewfinder: false,
    cardRadius: 16,
    shadowOffset: 8,
    cardBorderPx: 3,
    preferDark: false,
  },
  // 4. Warm Archival Gallery Parchment + Crimson Marker + Yellow Highlighter
  archival_dossier: {
    id: "archival_dossier",
    name: "Archival Dossier (Warm Parchment)",
    lightBg: "#EFE8DA",
    darkBg: "#171412",
    alertBg: "#F6E5E2",
    inkLight: "#1A1614",
    inkDark: "#FAF6EE",
    accent: "#FDE047",
    accent2: "#0284C7",
    danger: "#DC2626",
    gridKind: "ruled",
    gridStep: 46,
    showViewfinder: true,
    cardRadius: 16,
    shadowOffset: 9,
    cardBorderPx: 3,
    preferDark: false,
  },
  // 5. Dark 3D Tech UI + Glowing Emerald/Cobalt Neon + Caution Tape
  dark_tech_3d: {
    id: "dark_tech_3d",
    name: "Dark Tech 3D (Obsidian Emerald)",
    lightBg: "#F4F7FB",
    darkBg: "#070A10",
    alertBg: "#1C0C10",
    inkLight: "#0F172A",
    inkDark: "#FFFFFF",
    accent: "#22C55E",
    accent2: "#3B82F6",
    danger: "#EF4444",
    gridKind: "dot",
    gridStep: 44,
    showViewfinder: false,
    cardRadius: 28,
    shadowOffset: 0,
    cardBorderPx: 2,
    preferDark: true,
  },
  // 6. Crisp Architectural Dot-Grid + Glossy Dark Corner Blobs + Lime Selection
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
    shadowOffset: 7,
    cardBorderPx: 3,
    preferDark: false,
  },
  // 7. Bold Royal Violet & Crisp White Starburst Mosaic + Electric Lime
  royal_collage: {
    id: "royal_collage",
    name: "Royal Collage (Violet & Lime)",
    lightBg: "#FFFFFF",
    darkBg: "#2E1065",
    alertBg: "#FDF2F8",
    inkLight: "#141118",
    inkDark: "#FFFFFF",
    accent: "#A3E635",
    accent2: "#C084FC",
    danger: "#E11D48",
    gridKind: "ruled",
    gridStep: 56,
    showViewfinder: false,
    cardRadius: 26,
    shadowOffset: 10,
    cardBorderPx: 3.5,
    preferDark: true,
  },
};

export function getTheme(id?: string): StyleTheme {
  return STYLE_THEMES[(id as StyleArchetypeId) || "tactile_editorial"] || STYLE_THEMES.tactile_editorial;
}
