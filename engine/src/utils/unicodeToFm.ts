/**
 * Runtime Unicode Sinhala -> FM Legacy (FM-Abhaya / FM-Derana / FM-Bindumathi / Wijesekera) Transcoder.
 * Splits mixed Sinhala + English strings so Latin words render cleanly in Inter while Sinhala spans
 * render in the chosen FM Legacy font (or modern Unicode Sinhala font seamlessly!).
 */

const CONSONANTS: Record<string, string> = {
  "ක": "l", "ඛ": "L", "ග": ".", "ඝ": ">", "ඞ": "Ù", "ඟ": "Õ",
  "ච": "p", "ඡ": "P", "ජ": "c", "ඣ": "C", "ඤ": "[", "ඥ": "{", "ඦ": "×",
  "ට": "g", "ඨ": "G", "ඩ": "v", "ඪ": "V", "ණ": "K",
  "ත": ";", "ථ": ":", "ද": "o", "ධ": "O", "න": "k", "ඳ": "÷",
  "ප": "m", "ඵ": "M", "බ": "n", "භ": "N", "ම": "u", "ඹ": "U",
  "ය": "h", "ර": "r", "ල": ",", "ව": "j",
  "ශ": "Y", "ෂ": "I", "ස": "i", "හ": "y", "ළ": "<", "ෆ": "*",
};

const VOWELS: Record<string, string> = {
  "අ": "w", "ආ": "wd", "ඇ": "we", "ඈ": "wE", "ඉ": "b", "ඊ": "B",
  "උ": "W", "ඌ": "W!", "ඍ": "RD", "එ": "t", "ඒ": "ta", "ඓ": "ft",
  "ඔ": "T", "ඕ": "TA", "ඖ": "T!",
};

const LOWER_AL = new Set(["ක", "ත", "න", "භ", "ම", "ල", "ස", "හ", "ග", "ප", "බ", "ව", "ද"]);

export function unicodeSinhalaToFm(input: string): string {
  if (!input) return "";
  const s = input.replace(/\u200D|\u200C/g, "");
  const out: string[] = [];
  let i = 0;
  const n = s.length;

  while (i < n) {
    let ch = s[i];
    if (VOWELS[ch]) { out.push(VOWELS[ch]); i++; continue; }
    if (ch === "ං") { out.push("x"); i++; continue; }
    if (ch === "ඃ") { out.push("H"); i++; continue; }

    let hasRepaya = false;
    if (ch === "ර" && i + 2 < n && s[i + 1] === "්" && CONSONANTS[s[i + 2]]) {
      hasRepaya = true;
      i += 2;
      ch = s[i];
    }

    if (CONSONANTS[ch]) {
      const base = CONSONANTS[ch];
      const al = LOWER_AL.has(ch) ? "a" : "A";
      i++;
      let conj = "";
      if (i + 1 < n && s[i] === "්" && s[i + 1] === "ර") { conj = "`"; i += 2; }
      else if (i + 1 < n && s[i] === "්" && s[i + 1] === "ය") { conj = "H"; i += 2; }

      const sign = i < n ? s[i] : "";
      if (sign === "්") { i++; out.push(base + conj + al); }
      else if (sign === "ා") { i++; out.push(base + conj + "d"); }
      else if (sign === "ැ") { i++; out.push(base + conj + "e"); }
      else if (sign === "ෑ") { i++; out.push(base + conj + "E"); }
      else if (sign === "ි") { i++; out.push(base + conj + "s"); }
      else if (sign === "ී") { i++; out.push(base + conj + "S"); }
      else if (sign === "ු") { i++; out.push(base + conj + "q"); }
      else if (sign === "ූ") { i++; out.push(base + conj + "Q"); }
      else if (sign === "ෘ") { i++; out.push(base + conj + "D"); }
      else if (sign === "ෙ") { i++; out.push("f" + base + conj); }
      else if (sign === "ේ") { i++; out.push("f" + base + conj + al); }
      else if (sign === "ෛ") { i++; out.push("ff" + base + conj); }
      else if (sign === "ො") { i++; out.push("f" + base + conj + "d"); }
      else if (sign === "ෝ") { i++; out.push("f" + base + conj + "da"); }
      else if (sign === "ෞ") { i++; out.push("f" + base + conj + "!"); }
      else if (sign === "ෟ") { i++; out.push(base + conj + "!"); }
      else { out.push(base + conj); }

      if (hasRepaya) out.push("¾");
      continue;
    }

    out.push(ch);
    i++;
  }
  return out.join("");
}

export interface TextRun {
  text: string;
  isSinhala: boolean;
}

export function splitMixedSinhalaRuns(text: string): TextRun[] {
  if (!text) return [];
  const parts = text.split(/([\u0D80-\u0DFF\u200D\u200C]+)/g);
  return parts.filter(Boolean).map((p) => ({
    text: p,
    isSinhala: /[\u0D80-\u0DFF]/.test(p),
  }));
}
