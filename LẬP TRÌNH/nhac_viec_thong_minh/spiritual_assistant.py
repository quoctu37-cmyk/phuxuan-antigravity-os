"""
BỘ NÃO TRỢ LÝ TRÒ CHUYỆN TỰ NHIÊN NHƯ NGƯỜI THẬT (TÂM LINH - TỬ VI - LỊCH LÀM VIỆC - VĂN KHẤN)
Hoạt động hoàn chỉnh 100% ngay cả khi KHÔNG có API key ngoài, và tự động nâng cấp lên Gemini AI nếu có GEMINI_API_KEY.
Hỗ trợ chuẩn múi giờ Việt Nam (UTC+7) để chạy mượt cả trên máy cá nhân lẫn Cloud Online 24/7 (Render/Railway/Koyeb).
"""

import json
import math
import os
import re
import time
import urllib.request
import urllib.error
from datetime import datetime, timedelta, timezone

VN_TZ = timezone(timedelta(hours=7))

CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
GIO_CHI_TIME = [
    "23:00-01:00", "01:00-03:00", "03:00-05:00", "05:00-07:00",
    "07:00-09:00", "09:00-11:00", "11:00-13:00", "13:00-15:00",
    "15:00-17:00", "17:00-19:00", "19:00-21:00", "21:00-23:00"
]

NAP_AM = [
    ("Hải Trung Kim", "Kim"), ("Lư Trung Hỏa", "Hỏa"), ("Đại Lâm Mộc", "Mộc"),
    ("Lộ Bàng Thổ", "Thổ"), ("Kiếm Phong Kim", "Kim"), ("Sơn Đầu Hỏa", "Hỏa"),
    ("Giản Hạ Thủy", "Thủy"), ("Thành Đầu Thổ", "Thổ"), ("Bạch Lạp Kim", "Kim"),
    ("Dương Liễu Mộc", "Mộc"), ("Tuyền Trung Thủy", "Thủy"), ("Ốc Thượng Thổ", "Thổ"),
    ("Tích Lịch Hỏa", "Hỏa"), ("Tùng Bách Mộc", "Mộc"), ("Trường Lưu Thủy", "Thủy"),
    ("Sa Trung Kim", "Kim"), ("Sơn Hạ Hỏa", "Hỏa"), ("Bình Địa Mộc", "Mộc"),
    ("Bích Thượng Thổ", "Thổ"), ("Kim Bạch Kim", "Kim"), ("Phú Đăng Hỏa", "Hỏa"),
    ("Thiên Hà Thủy", "Thủy"), ("Đại Trạch Thổ", "Thổ"), ("Thoa Xuyến Kim", "Kim"),
    ("Tang Đố Mộc", "Mộc"), ("Đại Khê Thủy", "Thủy"), ("Sa Trung Thổ", "Thổ"),
    ("Thiên Thượng Hỏa", "Hỏa"), ("Thạch Lựu Mộc", "Mộc"), ("Đại Hải Thủy", "Thủy")
]

TRUC_NAMES = [
    ("Kiến", "Bình"), ("Trừ", "Tốt"), ("Mãn", "Tốt"), ("Bình", "Bình"),
    ("Định", "Tốt"), ("Chấp", "Bình"), ("Phá", "Xấu"), ("Nguy", "Xấu"),
    ("Thành", "Đại Cát"), ("Thu", "Tốt"), ("Khai", "Đại Cát"), ("Bế", "Xấu")
]

SINH_MAP = {"Kim": "Thủy", "Thủy": "Mộc", "Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim"}
KHAC_MAP = {"Kim": "Mộc", "Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim"}

CUU_DIEU_NAM = [
    None,
    ("La Hầu", "Hung tinh — cẩn trọng lời nói, giấy tờ, tránh thị phi tháng 1 & 7 ÂL"),
    ("Thổ Tú", "Trung bình — giữ tâm tĩnh, cẩn thận khi đi xa tháng 4 & 8 ÂL"),
    ("Thủy Diệu", "Cát tinh — có tài lộc, hỷ sự, tránh tranh cãi tháng 4 & 8 ÂL"),
    ("Thái Bạch", "Hung tinh hao tài — tránh đầu tư mạo hiểm, quản trị chặt công nợ tháng 2, 5, 8 ÂL"),
    ("Thái Dương", "Đại Cát — công danh hanh thông, tài lộc vượng, gặp quý nhân tháng 6 & 10 ÂL"),
    ("Vân Hớn", "Trung bình — công việc ổn định, giữ gìn sức khỏe, tránh nóng nảy tháng 2 & 8 ÂL"),
    ("Kế Đô", "Hung tinh — dễ áp lực nội tâm, nên làm việc thiện, đi công tác xa hóa giải tháng 3 & 9 ÂL"),
    ("Thái Âm", "Đại Cát — rất vượng tài lộc, bất động sản & hỷ sự, đẹp nhất tháng 9 ÂL"),
    ("Mộc Đức", "Đại Cát — an vui, hòa hợp, công việc thuận lợi, quý nhân phù trợ tháng 10 & 12 ÂL")
]
CUU_DIEU_NU_MAP = [None, 7, 6, 9, 8, 2, 1, 5, 4, 3]


def vn_now():
    return datetime.now(VN_TZ)


# ==================== THUẬT TOÁN LỊCH ÂM VIỆT NAM (HỒ NGỌC ĐỨC - UTC+7) ====================
def _int(d):
    return int(math.floor(d))


def jd_from_date(dd, mm, yy):
    a = _int((14 - mm) / 12)
    y = yy + 4800 - a
    m = mm + 12 * a - 3
    jd = dd + _int((153 * m + 2) / 5) + 365 * y + _int(y / 4) - _int(y / 100) + _int(y / 400) - 32045
    if jd < 2299161:
        jd = dd + _int((153 * m + 2) / 5) + 365 * y + _int(y / 4) - 32083
    return jd


