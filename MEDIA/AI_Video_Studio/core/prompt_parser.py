import re
from typing import Dict, List


def _parse_time_to_sec(txt: str) -> float:
    txt = txt.strip().lower().replace("s", "").replace("giây", "").strip()
    if ":" in txt:
        parts = txt.split(":")
        if len(parts) == 2:
            return int(parts[0]) * 60 + float(parts[1])
    return float(txt)


def parse_vietnamese_edit_prompt(prompt: str) -> Dict:
    """
    100% Free Local Vietnamese Edit-Command Parser.
    Translates natural Vietnamese requests into exact studio parameters + human-readable summary.
    """
    raw = (prompt or "").strip()
    low = raw.lower()

    cfg: Dict = {}
    notes: List[str] = []

    if not raw:
        return {"config": cfg, "summary": ["Chưa có yêu cầu văn bản — giữ nguyên cài đặt hiện tại."]}

    # 1. Trim start / end: "cắt từ 2s đến 18s", "từ 0:03 - 0:20", "lấy 15 giây đầu"
    m_range = re.search(
        r"(?:từ|tu)\s*(\d+(?::\d+)?(?:\.\d+)?)\s*(?:s|giây|g)?\s*(?:đến|den|tới|toi|-|–)\s*(\d+(?::\d+)?(?:\.\d+)?)\s*(?:s|giây|g)?",
        low,
    )
    if m_range:
        s_sec = _parse_time_to_sec(m_range.group(1))
        e_sec = _parse_time_to_sec(m_range.group(2))
        if e_sec > s_sec:
            cfg["trim_start"] = s_sec
            cfg["trim_end"] = e_sec
            notes.append(f"Cắt đoạn từ {s_sec:.1f}s đến {e_sec:.1f}s")
    else:
        m_first = re.search(r"(?:lấy|lay|cắt|cat)\s*(\d+(?:\.\d+)?)\s*(?:s|giây)\s*(?:đầu|dau)", low)
        if m_first:
            dur = float(m_first.group(1))
            cfg["trim_start"] = 0.0
            cfg["trim_end"] = dur
            notes.append(f"Lấy {dur:.1f} giây đầu tiên")

    # 2. Anti-duplication / TikTok skill
    if any(k in low for k in ["lách", "lach", "bản quyền", "ban quyen", "trùng lặp", "trung lap", "lên trend", "len trend", "tiktok skill"]):
        cfg["anti_dup"] = True
        notes.append("Bật chế độ Lách kiểm duyệt TikTok nâng cao (zoom, lật gương, nhiễu động, đổi pitch, xóa metadata)")

    # 3. Mirror
    if any(k in low for k in ["lật gương", "lat guong", "lật ngang", "mirror", "đảo chiều"]):
        cfg["mirror"] = True
        notes.append("Lật gương khung hình (hflip)")

    # 4. Speed
    m_spd = re.search(r"(?:tốc độ|toc do|tăng tốc|tang toc|nhanh|chậm|cham)\s*(?:lên|len|lại|lai)?\s*(\d+(?:\.\d+)?)\s*(x|%)?", low)
    if m_spd:
        val = float(m_spd.group(1))
        unit = m_spd.group(2) or ""
        if unit == "%" or val > 4:
            if "chậm" in m_spd.group(0) or "cham" in m_spd.group(0):
                spd = max(0.5, round(1.0 - val / 100.0, 2))
            else:
                spd = min(2.0, round(1.0 + val / 100.0, 2))
        else:
            spd = min(2.0, max(0.5, val))
        cfg["speed"] = spd
        notes.append(f"Điều chỉnh tốc độ video: {spd}x")

    # 5. Aspect ratio & framing
    if any(k in low for k in ["16:9", "ngang", "youtube"]):
        cfg["aspect"] = "16:9"
        notes.append("Khung hình ngang 16:9 (YouTube / Facebook)")
    elif any(k in low for k in ["1:1", "vuông", "vuong"]):
        cfg["aspect"] = "1:1"
        notes.append("Khung hình vuông 1:1 (Facebook Feed)")
    elif any(k in low for k in ["9:16", "dọc", "doc", "tiktok", "reels", "shorts"]):
        cfg["aspect"] = "9:16"
        notes.append("Khung hình dọc 9:16 (TikTok / Reels)")

    if any(k in low for k in ["nền mờ", "nen mo", "blur", "giữ nguyên", "banner", "không cắt chữ"]):
        cfg["fit_mode"] = "blur_bg"
        notes.append("Chế độ khung điện ảnh nền mờ (giữ nguyên 100% ảnh/banner)")

    # 6. Color grading
    if any(k in low for k in ["điện ảnh", "dien anh", "cinematic"]):
        cfg["color_grade"] = "cinematic"
        notes.append("Chỉnh màu Điện ảnh (Cinematic)")
    elif any(k in low for k in ["rực rỡ", "ruc ro", "sống động", "tươi", "vivid"]):
        cfg["color_grade"] = "vivid"
        notes.append("Chỉnh màu Rực rỡ sắc nét (Vivid)")
    elif any(k in low for k in ["sáng", "sang", "chuyên nghiệp", "sạch", "quảng bá"]):
        cfg["color_grade"] = "bright_clean"
        notes.append("Chỉnh màu Sáng sạch chuyên nghiệp")
    elif any(k in low for k in ["bar", "club", "ấm", "đêm"]):
        cfg["color_grade"] = "warm_club"
        notes.append("Chỉnh màu Sân khấu / Club")

    # 7. Subtitles / Running text
    if any(k in low for k in ["không chữ", "khong chu", "tắt chữ", "tat chu", "không phụ đề", "tắt phụ đề"]):
        cfg["sub_mode"] = "none"
        notes.append("Tắt chạy chữ / phụ đề")
    elif any(k in low for k in ["karaoke", "từng từ", "chạy chữ", "chay chu", "capcut", "nổi bật"]):
        cfg["sub_mode"] = "karaoke_viral"
        notes.append("Bật chạy chữ Karaoke nổi từng từ (chuẩn CapCut)")
    elif any(k in low for k in ["hộp", "tin tức", "chuyên nghiệp", "phụ đề"]):
        cfg["sub_mode"] = "clean_box"
        notes.append("Bật phụ đề hộp nền mờ chuyên nghiệp")

    # Subtitle highlight color
    if "xanh ngọc" in low or "tài chính" in low:
        cfg["highlight_color"] = "emerald"
    elif "xanh" in low:
        cfg["highlight_color"] = "neon_cyan"
    elif "cam" in low or "đỏ" in low:
        cfg["highlight_color"] = "orange"
    elif "vàng" in low or "vang" in low:
        cfg["highlight_color"] = "gold"

    # Subtitle position
    if "giữa" in low or "giua" in low:
        cfg["sub_position"] = "center"
    elif "trên" in low:
        cfg["sub_position"] = "top"
    elif "dưới" in low or "duoi" in low:
        cfg["sub_position"] = "bottom"

    # 8. Hook text: look for 'hook: ...' or quoted text after hook
    m_hook = re.search(r"(?:hook|tiêu đề đầu|chữ đầu)\s*(?:\d+\s*(?:s|giây))?\s*[:\-]\s*[\"“']?([^\"”'\n,;]+)[\"”']?", raw, re.IGNORECASE)
    if m_hook:
        cfg["hook_text"] = m_hook.group(1).strip()
        notes.append(f"Chèn tiêu đề Hook đầu video: \"{cfg['hook_text']}\"")

    # 9. Marquee text: 'chạy ngang: ...' or 'hotline: ...'
    m_marq = re.search(r"(?:chạy ngang|chay ngang|chữ chạy đáy|ticker)\s*[:\-]\s*[\"“']?([^\"”'\n]+)[\"”']?", raw, re.IGNORECASE)
    if m_marq:
        cfg["marquee_text"] = m_marq.group(1).strip()
        notes.append(f"Bật dòng chữ chạy ngang đáy màn hình: \"{cfg['marquee_text']}\"")

    # 10. Audio controls
    if any(k in low for k in ["tắt tiếng gốc", "tat tieng goc", "tắt âm gốc", "mute"]):
        cfg["orig_audio_volume"] = 0.0
        notes.append("Tắt âm thanh gốc của video")

    m_mvol = re.search(r"(?:nhạc nền|nhac nen|nhạc)\s*(?:nhỏ|nho)?\s*(\d+)\s*%", low)
    if m_mvol:
        v = min(100, max(0, int(m_mvol.group(1))))
        cfg["music_volume"] = round(v / 100.0, 2)
        notes.append(f"Âm lượng nhạc nền: {v}%")
    elif "nhạc nhẹ" in low or "nhac nhe" in low:
        cfg["music_volume"] = 0.18
        notes.append("Nhạc nền nhẹ dịu (18%)")

    # 11. Transitions
    if any(k in low for k in ["chuyển cảnh trượt", "trượt mượt"]):
        cfg["transition"] = "smoothleft"
        notes.append("Chuyển cảnh trượt ngang mượt mà")
    elif any(k in low for k in ["chuyển cảnh mờ", "fade"]):
        cfg["transition"] = "fade"
        notes.append("Chuyển cảnh mờ dần (Fade) êm mắt")

    if not notes:
        notes.append("Đã ghi nhận mô tả. Anh có thể tinh chỉnh thêm các nút bên dưới trước khi bấm Xuất Video.")

    return {"config": cfg, "summary": notes}
