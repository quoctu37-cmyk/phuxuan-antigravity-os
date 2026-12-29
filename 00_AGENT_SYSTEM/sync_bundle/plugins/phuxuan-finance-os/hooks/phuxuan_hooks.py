#!/usr/bin/env python3
"""
Antigravity Lifecycle Hook for phuxuan-finance-os:
- PostToolUse (run_command): Theo dõi các lệnh tạo/chỉnh sửa file Excel (.xlsx/.xlsm)
  và ghi nhận khi verify_completion_gate.py đã chạy thành công.
- Stop: Nếu trong cùng lượt tương tác có lệnh ghi/sửa file Excel mà chưa chạy
  verify_completion_gate.py sau đó (và chưa kích hoạt continuationActive),
  hook buộc Agent chạy kiểm toán Excel COM thật trước khi báo cáo hoàn thành.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

GATE_SCRIPT_MARKER = "verify_completion_gate.py"

# Các dấu hiệu lệnh chạy tạo/sửa file Excel thật (tránh bắt nhầm lệnh đọc/liệt kê)
EXCEL_WRITE_PATTERNS = [
    re.compile(r"reconcile_supply_and_repair_batch\.py", re.IGNORECASE),
    re.compile(r"build_costing_template\.py", re.IGNORECASE),
    re.compile(r"build_finance_control_template\.py", re.IGNORECASE),
    re.compile(r"kiem_tra_gia\.py", re.IGNORECASE),
    re.compile(r"build_stock_trading_system\.py", re.IGNORECASE),
    re.compile(r"xl_recalc\.py", re.IGNORECASE),
    re.compile(r"\b(openpyxl|xlsxwriter|to_excel|save_workbook)\b", re.IGNORECASE),
    re.compile(r"python(?:\d+)?\s+[^\n]*\.(?:py)\b[^\n]*\.(?:xlsx|xlsm)\b", re.IGNORECASE),
]

READ_ONLY_PATTERNS = [
    re.compile(r"xl_dump\.py|xl_audit\.py|inspect_excel\.py|audit_finance_settlement\.py", re.IGNORECASE),
    re.compile(r"^\s*(?:Get-ChildItem|dir|ls|Select-String|Get-FileHash|Test-Path)\b", re.IGNORECASE),
]


def _state_file(conversation_id: str) -> Path:
    safe_id = re.sub(r"[^a-zA-Z0-9_-]", "_", conversation_id or "default")[:64]
    return Path(tempfile.gettempdir()) / f"agy_phuxuan_gate_{safe_id}.json"


def _turn_hash(last_user_input: str) -> str:
    return hashlib.sha256((last_user_input or "").encode("utf-8", errors="ignore")).hexdigest()[:16]


def _load_state(path: Path) -> dict:
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def _save_state(path: Path, data: dict) -> None:
    try:
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def _extract_command(payload: dict) -> str:
    tool_call = payload.get("toolCall") or {}
    args = tool_call.get("args") or {}
    return str(args.get("CommandLine") or args.get("commandLine") or args.get("command") or "")


def _is_excel_write_command(cmd: str) -> bool:
    if not cmd or GATE_SCRIPT_MARKER.lower() in cmd.lower():
        return False
    for ro in READ_ONLY_PATTERNS:
        if ro.search(cmd):
            return False
    return any(p.search(cmd) for p in EXCEL_WRITE_PATTERNS)


def handle_post_tool_use(payload: dict) -> dict:
    conv_id = str(payload.get("conversationId") or "")
    step_idx = int(payload.get("stepIdx") or 0)
    turn_key = _turn_hash(str(payload.get("lastUserInput") or ""))
    cmd = _extract_command(payload)
    err = str(payload.get("error") or "").strip()

    state_path = _state_file(conv_id)
    state = _load_state(state_path)
    if state.get("turn_key") != turn_key:
        state = {
            "turn_key": turn_key,
            "last_excel_write_step": -1,
            "last_gate_pass_step": -1,
            "last_excel_cmd": "",
        }

    if GATE_SCRIPT_MARKER.lower() in cmd.lower():
        if not err:
            state["last_gate_pass_step"] = step_idx
    elif _is_excel_write_command(cmd) and not err:
        state["last_excel_write_step"] = step_idx
        state["last_excel_cmd"] = cmd[:240]

    _save_state(state_path, state)
    return {}


def handle_stop(payload: dict) -> dict:
    term_reason = str(payload.get("terminationReason") or "")
    continuation_active = bool(payload.get("continuationActive", False))
    if term_reason != "NO_TOOL_CALL" or continuation_active:
        return {"decision": "stop"}

    conv_id = str(payload.get("conversationId") or "")
    turn_key = _turn_hash(str(payload.get("lastUserInput") or ""))
    state = _load_state(_state_file(conv_id))

    if state.get("turn_key") != turn_key:
        return {"decision": "stop"}

    write_step = int(state.get("last_excel_write_step", -1))
    gate_step = int(state.get("last_gate_pass_step", -1))

    if write_step >= 0 and write_step > gate_step:
        return {
            "decision": "continue",
            "reason": (
                "[PHUXUAN QUALITY GATE HOOK] Phát hiện lệnh tạo/chỉnh sửa file Excel (.xlsx/.xlsm) "
                "trong lượt này nhưng chưa chạy script nghiệm thu bằng Excel COM thật sau đó. "
                "Hãy chạy ngay: python \"$env:USERPROFILE\\.gemini\\config\\skills\\kiem-tra-hoan-thien-ket-qua\\scripts\\verify_completion_gate.py\" \"<duong_dan_file.xlsx>\" "
                "và xác nhận đạt [PASS] (0 ô lỗi, chênh lệch = 0) trước khi báo cáo hoàn thành!"
            ),
        }

    return {"decision": "stop"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--event", required=True, choices=["PostToolUse", "Stop"])
    args = parser.parse_args()

    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        payload = {}

    try:
        if args.event == "PostToolUse":
            result = handle_post_tool_use(payload)
        else:
            result = handle_stop(payload)
    except Exception:
        result = {} if args.event == "PostToolUse" else {"decision": "stop"}

    sys.stdout.write(json.dumps(result, ensure_ascii=False))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
