"""Tải & cập nhật dữ liệu kết quả XSMB.

Nguồn chính : bộ dữ liệu mở khiemdoan/vietnam-lottery-xsmb-analysis (GitHub, cập nhật hằng ngày, từ 2005).
Nguồn dự phòng: xskt.com.vn (bổ sung các ngày còn thiếu gần nhất).
"""
import datetime as dt
import io
import os
import re
import threading

import pandas as pd
import requests

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data")
CSV_PATH = os.path.join(DATA_DIR, "xsmb.csv")
SRC_URL = "https://raw.githubusercontent.com/khiemdoan/vietnam-lottery-xsmb-analysis/main/data/xsmb.csv"
XSKT_URL = "https://xskt.com.vn/xsmb/ngay-{d}-{m}-{y}"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) XSMB-Analyzer/1.0"}

# (tên cột, số chữ số) theo đúng thứ tự giải: ĐB, G1, G2x2, G3x6, G4x4, G5x6, G6x3, G7x4 = 27 giải
PRIZES = (
    [("special", 5), ("prize1", 5), ("prize2_1", 5), ("prize2_2", 5)]
    + [(f"prize3_{i}", 5) for i in range(1, 7)]
    + [(f"prize4_{i}", 4) for i in range(1, 5)]
    + [(f"prize5_{i}", 4) for i in range(1, 7)]
    + [(f"prize6_{i}", 3) for i in range(1, 4)]
    + [(f"prize7_{i}", 2) for i in range(1, 5)]
)
COLS = [c for c, _ in PRIZES]
DIGITS = [n for _, n in PRIZES]
DRAW_HOUR, DRAW_MIN = 18, 40  # sau 18h40 coi như đã có kết quả ngày hôm nay

_lock = threading.Lock()
status = {"last_update": None, "message": "Chưa cập nhật", "source": "", "ok": False}


def _normalize(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    for col, n in PRIZES:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=COLS)
    for col, n in PRIZES:
        df[col] = df[col].astype(int).astype(str).str.zfill(n)
    df = df.drop_duplicates("date", keep="last").sort_values("date").reset_index(drop=True)
    return df[["date"] + COLS]


def load_local() -> pd.DataFrame | None:
    if not os.path.exists(CSV_PATH):
        return None
    df = pd.read_csv(CSV_PATH, dtype=str)
    return _normalize(df)


def _download_github() -> pd.DataFrame:
    r = requests.get(SRC_URL, timeout=60, headers=UA)
    r.raise_for_status()
    return _normalize(pd.read_csv(io.StringIO(r.text)))


def parse_xskt(html: str, date: dt.date) -> dict | None:
    key = f"XSMB ngày {date.day}-{date.month}-{date.year}"
    if key not in html:
        return None
    m = re.search(r'<table class="result" id="MB0">(.*?)</table>', html, re.S)
    if not m:
        return None
    cells = re.findall(r"<(em|p)>(.*?)</\1>", m.group(1), re.S)
    nums = re.findall(r"\d+", " ".join(re.sub(r"<[^>]+>", " ", c[1]) for c in cells))
    if len(nums) != 27 or [len(x) for x in nums] != DIGITS:
        return None
    row = {"date": date.strftime("%Y-%m-%d")}
    row.update(dict(zip(COLS, nums)))
    return row


def _fetch_xskt(date: dt.date) -> dict | None:
    url = XSKT_URL.format(d=date.day, m=date.month, y=date.year)
    try:
        r = requests.get(url, timeout=20, headers=UA)
        if r.status_code != 200:
            return None
        return parse_xskt(r.text, date)
    except requests.RequestException:
        return None


def latest_expected_date(now: dt.datetime | None = None) -> dt.date:
    now = now or dt.datetime.now()
    if (now.hour, now.minute) >= (DRAW_HOUR, DRAW_MIN):
        return now.date()
    return now.date() - dt.timedelta(days=1)


def update(force_github: bool = False) -> pd.DataFrame:
    """Cập nhật dữ liệu: GitHub (toàn bộ) + xskt (bù ngày thiếu). Trả về DataFrame đầy đủ."""
    with _lock:
        os.makedirs(DATA_DIR, exist_ok=True)
        local = load_local()
        target = latest_expected_date()
        msgs, sources = [], []
        df = local
        need = df is None or force_github or dt.date.fromisoformat(df["date"].iloc[-1]) < target
        if need:
            try:
                gh = _download_github()
                df = gh if df is None else _normalize(pd.concat([df, gh]))
                sources.append("GitHub khiemdoan/xsmb")
            except Exception as e:  # noqa: BLE001
                msgs.append(f"Lỗi tải GitHub: {e}")
        if df is not None:
            last = dt.date.fromisoformat(df["date"].iloc[-1])
            missing = []
            d = last + dt.timedelta(days=1)
            while d <= target and len(missing) < 40:
                missing.append(d)
                d += dt.timedelta(days=1)
            rows = [r for r in (_fetch_xskt(x) for x in missing) if r]
            if rows:
                df = _normalize(pd.concat([df, pd.DataFrame(rows)]))
                sources.append(f"xskt.com.vn (+{len(rows)} ngày)")
            df.to_csv(CSV_PATH, index=False)
            status.update(
                ok=True,
                last_update=dt.datetime.now().strftime("%H:%M %d/%m/%Y"),
                source=", ".join(sources) or "Dữ liệu lưu trên máy",
                message="; ".join(msgs) or f"Đã có dữ liệu đến ngày {df['date'].iloc[-1]}",
            )
            return df
        status.update(ok=False, message="; ".join(msgs) or "Không có dữ liệu")
        raise RuntimeError(status["message"])


if __name__ == "__main__":
    d = update()
    print(status)
    print(d.tail(3).T)
