# Sơ đồ Quy trình 5 Giai đoạn & 3 Chốt chặn Kiểm soát (Hard-Stop Gates)

## 1. Sơ đồ Luồng Thực thi Tổng thể (Mermaid Flowchart)

```mermaid
flowchart TD
    subgraph G1["GIAI ĐOẠN 1: TIẾP NHẬN & PHÂN LOẠI DỮ LIỆU ĐẦU VÀO (INPUT DATA)"]
        direction TB
        A1["1A. NHÁNH CUNG CẤP VẬT TƯ<br/>- Các BBGN hàng ngày theo dự án (PDF/Ảnh)<br/>(BBGN Anh Biên - TS2, Anh Hùng - TBA, Anh Thắng...)<br/>- Bảng Tổng hợp KL vật tư giao nhận (Excel)<br/>- Báo giá vật tư đợt (Excel)"]
        A2["1B. NHÁNH BẢO DƯỠNG SỬA CHỮA<br/>- Các BBGN sửa chữa hàng ngày (PDF/Ảnh)<br/>(BBGN Anh Cường - Cán bộ QL TB-XM)<br/>- Bảng Tổng hợp KL sửa chữa vật tư (Excel)<br/>- Báo giá sửa chữa vật tư đợt (Excel)"]
        A3["1C. HỒ SƠ THUẾ NCC XUẤT<br/>- Đơn đặt hàng Thuế từng dự án (Excel)<br/>- BB bàn giao vật tư theo hóa đơn (Excel)<br/>- Hóa đơn GTGT điện tử (PDF/XML: 8%, 10%)<br/>- Đề nghị thanh toán của NCC (Word/PDF)"]
    end

    subgraph G2["GIAI ĐOẠN 2: ĐỐI CHIẾU TẦNG 1 — BBGN TỪNG NGÀY vs. BẢNG TỔNG HỢP GIAO NHẬN"]
        direction TB
        B1["2A. Đối chiếu Ngày - Dự án (Vật tư)<br/>So khớp từng mặt hàng, ĐVT, SL trên PDF BBGN từng ngày<br/>với từng phân đoạn Ngày trên Sheet từng Công trường"]
        B2["2B. Đối chiếu Ngày - Đầu máy (Sửa chữa)<br/>So khớp từng nội dung sửa chữa, Mã thiết bị (A218, A294, C99...)<br/>trên PDF BBGN Anh Cường từng ngày với Excel Tổng hợp sửa chữa"]
        GATE1{"⛔ CHỐT CHẶN 1:<br/>Khớp 100% từng ngày<br/>(Chênh lệch = 0)?"}
        STOP1["🚨 DỪNG & BÁO CÁO ANH NGAY!<br/>Xuất danh sách ngày/mặt hàng lệch giữa BBGN & Tổng hợp.<br/>Chờ anh chỉ đạo, cấm tự ý sang Bước 3!"]
    end

    subgraph G3["GIAI ĐOẠN 3: ĐỐI CHIẾU TẦNG 2 — BẢNG TỔNG HỢP GIAO HÀNG vs. BÁO GIÁ ĐỢT"]
        direction TB
        C1["3A. Đối chiếu Tổng hợp Vật tư vs. Báo giá Vật tư<br/>SL Báo giá vs. ∑ SL Thực nhận các Dự án (TS2 + TBA + Cảng...)<br/>Kiểm tra Đơn giá, Thành tiền & Cước vận chuyển"]
        C2["3B. Đối chiếu Tổng hợp Sửa chữa vs. Báo giá Sửa chữa<br/>SL Báo giá Sửa chữa vs. SL Thực tế nghiệm thu theo Mã máy<br/>Kiểm tra Đơn giá & Thành tiền Sửa chữa"]
        GATE2{"⛔ CHỐT CHẶN 2:<br/>Tổng hợp khớp 100% Báo giá<br/>(Chênh lệch = 0)?"}
        STOP2["🚨 DỪNG & BÁO CÁO ANH NGAY!<br/>Xuất bảng kê mặt hàng lệch SL/Đơn giá giữa Giao nhận & Báo giá.<br/>Chờ anh phê duyệt, cấm tự ý lập PYCVT!"]
    end

    subgraph G4["GIAI ĐOẠN 4: TỰ ĐỘNG LẬP PHIẾU YÊU CẦU & BIÊN BẢN ĐỐI CHIẾU KÝ ĐÓNG DẤU"]
        direction TB
        D1["4A. Xuất BB Đối chiếu & Lập Phiếu Đề nghị Cung cấp Vật tư<br/>(Mẫu PYCVT - VD: Số 0008B/2026/PYCVT)<br/>- Tách riêng từng Dự án (Phần A: Điện gió Lào TS2, Phần B: Nam Cấm TBA...)<br/>- Gắn Mục đích sử dụng & Địa điểm giao hàng"]
        D2["4B. Xuất BB Đối chiếu Sửa chữa & Lập Phiếu Đề nghị Sửa chữa kiêm PYCVT<br/>(Mẫu PYCVT Sửa chữa - VD: Số 0009B/2026/PYCVT)<br/>- Gom nhóm theo từng Đầu máy / Mã thiết bị (PC350-A218, PC450-A294...)<br/>- Khớp Biên bản kiểm tu & Mục đích sửa chữa"]
    end

    subgraph G5["GIAI ĐOẠN 5: ĐỐI CHIẾU THỰC TẾ vs. THUẾ & LẬP PHIẾU YÊU CẦU CHUYỂN TIỀN (MẪU 04a/KT)"]
        direction TB
        E1["5A. Khớp nối Giá trị Thực tế (Chưa thuế) vs. Giá trị Thuế theo từng Dự án<br/>- Dự án TS2: Tiền hàng Thực tế (Vật tư + VC + Sửa chữa) vs. Tiền hàng trước VAT trên ĐĐH Thuế TS2<br/>- Dự án TBA: Tiền hàng Thực tế TBA vs. Tiền hàng trước VAT trên ĐĐH Thuế TBA"]
        E2["5B. Kiểm tra Thuế GTGT (8% / 10%) & Hóa đơn Điện tử<br/>Kiểm tra Tiền hàng trước thuế + Tiền thuế GTGT (HĐ 8% + HĐ 10%)<br/>vs. Đề nghị thanh toán của NCC"]
        GATE3{"⛔ CHỐT CHẶN 3:<br/>Giá trị Thực tế khớp 100%<br/>Giá trị Thuế từng dự án?"}
        STOP3["🚨 DỪNG & BÁO CÁO ANH NGAY!<br/>Báo cáo chi tiết khoản lệch giữa Giá trị Thực tế & Hồ sơ Thuế/HĐ GTGT.<br/>Chờ anh chỉ đạo, cấm tự ý lập Phiếu chuyển tiền!"]
        E3["5C. Lập Giấy Đề nghị Thanh toán / Phiếu Yêu cầu Chuyển tiền (Mẫu 04a/KT)<br/>- Tách riêng từng Sheet theo từng Dự án (VD: TS2 Điện gió & TBA Nam Cấm)<br/>- Tự động điền Số TK thụ hưởng, Ngân hàng, Nội dung ĐĐH, Số tiền bằng số & bằng chữ"]
    end

    A1 --> B1
    A2 --> B2
    B1 --> GATE1
    B2 --> GATE1
    GATE1 -- "❌ CÓ CHÊNH LỆCH" --> STOP1
    STOP1 -. "Sau khi Anh phê duyệt xử lý" .-> C1
    GATE1 -- "✅ KHỚP 100% (Lệch = 0)" --> C1
    GATE1 -- "✅ KHỚP 100% (Lệch = 0)" --> C2
    C1 --> GATE2
    C2 --> GATE2
    GATE2 -- "❌ CÓ CHÊNH LỆCH" --> STOP2
    STOP2 -. "Sau khi Anh phê duyệt xử lý" .-> D1
    GATE2 -- "✅ KHỚP 100% (Lệch = 0)" --> D1
    GATE2 -- "✅ KHỚP 100% (Lệch = 0)" --> D2
    D1 --> E1
    D2 --> E1
    A3 --> E1
    E1 --> E2
    E2 --> GATE3
    GATE3 -- "❌ CÓ CHÊNH LỆCH" --> STOP3
    STOP3 -. "Sau khi Anh phê duyệt xử lý" .-> E3
    GATE3 -- "✅ KHỚP 100% (Lệch = 0)" --> E3
```

