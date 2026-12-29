import json
import math
import os
import random
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter

# Resolution map for aspect ratios and quality tiers
ASPECT_RESOLUTIONS = {
    ("9:16", "1080p"): (1080, 1920),
    ("9:16", "720p"): (720, 1280),
    ("16:9", "1080p"): (1920, 1080),
    ("16:9", "720p"): (1280, 720),
    ("1:1", "1080p"): (1080, 1080),
    ("1:1", "720p"): (720, 720),
}

COLOR_GRADES = {
    "none": "",
    "vivid": "eq=contrast=1.08:brightness=0.02:saturation=1.22,unsharp=3:3:0.4:3:3:0.0",
    "bright_clean": "eq=contrast=1.05:brightness=0.04:saturation=1.10,unsharp=3:3:0.5:3:3:0.0",
    "cinematic": "eq=contrast=1.10:brightness=-0.01:saturation=0.95,colorbalance=rs=0.04:gs=0.01:bs=-0.04,vignette=0.35",
    "warm_club": "eq=contrast=1.12:brightness=0.01:saturation=1.25,colorbalance=rs=0.06:bs=0.05,vignette=0.30",
}

VALID_TRANSITIONS = {
    "fade",
    "dissolve",
    "smoothleft",
    "smoothright",
    "wipeleft",
    "wiperight",
    "circleopen",
    "slideup",
    "none",
}

BG_THEMES = {
    "midnight_studio": ((11, 17, 32), (24, 38, 72), (56, 189, 248), (139, 92, 246)),
    "emerald_finance": ((6, 36, 28), (15, 76, 58), (52, 211, 153), (250, 204, 21)),
    "royal_gold": ((22, 16, 12), (56, 36, 16), (245, 158, 11), (251, 191, 36)),
    "sunset_viral": ((35, 12, 34), (88, 28, 74), (244, 63, 94), (251, 146, 60)),
    "deep_ocean": ((8, 24, 48), (14, 58, 92), (14, 165, 233), (45, 212, 191)),
}


def run_ffmpeg(cmd: List[str], cwd: Optional[str] = None) -> None:
    """Execute FFmpeg command cleanly and raise readable error if failed."""
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        tail = "\n".join(proc.stderr.splitlines()[-25:])
        raise RuntimeError(f"FFmpeg lỗi (code {proc.returncode}):\n{tail}")


def probe_media(path: str) -> Dict:
    """Inspect media file using ffprobe."""
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    proc = subprocess.run(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace"
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Không đọc được file media: {path}")
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    fmt = data.get("format", {})
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    duration = float(fmt.get("duration") or (v_stream or a_stream or {}).get("duration") or 0.0)
    width = int(v_stream.get("width", 0)) if v_stream else 0
    height = int(v_stream.get("height", 0)) if v_stream else 0
    fps = 30.0
    if v_stream and v_stream.get("avg_frame_rate") and "/" in v_stream["avg_frame_rate"]:
        num, den = v_stream["avg_frame_rate"].split("/")
        if float(den) > 0:
            fps = float(num) / float(den)

    return {
        "duration": duration,
        "width": width,
        "height": height,
        "fps": fps,
        "has_video": v_stream is not None,
        "has_audio": a_stream is not None,
    }


def get_resolution(aspect: str = "9:16", quality: str = "720p") -> Tuple[int, int]:
    return ASPECT_RESOLUTIONS.get((aspect, quality), (720, 1280))


def is_image_file(path: str) -> bool:
    ext = Path(path).suffix.lower()
    return ext in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def generate_studio_background_image(
    out_path: str, width: int, height: int, theme: str = "midnight_studio", seed: int = 0
) -> str:
    """Create a rich, smooth studio gradient + soft bokeh light image via Pillow."""
    c_top, c_bot, c_glow1, c_glow2 = BG_THEMES.get(theme, BG_THEMES["midnight_studio"])
    # Create at base resolution, upscale smoothly during Ken Burns
    img = Image.new("RGB", (width, height), c_top)
    draw = ImageDraw.Draw(img)

    # Smooth vertical gradient
    for y in range(height):
        t = y / max(height - 1, 1)
        r = int(c_top[0] * (1 - t) + c_bot[0] * t)
        g = int(c_top[1] * (1 - t) + c_bot[1] * t)
        b = int(c_top[2] * (1 - t) + c_bot[2] * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Add soft ambient light orbs (bokeh) for depth
    rng = random.Random(42 + seed * 17)
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    for i in range(6):
        cx = rng.randint(int(width * 0.05), int(width * 0.95))
        cy = rng.randint(int(height * 0.08), int(height * 0.92))
        rad = rng.randint(int(min(width, height) * 0.22), int(min(width, height) * 0.55))
        color = c_glow1 if i % 2 == 0 else c_glow2
        alpha = rng.randint(28, 62)
        odraw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(*color, alpha))

    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=int(min(width, height) * 0.14)))
    combined = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    combined.save(out_path, quality=95)
    return out_path


