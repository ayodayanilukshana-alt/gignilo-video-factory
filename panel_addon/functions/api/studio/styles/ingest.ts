import { type StudioEnv, jsonRes } from "../_lib";

export const onRequestPost: PagesFunction<StudioEnv> = async ({ request, env }) => {
  const { ref_url, name } = (await request.json()) as { ref_url: string; name: string };
  if (!ref_url || !name) return jsonRes({ error: "ref_url and name required" }, 400);
  const r = await fetch(`https://api.github.com/repos/${env.GH_REPO}/actions/workflows/extract-style.yml/dispatches`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.GH_DISPATCH_TOKEN}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "gignilo-admin",
    },
    body: JSON.stringify({ ref: "main", inputs: { ref_url, name } }),
  });
  return r.status === 204 ? jsonRes({ ok: true }) : jsonRes({ error: "Dispatch failed", status: r.status }, 502);
};
