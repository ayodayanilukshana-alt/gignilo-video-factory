import { type StudioEnv, hmacHex, jsonRes, localTodayIST, tursoQuery } from "./_lib";

export const onRequestPost: PagesFunction<StudioEnv> = async ({ request, env }) => {
  const body = (await request.json()) as { slot_key: string; target_date?: string; mode?: string };
  const slot_key = String(body.slot_key || "tt_lk");
  const target_date = String(body.target_date || localTodayIST());
  const mode = ["new_story", "new_style", "rerender"].includes(String(body.mode)) ? String(body.mode) : "new_story";

  const cnt = await tursoQuery(env, "SELECT COUNT(*) AS n FROM vf_videos WHERE slot_key=? AND target_date=?", [slot_key, target_date]);
  if (Number(cnt[0]?.n || 0) >= 4) return jsonRes({ error: "Daily regeneration limit (4) reached for this slot" }, 429);

  const created_at = Math.floor(Date.now() / 1000);
  const nonce = crypto.randomUUID();
  const argsJson = JSON.stringify({ slot_key, target_date, mode });
  const sig = await hmacHex(env.ADMIN_HMAC_SECRET, `vf.regen|${argsJson}|${created_at}|${nonce}`);

  // Matches live V1.5 admin_commands schema (cmd, args, nonce, created_at, created_by, sig, status)
  await tursoQuery(
    env,
    "INSERT INTO admin_commands (cmd, args, nonce, created_at, created_by, sig, status) VALUES ('vf.regen', ?, ?, ?, 'studio_panel', ?, 'done')",
    [argsJson, nonce, created_at, sig]
  );

  const r = await fetch(`https://api.github.com/repos/${env.GH_REPO}/actions/workflows/factory.yml/dispatches`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.GH_DISPATCH_TOKEN}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "gignilo-admin",
    },
    body: JSON.stringify({ ref: "main", inputs: { job: slot_key, target_date, mode, fps: "30" } }),
  });

  return r.status === 204 ? jsonRes({ ok: true, dispatched: slot_key }) : jsonRes({ error: "GitHub dispatch failed", status: r.status }, 502);
};