def jd_to_date(jd):
    if jd > 2299160:
        a = jd + 32044
        b = _int((4 * a + 3) / 146097)
        c = a - _int((b * 146097) / 4)
    else:
        b = 0
        c = jd + 32082
    d = _int((4 * c + 3) / 1461)
    e = c - _int((1461 * d) / 4)
    m = _int((5 * e + 2) / 153)
    day = e - _int((153 * m + 2) / 5) + 1
    month = m + 3 - 12 * _int(m / 10)
    year = b * 100 + d - 4800 + _int(m / 10)
    return day, month, year


def get_new_moon_day(k, tz=7):
    T = k / 1236.85
    T2 = T * T
    T3 = T2 * T
    dr = math.pi / 180
    Jd1 = 2415020.75933 + 29.53058868 * k + 0.0001178 * T2 - 0.000000155 * T3
    Jd1 += 0.00033 * math.sin((166.56 + 132.87 * T - 0.009173 * T2) * dr)
    M = 359.2242 + 29.10535608 * k - 0.0000333 * T2 - 0.00000347 * T3
    Mpr = 306.0253 + 385.81691806 * k + 0.0107306 * T2 + 0.00001236 * T3
    F = 21.2964 + 390.67050646 * k - 0.0016528 * T2 - 0.00000239 * T3
    C1 = (0.1734 - 0.000393 * T) * math.sin(M * dr) + 0.0021 * math.sin(2 * dr * M)
    C1 = C1 - 0.4068 * math.sin(Mpr * dr) + 0.0161 * math.sin(dr * 2 * Mpr)
    C1 = C1 - 0.0004 * math.sin(dr * 3 * Mpr)
    C1 = C1 + 0.0104 * math.sin(dr * 2 * F) - 0.0051 * math.sin(dr * (M + Mpr))
    C1 = C1 - 0.0074 * math.sin(dr * (M - Mpr)) + 0.0004 * math.sin(dr * (2 * F + M))
    C1 = C1 - 0.0004 * math.sin(dr * (2 * F - M)) - 0.0006 * math.sin(dr * (2 * F + Mpr))
    C1 = C1 + 0.0010 * math.sin(dr * (2 * F - Mpr)) + 0.0005 * math.sin(dr * (2 * Mpr + M))
    if T < -11:
        deltat = 0.001 + 0.000839 * T + 0.0002261 * T2 - 0.00000845 * T3 - 0.000000081 * T * T3
    else:
        deltat = -0.000278 + 0.000265 * T + 0.000262 * T2
    return _int(Jd1 + C1 - deltat + 0.5 + tz / 24.0)


def get_sun_longitude(jdn, tz=7):
    T = (jdn - 2451545.5 - tz / 24.0) / 36525.0
    T2 = T * T
    dr = math.pi / 180
    M = 357.52910 + 35999.05030 * T - 0.0001559 * T2 - 0.00000048 * T * T2
    L0 = 280.46645 + 36000.76983 * T + 0.0003032 * T2
    DL = (1.914600 - 0.004817 * T - 0.000014 * T2) * math.sin(dr * M)
    DL += (0.019993 - 0.000101 * T) * math.sin(dr * 2 * M) + 0.000290 * math.sin(dr * 3 * M)
    L = (L0 + DL) * dr
    L = L - math.pi * 2 * _int(L / (math.pi * 2))
    return _int((L / math.pi) * 6)


def get_lunar_month_11(yy, tz=7):
    off = jd_from_date(31, 12, yy) - 2415021
    k = _int(off / 29.530588853)
    nm = get_new_moon_day(k, tz)
    if get_sun_longitude(nm, tz) >= 9:
        nm = get_new_moon_day(k - 1, tz)
    return nm


def get_leap_month_offset(a11, tz=7):
    k = _int((a11 - 2415021.076998695) / 29.530588853 + 0.5)
    last = 0
    i = 1
    arc = get_sun_longitude(get_new_moon_day(k + i, tz), tz)
    while arc != last and i < 14:
        last = arc
        i += 1
        arc = get_sun_longitude(get_new_moon_day(k + i, tz), tz)
    return i - 1


def solar_to_lunar(dd, mm, yy, tz=7):
    day_num = jd_from_date(dd, mm, yy)
    k = _int((day_num - 2415021.076998695) / 29.530588853)
    month_start = get_new_moon_day(k + 1, tz)
    if month_start > day_num:
        month_start = get_new_moon_day(k, tz)
    a11 = get_lunar_month_11(yy, tz)
    b11 = a11
    if a11 >= month_start:
        lunar_year = yy
        a11 = get_lunar_month_11(yy - 1, tz)
    else:
        lunar_year = yy + 1
        b11 = get_lunar_month_11(yy + 1, tz)
    lunar_day = day_num - month_start + 1
    diff = _int((month_start - a11) / 29)
    lunar_leap = 0
    lunar_month = diff + 11
    if b11 - a11 > 365:
        leap_diff = get_leap_month_offset(a11, tz)
        if diff >= leap_diff:
            lunar_month = diff + 10
            if diff == leap_diff:
                lunar_leap = 1
    if lunar_month > 12:
        lunar_month -= 12
    if lunar_month >= 11 and diff < 4:
        lunar_year -= 1
    return {"day": lunar_day, "month": lunar_month, "year": lunar_year, "leap": lunar_leap, "jd": day_num}


