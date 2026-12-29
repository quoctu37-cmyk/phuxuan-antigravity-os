"""Quản lý phiên Antigravity Agent theo từng Zalo chat_id dùng google-antigravity SDK."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from google.antigravity import (
    Agent,
    BuiltinTools,
    CapabilitiesConfig,
    LocalAgentConfig,
    LocalOpenAIAgentConfig,
)
from google.antigravity.hooks import policy
from google.antigravity.types import Text, ToolCall

from config import BridgeConfig

logger = logging.getLogger("zalo_bridge.agent")

SYSTEM_INSTRUCTIONS = """Bạn là trợ lý Antigravity kết nối hai chiều qua Zalo Bot trên máy tính Windows của anh.
Nguyên tắc phản hồi qua Zalo:
- Trả lời bằng tiếng Việt rõ ràng, súc tích, dễ đọc trên màn hình điện thoại.
- Tránh bảng Markdown quá rộng; ưu tiên danh sách gạch đầu dòng ngắn gọn.
- Khi đã thực hiện thao tác trên file hoặc lệnh trong workspace, nêu rõ tên file và kết quả ngắn gọn.
- Nếu công cụ bị từ chối bởi chế độ quyền hiện tại (readonly/workspace), thông báo rõ để anh dùng lệnh /mode nếu muốn cấp thêm quyền.
"""

READ_ONLY_TOOLS = [
    BuiltinTools.LIST_DIR.value,
    BuiltinTools.SEARCH_DIR.value,
    BuiltinTools.FIND_FILE.value,
    BuiltinTools.VIEW_FILE.value,
    BuiltinTools.SEARCH_WEB.value,
    BuiltinTools.READ_URL_CONTENT.value,
    BuiltinTools.FINISH.value,
]

WRITE_FILE_TOOLS = [
    BuiltinTools.CREATE_FILE.value,
    BuiltinTools.EDIT_FILE.value,
]


def build_policies(mode: str) -> list[policy.Policy]:
    """Tạo bộ chính sách quyền thực thi công cụ theo chế độ an toàn."""
    normalized = mode.strip().lower()
    if normalized == "readonly":
        return [
            *[policy.allow(t) for t in READ_ONLY_TOOLS],
            *[
                policy.deny(
                    t,
                    reason="Đang ở chế độ readonly (chỉ đọc). Nhắn '/mode workspace' hoặc '/mode full' trên Zalo để cấp quyền.",
                )
                for t in (*WRITE_FILE_TOOLS, BuiltinTools.RUN_COMMAND.value)
            ],
        ]
    if normalized == "full":
        return [policy.allow_all()]

    # Mặc định: workspace (đọc + tạo/sửa file trong workspace, chặn chạy terminal)
    return [
        *[policy.allow(t) for t in (*READ_ONLY_TOOLS, *WRITE_FILE_TOOLS)],
        policy.deny(
            BuiltinTools.RUN_COMMAND.value,
            reason="Đang ở chế độ workspace (chặn chạy lệnh terminal). Nhắn '/mode full' trên Zalo nếu anh muốn cho phép chạy lệnh.",
        ),
    ]


def build_agent_config(
    bridge_cfg: BridgeConfig,
    *,
    workspace_dir: str,
    mode: str,
    save_dir: Path,
) -> LocalAgentConfig | LocalOpenAIAgentConfig:
    """Khởi tạo cấu hình Antigravity SDK (Gemini API hoặc Ollama nội bộ)."""
    save_dir.mkdir(parents=True, exist_ok=True)
    policies = build_policies(mode)
    capabilities = CapabilitiesConfig(enable_subagents=False)
    skills_paths = bridge_cfg.skills_paths()

    common_kwargs: dict[str, Any] = {
        "system_instructions": SYSTEM_INSTRUCTIONS,
        "capabilities": capabilities,
        "policies": policies,
        "workspaces": [str(Path(workspace_dir).resolve())],
        "save_dir": str(save_dir),
    }
    if skills_paths:
        common_kwargs["skills_paths"] = skills_paths

    if bridge_cfg.ai_backend == "ollama":
        return LocalOpenAIAgentConfig(
            model=bridge_cfg.ollama_model,
            base_url=bridge_cfg.ollama_base_url,
            **common_kwargs,
        )

    gemini_kwargs: dict[str, Any] = {
        **common_kwargs,
        "api_key": bridge_cfg.gemini_api_key,
    }
    if bridge_cfg.gemini_model:
        gemini_kwargs["model"] = bridge_cfg.gemini_model
    return LocalAgentConfig(**gemini_kwargs)


@dataclass
class AgentReply:
    text: str
    tools_used: list[str] = field(default_factory=list)
    turn_count: int = 0


@dataclass
class ChatSession:
    chat_id: str
    workspace_dir: str
    mode: str
    agent: Agent | None = None
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    turn_count: int = 0
    created_at: datetime = field(default_factory=datetime.now)


class AntigravitySessionManager:
    """Quản lý vòng đời các Antigravity Agent theo từng Zalo chat_id."""

    def __init__(self, bridge_cfg: BridgeConfig) -> None:
        self.cfg = bridge_cfg
        self._sessions: dict[str, ChatSession] = {}

    def _get_or_create_record(self, chat_id: str) -> ChatSession:
        session = self._sessions.get(chat_id)
        if session is None:
            session = ChatSession(
                chat_id=chat_id,
                workspace_dir=self.cfg.workspace_dir,
                mode=self.cfg.agent_mode,
            )
            self._sessions[chat_id] = session
        return session

    async def _ensure_agent(self, session: ChatSession) -> Agent:
        if session.agent is not None:
            return session.agent

        safe_id = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in session.chat_id)
        save_dir = self.cfg.sessions_dir / f"chat_{safe_id}"
        agent_cfg = build_agent_config(
            self.cfg,
            workspace_dir=session.workspace_dir,
            mode=session.mode,
            save_dir=save_dir,
        )
        agent = Agent(agent_cfg)
        await agent.__aenter__()
        session.agent = agent
        session.created_at = datetime.now()
        logger.info(
            "Đã khởi tạo Antigravity Agent cho chat_id=%s (backend=%s, mode=%s, ws=%s)",
            session.chat_id,
            self.cfg.ai_backend,
            session.mode,
            session.workspace_dir,
        )
        return agent

    async def _close_agent(self, session: ChatSession) -> None:
        if session.agent is not None:
            try:
                await session.agent.__aexit__(None, None, None)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Lỗi khi đóng Agent của chat_id=%s: %s", session.chat_id, exc)
            finally:
                session.agent = None

    async def ask(self, chat_id: str, prompt: str) -> AgentReply:
        """Gửi tin nhắn vào Antigravity Agent và nhận câu trả lời."""
        session = self._get_or_create_record(chat_id)
        async with session.lock:
            agent = await self._ensure_agent(session)
            response = await agent.chat(prompt)

            text_parts: list[str] = []
            tools_used: list[str] = []
            async for chunk in response.chunks:
                if isinstance(chunk, Text):
                    text_parts.append(chunk.text)
                elif isinstance(chunk, ToolCall):
                    tool_name = getattr(chunk, "name", "")
                    if tool_name and tool_name not in tools_used:
                        tools_used.append(tool_name)

            session.turn_count += 1
            final_text = "".join(text_parts).strip()
            if not final_text:
                final_text = "Antigravity đã xử lý xong nhưng không có nội dung văn bản trả về."
            return AgentReply(
                text=final_text,
                tools_used=tools_used,
                turn_count=session.turn_count,
            )

    async def reset_session(self, chat_id: str) -> None:
        """Đóng phiên hiện tại để bắt đầu cuộc hội thoại mới."""
        session = self._get_or_create_record(chat_id)
        async with session.lock:
            await self._close_agent(session)
            session.turn_count = 0

    async def set_mode(self, chat_id: str, new_mode: str) -> str:
        """Đổi chế độ quyền (readonly / workspace / full) cho phiên chat."""
        normalized = new_mode.strip().lower()
        if normalized not in ("readonly", "workspace", "full"):
            raise ValueError("Chế độ không hợp lệ. Chỉ hỗ trợ: readonly, workspace, full.")
        session = self._get_or_create_record(chat_id)
        async with session.lock:
            await self._close_agent(session)
            session.mode = normalized
            session.turn_count = 0
        return normalized

    async def set_workspace(self, chat_id: str, new_path: str) -> str:
        """Đổi thư mục làm việc cho phiên chat."""
        resolved = Path(new_path.strip().strip('"').strip("'")).expanduser().resolve()
        if not resolved.exists() or not resolved.is_dir():
            raise ValueError(f"Thư mục không tồn tại: {resolved}")
        session = self._get_or_create_record(chat_id)
        async with session.lock:
            await self._close_agent(session)
            session.workspace_dir = str(resolved)
            session.turn_count = 0
        return str(resolved)

    def get_status(self, chat_id: str) -> dict[str, Any]:
        session = self._get_or_create_record(chat_id)
        model_label = (
            self.cfg.ollama_model
            if self.cfg.ai_backend == "ollama"
            else (self.cfg.gemini_model or "Mặc định Antigravity SDK")
        )
        return {
            "backend": self.cfg.ai_backend,
            "model": model_label,
            "mode": session.mode,
            "workspace": session.workspace_dir,
            "active": session.agent is not None,
            "turn_count": session.turn_count,
            "skills_loaded": bool(self.cfg.skills_paths()),
        }

    async def close_all(self) -> None:
        """Đóng toàn bộ phiên Agent khi tắt Bridge."""
        for session in list(self._sessions.values()):
            async with session.lock:
                await self._close_agent(session)
        self._sessions.clear()
