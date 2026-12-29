r"""
Phú Xuân AI Command Center V2.0 Pro — Ứng dụng Desktop Web cục bộ Nạp dữ liệu & Điều phối AI Agent.
Chạy cục bộ tại http://127.0.0.1:8787 (an toàn nội bộ).

Nâng cấp V2.0 Pro:
1. Hội thoại AI đa lượt giữ nguyên trí nhớ (Session-based Multi-turn Agent) + Reset phiên + Xuất báo cáo .md.
2. Duyệt thư mục con (subfolders), tìm kiếm file nhanh, dán ảnh Ctrl+V trực tiếp & lưu kho an toàn `99_DA_XU_LY/YYYY-MM`.
3. Radar 11 Thư mục Kho (`GET /api/radar`) & Kiểm toán Excel COM hàng loạt (`POST /api/excel-gate-batch`).
4. Chế độ chạy Liên hoàn 2 bước (`pipeline=true`: Chuyên viên thực thi -> CFO/QA phản biện độc lập).
5. Gửi trực tiếp báo cáo/biên bản sang Telegram điện thoại (đọc cấu hình an toàn từ `.env`).
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import threading
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request

# ==============================================================================
# CẤU HÌNH ĐƯỜNG DẪN CHUẨN
# ==============================================================================
APP_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = Path(r"C:\Users\QUOC TU\Documents\antigravity").resolve()
INBOX_ROOT = WORKSPACE_ROOT / "00_INBOX_CHUNG_TU"
ARCHIVE_ROOT = INBOX_ROOT / "99_DA_XU_LY"
KHO_ROOT = WORKSPACE_ROOT / "BÁO CÁO" / "TỔNG HỢP KHO"
MEDIA_ROOT = WORKSPACE_ROOT / "MEDIA"
REPORTS_EXPORT_DIR = WORKSPACE_ROOT / "00_AGENT_SYSTEM" / "reports_exported"
REPORTS_EXPORT_DIR.mkdir(parents=True, exist_ok=True)

GEMINI_CONFIG = Path.home() / ".gemini" / "config"
PLUGIN_SKILLS_DIR = GEMINI_CONFIG / "plugins" / "phuxuan-finance-os" / "skills"
GLOBAL_SKILLS_DIR = GEMINI_CONFIG / "skills"
GATE_SCRIPT = GLOBAL_SKILLS_DIR / "kiem-tra-hoan-thien-ket-qua" / "scripts" / "verify_completion_gate.py"

DATA_DIR = APP_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "command_center.db"
SESSIONS_DIR = DATA_DIR / "agent_sessions"
SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
ENV_PATH = APP_DIR / ".env"
FALLBACK_ENV_PATH = WORKSPACE_ROOT / "LẬP TRÌNH" / "zalo_antigravity_bridge" / ".env"

ALLOWED_EXTENSIONS = {
    ".xlsx", ".xlsm", ".xls", ".csv",
    ".pdf", ".docx", ".doc", ".txt", ".md", ".json",
    ".jpg", ".jpeg", ".png", ".webp", ".bmp",
    ".zip", ".rar",
}

AGENT_ROLES: dict[str, dict[str, str]] = {
    "commander": {
        "label": "Commander (Tổng Điều phối)",
        "instruction": (
            "Bạn là Commander (Tổng Điều phối) tại Master Workspace C:\\Users\\QUOC TU\\Documents\\antigravity. "
            "Phân tích yêu cầu, sử dụng đúng skill phù hợp, bảo vệ dữ liệu gốc (không ghi đè file trong 1. Dữ liệu đầu vào / 00_INBOX_CHUNG_TU) "
            "và trình bày kết quả rõ ràng bằng Markdown (bảng, gạch đầu dòng, số liệu chốt) theo chuẩn báo cáo lãnh đạo."
        ),
    },
    "reconciliation": {
        "label": "A2. Đối chiếu Công nợ & Vật tư",
        "instruction": (
            "Bạn là A2 - Chuyên viên Đối chiếu Công nợ & Vật tư (skill doi-chieu-cong-no-ho-so-thanh-toan-vat-tu). "
            "Đối chiếu 3 chiều (Biên bản bàn giao <-> Báo giá dự án <-> Hóa đơn GTGT 8%/10%), tách rõ Thực tế (chưa thuế) vs Thuế, "
            "lập chuẩn PYCVT 0008B/0009B, BB đối chiếu và ĐNTT 04a/KT với công thức sống 100%."
        ),
    },
    "cfo_cost": {
        "label": "A3. Kế toán Giá thành & CFO",
        "instruction": (
            "Bạn là A3 - Kế toán Giá thành & CFO Controller (skill ke-toan-gia-thanh-xay-dung & tai-chinh-thanh-toan-kiem-soat-chi-phi-xd). "
            "Kiểm soát ngưỡng phân cấp duyệt 50%-75%-100%, ngưỡng đại tu (>= 4.000 giờ hoặc >= 150 triệu), đo dầu ngày 25, "
            "hạch toán chuẩn TK 621/622/623/627/154/335/136/336 theo TT 99/2025/TT-BTC."
        ),
    },
    "qa_gate": {
        "label": "B. Kiểm toán Độc lập (QA Excel COM)",
        "instruction": (
            "Bạn là B - Kiểm toán Độc lập (skill kiem-tra-hoan-thien-ket-qua). "
            "Kiểm tra chéo số liệu kế toán và bắt buộc chạy verify_completion_gate.py bằng Excel COM thật, "
            "chỉ báo PASS khi 0 ô lỗi công thức và chênh lệch = 0."
        ),
    },
    "stock": {
        "label": "C. Chuyên gia Chứng khoán & VN30F1M",
        "instruction": (
            "Bạn là C - Chuyên gia Chứng khoán Cơ sở & Phái sinh (skill chuyen-gia-chung-khoan-co-so-phai-sinh). "
            "Phân tích BCTC/VSA/CANSLIM/VN30F1M và luôn kèm điểm mua, điểm cắt lỗ, tỷ trọng đi vốn T+2.5 rõ ràng."
        ),
    },
    "media": {
        "label": "D. Media Growth Studio (TikTok/Suno)",
        "instruction": (
            "Bạn là D - Media Growth Studio tại thư mục MEDIA. "
            "Thiết kế tối thiểu 2-3 Hook 3 giây đầu, kịch bản nhịp nhanh rõ cao trào, gợi ý visual/Suno prompt và bộ hashtag."
        ),
    },
}


# ==============================================================================
# CƠ SỞ DỮ LIỆU SQLITE
# ==============================================================================
def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS command_history (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                role TEXT NOT NULL,
                mode TEXT NOT NULL,
                prompt TEXT NOT NULL,
                attached_files TEXT NOT NULL,
                status TEXT NOT NULL,
                result_text TEXT NOT NULL,
                tools_used TEXT NOT NULL,
                duration_ms INTEGER DEFAULT 0
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS upload_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                original_name TEXT NOT NULL,
                saved_path TEXT NOT NULL,
                target_label TEXT NOT NULL,
                project_tag TEXT NOT NULL,
                size_bytes INTEGER NOT NULL
            )
            """
        )
        conn.commit()


