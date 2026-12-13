import { jsonResponse, requireAdmin, tursoExecute } from "../_turso.js";

export async function onRequestPost({ request, env }) {
  const authErr = requireAdmin(request, env);
  if (authErr) return authErr;

  try {
    const body = await request.json();
    const action = body.action;

    if (action === "mark_uploaded") {
      if (body.video_id) {
        await tursoExecute(env, "UPDATE vf_videos SET status = 'uploaded' WHERE id = ?", [Number(body.video_id)]);
      }
      if (body.post_id) {
        await tursoExecute(env, "UPDATE vf_posts SET status = 'posted' WHERE id = ?", [Number(body.post_id)]);
      }
      return jsonResponse({ ok: true, action });
    }

    if (action === "save_metric") {
      await tursoExecute(
        env,
        "INSERT INTO vf_metrics (video_id, slot_key, target_date, views, avg_pct_viewed, viewed_vs_swiped, shares_or_sends, saves, link_taps) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
          body.video_id ? Number(body.video_id) : null,
          String(body.slot_key || "tt_lk"),
          String(body.target_date || ""),
          Number(body.views || 0),
          Number(body.avg_pct_viewed || 0),
          Number(body.viewed_vs_swiped || 0),
          Number(body.shares_or_sends || 0),
          Number(body.saves || 0),
          Number(body.link_taps || 0),
        ]
      );
      return jsonResponse({ ok: true, action });
    }

    if (action === "update_link") {
      const code = String(body.code || "").trim();
      const targetUrl = String(body.target_url || "").trim();
      if (!code || !targetUrl.startsWith("https://")) {
        return jsonResponse({ ok: false, error: "Valid code and https:// target_url required" }, 400);
      }
      await tursoExecute(
        env,
        "INSERT INTO vf_links (code, slot_key, label, target_url, updated_at) VALUES (?, ?, ?, ?, datetime('now')) ON CONFLICT(code) DO UPDATE SET target_url = excluded.target_url, label = COALESCE(NULLIF(excluded.label, ''), vf_links.label), updated_at = datetime('now')",
        [code, String(body.slot_key || code.slice(0, 5)), String(body.label || code), targetUrl]
      );
      return jsonResponse({ ok: true, action, code, target_url: targetUrl });
    }

    return jsonResponse({ ok: false, error: `Unknown action: ${action}` }, 400);
  } catch (err) {
    return jsonResponse({ ok: false, error: String(err.message || err) }, 500);
  }
}