def _build_framing_filter(
    width: int, height: int, fit_mode: str = "cover", label_in: str = "0:v", label_out: str = "v_framed"
) -> str:
    """
    Create FFmpeg filtergraph segment to fit video/image into target resolution
    without ever distorting aspect ratio.
    - cover: Smart center-crop fill.
    - blur_bg: Full original frame centered over luxurious blurred background (ideal for banners).
    """
    if fit_mode == "blur_bg":
        return (
            f"[{label_in}]split=2[bg_src][fg_src];"
            f"[bg_src]scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={width}:{height},gblur=sigma=28,eq=brightness=-0.12:saturation=1.15[bg];"
            f"[fg_src]scale={width}:{height}:force_original_aspect_ratio=decrease:flags=lanczos[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2:shortest=1[{label_out}]"
        )
    else:
        return (
            f"[{label_in}]scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={width}:{height}[{label_out}]"
        )


def create_smooth_image_clip(
    image_path: str,
    out_path: str,
    duration: float,
    width: int,
    height: int,
    fps: int = 30,
    fit_mode: str = "cover",
    motion_index: int = 0,
    color_grade: str = "none",
) -> str:
    """
    Turn a static image into a butter-smooth 30fps Ken Burns video clip.
    Uses Pillow pre-rendering + 2x supersampling before zoompan so motion never jitters.
    """
    duration = max(1.0, float(duration))
    total_frames = max(int(math.ceil(duration * fps)), fps)

    # Pre-compose clean high-res canvas with Pillow (2x supersampled for silky-smooth zoompan)
    sup_w = int(width * 1.5)
    sup_h = int(height * 1.5)
    tmp_canvas = out_path + "_canvas.jpg"

    with Image.open(image_path) as raw:
        raw = raw.convert("RGB")
        rw, rh = raw.size
        target_ratio = sup_w / sup_h
        src_ratio = rw / rh

        if fit_mode == "blur_bg":
            # Background blurred
            if src_ratio > target_ratio:
                bg_h = sup_h
                bg_w = int(sup_h * src_ratio)
            else:
                bg_w = sup_w
                bg_h = int(sup_w / src_ratio)
            bg = raw.resize((bg_w, bg_h), Image.Resampling.LANCZOS)
            left = (bg_w - sup_w) // 2
            top = (bg_h - sup_h) // 2
            bg = bg.crop((left, top, left + sup_w, top + sup_h))
            bg = bg.filter(ImageFilter.GaussianBlur(radius=32))
            # Darken bg slightly for contrast
            dark = Image.new("RGB", (sup_w, sup_h), (0, 0, 0))
            bg = Image.blend(bg, dark, 0.28)

            # Foreground contained cleanly with subtle margin
            margin_w = int(sup_w * 0.96)
            margin_h = int(sup_h * 0.94)
            fg = raw.copy()
            fg.thumbnail((margin_w, margin_h), Image.Resampling.LANCZOS)
            fx = (sup_w - fg.width) // 2
            fy = (sup_h - fg.height) // 2
            bg.paste(fg, (fx, fy))
            bg.save(tmp_canvas, quality=95)
        else:
            # Cover crop preserving aspect ratio
            if src_ratio > target_ratio:
                nh = sup_h
                nw = int(sup_h * src_ratio)
            else:
                nw = sup_w
                nh = int(sup_w / src_ratio)
            resized = raw.resize((nw, nh), Image.Resampling.LANCZOS)
            left = (nw - sup_w) // 2
            top = (nh - sup_h) // 2
            cropped = resized.crop((left, top, left + sup_w, top + sup_h))
            cropped.save(tmp_canvas, quality=95)

    # Smooth motion patterns (less aggressive zoom if blur_bg so banner text stays inside frame)
    max_zoom = 1.05 if fit_mode == "blur_bg" else 1.13
    delta = max_zoom - 1.0
    step = delta / max(total_frames, 1)
    mode = motion_index % 5

    if mode == 0:
        # Smooth Zoom In center
        z_expr = f"min({max_zoom:.4f},1+{step:.7f}*on)"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif mode == 1:
        # Smooth Zoom Out center
        z_expr = f"max(1.0,{max_zoom:.4f}-{step:.7f}*on)"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif mode == 2:
        # Gentle Pan Left -> Right
        z_expr = f"{max_zoom:.4f}"
        x_expr = f"(iw-iw/zoom)*(on/{total_frames})"
        y_expr = "ih/2-(ih/zoom/2)"
    elif mode == 3:
        # Gentle Pan Right -> Left
        z_expr = f"{max_zoom:.4f}"
        x_expr = f"(iw-iw/zoom)*(1-on/{total_frames})"
        y_expr = "ih/2-(ih/zoom/2)"
    else:
        # Gentle Zoom In biased upper-center (great for portraits)
        z_expr = f"min({max_zoom:.4f},1+{step:.7f}*on)"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih*0.38-(ih/zoom*0.38)"

    vf_parts = [
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={total_frames}:s={width}x{height}:fps={fps}",
        "setsar=1",
    ]
    grade = COLOR_GRADES.get(color_grade, "")
    if grade:
        vf_parts.append(grade)

    cmd = [
        "ffmpeg", "-y",
        "-i", tmp_canvas,
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-vf", ",".join(vf_parts),
        "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        out_path,
    ]
    try:
        run_ffmpeg(cmd)
    finally:
        if os.path.exists(tmp_canvas):
            os.remove(tmp_canvas)
    return out_path


