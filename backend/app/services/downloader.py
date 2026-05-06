import os
import yt_dlp
from dataclasses import dataclass

from app.config import settings


@dataclass
class DownloadResult:
    caption: str
    title: str
    uploader: str
    hashtags: list[str]
    thumbnail_path: str | None


def download(url: str) -> DownloadResult:
    os.makedirs(settings.media_dir, exist_ok=True)

    ydl_opts = {
        "skip_download": True,
        "writethumbnail": True,
        "outtmpl": f"{settings.media_dir}/%(id)s.%(ext)s",
        "quiet": True,
        # WARNING: SSL verification disabled — temporary workaround for self-signed cert in chain (likely VPN).
        # Remove this before deploying or sharing. Proper fix: add your CA cert to Python's cert bundle.
        "nocheckcertificate": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)

    description = info.get("description") or ""
    title = info.get("title") or ""
    uploader = info.get("uploader") or ""

    hashtags = [
        tag.lstrip("#")
        for tag in description.split()
        if tag.startswith("#")
    ]

    # yt-dlp saves thumbnail as <id>.<ext> — find the file
    thumbnail_path = None
    video_id = info.get("id", "")
    for ext in ("jpg", "jpeg", "png", "webp"):
        candidate = os.path.join(settings.media_dir, f"{video_id}.{ext}")
        if os.path.exists(candidate):
            thumbnail_path = candidate
            break

    return DownloadResult(
        caption=description,
        title=title,
        uploader=uploader,
        hashtags=hashtags,
        thumbnail_path=thumbnail_path,
    )
