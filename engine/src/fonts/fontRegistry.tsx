import React from "react";
import { loadFont as loadAbhaya } from "@remotion/google-fonts/AbhayaLibre";
import { loadFont as loadGemunu } from "@remotion/google-fonts/GemunuLibre";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadNotoSerifSi } from "@remotion/google-fonts/NotoSerifSinhala";
import { loadFont as loadPlayfair } from "@remotion/google-fonts/PlayfairDisplay";
import { loadFont as loadSinhala } from "@remotion/google-fonts/NotoSansSinhala";
import { loadFont as loadYaldevi } from "@remotion/google-fonts/Yaldevi";
import { continueRender, delayRender, staticFile } from "remotion";
import type { FontMood } from "../types";
import customManifest from "./customFonts.json";

const { fontFamily: interFont } = loadInter("normal", { weights: ["500", "700", "800", "900"], subsets: ["latin"] });
const { fontFamily: playfairFont } = loadPlayfair("italic", { weights: ["700", "900"], subsets: ["latin"] });
const { fontFamily: notoSi } = loadSinhala("normal", { weights: ["500", "700", "800", "900"], subsets: ["sinhala"] });
const { fontFamily: abhayaSi } = loadAbhaya("normal", { weights: ["700", "800"], subsets: ["sinhala"] });
const { fontFamily: gemunuSi } = loadGemunu("normal", { weights: ["700", "800"], subsets: ["sinhala"] });
const { fontFamily: yaldeviSi } = loadYaldevi("normal", { weights: ["600", "700"], subsets: ["sinhala"] });
const { fontFamily: serifSi } = loadNotoSerifSi("normal", { weights: ["700", "900"], subsets: ["sinhala"] });

interface CustomFontEntry {
  family: string;
  relPath: string;
  encoding: "unicode";
  mood: FontMood;
}

const CUSTOM_UNICODE_FONTS: CustomFontEntry[] = ((customManifest as { fonts?: CustomFontEntry[] }).fonts || []).filter(
  (f) => f.encoding === "unicode"
);

let loadedOnce = false;
export function ensureCustomFontsLoaded(): void {
  if (loadedOnce || CUSTOM_UNICODE_FONTS.length === 0 || typeof window === "undefined") return;
  loadedOnce = true;
  const h = delayRender("Loading verified Unicode Sinhala custom fonts");
  Promise.all(
    CUSTOM_UNICODE_FONTS.slice(0, 30).map(async (f) => {
      try {
        const ff = new FontFace(f.family, `url(${staticFile(f.relPath)})`);
        await ff.load();
        document.fonts.add(ff);
      } catch {
        // Ignore bad font file gracefully
      }
    })
  ).finally(() => continueRender(h));
}

export const LATIN_UI_FONT = `${interFont}, sans-serif`;

/**
 * ALWAYS returns a clean Unicode font stack where English/numbers/colons render in crisp Inter
 * and Sinhala renders in high-craft Unicode Sinhala display/editorial fonts (ZERO gibberish EVER!).
 */
export function resolveFontFamily(lang: string, mood: FontMood = "impact", seed = 0): string {
  if (lang !== "si") {
    return mood === "editorial" ? `${playfairFont}, ${interFont}, serif` : `${interFont}, sans-serif`;
  }
  const customPool = CUSTOM_UNICODE_FONTS.filter((f) => f.mood === mood);
  const customPrefix = customPool.length > 0 ? `"${customPool[Math.abs(seed) % customPool.length].family}", ` : "";

  const builtin: Record<FontMood, string> = {
    impact: `${customPrefix}${notoSi}, ${gemunuSi}, ${interFont}, sans-serif`,
    editorial: `${customPrefix}${abhayaSi}, ${serifSi}, ${interFont}, serif`,
    brush: `${customPrefix}${serifSi}, ${abhayaSi}, ${interFont}, serif`,
    modern: `${customPrefix}${yaldeviSi}, ${notoSi}, ${interFont}, sans-serif`,
  };
  return builtin[mood] || builtin.impact;
}

export const HighlightText: React.FC<{
  text?: string;
  highlight?: string;
  hlBg?: string;
  hlFg?: string;
}> = ({ text = "", highlight, hlBg = "#FDE047", hlFg = "#111317" }) => {
  if (!highlight || !text.includes(highlight)) return <>{text}</>;
  const parts = text.split(highlight);
  return (
    <>
      {parts[0]}
      <span style={{ background: hlBg, color: hlFg, padding: "2px 14px", borderRadius: 10, display: "inline-block" }}>
        {highlight}
      </span>
      {parts.slice(1).join(highlight)}
    </>
  );
};
