#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_finance_settlement.py
---------------------------
Công cụ kiểm toán nghiệp vụ tự động của CFO & Kế toán trưởng dành cho hồ sơ
Tạm ứng - Thanh toán - Quyết toán của Đơn vị phụ thuộc với Tập đoàn (PXHT).
Kiểm tra:
  1. Tình trạng sử dụng hạn mức tháng (50% Tạm ứng | 75% Trần Ban ĐH | >75% Trình BLĐ Công ty)
  2. Các hồ sơ chạm ngưỡng Đại tu (>= 4.000 giờ hoặc >= 150.000.000 đ/lần)
  3. Các hồ sơ thiếu chữ ký 3 bộ phận (Kế toán - Vật tư - Thủ kho) hoặc chưa thu hồi vật tư cũ
  4. Tình trạng cân đối trên sheet 99_KIEM_TRA
"""
import argparse
import os
import sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")


def audit_file(path):
    abs_path = os.path.abspath(path)
    if not os.path.exists(abs_path):
        print(f"[LỖI] Không tìm thấy file: {abs_path}")
        sys.exit(2)

    wb = openpyxl.load_workbook(abs_path, data_only=True)
    print("=" * 88)
    print(f"BÁO CÁO KIỂM TOÁN NGHIỆP VỤ CFO & KẾ TOÁN TRƯỞNG: {os.path.basename(abs_path)}")
    print("=" * 88)

    # 1. Đọc bảng Quyết toán Tập đoàn
    if "06_QUYET_TOAN_TAP_DOAN" in wb.sheetnames:
        ws_qt = wb["06_QUYET_TOAN_TAP_DOAN"]
        print("\n1. TỔNG HỢP TÌNH HÌNH THỰC HIỆN HẠN MỨC & QUYẾT TOÁN VỚI TẬP ĐOÀN:")
        for r in range(6, 9):
            code = ws_qt.cell(r, 1).value
            name = ws_qt.cell(r, 3).value
            hm_thang = ws_qt.cell(r, 4).value or 0
            tran_75 = ws_qt.cell(r, 5).value or 0
            tu_50 = ws_qt.cell(r, 6).value or 0
            du_dk = ws_qt.cell(r, 8).value or 0
            dai_tu = ws_qt.cell(r, 9).value or 0
            tam_giu = ws_qt.cell(r, 10).value or 0
            gn_tiep = ws_qt.cell(r, 11).value or 0
            ty_le = (du_dk / hm_thang * 100) if hm_thang else 0
            status = ws_qt.cell(r, 13).value
            print(f"   * [{code}] {name}:")
            print(f"     - Hạn mức tháng (100%) : {hm_thang:>15,.0f} đ | Trần Ban ĐH (75%): {tran_75:>15,.0f} đ")
            print(f"     - Đã nhận tạm ứng (50%): {tu_50:>15,.0f} đ | Đủ ĐK quyết toán : {du_dk:>15,.0f} đ ({ty_le:.2f}%)")
            print(f"     - Đại tu tách riêng    : {dai_tu:>15,.0f} đ | Tạm giữ chờ HS   : {tam_giu:>15,.0f} đ")
            print(f"     - Đề nghị giải ngân bù : {gn_tiep:>15,.0f} đ | Đánh giá         : {status}")

    # 2. Quét Sổ Gác cổng Thanh toán
    if "04_KIEM_SOAT_THANH_TOAN" in wb.sheetnames:
        ws_tt = wb["04_KIEM_SOAT_THANH_TOAN"]
        print("\n2. KẾT QUẢ GÁC CỔNG HỒ SƠ MUA SẮM & THANH TOÁN (PAYMENT GATEKEEPER):")
        for r in range(6, 16):
            hs = ws_tt.cell(r, 1).value
            if not hs:
                continue
            nd = ws_tt.cell(r, 3).value
            tb = ws_tt.cell(r, 4).value
            gio = ws_tt.cell(r, 5).value or 0
            gt = ws_tt.cell(r, 6).value or 0
            loai = ws_tt.cell(r, 7).value
            ck3 = ws_tt.cell(r, 8).value
            th = ws_tt.cell(r, 9).value
            tq = ws_tt.cell(r, 14).value
            if "ĐẠI TU" in str(loai):
                print(f"   🟠 [TÁCH TỜ TRÌNH ĐẠI TU] {hs} ({tb} - {gio:,.0f}h - {gt:,.0f} đ): {nd} -> {tq}")
            elif "CHỜ BỔ SUNG" in str(tq):
                print(f"   🔴 [CHẶN THANH TOÁN - THIẾU HỒ SƠ KHO] {hs} ({tb} - {gt:,.0f} đ): 3 chữ ký='{ck3}', Thu hồi='{th}' -> {nd}")
            else:
                print(f"   🟢 [ĐỦ ĐK QUYẾT TOÁN] {hs} ({tb} - {gt:,.0f} đ): {tq}")

    # 3. Kiểm tra 99_KIEM_TRA
    if "99_KIEM_TRA" in wb.sheetnames:
        ws_chk = wb["99_KIEM_TRA"]
        print("\n3. KẾT QUẢ ĐỐI CHIẾU CHÉO TRÊN SHEET 99_KIEM_TRA:")
        for r in range(6, 14):
            c_code = ws_chk.cell(r, 1).value
            c_desc = ws_chk.cell(r, 2).value
            c_diff = ws_chk.cell(r, 5).value or 0
            c_stat = ws_chk.cell(r, 6).value
            print(f"   - {c_code}: Lệch = {c_diff:,.2f} | {c_stat} ({c_desc})")

    wb.close()
    print("=" * 88)


def main():
    parser = argparse.ArgumentParser(description="Kiểm toán tự động file Excel Tài chính - Tạm ứng - Quyết toán.")
    parser.add_argument("file", help="Đường dẫn file Excel cần kiểm toán")
    args = parser.parse_args()
    audit_file(args.file)


if __name__ == "__main__":
    main()
