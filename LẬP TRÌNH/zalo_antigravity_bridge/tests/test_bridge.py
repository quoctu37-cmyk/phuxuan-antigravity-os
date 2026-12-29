"""Bộ test kiểm chứng Zalo Bot <-> Antigravity Bridge."""

from __future__ import annotations

import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

import httpx

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from antigravity_runner import AgentReply, build_agent_config, build_policies
from bridge import ZaloAntigravityBridge
from config import BridgeConfig, load_dotenv, save_dotenv
from zalo_client import (
    ZALO_MAX_TEXT_LEN,
    ZaloBotClient,
    ZaloIncomingMessage,
    format_for_zalo,
    parse_updates_payload,
    split_zalo_message,
)


class FakeZaloClient:
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []
        self.actions: list[tuple[str, str]] = []

    async def send_message(
        self,
        chat_id: str,
        text: str,
        *,
        format_markdown: bool = True,
    ) -> list[dict[str, Any]]:
        self.sent.append((chat_id, text))
        return [{"ok": True}]

    async def send_chat_action(self, chat_id: str, action: str = "typing") -> None:
        self.actions.append((chat_id, action))


class FakeSessionManager:
    def __init__(self, workspace: str) -> None:
        self.workspace = workspace
        self.mode = "workspace"
        self.turns = 0
        self.prompts: list[tuple[str, str]] = []
        self.reset_called = False

    async def ask(self, chat_id: str, prompt: str) -> AgentReply:
        self.prompts.append((chat_id, prompt))
        self.turns += 1
        return AgentReply(
            text=f"Đã xử lý yêu cầu: {prompt}",
            tools_used=["list_directory", "view_file"],
            turn_count=self.turns,
        )

    async def reset_session(self, chat_id: str) -> None:
        self.reset_called = True
        self.turns = 0

    async def set_mode(self, chat_id: str, new_mode: str) -> str:
        if new_mode not in ("readonly", "workspace", "full"):
            raise ValueError("Chế độ không hợp lệ.")
        self.mode = new_mode
        return new_mode

    async def set_workspace(self, chat_id: str, new_path: str) -> str:
        p = Path(new_path)
        if not p.is_dir():
            raise ValueError("Thư mục không tồn tại.")
        self.workspace = str(p)
        return self.workspace

    def get_status(self, chat_id: str) -> dict[str, Any]:
        return {
            "backend": "gemini",
            "model": "Mặc định Antigravity SDK",
            "mode": self.mode,
            "workspace": self.workspace,
            "active": True,
            "turn_count": self.turns,
            "skills_loaded": True,
        }

    async def close_all(self) -> None:
        return None


class TestConfigAndZaloClient(unittest.TestCase):
    def test_dotenv_roundtrip_and_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            save_dotenv(
                {
                    "ZALO_BOT_TOKEN": "123:secret",
                    "ALLOWED_CHAT_IDS": "u1, u2",
                    "AI_BACKEND": "gemini",
                    "GEMINI_API_KEY": "fake-key",
                    "WORKSPACE_DIR": tmp,
                    "AGENT_MODE": "readonly",
                },
                env_file,
            )
            loaded = load_dotenv(env_file, override=True)
            self.assertEqual(loaded["ZALO_BOT_TOKEN"], "123:secret")

            cfg = BridgeConfig.from_env(env_file)
            self.assertEqual(cfg.allowed_chat_ids, {"u1", "u2"})
            self.assertEqual(cfg.agent_mode, "readonly")
            self.assertEqual(cfg.validate(), [])

    def test_parse_updates_single_object_and_list(self) -> None:
        single_payload = {
            "ok": True,
            "result": {
                "event_name": "message.text.received",
                "message": {
                    "message_id": "m1",
                    "text": "Xin chào Antigravity",
                    "chat": {"id": "chat_999", "chat_type": "private"},
                    "from": {"id": "chat_999", "display_name": "Quốc Tú"},
                },
            },
        }
        msgs = parse_updates_payload(single_payload)
        self.assertEqual(len(msgs), 1)
        self.assertEqual(msgs[0].chat_id, "chat_999")
        self.assertEqual(msgs[0].sender_name, "Quốc Tú")
        self.assertEqual(msgs[0].text, "Xin chào Antigravity")

        list_payload = {
            "ok": True,
            "result": [single_payload["result"]],
        }
        msgs2 = parse_updates_payload(list_payload)
        self.assertEqual(len(msgs2), 1)
        self.assertEqual(msgs2[0].message_id, "m1")

    def test_format_and_split_long_message(self) -> None:
        md = "### Báo cáo\n**Tổng doanh thu**: 100 tỷ\n```python\nprint('ok')\n```"
        formatted = format_for_zalo(md)
        self.assertIn("▸ Báo cáo", formatted)
        self.assertNotIn("**", formatted)
        self.assertNotIn("```", formatted)

        long_text = "\n\n".join(f"Đoạn {i}: " + ("Nội dung dài " * 25) for i in range(15))
        chunks = split_zalo_message(long_text, max_len=ZALO_MAX_TEXT_LEN)
        self.assertGreater(len(chunks), 1)
        for chunk in chunks:
            self.assertLessEqual(len(chunk), ZALO_MAX_TEXT_LEN + 20)
            self.assertTrue(chunk.startswith("["))

    def test_zalo_http_mock_transport(self) -> None:
        calls: list[tuple[str, dict[str, Any]]] = []

        def handler(request: httpx.Request) -> httpx.Response:
            body = json.loads(request.content.decode("utf-8"))
            method = request.url.path.rsplit("/", 1)[-1]
            calls.append((method, body))
            if method == "getMe":
                return httpx.Response(200, json={"ok": True, "result": {"display_name": "AGY Bot"}})
            if method == "getUpdates":
                return httpx.Response(408, json={"ok": False, "error_code": 408})
            if method == "sendMessage":
                return httpx.Response(200, json={"ok": True, "result": {"message_id": "out1"}})
            return httpx.Response(200, json={"ok": True})

        async def run() -> None:
            client = ZaloBotClient("999:tok", "https://bot-api.zapps.me")
            client._client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
            try:
                me = await client.get_me()
                self.assertEqual(me["display_name"], "AGY Bot")
                updates = await client.get_updates(timeout=5)
                self.assertEqual(updates, [])
                await client.send_message("u1", "Xin chào!")
            finally:
                await client._client.aclose()

        asyncio.run(run())
        self.assertEqual([c[0] for c in calls], ["getMe", "getUpdates", "sendMessage"])