def normalize_video_clip(
    input_path: str,
    out_path: str,
    width: int,
    height: int,
    fps: int = 30,
    fit_mode: str = "cover",
    trim_start: Optional[float] = None,
    trim_end: Optional[float] = None,
    target_duration: Optional[float] = None,
    speed: float = 1.0,
    mirror: bool = False,
    color_grade: str = "none",
    anti_dup: bool = False,
    keep_audio: bool = True,
) -> str:
    """
    Normalize a raw video clip into studio-grade 30fps YUV420P with optional trim, speed,
    color grading, framing, and TikTok anti-duplication skill filters.
    """
    info = probe_media(input_path)
    src_dur = info["duration"]
    has_audio = info["has_audio"] and keep_audio

    start = max(0.0, float(trim_start or 0.0))
    if anti_dup and start == 0.0 and src_dur > 2.5:
        start = 0.3  # TikTok growth skill: strip first 0.3s

    eff_speed = float(speed or 1.0)
    if anti_dup and abs(eff_speed - 1.0) < 0.005:
        eff_speed = 1.03  # TikTok growth skill: 3% speed/pitch shift

    cmd = ["ffmpeg", "-y"]
    if target_duration is not None and src_dur > 0 and (src_dur - start) / eff_speed < target_duration:
        # Loop source smoothly if stock clip is shorter than target scene duration
        cmd += ["-stream_loop", "-1"]

    if start > 0:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", input_path]

    if not has_audio:
        cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"]

    # Build video filtergraph
    fg_segments = []
    # 1. Anti-dup pre-crop (zoom 5% to strip corner watermarks)
    v_label = "0:v"
    if anti_dup:
        fg_segments.append(f"[{v_label}]crop=iw*0.94:ih*0.94[v_ad_crop]")
        v_label = "v_ad_crop"

    # 2. Framing (cover or blur_bg)
    fg_segments.append(_build_framing_filter(width, height, fit_mode, v_label, "v_framed"))
    v_label = "v_framed"

    # 3. Post filters (mirror, color, vignette, noise, speed, fps)
    post_filters = []
    if mirror or anti_dup:
        post_filters.append("hflip")
    if anti_dup:
        post_filters.append("vignette=0.35")
        if color_grade == "none":
            post_filters.append("eq=contrast=1.03:brightness=0.01:saturation=1.03")
        post_filters.append("noise=alls=1:allf=t")

    grade = COLOR_GRADES.get(color_grade, "")
    if grade:
        post_filters.append(grade)

    if abs(eff_speed - 1.0) > 0.001:
        post_filters.append(f"setpts={1.0 / eff_speed:.6f}*PTS")

    post_filters.append(f"fps={fps}")
    post_filters.append("setsar=1")
    fg_segments.append(f"[{v_label}]{','.join(post_filters)}[v_out]")

    # Audio filtergraph
    if has_audio:
        af_parts = ["aresample=44100"]
        if anti_dup:
            # Shift pitch & tempo slightly (breaks audio fingerprint)
            af_parts.append(f"asetrate=44100*{eff_speed:.4f},aresample=44100")
        elif abs(eff_speed - 1.0) > 0.001:
            # Pure tempo change without chipmunk pitch
            rem = eff_speed
            while rem > 2.0:
                af_parts.append("atempo=2.0")
                rem /= 2.0
            while rem < 0.5:
                af_parts.append("atempo=0.5")
                rem /= 0.5
            af_parts.append(f"atempo={rem:.4f}")
        af_parts.append("aformat=sample_rates=44100:channel_layouts=stereo")
        fg_segments.append(f"[0:a]{','.join(af_parts)}[a_out]")
        a_map = "[a_out]"
    else:
        a_map = "1:a"

    cmd += [
        "-filter_complex", ";".join(fg_segments),
        "-map", "[v_out]",
        "-map", a_map,
    ]

    # Calculate final duration limit
    out_dur = None
    if target_duration is not None:
        out_dur = float(target_duration)
    elif trim_end is not None and float(trim_end) > start:
        out_dur = (float(trim_end) - start) / eff_speed
    elif not has_audio:
        out_dur = max(0.5, (src_dur - start) / eff_speed)

    if out_dur is not None:
        cmd += ["-t", f"{out_dur:.3f}"]

    cmd += [
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-shortest",
        out_path,
    ]
    run_ffmpeg(cmd)
    return out_path


