"""Bridge 2 chiều kết nối Zalo Bot (bot.zapps.me) với Antigravity Agent."""

from __future__ import annotations

import asyncio
import contextlib
import logging
import signal
import sys
from collections import deque
from pathlib import Path
from typing import Any

from antigravity_runner import AntigravitySessionManager
from config import BASE_DIR, DEFAULT_ENV_PATH, BridgeConfig
from zalo_client import ZaloApiError, ZaloBotClient, ZaloIncomingMessage

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logger = logging.getLogger("zalo_bridge")

HELP_TEXT = """🤖 HƯỚNG DẪN DÙNG ZALO ↔ ANTIGRAVITY

Gửi bất kỳ câu hỏi hoặc yêu cầu nào để Antigravity xử lý trực tiếp trên máy tính của anh.

Các lệnh điều khiển nhanh:
• /help — Xem hướng dẫn này
• /id — Xem Zalo Chat ID của anh
• /status — Xem cấu hình model, workspace & chế độ quyền
• /new (hoặc /reset) — Tạo phiên hội thoại mới (xóa ngữ cảnh cũ)
• /mode readonly — Chỉ đọc file & tra cứu web (an toàn nhất)
• /mode workspace — Đọc + tạo/sửa file trong Workspace
• /mode full — Toàn quyền gồm cả chạy lệnh terminal trong Workspace
• /ws <đường_dẫn> — Đổi thư mục làm việc của phiên chat"""


