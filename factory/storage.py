import logging
import os
from pathlib import Path
import httpx

log = logging.getLogger("vf.storage")


def _gh_headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "gignilo-video-factory",
    }


def upload_to_media_release(file_path: Path, tag: str, asset_name: str | None = None) -> dict:
    repo = os.getenv("MEDIA_REPO", "").strip()
    token = (os.getenv("MEDIA_REPO_PAT") or os.getenv("STORE_TOKEN") or "").strip()
    if not repo or not token:
        log.warning("MEDIA_REPO / MEDIA_REPO_PAT missing — skipping Release upload")
        return {"uploaded": False, "url": ""}

    name = asset_name or file_path.name
    hdrs = _gh_headers(token)

    with httpx.Client(timeout=120) as client:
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

        for existing in rel.get("assets", []):
            if existing.get("name") == name:
                client.delete(f"https://api.github.com/repos/{repo}/releases/assets/{existing['id']}", headers=hdrs)

        ctype = (
            "video/mp4" if name.endswith(".mp4")
            else "image/jpeg" if name.endswith((".jpg", ".jpeg"))
            else "audio/wav" if name.endswith(".wav")
            else "application/octet-stream"
        )
        ur = client.post(f"{upload_url}?name={name}", headers={**hdrs, "Content-Type": ctype}, content=file_path.read_bytes())
        ur.raise_for_status()
        asset = ur.json()
        return {
            "uploaded": True,
            "asset_id": asset.get("id"),
            "api_url": asset.get("url"),
            "download_url": asset.get("browser_download_url"),
            "tag": tag,
            "name": name,
        }


def download_from_media_release(tag: str, asset_name: str, dest_path: Path) -> bool:
    """Downloads a private asset (e.g., sinhala_fonts.zip or reference MP4) from gignilo-media Releases."""
    repo = os.getenv("MEDIA_REPO", "").strip()
    token = (os.getenv("MEDIA_REPO_PAT") or os.getenv("STORE_TOKEN") or "").strip()
    if not repo or not token:
        return False
    hdrs = _gh_headers(token)
    try:
        with httpx.Client(timeout=120, follow_redirects=True) as client:
            r = client.get(f"https://api.github.com/repos/{repo}/releases/tags/{tag}", headers=hdrs)
            if r.status_code != 200:
                return False
            assets = r.json().get("assets") or []
            hit = next((a for a in assets if a.get("name") == asset_name), None)
            if not hit:
                return False
            dl = client.get(
                hit["url"],
                headers={"Authorization": f"Bearer {token}", "Accept": "application/octet-stream", "User-Agent": "gignilo-video-factory"},
            )
            dl.raise_for_status()
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            dest_path.write_bytes(dl.content)
            return True
    except Exception as e:
        log.warning("download_from_media_release(%s/%s) failed: %s", tag, asset_name, e)
        return False


def send_telegram_alert(message: str) -> None:
    bot_token = os.getenv("TG_ALERT_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TG_ALERT_CHAT_ID", "").strip()
    if not bot_token or not chat_id:
        return
    try:
        with httpx.Client(timeout=15) as client:
            client.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={"chat_id": chat_id, "text": message[:3900], "disable_web_page_preview": True},
            )
    except Exception as e:
        log.warning("Telegram alert failed: %s", e)
