import { jsonResponse, requireAdmin } from "../_turso.js";

/**
 * Secure proxy to stream or download private GitHub Release MP4s & cover JPGs
 * without ever exposing MEDIA_REPO_PAT to the browser!
 */
export async function onRequestGet({ request, env }) {
  const authErr = requireAdmin(request, env);
  if (authErr) return authErr;

  const url = new URL(request.url);
  const assetUrl = (url.searchParams.get("url") || "").trim();
  const download = url.searchParams.get("dl") === "1";
  const filename = (url.searchParams.get("name") || "gignilo_video.mp4").replace(/[^a-zA-Z0-9._-]/g, "_");
  const pat = (env.MEDIA_REPO_PAT || env.GH_WORKFLOW_PAT || "").trim();

  if (!assetUrl || !assetUrl.startsWith("https://")) {
    return jsonResponse({ ok: false, error: "Valid asset url required" }, 400);
  }
  const allowedHost = assetUrl.startsWith("https://api.github.com/") || assetUrl.startsWith("https://github.com/");
  if (!allowedHost) {
    return jsonResponse({ ok: false, error: "Host not allowed" }, 403);
  }

  const headers = {
    "User-Agent": "GigniloStudioPanel/1.0",
    Accept: assetUrl.includes("api.github.com") ? "application/octet-stream" : "*/*",
  };
  if (pat) headers.Authorization = `Bearer ${pat}`;
  const rangeHdr = request.headers.get("Range");
  if (rangeHdr) headers.Range = rangeHdr;

  const upstream = await fetch(assetUrl, { headers, redirect: "follow" });
  if (!upstream.ok && upstream.status !== 206) {
    return jsonResponse({ ok: false, error: `Media upstream HTTP ${upstream.status}` }, upstream.status);
  }

  const outHeaders = new Headers();
  const isJpg = filename.endsWith(".jpg") || filename.endsWith(".jpeg");
  outHeaders.set("Content-Type", isJpg ? "image/jpeg" : "video/mp4");
  if (upstream.headers.get("Content-Length")) outHeaders.set("Content-Length", upstream.headers.get("Content-Length"));
  if (upstream.headers.get("Content-Range")) outHeaders.set("Content-Range", upstream.headers.get("Content-Range"));
  outHeaders.set("Accept-Ranges", "bytes");
  outHeaders.set("Cache-Control", "private, max-age=600");
  if (download) {
    outHeaders.set("Content-Disposition", `attachment; filename="${filename}"`);
  }

  return new Response(upstream.body, { status: upstream.status, headers: outHeaders });
}
