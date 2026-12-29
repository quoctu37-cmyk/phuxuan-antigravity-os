#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
stock_screener_advisor.py
-------------------------
Tool Python Lọc Cổ phiếu & Tư vấn Giao dịch Tự động (Cơ sở & Phái sinh VN30F1M).
Đọc dữ liệu đã tính toán từ Master File Excel, xếp hạng cổ phiếu từ cao xuống thấp,
xuất Bảng lọc Top Cổ phiếu Hạng S/A, Kế hoạch Đi vốn T+2.5 (30%-50%-20%) và Chiến thuật VN30F1M.

Lưu ý: Chạy sau khi file Excel đã được tính toán bằng Excel COM (`verify_completion_gate.py --save-recalc`).
"""
import argparse
import datetime
import os
import sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")


def safe_float(val, default=0.0):
    if isinstance(val, (int, float)):
        return float(val)
    return default


def safe_str(val, default=""):
    if val is None:
        return default
    return str(val).strip()


def analyze_workbook(xlsx_path, out_report_path=None):
    abs_path = os.path.abspath(xlsx_path)
    if not os.path.exists(abs_path):
        print(f"[LỖI] Không tìm thấy file Excel: {abs_path}")
        sys.exit(2)

    wb = openpyxl.load_workbook(abs_path, data_only=True)

    # 1. Đọc Tham số & Market Regime
    ws0 = wb["00_THAM_SO_QUAN_TRI"]
    nav = safe_float(ws0["C6"].value)
    risk_pct = safe_float(ws0["C7"].value)
    risk_vnd = safe_float(ws0["C8"].value)
    vni = safe_float(ws0["C21"].value)
    vni_ma20 = safe_float(ws0["C22"].value)
    vni_ma50 = safe_float(ws0["C23"].value)
    dist_days = int(safe_float(ws0["C24"].value))
    max_alloc_mkt = safe_float(ws0["C25"].value)
    mkt_status = safe_str(ws0["F25"].value)

    # 2. Đọc dữ liệu Lọc cổ phiếu từ Sheet 03 + Pattern từ Sheet 02 + ROE/PE/PB từ Sheet 01
    ws1 = wb["01_DU_LIEU_FA_DINH_GIA"]
    ws2 = wb["02_DU_LIEU_TA_DONG_TIEN"]
    ws3 = wb["03_LOC_CO_PHIEU_MUA_BAN"]

    stocks = []
    for r in range(5, ws3.max_row + 1):
        sym = safe_str(ws3.cell(r, 1).value)
        if not sym or sym.startswith("TỔNG"):
            continue
        stocks.append({
            "sym": sym,
            "name": safe_str(ws1.cell(r, 2).value),
            "sector": safe_str(ws3.cell(r, 2).value),
            "price": safe_float(ws3.cell(r, 3).value),
            "fair_val": safe_float(ws3.cell(r, 4).value),
            "upside": safe_float(ws3.cell(r, 5).value),
            "pe": safe_float(ws1.cell(r, 16).value),
            "pb": safe_float(ws1.cell(r, 17).value),
            "roe": safe_float(ws1.cell(r, 10).value),
            "eps_yoy": safe_float(ws1.cell(r, 7).value),
            "rsi": safe_float(ws2.cell(r, 8).value),
            "adx": safe_float(ws2.cell(r, 11).value),
            "vol_ratio": safe_float(ws2.cell(r, 19).value),
            "rs_rating": safe_float(ws2.cell(r, 17).value),
            "pattern": safe_str(ws2.cell(r, 18).value),
            "trend": safe_str(ws2.cell(r, 21).value),
            "fa_score": safe_float(ws3.cell(r, 6).value),
            "ta_score": safe_float(ws3.cell(r, 7).value),
            "rs_score": safe_float(ws3.cell(r, 8).value),
            "total_score": safe_float(ws3.cell(r, 9).value),
            "rank": safe_str(ws3.cell(r, 10).value),
            "buy1": safe_float(ws3.cell(r, 11).value),
            "buy2": safe_float(ws3.cell(r, 12).value),
            "buy3": safe_float(ws3.cell(r, 13).value),
            "sl": safe_float(ws3.cell(r, 14).value),
            "sl_pct": safe_float(ws3.cell(r, 15).value),
            "tp1": safe_float(ws3.cell(r, 16).value),
            "tp2": safe_float(ws3.cell(r, 17).value),
            "rr": safe_float(ws3.cell(r, 18).value),
            "action": safe_str(ws3.cell(r, 19).value),
            "qty": int(safe_float(ws3.cell(r, 20).value)),
            "capital": safe_float(ws3.cell(r, 21).value),
            "weight": safe_float(ws3.cell(r, 22).value),
        })

    # Sắp xếp từ cao xuống thấp theo Tổng điểm, ưu tiên R:R
    stocks.sort(key=lambda x: (x["total_score"], x["rr"], x["upside"]), reverse=True)

    # 3. Đọc Phái sinh VN30F1M từ Sheet 05
    ws5 = wb["05_PHAI_SINH_VN30F1M"]
    ps_nav = safe_float(ws5["C6"].value)
    ps_max_contracts = int(safe_float(ws5["C8"].value))
    vn30_spot = safe_float(ws5["C9"].value)
    vn30f1m = safe_float(ws5["C10"].value)
    ps_fair = safe_float(ws5["C13"].value)
    ps_basis = safe_float(ws5["C14"].value)
    ps_basis_eval = safe_str(ws5["F14"].value)
    ps_rec_contracts = int(safe_float(ws5["C15"].value))

    pivots = {
        "R3": safe_float(ws5["C23"].value),
        "R2": safe_float(ws5["C24"].value),
        "R1": safe_float(ws5["C25"].value),
        "P": safe_float(ws5["C26"].value),
        "S1": safe_float(ws5["C27"].value),
        "S2": safe_float(ws5["C28"].value),
        "S3": safe_float(ws5["C29"].value),
    }
    hdg_port_val = safe_float(ws5["C33"].value)
    hdg_beta = safe_float(ws5["C34"].value)
    hdg_contracts = int(safe_float(ws5["C37"].value))

    wb.close()

    # In tóm tắt ra Console
    print("=" * 92)
    print(f"BÁO CÁO LỌC CỔ PHIẾU & TƯ VẤN GIAO DỊCH TỰ ĐỘNG ({datetime.date.today().strftime('%d/%m/%Y')})")
    print("=" * 92)
    print(f"• Trạng thái VN-Index: {vni:,.1f} (MA20={vni_ma20:,.1f} | MA50={vni_ma50:,.1f} | Phân phối={dist_days} phiên)")
    print(f"  => {mkt_status} | Trần tỷ trọng CP tối đa: {max_alloc_mkt*100:.0f}% NAV ({nav*max_alloc_mkt:,.0f} VNĐ)")
    print(f"• Quản trị rủi ro: NAV = {nav:,.0f} VNĐ | Max Risk/Lệnh = {risk_pct*100:.2f}% ({risk_vnd:,.0f} VNĐ)")
    print("-" * 92)
    print(f"{'Mã':<6} {'Ngành':<22} {'Giá TT':>9} {'Đ.FA':>5} {'Đ.TA':>5} {'Đ.RS':>5} {'TỔNG':>5} {'Hạng':<7} {'SL':>8} {'TP2':>9} {'R:R':>5} {'KL Mua':>8}")
    print("-" * 92)
    for s in stocks:
        print(
            f"{s['sym']:<6} {s['sector'][:21]:<22} {s['price']:>9,.0f} "
            f"{s['fa_score']:>5.0f} {s['ta_score']:>5.0f} {s['rs_score']:>5.0f} "
            f"{s['total_score']:>5.0f} {s['rank']:<7} {s['sl']:>8,.0f} {s['tp2']:>9,.0f} {s['rr']:>5.2f} {s['qty']:>8,d}"
        )
    print("-" * 92)
    print(f"• Phái sinh VN30F1M: {vn30f1m:,.1f} | VN30: {vn30_spot:,.1f} | Basis: {ps_basis:+.1f} | Fair: {ps_fair:,.1f} => {ps_basis_eval}")
    print(f"• Pivot Intraday: S2={pivots['S2']:,.1f} | S1={pivots['S1']:,.1f} | [P={pivots['P']:,.1f}] | R1={pivots['R1']:,.1f} | R2={pivots['R2']:,.1f}")
    print(f"• Hedging danh mục {hdg_port_val:,.0f}đ (Beta={hdg_beta:.2f}) => Cần mở {hdg_contracts} HĐ Short VN30F1M")
    print("=" * 92)

    # Tạo nội dung Báo cáo Markdown chi tiết
    rank_s = [s for s in stocks if "S" in s["rank"]]
    rank_a = [s for s in stocks if "A" in s["rank"]]
    rank_b = [s for s in stocks if "B" in s["rank"]]
    rank_c = [s for s in stocks if "C" in s["rank"]]

    lines = [
        f"# BÁO CÁO PHÂN TÍCH LỌC CỔ PHIẾU & HƯỚNG DẪN GIAO DỊCH CƠ SỞ – PHÁI SINH",
        f"",
        f"* **Ngày lập báo cáo:** {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}",
        f"* **Nguồn dữ liệu:** `{os.path.basename(abs_path)}`",
        f"* **Quy mô Vốn Cơ sở (NAV):** `{nav:,.0f} VNĐ` | **Rủi ro tối đa/lệnh (1R):** `{risk_vnd:,.0f} VNĐ` (`{risk_pct*100:.2f}% NAV`)",
        f"",
        f"---",
        f"",
        f"## I. BỘ LỌC THỊ TRƯỜNG CHUNG (`MARKET REGIME FILTER`)",
        f"",
        f"| Chỉ tiêu | Giá trị Hiện tại | Ngưỡng Tham chiếu | Đánh giá Chuyên gia |",
        f"|---|---:|---|---|",
        f"| **VN-Index** | **`{vni:,.1f}`** | `MA20 = {vni_ma20:,.1f}` / `MA50 = {vni_ma50:,.1f}` | {'Nằm trên cả MA20 & MA50 (Tích cực)' if vni > vni_ma20 and vni > vni_ma50 else 'Cần thận trọng quan sát MA20/MA50'} |",
        f"| **Số phiên phân phối (15 phiên)** | `{dist_days}` phiên | Cảnh báo khi `≥ 5` phiên | {'An toàn' if dist_days < 3 else 'Lưu ý áp lực cung'} |",
        f"| **Trạng thái Thị trường** | **{mkt_status}** | Trần cổ phiếu tối đa: **`{max_alloc_mkt*100:.0f}% NAV`** | Hạn mức vốn CP tối đa: **`{nav*max_alloc_mkt:,.0f} VNĐ`** |",
        f"",
        f"---",
        f"",
        f"## II. BẢNG XẾP HẠNG CHẤM ĐIỂM TOÀN BỘ DANH MỤC LỌC (100 ĐIỂM)",
        f"",
        f"| Hạng | Mã CP | Ngành | Giá TT | Giá Hợp Lý FA | % Upside | Điểm FA (45) | Điểm TA (35) | Điểm RS (20) | **Tổng (100)** | RSI(14) | RS Rating | Mẫu hình VSA | Khuyến nghị |",
        f"|:---:|:---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]

    for s in stocks:
        lines.append(
            f"| **{s['rank']}** | **{s['sym']}** | {s['sector']} | {s['price']:,.0f} | {s['fair_val']:,.0f} | "
            f"{s['upside']*100:+.1f}% | {s['fa_score']:.0f} | {s['ta_score']:.0f} | {s['rs_score']:.0f} | "
            f"**{s['total_score']:.0f}** | {s['rsi']:.1f} | {s['rs_rating']:.0f} | {s['pattern']} | {s['action']} |"
        )

    lines.extend([
        f"",
        f"---",
        f"",
        f"## III. KẾ HOẠCH MUA – BÁN & ĐI VỐN KIM TỰ THÁP T+2.5 CHO TOP CỔ PHIẾU ƯU TIÊN (HẠNG S & A)",
        f"",
        f"> **Nguyên tắc giải ngân `30% - 50% - 20%`:** Mua thăm dò `30%` tại **Vùng Mua 1** (nền hỗ trợ cạn cung) → Chờ hàng `T+2.5` về tài khoản & có lãi mới giải ngân `50%` tại **Vùng Mua 2** (`Pocket Pivot`) → Hoàn tất `20%` tại **Điểm Mua 3** (`Breakout` Vol `≥ 150% MA20`).",
        f"",
        f"| Mã CP | Hạng | Vùng Mua 1 (30%) | Vùng Mua 2 (50%) | Điểm Mua 3 (20%) | Cắt Lỗ (SL) | % Rủi ro | TP1 (Chốt 50%) | TP2 (Mục tiêu) | R:R | SL CP Mua (Lô 100) | Vốn Giải Ngân (VNĐ) | % NAV |",
        f"|:---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])

    priority_list = rank_s + rank_a
    total_cap = 0.0
    for s in priority_list:
        total_cap += s["capital"]
        lines.append(
            f"| **{s['sym']}** | {s['rank']} | {s['buy1']:,.0f} | {s['buy2']:,.0f} | {s['buy3']:,.0f} | "
            f"**{s['sl']:,.0f}** | {s['sl_pct']*100:.1f}% | {s['tp1']:,.0f} | **{s['tp2']:,.0f}** | **{s['rr']:.2f}** | "
            f"{s['qty']:,d} | {s['capital']:,.0f} | {s['weight']*100:.1f}% |"
        )

    lines.extend([
        f"",
        f"* **Tổng số mã Hạng S ({len(rank_s)} mã):** {', '.join(s['sym'] for s in rank_s) if rank_s else 'Chưa có'}",
        f"* **Tổng số mã Hạng A ({len(rank_a)} mã):** {', '.join(s['sym'] for s in rank_a) if rank_a else 'Chưa có'}",
        f"* **Các mã Hạng B (Theo dõi / Chờ Pullback thêm - {len(rank_b)} mã):** {', '.join(s['sym'] for s in rank_b) if rank_b else 'Không có'}",
        f"* **Các mã Hạng C (Đứng ngoài / Cơ cấu - {len(rank_c)} mã):** {', '.join(s['sym'] for s in rank_c) if rank_c else 'Không có'}",
        f"",
        f"### Chi tiết Kịch bản Giao dịch Cho Nhóm Hạng S (`≥ 85 điểm`):",
    ])

    for s in rank_s[:5]:
        qty_1 = (int(s["qty"] * 0.30) // 100) * 100
        qty_2 = (int(s["qty"] * 0.50) // 100) * 100
        qty_3 = max(s["qty"] - qty_1 - qty_2, 0)
        lines.extend([
            f"- **`{s['sym']}` ({s['name']} – {s['sector']} | Tổng điểm: `{s['total_score']:.0f}/100`):**",
            f"  + **Cơ bản (FA `{s['fa_score']:.0f}/45`):** `ROE = {s['roe']*100:.1f}%`, `EPS Quý YoY = {s['eps_yoy']*100:+.1f}%`, `P/E = {s['pe']:.1f}x`, `P/B = {s['pb']:.2f}x`. Giá Hợp Lý FA = **`{s['fair_val']:,.0f} đ`** (`Upside {s['upside']*100:+.1f}%`).",
            f"  + **Kỹ thuật (TA `{s['ta_score']:.0f}/35`, RS `{s['rs_score']:.0f}/20`):** {s['trend']}, `RSI(14) = {s['rsi']:.1f}`, `ADX = {s['adx']:.1f}`, `Vol Ratio = {s['vol_ratio']:.2f}x`, `RS Rating = {s['rs_rating']:.0f}` ({s['pattern']}).",
            f"  + **Hành động Mua/Bán:** Tổng khối lượng mục tiêu **`{s['qty']:,d} CP`** (`{s['weight']*100:.1f}% NAV`). Chia 3 bước: Mua Đợt 1 **`{qty_1:,d} CP`** quanh `{s['buy1']:,.0f} đ` → Mua Đợt 2 **`{qty_2:,d} CP`** quanh `{s['buy2']:,.0f} đ` → Mua Đợt 3 **`{qty_3:,d} CP`** vượt `{s['buy3']:,.0f} đ`. Cắt lỗ tuyệt đối nếu đóng cửa dưới **`{s['sl']:,.0f} đ`** (`{s['sl_pct']*100:.1f}%`). Chốt 50% tại **`{s['tp1']:,.0f} đ`** (`TP1`), 50% còn lại tại **`{s['tp2']:,.0f} đ`** (`TP2`, `R:R = {s['rr']:.2f}`).",
        ])

    lines.extend([
        f"",
        f"---",
        f"",
        f"## IV. CHIẾN LƯỢC GIAO DỊCH PHÁI SINH `VN30F1M` & PHÒNG VỆ DANH MỤC (`HEDGING`)",
        f"",
        f"### 1. Bảng Định lượng Đầu Phiên `VN30F1M`",
        f"- **Vốn Phái sinh:** `{ps_nav:,.0f} VNĐ` | **Số HĐ Tối đa an toàn:** `{ps_max_contracts} HĐ` | **Số HĐ Khuyến nghị giao dịch (60% sức mua):** **`{ps_rec_contracts} HĐ`**.",
        f"- **VN30 Cơ sở:** `{vn30_spot:,.1f}` | **VN30F1M Hiện tại:** `{vn30f1m:,.1f}` | **Fair Value lý thuyết:** `{ps_fair:,.1f}` | **Basis thực tế:** **`{ps_basis:+.1f} điểm`** (`{ps_basis_eval}`).",
        f"",
        f"### 2. Các Mốc `Pivot Points` Quan Trọng Trong Phiên",
        f"",
        f"| Mốc Kỹ Thuật | Giá Trị (Điểm) | Khoảng Cách vs VN30F1M | Chiến Thuật Hành Động |",
        f"|:---:|---:|---:|---|",
        f"| **R3** | `{pivots['R3']:,.1f}` | `{pivots['R3']-vn30f1m:+.1f}` | Vùng quá mua cực đại – Không Long đuổi, canh đảo chiều Short khi có nến cụt đầu |",
        f"| **R2** | `{pivots['R2']:,.1f}` | `{pivots['R2']-vn30f1m:+.1f}` | Mục tiêu chốt lời `TP2` cho lệnh Long / Canh Short nếu có phân kỳ âm RSI M15 |",
        f"| **R1** | `{pivots['R1']:,.1f}` | `{pivots['R1']-vn30f1m:+.1f}` | Mục tiêu chốt lời `TP1` cho lệnh Long |",
        f"| **PIVOT (P)** | **`{pivots['P']:,.1f}`** | **`{pivots['P']-vn30f1m:+.1f}`** | **Trục cân bằng:** Giữ trên `P` & `EMA20(M15)` → Ưu tiên **LONG**; Gãy dưới `P` → Ưu tiên **SHORT** |",
        f"| **S1** | `{pivots['S1']:,.1f}` | `{pivots['S1']-vn30f1m:+.1f}` | Mục tiêu chốt lời `TP1` cho lệnh Short |",
        f"| **S2** | `{pivots['S2']:,.1f}` | `{pivots['S2']-vn30f1m:+.1f}` | Mục tiêu chốt lời `TP2` cho lệnh Short / Canh Long đảo chiều nếu phân kỳ dương |",
        f"| **S3** | `{pivots['S3']:,.1f}` | `{pivots['S3']-vn30f1m:+.1f}` | Vùng quá bán cực đại – Chú ý lực cầu bắt đáy rút chân |",
        f"",
        f"### 3. Phòng vệ Danh mục Cơ sở (`Portfolio Beta Hedging`)",
        f"- Với danh mục cổ phiếu cơ sở đang nắm giữ trị giá **`{hdg_port_val:,.0f} VNĐ`** (Hệ số `Beta = {hdg_beta:.2f}`), nếu thị trường chung xuất hiện tín hiệu đảo chiều ngắn hạn hoặc hàng chưa về `T+2.5`, số hợp đồng cần mở để phòng vệ `100%` rủi ro là: **`{hdg_contracts} Hợp đồng SHORT VN30F1M`**.",
    ])

    report_text = "\n".join(lines)
    if out_report_path:
        abs_rep = os.path.abspath(out_report_path)
        os.makedirs(os.path.dirname(abs_rep), exist_ok=True)
        with open(abs_rep, "w", encoding="utf-8") as f:
            f.write(report_text)
        print(f"[OK] Đã xuất Báo cáo Khuyến nghị Giao dịch Markdown tại: {abs_rep}")


def main():
    parser = argparse.ArgumentParser(description="Chạy Tool Lọc Cổ phiếu & Tư vấn Giao dịch từ Master File Excel.")
    parser.add_argument("excel_file", help="Đường dẫn tới file .xlsx đã chạy recalc")
    parser.add_argument("--out-report", default=None, help="Đường dẫn file Báo cáo Markdown đầu ra")
    args = parser.parse_args()
    analyze_workbook(args.excel_file, args.out_report)


if __name__ == "__main__":
    main()
