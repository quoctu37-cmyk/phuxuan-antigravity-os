"""Async client giao tiếp với Zalo Bot API (bot-api.zapps.me / bot-api.zaloplatforms.com)."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Any

import httpx

logger = logging.getLogger("zalo_bridge.zalo")

ZALO_MAX_TEXT_LEN = 1900  # Giới hạn chính thức của Zalo Bot API là 2000 ký tự


@dataclass
class ZaloIncomingMessage:
    message_id: str
    chat_id: str
    sender_id: str
    sender_name: str
    text: str
    chat_type: str = "private"
    event_name: str = "message.text.received"
    raw: dict[str, Any] | None = None


class ZaloApiError(RuntimeError):
    """Lỗi trả về từ Zalo Bot API."""


def format_for_zalo(text: str) -> str:
    """Chuyển Markdown cơ bản sang văn bản gọn gàng dễ đọc trên Zalo điện thoại."""
    if not text:
        return ""
    cleaned = text.replace("\r\n", "\n").strip()
    # Bỏ ký hiệu heading Markdown (### Tiêu đề -> 【Tiêu đề】)
    cleaned = re.sub(r"(?m)^#{1,6}\s+(.+)$", r"▸ \1", cleaned)
    # Bỏ bold/italic thừa để dễ đọc trên Zalo
    cleaned = re.sub(r"\*\*(.+?)\*\*", r"\1", cleaned)
    cleaned = re.sub(r"__(.+?)__", r"\1", cleaned)
    # Gọn các khối code fence
    cleaned = re.sub(r"```[a-zA-Z0-9_-]*\n", "──────────\n", cleaned)
    cleaned = cleaned.replace("```", "──────────")
    # Giới hạn tối đa 2 dòng trống liên tiếp
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def split_zalo_message(text: str, max_len: int = ZALO_MAX_TEXT_LEN) -> list[str]:
    """Chia văn bản dài thành nhiều đoạn <= max_len, ưu tiên ngắt theo đoạn/dòng."""
    text = text.strip()
    if not text:
        return []
    if len(text) <= max_len:
        return [text]

    chunks: list[str] = []
    remaining = text
    while len(remaining) > max_len:
        window = remaining[:max_len]
        split_at = window.rfind("\n\n")
        if split_at < max_len // 3:
            split_at = window.rfind("\n")
        if split_at < max_len // 3:
            split_at = window.rfind(" ")
        if split_at <= 0:
            split_at = max_len

        part = remaining[:split_at].strip()
        if part:
            chunks.append(part)
        remaining = remaining[split_at:].lstrip()

    if remaining:
        chunks.append(remaining)

    if len(chunks) > 1:
        total = len(chunks)
        return [f"[{idx}/{total}]\n{part}" for idx, part in enumerate(chunks, start=1)]
    return chunks


def parse_updates_payload(payload: dict[str, Any]) -> list[ZaloIncomingMessage]:
    """Phân tích JSON từ getUpdates (hỗ trợ cả result là 1 object lẫn danh sách)."""
    if not isinstance(payload, dict) or not payload.get("ok"):
        return []

    result = payload.get("result")
    if not result:
        return []

    items = result if isinstance(result, list) else [result]
    messages: list[ZaloIncomingMessage] = []

    for item in items:
        if not isinstance(item, dict):
            continue
        event_name = str(item.get("event_name") or "message.text.received")
        msg = item.get("message") if isinstance(item.get("message"), dict) else item
        if not isinstance(msg, dict):
            continue

        chat = msg.get("chat") if isinstance(msg.get("chat"), dict) else {}
        sender = msg.get("from") if isinstance(msg.get("from"), dict) else {}

        chat_id = str(chat.get("id") or sender.get("id") or "").strip()
        text = str(msg.get("text") or "").strip()
        if not chat_id or not text:
            continue

        message_id = str(
            msg.get("message_id")
            or item.get("update_id")
            or f"{chat_id}:{msg.get('date', '')}:{hash(text)}"
        )
        sender_id = str(sender.get("id") or chat_id)
        sender_name = str(
            sender.get("display_name")
            or sender.get("name")
            or sender.get("username")
            or "Người dùng Zalo"
        )
        chat_type = str(chat.get("chat_type") or chat.get("type") or "private")

        messages.append(
            ZaloIncomingMessage(
                message_id=message_id,
                chat_id=chat_id,
                sender_id=sender_id,
                sender_name=sender_name,
                text=text,
                chat_type=chat_type,
                event_name=event_name,
                raw=item,
            )
        )
    return messages


class ZaloBotClient:
    """Async HTTP client cho Zalo Bot API."""

    def __init__(self, token: str, api_base: str = "https://bot-api.zapps.me") -> None:
        self.token = token.strip()
        self.api_base = api_base.rstrip("/")
        self._client: httpx.AsyncClient | None = None

    def _endpoint(self, method: str) -> str:
        return f"{self.api_base}/bot{self.token}/{method}"

    async def __aenter__(self) -> "ZaloBotClient":
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(connect=10.0, read=70.0, write=15.0, pool=10.0),
            headers={"Content-Type": "application/json"},
        )
        return self

    async def __aexit__(self, *args: Any) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    def _require_client(self) -> httpx.AsyncClient:
        if self._client is None:
            raise RuntimeError("ZaloBotClient chưa được mở bằng 'async with'.")
        return self._client

    async def _post(
        self,
        method: str,
        payload: dict[str, Any] | None = None,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        client = self._require_client()
        url = self._endpoint(method)
        response = await client.post(
            url,
            json=payload or {},
            timeout=timeout,
        )
        if response.status_code == 408:
            # Hết thời gian chờ long-polling khi chưa có tin nhắn mới
            return {"ok": True, "result": None}
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise ZaloApiError(f"Phản hồi không hợp lệ từ {method}: {data!r}")
        if data.get("ok") is False:
            error_code = data.get("error_code", "")
            desc = data.get("description") or data.get("message") or str(data)
            if str(error_code) == "408":
                return {"ok": True, "result": None}
            raise ZaloApiError(f"Zalo API lỗi ({method}) [{error_code}]: {desc}")
        return data

    async def get_me(self) -> dict[str, Any]:
        """Kiểm tra token và lấy thông tin bot."""
        data = await self._post("getMe", {}, timeout=15.0)
        return data.get("result") or data

    async def delete_webhook(self) -> bool:
        """Xóa webhook (nếu từng thiết lập) để chuyển sang chế độ long-polling getUpdates."""
        try:
            await self._post("deleteWebhook", {}, timeout=15.0)
            return True
        except Exception as exc:  # noqa: BLE001
            logger.debug("deleteWebhook bỏ qua: %s", exc)
            return False

    async def get_updates(self, timeout: int = 25) -> list[ZaloIncomingMessage]:
        """Lấy tin nhắn mới gửi đến bot bằng long-polling."""
        try:
            data = await self._post(
                "getUpdates",
                {"timeout": str(timeout)},
                timeout=float(timeout + 10),
            )
        except httpx.ReadTimeout:
            return []
        return parse_updates_payload(data)

    async def send_chat_action(self, chat_id: str, action: str = "typing") -> None:
        """Gửi trạng thái đang nhập (typing) để người dùng biết Antigravity đang xử lý."""
        try:
            await self._post(
                "sendChatAction",
                {"chat_id": chat_id, "action": action},
                timeout=10.0,
            )
        except Exception as exc:  # noqa: BLE001
            logger.debug("sendChatAction bỏ qua: %s", exc)

    async def send_message(
        self,
        chat_id: str,
        text: str,
        *,
        format_markdown: bool = True,
    ) -> list[dict[str, Any]]:
        """Gửi tin nhắn text, tự động định dạng và chia nhỏ nếu vượt giới hạn Zalo."""
        prepared = format_for_zalo(text) if format_markdown else text.strip()
        parts = split_zalo_message(prepared)
        results: list[dict[str, Any]] = []
        for part in parts:
            data = await self._post(
                "sendMessage",
                {"chat_id": chat_id, "text": part},
                timeout=20.0,
            )
            results.append(data)
        return results

    async def send_photo(self, chat_id: str, photo_url: str, caption: str = "") -> dict[str, Any]:
        """Gửi ảnh theo URL kèm chú thích."""
        payload: dict[str, Any] = {"chat_id": chat_id, "photo": photo_url}
        if caption:
            payload["caption"] = caption[:500]
        return await self._post("sendPhoto", payload, timeout=20.0)
