export type SurfaceTexture = "ruled_grid" | "dot_blueprint" | "clean_gradient" | "diagonal_stripe";
export type CardPersonality = "tactile_offset" | "cinema_glass" | "magazine_sharp";

export interface StyleTheme {
  id: string;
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
  surfaceTexture: SurfaceTexture;
  cardPersonality: CardPersonality;
  gridStep: number;
  showViewfinder: boolean;
  cardRadius: number;
  shadowOffset: number;
  cardBorderPx: number;
  preferDark: boolean;
  tiltScale: number;
}

interface ColorWorld {
  key: string;
  label: string;
  lightBg: string;
  darkBg: string;
  alertBg: string;
  inkLight: string;
  inkDark: string;
  accent: string;
  accent2: string;
  danger: string;
  preferDark: boolean;
}

const COLOR_WORLDS: ColorWorld[] = [
  { key: "editorial_lime", label: "Editorial Lime", lightBg: "#F1EFEA", darkBg: "#0D131F", alertBg: "#F8E8EA", inkLight: "#111317", inkDark: "#F8FAFC", accent: "#D4FF00", accent2: "#2563EB", danger: "#E11D48", preferDark: false },
  { key: "vox_amber", label: "Vox Gold", lightBg: "#F4EFE4", darkBg: "#090D14", alertBg: "#1F0D12", inkLight: "#141210", inkDark: "#F8FAFC", accent: "#F59E0B", accent2: "#38BDF8", danger: "#EF4444", preferDark: true },
  { key: "swiss_teal", label: "Swiss Teal", lightBg: "#FFFFFF", darkBg: "#05070B", alertBg: "#FFF1F2", inkLight: "#0A0D12", inkDark: "#FFFFFF", accent: "#14B8A6", accent2: "#FACC15", danger: "#F43F5E", preferDark: false },
  { key: "cobalt_coral", label: "Cobalt Coral", lightBg: "#EEF2F8", darkBg: "#0A1020", alertBg: "#240E17", inkLight: "#0F172A", inkDark: "#F8FAFC", accent: "#38BDF8", accent2: "#FB7185", danger: "#E11D48", preferDark: true },
  { key: "emerald_mint", label: "Emerald Mint", lightBg: "#EEF5F1", darkBg: "#07140F", alertBg: "#1E1014", inkLight: "#0C1812", inkDark: "#F0FDF4", accent: "#22C55E", accent2: "#FBBF24", danger: "#EF4444", preferDark: true },
  { key: "royal_violet", label: "Royal Violet", lightBg: "#FFFFFF", darkBg: "#2E1065", alertBg: "#FDF2F8", inkLight: "#141118", inkDark: "#FFFFFF", accent: "#A3E635", accent2: "#C084FC", danger: "#E11D48", preferDark: true },
  { key: "sunset_orange", label: "Sunset Amber", lightBg: "#FBF5EC", darkBg: "#140E0B", alertBg: "#261010", inkLight: "#1C1410", inkDark: "#FFF7ED", accent: "#FB923C", accent2: "#22D3EE", danger: "#DC2626", preferDark: false },
  { key: "cyber_cyan", label: "Cyber Cyan", lightBg: "#F0F6FA", darkBg: "#060B12", alertBg: "#220D18", inkLight: "#0B1220", inkDark: "#F0F9FF", accent: "#06B6D4", accent2: "#F472B6", danger: "#F43F5E", preferDark: true },
  { key: "crimson_press", label: "Crimson Press", lightBg: "#EFE8DA", darkBg: "#171412", alertBg: "#F6E5E2", inkLight: "#1A1614", inkDark: "#FAF6EE", accent: "#FDE047", accent2: "#0284C7", danger: "#DC2626", preferDark: false },
  { key: "indigo_gold", label: "Indigo Gold", lightBg: "#F3F2FA", darkBg: "#0E1129", alertBg: "#24101C", inkLight: "#141326", inkDark: "#F8FAFC", accent: "#FACC15", accent2: "#34D399", danger: "#F43F5E", preferDark: true },
];

const SURFACES: { key: SurfaceTexture; label: string; gridKind: "ruled" | "dot" | "none"; gridStep: number; viewfinder: boolean }[] = [
  { key: "ruled_grid", label: "Grid", gridKind: "ruled", gridStep: 52, viewfinder: true },
  { key: "dot_blueprint", label: "Blueprint", gridKind: "dot", gridStep: 42, viewfinder: true },
  { key: "clean_gradient", label: "Cinema", gridKind: "none", gridStep: 56, viewfinder: false },
  { key: "diagonal_stripe", label: "Editorial", gridKind: "none", gridStep: 48, viewfinder: true },
];

const PERSONALITIES: { key: CardPersonality; label: string; radius: number; shadow: number; border: number; tiltScale: number }[] = [
  { key: "tactile_offset", label: "Tactile", radius: 24, shadow: 10, border: 3.5, tiltScale: 1.0 },
  { key: "cinema_glass", label: "Glass", radius: 22, shadow: 0, border: 2.0, tiltScale: 0.0 },
  { key: "magazine_sharp", label: "Magazine", radius: 10, shadow: 7, border: 3.0, tiltScale: 0.45 },
];

function buildThemeMatrix(): Record<string, StyleTheme> {
  const map: Record<string, StyleTheme> = {};
  let idx = 1;
  for (const cw of COLOR_WORLDS) {
    for (const sf of SURFACES) {
      for (const ps of PERSONALITIES) {
        const id = `style_${String(idx).padStart(3, "0")}`;
        map[id] = {
          id,
          name: `${cw.label} • ${sf.label} ${ps.label}`,
          lightBg: cw.lightBg,
          darkBg: cw.darkBg,
          alertBg: cw.alertBg,
          inkLight: cw.inkLight,
          inkDark: cw.inkDark,
          accent: cw.accent,
          accent2: cw.accent2,
          danger: cw.danger,
          gridKind: sf.gridKind,
          surfaceTexture: sf.key,
          cardPersonality: ps.key,
          gridStep: sf.gridStep,
          showViewfinder: sf.viewfinder,
          cardRadius: ps.radius,
          shadowOffset: ps.shadow,
          cardBorderPx: ps.border,
          preferDark: cw.preferDark,
          tiltScale: ps.tiltScale,
        };
        idx += 1;
      }
    }
  }
  return map;
}

export const STYLE_MATRIX: Record<string, StyleTheme> = buildThemeMatrix();
export const TOTAL_STYLE_COUNT = 120;

// Backwards-compatible named aliases mapped directly into the 120-Style Matrix!
const NAMED_ALIASES: Record<string, string> = {
  tactile_editorial: "style_001",   // Editorial Lime + Grid + Tactile
  cinema_documentary: "style_020",  // Vox Gold + Cinema + Glass
  swiss_kinetic: "style_033",       // Swiss Teal + Cinema + Magazine
  archival_dossier: "style_099",    // Crimson Press + Grid + Magazine
  dark_tech_3d: "style_053",        // Emerald Mint + Blueprint + Glass
  cursor_blueprint: "style_004",    // Editorial Lime + Blueprint + Tactile
  royal_collage: "style_070",       // Royal Violet + Editorial + Tactile
};

export type StyleArchetypeId = string;

export function getTheme(id?: string): StyleTheme {
  const key = (id || "style_001").trim();
  if (STYLE_MATRIX[key]) return STYLE_MATRIX[key];
  if (NAMED_ALIASES[key] && STYLE_MATRIX[NAMED_ALIASES[key]]) {
    return STYLE_MATRIX[NAMED_ALIASES[key]];
  }
  return STYLE_MATRIX.style_001;
}