---

## 2. Chi tiết 3 Chốt chặn Kiểm soát (Hard-Stop Gates)

1. **⛔ Chốt chặn 1 (Gate 1 – Sau Bước Đối chiếu Từng Ngày):**
   - **Điều kiện PASS:** Mọi ngày phát sinh trong file Excel Tổng hợp đều có đủ file PDF Biên bản bàn giao (`BBGN`) tương ứng; mọi dòng vật tư / nội dung sửa chữa đều khớp `100%` về Số lượng (`SL PDF == SL Excel`) và Đơn vị tính.
   - **Xử lý khi FAIL:** Dừng ngay tại Gate 1 (`Exit Code 2`). Xuất file Excel đánh dấu màu đỏ (`❌ Lệch`) các dòng chênh lệch và báo cáo chi tiết cho anh. Không được chuyển sang đối chiếu Báo giá.

2. **⛔ Chốt chặn 2 (Gate 2 – Sau Bước Đối chiếu Tổng hợp vs. Báo giá):**
   - **Điều kiện PASS:** Tổng khối lượng giao nhận thực tế tại các dự án cộng lại bằng đúng khối lượng trên Báo giá (`∑ SL Nhận == SL Báo giá`); Đơn giá trên bảng tổng hợp bằng đúng Đơn giá Báo giá; Thành tiền khớp `100%` (tách rõ tiền hàng vật tư và cước vận chuyển phát sinh).
   - **Xử lý khi FAIL:** Dừng ngay tại Gate 2 (`Exit Code 3`). Lập bảng báo cáo mặt hàng lệch SL hoặc lệch Đơn giá để xin ý kiến anh. Tuyệt đối không tự ý lập Phiếu yêu cầu vật tư (`PYCVT`) hay xuất Biên bản đối chiếu ký đóng dấu.

3. **⛔ Chốt chặn 3 (Gate 3 – Sau Bước Đối chiếu Giá trị Thực tế vs. Giá trị Thuế):**
   - **Điều kiện PASS:** Với từng dự án (`TS2`, `TBA`...), Tổng giá trị thực tế chưa thuế (`Tiền Vật tư + Cước vận chuyển + Tiền Sửa chữa`) bằng đúng Tổng tiền hàng chưa thuế trên `ĐƠN ĐẶT HÀNG 02.xlsx` (Hồ sơ thuế) và bằng đúng tổng cộng tiền hàng trước thuế trên các Hóa đơn GTGT điện tử (`8%`, `10%`) của dự án đó.
   - **Xử lý khi FAIL:** Dừng ngay tại Gate 3 (`Exit Code 4`). Báo cáo rõ dự án bị lệch, số tiền lệch và nguyên nhân. Tuyệt đối không tự ý lập Giấy đề nghị thanh toán / Phiếu yêu cầu chuyển tiền (`Mẫu 04a/KT`).
