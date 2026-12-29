import json
import os
import re
import shutil
import tempfile
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from core.prompt_parser import parse_vietnamese_edit_prompt
from core.stock_fetcher import fetch_stock_clips_for_script, search_pexels_videos, search_pixabay_videos
from core.subtitle_engine import (
    ELEVENLABS_DEFAULT_VOICES,
    ELEVENLABS_MODELS,
    HIGHLIGHT_COLORS,
    VOICES,
    build_ass_subtitle,
    list_elevenlabs_voices,
    synthesize_elevenlabs_with_timings,
    synthesize_tts_with_timings,
    transcribe_video_words,
)
from core.video_engine import (
    BG_THEMES,
    COLOR_GRADES,
    concat_clips_smooth,
    create_smooth_image_clip,
    finalize_video_master,
    generate_studio_background_image,
    get_resolution,
    is_image_file,
    normalize_video_clip,
    probe_media,
)

BASE_DIR = Path(__file__).resolve().parent
MEDIA_ROOT = BASE_DIR.parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"
STOCK_CACHE_DIR = BASE_DIR / "stock_cache"
MUSIC_DIR = BASE_DIR / "music"
STATIC_DIR = BASE_DIR / "static"
CONFIG_FILE = BASE_DIR / "config.json"

for d in (UPLOAD_DIR, OUTPUT_DIR, STOCK_CACHE_DIR, MUSIC_DIR, STATIC_DIR):
    d.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="MEDIA AI Video Studio", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/outputs", StaticFiles(directory=str(OUTPUT_DIR)), name="outputs")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# In-memory background job tracker
JOBS: Dict[str, Dict[str, Any]] = {}


def load_config() -> Dict[str, str]:
    base = {"pexels_api_key": "", "pixabay_api_key": "", "elevenlabs_api_key": ""}
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            base.update(data)
        except Exception:
            pass
    return base


def save_config(cfg: Dict[str, str]) -> None:
    CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


def list_available_music() -> List[Dict[str, str]]:
    """Scan local MEDIA folder and Studio music folder for existing MP3/WAV tracks."""
    tracks = []
    seen = set()
    search_dirs = [MUSIC_DIR, MEDIA_ROOT]
    for folder in search_dirs:
        if not folder.exists():
            continue
        for f in sorted(folder.iterdir()):
            if f.is_file() and f.suffix.lower() in {".mp3", ".wav", ".m4a"}:
                # Skip tiny temporary TTS audio files in MEDIA root
                if folder == MEDIA_ROOT and f.name.startswith("audio_"):
                    continue
                if f.name.lower() in seen:
                    continue
                seen.add(f.name.lower())
                size_mb = round(f.stat().st_size / (1024 * 1024), 2)
                tracks.append({
                    "id": str(f.resolve()),
                    "name": f.name,
                    "size_mb": size_mb,
                })
    return tracks


def list_outputs() -> List[Dict[str, Any]]:
    items = []
    for f in sorted(OUTPUT_DIR.glob("*.mp4"), key=lambda x: x.stat().st_mtime, reverse=True):
        stat = f.stat()
        dur = 0.0
        res = ""
        try:
            info = probe_media(str(f))
            dur = round(info["duration"], 1)
            res = f"{info['width']}x{info['height']}"
        except Exception:
            pass
        items.append({
            "filename": f.name,
            "url": f"/outputs/{f.name}",
            "size_mb": round(stat.st_size / (1024 * 1024), 2),
            "duration": dur,
            "resolution": res,
            "created_at": datetime.fromtimestamp(stat.st_mtime).strftime("%H:%M %d/%m/%Y"),
        })
    return items[:25]


def update_job(job_id: str, progress: int, stage: str, status: str = "running", **extra) -> None:
    if job_id in JOBS:
        JOBS[job_id].update({"progress": progress, "stage": stage, "status": status, **extra})


# ---------------- Pydantic Schemas ----------------

class PromptRequest(BaseModel):
    prompt: str


class SettingsRequest(BaseModel):
    pexels_api_key: str = "__KEEP__"
    pixabay_api_key: str = "__KEEP__"
    elevenlabs_api_key: str = "__KEEP__"


class ElevenLabsPreviewRequest(BaseModel):
    voice_id: str
    model_id: str = "eleven_flash_v2_5"
    stability: float = 0.45
    style: float = 0.25
    speed: float = 1.0
    sample_text: str = "Dọn bếp cuối năm đừng cọ đến đau tay nữa! Chỉ cần đúng ba phút là sạch bong sáng bóng như mới!"


