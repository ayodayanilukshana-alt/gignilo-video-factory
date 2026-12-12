import { type StudioEnv, jsonRes, localTodayIST, tursoQuery } from "./_lib";

export const onRequestGet: PagesFunction<StudioEnv> = async ({ request, env }) => {
  const url = new URL(request.url);
  const date = url.searchParams.get("date") || localTodayIST();
  const month = date.slice(0, 7);

  const [slots, videos, posts, styles, costRows] = await Promise.all([
    tursoQuery(env, "SELECT * FROM vf_slots ORDER BY local_time ASC"),
    tursoQuery(env, "SELECT v.*, s.name AS style_name FROM vf_videos v LEFT JOIN reference_styles s ON s.id = v.style_id WHERE v.target_date = ? AND v.status != 'voided' ORDER BY v.id DESC", [date]),
    tursoQuery(env, "SELECT * FROM vf_posts WHERE target_date = ? AND status != 'void' ORDER BY id DESC", [date]),
    tursoQuery(env, "SELECT id, name, status, enabled, use_count, last_used_at, contact_sheet_url FROM reference_styles ORDER BY id DESC"),
    tursoQuery(env, "SELECT COALESCE(SUM(wt), 0) AS total_wt FROM vf_cost_ledger WHERE day LIKE ?", [`${month}-%`]),
  ]);

  return jsonRes({ date, slots, videos, posts, styles, month_wt: Number(costRows[0]?.total_wt || 0) });
};
