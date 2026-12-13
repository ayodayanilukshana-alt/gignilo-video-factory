// Shared Turso HTTP Pipeline client + Admin Auth Guard for Cloudflare Pages Functions

export function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
    },
  });
}

export function requireAdmin(request, env) {
  const expected = (env.ADMIN_PANEL_KEY || "").trim();
  if (!expected) return null; // Allow open local dev only if ADMIN_PANEL_KEY is unset
  const url = new URL(request.url);
  const supplied = (
    request.headers.get("X-Admin-Key") ||
    url.searchParams.get("key") ||
    ""
  ).trim();
  if (supplied !== expected) {
    return jsonResponse({ ok: false, error: "Unauthorized — invalid Admin Key" }, 401);
  }
  return null;
}

function encodeArg(val) {
  if (val === null || val === undefined) return { type: "null" };
  if (typeof val === "number") {
    return Number.isInteger(val)
      ? { type: "integer", value: String(val) }
      : { type: "float", value: val };
  }
  return { type: "text", value: String(val) };
}

export async function tursoExecute(env, sql, args = []) {
  const rawUrl = (env.TURSO_URL || "").trim().replace(/^libsql:\/\//, "https://").replace(/\/$/, "");
  const token = (env.TURSO_TOKEN || "").trim();
  if (!rawUrl || !token) {
    throw new Error("TURSO_URL or TURSO_TOKEN missing in Cloudflare Pages env");
  }
  const resp = await fetch(`${rawUrl}/v2/pipeline`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      requests: [
        { type: "execute", stmt: { sql, args: args.map(encodeArg) } },
        { type: "close" },
      ],
    }),
  });
  if (!resp.ok) {
    const txt = await resp.text();
    throw new Error(`Turso HTTP ${resp.status}: ${txt.slice(0, 180)}`);
  }
  const data = await resp.json();
  const first = (data.results || [])[0];
  if (!first || first.type === "error") {
    throw new Error(first?.error?.message || "Turso execute error");
  }
  const res = first.response?.result || {};
  const cols = (res.cols || []).map((c) => c.name);
  const rows = (res.rows || []).map((r) => {
    const obj = {};
    cols.forEach((col, i) => {
      const cell = r[i];
      if (!cell || cell.type === "null") obj[col] = null;
      else if (cell.type === "integer") obj[col] = parseInt(cell.value, 10);
      else if (cell.type === "float") obj[col] = parseFloat(cell.value);
      else obj[col] = cell.value;
    });
    return obj;
  });
  return rows;
}
