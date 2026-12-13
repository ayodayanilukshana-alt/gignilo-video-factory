import { jsonResponse, requireAdmin, tursoExecute } from "../_turso.js";

function istToday() {
  const now = new Date(Date.now() + 5.5 * 3600 * 1000);
  return now.toISOString().slice(0, 10);
}

export async function onRequestGet({ request, env }) {
  const authErr = requireAdmin(request, env);
  if (authErr) return authErr;

  const url = new URL(request.url);
  const date = (url.searchParams.get("date") || istToday()).slice(0, 10);

  try {
    const [slots, videos, posts, links, clicks, metrics, runs] = await Promise.all([
      tursoExecute(env, "SELECT * FROM vf_slots ORDER BY enabled DESC, utc_time ASC"),
      tursoExecute(env, "SELECT * FROM vf_videos WHERE target_date = ? AND status != 'voided' ORDER BY id DESC", [date]),
      tursoExecute(env, "SELECT * FROM vf_posts WHERE target_date = ? AND status != 'void' ORDER BY id DESC", [date]),
      tursoExecute(env, "SELECT * FROM vf_links ORDER BY code ASC").catch(() => []),
      tursoExecute(
        env,
        "SELECT code, COUNT(*) AS total_clicks, SUM(CASE WHEN date(clicked_at) = date('now') THEN 1 ELSE 0 END) AS today_clicks, SUM(CASE WHEN clicked_at >= datetime('now', '-7 days') THEN 1 ELSE 0 END) AS week_clicks FROM vf_link_clicks GROUP BY code"
      ).catch(() => []),
      tursoExecute(env, "SELECT * FROM vf_metrics ORDER BY target_date DESC, id DESC LIMIT 40").catch(() => []),
      tursoExecute(env, "SELECT * FROM vf_daily_runs ORDER BY id DESC LIMIT 12").catch(() => []),
    ]);

    return jsonResponse({
      ok: true,
      date,
      slots,
      videos,
      posts,
      links,
      clicks,
      metrics,
      runs,
    });
  } catch (err) {
    return jsonResponse({ ok: false, error: String(err.message || err) }, 500);
  }
}
