import { jsonResponse, requireAdmin } from "../_turso.js";

export async function onRequestPost({ request, env }) {
  const authErr = requireAdmin(request, env);
  if (authErr) return authErr;

  const pat = (env.GH_WORKFLOW_PAT || env.MEDIA_REPO_PAT || "").trim();
  const repo = (env.FACTORY_REPO || "ayodayanilukshana-alt/gignilo-video-factory").trim();
  if (!pat) {
    return jsonResponse({ ok: false, error: "GH_WORKFLOW_PAT missing in Cloudflare Pages env" }, 500);
  }

  try {
    const body = await request.json();
    const workflow = String(body.workflow || "agent-studio.yml");
    const allowed = new Set(["agent-studio.yml", "daily-autopilot.yml", "phase1-test.yml"]);
    if (!allowed.has(workflow)) {
      return jsonResponse({ ok: false, error: "Workflow not allowed" }, 400);
    }

    const inputs = {};
    for (const [k, v] of Object.entries(body.inputs || {})) {
      inputs[k] = String(v);
    }

    const resp = await fetch(`https://api.github.com/repos/${repo}/actions/workflows/${workflow}/dispatches`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${pat}`,
        Accept: "application/vnd.github+json",
        "User-Agent": "GigniloStudioPanel/1.0",
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ ref: "main", inputs }),
    });

    if (resp.status !== 204) {
      const txt = await resp.text();
      return jsonResponse({ ok: false, error: `GitHub API ${resp.status}: ${txt.slice(0, 220)}` }, 502);
    }

    return jsonResponse({
      ok: true,
      workflow,
      inputs,
      actions_url: `https://github.com/${repo}/actions`,
    });
  } catch (err) {
    return jsonResponse({ ok: false, error: String(err.message || err) }, 500);
  }
}
