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
import { splitMixedSinhalaRuns, unicodeSinhalaToFm } from "../utils/unicodeToFm";
import customManifest from "./customFonts.json";

const { fontFamily: interFont } = loadInter("normal", { weights: ["500", "700", "800", "900"], subsets: ["latin"] });
const { fontFamily: playfairFont } = loadPlayfair("italic", { weights: ["700", "900"], subsets: ["latin"] });
const { fontFamily: notoSi } = loadSinhala("normal", { weights: ["500", "700", "800", "900"], subsets: ["sinhala"] });
const { fontFamily: abhayaSi } = loadAbhaya("normal", { weights: ["700", "800"], subsets: ["sinhala"] });
const { fontFamily: gemunuSi } = loadGemunu("normal", { weights: ["700", "800"], subsets: ["sinhala"] });
const { fontFamily: yaldeviSi } = loadYaldevi("normal", { weights: ["600", "700"], subsets: ["sinhala"] });
const { fontFamily: serifSi } = loadNotoSerifSi("normal", { weights: ["700", "900"], subsets: ["sinhala"] });

export interface CustomFontEntry {
  family: string;
  label: string;
  relPath: string;
  encoding: "fm_legacy" | "unicode";
  mood: FontMood;
}

const CUSTOM_FONTS: CustomFontEntry[] = ((customManifest as { fonts?: CustomFontEntry[] }).fonts || []);

// Register all uploaded custom FM / Unicode Sinhala TTFs cleanly once via browser FontFace API
let customLoaded = false;
export function ensureCustomFontsLoaded(): void {
  if (customLoaded || CUSTOM_FONTS.length === 0 || typeof window === "undefined") return;
  customLoaded = true;
  const handle = delayRender("Loading custom Sinhala FM/Unicode fonts");
  Promise.all(
    CUSTOM_FONTS.slice(0, 40).map(async (f) => {
      try {
        const ff = new FontFace(f.family, `url(${staticFile(f.relPath)})`);
        await ff.load();
        document.fonts.add(ff);
      } catch {
        // Skip broken font gracefully
      }
    })
  ).finally(() => continueRender(handle));
}

export interface ResolvedFont {
  family: string;
  latinFamily: string;
  isFmLegacy: boolean;
}

/**
 * Picks the exact mood-appropriate Sinhala/Latin font (choosing from up to 100 custom FM/Unicode fonts
 * when installed, otherwise pairing all 5 high-craft Google Sinhala display/editorial fonts!).
 */
export function resolveFontForMood(lang: string, mood: FontMood = "impact", seed = 0): ResolvedFont {
  if (lang !== "si") {
    return {
      family: mood === "editorial" ? `${playfairFont}, ${interFont}, serif` : `${interFont}, sans-serif`,
      latinFamily: interFont,
      isFmLegacy: false,
    };
  }

  // Prefer matching custom Sinhala fonts (FM or Unicode) if Boss uploaded their 100-font pack!
  const pool = CUSTOM_FONTS.filter((f) => f.mood === mood);
  const chosenPool = pool.length > 0 ? pool : CUSTOM_FONTS;
  if (chosenPool.length > 0) {
    const picked = chosenPool[Math.abs(seed) % chosenPool.length];
    return {
      family: `"${picked.family}", ${notoSi}, sans-serif`,
      latinFamily: interFont,
      isFmLegacy: picked.encoding === "fm_legacy",
    };
  }

  // Built-in 5-Family Sinhala Editorial Typography System (Zero broken glyphs!)
  const builtinByMood: Record<FontMood, string> = {
    impact: `${gemunuSi}, ${notoSi}, ${interFont}, sans-serif`,
    editorial: `${abhayaSi}, ${serifSi}, ${interFont}, serif`,
    brush: `${serifSi}, ${abhayaSi}, ${interFont}, serif`,
    modern: `${yaldeviSi}, ${notoSi}, ${interFont}, sans-serif`,
  };
  return {
    family: builtinByMood[mood] || builtinByMood.impact,
    latinFamily: interFont,
    isFmLegacy: false,
  };
}

/**
 * Renders text cleanly — if a custom FM Legacy Sinhala font is active, converts ONLY the Sinhala spans
 * to FM glyphs while keeping English words/numbers in Inter!
 */
export const SmartText: React.FC<{
  text?: string;
  font: ResolvedFont;
  highlight?: string;
  hlBg?: string;
  hlFg?: string;
}> = ({ text = "", font, highlight, hlBg = "#D4FF00", hlFg = "#111317" }) => {
  const renderPiece = (piece: string, keyPrefix: string) => {
    if (!font.isFmLegacy) return piece;
    return splitMixedSinhalaRuns(piece).map((run, idx) =>
      run.isSinhala ? (
        <span key={`${keyPrefix}_${idx}`} style={{ fontFamily: font.family }}>
          {unicodeSinhalaToFm(run.text)}
        </span>
      ) : (
        <span key={`${keyPrefix}_${idx}`} style={{ fontFamily: font.latinFamily }}>
          {run.text}
        </span>
      )
    );
  };

  if (highlight && text.includes(highlight)) {
    const parts = text.split(highlight);
    return (
      <>
        {renderPiece(parts[0], "a")}
        <span style={{ background: hlBg, color: hlFg, padding: "2px 14px", borderRadius: 12, display: "inline-block" }}>
          {renderPiece(highlight, "h")}
        </span>
        {renderPiece(parts.slice(1).join(highlight), "b")}
      </>
    );
  }
  return <>{renderPiece(text, "t")}</>;
};
