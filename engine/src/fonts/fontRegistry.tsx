import React from "react";
import { loadFont as loadAbhaya } from "@remotion/google-fonts/AbhayaLibre";
import { loadFont as loadGemunu } from "@remotion/google-fonts/GemunuLibre";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadPlayfair } from "@remotion/google-fonts/PlayfairDisplay";
import { loadFont as loadSinhala } from "@remotion/google-fonts/NotoSansSinhala";
import { loadFont as loadYaldevi } from "@remotion/google-fonts/Yaldevi";
import { continueRender, delayRender, staticFile } from "remotion";
import type { FontMood, TextScale } from "../types";
import customManifest from "./customFonts.json";

const { fontFamily: interFont } = loadInter("normal", { weights: ["600", "700", "800", "900"], subsets: ["latin"] });
const { fontFamily: playfairFont } = loadPlayfair("italic", { weights: ["700", "900"], subsets: ["latin"] });
const { fontFamily: notoSi } = loadSinhala("normal", { weights: ["600", "700", "800", "900"], subsets: ["sinhala"] });
const { fontFamily: abhayaSi } = loadAbhaya("normal", { weights: ["700", "800"], subsets: ["sinhala"] });
const { fontFamily: gemunuSi } = loadGemunu("normal", { weights: ["700", "800"], subsets: ["sinhala"] });
const { fontFamily: yaldeviSi } = loadYaldevi("normal", { weights: ["700"], subsets: ["sinhala"] });

interface CustomFontEntry {
  family: string;
  relPath: string;
  encoding: "unicode";
  weight?: number;
  mood: FontMood;
}

const CUSTOM_BOLD_FONTS: CustomFontEntry[] = ((customManifest as { fonts?: CustomFontEntry[] }).fonts || []).filter(
  (f) => f.encoding === "unicode" && (f.weight || 700) >= 600
);

let loadedOnce = false;
export function ensureCustomFontsLoaded(): void {
  if (loadedOnce || CUSTOM_BOLD_FONTS.length === 0 || typeof window === "undefined") return;
  loadedOnce = true;
  const h = delayRender("Loading verified bold Unicode Sinhala fonts");
  Promise.all(
    CUSTOM_BOLD_FONTS.slice(0, 20).map(async (f) => {
      try {
        const ff = new FontFace(f.family, `url(${staticFile(f.relPath)})`);
        await ff.load();
        document.fonts.add(ff);
      } catch {
        // Ignore gracefully
      }
    })
  ).finally(() => continueRender(h));
}

// CRITICAL FIX: UI badges ALWAYS include notoSi fallback so Sinhala inside ANY kicker/badge NEVER renders tofu boxes!
export const UNIVERSAL_UI_FONT = `${interFont}, ${notoSi}, sans-serif`;

export function resolveFontFamily(lang: string, mood: FontMood = "impact", seed = 0): string {
  if (lang !== "si") {
    return mood === "editorial" ? `${playfairFont}, ${interFont}, serif` : `${interFont}, sans-serif`;
  }
  const pool = CUSTOM_BOLD_FONTS.filter((f) => f.mood === mood);
  const customPrefix = pool.length > 0 ? `"${pool[Math.abs(seed) % pool.length].family}", ` : "";

  const builtin: Record<FontMood, string> = {
    impact: `${customPrefix}${notoSi}, ${interFont}, sans-serif`,
    poster: `${customPrefix}${gemunuSi}, ${notoSi}, ${interFont}, sans-serif`,
    editorial: `${customPrefix}${abhayaSi}, ${notoSi}, ${interFont}, serif`,
    modern: `${customPrefix}${yaldeviSi}, ${notoSi}, ${interFont}, sans-serif`,
  };
  return builtin[mood] || builtin.impact;
}

/**
 * Dynamic Smart Font-Size Engine (AI text_scale + real character-length measurement!).
 * Guarantees MASSIVE punchy headlines on 1080x1920 vertical phone screens — NEVER tiny or clipped!
 */
export function computeHeadlineSize(
  text: string | undefined,
  lang: string,
  scale: TextScale = "large",
  compact = false
): number {
  const len = (text || "").trim().length;
  const isSi = lang === "si";
  const mult = scale === "massive" ? 1.24 : scale === "medium" ? 0.86 : 1.0;
  const cmp = compact ? 0.84 : 1.0;

  let base: number;
  if (len <= 14) base = isSi ? 96 : 114;
  else if (len <= 26) base = isSi ? 78 : 92;
  else if (len <= 40) base = isSi ? 66 : 76;
  else if (len <= 58) base = isSi ? 56 : 64;
  else base = isSi ? 48 : 54;

  return Math.round(Math.max(46, Math.min(134, base * mult * cmp)));
}

export const HighlightText: React.FC<{
  text?: string;
  highlight?: string;
  hlBg?: string;
  hlFg?: string;
}> = ({ text = "", highlight, hlBg = "#D4FF00", hlFg = "#0B0F17" }) => {
  if (!highlight || !text.includes(highlight)) return <>{text}</>;
  const parts = text.split(highlight);
  return (
    <>
      {parts[0]}
      <span style={{ background: hlBg, color: hlFg, padding: "2px 16px", borderRadius: 12, display: "inline-block", boxShadow: "0 8px 24px rgba(0,0,0,0.18)" }}>
        {highlight}
      </span>
      {parts.slice(1).join(highlight)}
    </>
  );
};
