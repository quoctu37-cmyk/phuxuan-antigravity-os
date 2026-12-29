import http.server
import json
import os
import socket
import socketserver
import threading
import time
import urllib.request
import urllib.error
from datetime import datetime, timedelta
from urllib.parse import urlparse

import spiritual_assistant

PORT = int(os.environ.get("PORT", 8088))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")
DB_FILE = os.path.join(DATA_DIR, "database.json")
SENT_LOG_FILE = os.path.join(DATA_DIR, "zalo_sent_log.json")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(BACKUP_DIR, exist_ok=True)
DB_LOCK = threading.Lock()
ZALO_CHAT_HISTORIES = {}


def get_effective_zalo_cfg(db):
    cfg = dict(db.get("zalo") or {})
    if not cfg.get("botToken") and os.environ.get("ZALO_BOT_TOKEN"):
        cfg["botToken"] = os.environ.get("ZALO_BOT_TOKEN").strip()
        cfg["enabled"] = True
    if not cfg.get("chatId") and os.environ.get("ZALO_CHAT_ID"):
        cfg["chatId"] = os.environ.get("ZALO_CHAT_ID").strip()
    if not cfg.get("geminiApiKey") and os.environ.get("GEMINI_API_KEY"):
        cfg["geminiApiKey"] = os.environ.get("GEMINI_API_KEY").strip()
    return cfg


def get_lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def load_db():
    with DB_LOCK:
        if os.path.exists(DB_FILE):
            try:
                with open(DB_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}


def prune_old_backups(max_keep=14):
    try:
        files = [
            os.path.join(BACKUP_DIR, fn)
            for fn in os.listdir(BACKUP_DIR)
            if fn.endswith(".json")
        ]
        files.sort(key=lambda p: os.path.getmtime(p), reverse=True)
        for old_p in files[max_keep:]:
            try:
                os.remove(old_p)
            except Exception:
                pass
    except Exception:
        pass