def db_add_upload(original_name: str, saved_path: str, target_label: str, project_tag: str, size_bytes: int) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO upload_history (created_at, original_name, saved_path, target_label, project_tag, size_bytes)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), original_name, saved_path, target_label, project_tag, size_bytes),
        )
        conn.commit()


def db_upsert_command(
    job_id: str,
    role: str,
    mode: str,
    prompt: str,
    attached_files: list[str],
    status: str,
    result_text: str,
    tools_used: list[str],
    duration_ms: int = 0,
) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO command_history (id, created_at, role, mode, prompt, attached_files, status, result_text, tools_used, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                status = excluded.status,
                result_text = excluded.result_text,
                tools_used = excluded.tools_used,
                duration_ms = excluded.duration_ms
            """,
            (
                job_id,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                role,
                mode,
                prompt,
                json.dumps(attached_files, ensure_ascii=False),
                status,
                result_text,
                json.dumps(tools_used, ensure_ascii=False),
                duration_ms,
            ),
        )
        conn.commit()


# ==============================================================================
# CẤU HÌNH .ENV AN TOÀN (AI + TELEGRAM)
# ==============================================================================
def _parse_env_file(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    if not path.exists():
        return result
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
            v = v[1:-1]
        result[k] = v
    return result


def get_ai_config() -> dict[str, str]:
    fallback = _parse_env_file(FALLBACK_ENV_PATH)
    local = _parse_env_file(ENV_PATH)

    def pick(key: str, default: str = "") -> str:
        return (local.get(key) or os.environ.get(key) or fallback.get(key) or default).strip()

    return {
        "ai_backend": pick("AI_BACKEND", "gemini").lower(),
        "gemini_api_key": pick("GEMINI_API_KEY", ""),
        "gemini_model": pick("GEMINI_MODEL", "gemini-2.5-flash"),
        "ollama_base_url": pick("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
        "ollama_model": pick("OLLAMA_MODEL", "qwen2.5:7b"),
        "telegram_bot_token": (local.get("TELEGRAM_BOT_TOKEN") or os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip(),
        "telegram_chat_id": (local.get("TELEGRAM_CHAT_ID") or os.environ.get("TELEGRAM_CHAT_ID") or "").strip(),
        "source": "app_env" if local.get("GEMINI_API_KEY") or local.get("AI_BACKEND") else (
            "bridge_env" if fallback.get("GEMINI_API_KEY") or fallback.get("AI_BACKEND") == "ollama" else "none"
        ),
    }


def save_ai_config(payload: dict[str, str]) -> None:
    existing = _parse_env_file(ENV_PATH)
    secret_keys = {"GEMINI_API_KEY", "TELEGRAM_BOT_TOKEN"}
    all_keys = (
        "AI_BACKEND", "GEMINI_API_KEY", "GEMINI_MODEL",
        "OLLAMA_BASE_URL", "OLLAMA_MODEL",
        "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID",
    )
    for key in all_keys:
        val = payload.get(key)
        if val is not None:
            if key in secret_keys and not val.strip():
                continue
            existing[key] = val.strip()

    lines = [
        "# Cấu hình Phú Xuân AI Command Center V2.0 (Tuyệt đối không chia sẻ)",
        f"AI_BACKEND={existing.get('AI_BACKEND', 'gemini')}",
        f"GEMINI_API_KEY={existing.get('GEMINI_API_KEY', '')}",
        f"GEMINI_MODEL={existing.get('GEMINI_MODEL', 'gemini-2.5-flash')}",
        f"OLLAMA_BASE_URL={existing.get('OLLAMA_BASE_URL', 'http://localhost:11434/v1')}",
        f"OLLAMA_MODEL={existing.get('OLLAMA_MODEL', 'qwen2.5:7b')}",
        f"TELEGRAM_BOT_TOKEN={existing.get('TELEGRAM_BOT_TOKEN', '')}",
        f"TELEGRAM_CHAT_ID={existing.get('TELEGRAM_CHAT_ID', '')}",
    ]
    ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ==============================================================================
# BẢO VỆ ĐƯỜNG DẪN & QUÉT THƯ MỤC ĐỘNG
# ==============================================================================
def is_safe_workspace_path(target: Path) -> bool:
    try:
        resolved = target.resolve()
        return resolved == WORKSPACE_ROOT or WORKSPACE_ROOT in resolved.parents
    except Exception:
        return False


def get_destinations() -> list[dict[str, str]]:
    destinations: list[dict[str, str]] = []
    inbox_presets = [
        ("inbox_cong_no", "📥 Inbox — 01. Công nợ & Vật tư", INBOX_ROOT / "01_CONG_NO_VAT_TU"),
        ("inbox_do_dau", "📥 Inbox — 02. Đo dầu & Nhiên liệu", INBOX_ROOT / "02_DO_DAU_NHIEN_LIEU"),
        ("inbox_tai_chinh", "📥 Inbox — 03. Chứng từ Tài chính", INBOX_ROOT / "03_CHUNG_TU_TAI_CHINH"),
        ("inbox_archive", "🗄️ Inbox — 99. Đã xử lý (Lưu trữ)", ARCHIVE_ROOT),
    ]
    for key, label, path in inbox_presets:
        path.mkdir(parents=True, exist_ok=True)
        destinations.append({"id": key, "group": "Hộp thư đầu vào chuẩn (Khuyên dùng)", "label": label, "path": str(path)})

    if KHO_ROOT.exists():
        for folder in sorted([p for p in KHO_ROOT.iterdir() if p.is_dir()], key=lambda x: x.name):
            destinations.append({
                "id": f"kho::{folder.name}",
                "group": "Thư mục BÁO CÁO / TỔNG HỢP KHO",
                "label": f"📁 {folder.name}",
                "path": str(folder),
            })

    if MEDIA_ROOT.exists():
        destinations.append({
            "id": "media_root",
            "group": "Khu vực khác",
            "label": "🎬 MEDIA (TikTok / Suno / Content)",
            "path": str(MEDIA_ROOT),
        })

    return destinations


def sanitize_filename(name: str) -> str:
    base = Path(name).name.strip()
    base = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", base)
    return base or "tai_lieu_nap"


# ==============================================================================
# ENGINE HỘI THOẠI ĐA LƯỢT + PIPELINE 2 BƯỚC (GOOGLE ANTIGRAVITY SDK)
# ==============================================================================
class AsyncAgentEngine:
    """Quản lý phiên hội thoại AI giữ trí nhớ theo (role, mode) và chạy Pipeline liên hoàn 2 bước."""

    def __init__(self) -> None:
        self._loop = asyncio.new_event_loop()
        self._ready_evt = threading.Event()
        self._lock = threading.Lock()
        self._jobs: dict[str, dict[str, Any]] = {}
        self._active_agent: Any = None
        self._active_signature: tuple[str, str, str] | None = None
        self._session_turns: int = 0
        self._agent_async_lock: asyncio.Lock | None = None
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        self._ready_evt.wait(timeout=5)

    def _run_loop(self) -> None:
        asyncio.set_event_loop(self._loop)
        self._agent_async_lock = asyncio.Lock()
        self._ready_evt.set()
        self._loop.run_forever()

    def _get_async_lock(self) -> asyncio.Lock:
        if self._agent_async_lock is None:
            self._agent_async_lock = asyncio.Lock()
        return self._agent_async_lock

    def _discover_skill_paths(self) -> list[str]:
        paths: list[str] = []
        for root in (PLUGIN_SKILLS_DIR, GLOBAL_SKILLS_DIR):
            if root.exists():
                for skill_md in root.glob("*/SKILL.md"):
                    paths.append(str(skill_md.parent))
        return paths

    def _build_agent_config(self, role: str, mode: str, cfg: dict[str, str], session_tag: str):
        from google.antigravity import (
            BuiltinTools,
            CapabilitiesConfig,
            LocalAgentConfig,
            LocalOpenAIAgentConfig,
        )
        from google.antigravity.hooks import policy

        role_info = AGENT_ROLES.get(role, AGENT_ROLES["commander"])
        read_only = [
            BuiltinTools.LIST_DIR.value,
            BuiltinTools.SEARCH_DIR.value,
            BuiltinTools.FIND_FILE.value,
            BuiltinTools.VIEW_FILE.value,
            BuiltinTools.SEARCH_WEB.value,
            BuiltinTools.READ_URL_CONTENT.value,
            BuiltinTools.FINISH.value,
        ]
        write_tools = [BuiltinTools.CREATE_FILE.value, BuiltinTools.EDIT_FILE.value]

        if mode == "readonly":
            policies = [
                *[policy.allow(t) for t in read_only],
                *[policy.deny(t, reason="Đang ở chế độ Chỉ đọc (readonly).") for t in (*write_tools, BuiltinTools.RUN_COMMAND.value)],
            ]
        elif mode == "full":
            policies = [policy.allow_all()]
        else:
            policies = [
                *[policy.allow(t) for t in (*read_only, *write_tools)],
                policy.deny(BuiltinTools.RUN_COMMAND.value, reason="Đang ở chế độ Làm việc File (workspace), chặn lệnh terminal."),
            ]

        common_kwargs: dict[str, Any] = {
            "system_instructions": role_info["instruction"],
            "capabilities": CapabilitiesConfig(enable_subagents=False),
            "policies": policies,
            "workspaces": [str(WORKSPACE_ROOT)],
            "save_dir": str(SESSIONS_DIR / session_tag),
        }
        skill_paths = self._discover_skill_paths()
        if skill_paths:
            common_kwargs["skills_paths"] = skill_paths

        if cfg["ai_backend"] == "ollama":
            return LocalOpenAIAgentConfig(
                model=cfg["ollama_model"],
                base_url=cfg["ollama_base_url"],
                **common_kwargs,
            )
        return LocalAgentConfig(
            api_key=cfg["gemini_api_key"],
            model=cfg["gemini_model"] or "gemini-2.5-flash",
            **common_kwargs,
        )

    async def _close_active_agent(self) -> None:
        if self._active_agent is not None:
            try:
                await self._active_agent.__aexit__(None, None, None)
            except Exception:
                pass
            finally:
                self._active_agent = None
                self._active_signature = None
                self._session_turns = 0

    def reset_session(self) -> None:
        fut = asyncio.run_coroutine_threadsafe(self._reset_session_coro(), self._loop)
        fut.result(timeout=10)

    async def _reset_session_coro(self) -> None:
        async with self._get_async_lock():
            await self._close_active_agent()

    def get_session_turns(self) -> int:
        return self._session_turns

    def submit_agent_job(
        self,
        *,
        role: str,
        mode: str,
        prompt: str,
        attached_files: list[str],
        pipeline_qa: bool = False,
    ) -> str:
        job_id = uuid.uuid4().hex[:12]
        job = {
            "id": job_id,
            "status": "running",
            "stage": "Bước 1/2: Chuyên viên đang xử lý..." if pipeline_qa else "AI Agent đang xử lý...",
            "role": role,
            "mode": mode,
            "pipeline_qa": pipeline_qa,
            "prompt": prompt,
            "attached_files": attached_files,
            "result_text": "",
            "tools_used": [],
            "started_at": datetime.now().isoformat(),
            "duration_ms": 0,
        }
        with self._lock:
            self._jobs[job_id] = job
        db_upsert_command(
            job_id,
            f"{role}+qa" if pipeline_qa else role,
            mode,
            prompt,
            attached_files,
            "running",
            "",
            [],
        )
        asyncio.run_coroutine_threadsafe(self._execute_agent_job(job_id), self._loop)
        return job_id

    async def _chat_once(self, agent_obj: Any, prompt_text: str) -> tuple[str, list[str]]:
        from google.antigravity.types import Text, ToolCall

        text_parts: list[str] = []
        tools_used: list[str] = []
        resp = await agent_obj.chat(prompt_text)
        async for chunk in resp.chunks:
            if isinstance(chunk, Text):
                text_parts.append(chunk.text)
            elif isinstance(chunk, ToolCall):
                tname = getattr(chunk, "name", "")
                if tname and tname not in tools_used:
                    tools_used.append(tname)
        return ("".join(text_parts).strip() or "Agent đã xử lý xong."), tools_used

    async def _execute_agent_job(self, job_id: str) -> None:
        t0 = datetime.now()
        with self._lock:
            job = dict(self._jobs[job_id])

        role = job["role"] if job["role"] in AGENT_ROLES else "commander"
        mode = job["mode"] if job["mode"] in ("readonly", "workspace", "full") else "workspace"
        pipeline_qa = bool(job.get("pipeline_qa", False))
        cfg = get_ai_config()

        if cfg["ai_backend"] == "gemini" and not cfg["gemini_api_key"]:
            err_msg = (
                "Chưa cấu hình GEMINI_API_KEY để chạy trực tiếp trong App.\n\n"
                "- Cách 1: Bấm nút [⚙️ Cài đặt] góc trên bên phải để nhập Gemini API Key (hoặc chuyển sang Ollama nội bộ).\n"
                "- Cách 2: Bấm [📋 Copy lệnh sang Antigravity 2.0] để dán thẳng vào cửa sổ Antigravity Desktop."
            )
            self._finish_job(job_id, "error", err_msg, [], t0)
            return

        try:
            from google.antigravity import Agent

            full_prompt = job["prompt"].strip()
            if job["attached_files"]:
                files_block = "\n".join(f"- `{p}`" for p in job["attached_files"])
                full_prompt = f"Các file dữ liệu đính kèm:\n{files_block}\n\nYêu cầu thực hiện:\n{full_prompt}"

            async with self._get_async_lock():
                # Bước 1: Dùng phiên giữ trí nhớ (Multi-turn) theo đúng chữ ký (role, mode, model)
                sig = (role, mode, f"{cfg['ai_backend']}:{cfg['gemini_model'] or cfg['ollama_model']}")
                if self._active_agent is None or self._active_signature != sig:
                    await self._close_active_agent()
                    agent_cfg = self._build_agent_config(role, mode, cfg, f"session_{role}_{uuid.uuid4().hex[:6]}")
                    self._active_agent = Agent(agent_cfg)
                    await self._active_agent.__aenter__()
                    self._active_signature = sig

                step1_text, tools1 = await self._chat_once(self._active_agent, full_prompt)
                self._session_turns += 1

                if not pipeline_qa:
                    self._finish_job(job_id, "done", step1_text, tools1, t0)
                    return

                # Bước 2 (Chế độ Liên hoàn): Agent Kiểm toán / CFO phản biện độc lập trên phiên sạch (fresh context)
                with self._lock:
                    if job_id in self._jobs:
                        self._jobs[job_id]["stage"] = "Bước 2/2: Kiểm toán Độc lập (QA/CFO) đang phản biện..."

                qa_cfg = self._build_agent_config("qa_gate", mode, cfg, f"qa_review_{job_id}")
                qa_prompt = (
                    "Vai trò: Kiểm toán viên & CFO Phản biện Độc lập (Fresh Context).\n"
                    f"Yêu cầu gốc của lãnh đạo:\n{full_prompt}\n\n"
                    f"Kết quả do chuyên viên ({AGENT_ROLES[role]['label']}) vừa bàn giao:\n"
                    f"---\n{step1_text}\n---\n\n"
                    "Nhiệm vụ phản biện bắt buộc:\n"
                    "1. Soát logic nghiệp vụ, số liệu chênh lệch, ngưỡng duyệt (50-75-100%), rủi ro thuế/xuất toán hoặc điểm bỏ sót.\n"
                    "2. Nếu có file Excel mới tạo và đang ở quyền Full, kiểm tra kết quả `verify_completion_gate.py`.\n"
                    "3. Chốt rõ kết luận: **[ĐẠT - SẴN SÀNG TRÌNH KÝ]** hoặc **[CẦN BỔ SUNG / SỬA]** kèm danh sách điểm cần chỉnh ngắn gọn."
                )
                async with Agent(qa_cfg) as qa_agent:
                    step2_text, tools2 = await self._chat_once(qa_agent, qa_prompt)

                combined = (
                    f"## PHẦN 1 — KẾT QUẢ XỬ LÝ ({AGENT_ROLES[role]['label']})\n\n"
                    f"{step1_text}\n\n"
                    f"---\n\n"
                    f"## PHẦN 2 — PHẢN BIỆN ĐỘC LẬP (B. KIỂM TOÁN & CFO QA)\n\n"
                    f"{step2_text}"
                )
                merged_tools = list(dict.fromkeys([*tools1, *tools2]))
                self._finish_job(job_id, "done", combined, merged_tools, t0)
        except Exception as exc:
            self._finish_job(job_id, "error", f"Lỗi khi chạy AI Agent: {type(exc).__name__}: {exc}", [], t0)

    def _finish_job(self, job_id: str, status: str, result_text: str, tools_used: list[str], started: datetime) -> None:
        duration_ms = int((datetime.now() - started).total_seconds() * 1000)
        with self._lock:
            job = self._jobs.get(job_id)
            if job:
                job["status"] = status
                job["stage"] = "Hoàn tất" if status == "done" else "Có lỗi"
                job["result_text"] = result_text
                job["tools_used"] = tools_used
                job["duration_ms"] = duration_ms
                db_upsert_command(
                    job_id,
                    f"{job['role']}+qa" if job.get("pipeline_qa") else job["role"],
                    job["mode"],
                    job["prompt"],
                    job["attached_files"],
                    status,
                    result_text,
                    tools_used,
                    duration_ms,
                )

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self._lock:
            if job_id in self._jobs:
                return dict(self._jobs[job_id])
        with sqlite3.connect(DB_PATH) as conn:
            row = conn.execute(
                "SELECT id, created_at, role, mode, prompt, attached_files, status, result_text, tools_used, duration_ms FROM command_history WHERE id = ?",
                (job_id,),
            ).fetchone()
        if not row:
            return None
        return {
            "id": row[0],
            "created_at": row[1],
            "role": row[2],
            "mode": row[3],
            "prompt": row[4],
            "attached_files": json.loads(row[5]),
            "status": row[6],
            "result_text": row[7],
            "tools_used": json.loads(row[8]),
            "duration_ms": row[9],
        }


# ==============================================================================
# FLASK WEB APP & API ENDPOINTS V2.0 PRO
# ==============================================================================
app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024
engine = AsyncAgentEngine()
init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/guide")
def api_guide():
    guide_path = APP_DIR / "HUONG_DAN_SU_DUNG.md"
    if not guide_path.exists():
        return jsonify({"content": "Chưa tìm thấy file HUONG_DAN_SU_DUNG.md."})
    return jsonify({"content": guide_path.read_text(encoding="utf-8"), "path": str(guide_path)})


@app.route("/api/status")
def api_status():
    cfg = get_ai_config()
    inbox_counts: dict[str, int] = {}
    if INBOX_ROOT.exists():
        for sub in ("01_CONG_NO_VAT_TU", "02_DO_DAU_NHIEN_LIEU", "03_CHUNG_TU_TAI_CHINH"):
            p = INBOX_ROOT / sub
            inbox_counts[sub] = sum(1 for f in p.iterdir() if f.is_file()) if p.exists() else 0

    plugin_ok = (GEMINI_CONFIG / "plugins" / "phuxuan-finance-os" / "plugin.json").exists()
    return jsonify({
        "version": "2.0 Pro",
        "workspace_root": str(WORKSPACE_ROOT),
        "plugin_active": plugin_ok,
        "gate_script_ready": GATE_SCRIPT.exists(),
        "ai_backend": cfg["ai_backend"],
        "ai_ready": bool(cfg["gemini_api_key"]) if cfg["ai_backend"] == "gemini" else True,
        "ai_model": cfg["ollama_model"] if cfg["ai_backend"] == "ollama" else cfg["gemini_model"],
        "ai_config_source": cfg["source"],
        "telegram_ready": bool(cfg["telegram_bot_token"] and cfg["telegram_chat_id"]),
        "session_turns": engine.get_session_turns(),
        "inbox_counts": inbox_counts,
        "roles": [{"id": k, "label": v["label"]} for k, v in AGENT_ROLES.items()],
        "destinations": get_destinations(),
    })


@app.route("/api/files")
def api_list_files():
    """Liệt kê cả thư mục con và file, hỗ trợ lọc tìm kiếm theo từ khóa `q`."""
    target_dir_str = request.args.get("dir", str(INBOX_ROOT / "01_CONG_NO_VAT_TU"))
    query = request.args.get("q", "").strip().lower()
    target_dir = Path(target_dir_str)
    if not is_safe_workspace_path(target_dir):
        return jsonify({"error": "Đường dẫn nằm ngoài phạm vi Workspace an toàn."}), 400
    if not target_dir.exists() or not target_dir.is_dir():
        return jsonify({"folders": [], "files": [], "dir": str(target_dir), "parent": None})

    parent_str = None
    if target_dir.resolve() != WORKSPACE_ROOT and is_safe_workspace_path(target_dir.parent):
        parent_str = str(target_dir.parent)

    folders = []
    files = []
    try:
        entries = list(target_dir.iterdir())
    except PermissionError:
        return jsonify({"error": "Không có quyền đọc thư mục này."}), 403

    for entry in sorted(entries, key=lambda x: x.name.lower()):
        if entry.name.startswith("~$") or entry.name.startswith(".") or entry.name == "__pycache__":
            continue
        if query and query not in entry.name.lower():
            continue
        if entry.is_dir():
            folders.append({"name": entry.name, "path": str(entry)})
        elif entry.is_file():
            try:
                st = entry.stat()
                files.append({
                    "name": entry.name,
                    "path": str(entry),
                    "size_kb": round(st.st_size / 1024, 1),
                    "mtime": datetime.fromtimestamp(st.st_mtime).strftime("%d/%m/%Y %H:%M"),
                    "mtime_ts": st.st_mtime,
                    "is_excel": entry.suffix.lower() in (".xlsx", ".xlsm", ".xls"),
                    "is_image": entry.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp"),
                })
            except OSError:
                continue

    files.sort(key=lambda x: x["mtime_ts"], reverse=True)
    return jsonify({
        "dir": str(target_dir),
        "parent": parent_str,
        "in_inbox": str(target_dir.resolve()).startswith(str(INBOX_ROOT.resolve())) and ARCHIVE_ROOT.resolve() not in target_dir.resolve().parents and target_dir.resolve() != ARCHIVE_ROOT.resolve(),
        "folders": folders[:40],
        "files": files[:80],
    })


@app.route("/api/radar")
def api_radar():
    """Radar tổng quan 11 thư mục BÁO CÁO / TỔNG HỢP KHO (số file, số Excel, file mới nhất)."""
    items = []
    if KHO_ROOT.exists():
        for folder in sorted([p for p in KHO_ROOT.iterdir() if p.is_dir()], key=lambda x: x.name):
            total_files = 0
            excel_files = 0
            latest_mtime = 0.0
            latest_name = ""
            for root, dirs, fnames in os.walk(folder):
                dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]
                for fn in fnames:
                    if fn.startswith("~$") or fn.startswith("."):
                        continue
                    fp = Path(root) / fn
                    total_files += 1
                    if fp.suffix.lower() in (".xlsx", ".xlsm", ".xls"):
                        excel_files += 1
                    try:
                        mt = fp.stat().st_mtime
                        if mt > latest_mtime:
                            latest_mtime = mt
                            latest_name = fn
                    except OSError:
                        pass
            items.append({
                "name": folder.name,
                "path": str(folder),
                "total_files": total_files,
                "excel_files": excel_files,
                "latest_file": latest_name,
                "latest_time": datetime.fromtimestamp(latest_mtime).strftime("%d/%m/%Y %H:%M") if latest_mtime else "Trống",
            })
    return jsonify({"kho_root": str(KHO_ROOT), "folders": items})


@app.route("/api/upload", methods=["POST"])
def api_upload():
    target_dir_str = request.form.get("target_dir", str(INBOX_ROOT / "01_CONG_NO_VAT_TU"))
    target_label = request.form.get("target_label", "00_INBOX_CHUNG_TU")
    project_tag = re.sub(r"[^\w\s-]", "", request.form.get("project_tag", "").strip())[:40]
    add_timestamp = request.form.get("add_timestamp", "true").lower() == "true"

    target_dir = Path(target_dir_str)
    if not is_safe_workspace_path(target_dir):
        return jsonify({"error": "Thư mục đích nằm ngoài phạm vi Workspace an toàn."}), 400
    target_dir.mkdir(parents=True, exist_ok=True)

    uploaded = request.files.getlist("files")
    if not uploaded:
        return jsonify({"error": "Chưa chọn file nào để nạp."}), 400

    saved_list = []
    skipped = []
    ts_prefix = datetime.now().strftime("%Y%m%d_%H%M%S")

    for f in uploaded:
        if not f or not f.filename:
            continue
        clean_name = sanitize_filename(f.filename)
        ext = Path(clean_name).suffix.lower()
        if ext and ext not in ALLOWED_EXTENSIONS:
            skipped.append(f"{clean_name} (định dạng {ext} không hỗ trợ)")
            continue

        stem = Path(clean_name).stem
        parts = []
        if add_timestamp:
            parts.append(ts_prefix)
        if project_tag:
            parts.append(project_tag.replace(" ", "_"))
        parts.append(stem)
        final_name = "_".join(parts) + ext
        dest = target_dir / final_name

        counter = 1
        while dest.exists():
            dest = target_dir / f"{'_'.join(parts)}_{counter}{ext}"
            counter += 1

        f.save(str(dest))
        size_b = dest.stat().st_size
        db_add_upload(clean_name, str(dest), target_label, project_tag, size_b)
        saved_list.append({
            "original_name": clean_name,
            "saved_name": dest.name,
            "path": str(dest),
            "size_kb": round(size_b / 1024, 1),
            "is_excel": ext in (".xlsx", ".xlsm", ".xls"),
        })

    return jsonify({"saved": saved_list, "skipped": skipped, "target_dir": str(target_dir)})


@app.route("/api/archive-file", methods=["POST"])
def api_archive_file():
    """Di chuyển file từ Inbox sang 00_INBOX_CHUNG_TU/99_DA_XU_LY/YYYY-MM (an toàn, không xóa)."""
    data = request.get_json(force=True, silent=True) or {}
    src = Path(str(data.get("path", "")).strip())
    if not src.exists() or not src.is_file() or not is_safe_workspace_path(src):
        return jsonify({"error": "File không tồn tại hoặc không hợp lệ."}), 400
    if INBOX_ROOT.resolve() not in src.resolve().parents:
        return jsonify({"error": "Chỉ cho phép lưu kho các file đang nằm trong 00_INBOX_CHUNG_TU."}), 400

    month_dir = ARCHIVE_ROOT / datetime.now().strftime("%Y-%m")
    month_dir.mkdir(parents=True, exist_ok=True)
    dest = month_dir / src.name
    counter = 1
    while dest.exists():
        dest = month_dir / f"{src.stem}_{counter}{src.suffix}"
        counter += 1
    shutil.move(str(src), str(dest))
    return jsonify({"ok": True, "archived_to": str(dest)})


@app.route("/api/run-command", methods=["POST"])
def api_run_command():
    data = request.get_json(force=True, silent=True) or {}
    role = str(data.get("role", "commander"))
    mode = str(data.get("mode", "workspace"))
    prompt = str(data.get("prompt", "")).strip()
    pipeline_qa = bool(data.get("pipeline_qa", False))
    attached_files = [str(p) for p in (data.get("attached_files") or []) if str(p).strip()]

    if not prompt:
        return jsonify({"error": "Vui lòng nhập câu lệnh trước khi gửi."}), 400

    safe_files = [p for p in attached_files if is_safe_workspace_path(Path(p))]
    job_id = engine.submit_agent_job(
        role=role, mode=mode, prompt=prompt, attached_files=safe_files, pipeline_qa=pipeline_qa
    )
    return jsonify({"job_id": job_id, "status": "running"})


@app.route("/api/reset-session", methods=["POST"])
def api_reset_session():
    engine.reset_session()
    return jsonify({"ok": True, "session_turns": 0})


@app.route("/api/job/<job_id>")
def api_get_job(job_id: str):
    job = engine.get_job(job_id)
    if not job:
        return jsonify({"error": "Không tìm thấy mã lệnh."}), 404
    return jsonify(job)


def _run_gate_single(file_path: Path) -> dict[str, Any]:
    t0 = datetime.now()
    proc = subprocess.run(
        [sys.executable, str(GATE_SCRIPT), str(file_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    output = ((proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")).strip()
    passed = proc.returncode == 0 and ("PASS" in output.upper())
    duration_ms = int((datetime.now() - t0).total_seconds() * 1000)
    return {
        "file": str(file_path),
        "name": file_path.name,
        "passed": passed,
        "returncode": proc.returncode,
        "output": output,
        "duration_ms": duration_ms,
    }


@app.route("/api/excel-gate", methods=["POST"])
def api_excel_gate():
    data = request.get_json(force=True, silent=True) or {}
    file_path = Path(str(data.get("path", "")).strip())
    if not file_path.exists() or not file_path.is_file():
        return jsonify({"error": f"Không tìm thấy file: {file_path}"}), 404
    if not is_safe_workspace_path(file_path):
        return jsonify({"error": "File nằm ngoài Workspace an toàn."}), 400
    if not GATE_SCRIPT.exists():
        return jsonify({"error": f"Không tìm thấy script nghiệm thu: {GATE_SCRIPT}"}), 500

    try:
        res = _run_gate_single(file_path)
        db_upsert_command(
            uuid.uuid4().hex[:12],
            "qa_gate",
            "local_excel_com",
            f"Kiểm toán Excel COM: {file_path.name}",
            [str(file_path)],
            "done" if res["passed"] else "error",
            res["output"],
            ["verify_completion_gate.py"],
            res["duration_ms"],
        )
        return jsonify(res)
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Quá thời gian 120s khi chạy Excel COM (kiểm tra file có đang bị khóa không)."}), 504
    except Exception as exc:
        return jsonify({"error": f"Lỗi khi chạy kiểm toán Excel: {exc}"}), 500


@app.route("/api/excel-gate-batch", methods=["POST"])
def api_excel_gate_batch():
    """Kiểm toán hàng loạt nhiều file Excel đang đính kèm chỉ với 1 nút bấm."""
    data = request.get_json(force=True, silent=True) or {}
    raw_paths = data.get("paths") or []
    excel_paths = [
        Path(p) for p in raw_paths
        if Path(p).exists() and Path(p).is_file()
        and is_safe_workspace_path(Path(p))
        and Path(p).suffix.lower() in (".xlsx", ".xlsm", ".xls")
    ]
    if not excel_paths:
        return jsonify({"error": "Chưa có file Excel (.xlsx/.xlsm) nào được chọn để kiểm toán hàng loạt."}), 400

    results = []
    total_ms = 0
    for fp in excel_paths[:15]:
        try:
            r = _run_gate_single(fp)
        except Exception as exc:
            r = {"file": str(fp), "name": fp.name, "passed": False, "returncode": -1, "output": str(exc), "duration_ms": 0}
        results.append(r)
        total_ms += r["duration_ms"]

    passed_cnt = sum(1 for r in results if r["passed"])
    all_pass = passed_cnt == len(results)
    lines = [
        f"# BIÊN BẢN KIỂM TOÁN EXCEL HÀNG LOẠT ({passed_cnt}/{len(results)} PASS)",
        "",
        "| STT | File | Kết quả | Thời gian |",
        "| :---: | :--- | :---: | :---: |",
    ]
    for idx, r in enumerate(results, 1):
        badge = "✅ PASS" if r["passed"] else "🔴 FAIL"
        lines.append(f"| {idx} | `{r['name']}` | **{badge}** | {r['duration_ms']/1000:.1f}s |")
    lines.append("")
    for r in results:
        lines.append(f"### {'✅' if r['passed'] else '🔴'} {r['name']}\n```\n{r['output']}\n```")
    report_md = "\n".join(lines)

    db_upsert_command(
        uuid.uuid4().hex[:12],
        "qa_gate",
        "batch_excel_com",
        f"Kiểm toán Excel hàng loạt ({len(results)} file)",
        [str(p) for p in excel_paths],
        "done" if all_pass else "error",
        report_md,
        ["verify_completion_gate.py"],
        total_ms,
    )
    return jsonify({
        "all_passed": all_pass,
        "passed_count": passed_cnt,
        "total_count": len(results),
        "duration_ms": total_ms,
        "report_md": report_md,
    })


@app.route("/api/export-report", methods=["POST"])
def api_export_report():
    """Lưu kết quả/biên bản hiện tại thành file .md có dấu thời gian trong 00_AGENT_SYSTEM/reports_exported."""
    data = request.get_json(force=True, silent=True) or {}
    title = re.sub(r"[^\w\s-]", "", str(data.get("title", "Bao_Cao_AI")).strip())[:50] or "Bao_Cao_AI"
    content = str(data.get("content", "")).strip()
    if not content:
        return jsonify({"error": "Chưa có nội dung kết quả để xuất file."}), 400

    fname = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{title.replace(' ', '_')}.md"
    out_path = REPORTS_EXPORT_DIR / fname
    out_path.write_text(content + "\n", encoding="utf-8")
    return jsonify({"ok": True, "path": str(out_path), "name": fname})


@app.route("/api/send-telegram", methods=["POST"])
def api_send_telegram():
    """Gửi thẳng nội dung báo cáo hiện tại sang Telegram điện thoại của anh."""
    cfg = get_ai_config()
    token = cfg["telegram_bot_token"]
    chat_id = cfg["telegram_chat_id"]
    if not token or not chat_id:
        return jsonify({
            "error": "Chưa cấu hình Telegram Bot Token / Chat ID. Mở nút [⚙️ Cài đặt] để nhập 1 lần là dùng mãi."
        }), 400

    data = request.get_json(force=True, silent=True) or {}
    text = str(data.get("text", "")).strip()
    if not text:
        return jsonify({"error": "Không có nội dung để gửi sang Telegram."}), 400

    # Telegram giới hạn 4096 ký tự mỗi tin nhắn -> chia đoạn gọn nếu dài
    chunks = [text[i:i + 3900] for i in range(0, len(text), 3900)]
    api_url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        for idx, part in enumerate(chunks, 1):
            prefix = f"📌 [Phú Xuân AI - Phần {idx}/{len(chunks)}]\n" if len(chunks) > 1 else "📌 [Phú Xuân AI Command Center]\n"
            payload = json.dumps({"chat_id": chat_id, "text": prefix + part}).encode("utf-8")
            req = urllib.request.Request(api_url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status != 200:
                    return jsonify({"error": f"Telegram trả về mã lỗi HTTP {resp.status}"}), 502
        return jsonify({"ok": True, "chunks_sent": len(chunks)})
    except Exception as exc:
        return jsonify({"error": f"Gửi Telegram thất bại: {exc}"}), 502


@app.route("/api/open-local", methods=["POST"])
def api_open_local():
    data = request.get_json(force=True, silent=True) or {}
    target = Path(str(data.get("path", "")).strip())
    action = str(data.get("action", "folder"))
    if not target.exists() or not is_safe_workspace_path(target):
        return jsonify({"error": "Đường dẫn không tồn tại hoặc không hợp lệ."}), 400
    try:
        if action == "folder":
            folder = target if target.is_dir() else target.parent
            subprocess.Popen(["explorer", str(folder)])
        else:
            os.startfile(str(target))  # type: ignore[attr-defined]
        return jsonify({"ok": True})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/history")
def api_history():
    with sqlite3.connect(DB_PATH) as conn:
        cmds = conn.execute(
            "SELECT id, created_at, role, mode, prompt, attached_files, status, result_text, tools_used, duration_ms "
            "FROM command_history ORDER BY created_at DESC LIMIT 30"
        ).fetchall()
        ups = conn.execute(
            "SELECT created_at, original_name, saved_path, target_label, project_tag, size_bytes "
            "FROM upload_history ORDER BY id DESC LIMIT 25"
        ).fetchall()

    return jsonify({
        "commands": [
            {
                "id": r[0],
                "created_at": r[1],
                "role": r[2],
                "mode": r[3],
                "prompt": r[4],
                "attached_files": json.loads(r[5]),
                "status": r[6],
                "result_text": r[7],
                "tools_used": json.loads(r[8]),
                "duration_ms": r[9],
            }
            for r in cmds
        ],
        "uploads": [
            {
                "created_at": u[0],
                "original_name": u[1],
                "saved_path": u[2],
                "target_label": u[3],
                "project_tag": u[4],
                "size_kb": round(u[5] / 1024, 1),
            }
            for u in ups
        ],
    })


@app.route("/api/settings", methods=["GET", "POST"])
def api_settings():
    if request.method == "GET":
        cfg = get_ai_config()
        return jsonify({
            "ai_backend": cfg["ai_backend"],
            "has_gemini_key": bool(cfg["gemini_api_key"]),
            "gemini_model": cfg["gemini_model"],
            "ollama_base_url": cfg["ollama_base_url"],
            "ollama_model": cfg["ollama_model"],
            "has_telegram_token": bool(cfg["telegram_bot_token"]),
            "telegram_chat_id": cfg["telegram_chat_id"],
            "source": cfg["source"],
        })
    data = request.get_json(force=True, silent=True) or {}
    save_ai_config({
        "AI_BACKEND": str(data.get("ai_backend", "gemini")),
        "GEMINI_API_KEY": str(data.get("gemini_api_key", "")),
        "GEMINI_MODEL": str(data.get("gemini_model", "gemini-2.5-flash")),
        "OLLAMA_BASE_URL": str(data.get("ollama_base_url", "http://localhost:11434/v1")),
        "OLLAMA_MODEL": str(data.get("ollama_model", "qwen2.5:7b")),
        "TELEGRAM_BOT_TOKEN": str(data.get("telegram_bot_token", "")),
        "TELEGRAM_CHAT_ID": str(data.get("telegram_chat_id", "")),
    })
    return jsonify({"ok": True})


if __name__ == "__main__":
    host = os.environ.get("COMMAND_APP_HOST", "127.0.0.1")
    port = int(os.environ.get("COMMAND_APP_PORT", "8787"))
    print(f"=== PHU XUAN AI COMMAND CENTER V2.0 PRO ===")
    print(f"Truy cap tai: http://{host}:{port}")
    app.run(host=host, port=port, debug=False, threaded=True)
