export interface StudioEnv {
  TURSO_URL: string;
  TURSO_TOKEN: string;
  GH_REPO: string;              // e.g. ayodayanilukshana-alt/gignilo-video-factory
  GH_DISPATCH_TOKEN: string;    // Fine-grained PAT: Actions write on gignilo-video-factory
  MEDIA_REPO: string;           // e.g. ayodayanilukshana-alt/gignilo-media
  MEDIA_REPO_PAT_READ: string;  // Fine-grained PAT: Contents read on gignilo-media
  ADMIN_HMAC_SECRET: string;    // Existing panel HMAC secret
}

export function jsonRes(data: unknown, status = 200): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
  });
}

export function localTodayIST(): string {
  const now = new Date(Date.now() + 5.5 * 3600 * 1000);
  return now.toISOString().slice(0, 10);
}

export async function tursoQuery(env: StudioEnv, sql: string, args: unknown[] = []): Promise<Record<string, unknown>[]> {
  const base = env.TURSO_URL.replace(/^libsql:\/\//, "https://").replace(/\/+$/, "");
  const enc = (v: unknown) =>
    v === null || v === undefined
      ? { type: "null" }
      : typeof v === "number"
      ? Number.isInteger(v) ? { type: "integer", value: String(v) } : { type: "float", value: v }
      : { type: "text", value: String(v) };

  const r = await fetch(`${base}/v2/pipeline`, {
    method: "POST",
    headers: { Authorization: `Bearer ${env.TURSO_TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify({ requests: [{ type: "execute", stmt: { sql, args: args.map(enc) } }, { type: "close" }] }),
  });
  if (!r.ok) throw new Error(`Turso HTTP ${r.status}`);
  const d = (await r.json()) as { results?: Array<{ type: string; response?: { result?: { cols?: Array<{ name: string }>; rows?: Array<Array<{ value?: unknown }>> } } }> };
  const res = d.results?.[0]?.response?.result;
  if (!res) return [];
  const cols = (res.cols || []).map((c) => c.name);
  return (res.rows || []).map((row) => {
    const obj: Record<string, unknown> = {};
    cols.forEach((c, i) => { obj[c] = row[i]?.value ?? null; });
    return obj;
  });
}

export async function hmacHex(secret: string, msg: string): Promise<string> {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(msg));
  return [...new Uint8Array(sig)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