def concat_clips_smooth(
    clip_paths: List[str],
    out_path: str,
    transition: str = "fade",
    trans_duration: float = 0.5,
) -> str:
    """
    Concatenate multiple normalized clips with smooth FFmpeg xfade + acrossfade transitions.
    """
    if len(clip_paths) == 1:
        shutil.copyfile(clip_paths[0], out_path)
        return out_path

    if transition not in VALID_TRANSITIONS:
        transition = "fade"

    if transition == "none":
        # Fast clean concat with re-encode for perfect timestamps
        cmd = ["ffmpeg", "-y"]
        for p in clip_paths:
            cmd += ["-i", p]
        n = len(clip_paths)
        inputs = "".join(f"[{i}:v][{i}:a]" for i in range(n))
        cmd += [
            "-filter_complex", f"{inputs}concat=n={n}:v=1:a=1[v][a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            out_path,
        ]
        run_ffmpeg(cmd)
        return out_path

    durations = [probe_media(p)["duration"] for p in clip_paths]
    # Ensure transition duration is always safely smaller than shortest clip
    safe_td = min(trans_duration, min(durations) * 0.35, 0.7)
    safe_td = max(0.2, safe_td)

    cmd = ["ffmpeg", "-y"]
    for p in clip_paths:
        cmd += ["-i", p]

    v_filters = []
    a_filters = []
    cur_v = "0:v"
    cur_a = "0:a"
    cum_dur = durations[0]

    for i in range(1, len(clip_paths)):
        offset = max(0.05, cum_dur - safe_td)
        next_v = f"v_xf_{i}"
        next_a = f"a_xf_{i}"
        v_filters.append(
            f"[{cur_v}][{i}:v]xfade=transition={transition}:duration={safe_td:.3f}:offset={offset:.3f}[{next_v}]"
        )
        a_filters.append(
            f"[{cur_a}][{i}:a]acrossfade=d={safe_td:.3f}:c1=tri:c2=tri[{next_a}]"
        )
        cur_v = next_v
        cur_a = next_a
        cum_dur = offset + durations[i]

    filter_complex = ";".join(v_filters + a_filters)
    cmd += [
        "-filter_complex", filter_complex,
        "-map", f"[{cur_v}]",
        "-map", f"[{cur_a}]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        out_path,
    ]
    run_ffmpeg(cmd)
    return out_path


