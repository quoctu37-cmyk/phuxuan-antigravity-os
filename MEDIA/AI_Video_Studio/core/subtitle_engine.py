import asyncio
import base64
import email.utils
import math
import os
import re
import time
from typing import Dict, List, Optional, Tuple

import edge_tts
from edge_tts import drm
import httpx

from core.video_engine import probe_media

# Free fallback Vietnamese voices (Edge-TTS)
VOICES = {
    "nu_mien_nam": {"id": "vi-VN-HoaiMyNeural", "label": "Nữ - Hoài My (Edge-TTS Miễn phí)"},
    "nam_mien_nam": {"id": "vi-VN-NamMinhNeural", "label": "Nam - Nam Minh (Edge-TTS Miễn phí)"},
}

# Built-in default ElevenLabs voices that read Vietnamese smoothly with Multilingual v2 / Flash v2.5
ELEVENLABS_DEFAULT_VOICES = [
    {"voice_id": "21m00Tcm4TlvDq8ikWAM", "name": "Rachel — Nữ ấm áp, tự nhiên (Khuyên dùng)", "category": "premade"},
    {"voice_id": "9BWtsMINqrJLrRacOk9x", "name": "Aria — Nữ trẻ trung, năng động (Review TikTok)", "category": "premade"},
    {"voice_id": "EXAVITQu4vr4xnSDxMaL", "name": "Sarah — Nữ nhẹ nhàng, truyền cảm", "category": "premade"},
    {"voice_id": "pNInz6obpgDQGcFmaJgB", "name": "Adam — Nam trầm ấm, uy tín (Tài chính/Review)", "category": "premade"},
    {"voice_id": "CwhRBWXzGAHq8TQ4Fs17", "name": "Roger — Nam đĩnh đạc, chuyên nghiệp", "category": "premade"},
    {"voice_id": "nPczCjzI2devNBz1zQrb", "name": "Brian — Nam sâu lắng, kể chuyện cuốn hút", "category": "premade"},
]

ELEVENLABS_MODELS = {
    "eleven_flash_v2_5": "Flash v2.5 — Nhanh, mượt & Tiết kiệm 2x gói Free (Khuyên dùng)",
    "eleven_multilingual_v2": "Multilingual v2 — Cảm xúc sâu, tự nhiên như người thật 99%",
}

# ASS colors are &HAABBGGRR (reversed RGB!)
HIGHLIGHT_COLORS = {
    "gold": "&H0000D7FF",      # #FFD700 Vàng Gold nổi bật
    "neon_cyan": "&H00D4F500", # #00F5D4 Xanh Neon hiện đại
    "orange": "&H001673F9",    # #F97316 Cam rực rỡ
    "emerald": "&H0081B910",   # #10B981 Xanh Ngọc (hợp tài chính/tín dụng)
    "white": "&H00FFFFFF",     # Trắng tinh khiết
}

_WHISPER_MODEL = None
_CLOCK_SYNCED = False


def sync_edge_tts_clock(force: bool = False) -> None:
    """Sync edge-tts DRM clock skew against Bing server header to avoid 403 errors."""
    global _CLOCK_SYNCED
    if _CLOCK_SYNCED and not force:
        return
    try:
        r = httpx.head("https://www.bing.com", timeout=5.0)
        srv_date = r.headers.get("date")
        if srv_date:
            srv_ts = email.utils.parsedate_to_datetime(srv_date).timestamp()
            skew = srv_ts - time.time()
            drm.DRM.adj_clock_skew_seconds(skew)
            _CLOCK_SYNCED = True
    except Exception:
        pass


