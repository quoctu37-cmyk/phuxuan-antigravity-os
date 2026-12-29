import hashlib
import os
import re
from pathlib import Path
from typing import Dict, List, Optional

import httpx

# Fast offline Vietnamese -> English visual keyword dictionary for Stock search
VN_TO_EN_MAP = {
    "tín dụng": "finance bank",
    "ngân hàng": "bank finance",
    "tiết kiệm": "saving money coins",
    "vay vốn": "business loan handshake",
    "tài chính": "finance growth",
    "tiền": "money cash",
    "nông nghiệp": "agriculture farm green field",
    "nông dân": "farmer rice field",
    "cánh đồng": "green rice field aerial",
    "chăn nuôi": "livestock farm",
    "kinh doanh": "small business shop",
    "buôn bán": "market shopping business",
    "cửa hàng": "retail shop",
    "gia đình": "happy family home",
    "nhà cửa": "modern house home",
    "tết": "vietnam festival lantern celebration",
    "cuối năm": "celebration fireworks city",
    "thành công": "business success sunrise",
    "đầu tư": "investment chart growth",
    "bất động sản": "real estate architecture",
    "xây dựng": "construction site architecture",
    "nhảy": "dance party club",
    "âm nhạc": "music dj party",
    "quán bar": "nightclub dj lights",
    "cà phê": "coffee shop chill",
    "thành phố": "city night lights",
    "bình yên": "peaceful sunset nature",
    "thiên nhiên": "nature landscape mountain",
    "biển": "ocean waves sunset",
    "công nghệ": "technology digital neon",
    "ô tô": "car driving highway",
    "du lịch": "travel landscape",
    "ẩm thực": "delicious food cooking",
    "sức khỏe": "fitness healthy lifestyle",
    "giáo dục": "studying books education",
}


def translate_vn_query(query: str) -> str:
    """Translate Vietnamese keywords to clean English visual search queries offline."""
    low = (query or "").lower().strip()
    if not low:
        return "cinematic business nature"
    matched: List[str] = []
    for vn, en in VN_TO_EN_MAP.items():
        if vn in low:
            matched.append(en)
    if matched:
        return " ".join(matched[:2])
    # If user already typed English words, keep ASCII words
    ascii_words = re.findall(r"[a-zA-Z0-9]+", low)
    if ascii_words:
        return " ".join(ascii_words[:4])
    return "cinematic lifestyle nature"


def search_pexels_videos(
    query: str,
    api_key: str,
    orientation: str = "portrait",
    per_page: int = 6,
) -> List[Dict]:
    """Search free HD videos from Pexels API."""
    if not api_key:
        return []
    en_query = translate_vn_query(query)
    headers = {"Authorization": api_key.strip()}
    params = {"query": en_query, "orientation": orientation, "per_page": per_page}
    with httpx.Client(timeout=15.0) as client:
        resp = client.get("https://api.pexels.com/videos/search", headers=headers, params=params)
        if resp.status_code != 200:
            raise RuntimeError(f"Pexels API lỗi ({resp.status_code}): Kiểm tra lại Free API Key.")
        data = resp.json()

    results = []
    for v in data.get("videos", []):
        files = v.get("video_files", [])
        # Pick best HD mp4 <= 1920px wide for fast download & sharp rendering
        mp4s = [f for f in files if f.get("file_type") == "video/mp4" and (f.get("width") or 0) >= 640]
        mp4s.sort(key=lambda x: abs((x.get("width") or 1080) - 1080))
        if not mp4s:
            continue
        chosen = mp4s[0]
        results.append({
            "source": "pexels",
            "id": str(v.get("id")),
            "duration": float(v.get("duration") or 5),
            "thumb": v.get("image", ""),
            "download_url": chosen.get("link"),
            "width": chosen.get("width"),
            "height": chosen.get("height"),
        })
    return results


def search_pixabay_videos(
    query: str,
    api_key: str,
    per_page: int = 6,
) -> List[Dict]:
    """Search free HD videos from Pixabay API."""
    if not api_key:
        return []
    en_query = translate_vn_query(query)
    params = {
        "key": api_key.strip(),
        "q": en_query,
        "per_page": max(3, min(20, per_page)),
        "safesearch": "true",
    }
    with httpx.Client(timeout=15.0) as client:
        resp = client.get("https://pixabay.com/api/videos/", params=params)
        if resp.status_code != 200:
            raise RuntimeError(f"Pixabay API lỗi ({resp.status_code}): Kiểm tra lại Free API Key.")
        data = resp.json()

    results = []
    for hit in data.get("hits", []):
        vids = hit.get("videos", {})
        chosen = vids.get("medium") or vids.get("large") or vids.get("small")
        if not chosen or not chosen.get("url"):
            continue
        results.append({
            "source": "pixabay",
            "id": str(hit.get("id")),
            "duration": float(hit.get("duration") or 6),
            "thumb": chosen.get("thumbnail", ""),
            "download_url": chosen.get("url"),
            "width": chosen.get("width"),
            "height": chosen.get("height"),
        })
    return results


def download_stock_video(url: str, cache_dir: str) -> str:
    """Download stock clip to local cache so repeated renders are instant."""
    os.makedirs(cache_dir, exist_ok=True)
    h = hashlib.md5(url.encode("utf-8")).hexdigest()[:14]
    out_file = os.path.join(cache_dir, f"stock_{h}.mp4")
    if os.path.exists(out_file) and os.path.getsize(out_file) > 10_000:
        return out_file

    with httpx.Client(timeout=60.0, follow_redirects=True) as client:
        with client.stream("GET", url) as resp:
            resp.raise_for_status()
            with open(out_file, "wb") as f:
                for chunk in resp.iter_bytes(chunk_size=65536):
                    f.write(chunk)
    return out_file


def fetch_stock_clips_for_script(
    query: str,
    count: int,
    aspect: str,
    cache_dir: str,
    pexels_key: str = "",
    pixabay_key: str = "",
) -> List[str]:
    """Fetch `count` free HD stock clips from Pexels/Pixabay and download locally."""
    orientation = "portrait" if aspect == "9:16" else ("square" if aspect == "1:1" else "landscape")
    items: List[Dict] = []
    if pexels_key:
        try:
            items.extend(search_pexels_videos(query, pexels_key, orientation=orientation, per_page=max(count + 2, 6)))
        except Exception:
            pass
    if len(items) < count and pixabay_key:
        try:
            items.extend(search_pixabay_videos(query, pixabay_key, per_page=max(count + 2, 6)))
        except Exception:
            pass

    downloaded: List[str] = []
    for item in items[:count]:
        try:
            path = download_stock_video(item["download_url"], cache_dir)
            downloaded.append(path)
        except Exception:
            continue
    return downloaded
