"""Máy chủ web XSMB Analyzer – chạy trên máy tính, mở từ điện thoại cùng mạng Wi-Fi."""
import datetime as dt
import io
import os
import socket
import threading
import time

import numpy as np
import segno
from flask import Flask, Response, jsonify, request, send_from_directory
from flask.json.provider import DefaultJSONProvider

import data
from analysis import STRATEGIES, Engine

BASE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(BASE, "static")
PORT = int(os.environ.get("XSMB_PORT", "8686"))


class NpJSON(DefaultJSONProvider):
    def default(self, o):
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.floating):
            return float(o)
        if isinstance(o, np.bool_):
            return bool(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        return super().default(o)


app = Flask(__name__, static_folder=None)
app.json = NpJSON(app)
app.json.ensure_ascii = False

_engine: Engine | None = None
_elock = threading.Lock()


def engine() -> Engine:
    global _engine
    if _engine is None:
        refresh()
    return _engine


def refresh(force=False):
    global _engine
    try:
        df = data.update(force_github=force)
    except Exception:  # mất mạng -> dùng dữ liệu đã lưu
        df = data.load_local()
        if df is None:
            raise
    with _elock:
        if _engine is None or _engine.version != f"{df['date'].iloc[-1]}:{len(df)}":
            _engine = Engine(df)
    return _engine


def auto_updater():
    """Tự động cập nhật kết quả mới sau giờ quay (18h40) mỗi ngày."""
    while True:
        time.sleep(15 * 60)
        try:
            exp = data.latest_expected_date()
            if _engine is None or dt.date.fromisoformat(_engine.dates[-1]) < exp:
                refresh()
        except Exception:  # noqa: BLE001
            pass


def years_arg():
    y = request.args.get("years", 5, type=float)
    return min(max(y, 1), 10)


def cfg_arg():
    a = request.args
    return {"lo_price": a.get("lo_price", 23000, type=float), "lo_payout": a.get("lo_payout", 80000, type=float),
            "lo_points": a.get("lo_points", 1, type=float), "de_stake": a.get("de_stake", 10000, type=float),
            "de_rate": a.get("de_rate", 80, type=float)}


@app.after_request
def no_cache_api(resp):
    if request.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


@app.route("/")
def index():
    return send_from_directory(STATIC, "index.html")


@app.route("/<path:p>")
def static_files(p):
    return send_from_directory(STATIC, p)


@app.route("/api/status")
def api_status():
    e = engine()
    return jsonify({**data.status, "data_to": e.dates[-1], "total_days": e.D, "first": e.dates[0],
                    "lan": f"http://{lan_ip()}:{PORT}",
                    "strategies": STRATEGIES, "server_time": dt.datetime.now().strftime("%H:%M %d/%m/%Y")})


@app.route("/api/qr.svg")
def api_qr():
    url = f"http://{lan_ip()}:{PORT}"
    buf = io.BytesIO()
    segno.make(url, error="m").save(buf, kind="svg", scale=6, border=2, dark="#0a0f1e", light="#ffffff")
    return Response(buf.getvalue(), mimetype="image/svg+xml")


@app.route("/api/update", methods=["POST"])
def api_update():
    e = refresh(force=request.args.get("force") == "1")
    return jsonify({**data.status, "data_to": e.dates[-1], "total_days": e.D})


@app.route("/api/overview")
def api_overview():
    return jsonify(engine().overview(years_arg()))


@app.route("/api/results")
def api_results():
    date = request.args.get("date")
    e = engine()
    if date:
        r = e.result_by_date(date)
        return jsonify({"items": [r] if r else [], "has_more": False})
    return jsonify(e.results(request.args.get("offset", 0, type=int), min(request.args.get("limit", 10, type=int), 60)))


@app.route("/api/frequency")
def api_frequency():
    p = request.args.get("period", 30, type=int)
    return jsonify(engine().frequency(years_arg(), p or None))


@app.route("/api/gan")
def api_gan():
    return jsonify(engine().gan_table(years_arg()))


@app.route("/api/gaps")
def api_gaps():
    return jsonify(engine().gaps(years_arg()))


@app.route("/api/bacnho")
def api_bacnho():
    return jsonify(engine().bacnho(years_arg()))


def _k(name, default, hi=20):
    return int(min(max(request.args.get(name, default, type=int), 1), hi))


@app.route("/api/backtest")
def api_backtest():
    a = request.args
    market = "de" if a.get("market") == "de" else "lo"
    fixed = [int(x) for x in a.get("fixed", "").replace(" ", ",").split(",") if x.strip().isdigit() and int(x) < 100][:20]
    return jsonify(engine().compare(market, _k("k", 5), _k("N", 30, 365), years_arg(), cfg_arg(), fixed or None))


@app.route("/api/walkforward")
def api_walkforward():
    market = "de" if request.args.get("market") == "de" else "lo"
    return jsonify(engine().walk_forward(market, _k("k", 5), years_arg(), cfg_arg()))


@app.route("/api/today")
def api_today():
    return jsonify(engine().today(years_arg(), _k("k_lo", 5), _k("k_de", 5), _k("N", 30, 365), cfg_arg()))


@app.route("/api/number/<int:n>")
def api_number(n):
    return jsonify(engine().number(n % 100, years_arg()))


@app.route("/api/simulate")
def api_simulate():
    a = request.args
    market = "de" if a.get("market") == "de" else "lo"
    days = int(min(max(a.get("days", 365, type=int), 7), 3650))
    return jsonify(Engine.simulate(market, _k("k", 5, 100), days, cfg_arg(), a.get("bankroll", 0, type=float)))


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


def warmup(e: Engine):
    """Tính trước bộ đệm mặc định (5 năm) để mở tab Gợi ý & Backtest tức thì."""
    cfg = {"lo_price": 23000.0, "lo_payout": 80000.0, "lo_points": 1.0, "de_stake": 10000.0, "de_rate": 80.0}
    try:
        e.today(5, 5, 5, 30, cfg)
    except Exception:  # noqa: BLE001
        pass


if __name__ == "__main__":
    print("Đang tải dữ liệu XSMB ...")
    e = refresh()
    print(f"Dữ liệu: {e.D} kỳ quay, từ {e.dates[0]} đến {e.dates[-1]}")
    threading.Thread(target=warmup, args=(e,), daemon=True).start()
    threading.Thread(target=auto_updater, daemon=True).start()
    ip = lan_ip()
    print("=" * 62)
    print(f"  Mở trên máy tính            : http://localhost:{PORT}")
    print(f"  Mở trên điện thoại (Wi-Fi)  : http://{ip}:{PORT}")
    print("  (Quét mã QR trong mục Cài đặt góc trên bên phải của app)")
    print("=" * 62)
    try:
        from waitress import serve
        serve(app, host="0.0.0.0", port=PORT, threads=8)
    except ImportError:
        app.run(host="0.0.0.0", port=PORT, threaded=True)