class StockSearchRequest(BaseModel):
    query: str
    aspect: str = "9:16"


class EditVideoJobRequest(BaseModel):
    file_ids: List[str]
    aspect: str = "9:16"
    quality: str = "720p"
    fit_mode: str = "cover"            # cover | blur_bg
    trim_start: Optional[float] = None
    trim_end: Optional[float] = None
    speed: float = 1.0
    mirror: bool = False
    anti_dup: bool = False
    color_grade: str = "none"
    transition: str = "fade"
    music_path: str = ""
    orig_audio_volume: float = 1.0
    music_volume: float = 0.22
    sub_mode: str = "none"             # none | karaoke_viral | clean_box | cinematic
    sub_source: str = "auto_whisper"   # auto_whisper | manual_text
    manual_sub_text: str = ""
    highlight_color: str = "gold"
    sub_position: str = "bottom"
    font_size_scale: float = 1.0
    hook_text: str = ""
    hook_duration: float = 3.2
    marquee_text: str = ""
    show_waveform: bool = False
    output_name: str = ""


class TextToVideoJobRequest(BaseModel):
    script_text: str
    tts_provider: str = "elevenlabs"   # elevenlabs | edge
    voice_key: str = "nu_mien_nam"
    elevenlabs_voice_id: str = "21m00Tcm4TlvDq8ikWAM"
    elevenlabs_model_id: str = "eleven_flash_v2_5"
    elevenlabs_stability: float = 0.45
    elevenlabs_style: float = 0.25
    voice_rate: int = 0                # -25 to +30
    voice_pitch: int = 0               # -10 to +10
    aspect: str = "9:16"
    quality: str = "720p"
    fit_mode: str = "blur_bg"          # blur_bg keeps banners intact, cover fills frame
    visual_source: str = "uploaded"    # uploaded | stock | animated_bg
    file_ids: List[str] = []
    stock_query: str = ""
    bg_theme: str = "emerald_finance"
    color_grade: str = "bright_clean"
    transition: str = "fade"
    music_path: str = ""
    music_volume: float = 0.18
    sub_mode: str = "karaoke_viral"    # none | karaoke_viral | clean_box | cinematic
    highlight_color: str = "gold"
    sub_position: str = "bottom"
    font_size_scale: float = 1.0
    hook_text: str = ""
    hook_duration: float = 3.2
    marquee_text: str = ""
    show_waveform: bool = False
    output_name: str = ""


# ---------------- Helper ----------------

def _safe_output_filename(prefix: str, custom_name: str = "") -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    if custom_name.strip():
        slug = re.sub(r"[^a-zA-Z0-9_\-]+", "_", custom_name.strip())[:40].strip("_")
        if slug:
            return f"{ts}_{slug}.mp4"
    return f"{ts}_{prefix}.mp4"


def _resolve_uploaded_paths(file_ids: List[str]) -> List[str]:
    paths = []
    for fid in file_ids:
        candidate = UPLOAD_DIR / os.path.basename(fid)
        if candidate.exists():
            paths.append(str(candidate))
    return paths


# ---------------- Background Workers ----------------

