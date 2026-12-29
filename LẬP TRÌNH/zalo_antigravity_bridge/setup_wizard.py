"""Trình hướng dẫn cài đặt nhanh file .env và kiểm tra kết nối Zalo Bot."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from config import DEFAULT_ENV_PATH, DEFAULT_WORKSPACE, load_dotenv, save_dotenv
from zalo_client import ZaloBotClient


def _ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{prompt}{suffix}: ").strip()
    return value if value else default


async def _test_zalo_token(token: str, api_base: str) -> tuple[bool, str]:
    try:
        async with ZaloBotClient(token, api_base) as client:
            me = await client.get_me()
        name = me.get("display_name") or me.get("name") or me.get("id") or "Zalo Bot"
        return True, f"Kết nối thành công! Tên bot: {name}"
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("=" * 64)
    print("  CÀI ĐẶT KẾT NỐI ZALO BOT <-> ANTIGRAVITY")
    print("=" * 64)
    existing = load_dotenv(DEFAULT_ENV_PATH, override=False)

    print("\nBước 1/4: Thông tin Zalo Bot")
    print("  • Mở https://bot.zapps.me (hoặc https://bot.zaloplatforms.com)")
    print("  • Tạo Bot mới và copy Bot Token (dạng 123456:abc-xyz...)\n")
    zalo_token = _ask("Nhập ZALO_BOT_TOKEN", existing.get("ZALO_BOT_TOKEN", ""))
    zalo_api_base = _ask(
        "ZALO_API_BASE (để mặc định nếu không rõ)",
        existing.get("ZALO_API_BASE", "https://bot-api.zapps.me"),
    )

    if zalo_token:
        print("⏳ Đang kiểm tra kết nối tới Zalo Bot API...")
        ok, info = asyncio.run(_test_zalo_token(zalo_token, zalo_api_base))
        if ok:
            print(f"✅ {info}")
        else:
            print(f"⚠️ Chưa kết nối được với {zalo_api_base}: {info}")
            alt_base = (
                "https://bot-api.zaloplatforms.com"
                if "zapps.me" in zalo_api_base
                else "https://bot-api.zapps.me"
            )
            print(f"⏳ Đang thử endpoint dự phòng {alt_base}...")
            ok2, info2 = asyncio.run(_test_zalo_token(zalo_token, alt_base))
            if ok2:
                print(f"✅ {info2}")
                zalo_api_base = alt_base
            else:
                print(f"⚠️ Vẫn chưa xác thực được token ({info2}). Anh vẫn có thể lưu và kiểm tra lại sau.")

    print("\nBước 2/4: Chọn AI Backend cho Antigravity SDK")
    print("  1. gemini (Khuyên dùng — dùng Gemini API Key từ https://aistudio.google.com/apikey)")
    print("  2. ollama (Chạy nội bộ miễn phí qua Ollama trên máy tính)")
    backend_default = existing.get("AI_BACKEND", "gemini")
    backend_choice = _ask("Chọn backend (gemini / ollama)", backend_default).lower()
    if backend_choice not in ("gemini", "ollama"):
        backend_choice = "gemini"

    gemini_key = existing.get("GEMINI_API_KEY", "")
    gemini_model = existing.get("GEMINI_MODEL", "")
    ollama_url = existing.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
    ollama_model = existing.get("OLLAMA_MODEL", "qwen2.5:7b")

    if backend_choice == "gemini":
        gemini_key = _ask("Nhập GEMINI_API_KEY", gemini_key)
        gemini_model = _ask(
            "GEMINI_MODEL (để trống dùng mặc định Antigravity SDK)",
            gemini_model,
        )
    else:
        ollama_url = _ask("OLLAMA_BASE_URL", ollama_url)
        ollama_model = _ask("OLLAMA_MODEL", ollama_model)

    print("\nBước 3/4: Bảo mật Zalo Chat ID")
    print("  • Nếu chưa biết Chat ID: nhấn Enter để bỏ trống.")
    print("  • Sau đó chạy CHAY_BOT_ZALO.bat rồi nhắn '/id' cho bot trên Zalo để lấy mã và quay lại điền.")
    allowed_ids = _ask("Nhập ALLOWED_CHAT_IDS", existing.get("ALLOWED_CHAT_IDS", ""))

    print("\nBước 4/4: Thư mục làm việc & Chế độ quyền")
    workspace_dir = _ask(
        "WORKSPACE_DIR",
        existing.get("WORKSPACE_DIR", str(DEFAULT_WORKSPACE)),
    )
    if not Path(workspace_dir).exists():
        print(f"⚠️ Cảnh báo: thư mục '{workspace_dir}' chưa tồn tại.")

    print("  • readonly  : Chỉ đọc file & tra cứu web (an toàn nhất)")
    print("  • workspace : Đọc + tạo/sửa file trong Workspace (chặn lệnh terminal)")
    print("  • full      : Toàn quyền trong Workspace (gồm cả chạy lệnh terminal)")
    agent_mode = _ask("AGENT_MODE", existing.get("AGENT_MODE", "workspace")).lower()
    if agent_mode not in ("readonly", "workspace", "full"):
        agent_mode = "workspace"

    save_dotenv(
        {
            "ZALO_BOT_TOKEN": zalo_token,
            "ZALO_API_BASE": zalo_api_base,
            "ALLOWED_CHAT_IDS": allowed_ids,
            "AI_BACKEND": backend_choice,
            "GEMINI_API_KEY": gemini_key,
            "GEMINI_MODEL": gemini_model,
            "OLLAMA_BASE_URL": ollama_url,
            "OLLAMA_MODEL": ollama_model,
            "WORKSPACE_DIR": workspace_dir,
            "AGENT_MODE": agent_mode,
            "LOAD_GLOBAL_SKILLS": existing.get("LOAD_GLOBAL_SKILLS", "true"),
            "POLL_TIMEOUT": existing.get("POLL_TIMEOUT", "25"),
        },
        DEFAULT_ENV_PATH,
    )

    print("\n" + "=" * 64)
    print(f"✅ Đã lưu cấu hình vào: {DEFAULT_ENV_PATH}")
    print("👉 Bước tiếp theo: nháy đúp vào CHAY_BOT_ZALO.bat để bật kết nối!")
    print("=" * 64)


if __name__ == "__main__":
    main()
