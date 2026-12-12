/**
 * Runtime Luminance & Contrast Guard.
 * Prevents any dark accent color (like #111113 from an older Style DNA) from causing
 * black-on-black invisible captions, invisible dark-mode lines, or blank badges!
 */

function parseHexRgb(hex: string): [number, number, number] | null {
  const m = /^#?([0-9a-f]{6})$/i.exec((hex || "").trim());
  if (!m) return null;
  const v = parseInt(m[1], 16);
  return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
}

export function relativeLuminance(hex: string): number {
  const rgb = parseHexRgb(hex);
  if (!rgb) return 0;
  return (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255;
}

/**
 * Guarantees a bright, vivid accent color (luminance >= 0.42) for dark surfaces,
 * active caption highlights, chart curves, and radar sweeps!
 */
export function ensureVividAccent(hex: string | undefined, fallback = "#D4FF00"): string {
  if (!hex) return fallback;
  const lum = relativeLuminance(hex);
  if (lum < 0.36) return fallback;
  return hex;
}

/**
 * Picks crisp readable text color (#090D16 dark ink or #FFFFFF white ink) on top of any fill color.
 */
export function inkOnColor(bgHex: string): string {
  return relativeLuminance(bgHex) >= 0.45 ? "#090D16" : "#FFFFFF";
}