def _run_edit_video_job(job_id: str, req: EditVideoJobRequest) -> None:
    tmp_dir = tempfile.mkdtemp(prefix="studio_edit_")
    try:
        paths = _resolve_uploaded_paths(req.file_ids)
        if not paths:
            raise ValueError("Chưa có file video/ảnh thô nào được tải lên.")

        width, height = get_resolution(req.aspect, req.quality)
        update_job(job_id, 12, f"Đang chuẩn hóa {len(paths)} tệp media sang {width}x{height} 30fps...")

        norm_clips: List[str] = []
        for idx, p in enumerate(paths):
            clip_out = os.path.join(tmp_dir, f"norm_{idx}.mp4")
            pct = 15 + int((idx / max(len(paths), 1)) * 35)
            update_job(job_id, pct, f"Đang xử lý mượt cảnh {idx + 1}/{len(paths)}...")
            if is_image_file(p):
                create_smooth_image_clip(
                    image_path=p,
                    out_path=clip_out,
                    duration=4.5,
                    width=width,
                    height=height,
                    fps=30,
                    fit_mode=req.fit_mode,
                    motion_index=idx,
                    color_grade=req.color_grade,
                )
            else:
                normalize_video_clip(
                    input_path=p,
                    out_path=clip_out,
                    width=width,
                    height=height,
                    fps=30,
                    fit_mode=req.fit_mode,
                    trim_start=req.trim_start if idx == 0 else None,
                    trim_end=req.trim_end if idx == 0 else None,
                    speed=req.speed,
                    mirror=req.mirror,
                    color_grade=req.color_grade,
                    anti_dup=req.anti_dup,
                    keep_audio=(req.orig_audio_volume > 0.01),
                )
            norm_clips.append(clip_out)

        update_job(job_id, 55, "Đang ghép nối chuyển cảnh mượt mà (xfade)...")
        merged_video = os.path.join(tmp_dir, "merged.mp4")
        concat_clips_smooth(norm_clips, merged_video, transition=req.transition, trans_duration=0.45)

        merged_info = probe_media(merged_video)
        total_dur = merged_info["duration"]

        # Optional subtitles
        words = None
        if req.sub_mode != "none":
            if req.sub_source == "manual_text" and req.manual_sub_text.strip():
                update_job(job_id, 68, "Đang căn chỉnh chạy chữ theo nội dung văn bản...")
                from core.subtitle_engine import _fallback_word_timings
                words = _fallback_word_timings(req.manual_sub_text.strip(), total_dur, offset=0.2)
            elif merged_info["has_audio"]:
                update_job(job_id, 66, "Đang nhận diện giọng nói tạo phụ đề tự động (Whisper offline)...")
                try:
                    words = transcribe_video_words(merged_video, language="vi")
                except Exception as w_err:
                    update_job(job_id, 72, f"Bỏ qua nhận diện giọng nói ({w_err}), tiếp tục xuất video...")
                    words = None

        ass_path = None
        if req.sub_mode != "none" or req.hook_text.strip() or req.marquee_text.strip():
            update_job(job_id, 78, "Đang thiết kế lớp chữ Studio (.ASS) chống tràn lề...")
            ass_path = build_ass_subtitle(
                out_ass_path=os.path.join(tmp_dir, "subs.ass"),
                width=width,
                height=height,
                total_duration=total_dur,
                words=words,
                sub_mode=req.sub_mode,
                highlight_color=req.highlight_color,
                position=req.sub_position,
                font_size_scale=req.font_size_scale,
                hook_text=req.hook_text,
                hook_duration=req.hook_duration,
                marquee_text=req.marquee_text,
            )

        out_filename = _safe_output_filename("edit", req.output_name)
        out_path = str(OUTPUT_DIR / out_filename)
        music_file = req.music_path if (req.music_path and os.path.exists(req.music_path)) else None

        update_job(job_id, 86, "Đang hòa âm & xuất file MP4 chuẩn Studio 30fps...")
        finalize_video_master(
            video_in=merged_video,
            out_path=out_path,
            voice_path=None,
            music_path=music_file,
            orig_audio_volume=req.orig_audio_volume,
            music_volume=req.music_volume,
            ass_subtitle_path=ass_path,
            show_waveform=req.show_waveform,
            strip_metadata=True,
        )

        final_info = probe_media(out_path)
        update_job(
            job_id,
            100,
            "Hoàn tất! Video đã sẵn sàng để xem trước và tải về.",
            status="done",
            output_filename=out_filename,
            output_url=f"/outputs/{out_filename}",
            duration=round(final_info["duration"], 1),
            resolution=f"{final_info['width']}x{final_info['height']}",
        )
    except Exception as e:
        update_job(job_id, 100, f"Lỗi: {e}", status="error", error=str(e))
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _run_text_to_video_job(job_id: str, req: TextToVideoJobRequest) -> None:
    tmp_dir = tempfile.mkdtemp(prefix="studio_t2v_")
    try:
        script = (req.script_text or "").strip()
        if not script:
            raise ValueError("Anh vui lòng nhập nội dung lời văn trước khi tạo video.")

        width, height = get_resolution(req.aspect, req.quality)

        # 1. Generate Vietnamese AI Voiceover + exact word timings
        cfg = load_config()
        provider = req.tts_provider
        if provider == "elevenlabs" and not cfg.get("elevenlabs_api_key"):
            raise ValueError(
                "Anh đang chọn giọng siêu thực ElevenLabs nhưng chưa dán API Key. "
                "Vui lòng bấm nút '⚙️ Cài đặt Giọng & Stock' góc trên phải để dán ElevenLabs API Key (hoặc chuyển sang giọng Edge-TTS miễn phí)."
            )

        stage_voice = (
            "Đang tạo giọng đọc siêu thực ElevenLabs + đồng bộ từng từ..."
            if provider == "elevenlabs"
            else "Đang tạo giọng đọc AI tiếng Việt miễn phí (Edge-TTS)..."
        )
        update_job(job_id, 12, stage_voice)
        voice_path = os.path.join(tmp_dir, "voice.mp3")
        _, voice_dur, words, used_engine = synthesize_tts_with_timings(
            text=script,
            out_audio_path=voice_path,
            voice_key=req.voice_key,
            rate_pct=req.voice_rate,
            pitch_hz=req.voice_pitch,
            lead_in_offset=0.25,
            tts_provider=provider,
            elevenlabs_api_key=cfg.get("elevenlabs_api_key", ""),
            elevenlabs_voice_id=req.elevenlabs_voice_id,
            elevenlabs_model_id=req.elevenlabs_model_id,
            elevenlabs_stability=req.elevenlabs_stability,
            elevenlabs_style=req.elevenlabs_style,
        )
        # Total video duration includes 0.25s lead-in + 0.85s graceful outro fade
        total_dur = max(3.5, voice_dur + 1.1)

        # 2. Decide visual assets & scene count
        update_job(job_id, 28, "Đang chuẩn bị hình ảnh & chia nhịp cảnh khớp lời đọc...")
        media_assets: List[str] = []
        uploaded_paths = _resolve_uploaded_paths(req.file_ids)

        # Determine natural scene count (~4.5 to 6.5s per scene for smooth dynamic pacing)
        ideal_scenes = max(1, min(10, round(total_dur / 5.2)))

        if req.visual_source == "uploaded" and uploaded_paths:
            media_assets = uploaded_paths
        elif req.visual_source == "stock":
            cfg = load_config()
            stock_q = req.stock_query.strip() or script[:120]
            update_job(job_id, 32, f"Đang tải clip HD miễn phí từ kho Stock ({stock_q[:30]})...")
            media_assets = fetch_stock_clips_for_script(
                query=stock_q,
                count=ideal_scenes,
                aspect=req.aspect,
                cache_dir=str(STOCK_CACHE_DIR),
                pexels_key=cfg.get("pexels_api_key", ""),
                pixabay_key=cfg.get("pixabay_api_key", ""),
            )
            # If user also uploaded some images/clips, prepend them
            if uploaded_paths:
                media_assets = uploaded_paths + media_assets

        # Fallback to smooth animated studio backgrounds if no uploaded/stock assets found
        if not media_assets:
            update_job(job_id, 35, "Đang tạo phông nền Studio ánh sáng chuyển động mượt...")
            for s_idx in range(min(ideal_scenes, 4)):
                bg_img = os.path.join(tmp_dir, f"studio_bg_{s_idx}.jpg")
                generate_studio_background_image(bg_img, width, height, theme=req.bg_theme, seed=s_idx)
                media_assets.append(bg_img)

        # 3. Calculate per-scene duration compensating for xfade overlap
        n_scenes = len(media_assets)
        trans_d = 0.5 if (n_scenes > 1 and req.transition != "none") else 0.0
        # Total = sum(scene_d) - (n - 1) * trans_d  =>  scene_d = (total_dur + (n - 1) * trans_d) / n
        per_scene_dur = (total_dur + (n_scenes - 1) * trans_d) / max(n_scenes, 1)
        per_scene_dur = max(2.0, per_scene_dur)

        # 4. Render each scene smoothly at 30fps
        scene_clips: List[str] = []
        for idx, asset in enumerate(media_assets):
            pct = 40 + int((idx / max(n_scenes, 1)) * 30)
            update_job(job_id, pct, f"Đang dựng chuyển động mượt cảnh {idx + 1}/{n_scenes}...")
            clip_out = os.path.join(tmp_dir, f"scene_{idx}.mp4")
            if is_image_file(asset):
                create_smooth_image_clip(
                    image_path=asset,
                    out_path=clip_out,
                    duration=per_scene_dur,
                    width=width,
                    height=height,
                    fps=30,
                    fit_mode=req.fit_mode,
                    motion_index=idx,
                    color_grade=req.color_grade,
                )
            else:
                normalize_video_clip(
                    input_path=asset,
                    out_path=clip_out,
                    width=width,
                    height=height,
                    fps=30,
                    fit_mode=req.fit_mode,
                    target_duration=per_scene_dur,
                    color_grade=req.color_grade,
                    keep_audio=False,
                )
            scene_clips.append(clip_out)

        # 5. Smooth xfade concatenation
        update_job(job_id, 74, "Đang ghép chuyển cảnh điện ảnh (xfade)...")
        merged_video = os.path.join(tmp_dir, "merged.mp4")
        concat_clips_smooth(scene_clips, merged_video, transition=req.transition, trans_duration=0.5)
        actual_dur = probe_media(merged_video)["duration"]

        # 6. Build Studio .ASS Subtitles (word-synced Karaoke / Clean Box / Cinematic + Hook + Marquee)
        ass_path = None
        if req.sub_mode != "none" or req.hook_text.strip() or req.marquee_text.strip():
            update_job(job_id, 82, "Đang đồng bộ chạy chữ khớp từng từ theo giọng đọc...")
            ass_path = build_ass_subtitle(
                out_ass_path=os.path.join(tmp_dir, "subs.ass"),
                width=width,
                height=height,
                total_duration=actual_dur,
                words=words,
                sub_mode=req.sub_mode,
                highlight_color=req.highlight_color,
                position=req.sub_position,
                font_size_scale=req.font_size_scale,
                hook_text=req.hook_text,
                hook_duration=req.hook_duration,
                marquee_text=req.marquee_text,
            )

        # 7. Final Broadcast Master (Voiceover + Auto-ducked Music + Smooth Fades + Subtitles)
        out_filename = _safe_output_filename("t2v", req.output_name)
        out_path = str(OUTPUT_DIR / out_filename)
        music_file = req.music_path if (req.music_path and os.path.exists(req.music_path)) else None

        update_job(job_id, 90, "Đang hòa âm giọng đọc + nhạc nền & xuất MP4 chuẩn Studio...")
        finalize_video_master(
            video_in=merged_video,
            out_path=out_path,
            voice_path=voice_path,
            music_path=music_file,
            orig_audio_volume=0.0,
            music_volume=req.music_volume,
            ass_subtitle_path=ass_path,
            show_waveform=req.show_waveform,
            strip_metadata=True,
        )

        final_info = probe_media(out_path)
        update_job(
            job_id,
            100,
            f"Hoàn tất! Video đã xuất mượt mà (Giọng: {used_engine}).",
            status="done",
            output_filename=out_filename,
            output_url=f"/outputs/{out_filename}",
            duration=round(final_info["duration"], 1),
            resolution=f"{final_info['width']}x{final_info['height']}",
            voice_engine=used_engine,
        )
    except Exception as e:
        update_job(job_id, 100, f"Lỗi: {e}", status="error", error=str(e))
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# ---------------- API Routes ----------------

