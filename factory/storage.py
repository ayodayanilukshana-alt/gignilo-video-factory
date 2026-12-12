import logging
import os
from pathlib import Path
import httpx

log = logging.getLogger("vf.storage")


def upload_to_media_release(file_path: Path, tag: str, asset_name: str | None = None) -> dict:
    """Uploads MP4/audio/cover asset to private GitHub repo Release (zero-card storage)."""
    repo = os.getenv("MEDIA_REPO", "").strip()
    token = (os.getenv("MEDIA_REPO_PAT") or os.getenv("STORE_TOKEN") or "").strip()
    if not repo or not token:
        log.warning("MEDIA_REPO / MEDIA_REPO_PAT not configured — skipping Release upload (file stays in Actions artifact)")
        return {"uploaded": False, "url": ""}

    name = asset_name or file_path.name
    hdrs = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "gignilo-video-factory",
    }

    with httpx.Client(timeout=120) as client:
        # 1. Get or create release for tag (e.g. v-20261212)
        r = client.get(f"https://api.github.com/repos/{repo}/releases/tags/{tag}", headers=hdrs)
        if r.status_code == 404:
            r = client.post(
                f"https://api.github.com/repos/{repo}/releases",
                headers=hdrs,
                json={"tag_name": tag, "name": tag, "draft": False, "prerelease": False},
            )
            r.raise_for_status()
        else:
            r.raise_for_status()
        rel = r.json()
        upload_url = rel["upload_url"].split("{")[0]

        # 2. Delete existing asset with same name (idempotent re-runs!)
        for existing in rel.get("assets", []):
            if existing.get("name") == name:
                client.delete(f"https://api.github.com/repos/{repo}/releases/assets/{existing['id']}", headers=hdrs)

        # 3. Upload binary asset
        ctype = "video/mp4" if name.endswith(".mp4") else ("audio/wav" if name.endswith(".wav") else "application/octet-stream")
        up_hdrs = {**hdrs, "Content-Type": ctype}
        ur = client.post(f"{upload_url}?name={name}", headers=up_hdrs, content=file_path.read_bytes())
        ur.raise_for_status()
        asset = ur.json()
        log.info("Uploaded %s to %s release %s (asset_id=%s)", name, repo, tag, asset.get("id"))
        return {
            "uploaded": True,
            "asset_id": asset.get("id"),
            "api_url": asset.get("url"),
            "download_url": asset.get("browser_download_url"),
            "tag": tag,
            "name": name,
        }
