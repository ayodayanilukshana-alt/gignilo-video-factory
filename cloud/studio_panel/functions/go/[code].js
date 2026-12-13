import { tursoExecute } from "../api/_turso.js";

/**
 * Public High-Speed Tracked Bio-Link Redirector (`/go/<code>`).
 * Logs click analytics non-blockingly into Turso `vf_link_clicks` and 302 redirects immediately!
 */
export async function onRequestGet(context) {
  const { params, request, env } = context;
  const code = String(params.code || "").replace(/[^a-zA-Z0-9_-]/g, "").slice(0, 32);
  const fallback = (env.DEFAULT_GIGNILO_URL || "https://t.me/GigniloBot").trim();

  let target = fallback;
  try {
    const rows = await tursoExecute(env, "SELECT target_url FROM vf_links WHERE code = ? AND enabled = 1 LIMIT 1", [code]);
    if (rows && rows[0] && rows[0].target_url) {
      target = rows[0].target_url;
    }
  } catch (_) {
    // Never fail redirect even if Turso briefly hiccups
  }

  const country = request.headers.get("CF-IPCountry") || "";
  const ref = (request.headers.get("Referer") || "").slice(0, 180);
  const ua = (request.headers.get("User-Agent") || "").slice(0, 180);

  context.waitUntil(
    tursoExecute(
      env,
      "INSERT INTO vf_link_clicks (code, country, referrer, user_agent) VALUES (?, ?, ?, ?)",
      [code || "unknown", country, ref, ua]
    ).catch(() => {})
  );

  return Response.redirect(target, 302);
}