@app.get("/")
def serve_home():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/resources")
def get_resources():
    cfg = load_config()
    return {
        "voices": [{"key": k, **v} for k, v in VOICES.items()],
        "elevenlabs_voices": ELEVENLABS_DEFAULT_VOICES,
        "elevenlabs_models": [{"id": k, "label": v} for k, v in ELEVENLABS_MODELS.items()],
        "highlight_colors": list(HIGHLIGHT_COLORS.keys()),
        "color_grades": list(COLOR_GRADES.keys()),
        "bg_themes": list(BG_THEMES.keys()),
        "music_tracks": list_available_music(),
        "outputs": list_outputs(),
        "has_pexels_key": bool(cfg.get("pexels_api_key")),
        "has_pixabay_key": bool(cfg.get("pixabay_api_key")),
        "has_elevenlabs_key": bool(cfg.get("elevenlabs_api_key")),
    }


@app.post("/api/settings")
def update_settings(req: SettingsRequest):
    cfg = load_config()
    if req.pexels_api_key != "__KEEP__":
        cfg["pexels_api_key"] = req.pexels_api_key.strip()
    if req.pixabay_api_key != "__KEEP__":
        cfg["pixabay_api_key"] = req.pixabay_api_key.strip()
    if req.elevenlabs_api_key != "__KEEP__":
        cfg["elevenlabs_api_key"] = req.elevenlabs_api_key.strip()
    save_config(cfg)
    return {
        "ok": True,
        "has_pexels_key": bool(cfg.get("pexels_api_key")),
        "has_pixabay_key": bool(cfg.get("pixabay_api_key")),
        "has_elevenlabs_key": bool(cfg.get("elevenlabs_api_key")),
    }


