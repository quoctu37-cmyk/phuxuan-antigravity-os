"""Quản lý cấu hình và nạp file .env không cần thư viện ngoài."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_ENV_PATH = BASE_DIR / ".env"
DEFAULT_GLOBAL_SKILLS_DIR = Path.home() / ".gemini" / "config" / "skills"
DEFAULT_WORKSPACE = BASE_DIR.parent


def load_dotenv(env_path: Path = DEFAULT_ENV_PATH, override: bool = False) -> dict[str, str]:
    """Đọc file .env đơn giản (KEY=VALUE) và nạp vào os.environ."""
    loaded: dict[str, str] = {}
    if not env_path.exists():
        return loaded

    for raw_line in env_path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        loaded[key] = value
        if override or key not in os.environ:
            os.environ[key] = value
    return loaded


def save_dotenv(values: dict[str, str], env_path: Path = DEFAULT_ENV_PATH) -> None:
    """Ghi file .env sạch sẽ, giữ cấu trúc dễ đọc cho người dùng."""
    lines = [
        "# Cấu hình Zalo Bot <-> Antigravity Bridge",
        "# Tuyệt đối không chia sẻ file này vì chứa Token & API Key bảo mật.",
        "",
    ]
    ordered_keys = [
        "ZALO_BOT_TOKEN",
        "ZALO_API_BASE",
        "ALLOWED_CHAT_IDS",
        "AI_BACKEND",
        "GEMINI_API_KEY",
        "GEMINI_MODEL",
        "OLLAMA_BASE_URL",
        "OLLAMA_MODEL",
        "WORKSPACE_DIR",
        "AGENT_MODE",
        "LOAD_GLOBAL_SKILLS",
        "POLL_TIMEOUT",
    ]
    written: set[str] = set()
    for key in ordered_keys:
        if key in values:
            lines.append(f"{key}={values[key]}")
            written.add(key)
    for key, val in values.items():
        if key not in written:
            lines.append(f"{key}={val}")
    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


@dataclass
class BridgeConfig:
    zalo_bot_token: str = ""
    zalo_api_base: str = "https://bot-api.zaloplatforms.com"
    allowed_chat_ids: set[str] = field(default_factory=set)
    ai_backend: str = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = ""
    ollama_base_url: str = "http://localhost:11434/v1"
    ollama_model: str = "qwen2.5:7b"
    workspace_dir: str = str(DEFAULT_WORKSPACE)
    agent_mode: str = "workspace"
    load_global_skills: bool = True
    poll_timeout: int = 25
    sessions_dir: Path = field(default_factory=lambda: BASE_DIR / "data" / "sessions")

    @classmethod
    def from_env(cls, env_path: Path = DEFAULT_ENV_PATH) -> "BridgeConfig":
        load_dotenv(env_path, override=True)

        raw_allowed = os.environ.get("ALLOWED_CHAT_IDS", "").strip()
        allowed = {item.strip() for item in raw_allowed.split(",") if item.strip()}

        ai_backend = os.environ.get("AI_BACKEND", "gemini").strip().lower()
        if ai_backend not in ("gemini", "ollama"):
            ai_backend = "gemini"

        agent_mode = os.environ.get("AGENT_MODE", "workspace").strip().lower()
        if agent_mode not in ("readonly", "workspace", "full"):
            agent_mode = "workspace"

        workspace_dir = os.environ.get("WORKSPACE_DIR", "").strip() or str(DEFAULT_WORKSPACE)
        load_skills = os.environ.get("LOAD_GLOBAL_SKILLS", "true").strip().lower() in (
            "1",
            "true",
            "yes",
            "on",
        )

        try:
            poll_timeout = max(5, min(60, int(os.environ.get("POLL_TIMEOUT", "25"))))
        except ValueError:
            poll_timeout = 25

        return cls(
            zalo_bot_token=os.environ.get("ZALO_BOT_TOKEN", "").strip(),
            zalo_api_base=os.environ.get("ZALO_API_BASE", "https://bot-api.zaloplatforms.com")
            .strip()
            .rstrip("/"),
            allowed_chat_ids=allowed,
            ai_backend=ai_backend,
            gemini_api_key=os.environ.get("GEMINI_API_KEY", "").strip(),
            gemini_model=os.environ.get("GEMINI_MODEL", "").strip(),
            ollama_base_url=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
            .strip()
            .rstrip("/"),
            ollama_model=os.environ.get("OLLAMA_MODEL", "qwen2.5:7b").strip(),
            workspace_dir=workspace_dir,
            agent_mode=agent_mode,
            load_global_skills=load_skills,
            poll_timeout=poll_timeout,
        )

    def skills_paths(self) -> list[str] | None:
        if not self.load_global_skills:
            return None
        if DEFAULT_GLOBAL_SKILLS_DIR.exists():
            return [str(DEFAULT_GLOBAL_SKILLS_DIR)]
        return None

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.zalo_bot_token:
            errors.append("Thiếu ZALO_BOT_TOKEN (hãy chạy CAI_DAT_CAUHINH.bat để nhập).")
        if self.ai_backend == "gemini" and not self.gemini_api_key:
            errors.append(
                "Thiếu GEMINI_API_KEY khi dùng AI_BACKEND=gemini "
                "(lấy tại https://aistudio.google.com/apikey hoặc đổi AI_BACKEND=ollama)."
            )
        if not Path(self.workspace_dir).exists():
            errors.append(f"Thư mục WORKSPACE_DIR không tồn tại: {self.workspace_dir}")
        return errors