def create_backup_snapshot(data, prefix="auto"):
    try:
        if prefix == "auto":
            fname = f"auto_{datetime.now().strftime('%Y-%m-%d')}.json"
        else:
            fname = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        target = os.path.join(BACKUP_DIR, fname)
        with open(target, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        prune_old_backups(14)
        return fname
    except Exception:
        return None


def list_backups_meta():
    items = []
    if not os.path.exists(BACKUP_DIR):
        return items
    for fn in os.listdir(BACKUP_DIR):
        if not fn.endswith(".json"):
            continue
        p = os.path.join(BACKUP_DIR, fn)
        try:
            st = os.stat(p)
            items.append({
                "name": fn,
                "modified": datetime.fromtimestamp(st.st_mtime).strftime("%d/%m/%Y %H:%M:%S"),
                "mtime": st.st_mtime,
                "sizeKb": round(st.st_size / 1024, 1)
            })
        except Exception:
            pass
    items.sort(key=lambda x: x["mtime"], reverse=True)
    return items


def save_db(data):
    with DB_LOCK:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        create_backup_snapshot(data, prefix="auto")


def load_sent_log():
    if os.path.exists(SENT_LOG_FILE):
        try:
            with open(SENT_LOG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_sent_log(log_data):
    try:
        with open(SENT_LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(log_data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


# ==================== ZALO BOT API (OFFICIAL: bot-api.zapps.me) ====================
def zalo_api_request(bot_token, method, payload=None, timeout=15):
    token = (bot_token or "").strip()
    if not token:
        return {"ok": False, "error": "Chưa nhập Zalo Bot Token."}

    # Loại bỏ tiền tố 'bot' nếu người dùng lỡ dán kèm
    if token.lower().startswith("bot") and ":" in token:
        token = token[3:]

    url = f"https://bot-api.zapps.me/bot{token}/{method}"
    data_bytes = json.dumps(payload or {}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data_bytes,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "QuocTuSmartAssistant/1.0"
        },
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                return json.loads(raw)
            except Exception:
                return {"ok": True, "raw": raw}
    except urllib.error.HTTPError as e:
        err_body = ""
        try:
            err_body = e.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        return {"ok": False, "status": e.code, "error": f"HTTP {e.code}: {err_body or e.reason}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def send_zalo_message(bot_token, chat_id, text):
    if not bot_token or not chat_id:
        return {"ok": False, "error": "Thiếu Zalo Bot Token hoặc Chat ID."}
    # Zalo Bot API giới hạn 2000 ký tự / tin nhắn
    chunks = []
    remaining = text.strip()
    while len(remaining) > 1900:
        split_at = remaining.rfind("\n", 0, 1900)
        if split_at == -1:
            split_at = 1900
        chunks.append(remaining[:split_at].strip())
        remaining = remaining[split_at:].strip()
    if remaining:
        chunks.append(remaining)

    last_res = {"ok": False, "error": "Nội dung trống."}
    for chunk in chunks:
        last_res = zalo_api_request(bot_token, "sendMessage", {
            "chat_id": str(chat_id).strip(),
            "text": chunk
        })
        if not last_res.get("ok"):
            return last_res
        if len(chunks) > 1:
            time.sleep(0.4)
    return last_res


def detect_zalo_chat_id(bot_token):
    res = zalo_api_request(bot_token, "getUpdates", {"timeout": 5})
    if not res.get("ok"):
        if res.get("error_code") == 408 or "timeout" in str(res.get("description", "")).lower():
            return {
                "ok": False,
                "error": "Chưa thấy tin nhắn nào gửi tới Bot Troly-tu. Anh hãy mở Zalo, nhắn 1 chữ 'Xin chào' vào khung chat Bot Troly-tu rồi thử lại nhé!"
            }
        return res

    updates = res.get("result")
    if isinstance(updates, dict):
        updates = [updates]
    if not isinstance(updates, list) or len(updates) == 0:
        return {
            "ok": False,
            "error": "Chưa thấy tin nhắn nào gửi tới Bot. Anh hãy mở Zalo, tìm đúng con Bot vừa tạo và nhắn 1 chữ (VD: 'Xin chào') rồi bấm nút Lấy Chat ID lại nhé!"
        }

    # Tìm chat_id mới nhất từ cuối danh sách
    for upd in reversed(updates):
        msg = upd.get("message") or upd.get("edited_message") or upd
        chat = msg.get("chat") or {}
        sender = msg.get("from") or msg.get("sender") or {}
        chat_id = chat.get("id") or msg.get("chat_id") or sender.get("id")
        display_name = (
            sender.get("display_name")
            or sender.get("first_name")
            or sender.get("name")
            or chat.get("title")
            or "Tài khoản Zalo của anh"
        )
        if chat_id:
            return {
                "ok": True,
                "chat_id": str(chat_id),
                "display_name": display_name,
                "sample_text": msg.get("text", "")
            }

    return {"ok": False, "error": "Đã nhận phản hồi từ Zalo nhưng chưa đọc được chat_id. Anh hãy nhắn thêm 1 tin nhắn văn bản tới Bot rồi thử lại."}


def extract_message_fields(upd):
    if not isinstance(upd, dict):
        return None
    msg = upd.get("message") or upd.get("edited_message") or upd
    if not isinstance(msg, dict):
        return None
    chat = msg.get("chat") or {}
    sender = msg.get("from") or msg.get("sender") or {}
    chat_id = chat.get("id") or msg.get("chat_id") or sender.get("id")
    text = (msg.get("text") or "").strip()
    display_name = (
        sender.get("display_name")
        or sender.get("first_name")
        or sender.get("name")
        or chat.get("title")
        or "Anh Quốc Tú"
    )
    msg_id = str(msg.get("message_id") or upd.get("update_id") or "")
    if not chat_id:
        return None
    return {
        "chat_id": str(chat_id),
        "text": text,
        "display_name": display_name,
        "msg_id": msg_id
    }


def zalo_bot_listener_loop():
    """Tự động lắng nghe tin nhắn gửi tới Bot Troly-tu: tự ghép nối Chat ID & trò chuyện tự nhiên như trợ lý thật."""
    processed_msg_ids = set()
    while True:
        try:
            db = load_db()
            zalo_cfg = get_effective_zalo_cfg(db)
            bot_token = (zalo_cfg.get("botToken") or "").strip()
            if not bot_token:
                time.sleep(5)
                continue

            res = zalo_api_request(bot_token, "getUpdates", {"timeout": 15}, timeout=22)
            if not res.get("ok"):
                # 408 Request timeout là trạng thái bình thường khi chưa có tin nhắn mới
                time.sleep(2)
                continue

            updates = res.get("result")
            if isinstance(updates, dict):
                updates = [updates]
            if not isinstance(updates, list):
                time.sleep(2)
                continue

            for upd in updates:
                info = extract_message_fields(upd)
                if not info:
                    continue
                if info["msg_id"] and info["msg_id"] in processed_msg_ids:
                    continue
                if info["msg_id"]:
                    processed_msg_ids.add(info["msg_id"])
                    if len(processed_msg_ids) > 500:
                        processed_msg_ids.clear()

                chat_id = info["chat_id"]
                text = info["text"]

                db = load_db()
                zalo_cfg = get_effective_zalo_cfg(db)
                first_time_linked = False
                if not zalo_cfg.get("chatId"):
                    zalo_cfg["chatId"] = chat_id
                    zalo_cfg["enabled"] = True
                    zalo_cfg.setdefault("dailyBriefEnabled", True)
                    zalo_cfg.setdefault("dailyBriefTime", "07:00")
                    zalo_cfg.setdefault("taskAlertEnabled", True)
                    db["zalo"] = zalo_cfg
                    save_db(db)
                    first_time_linked = True
                    print(f"[ZALO] Da tu dong ghep noi thanh cong Chat ID: {chat_id} ({info['display_name']})", flush=True)

                if first_time_linked:
                    brief = build_daily_briefing_text(db, db.get("dailySpiritualSummary"))
                    welcome = (
                        f"🎉 KẾT NỐI ZALO THÀNH CÔNG!\n"
                        f"Dạ em chào {info['display_name']}! Em là Trợ lý riêng đã kết nối xong với phần mềm Quản lý Công việc & Tử Vi – Tâm Linh của anh.\n\n"
                        f"Anh có thể trò chuyện tự nhiên với em bất cứ lúc nào (về Tử vi trọn đời, Sao hạn, Ngày tốt xấu, Văn khấn, Lịch làm việc, hoặc nhắn 'Nhắc anh 15h ngày mai...' để em tự ghi lịch)!\n"
                        f"━━━━━━━━━━━━━━━━━━━━\n"
                        f"{brief}"
                    )
                    send_zalo_message(bot_token, chat_id, welcome)
                else:
                    hist = ZALO_CHAT_HISTORIES.setdefault(chat_id, [])
                    db["zalo"] = zalo_cfg
                    result = spiritual_assistant.generate_assistant_reply(
                        text, db, save_db, history=hist, source="zalo"
                    )
                    reply_text = result.get("reply") or "Dạ em đã nhận được tin nhắn của anh ạ!"
                    hist.append({"role": "user", "text": text})
                    hist.append({"role": "bot", "text": reply_text})
                    if len(hist) > 12:
                        ZALO_CHAT_HISTORIES[chat_id] = hist[-12:]
                    send_zalo_message(bot_token, chat_id, reply_text)
        except Exception as e:
            print(f"[ZALO LISTENER ERROR] {e}", flush=True)
            time.sleep(5)


def build_daily_briefing_text(db, custom_spiritual_summary=None):
    now = datetime.now()
    today_iso = now.strftime("%Y-%m-%d")
    today_disp = now.strftime("%d/%m/%Y")
    weekdays = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
    w_name = weekdays[now.weekday()]

    profile = db.get("profile") or {}
    owner_name = profile.get("name") or "Anh Quốc Tú"
    tasks = db.get("tasks") or []
    events = db.get("events") or []

    pending = [t for t in tasks if not t.get("completed")]
    overdue = [t for t in pending if (t.get("dueDate") or "") < today_iso]
    due_today = [t for t in pending if (t.get("dueDate") or "") == today_iso]

    prio_icon = {"urgent": "🔥", "high": "⚡", "normal": "📌", "low": "🌱"}

    lines = [
        f"☀️ BẢN TIN CÔNG VIỆC & KẾ HOẠCH HẰNG NGÀY",
        f"👤 Kính chào {owner_name}",
        f"📅 {w_name}, ngày {today_disp}",
        "━━━━━━━━━━━━━━━━━━━━"
    ]

    if custom_spiritual_summary:
        lines.append(custom_spiritual_summary.strip())
        lines.append("━━━━━━━━━━━━━━━━━━━━")

    if overdue:
        lines.append(f"🚨 VIỆC QUÁ HẠN CẦN XỬ LÝ NGAY ({len(overdue)}):")
        for idx, t in enumerate(overdue, 1):
            icon = prio_icon.get(t.get("priority"), "📌")
            lines.append(f"  {idx}. {icon} {t.get('title')} (Hạn: {t.get('dueDate')} {t.get('dueTime', '')})")
        lines.append("")

    if due_today:
        lines.append(f"📋 CÔNG VIỆC TRONG HÔM NAY ({len(due_today)}):")
        for idx, t in enumerate(sorted(due_today, key=lambda x: x.get("dueTime", "08:00")), 1):
            icon = prio_icon.get(t.get("priority"), "📌")
            lines.append(f"  {idx}. {icon} [{t.get('dueTime', '08:00')}] {t.get('title')}")
            if t.get("category"):
                lines.append(f"      📁 {t.get('category')}")
        lines.append("")
    elif not overdue:
        lines.append("✅ Hôm nay hiện chưa có đầu việc quá hạn hoặc đến hạn gấp.")
        lines.append("")

    # Kiểm tra các việc sắp tới trong 3 ngày tiếp theo
    next_3_days = (now + timedelta(days=3)).strftime("%Y-%m-%d")
    upcoming_tasks = [
        t for t in pending
        if today_iso < (t.get("dueDate") or "") <= next_3_days
    ]
    if upcoming_tasks:
        lines.append(f"📆 SẮP TỚI HẠN TRONG 3 NGÀY TỚI ({len(upcoming_tasks)}):")
        for t in sorted(upcoming_tasks, key=lambda x: x.get("dueDate", ""))[:5]:
            lines.append(f"  • {t.get('dueDate')} ({t.get('dueTime', '08:00')}): {t.get('title')}")
        lines.append("")

    # Kiểm tra sự kiện Dương lịch trong 7 ngày tới
    upcoming_solar_events = []
    for ev in events:
        if ev.get("calendarType") == "solar":
            try:
                ev_date = datetime(now.year, int(ev.get("month")), int(ev.get("day")))
                if ev_date.date() < now.date():
                    ev_date = datetime(now.year + 1, int(ev.get("month")), int(ev.get("day")))
                days_left = (ev_date.date() - now.date()).days
                if 0 <= days_left <= int(ev.get("remindDays") or 7):
                    upcoming_solar_events.append((days_left, ev))
            except Exception:
                pass
    if upcoming_solar_events:
        lines.append("🎂 NGÀY QUAN TRỌNG / SINH NHẬT SẮP TỚI:")
        for days_left, ev in sorted(upcoming_solar_events, key=lambda x: x[0]):
            d_label = "HÔM NAY!" if days_left == 0 else ("NGÀY MAI!" if days_left == 1 else f"Còn {days_left} ngày")
            lines.append(f"  • {ev.get('title')} ({ev.get('day')}/{ev.get('month')} DL) — {d_label}")
        lines.append("")

    lines.append("💡 Mở ứng dụng để xem chi tiết Lịch Âm-Dương & Giờ Hoàng Đạo hợp tuổi của anh!")
    return "\n".join(lines)


# ==================== LUỒNG CHẠY NGẦM TỰ ĐỘNG NHẮC VIỆC QUA ZALO ====================
def zalo_scheduler_loop():
    while True:
        try:
            db = load_db()
            zalo_cfg = get_effective_zalo_cfg(db)
            enabled = bool(zalo_cfg.get("enabled"))
            bot_token = (zalo_cfg.get("botToken") or "").strip()
            chat_id = (zalo_cfg.get("chatId") or "").strip()

            if enabled and bot_token and chat_id:
                now = spiritual_assistant.vn_now().replace(tzinfo=None)
                today_iso = now.strftime("%Y-%m-%d")
                now_hhmm = now.strftime("%H:%M")
                sent_log = load_sent_log()
                changed_log = False

                # 1. Gửi Báo cáo công việc hằng ngày đúng giờ cài đặt (VD: 07:00)
                if zalo_cfg.get("dailyBriefEnabled", True):
                    brief_time = zalo_cfg.get("dailyBriefTime") or "07:00"
                    daily_key = f"daily_brief_{today_iso}"
                    if now_hhmm >= brief_time and not sent_log.get(daily_key):
                        # Chỉ gửi nếu trong vòng 2 giờ kể từ giờ cài đặt để tránh gửi bù buổi tối
                        try:
                            bh, bm = map(int, brief_time.split(":"))
                            brief_dt = now.replace(hour=bh, minute=bm, second=0, microsecond=0)
                            diff_min = (now - brief_dt).total_seconds() / 60.0
                            if 0 <= diff_min <= 120:
                                cached_spiritual = db.get("dailySpiritualSummary")
                                msg_text = build_daily_briefing_text(db, cached_spiritual)
                                res = send_zalo_message(bot_token, chat_id, msg_text)
                                if res.get("ok"):
                                    sent_log[daily_key] = now.isoformat()
                                    changed_log = True
                                    print(f"[ZALO] Da gui Ban tin hang ngay luc {now_hhmm}", flush=True)
                        except Exception as e:
                            print(f"[ZALO] Loi gui ban tin hang ngay: {e}", flush=True)

                # 2. Nhắc từng công việc khi đến giờ hẹn (tính cả thời gian nhắc trước remindBefore)
                if zalo_cfg.get("taskAlertEnabled", True):
                    tasks = db.get("tasks") or []
                    for t in tasks:
                        if t.get("completed"):
                            continue
                        due_date = t.get("dueDate")
                        due_time = t.get("dueTime") or "08:00"
                        remind_before = int(t.get("remindBefore") or 0)
                        if not due_date:
                            continue
                        try:
                            due_dt = datetime.strptime(f"{due_date} {due_time}", "%Y-%m-%d %H:%M")
                            trigger_dt = due_dt - timedelta(minutes=remind_before)
                            diff_sec = (now - trigger_dt).total_seconds()
                            task_key = f"task_{t.get('id')}_{due_date}_{due_time}_{remind_before}"
                            if 0 <= diff_sec <= 180 and not sent_log.get(task_key):
                                prio_map = {
                                    "urgent": "🔥 KHẨN CẤP",
                                    "high": "⚡ QUAN TRỌNG",
                                    "normal": "📌 BÌNH THƯỜNG",
                                    "low": "🌱 GHI NHỚ"
                                }
                                p_str = prio_map.get(t.get("priority"), "📌")
                                before_note = f"(Nhắc trước {remind_before} phút)" if remind_before > 0 else "(Đúng giờ hẹn)"
                                alert_msg = (
                                    f"🔔 NHẮC LỊCH HẸN CÔNG VIỆC {before_note}\n"
                                    f"━━━━━━━━━━━━━━━━━━━━\n"
                                    f"📌 {t.get('title')}\n"
                                    f"⏰ Hạn thực hiện: {due_time} ngày {due_dt.strftime('%d/%m/%Y')}\n"
                                    f"🏷️ Mức độ: {p_str} | 📁 {t.get('category', 'Công việc')}\n"
                                )
                                if t.get("desc"):
                                    alert_msg += f"📝 Ghi chú: {t.get('desc')}\n"
                                res = send_zalo_message(bot_token, chat_id, alert_msg)
                                if res.get("ok"):
                                    sent_log[task_key] = now.isoformat()
                                    changed_log = True
                                    print(f"[ZALO] Da gui nhac viec: {t.get('title')}", flush=True)
                        except Exception:
                            pass

                if changed_log:
                    save_sent_log(sent_log)
        except Exception as e:
            print(f"[ZALO SCHEDULER ERROR] {e}", flush=True)

        time.sleep(25)


class SmartAssistantHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def _send_json(self, obj, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/info":
            lan_ip = get_lan_ip()
            self._send_json({
                "lanIp": lan_ip,
                "port": PORT,
                "lanUrl": f"http://{lan_ip}:{PORT}"
            })
            return

        if parsed.path == "/api/data":
            self._send_json(load_db())
            return

        if parsed.path == "/api/backups":
            self._send_json({"ok": True, "backups": list_backups_meta()})
            return

        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/data":
            try:
                parsed_json = self._read_json_body()
                existing_db = load_db()
                existing_zalo = existing_db.get("zalo") or {}
                incoming_zalo = parsed_json.get("zalo")
                if not incoming_zalo:
                    if existing_zalo:
                        parsed_json["zalo"] = existing_zalo
                else:
                    # Giữ lại botToken/chatId/geminiApiKey đang có nếu trình duyệt cũ gửi bản rỗng
                    if not incoming_zalo.get("botToken") and existing_zalo.get("botToken"):
                        incoming_zalo["botToken"] = existing_zalo["botToken"]
                    if not incoming_zalo.get("chatId") and existing_zalo.get("chatId"):
                        incoming_zalo["chatId"] = existing_zalo["chatId"]
                    if not incoming_zalo.get("geminiApiKey") and existing_zalo.get("geminiApiKey"):
                        incoming_zalo["geminiApiKey"] = existing_zalo["geminiApiKey"]
                    parsed_json["zalo"] = incoming_zalo
                save_db(parsed_json)
                self._send_json({"status": "ok"})
            except Exception as e:
                self._send_json({"error": str(e)}, status=400)
            return

        # Trò chuyện trực tiếp với Trợ lý Tâm linh & Lịch làm việc trên Web/Điện thoại
        if parsed.path == "/api/chat":
            try:
                body = self._read_json_body()
                msg = (body.get("message") or "").strip()
                history = body.get("history") or []
                if not msg:
                    self._send_json({"ok": False, "error": "Nội dung trống."}, status=400)
                    return
                db = load_db()
                db["zalo"] = get_effective_zalo_cfg(db)
                result = spiritual_assistant.generate_assistant_reply(
                    msg, db, save_db, history=history, source="web"
                )
                self._send_json({"ok": True, **result})
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, status=400)
            return

        # Kiểm tra Bot Token & Tự động dò Chat ID Zalo
        if parsed.path == "/api/zalo/detect-chat":
            try:
                body = self._read_json_body()
                token = body.get("botToken", "")
                res = detect_zalo_chat_id(token)
                self._send_json(res, status=200 if res.get("ok") else 400)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, status=400)
            return

        # Kiểm tra thông tin Bot (getMe)
        if parsed.path == "/api/zalo/test-token":
            try:
                body = self._read_json_body()
                token = body.get("botToken", "")
                res = zalo_api_request(token, "getMe", {})
                self._send_json(res, status=200 if res.get("ok") else 400)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, status=400)
            return

        # Gửi tin nhắn Zalo ngay lập tức (Tin thử nghiệm hoặc Bản tin hằng ngày)
        if parsed.path == "/api/zalo/send":
            try:
                body = self._read_json_body()
                db = load_db()
                zalo_cfg = db.get("zalo") or {}
                token = body.get("botToken") or zalo_cfg.get("botToken") or ""
                chat_id = body.get("chatId") or zalo_cfg.get("chatId") or ""
                text = body.get("text")
                if not text:
                    text = build_daily_briefing_text(db, body.get("spiritualSummary") or db.get("dailySpiritualSummary"))
                res = send_zalo_message(token, chat_id, text)
                self._send_json(res, status=200 if res.get("ok") else 400)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, status=400)
            return

        # Tạo bản sao lưu thủ công ngay lập tức
        if parsed.path == "/api/backups/create":
            try:
                db = load_db()
                fname = create_backup_snapshot(db, prefix="manual")
                self._send_json({"ok": True, "filename": fname})
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, status=400)
            return

        # Khôi phục từ 1 bản sao lưu đã chọn
        if parsed.path == "/api/backups/restore":
            try:
                body = self._read_json_body()
                safe_name = os.path.basename(body.get("filename") or "")
                target = os.path.join(BACKUP_DIR, safe_name)
                if not safe_name.endswith(".json") or not os.path.exists(target):
                    self._send_json({"ok": False, "error": "Không tìm thấy file sao lưu hợp lệ."}, status=404)
                    return
                with open(target, "r", encoding="utf-8") as f:
                    restored = json.load(f)
                current = load_db()
                create_backup_snapshot(current, prefix="pre_restore")
                if not restored.get("zalo") and current.get("zalo"):
                    restored["zalo"] = current["zalo"]
                save_db(restored)
                self._send_json({"ok": True, "filename": safe_name})
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, status=400)
            return

        self.send_response(404)
        self.end_headers()


class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


if __name__ == "__main__":
    lan_ip = get_lan_ip()
    scheduler_thread = threading.Thread(target=zalo_scheduler_loop, daemon=True)
    scheduler_thread.start()
    listener_thread = threading.Thread(target=zalo_bot_listener_loop, daemon=True)
    listener_thread.start()

    print("=" * 68, flush=True)
    print("  TRO LY CONG VIEC, LICH KE HOACH, TAM LINH & ZALO BOT NHAC VIEC", flush=True)
    print("=" * 68, flush=True)
    print(f"  -> Tren May tinh:   http://localhost:{PORT}", flush=True)
    print(f"  -> Tren Dien thoai: http://{lan_ip}:{PORT} (cung mang WiFi)", flush=True)
    print("  -> Zalo Scheduler:  DANG CHAY NGAM (Tu dong bao sang & nhac gio hen)", flush=True)
    print("  -> Zalo Bot Listen: DANG LANG NGHE BOT TROLY-TU (Tu ghep noi & lenh nhanh)", flush=True)
    print("=" * 68, flush=True)
    server = ThreadedHTTPServer(("0.0.0.0", PORT), SmartAssistantHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDa dung may chu.", flush=True)