def finalize_video_master(
    video_in: str,
    out_path: str,
    voice_path: Optional[str] = None,
    music_path: Optional[str] = None,
    orig_audio_volume: float = 1.0,
    music_volume: float = 0.22,
    ass_subtitle_path: Optional[str] = None,
    show_waveform: bool = False,
    waveform_color: str = "0x38bdf8",
    strip_metadata: bool = True,
) -> str:
    """
    Final mastering pass:
    - Mixes original audio / AI voiceover + looping background music with smooth fade in/out.
    - Burns studio .ASS subtitles (karaoke / hook / marquee) cleanly using relative cwd path.
    - Optional subtle audio waveform visualizer overlay.
    - Exports broadcast-ready MP4 (yuv420p, +faststart, 30fps).
    """
    v_info = probe_media(video_in)
    duration = v_info["duration"]
    width = v_info["width"]
    height = v_info["height"]

    # Determine working directory so ASS relative filename avoids Windows colon/space escaping bugs
    work_dir = os.path.dirname(os.path.abspath(out_path))
    local_ass_name = None
    if ass_subtitle_path and os.path.exists(ass_subtitle_path):
        local_ass_name = "_temp_master_subs.ass"
        shutil.copyfile(ass_subtitle_path, os.path.join(work_dir, local_ass_name))

    cmd = ["ffmpeg", "-y", "-i", os.path.abspath(video_in)]
    input_idx = 1

    voice_idx = None
    if voice_path and os.path.exists(voice_path):
        cmd += ["-i", os.path.abspath(voice_path)]
        voice_idx = input_idx
        input_idx += 1

    music_idx = None
    if music_path and os.path.exists(music_path):
        cmd += ["-stream_loop", "-1", "-i", os.path.abspath(music_path)]
        music_idx = input_idx
        input_idx += 1

    fg = []
    # --- AUDIO MASTERING ---
    audio_streams = []
    fade_out_start = max(0.0, duration - 1.2)

    if voice_idx is not None:
        # AI voiceover mode: pad 0.25s lead-in so speech never clips at 0.00s
        fg.append(
            f"[{voice_idx}:a]aresample=44100,aformat=channel_layouts=stereo,"
            f"adelay=250|250,volume=1.15,loudnorm=I=-16:TP=-1.5:LRA=11[a_voice]"
        )
        audio_streams.append("[a_voice]")
    elif v_info["has_audio"] and orig_audio_volume > 0.01:
        fg.append(
            f"[0:a]aresample=44100,aformat=channel_layouts=stereo,"
            f"volume={orig_audio_volume:.3f},"
            f"afade=t=in:st=0:d=0.3,afade=t=out:st={fade_out_start:.3f}:d=0.8[a_orig]"
        )
        audio_streams.append("[a_orig]")

    if music_idx is not None and music_volume > 0.01:
        # Auto-duck music gently when voiceover is active
        eff_mvol = music_volume * (0.75 if voice_idx is not None else 1.0)
        fg.append(
            f"[{music_idx}:a]aresample=44100,aformat=channel_layouts=stereo,"
            f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
            f"volume={eff_mvol:.3f},"
            f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_out_start:.3f}:d=1.2[a_music]"
        )
        audio_streams.append("[a_music]")

    if len(audio_streams) == 0:
        fg.append("anullsrc=channel_layout=stereo:sample_rate=44100[a_final]")
        a_map = "[a_final]"
    elif len(audio_streams) == 1:
        a_map = audio_streams[0]
    else:
        mix_in = "".join(audio_streams)
        fg.append(
            f"{mix_in}amix=inputs={len(audio_streams)}:duration=first:dropout_transition=2:normalize=0,"
            f"alimiter=limit=0.95[a_final]"
        )
        a_map = "[a_final]"

    # --- VIDEO MASTERING (Optional Waveform + Smooth Fade + ASS Subtitles) ---
    cur_v = "0:v"
    if show_waveform and (voice_idx is not None or music_idx is not None or v_info["has_audio"]):
        # Split the final mixed audio cleanly so both output and waveform receive it
        fg.append(f"{a_map}asplit=2[a_for_out][a_for_wave]")
        a_map = "[a_for_out]"
        wave_w = int(width * 0.72)
        wave_h = max(60, int(height * 0.065))
        wave_y = int(height * 0.84)
        fg.append(
            f"[a_for_wave]showwaves=s={wave_w}x{wave_h}:mode=cline:rate=30:colors={waveform_color}@0.75,"
            f"format=rgba[wave]"
        )
        fg.append(f"[{cur_v}][wave]overlay=(W-w)/2:{wave_y}:shortest=1[v_wave]")
        cur_v = "v_wave"

    # Start immediately bright at frame 0 (no black fade-in so TikTok/Reels auto-thumbnail is crisp!)
    v_post = [
        f"fade=t=out:st={max(0.0, duration - 0.45):.3f}:d=0.45",
    ]
    if local_ass_name:
        v_post.append(f"ass={local_ass_name}")

    fg.append(f"[{cur_v}]{','.join(v_post)}[v_final]")

    cmd += [
        "-filter_complex", ";".join(fg),
        "-map", "[v_final]",
        "-map", a_map,
        "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-r", "30",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart",
    ]
    if strip_metadata:
        cmd += ["-map_metadata", "-1"]

    cmd.append(os.path.abspath(out_path))

    try:
        run_ffmpeg(cmd, cwd=work_dir)
    finally:
        if local_ass_name:
            tmp_ass = os.path.join(work_dir, local_ass_name)
            if os.path.exists(tmp_ass):
                os.remove(tmp_ass)
    return out_path