class TestAntigravitySDKConfig(unittest.TestCase):
    def test_build_gemini_and_ollama_configs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg_gemini = BridgeConfig(
                zalo_bot_token="1:a",
                ai_backend="gemini",
                gemini_api_key="test-gemini-key",
                workspace_dir=tmp,
                agent_mode="workspace",
                load_global_skills=False,
            )
            sdk_cfg = build_agent_config(
                cfg_gemini,
                workspace_dir=tmp,
                mode="workspace",
                save_dir=Path(tmp) / "save_gemini",
            )
            self.assertEqual(len(sdk_cfg.workspaces), 1)
            self.assertGreaterEqual(len(build_policies("readonly")), 8)
            self.assertEqual(len(build_policies("full")), 1)

            cfg_ollama = BridgeConfig(
                zalo_bot_token="1:a",
                ai_backend="ollama",
                ollama_base_url="http://localhost:11434/v1",
                ollama_model="qwen2.5:7b",
                workspace_dir=tmp,
                agent_mode="readonly",
                load_global_skills=False,
            )
            sdk_ollama = build_agent_config(
                cfg_ollama,
                workspace_dir=tmp,
                mode="readonly",
                save_dir=Path(tmp) / "save_ollama",
            )
            self.assertEqual(sdk_ollama.model, "qwen2.5:7b")


class TestBridgeFlow(unittest.TestCase):
    def test_whitelist_commands_and_agent_flow(self) -> None:
        async def run() -> None:
            with tempfile.TemporaryDirectory() as tmp:
                cfg = BridgeConfig(
                    zalo_bot_token="1:a",
                    allowed_chat_ids={"owner_1"},
                    ai_backend="gemini",
                    gemini_api_key="k",
                    workspace_dir=tmp,
                )
                fake_zalo = FakeZaloClient()
                fake_sessions = FakeSessionManager(tmp)
                bridge = ZaloAntigravityBridge(cfg, zalo=fake_zalo, sessions=fake_sessions)  # type: ignore[arg-type]

                # 1. Người lạ bị chặn
                await bridge.handle_message(
                    ZaloIncomingMessage("m_stranger", "stranger_9", "stranger_9", "Lạ", "Xóa hết file")
                )
                self.assertEqual(len(fake_sessions.prompts), 0)
                self.assertIn("chưa được cấp quyền", fake_zalo.sent[-1][1])

                # 2. Lệnh /id vẫn hoạt động với bất kỳ ai để hỗ trợ thiết lập ban đầu
                await bridge.handle_message(
                    ZaloIncomingMessage("m_id", "stranger_9", "stranger_9", "Lạ", "/id")
                )
                self.assertIn("stranger_9", fake_zalo.sent[-1][1])

                # 3. Chủ máy gửi lệnh /status, /mode, /new
                await bridge.handle_message(
                    ZaloIncomingMessage("m_st", "owner_1", "owner_1", "Tú", "/status")
                )
                self.assertIn("TRẠNG THÁI", fake_zalo.sent[-1][1])

                await bridge.handle_message(
                    ZaloIncomingMessage("m_mode", "owner_1", "owner_1", "Tú", "/mode full")
                )
                self.assertEqual(fake_sessions.mode, "full")

                await bridge.handle_message(
                    ZaloIncomingMessage("m_new", "owner_1", "owner_1", "Tú", "/new")
                )
                self.assertTrue(fake_sessions.reset_called)

                # 4. Chủ máy gửi câu hỏi thực tế -> gọi Antigravity & trả kết quả kèm tools
                await bridge.handle_message(
                    ZaloIncomingMessage("m_q1", "owner_1", "owner_1", "Tú", "Kiểm tra thư mục dự án")
                )
                self.assertEqual(fake_sessions.prompts, [("owner_1", "Kiểm tra thư mục dự án")])
                self.assertIn("Đã xử lý yêu cầu", fake_zalo.sent[-1][1])
                self.assertIn("list_directory", fake_zalo.sent[-1][1])

                # 5. Tin nhắn trùng message_id bị bỏ qua
                sent_before = len(fake_zalo.sent)
                await bridge.handle_message(
                    ZaloIncomingMessage("m_q1", "owner_1", "owner_1", "Tú", "Kiểm tra thư mục dự án")
                )
                self.assertEqual(len(fake_zalo.sent), sent_before)

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main(verbosity=2)