def _clean_text_for_tts(text: str) -> str:
    cleaned = re.sub(r"[*_`~#•▪●■►➤👉👇📞📍🏠💰🚜🌾💡🔥✨⚡🌟🎯🎬💚🤝📩]", " ", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _fallback_word_timings(text: str, duration: float, offset: float = 0.25) -> List[Dict]:
    """Distribute word timings proportionally by character length when WordBoundary is unavailable."""
    words = [w for w in re.split(r"\s+", text.strip()) if w]
    if not words:
        return []
    weights = [max(2, len(w)) + (3 if w[-1] in ".!?,;:" else 0) for w in words]
    total_w = sum(weights)
    usable_dur = max(0.5, duration - 0.1)
    cur = offset
    result = []
    for w, wt in zip(words, weights):
        seg = usable_dur * (wt / total_w)
        result.append({"word": w, "start": cur, "end": cur + seg})
        cur += seg
    return result


# ================= ELEVENLABS HUMAN-LIKE TTS =================

def list_elevenlabs_voices(api_key: str) -> List[Dict]:
    """Fetch all voices available in the user's ElevenLabs account (cloned, library, premade)."""
    if not api_key or not api_key.strip():
        return ELEVENLABS_DEFAULT_VOICES

    headers = {"xi-api-key": api_key.strip()}
    with httpx.Client(timeout=15.0) as client:
        resp = client.get("https://api.elevenlabs.io/v1/voices", headers=headers)
        if resp.status_code == 401:
            raise RuntimeError("ElevenLabs API Key không hợp lệ hoặc đã hết hạn.")
        resp.raise_for_status()
        data = resp.json()

    voices = []
    # Put user's custom/cloned/Vietnamese library voices at the very top!
    raw_voices = data.get("voices", [])
    raw_voices.sort(key=lambda v: 0 if v.get("category") in ("cloned", "generated", "professional") else 1)

    for v in raw_voices:
        vid = v.get("voice_id")
        name = v.get("name", "Unnamed")
        cat = v.get("category", "premade")
        labels = v.get("labels") or {}
        accent = labels.get("accent") or labels.get("language") or ""
        tag = f" [{cat.upper()}]" if cat != "premade" else ""
        acc_txt = f" · {accent}" if accent else ""
        voices.append({
            "voice_id": vid,
            "name": f"{name}{tag}{acc_txt}",
            "category": cat,
            "preview_url": v.get("preview_url", ""),
        })

    return voices if voices else ELEVENLABS_DEFAULT_VOICES


def _alignment_to_word_timings(alignment: Dict, lead_in_offset: float = 0.25) -> List[Dict]:
    """Convert ElevenLabs character-level alignment into exact Vietnamese word timings."""
    chars = alignment.get("characters") or []
    starts = alignment.get("character_start_times_seconds") or []
    ends = alignment.get("character_end_times_seconds") or []
    if not chars or len(chars) != len(starts) or len(chars) != len(ends):
        return []

    words: List[Dict] = []
    buf: List[str] = []
    w_start: Optional[float] = None
    w_end: float = 0.0

    for ch, s, e in zip(chars, starts, ends):
        if ch.isspace():
            if buf and w_start is not None:
                words.append({
                    "word": "".join(buf),
                    "start": float(w_start) + lead_in_offset,
                    "end": max(float(w_start) + 0.06, float(w_end)) + lead_in_offset,
                })
                buf = []
                w_start = None
        else:
            if w_start is None:
                w_start = float(s)
            buf.append(ch)
            w_end = float(e)

    if buf and w_start is not None:
        words.append({
            "word": "".join(buf),
            "start": float(w_start) + lead_in_offset,
            "end": max(float(w_start) + 0.06, float(w_end)) + lead_in_offset,
        })
    return words


def synthesize_elevenlabs_with_timings(
    text: str,
    out_audio_path: str,
    api_key: str,
    voice_id: str = "21m00Tcm4TlvDq8ikWAM",
    model_id: str = "eleven_flash_v2_5",
    stability: float = 0.45,
    similarity_boost: float = 0.78,
    style: float = 0.25,
    speed: float = 1.0,
    lead_in_offset: float = 0.25,
) -> Tuple[str, float, List[Dict], str]:
    """
    Generate ultra-realistic human-like Vietnamese speech via ElevenLabs API
    with exact character->word timestamps for flawless Karaoke synchronization.
    """
    if not api_key or not api_key.strip():
        raise ValueError("Chưa có ElevenLabs API Key! Anh hãy bấm nút '⚙️ Cài đặt Giọng & Stock' góc trên phải để dán Key miễn phí.")

    clean_text = _clean_text_for_tts(text)
    if not clean_text:
        raise ValueError("Nội dung lời văn không được để trống.")

    vid = (voice_id or "21m00Tcm4TlvDq8ikWAM").strip()
    clamped_speed = min(1.2, max(0.7, float(speed or 1.0)))

    headers = {
        "xi-api-key": api_key.strip(),
        "Content-Type": "application/json",
    }
    payload = {
        "text": clean_text,
        "model_id": model_id or "eleven_flash_v2_5",
        "voice_settings": {
            "stability": min(1.0, max(0.0, float(stability))),
            "similarity_boost": min(1.0, max(0.0, float(similarity_boost))),
            "style": min(1.0, max(0.0, float(style))),
            "use_speaker_boost": True,
            "speed": clamped_speed,
        },
    }

    url_ts = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128"
    timings: List[Dict] = []

    with httpx.Client(timeout=60.0) as client:
        resp = client.post(url_ts, headers=headers, json=payload)
        if resp.status_code == 401:
            raise RuntimeError("ElevenLabs API Key không hợp lệ. Vui lòng kiểm tra lại Key trong phần Cài đặt.")
        if resp.status_code == 402 or resp.status_code == 429:
            raise RuntimeError("Tài khoản ElevenLabs tạm hết ký tự miễn phí tháng này hoặc đang giới hạn tốc độ.")
        if resp.status_code == 200:
            data = resp.json()
            audio_b64 = data.get("audio_base64")
            if not audio_b64:
                raise RuntimeError("ElevenLabs không trả về dữ liệu audio.")
            with open(out_audio_path, "wb") as f:
                f.write(base64.b64decode(audio_b64))
            alignment = data.get("normalized_alignment") or data.get("alignment") or {}
            timings = _alignment_to_word_timings(alignment, lead_in_offset=lead_in_offset)
        else:
            # Fallback to standard audio endpoint if with-timestamps fails for a specific voice/model
            url_std = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128"
            resp2 = client.post(url_std, headers=headers, json=payload)
            if resp2.status_code != 200:
                detail = resp2.text[:240]
                raise RuntimeError(f"ElevenLabs lỗi ({resp2.status_code}): {detail}")
            with open(out_audio_path, "wb") as f:
                f.write(resp2.content)

    duration = probe_media(out_audio_path)["duration"]
    if not timings:
        timings = _fallback_word_timings(clean_text, duration, offset=lead_in_offset)

    return out_audio_path, duration, timings, f"ElevenLabs ({model_id})"


# ================= FREE EDGE-TTS / FALLBACK =================

async def _synthesize_edge_async(
    text: str, voice_id: str, rate_pct: int, pitch_hz: int, out_audio_path: str
) -> List[Dict]:
    sync_edge_tts_clock()
    rate_str = f"{rate_pct:+d}%"
    pitch_str = f"{pitch_hz:+d}Hz"

    communicate = edge_tts.Communicate(
        text, voice_id, rate=rate_str, pitch=pitch_str, boundary="WordBoundary"
    )
    timings: List[Dict] = []
    audio_bytes = bytearray()

    async for chunk in communicate.stream():
        ctype = chunk.get("type")
        if ctype == "audio":
            audio_bytes.extend(chunk["data"])
        elif ctype == "WordBoundary":
            start_s = chunk["offset"] / 1e7
            dur_s = chunk["duration"] / 1e7
            word = (chunk.get("text") or "").strip()
            if word:
                timings.append({"word": word, "start": start_s, "end": start_s + max(0.08, dur_s)})

    if not audio_bytes:
        raise RuntimeError("Edge-TTS không trả về dữ liệu âm thanh.")

    with open(out_audio_path, "wb") as f:
        f.write(audio_bytes)
    return timings


def synthesize_tts_with_timings(
    text: str,
    out_audio_path: str,
    voice_key: str = "nu_mien_nam",
    rate_pct: int = 0,
    pitch_hz: int = 0,
    lead_in_offset: float = 0.25,
    tts_provider: str = "edge",
    elevenlabs_api_key: str = "",
    elevenlabs_voice_id: str = "21m00Tcm4TlvDq8ikWAM",
    elevenlabs_model_id: str = "eleven_flash_v2_5",
    elevenlabs_stability: float = 0.45,
    elevenlabs_style: float = 0.25,
) -> Tuple[str, float, List[Dict], str]:
    """
    Unified TTS router:
    - tts_provider == 'elevenlabs': Ultra-realistic human-like speech with exact timestamps.
    - tts_provider == 'edge': Free Edge-TTS with automatic retry & clear engine label.
    """
    if tts_provider == "elevenlabs":
        # Convert rate_pct (-20..+25) into ElevenLabs speed (0.8..1.2)
        el_speed = round(1.0 + (rate_pct / 100.0), 2)
        return synthesize_elevenlabs_with_timings(
            text=text,
            out_audio_path=out_audio_path,
            api_key=elevenlabs_api_key,
            voice_id=elevenlabs_voice_id,
            model_id=elevenlabs_model_id,
            stability=elevenlabs_stability,
            style=elevenlabs_style,
            speed=el_speed,
            lead_in_offset=lead_in_offset,
        )

    voice_id = VOICES.get(voice_key, VOICES["nu_mien_nam"])["id"]
    clean_text = _clean_text_for_tts(text)
    if not clean_text:
        raise ValueError("Nội dung lời văn không được để trống.")

    timings: List[Dict] = []
    used_engine = f"Edge-TTS ({voice_id})"
    edge_ok = False

    # Try Edge-TTS with 2 retries + alternate voice fallback before touching gTTS
    for attempt in range(2):
        try:
            if attempt > 0:
                sync_edge_tts_clock(force=True)
                time.sleep(1.2)
            timings = asyncio.run(
                _synthesize_edge_async(clean_text, voice_id, rate_pct, pitch_hz, out_audio_path)
            )
            edge_ok = True
            break
        except Exception:
            continue

    if not edge_ok:
        # Fallback to gTTS so render doesn't crash, but explicitly label it
        from gtts import gTTS
        tts = gTTS(text=clean_text, lang="vi", slow=(rate_pct < -15))
        tts.save(out_audio_path)
        timings = []
        used_engine = "gTTS Dự phòng (Edge-TTS tạm nghẽn)"

    duration = probe_media(out_audio_path)["duration"]
    if not timings:
        timings = _fallback_word_timings(clean_text, duration, offset=lead_in_offset)
    else:
        for t in timings:
            t["start"] += lead_in_offset
            t["end"] += lead_in_offset

    return out_audio_path, duration, timings, used_engine


def transcribe_video_words(media_path: str, language: str = "vi") -> List[Dict]:
    """
    Offline speech-to-text with word-level timestamps using faster-whisper on CPU (int8).
    """
    global _WHISPER_MODEL
    from faster_whisper import WhisperModel

    if _WHISPER_MODEL is None:
        _WHISPER_MODEL = WhisperModel("base", device="cpu", compute_type="int8")

    segments, _ = _WHISPER_MODEL.transcribe(
        media_path,
        language=language,
        word_timestamps=True,
        vad_filter=True,
    )
    words: List[Dict] = []
    for seg in segments:
        if seg.words:
            for w in seg.words:
                txt = (w.word or "").strip()
                if txt:
                    words.append({"word": txt, "start": float(w.start), "end": float(w.end)})
        else:
            txt = (seg.text or "").strip()
            if txt:
                words.extend(_fallback_word_timings(txt, float(seg.end - seg.start), offset=float(seg.start)))
    return words


def _fmt_ass_time(seconds: float) -> str:
    seconds = max(0.0, float(seconds))
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = int(round((seconds - math.floor(seconds)) * 100))
    if cs >= 100:
        cs = 99
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _escape_ass(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}").replace("\n", "\\N")


def _group_words_into_phrases(
    words: List[Dict], max_words: int = 5, max_chars: int = 28
) -> List[List[Dict]]:
    if not words:
        return []
    phrases: List[List[Dict]] = []
    buf: List[Dict] = []
    buf_chars = 0

    for w in words:
        word_txt = w["word"]
        if buf and (w["start"] - buf[-1]["end"]) > 0.45:
            phrases.append(buf)
            buf = []
            buf_chars = 0

        buf.append(w)
        buf_chars += len(word_txt) + 1

        ends_punct = word_txt[-1] in ".!?,;:" if word_txt else False
        if len(buf) >= max_words or buf_chars >= max_chars or (ends_punct and len(buf) >= 2):
            phrases.append(buf)
            buf = []
            buf_chars = 0

    if buf:
        phrases.append(buf)
    return phrases


def _wrap_text(text: str, max_chars_per_line: int = 26) -> str:
    words = text.split()
    lines, cur = [], []
    cur_len = 0
    for w in words:
        if cur and cur_len + len(w) + 1 > max_chars_per_line:
            lines.append(" ".join(cur))
            cur = [w]
            cur_len = len(w)
        else:
            cur.append(w)
            cur_len += len(w) + (1 if cur_len else 0)
    if cur:
        lines.append(" ".join(cur))
    return "\\N".join(lines)


def build_ass_subtitle(
    out_ass_path: str,
    width: int,
    height: int,
    total_duration: float,
    words: Optional[List[Dict]] = None,
    sub_mode: str = "karaoke_viral",
    highlight_color: str = "gold",
    position: str = "bottom",
    font_size_scale: float = 1.0,
    hook_text: str = "",
    hook_duration: float = 3.2,
    marquee_text: str = "",
) -> Optional[str]:
    has_subs = sub_mode != "none" and bool(words)
    has_hook = bool((hook_text or "").strip())
    has_marquee = bool((marquee_text or "").strip())

    if not (has_subs or has_hook or has_marquee):
        return None

    is_vertical = height > width
    base_unit = min(width, height)
    hl_hex = HIGHLIGHT_COLORS.get(highlight_color, HIGHLIGHT_COLORS["gold"])

    margin_lr = int(width * 0.08)
    if position == "top":
        alignment = 8
        margin_v = int(height * 0.14)
    elif position == "center":
        alignment = 5
        margin_v = 0
    else:
        alignment = 2
        margin_v = int(height * (0.20 if is_vertical else 0.10))
        if has_marquee:
            margin_v = max(margin_v, int(height * (0.22 if is_vertical else 0.13)))

    if sub_mode == "karaoke_viral":
        fsize = int(base_unit * 0.068 * font_size_scale)
        border_style = 1
        outline = max(3, int(base_unit * 0.0055))
        shadow = max(2, int(base_unit * 0.0035))
        back_col = "&H80000000"
        bold = -1
    elif sub_mode == "clean_box":
        fsize = int(base_unit * 0.056 * font_size_scale)
        border_style = 3
        outline = max(8, int(base_unit * 0.014))
        shadow = 0
        back_col = "&H55101828"
        bold = -1
    else:
        fsize = int(base_unit * 0.052 * font_size_scale)
        border_style = 1
        outline = max(2, int(base_unit * 0.003))
        shadow = max(2, int(base_unit * 0.004))
        back_col = "&H90000000"
        bold = 0

    hook_fsize = int(base_unit * 0.058)
    hook_margin_v = int(height * (0.075 if is_vertical else 0.065))
    marquee_fsize = int(base_unit * 0.040)
    marquee_bar_h = int(marquee_fsize * 1.85)
    marquee_y = height - int(marquee_bar_h * 0.52)

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: MainSub,Segoe UI,{fsize},&H00FFFFFF,{hl_hex},&H000A0A0A,{back_col},{bold},0,0,0,100,100,0.5,0,{border_style},{outline},{shadow},{alignment},{margin_lr},{margin_lr},{margin_v},1
Style: HookStyle,Segoe UI,{hook_fsize},&H00FFFFFF,&H0000D7FF,&H400B192C,&H400B192C,-1,0,0,0,100,100,0.5,0,3,{max(10, int(base_unit*0.015))},0,8,{margin_lr},{margin_lr},{hook_margin_v},1
Style: MarqueeBg,Arial,20,&H4508121E,&H4508121E,&H4508121E,&H4508121E,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: MarqueeText,Segoe UI,{marquee_fsize},&H0000E5FF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0.5,0,1,2,1,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events: List[str] = []

    if has_subs and words:
        max_w = 4 if (is_vertical and sub_mode == "karaoke_viral") else (6 if is_vertical else 9)
        max_c = 24 if is_vertical else 44
        phrases = _group_words_into_phrases(words, max_words=max_w, max_chars=max_c)

        for p_idx, phrase in enumerate(phrases):
            p_start = phrase[0]["start"]
            p_end = phrase[-1]["end"]
            if p_idx + 1 < len(phrases):
                next_s = phrases[p_idx + 1][0]["start"]
                if 0 < next_s - p_end < 0.25:
                    p_end = next_s

            if sub_mode == "karaoke_viral":
                for w_i, active_w in enumerate(phrase):
                    w_start = active_w["start"]
                    w_end = phrase[w_i + 1]["start"] if w_i + 1 < len(phrase) else p_end
                    w_end = max(w_start + 0.05, w_end)

                    parts = []
                    for j, item in enumerate(phrase):
                        esc = _escape_ass(item["word"])
                        if j == w_i:
                            parts.append(f"{{\\c{hl_hex}\\fscx108\\fscy108}}{esc}{{\\c&H00FFFFFF&\\fscx100\\fscy100}}")
                        else:
                            parts.append(esc)
                    line_txt = " ".join(parts)
                    fade_tag = "{\\fad(70,0)}" if w_i == 0 else ("{\\fad(0,70)}" if w_i == len(phrase) - 1 else "")
                    events.append(
                        f"Dialogue: 2,{_fmt_ass_time(w_start)},{_fmt_ass_time(w_end)},MainSub,,0,0,0,,{fade_tag}{line_txt}"
                    )
            else:
                full_phrase = " ".join(item["word"] for item in phrase)
                wrapped = _wrap_text(_escape_ass(full_phrase), max_chars_per_line=max_c)
                events.append(
                    f"Dialogue: 2,{_fmt_ass_time(p_start)},{_fmt_ass_time(p_end)},MainSub,,0,0,0,,{{\\fad(120,120)}}{wrapped}"
                )

    if has_hook:
        h_dur = min(max(1.5, float(hook_duration)), max(1.5, total_duration - 0.3))
        wrapped_hook = _wrap_text(_escape_ass(hook_text.strip()), max_chars_per_line=22 if is_vertical else 38)
        events.append(
            f"Dialogue: 3,{_fmt_ass_time(0.2)},{_fmt_ass_time(0.2 + h_dur)},HookStyle,,0,0,0,,{{\\fad(280,380)}}{wrapped_hook}"
        )

    if has_marquee:
        m_clean = _escape_ass(marquee_text.strip())
        top_y = height - marquee_bar_h
        events.append(
            f"Dialogue: 1,{_fmt_ass_time(0.0)},{_fmt_ass_time(total_duration)},MarqueeBg,,0,0,0,,"
            f"{{\\pos(0,0)\\p1}}m 0 {top_y} l {width} {top_y} {width} {height} 0 {height}{{\\p0}}"
        )
        est_text_w = max(width * 0.6, len(marquee_text) * marquee_fsize * 0.56)
        start_x = int(width + est_text_w / 2 + 40)
        end_x = int(-est_text_w / 2 - 40)
        travel_dist = start_x - end_x
        speed_px_s = max(125.0, width * 0.16)
        cycle_dur = max(6.0, travel_dist / speed_px_s)

        t = 0.0
        while t < total_duration:
            t_end = min(total_duration + 0.5, t + cycle_dur)
            ratio = (t_end - t) / cycle_dur
            cur_end_x = int(start_x - travel_dist * ratio)
            events.append(
                f"Dialogue: 4,{_fmt_ass_time(t)},{_fmt_ass_time(t_end)},MarqueeText,,0,0,0,,"
                f"{{\\move({start_x},{marquee_y},{cur_end_x},{marquee_y})}}{m_clean}"
            )
            t += cycle_dur * 0.92

    with open(out_ass_path, "w", encoding="utf-8-sig") as f:
        f.write(header + "\n".join(events) + "\n")

    return out_ass_path
