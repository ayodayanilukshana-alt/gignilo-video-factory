import { type StudioEnv, tursoQuery } from "../_lib";

export const onRequestGet: PagesFunction<StudioEnv> = async ({ params, request, env }) => {
  const id = Number(params.id);
  const rows = await tursoQuery(env, "SELECT release_tag, asset_name, mp4_url FROM vf_videos WHERE id = ? LIMIT 1", [id]);
  if (!rows.length) return new Response("Video not found", { status: 404 });

  const v = rows[0];
  const dl = new URL(request.url).searchParams.get("dl") === "1";
  const assetUrl = String(v.mp4_url || "");
  if (!assetUrl) return new Response("Media not uploaded yet", { status: 404 });

  const upstream = await fetch(assetUrl, {
    headers: {
      Authorization: `Bearer ${env.MEDIA_REPO_PAT_READ}`,
      Accept: "application/octet-stream",
      "User-Agent": "gignilo-admin-studio",
      ...(request.headers.get("Range") ? { Range: request.headers.get("Range")! } : {}),
    },
    redirect: "follow",
  });

  const hdrs = new Headers(upstream.headers);
  hdrs.set("Content-Type", "video/mp4");
  if (dl) hdrs.set("Content-Disposition", `attachment; filename="${String(v.asset_name || `gignilo_${id}.mp4`)}"`);
  return new Response(upstream.body, { status: upstream.status, headers: hdrs });
};