@app.get("/api/elevenlabs/voices")
def api_elevenlabs_voices():
    cfg = load_config()
    key = cfg.get("elevenlabs_api_key", "")
    try:
        voices = list_elevenlabs_voices(key)
        return {"voices": voices, "synced": bool(key)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/elevenlabs/preview")
def api_elevenlabs_preview(req: ElevenLabsPreviewRequest):
    cfg = load_config()
    key = cfg.get("elevenlabs_api_key", "")
    if not key:
        raise HTTPException(status_code=400, detail="Anh chưa dán ElevenLabs API Key trong phần ⚙️ Cài đặt.")
    preview_file = UPLOAD_DIR / "_elevenlabs_preview.mp3"
    try:
        synthesize_elevenlabs_with_timings(
            text=req.sample_text[:220],
            out_audio_path=str(preview_file),
            api_key=key,
            voice_id=req.voice_id,
            model_id=req.model_id,
            stability=req.stability,
            style=req.style,
            speed=req.speed,
        )
        return {"audio_url": f"/uploads/_elevenlabs_preview.mp3?t={int(time.time())}"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/parse-prompt")
def api_parse_prompt(req: PromptRequest):
    return parse_vietnamese_edit_prompt(req.prompt)


@app.post("/api/upload")
async def api_upload(files: List[UploadFile] = File(...)):
    uploaded = []
    for f in files:
        ext = Path(f.filename or "file.mp4").suffix.lower() or ".mp4"
        safe_name = f"{uuid.uuid4().hex[:10]}{ext}"
        dest = UPLOAD_DIR / safe_name
        with open(dest, "wb") as out_f:
            content = await f.read()
            out_f.write(content)

        meta = {"duration": 0.0, "width": 0, "height": 0, "is_image": is_image_file(str(dest))}
        try:
            if not meta["is_image"]:
                info = probe_media(str(dest))
                meta["duration"] = round(info["duration"], 1)
                meta["width"] = info["width"]
                meta["height"] = info["height"]
        except Exception:
            pass

        uploaded.append({
            "file_id": safe_name,
            "orig_name": f.filename,
            "url": f"/uploads/{safe_name}",
            **meta,
        })
    return {"files": uploaded}


@app.post("/api/upload-music")
async def api_upload_music(file: UploadFile = File(...)):
    ext = Path(file.filename or "music.mp3").suffix.lower()
    if ext not in {".mp3", ".wav", ".m4a"}:
        raise HTTPException(status_code=400, detail="Chỉ hỗ trợ file nhạc .mp3, .wav, .m4a")
    clean_name = re.sub(r"[^a-zA-Z0-9_\-.]+", "_", Path(file.filename).name)
    dest = MUSIC_DIR / clean_name
    with open(dest, "wb") as out_f:
        out_f.write(await file.read())
    return {"id": str(dest.resolve()), "name": dest.name, "tracks": list_available_music()}


@app.post("/api/stock/search")
def api_stock_search(req: StockSearchRequest):
    cfg = load_config()
    orientation = "portrait" if req.aspect == "9:16" else ("square" if req.aspect == "1:1" else "landscape")
    items = []
    if cfg.get("pexels_api_key"):
        items.extend(search_pexels_videos(req.query, cfg["pexels_api_key"], orientation=orientation, per_page=6))
    if cfg.get("pixabay_api_key"):
        items.extend(search_pixabay_videos(req.query, cfg["pixabay_api_key"], per_page=6))
    return {"items": items}


@app.post("/api/jobs/edit-video")
def api_create_edit_job(req: EditVideoJobRequest):
    job_id = uuid.uuid4().hex[:12]
    JOBS[job_id] = {"id": job_id, "status": "queued", "progress": 2, "stage": "Đang khởi tạo tác vụ..."}
    t = threading.Thread(target=_run_edit_video_job, args=(job_id, req), daemon=True)
    t.start()
    return {"job_id": job_id}


@app.post("/api/jobs/text-to-video")
def api_create_t2v_job(req: TextToVideoJobRequest):
    job_id = uuid.uuid4().hex[:12]
    JOBS[job_id] = {"id": job_id, "status": "queued", "progress": 2, "stage": "Đang khởi tạo tác vụ..."}
    t = threading.Thread(target=_run_text_to_video_job, args=(job_id, req), daemon=True)
    t.start()
    return {"job_id": job_id}


@app.get("/api/jobs/{job_id}")
def api_get_job(job_id: str):
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Không tìm thấy tác vụ.")
    return JOBS[job_id]


@app.delete("/api/outputs/{filename}")
def api_delete_output(filename: str):
    target = OUTPUT_DIR / os.path.basename(filename)
    if target.exists():
        target.unlink()
    return {"ok": True}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8500)