def lunar_to_solar(ld, lm, ly, leap=0, tz=7):
    if lm < 11:
        a11 = get_lunar_month_11(ly - 1, tz)
        b11 = get_lunar_month_11(ly, tz)
    else:
        a11 = get_lunar_month_11(ly, tz)
        b11 = get_lunar_month_11(ly + 1, tz)
    k = _int(0.5 + (a11 - 2415021.076998695) / 29.530588853)
    off = lm - 11
    if off < 0:
        off += 12
    if b11 - a11 > 365:
        leap_off = get_leap_month_offset(a11, tz)
        leap_month = leap_off - 2
        if leap_month < 0:
            leap_month += 12
        if leap != 0 and lm != leap_month:
            return (0, 0, 0)
        elif leap != 0 or off >= leap_off:
            off += 1
    month_start = get_new_moon_day(k + off, tz)
    return jd_to_date(month_start + ld - 1)


def get_nap_am(can_idx, chi_idx):
    for i in range(60):
        if i % 10 == can_idx and i % 12 == chi_idx:
            return NAP_AM[i // 2]
    return NAP_AM[0]


def get_profile_meta(profile):
    p = profile or {}
    name = p.get("name") or "Anh"
    gender = p.get("gender") or "Nam"
    cal_type = p.get("calendarType") or "solar"
    bd = int(p.get("birthDay") or 30)
    bm = int(p.get("birthMonth") or 1)
    by = int(p.get("birthYear") or 1987)
    if cal_type == "lunar":
        sd, sm, sy = lunar_to_solar(bd, bm, by, 0)
        if sy == 0:
            sd, sm, sy = bd, bm, by
        l_birth = {"day": bd, "month": bm, "year": by}
    else:
        sd, sm, sy = bd, bm, by
        l_birth = solar_to_lunar(sd, sm, sy)
    can_y = (l_birth["year"] + 6) % 10
    chi_y = (l_birth["year"] + 8) % 12
    nap_name, elem = get_nap_am(can_y, chi_y)
    return {
        "name": name,
        "gender": gender,
        "lunar_year": l_birth["year"],
        "lunar_str": f"{l_birth['day']:02d}/{l_birth['month']:02d}/{l_birth['year']}",
        "solar_str": f"{sd:02d}/{sm:02d}/{sy}",
        "can_idx": can_y,
        "chi_idx": chi_y,
        "can_chi": f"{CAN[can_y]} {CHI[chi_y]}",
        "nap_am": nap_name,
        "element": elem
    }


def analyze_date_for_profile(dd, mm, yy, profile):
    meta = get_profile_meta(profile)
    lunar = solar_to_lunar(dd, mm, yy)
    jd = lunar["jd"]
    can_y = (lunar["year"] + 6) % 10
    chi_y = (lunar["year"] + 8) % 12
    can_d = (jd + 9) % 10
    chi_d = (jd + 1) % 12
    day_nap, day_elem = get_nap_am(can_d, chi_d)
    month_chi = (lunar["month"] + 1) % 12
    truc_name, truc_rating = TRUC_NAMES[(chi_d - month_chi + 12) % 12]

    # Hoàng Đạo
    start_chi = ((lunar["month"] - 1) % 6) * 2
    hd_off = (chi_d - start_chi + 12) % 12
    is_hd = hd_off in [0, 1, 4, 5, 7, 10]

    # Score
    score = 62 + (8 if is_hd else -6)
    if truc_rating == "Đại Cát":
        score += 8
    elif truc_rating == "Tốt":
        score += 4
    elif truc_rating == "Xấu":
        score -= 8

    # Element relation
    if SINH_MAP[day_elem] == meta["element"]:
        score += 16
        elem_rel = "Ngày sinh Bản Mệnh (Đại Cát)"
    elif day_elem == meta["element"]:
        score += 10
        elem_rel = "Ngũ hành Tương Hòa (Cát)"
    elif KHAC_MAP[meta["element"]] == day_elem:
        score += 8
        elem_rel = "Bản Mệnh khắc Ngày (Chủ động tài lộc)"
    elif SINH_MAP[meta["element"]] == day_elem:
        score += 4
        elem_rel = "Bản Mệnh sinh Ngày (Tiết khí nhẹ)"
    else:
        score -= 14
        elem_rel = "Ngày khắc Bản Mệnh (Cần thận trọng)"

    # Chi relation
    u, d = meta["chi_idx"], chi_d
    tam_hop = any(u != d and u in g and d in g for g in [[8, 0, 4], [2, 6, 10], [11, 3, 7], [5, 9, 1]])
    luc_hop = any((u == a and d == b) or (u == b and d == a) for a, b in [[0, 1], [2, 11], [3, 10], [4, 9], [5, 8], [6, 7]])
    luc_xung = abs(u - d) == 6
    if tam_hop:
        score += 18
        chi_rel = f"Tam Hợp Quý Nhân ({CHI[u]}-{CHI[d]})"
    elif luc_hop:
        score += 16
        chi_rel = f"Lục Hợp ({CHI[u]}-{CHI[d]})"
    elif luc_xung:
        score -= 22
        chi_rel = f"Lục Xung ({CHI[u]} xung {CHI[d]}) — cần tránh việc lớn"
    else:
        score += 5
        chi_rel = "Địa Chi Bình Hòa"

    score = max(25, min(99, score))
    verdict = "Đại Cát" if score >= 82 else ("Thuận Lợi" if score >= 68 else ("Bình Hòa" if score >= 52 else "Xung / Thận Trọng"))

    # Giờ Hoàng Đạo
    pattern_map = {
        0: [0, 1, 3, 6, 8, 9], 6: [0, 1, 3, 6, 8, 9],
        1: [2, 3, 5, 8, 10, 11], 7: [2, 3, 5, 8, 10, 11],
        2: [0, 1, 4, 5, 7, 10], 8: [0, 1, 4, 5, 7, 10],
        3: [0, 2, 3, 6, 7, 9], 9: [0, 2, 3, 6, 7, 9],
        4: [2, 4, 5, 8, 9, 11], 10: [2, 4, 5, 8, 9, 11],
        5: [1, 4, 6, 7, 10, 11], 11: [1, 4, 6, 7, 10, 11]
    }
    good_hours = [f"{CHI[h]} ({GIO_CHI_TIME[h]})" for h in pattern_map[chi_d] if abs(h - u) != 6]
    hy_than = ["Đông Bắc", "Tây Bắc", "Tây Nam", "Chính Nam", "Đông Nam", "Đông Bắc", "Tây Bắc", "Tây Nam", "Chính Nam", "Đông Nam"][can_d]
    tai_than = ["Đông Nam", "Đông Nam", "Chính Đông", "Chính Đông", "Chính Bắc", "Chính Nam", "Tây Nam", "Tây Nam", "Chính Tây", "Tây Bắc"][can_d]

    return {
        "solar_str": f"{dd:02d}/{mm:02d}/{yy}",
        "lunar_str": f"{lunar['day']}/{lunar['month']}{' (Nhuận)' if lunar['leap'] else ''} năm {CAN[can_y]} {CHI[chi_y]}",
        "lunar": lunar,
        "day_can_chi": f"{CAN[can_d]} {CHI[chi_d]} ({day_nap})",
        "truc": f"Trực {truc_name} ({truc_rating})",
        "is_hd": is_hd,
        "score": score,
        "verdict": verdict,
        "elem_rel": elem_rel,
        "chi_rel": chi_rel,
        "good_hours": good_hours[:4],
        "hy_than": hy_than,
        "tai_than": tai_than,
        "meta": meta
    }


def get_year_sao_han_summary(profile, target_year):
    meta = get_profile_meta(profile)
    tuoi_mu = target_year - meta["lunar_year"] + 1
    rem = tuoi_mu % 9 or 9
    sao_idx = rem if meta["gender"] == "Nam" else CUU_DIEU_NU_MAP[rem]
    sao_name, sao_desc = CUU_DIEU_NAM[sao_idx]

    t_chi = (target_year + 8) % 12
    t_can = (target_year + 6) % 10
    b_chi = meta["chi_idx"]
    if b_chi in [8, 0, 4]:
        tt = [2, 3, 4]
    elif b_chi in [2, 6, 10]:
        tt = [8, 9, 10]
    elif b_chi in [11, 3, 7]:
        tt = [5, 6, 7]
    else:
        tt = [11, 0, 1]
    tam_tai = f"Phạm Tam Tai năm thứ {tt.index(t_chi) + 1}" if t_chi in tt else "Không phạm Tam Tai (Tốt)"
    kl_rem = tuoi_mu % 9
    kl_map = {1: "Phạm Kim Lâu Thân", 3: "Phạm Kim Lâu Thê", 6: "Phạm Kim Lâu Tử", 8: "Phạm Kim Lâu Lục Súc"}
    kim_lau = kl_map.get(kl_rem, "Không phạm Kim Lâu (Tốt)")

    return (
        f"Năm {target_year} ({CAN[t_can]} {CHI[t_chi]} — {tuoi_mu} tuổi mụ):\n"
        f"• Sao chiếu mệnh: Sao {sao_name} ({sao_desc})\n"
        f"• Tam Tai: {tam_tai}\n"
        f"• Kim Lâu: {kim_lau}"
    )


# ==================== KHO VĂN KHẤN & KIẾN THỨC TÂM LINH CỔ TRUYỀN ====================
VAN_KHAN = {
    "mung1_ram": (
        "🙏 VĂN KHẤN MÙNG 1 / NGÀY RẰM (GIA TIÊN & THẦN LINH)\n"
        "Nam mô A Di Đà Phật! (3 lần)\n"
        "Con kính lạy chín phương Trời, mười phương Chư Phật.\n"
        "Con kính lạy Hoàng Thiên Hậu Thổ chư vị Tôn thần.\n"
        "Con kính lạy Ngài Bản cảnh Thành hoàng, Ngài Bản xứ Thổ địa, Ngài Bản gia Táo Quân.\n"
        "Con kính lạy Tổ tiên, Hiển khảo, Hiển tỷ, chư vị Hương linh nội ngoại.\n"
        "Tín chủ con là: {owner} (tuổi {can_chi}), cùng toàn gia quyến.\n"
        "Hôm nay là ngày {lunar_str}, tín chủ con thành tâm sửa biện hương hoa, trà quả, lễ vật dâng lên trước án.\n"
        "Kính mời chư vị Tôn thần và Gia tiên tiền tổ giáng lâm trước án chứng giám lòng thành, thụ hưởng lễ vật.\n"
        "Cầu xin phù hộ độ trì cho toàn gia sức khỏe dồi dào, gia đạo bình an, công việc hanh thông, tài lộc vượng tiến, vạn sự cát tường.\n"
        "Cẩn cáo! Nam mô A Di Đà Phật! (3 lần)"
    ),
    "than_tai": (
        "🙏 VĂN KHẤN THẦN TÀI - THỔ ĐỊA (MÙNG 1, RẰM, MÙNG 10)\n"
        "Nam mô A Di Đà Phật! (3 lần)\n"
        "Con kính lạy Hoàng Thiên Hậu Thổ chư vị Tôn thần.\n"
        "Con kính lạy Ngài Đông Trù Tư Mệnh Táo Phủ Thần Quân.\n"
        "Con kính lạy Ngài Thần Tài vị tiền, Ngài Bản gia Thổ Địa Long Mạch Tôn thần.\n"
        "Tín chủ con là: {owner} (tuổi {can_chi}).\n"
        "Hôm nay ngày {lunar_str}, con thành tâm sắm sửa hương hoa lễ vật, nước sạch dâng lên trước án.\n"
        "Cầu xin Ngài Thần Tài – Thổ Địa thương xót tín chủ, phù hộ độ trì cho công việc thuận buồm xuôi gió, đối tác quý nhân phù trợ, tài lộc sinh sôi, công nợ hanh thông, tiền vào như nước.\n"
        "Nam mô A Di Đà Phật! (3 lần)"
    ),
    "sang_cat": (
        "🙏 LƯU Ý TÂM LINH & NGHI LỄ SANG CÁT (CẢI TÁNG)\n"
        "1. Chọn ngày giờ: Tránh tuyệt đối ngày Lục Xung, Trực Phá/Nguy, chọn ngày Hoàng Đạo và giờ đẹp (thường tiến hành vào ban đêm hoặc sáng sớm trước khi mặt trời mọc để tránh ánh nắng trực tiếp chiếu vào hài cốt).\n"
        "2. Lễ vật cơ bản: Lễ cúng Thổ Công/Thần Linh tại nghĩa trang (xôi, gà/chân giò, rượu, trầu cau, hương hoa, vàng mã) và lễ trình báo Gia tiên tại nhà trước hôm sang cát 1–2 ngày.\n"
        "3. Khấn trình Thổ Địa trước khi mở huyệt: Thành tâm khấn xin Ngài Thổ Địa cai quản khu đất cho phép gia đình được di dời/cải táng phần mộ của người thân sang nơi an nghỉ mới thanh tịnh, ấm áp.\n"
        "4. Sau khi hoàn tất: Dùng nước gừng/ngũ vị hương rửa tay chân sạch sẽ trước khi vào nhà, giữ tâm thành kính, tránh to tiếng tranh cãi.\n"
        "💡 Anh có thể nhắn 'xem ngay dd/mm/yyyy' hoặc vào mục Chọn Ngày Đại Cát trên ứng dụng để tra khung giờ tốt nhất hợp tuổi {can_chi}!"
    )
}


def call_gemini_ai(api_key, system_context, user_message, history=None):
    key = (api_key or "").strip()
    if not key:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}"
    contents = []
    for h in (history or [])[-6:]:
        role = "user" if h.get("role") == "user" else "model"
        contents.append({"role": role, "parts": [{"text": str(h.get("text", ""))}]})
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    payload = {
        "systemInstruction": {"parts": [{"text": system_context}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 900}
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            cands = data.get("candidates") or []
            if cands:
                parts = cands[0].get("content", {}).get("parts") or []
                text = "".join(p.get("text", "") for p in parts).strip()
                if text:
                    return text
    except Exception as e:
        print(f"[GEMINI AI FALLBACK] {e}", flush=True)
    return None


def parse_natural_task_command(text, now_vn):
    """Hiểu lệnh thêm việc tự nhiên như: '+ 15h ngày mai gọi anh Hùng' hoặc 'nhắc anh 9h30 05/12 nộp hồ sơ'."""
    raw = text.strip()
    is_explicit = raw.startswith("+") or bool(re.match(r"^(nhắc|nhac|thêm việc|them viec|ghi việc|ghi viec|tạo việc|tao viec|đặt lịch|dat lich)\b", raw, re.I))
    if not is_explicit:
        return None

    body = re.sub(r"^(\+|nhắc\s+anh|nhac\s+anh|nhắc|nhac|thêm\s+việc|them\s+viec|ghi\s+việc|ghi\s+viec|tạo\s+việc|tao\s+viec|đặt\s+lịch|dat\s+lich)\s*", "", raw, flags=re.I).strip()
    if len(body) < 2:
        return None

    target_date = now_vn.date()
    target_time = (now_vn + timedelta(hours=1)).strftime("%H:%M")

    # Tách ngày (ngày mai, ngày kia, dd/mm/yyyy, dd/mm)
    if re.search(r"\b(ngày mai|ngay mai|mai)\b", body, re.I):
        target_date = (now_vn + timedelta(days=1)).date()
        body = re.sub(r"\b(ngày mai|ngay mai|mai)\b", "", body, flags=re.I)
    elif re.search(r"\b(ngày kia|ngay kia|mốt)\b", body, re.I):
        target_date = (now_vn + timedelta(days=2)).date()
        body = re.sub(r"\b(ngày kia|ngay kia|mốt)\b", "", body, flags=re.I)
    elif re.search(r"\b(hôm nay|hom nay)\b", body, re.I):
        body = re.sub(r"\b(hôm nay|hom nay)\b", "", body, flags=re.I)
    else:
        m_date = re.search(r"\b(\d{1,2})[/-](\d{1,2})(?:[/-](\d{4}))?\b", body)
        if m_date:
            d, m, y = int(m_date.group(1)), int(m_date.group(2)), int(m_date.group(3) or now_vn.year)
            try:
                target_date = datetime(y, m, d).date()
                body = body[:m_date.start()] + body[m_date.end():]
            except Exception:
                pass

    # Tách giờ (VD: 15h30, 9h, 08:30)
    m_time = re.search(r"\b(\d{1,2})\s*(?:h|:|giờ|gio)\s*(\d{1,2})?\b", body, re.I)
    if m_time:
        hh = int(m_time.group(1))
        mm = int(m_time.group(2) or 0)
        if 0 <= hh <= 23 and 0 <= mm <= 59:
            target_time = f"{hh:02d}:{mm:02d}"
            body = body[:m_time.start()] + body[m_time.end():]

    clean_title = re.sub(r"^\s*(lúc|luc|vào|vao|ngày|ngay)\s+", "", body, flags=re.I)
    clean_title = re.sub(r"\s{2,}", " ", clean_title).strip(" ,.-:")
    if not clean_title:
        clean_title = raw.lstrip("+").strip()

    return {
        "title": clean_title,
        "dueDate": target_date.strftime("%Y-%m-%d"),
        "dueTime": target_time
    }


def generate_assistant_reply(user_text, db, save_db_fn, history=None, source="web"):
    """
    Trả lời hội thoại tự nhiên như trợ lý thật cho cả Zalo Bot & Web Chat.
    Trả về dict: { "reply": str, "mutated": bool, "mode": "ai" | "local" }
    """
    now = vn_now()
    today_iso = now.strftime("%Y-%m-%d")
    text = (user_text or "").strip()
    low = text.lower()
    profile = db.get("profile") or {}
    meta = get_profile_meta(profile)
    owner = meta["name"]
    tasks = db.get("tasks") or []
    events = db.get("events") or []

    # 1. Xử lý HÀNH ĐỘNG trực tiếp: Thêm công việc tự nhiên
    parsed_task = parse_natural_task_command(text, now)
    if parsed_task:
        new_task = {
            "id": f"chat_task_{int(time.time() * 1000)}",
            "title": parsed_task["title"],
            "category": "Cá nhân & Gia đình",
            "priority": "high",
            "dueDate": parsed_task["dueDate"],
            "dueTime": parsed_task["dueTime"],
            "recurrence": "none",
            "remindBefore": 15,
            "desc": f"Thêm qua Trợ Lý Trò Chuyện ({'Zalo' if source == 'zalo' else 'Web'})",
            "completed": False,
            "createdAt": int(time.time() * 1000)
        }
        tasks.insert(0, new_task)
        db["tasks"] = tasks
        save_db_fn(db)
        d_disp = datetime.strptime(parsed_task["dueDate"], "%Y-%m-%d").strftime("%d/%m/%Y")
        return {
            "reply": (
                f"Dạ em đã ghi nhận ngay vào lịch làm việc cho anh {owner} rồi ạ! ✅\n"
                f"📌 Công việc: {parsed_task['title']}\n"
                f"⏰ Lịch nhắc: {parsed_task['dueTime']} ngày {d_disp} (nhắc trước 15 phút)\n"
                f"Khi gần đến giờ em sẽ tự động nhắn nhắc anh ngay nhé!"
            ),
            "mutated": True,
            "mode": "action"
        }

    # 2. Xử lý HÀNH ĐỘNG trực tiếp: Đánh dấu hoàn thành việc ('xong 1', 'hoàn thành bảng thiết bị')
    m_done = re.match(r"^(?:xong|hoàn thành|hoan thanh|done)\s+(?:việc\s+|viec\s+)?(.+)$", text, re.I)
    if m_done:
        target_arg = m_done.group(1).strip()
        pending = [t for t in tasks if not t.get("completed")]
        matched = None
        if target_arg.isdigit():
            idx = int(target_arg) - 1
            if 0 <= idx < len(pending):
                matched = pending[idx]
        else:
            for t in pending:
                if target_arg.lower() in (t.get("title") or "").lower():
                    matched = t
                    break
        if matched:
            rec = matched.get("recurrence") or "none"
            if rec == "daily":
                nxt = (datetime.strptime(matched["dueDate"], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
                matched["dueDate"] = nxt
                note_rec = f"(Vì là việc lặp hằng ngày nên em đã đẩy tự động sang ngày {nxt} rồi ạ)"
            elif rec == "weekly":
                nxt = (datetime.strptime(matched["dueDate"], "%Y-%m-%d") + timedelta(days=7)).strftime("%Y-%m-%d")
                matched["dueDate"] = nxt
                note_rec = f"(Đã tự động chuyển sang tuần sau: {nxt})"
            else:
                matched["completed"] = True
                note_rec = ""
            save_db_fn(db)
            return {
                "reply": f"Tuyệt vời quá anh! Em đã đánh dấu hoàn thành việc:\n✅ {matched['title']} {note_rec}",
                "mutated": True,
                "mode": "action"
            }

    # 3. Nếu người dùng có cấu hình Gemini API Key -> Gọi AI thật với đầy đủ ngữ cảnh Tử vi & Lịch làm việc của anh!
    zalo_cfg = db.get("zalo") or {}
    gemini_key = (zalo_cfg.get("geminiApiKey") or os.environ.get("GEMINI_API_KEY") or "").strip()
    today_a = analyze_date_for_profile(now.day, now.month, now.year, profile)
    if gemini_key:
        pending_lines = "\n".join(
            f"- [{t.get('dueDate')} {t.get('dueTime')}] ({t.get('priority')}) {t.get('title')}"
            for t in tasks if not t.get("completed")
        )[:1500]
        sao_han_now = get_year_sao_han_summary(profile, now.year)
        system_ctx = (
            f"Bạn là Trợ lý Cá nhân thân cận, am hiểu sâu sắc Tử Vi – Phong Thủy cổ truyền Việt Nam và Quản trị Công việc. "
            f"Xưng 'em', gọi người dùng là 'anh {owner}', giọng điệu tự nhiên, ấm áp, lễ phép, thực tế như người thật.\n"
            f"THÔNG TIN CHỦ NHÂN: {owner}, giới tính {meta['gender']}, sinh ngày {meta['lunar_str']} ÂL (Dương lịch {meta['solar_str']}), "
            f"tuổi {meta['can_chi']}, bản mệnh {meta['nap_am']} (hành {meta['element']}).\n"
            f"HÔM NAY: {today_a['solar_str']} (Âm lịch: {today_a['lunar_str']}, Ngày {today_a['day_can_chi']}, {today_a['truc']}, "
            f"hợp tuổi {today_a['score']}/100 - {today_a['verdict']}, Giờ Hoàng Đạo: {', '.join(today_a['good_hours'])}).\n"
            f"VẬN HẠN NĂM NAY:\n{sao_han_now}\n"
            f"CÔNG VIỆC ĐANG CẦN LÀM:\n{pending_lines or 'Hiện chưa có việc tồn đọng.'}\n"
            f"Trả lời rõ ràng, có cấu trúc gọn gàng, dưới 1600 ký tự để dễ đọc trên Zalo và điện thoại."
        )
        ai_reply = call_gemini_ai(gemini_key, system_ctx, text, history=history)
        if ai_reply:
            return {"reply": ai_reply, "mutated": False, "mode": "ai"}

    # 4. BỘ NÃO HỘI THOẠI BẢN ĐỊA THÔNG MINH (100% MIỄN PHÍ, KHÔNG CẦN API KEY)
    # 4a. Hỏi xem ngày cụ thể (VD: "ngày 15/12/2026 có tốt không", "đổi ngày 25/12/2026 sang âm lịch")
    m_date_q = re.search(r"(\d{1,2})[/-](\d{1,2})(?:[/-](\d{4}))?", low)
    if m_date_q and any(k in low for k in ["ngày", "ngay", "tốt", "tot", "xấu", "xau", "âm", "am", "xem", "đổi", "doi"]):
        dd, mm, yy = int(m_date_q.group(1)), int(m_date_q.group(2)), int(m_date_q.group(3) or now.year)
        try:
            a = analyze_date_for_profile(dd, mm, yy, profile)
            reply = (
                f"Dạ em vừa tra giúp anh ngày {a['solar_str']} đối chiếu theo đúng tuổi {meta['can_chi']} ({meta['nap_am']}) của anh ạ:\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"🌕 Âm lịch: Ngày {a['lunar_str']}\n"
                f"📜 Can Chi: Ngày {a['day_can_chi']} • {a['truc']} • {'Hoàng Đạo ✨' if a['is_hd'] else 'Hắc Đạo'}\n"
                f"☯️ Đánh giá với tuổi anh: {a['verdict']} ({a['score']}/100 điểm)\n"
                f"• Ngũ hành: {a['elem_rel']}\n"
                f"• Địa chi: {a['chi_rel']}\n"
                f"⏰ Giờ Hoàng Đạo hợp tuổi: {', '.join(a['good_hours'])}\n"
                f"🧭 Hướng tốt: Tài Thần ({a['tai_than']}) | Hỷ Thần ({a['hy_than']})"
            )
            return {"reply": reply, "mutated": False, "mode": "local"}
        except Exception:
            pass

    # 4b. Hỏi Văn khấn / Lễ cúng / Sang cát
    if any(k in low for k in ["văn khấn", "van khan", "bài khấn", "bai khan", "cúng", "cung", "sang cát", "sang cat", "cải táng"]):
        if "thần tài" in low or "than tai" in low:
            tpl = VAN_KHAN["than_tai"]
        elif "sang cát" in low or "sang cat" in low or "cải táng" in low:
            tpl = VAN_KHAN["sang_cat"]
        else:
            tpl = VAN_KHAN["mung1_ram"]
        reply = tpl.format(owner=owner, can_chi=meta["can_chi"], lunar_str=today_a["lunar_str"])
        return {"reply": reply, "mutated": False, "mode": "local"}

    # 4c. Hỏi Tử Vi Trọn Đời / Sao Hạn / Tam Tai / Kim Lâu / Hợp tuổi
    if any(k in low for k in ["tử vi", "tu vi", "trọn đời", "tron doi", "sao hạn", "sao han", "tam tai", "kim lâu", "kim lau", "mệnh", "menh", "hợp tuổi", "hop tuoi"]):
        sao_now = get_year_sao_han_summary(profile, now.year)
        sao_next = get_year_sao_han_summary(profile, now.year + 1)
        reply = (
            f"Dạ em gửi anh tóm tắt Tử Vi Trọn Đời & Vận Hạn theo đúng tuổi thật của anh ({owner}) ạ:\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"☯️ Bản mệnh: Tuổi {meta['can_chi']} ({meta['lunar_str']} ÂL) — Mệnh {meta['nap_am']} (hành {meta['element']}).\n"
            f"🔥 Cốt cách: Tư duy nhanh nhạy, bản lĩnh quyết đoán, trọng chữ tín, có duyên với công việc quản trị, tài chính và đầu tư. Trung vận (33–48 tuổi) là giai đoạn vàng bứt phá công danh & tích lũy tài sản.\n\n"
            f"📅 Vận hạn năm nay:\n{sao_now}\n\n"
            f"📅 Dự báo năm tới:\n{sao_next}\n\n"
            f"💡 Anh có thể mở tab '☯️ Tâm Linh & Tử Vi Trọn Đời' trên phần mềm để đọc trọn vẹn 10 mục luận giải chi tiết nhé!"
        )
        return {"reply": reply, "mutated": False, "mode": "local"}

    # 4d. Hỏi Rằm / Mùng 1 sắp tới
    if any(k in low for k in ["rằm", "ram", "mùng 1", "mung 1", "lễ", "le tet"]):
        found = []
        for i in range(0, 40):
            cur = now + timedelta(days=i)
            l = solar_to_lunar(cur.day, cur.month, cur.year)
            if l["day"] in (1, 15):
                tag = "🌕 Ngày Rằm" if l["day"] == 15 else "🌑 Mùng 1"
                d_lbl = "Hôm nay" if i == 0 else (f"Còn {i} ngày")
                found.append(f"• {tag} tháng {l['month']} ÂL → Dương lịch {cur.strftime('%d/%m/%Y')} ({d_lbl})")
            if len(found) >= 3:
                break
        reply = (
            f"Dạ em tra lịch ngày Rằm & Mùng 1 Âm lịch sắp tới cho anh đây ạ:\n"
            + "\n".join(found)
            + f"\n\n🕯️ Hôm nay đang là ngày {today_a['lunar_str']}. Nếu anh cần bài văn khấn Mùng 1 / Rằm / Thần Tài, cứ nhắn 'văn khấn' cho em nhé!"
        )
        return {"reply": reply, "mutated": False, "mode": "local"}

    # 4e. Hỏi lịch làm việc ngày mai / tuần này
    if any(k in low for k in ["ngày mai", "ngay mai", "tuần này", "tuan nay", "sắp tới", "sap toi"]):
        days_span = 7 if ("tuần" in low or "tuan" in low or "sắp" in low or "sap" in low) else 1
        end_iso = (now + timedelta(days=days_span)).strftime("%Y-%m-%d")
        start_iso = (now + timedelta(days=1)).strftime("%Y-%m-%d") if days_span == 1 else today_iso
        upcoming = [t for t in tasks if not t.get("completed") and start_iso <= (t.get("dueDate") or "") <= end_iso]
        upcoming.sort(key=lambda x: (x.get("dueDate", ""), x.get("dueTime", "")))
        title_lbl = "NGÀY MAI" if days_span == 1 else "7 NGÀY TỚI"
        if not upcoming:
            reply = f"Dạ trong {title_lbl.lower()} hiện anh chưa có lịch công việc nào đến hạn ạ. Anh muốn em thêm lịch mới thì nhắn 'nhắc anh 9h ngày mai ...' nhé!"
        else:
            lines = [f"📅 LỊCH LÀM VIỆC {title_lbl} CỦA ANH ({len(upcoming)} việc):"]
            for i, t in enumerate(upcoming[:10], 1):
                lines.append(f"  {i}. [{t.get('dueDate')} {t.get('dueTime', '08:00')}] {t.get('title')}")
            reply = "\n".join(lines)
        return {"reply": reply, "mutated": False, "mode": "local"}

    # 4f. Hỏi lịch làm việc hôm nay / công việc đang tồn
    if any(k in low for k in ["hôm nay", "hom nay", "việc", "viec", "lịch", "lich", "báo cáo", "bao cao", "kế hoạch", "ke hoach"]):
        pending = [t for t in tasks if not t.get("completed")]
        overdue = [t for t in pending if (t.get("dueDate") or "") < today_iso]
        today_t = [t for t in pending if (t.get("dueDate") or "") == today_iso]
        lines = [
            f"Dạ em báo cáo nhanh ngày hôm nay ({today_a['solar_str']} • Âm lịch {today_a['lunar_str']}) cho anh ạ:",
            f"☯️ Hợp tuổi {meta['can_chi']}: {today_a['score']}/100 ({today_a['verdict']}) | Giờ đẹp: {', '.join(today_a['good_hours'][:3])}",
            "━━━━━━━━━━━━━━━━━━━━"
        ]
        idx_cnt = 1
        if overdue:
            lines.append(f"🚨 Việc quá hạn ({len(overdue)}):")
            for t in overdue[:5]:
                lines.append(f"  {idx_cnt}. {t.get('title')} (Hạn {t.get('dueDate')})")
                idx_cnt += 1
        if today_t:
            lines.append(f"📋 Việc hôm nay ({len(today_t)}):")
            for t in today_t[:8]:
                lines.append(f"  {idx_cnt}. [{t.get('dueTime', '08:00')}] {t.get('title')}")
                idx_cnt += 1
        if not overdue and not today_t:
            lines.append("✅ Hôm nay hiện chưa có việc quá hạn hay gấp ạ!")
        lines.append("\n💡 Anh có thể nhắn 'xong 1' để tích hoàn thành hoặc 'nhắc anh 15h ngày mai ...' để thêm lịch mới ạ!")
        return {"reply": "\n".join(lines), "mutated": False, "mode": "local"}

    # 4g. Chào hỏi / Trò chuyện mở thân thiện
    reply = (
        f"Dạ em chào anh {owner}! Em là Trợ lý riêng về **Lịch Làm Việc & Tử Vi – Tâm Linh** của anh ạ.\n"
        f"Hôm nay là {today_a['solar_str']} (Âm lịch {today_a['lunar_str']}, độ hợp tuổi {meta['can_chi']}: {today_a['score']}/100 — {today_a['verdict']}).\n\n"
        f"Anh cứ trò chuyện tự nhiên với em bất cứ điều gì, ví dụ:\n"
        f"• \"Hôm nay anh có việc gì?\" hoặc \"Lịch tuần này thế nào?\"\n"
        f"• \"Nhắc anh 15h ngày mai gọi chốt bảng thiết bị\" (em tự lưu lịch!)\n"
        f"• \"Xong 1\" (đánh dấu xong việc số 1)\n"
        f"• \"Tử vi trọn đời và sao hạn năm nay của anh thế nào?\"\n"
        f"• \"Xem ngày 15/12/2026 có tốt không?\" hoặc \"Rằm tháng này ngày mấy?\"\n"
        f"• \"Cho anh bài văn khấn Mùng 1 / Thần Tài / Sang cát\""
    )
    return {"reply": reply, "mutated": False, "mode": "local"}
