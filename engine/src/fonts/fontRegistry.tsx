import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadSinhala } from "@remotion/google-fonts/NotoSansSinhala";

const { fontFamily: interFont } = loadInter("normal", { weights: ["600", "700", "800"], subsets: ["latin"] });
const { fontFamily: notoSi } = loadSinhala("normal", { weights: ["500", "600", "700"], subsets: ["sinhala"] });

export const FONT_LATIN = `${interFont}, sans-serif`;
// Blueprint 5.4: Sinhala weights above 600 look muddy — lock clean 500/600 with crisp Inter Latin fallback!
export const FONT_SINHALA = `${notoSi}, ${interFont}, sans-serif`;

export function fontForLang(lang: string): string {
  return lang === "si" ? FONT_SINHALA : FONT_LATIN;
}

// Strict Blueprint Section 5.4 Type Scale (NOTHING under 48px!)
export const TYPE_SCALE = {
  badgeLatin: 48,
  badgeSinhala: 52,
  captionLatin: 56,
  captionSinhala: 62,
  subhead: 84,
  headlineLatin: 120,
  headlineSinhala: 108,
  panelHeadlineLatin: 68,
  panelHeadlineSinhala: 64,
  heroNumber: 168,
} as const;