class ZaloAntigravityBridge:
    """Điều phối nhận tin nhắn Zalo -> chạy Antigravity -> trả kết quả về Zalo."""

    def __init__(
        self,
        cfg: BridgeConfig,
        zalo: ZaloBotClient | None = None,
        sessions: AntigravitySessionManager | None = None,
    ) -> None:
        self.cfg = cfg
        self.zalo = zalo or ZaloBotClient(cfg.zalo_bot_token, cfg.zalo_api_base)
        self.sessions = sessions or AntigravitySessionManager(cfg)
        self._seen_ids: deque[str] = deque(maxlen=500)
        self._stop_event = asyncio.Event()
        self._active_tasks: set[asyncio.Task[Any]] = set()

    def is_authorized(self, chat_id: str) -> bool:
        return bool(self.cfg.allowed_chat_ids) and chat_id in self.cfg.allowed_chat_ids

    def _mark_seen(self, message_id: str) -> bool:
        """Trả về True nếu là tin nhắn mới, False nếu đã xử lý trước đó."""
        if message_id in self._seen_ids:
            return False
        self._seen_ids.append(message_id)
        return True

    async def _typing_loop(self, chat_id: str, stop_typing: asyncio.Event) -> None:
        while not stop_typing.is_set():
            await self.zalo.send_chat_action(chat_id, "typing")
            try:
                await asyncio.wait_for(stop_typing.wait(), timeout=4.5)
            except asyncio.TimeoutError:
                continue

    async def handle_message(self, msg: ZaloIncomingMessage) -> None:
        """Xử lý một tin nhắn đến từ Zalo."""
        if not self._mark_seen(msg.message_id):
            return

        text = msg.text.strip()
        lower = text.lower()
        logger.info(
            "Tin nhắn từ %s (chat_id=%s): %s",
            msg.sender_name,
            msg.chat_id,
            text[:120],
        )

        # Lệnh /id luôn hoạt động kể cả khi chưa thêm vào ALLOWED_CHAT_IDS
        if lower in ("/id", "/start"):
            auth_note = (
                "✅ Tài khoản này ĐÃ được cấp quyền điều khiển Antigravity."
                if self.is_authorized(msg.chat_id)
                else (
                    "🔒 Tài khoản này CHƯA có trong ALLOWED_CHAT_IDS.\n"
                    f"Hãy thêm dòng sau vào file .env rồi khởi động lại bot:\n"
                    f"ALLOWED_CHAT_IDS={msg.chat_id}"
                )
            )
            await self.zalo.send_message(
                msg.chat_id,
                f"🆔 Zalo Chat ID của anh: {msg.chat_id}\n"
                f"👤 Tên hiển thị: {msg.sender_name}\n\n{auth_note}",
                format_markdown=False,
            )
            return

        # Kiểm tra whitelist bảo mật
        if not self.is_authorized(msg.chat_id):
            logger.warning(
                "Chặn tin nhắn từ chat_id chưa cấp quyền: %s (%s)",
                msg.chat_id,
                msg.sender_name,
            )
            if not self.cfg.allowed_chat_ids:
                await self.zalo.send_message(
                    msg.chat_id,
                    "🔒 Bot đang ở chế độ khóa an toàn vì chưa cấu hình ALLOWED_CHAT_IDS.\n\n"
                    f"Chat ID của anh là:\n{msg.chat_id}\n\n"
                    "Hãy chạy CAI_DAT_CAUHINH.bat (hoặc điền mã này vào file .env) "
                    "rồi khởi động lại bot để bắt đầu điều khiển Antigravity.",
                    format_markdown=False,
                )
            else:
                await self.zalo.send_message(
                    msg.chat_id,
                    "⛔ Tài khoản Zalo này chưa được cấp quyền truy cập Antigravity trên máy tính.",
                    format_markdown=False,
                )
            return

        # Xử lý các lệnh slash điều khiển phiên
        if lower == "/help":
            await self.zalo.send_message(msg.chat_id, HELP_TEXT, format_markdown=False)
            return

        if lower in ("/new", "/reset"):
            await self.sessions.reset_session(msg.chat_id)
            await self.zalo.send_message(
                msg.chat_id,
                "🔄 Đã tạo phiên hội thoại Antigravity mới. Anh có thể gửi yêu cầu tiếp theo!",
                format_markdown=False,
            )
            return

        if lower == "/status":
            st = self.sessions.get_status(msg.chat_id)
            status_msg = (
                "📊 TRẠNG THÁI ZALO ↔ ANTIGRAVITY\n"
                f"• Backend AI: {st['backend']}\n"
                f"• Model: {st['model']}\n"
                f"• Chế độ quyền: {st['mode']}\n"
                f"• Workspace: {st['workspace']}\n"
                f"• Số lượt hội thoại phiên này: {st['turn_count']}\n"
                f"• Nạp Global Skills: {'Có' if st['skills_loaded'] else 'Không'}"
            )
            await self.zalo.send_message(msg.chat_id, status_msg, format_markdown=False)
            return

        if lower.startswith("/mode"):
            parts = text.split(maxsplit=1)
            if len(parts) < 2:
                st = self.sessions.get_status(msg.chat_id)
                await self.zalo.send_message(
                    msg.chat_id,
                    f"Chế độ hiện tại: {st['mode']}\n"
                    "Dùng: /mode readonly | /mode workspace | /mode full",
                    format_markdown=False,
                )
                return
            try:
                mode = await self.sessions.set_mode(msg.chat_id, parts[1])
                await self.zalo.send_message(
                    msg.chat_id,
                    f"✅ Đã chuyển sang chế độ quyền: {mode} (phiên hội thoại đã được khởi động lại).",
                    format_markdown=False,
                )
            except ValueError as exc:
                await self.zalo.send_message(msg.chat_id, f"⚠️ {exc}", format_markdown=False)
            return

        if lower.startswith("/ws"):
            parts = text.split(maxsplit=1)
            if len(parts) < 2:
                st = self.sessions.get_status(msg.chat_id)
                await self.zalo.send_message(
                    msg.chat_id,
                    f"Workspace hiện tại:\n{st['workspace']}\n\nDùng: /ws <đường_dẫn_thư_mục>",
                    format_markdown=False,
                )
                return
            try:
                ws = await self.sessions.set_workspace(msg.chat_id, parts[1])
                await self.zalo.send_message(
                    msg.chat_id,
                    f"📁 Đã chuyển Workspace sang:\n{ws}\n(Phiên hội thoại mới đã sẵn sàng.)",
                    format_markdown=False,
                )
            except ValueError as exc:
                await self.zalo.send_message(msg.chat_id, f"⚠️ {exc}", format_markdown=False)
            return

        # Gửi yêu cầu thực tế vào Antigravity Agent
        stop_typing = asyncio.Event()
        typing_task = asyncio.create_task(self._typing_loop(msg.chat_id, stop_typing))
        try:
            reply = await self.sessions.ask(msg.chat_id, text)
            body = reply.text
            if reply.tools_used:
                tools_summary = ", ".join(reply.tools_used)
                body = f"{body}\n\n🛠 Công cụ đã dùng: {tools_summary}"
            await self.zalo.send_message(msg.chat_id, body, format_markdown=True)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Lỗi khi chạy Antigravity cho chat_id=%s", msg.chat_id)
            err_text = str(exc)
            if "does not support tools" in err_text:
                friendly = (
                    "⚠️ Model Ollama hiện tại không hỗ trợ gọi công cụ (tool-calling) của Antigravity.\n"
                    "• Cách 1 (khuyên dùng): điền GEMINI_API_KEY vào file .env và đặt AI_BACKEND=gemini.\n"
                    "• Cách 2 (chạy nội bộ): cài model hỗ trợ tools như 'ollama pull qwen2.5:7b' rồi đổi OLLAMA_MODEL=qwen2.5:7b."
                )
            else:
                friendly = f"❌ Antigravity gặp lỗi khi xử lý:\n{type(exc).__name__}: {exc}"
            await self.zalo.send_message(msg.chat_id, friendly, format_markdown=False)
        finally:
            stop_typing.set()
            typing_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await typing_task

    def _spawn_message_task(self, msg: ZaloIncomingMessage) -> None:
        task = asyncio.create_task(self.handle_message(msg))
        self._active_tasks.add(task)
        task.add_done_callback(self._active_tasks.discard)

    def request_stop(self) -> None:
        self._stop_event.set()

    async def run_forever(self) -> None:
        """Khởi động vòng lặp long-polling nhận tin nhắn Zalo."""
        async with self.zalo:
            me = await self.zalo.get_me()
            bot_name = me.get("display_name") or me.get("name") or me.get("id") or "Zalo Bot"
            await self.zalo.delete_webhook()

            print("=" * 64)
            print("  ZALO BOT <-> ANTIGRAVITY BRIDGE ĐANG CHẠY")
            print("=" * 64)
            print(f"  Bot Zalo      : {bot_name}")
            print(f"  Zalo API      : {self.cfg.zalo_api_base}")
            print(f"  AI Backend    : {self.cfg.ai_backend}")
            print(f"  Chế độ quyền  : {self.cfg.agent_mode}")
            print(f"  Workspace     : {self.cfg.workspace_dir}")
            if self.cfg.allowed_chat_ids:
                print(f"  Chat IDs phép : {', '.join(sorted(self.cfg.allowed_chat_ids))}")
            else:
                print("  Chat IDs phép : (CHƯA CẤU HÌNH - hãy nhắn /id cho bot trên Zalo)")
            print("  Nhấn Ctrl+C để dừng.")
            print("=" * 64)

            backoff = 2.0
            try:
                while not self._stop_event.is_set():
                    try:
                        messages = await self.zalo.get_updates(timeout=self.cfg.poll_timeout)
                        backoff = 2.0
                        for msg in messages:
                            self._spawn_message_task(msg)
                    except ZaloApiError as exc:
                        logger.error("Lỗi Zalo API: %s (thử lại sau %.0fs)", exc, backoff)
                        await asyncio.sleep(backoff)
                        backoff = min(backoff * 2, 30.0)
                    except Exception as exc:  # noqa: BLE001
                        logger.warning("Lỗi mạng/polling: %s (thử lại sau %.0fs)", exc, backoff)
                        await asyncio.sleep(backoff)
                        backoff = min(backoff * 2, 30.0)
            finally:
                logger.info("Đang dừng các phiên Antigravity...")
                for task in list(self._active_tasks):
                    task.cancel()
                if self._active_tasks:
                    await asyncio.gather(*self._active_tasks, return_exceptions=True)
                await self.sessions.close_all()
                logger.info("Đã tắt Zalo <-> Antigravity Bridge an toàn.")


async def async_main(env_path: Path = DEFAULT_ENV_PATH) -> int:
    cfg = BridgeConfig.from_env(env_path)
    errors = cfg.validate()
    if errors:
        print("\n⚠️ CHƯA THỂ KHỞI ĐỘNG BRIDGE — THIẾU CẤU HÌNH:")
        for err in errors:
            print(f"  - {err}")
        print(f"\n👉 Hãy chạy file CAI_DAT_CAUHINH.bat trong thư mục:\n   {BASE_DIR}\n")
        return 1

    bridge = ZaloAntigravityBridge(cfg)
    loop = asyncio.get_running_loop()
    for sig_name in ("SIGINT", "SIGTERM"):
        sig = getattr(signal, sig_name, None)
        if sig is not None:
            with contextlib.suppress(NotImplementedError):
                loop.add_signal_handler(sig, bridge.request_stop)

    try:
        await bridge.run_forever()
    except KeyboardInterrupt:
        bridge.request_stop()
    return 0


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        code = asyncio.run(async_main())
    except KeyboardInterrupt:
        code = 0
    raise SystemExit(code)


if __name__ == "__main__":
    main()
