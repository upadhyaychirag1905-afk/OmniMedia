from __future__ import annotations

from pathlib import Path
import requests
from omnimedia import config

PIXABAY_VIDEO_URL = "https://pixabay.com/api/videos/"


def fetch_stock_video(query: str, out_path: Path, min_width: int = 1280) -> Path:
    if not config.PIXABAY_API_KEY:
        raise RuntimeError("PIXABAY_API_KEY is not set. Add it to your .env file.")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    params = {
        "key": config.PIXABAY_API_KEY,
        "q": query,
        "per_page": 10,
        "safesearch": "true",
    }
    resp = requests.get(PIXABAY_VIDEO_URL, params=params, timeout=20)
    resp.raise_for_status()
    hits = resp.json().get("hits", [])

    if not hits and " " in query:
        fallback_query = query.split()[0]
        params["q"] = fallback_query
        resp = requests.get(PIXABAY_VIDEO_URL, params=params, timeout=20)
        resp.raise_for_status()
        hits = resp.json().get("hits", [])

    if not hits:
        raise LookupError(f"No Pixabay stock videos found for query: '{query}'")

    best_url: str | None = None
    for hit in hits:
        videos = hit.get("videos", {})
        for tier in ("large", "medium", "small", "tiny"):
            variant = videos.get(tier)
            if variant and variant.get("url") and variant.get("width", 0) >= min_width:
                best_url = variant["url"]
                break
        if best_url:
            break

    if not best_url:
        for hit in hits:
            for variant in hit.get("videos", {}).values():
                if isinstance(variant, dict) and variant.get("url"):
                    best_url = variant["url"]
                    break
            if best_url:
                break

    if not best_url:
        raise LookupError(f"Pixabay returned hits for '{query}' without downloadable video URLs.")

    video_resp = requests.get(best_url, stream=True, timeout=45)
    video_resp.raise_for_status()
    with open(out_path, "wb") as f:
        for chunk in video_resp.iter_content(chunk_size=65536):
            if chunk:
                f.write(chunk)

    return out_path
