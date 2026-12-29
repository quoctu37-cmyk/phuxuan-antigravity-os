/**
 * BỘ MÁY LỊCH VẠN NIÊN ÂM DƯƠNG VIỆT NAM (UTC+7) & TƯ VẤN TÂM LINH - PHONG THỦY THEO TUỔI THẬT
 * Chính xác thiên văn (Thuật toán Hồ Ngọc Đức) & Tử vi Can Chi Ngũ Hành Nạp Âm 60 Hoa Giáp
 */

const LunarSpiritualEngine = (() => {
  const PI = Math.PI;
  const CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý'];
  const CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'];
  const CON_GIAP = ['Chuột', 'Trâu', 'Hổ', 'Mèo', 'Rồng', 'Rắn', 'Ngựa', 'Dê', 'Khỉ', 'Gà', 'Chó', 'Lợn'];

  const GIO_CHI_TIME = [
    '23:00 - 01:00', '01:00 - 03:00', '03:00 - 05:00', '05:00 - 07:00',
    '07:00 - 09:00', '09:00 - 11:00', '11:00 - 13:00', '13:00 - 15:00',
    '15:00 - 17:00', '17:00 - 19:00', '19:00 - 21:00', '21:00 - 23:00'
  ];

  // 30 cặp Nạp Âm (60 Hoa Giáp)
  const NAP_AM_LIST = [
    { name: 'Hải Trung Kim', desc: 'Vàng trong biển', element: 'Kim' },
    { name: 'Lư Trung Hỏa', desc: 'Lửa trong lò', element: 'Hỏa' },
    { name: 'Đại Lâm Mộc', desc: 'Gỗ rừng già', element: 'Mộc' },
    { name: 'Lộ Bàng Thổ', desc: 'Đất ven đường', element: 'Thổ' },
    { name: 'Kiếm Phong Kim', desc: 'Vàng mũi kiếm', element: 'Kim' },
    { name: 'Sơn Đầu Hỏa', desc: 'Lửa trên núi', element: 'Hỏa' },
    { name: 'Giản Hạ Thủy', desc: 'Nước dưới khe', element: 'Thủy' },
    { name: 'Thành Đầu Thổ', desc: 'Đất đầu thành', element: 'Thổ' },
    { name: 'Bạch Lạp Kim', desc: 'Vàng chân đèn', element: 'Kim' },
    { name: 'Dương Liễu Mộc', desc: 'Gỗ cây dương', element: 'Mộc' },
    { name: 'Tuyền Trung Thủy', desc: 'Nước trong suối', element: 'Thủy' },
    { name: 'Ốc Thượng Thổ', desc: 'Đất nóc nhà', element: 'Thổ' },
    { name: 'Tích Lịch Hỏa', desc: 'Lửa sấm sét', element: 'Hỏa' },
    { name: 'Tùng Bách Mộc', desc: 'Gỗ tùng bách', element: 'Mộc' },
    { name: 'Trường Lưu Thủy', desc: 'Nước chảy dài', element: 'Thủy' },
    { name: 'Sa Trung Kim', desc: 'Vàng trong cát', element: 'Kim' },
    { name: 'Sơn Hạ Hỏa', desc: 'Lửa dưới núi', element: 'Hỏa' },
    { name: 'Bình Địa Mộc', desc: 'Gỗ đồng bằng', element: 'Mộc' },
    { name: 'Bích Thượng Thổ', desc: 'Đất tò vò / trên vách', element: 'Thổ' },
    { name: 'Kim Bạch Kim', desc: 'Vàng pha bạc', element: 'Kim' },
    { name: 'Phú Đăng Hỏa', desc: 'Lửa đèn to', element: 'Hỏa' },
    { name: 'Thiên Hà Thủy', desc: 'Nước trên trời', element: 'Thủy' },
    { name: 'Đại Trạch Thổ', desc: 'Đất nền nhà / đầm lớn', element: 'Thổ' },
    { name: 'Thoa Xuyến Kim', desc: 'Vàng trang sức', element: 'Kim' },
    { name: 'Tang Đố Mộc', desc: 'Gỗ cây dâu', element: 'Mộc' },
    { name: 'Đại Khê Thủy', desc: 'Nước khe lớn', element: 'Thủy' },
    { name: 'Sa Trung Thổ', desc: 'Đất pha cát', element: 'Thổ' },
    { name: 'Thiên Thượng Hỏa', desc: 'Lửa trên trời', element: 'Hỏa' },
    { name: 'Thạch Lựu Mộc', desc: 'Gỗ cây lựu đá', element: 'Mộc' },
    { name: 'Đại Hải Thủy', desc: 'Nước biển lớn', element: 'Thủy' }
  ];

  // 12 Trực
  const TRUC_LIST = [
    {
      name: 'Kiến', rating: 'Bình',
      good: ['Khởi công nhỏ', 'Lập kế hoạch mới', 'Xuất hành', 'Gặp gỡ đối tác', 'Khảo sát công trình'],
      bad: ['Động thổ lớn', 'Kiện tụng', 'Vay mượn tiền bạc']
    },
    {
      name: 'Trừ', rating: 'Tốt',
      good: ['Giải trừ phiền muộn', 'Dọn dẹp, thanh lý hồ sơ cũ', 'Khám chữa bệnh', 'Cầu an, cúng lễ giải hạn', 'Tất toán công nợ'],
      bad: ['Bổ nhiệm nhân sự mới', 'Ký hợp đồng đầu tư mạo hiểm']
    },
    {
      name: 'Mãn', rating: 'Tốt',
      good: ['Khai trương', 'Ký kết hợp đồng', 'Cầu tài lộc', 'Tổ chức tiệc, họp mặt', 'Thu hồi công nợ, chốt sổ'],
      bad: ['Kiện tụng', 'Nhận chức mới']
    },
    {
      name: 'Bình', rating: 'Bình',
      good: ['Thương lượng, đàm phán ôn hòa', 'Rà soát sổ sách kế toán', 'Sửa chữa, bảo dưỡng máy móc', 'Làm việc thiện'],
      bad: ['Tranh chấp pháp lý', 'Đầu tư lướt sóng rủi ro cao']
    },
    {
      name: 'Định', rating: 'Tốt',
      good: ['Ký kết thỏa thuận dài hạn', 'Lập kế hoạch tài chính', 'Mua sắm tài sản', 'Cầu phúc, cúng lễ', 'Giao dịch bất động sản'],
      bad: ['Thay đổi kế hoạch đột ngột', 'Kiện tụng, đi xa bất ngờ']
    },
    {
      name: 'Chấp', rating: 'Bình',
      good: ['Giữ tiền, tiết kiệm', 'Kiểm kê kho bãi, đo dầu, kiểm soát chi phí', 'Tu sửa nhà cửa', 'Bảo toàn danh mục đầu tư'],
      bad: ['Mở rộng đầu tư dàn trải', 'Cho vay tiền số lượng lớn', 'Xuất hành xa']
    },
    {
      name: 'Phá', rating: 'Xấu',
      good: ['Phá dỡ công trình cũ', 'Chấm dứt hợp đồng không hiệu quả', 'Cắt lỗ dứt khoát', 'Chữa bệnh'],
      bad: ['Khai trương', 'Ký hợp đồng mới', 'Giải ngân lớn', 'Cưới hỏi', 'Mua xe/nhà']
    },
    {
      name: 'Nguy', rating: 'Xấu',
      good: ['Cầu an, tụng kinh, niệm Phật', 'Làm việc nội bộ, cẩn trọng sổ sách', 'Nghỉ ngơi dưỡng sức'],
      bad: ['Mạo hiểm tài chính', 'Đầu tư chứng khoán đòn bẩy cao', 'Leo cao, đi sông nước, đi xa']
    },
    {
      name: 'Thành', rating: 'Đại Cát',
      good: ['Khai trương, mở dự án mới', 'Ký hợp đồng lớn', 'Nghiệm thu, quyết toán', 'Đầu tư tài chính', 'Nhập trạch, cầu tài'],
      bad: ['Kiện tụng, tranh cãi hơn thua']
    },
    {
      name: 'Thu', rating: 'Tốt',
      good: ['Thu hồi công nợ, đòi nợ', 'Chốt lời, tích lũy tài sản', 'Hoàn thiện hồ sơ thanh quyết toán', 'Nộp báo cáo'],
      bad: ['Chi tiêu hoang phí', 'Khởi sự việc quá sức']
    },
    {
      name: 'Khai', rating: 'Đại Cát',
      good: ['Khai trương, khởi công', 'Bắt đầu kế hoạch/dự án mới', 'Ký kết hợp đồng', 'Xuất hành, giao dịch', 'Cầu tài lộc, cúng lễ'],
      bad: ['Chôn cất', 'Tranh chấp tiểu tiết']
    },
    {
      name: 'Bế', rating: 'Xấu',
      good: ['Đóng sổ, tổng kết nội bộ', 'Bảo mật thông tin', 'Tu tâm dưỡng tính', 'Tiết giảm chi phí'],
      bad: ['Khai trương', 'Ký kết dự án mới', 'Giải ngân vốn lớn', 'Xuất hành xa']
    }
  ];

  const TIET_KHI = [
    'Xuân Phân', 'Thanh Minh', 'Cốc Vũ', 'Lập Hạ', 'Tiểu Mãn', 'Mang Chủng',
    'Hạ Chí', 'Tiểu Thử', 'Đại Thử', 'Lập Thu', 'Xử Thử', 'Bạch Lộ',
    'Thu Phân', 'Hàn Lộ', 'Sương Giáng', 'Lập Đông', 'Tiểu Tuyết', 'Đại Tuyết',
    'Đông Chí', 'Tiểu Hàn', 'Đại Hàn', 'Lập Xuân', 'Vũ Thủy', 'Kinh Trập'
  ];

  // Các ngày lễ & tâm linh Âm lịch đầy đủ trong năm
  const LUNAR_FESTIVALS = {
    '1-1': { name: 'Tết Nguyên Đán (Mùng 1 Tết)', isPublicHoliday: true, spiritual: 'Lễ Tổ tiên, xuất hành đầu năm theo hướng Hỷ Thần/Tài Thần, giữ lời nói hòa ái, kiêng vay trả tiền.' },
    '2-1': { name: 'Mùng 2 Tết Nguyên Đán', isPublicHoliday: true, spiritual: 'Chúc Tết họ hàng bên ngoại, cầu bình an, giữ tâm hoan hỷ.' },
    '3-1': { name: 'Mùng 3 Tết (Lễ Hóa Vàng)', isPublicHoliday: true, spiritual: 'Làm lễ tạ gia tiên, hóa vàng mã, chuẩn bị tâm thế khai xuân.' },
    '4-1': { name: 'Mùng 4 Tết (Đón Ông Táo / Khai xuân)', isPublicHoliday: false, spiritual: 'Khởi động kế hoạch năm mới, giữ tâm thế tích cực, gặp gỡ bạn bè.' },
    '9-1': { name: 'Ngày Vía Ngọc Hoàng (Mùng 9 tháng Giêng)', isPublicHoliday: false, spiritual: 'Cúng Vía Trời cầu bình an, mưa thuận gió hòa, gia đạo hưng thịnh.' },
    '10-1': { name: 'Ngày Vía Thần Tài (Mùng 10 tháng Giêng)', isPublicHoliday: false, spiritual: 'Sắm lễ cúng Thần Tài, cầu tài lộc hanh thông, tích lũy lộc đầu năm.' },
    '15-1': { name: 'Tết Nguyên Tiêu (Rằm tháng Giêng)', isPublicHoliday: false, spiritual: 'Cúng Phật và Gia tiên, đi chùa cầu bình an, phóng sinh, làm việc thiện ("Cúng cả năm không bằng Rằm tháng Giêng").' },
    '19-2': { name: 'Ngày Vía Quán Thế Âm Bồ Tát Đản Sinh (19/2 ÂL)', isPublicHoliday: false, spiritual: 'Ăn chay, niệm Phật, khởi tâm từ bi, cầu bình an và tai qua nạn khỏi.' },
    '3-3': { name: 'Tết Hàn Thực (Mùng 3 tháng 3)', isPublicHoliday: false, spiritual: 'Dâng bánh trôi bánh chay cúng Phật và Gia tiên, hướng về cội nguồn.' },
    '10-3': { name: 'Giỗ Tổ Hùng Vương (10/3 Âm lịch)', isPublicHoliday: true, spiritual: 'Tưởng nhớ Quốc Tổ, cầu quốc thái dân an, gia đạo hưng thịnh.' },
    '15-4': { name: 'Đại Lễ Phật Đản (Rằm tháng 4)', isPublicHoliday: false, spiritual: 'Ăn chay, niệm Phật, phóng sinh, giữ tâm thanh tịnh, tránh sát sinh.' },
    '5-5': { name: 'Tết Đoan Ngọ (Mùng 5 tháng 5)', isPublicHoliday: false, spiritual: 'Diệt sâu bọ, dâng lễ hoa quả mùa hạ, thanh lọc cơ thể và không gian sống.' },
    '19-6': { name: 'Ngày Vía Quán Thế Âm Thành Đạo (19/6 ÂL)', isPublicHoliday: false, spiritual: 'Giữ tâm an tịnh, làm việc thiện, cầu trí tuệ sáng suốt trong công việc.' },
    '7-7': { name: 'Lễ Thất Tịch (Mùng 7 tháng 7 ÂL)', isPublicHoliday: false, spiritual: 'Cầu nhân duyên hòa hợp, gia đình êm ấm, gắn kết tình thân.' },
    '15-7': { name: 'Đại Lễ Vu Lan Báo Hiếu & Xá Tội Vong Nhân (Rằm tháng 7)', isPublicHoliday: false, spiritual: 'Báo hiếu cha mẹ, cúng gia tiên, cúng chúng sinh, làm phúc bố thí, kiêng làm việc ác.' },
    '15-8': { name: 'Tết Trung Thu (Rằm tháng 8)', isPublicHoliday: false, spiritual: 'Dâng lễ trông trăng, sum họp gia đình, gắn kết tình thân.' },
    '9-9': { name: 'Tết Trùng Cửu (9/9 Âm lịch)', isPublicHoliday: false, spiritual: 'Mừng thọ người cao tuổi, cầu sức khỏe trường thọ.' },
    '19-9': { name: 'Ngày Vía Quán Thế Âm Xuất Gia (19/9 ÂL)', isPublicHoliday: false, spiritual: 'Hướng tâm thanh tịnh, buông bỏ lo âu, tích đức hành thiện.' },
    '10-10': { name: 'Tết Trùng Thập (Tết Cơm Mới 10/10)', isPublicHoliday: false, spiritual: 'Tạ ơn trời đất và tổ tiên sau mùa vụ, cầu ấm no.' },
    '15-10': { name: 'Tết Hạ Nguyên (Rằm tháng 10)', isPublicHoliday: false, spiritual: 'Dâng lễ cơm mới, cầu giải trừ tai ách, bình an cuối năm.' },
    '23-12': { name: 'Tết Ông Công Ông Táo (23 tháng Chạp)', isPublicHoliday: false, spiritual: 'Bao sái bàn thờ, cúng tiễn Táo Quân chầu trời, phóng sinh cá chép, tổng kết việc năm cũ.' }
  };

  // Các ngày lễ Dương lịch Việt Nam & Quốc tế trong năm
  const SOLAR_HOLIDAYS = {
    '1-1': { name: 'Tết Dương Lịch (Năm Mới)', isPublicHoliday: true, icon: '🎆', note: 'Nghỉ lễ toàn quốc — Chúc mừng năm mới, thiết lập mục tiêu tài chính & công việc năm mới.' },
    '3-2': { name: 'Ngày thành lập Đảng Cộng sản Việt Nam', isPublicHoliday: false, icon: '🇻🇳', note: 'Ngày kỷ niệm lịch sử quan trọng trong năm.' },
    '14-2': { name: 'Lễ Tình Nhân (Valentine)', isPublicHoliday: false, icon: '💝', note: 'Dành sự quan tâm, quà tặng và bữa tối ấm áp cho vợ/người thương.' },
    '27-2': { name: 'Ngày Thầy Thuốc Việt Nam', isPublicHoliday: false, icon: '⚕️', note: 'Gửi lời chúc tốt đẹp đến người thân, bạn bè làm trong ngành Y.' },
    '8-3': { name: 'Ngày Quốc Tế Phụ Nữ (8/3)', isPublicHoliday: false, icon: '💐', note: 'Chuẩn bị hoa/quà chúc mừng mẹ, vợ và đồng nghiệp nữ.' },
    '26-3': { name: 'Ngày thành lập Đoàn TNCS Hồ Chí Minh', isPublicHoliday: false, icon: '🎗️', note: 'Kỷ niệm ngày truyền thống thanh niên Việt Nam.' },
    '30-4': { name: 'Ngày Giải Phóng Miền Nam (30/4)', isPublicHoliday: true, icon: '🇻🇳', note: 'Nghỉ lễ toàn quốc — Lên kế hoạch nghỉ ngơi, du lịch hoặc sum họp gia đình.' },
    '1-5': { name: 'Ngày Quốc Tế Lao Động (1/5)', isPublicHoliday: true, icon: '🎉', note: 'Nghỉ lễ toàn quốc — Tái tạo năng lượng cho công việc.' },
    '19-5': { name: 'Ngày sinh Chủ tịch Hồ Chí Minh', isPublicHoliday: false, icon: '🪷', note: 'Kỷ niệm ngày sinh Bác Hồ kính yêu.' },
    '1-6': { name: 'Ngày Quốc Tế Thiếu Nhi (1/6)', isPublicHoliday: false, icon: '🎈', note: 'Chuẩn bị quà và dành thời gian vui chơi cùng các con/cháu.' },
    '28-6': { name: 'Ngày Gia Đình Việt Nam', isPublicHoliday: false, icon: '🏡', note: 'Dành bữa cơm sum họp đầm ấm bên gia đình thân yêu.' },
    '27-7': { name: 'Ngày Thương Binh - Liệt Sĩ', isPublicHoliday: false, icon: '🕯️', note: 'Tưởng nhớ, tri ân công lao các anh hùng liệt sĩ và gia đình có công.' },
    '19-8': { name: 'Ngày Cách Mạng Tháng Tám Thành Công', isPublicHoliday: false, icon: '🇻🇳', note: 'Kỷ niệm lịch sử trọng đại của dân tộc.' },
    '2-9': { name: 'Lễ Quốc Khánh Việt Nam (2/9)', isPublicHoliday: true, icon: '🇻🇳', note: 'Nghỉ lễ toàn quốc — Sắp xếp tiến độ công trường & lịch nghỉ gia đình.' },
    '13-10': { name: 'Ngày Doanh Nhân Việt Nam', isPublicHoliday: false, icon: '🏆', note: 'Chúc mừng đối tác, lãnh đạo và cộng đồng doanh nhân.' },
    '20-10': { name: 'Ngày Phụ Nữ Việt Nam (20/10)', isPublicHoliday: false, icon: '🌹', note: 'Chuẩn bị hoa, quà và lời chúc ý nghĩa dành tặng vợ, mẹ và đồng nghiệp nữ.' },
    '20-11': { name: 'Ngày Nhà Giáo Việt Nam (20/11)', isPublicHoliday: false, icon: '📚', note: 'Tri ân thầy cô giáo cũ và thầy cô của các con.' },
    '22-12': { name: 'Ngày thành lập Quân đội Nhân dân Việt Nam', isPublicHoliday: false, icon: '⭐', note: 'Chúc mừng bạn bè, người thân đang công tác trong lực lượng vũ trang.' },
    '24-12': { name: 'Đêm Giáng Sinh (Noel)', isPublicHoliday: false, icon: '🎄', note: 'Đêm an lành, ấm áp bên gia đình và bạn bè.' },
    '25-12': { name: 'Lễ Giáng Sinh (Christmas)', isPublicHoliday: false, icon: '🎅', note: 'Chúc mừng Giáng Sinh an lành, tổng kết cuối năm.' }
  };

  function INT(d) {
    return Math.floor(d);
  }

  function jdFromDate(dd, mm, yy) {
    const a = INT((14 - mm) / 12);
    const y = yy + 4800 - a;
    const m = mm + 12 * a - 3;
    let jd = dd + INT((153 * m + 2) / 5) + 365 * y + INT(y / 4) - INT(y / 100) + INT(y / 400) - 32045;
    if (jd < 2299161) {
      jd = dd + INT((153 * m + 2) / 5) + 365 * y + INT(y / 4) - 32083;
    }
    return jd;
  }

  function jdToDate(jd) {
    let a, b, c;
    if (jd > 2299160) {
      a = jd + 32044;
      b = INT((4 * a + 3) / 146097);
      c = a - INT((b * 146097) / 4);
    } else {
      b = 0;
      c = jd + 32082;
    }
    const d = INT((4 * c + 3) / 1461);
    const e = c - INT((1461 * d) / 4);
    const m = INT((5 * e + 2) / 153);
    const day = e - INT((153 * m + 2) / 5) + 1;
    const month = m + 3 - 12 * INT(m / 10);
    const year = b * 100 + d - 4800 + INT(m / 10);
    return { day, month, year };
  }

  function getNewMoonDay(k, timeZone = 7) {
    const T = k / 1236.85;
    const T2 = T * T;
    const T3 = T2 * T;
    const dr = PI / 180;
    let Jd1 = 2415020.75933 + 29.53058868 * k + 0.0001178 * T2 - 0.000000155 * T3;
    Jd1 = Jd1 + 0.00033 * Math.sin((166.56 + 132.87 * T - 0.009173 * T2) * dr);
    const M = 359.2242 + 29.10535608 * k - 0.0000333 * T2 - 0.00000347 * T3;
    const Mpr = 306.0253 + 385.81691806 * k + 0.0107306 * T2 + 0.00001236 * T3;
    const F = 21.2964 + 390.67050646 * k - 0.0016528 * T2 - 0.00000239 * T3;
    let C1 = (0.1734 - 0.000393 * T) * Math.sin(M * dr) + 0.0021 * Math.sin(2 * dr * M);
    C1 = C1 - 0.4068 * Math.sin(Mpr * dr) + 0.0161 * Math.sin(dr * 2 * Mpr);
    C1 = C1 - 0.0004 * Math.sin(dr * 3 * Mpr);
    C1 = C1 + 0.0104 * Math.sin(dr * 2 * F) - 0.0051 * Math.sin(dr * (M + Mpr));
    C1 = C1 - 0.0074 * Math.sin(dr * (M - Mpr)) + 0.0004 * Math.sin(dr * (2 * F + M));
    C1 = C1 - 0.0004 * Math.sin(dr * (2 * F - M)) - 0.0006 * Math.sin(dr * (2 * F + Mpr));
    C1 = C1 + 0.0010 * Math.sin(dr * (2 * F - Mpr)) + 0.0005 * Math.sin(dr * (2 * Mpr + M));
    let deltat;
    if (T < -11) {
      deltat = 0.001 + 0.000839 * T + 0.0002261 * T2 - 0.00000845 * T3 - 0.000000081 * T * T3;
    } else {
      deltat = -0.000278 + 0.000265 * T + 0.000262 * T2;
    }
    const JdNew = Jd1 + C1 - deltat;
    return INT(JdNew + 0.5 + timeZone / 24);
  }

  function getSunLongitude(jdn, timeZone = 7) {
    const T = (jdn - 2451545.5 - timeZone / 24) / 36525;
    const T2 = T * T;
    const dr = PI / 180;
    const M = 357.52910 + 35999.05030 * T - 0.0001559 * T2 - 0.00000048 * T * T2;
    const L0 = 280.46645 + 36000.76983 * T + 0.0003032 * T2;
    let DL = (1.914600 - 0.004817 * T - 0.000014 * T2) * Math.sin(dr * M);
    DL = DL + (0.019993 - 0.000101 * T) * Math.sin(dr * 2 * M) + 0.000290 * Math.sin(dr * 3 * M);
    let L = L0 + DL;
    L = L * dr;
    L = L - PI * 2 * INT(L / (PI * 2));
    return INT((L / PI) * 6);
  }

  function getTietKhiIndex(jdn, timeZone = 7) {
    const T = (jdn - 2451545.5 - timeZone / 24) / 36525;
    const T2 = T * T;
    const dr = PI / 180;
    const M = 357.52910 + 35999.05030 * T - 0.0001559 * T2 - 0.00000048 * T * T2;
    const L0 = 280.46645 + 36000.76983 * T + 0.0003032 * T2;
    let DL = (1.914600 - 0.004817 * T - 0.000014 * T2) * Math.sin(dr * M);
    DL = DL + (0.019993 - 0.000101 * T) * Math.sin(dr * 2 * M) + 0.000290 * Math.sin(dr * 3 * M);
    let L = L0 + DL;
    L = L * dr;
    L = L - PI * 2 * INT(L / (PI * 2));
    return INT((L / PI) * 12);
  }

  function getLunarMonth11(yy, timeZone = 7) {
    const off = jdFromDate(31, 12, yy) - 2415021;
    const k = INT(off / 29.530588853);
    let nm = getNewMoonDay(k, timeZone);
    const sunLong = getSunLongitude(nm, timeZone);
    if (sunLong >= 9) {
      nm = getNewMoonDay(k - 1, timeZone);
    }
    return nm;
  }

  function getLeapMonthOffset(a11, timeZone = 7) {
    const k = INT((a11 - 2415021.076998695) / 29.530588853 + 0.5);
    let last = 0;
    let i = 1;
    let arc = getSunLongitude(getNewMoonDay(k + i, timeZone), timeZone);
    do {
      last = arc;
      i++;
      arc = getSunLongitude(getNewMoonDay(k + i, timeZone), timeZone);
    } while (arc !== last && i < 14);
    return i - 1;
  }

  function convertSolar2Lunar(dd, mm, yy, timeZone = 7) {
    const dayNumber = jdFromDate(dd, mm, yy);
    const k = INT((dayNumber - 2415021.076998695) / 29.530588853);
    let monthStart = getNewMoonDay(k + 1, timeZone);
    if (monthStart > dayNumber) {
      monthStart = getNewMoonDay(k, timeZone);
    }
    let a11 = getLunarMonth11(yy, timeZone);
    let b11 = a11;
    let lunarYear;
    if (a11 >= monthStart) {
      lunarYear = yy;
      a11 = getLunarMonth11(yy - 1, timeZone);
    } else {
      lunarYear = yy + 1;
      b11 = getLunarMonth11(yy + 1, timeZone);
    }
    const lunarDay = dayNumber - monthStart + 1;
    const diff = INT((monthStart - a11) / 29);
    let lunarLeap = 0;
    let lunarMonth = diff + 11;
    if (b11 - a11 > 365) {
      const leapMonthDiff = getLeapMonthOffset(a11, timeZone);
      if (diff >= leapMonthDiff) {
        lunarMonth = diff + 10;
        if (diff === leapMonthDiff) {
          lunarLeap = 1;
        }
      }
    }
    if (lunarMonth > 12) {
      lunarMonth = lunarMonth - 12;
    }
    if (lunarMonth >= 11 && diff < 4) {
      lunarYear -= 1;
    }
    // Tính số ngày của tháng âm lịch hiện tại (29 hoặc 30 ngày)
    const kMonth = INT((monthStart - 2415021.076998695) / 29.530588853 + 0.5);
    const nextMonthStart = getNewMoonDay(kMonth + 1, timeZone);
    const monthLength = nextMonthStart - monthStart;

    return {
      day: lunarDay,
      month: lunarMonth,
      year: lunarYear,
      leap: lunarLeap,
      jd: dayNumber,
      monthLength
    };
  }

  function convertLunar2Solar(lunarDay, lunarMonth, lunarYear, lunarLeap = 0, timeZone = 7) {
    let a11, b11;
    if (lunarMonth < 11) {
      a11 = getLunarMonth11(lunarYear - 1, timeZone);
      b11 = getLunarMonth11(lunarYear, timeZone);
    } else {
      a11 = getLunarMonth11(lunarYear, timeZone);
      b11 = getLunarMonth11(lunarYear + 1, timeZone);
    }
    const k = INT(0.5 + (a11 - 2415021.076998695) / 29.530588853);
    let off = lunarMonth - 11;
    if (off < 0) {
      off += 12;
    }
    if (b11 - a11 > 365) {
      const leapOff = getLeapMonthOffset(a11, timeZone);
      let leapMonth = leapOff - 2;
      if (leapMonth < 0) {
        leapMonth += 12;
      }
      if (lunarLeap !== 0 && lunarMonth !== leapMonth) {
        return { day: 0, month: 0, year: 0 };
      } else if (lunarLeap !== 0 || off >= leapOff) {
        off += 1;
      }
    }
    const monthStart = getNewMoonDay(k + off, timeZone);
    return jdToDate(monthStart + lunarDay - 1);
  }

  // Tìm index 60 Hoa Giáp (0..59) từ Can (0..9) và Chi (0..11)
  function getSexagenaryIndex(canIdx, chiIdx) {
    for (let i = 0; i < 60; i++) {
      if (i % 10 === canIdx && i % 12 === chiIdx) return i;
    }
    return 0;
  }

  function getNapAm(canIdx, chiIdx) {
    const idx60 = getSexagenaryIndex(canIdx, chiIdx);
    const pairIdx = Math.floor(idx60 / 2);
    return NAP_AM_LIST[pairIdx];
  }

  function getCanChiOfDate(dd, mm, yy) {
    const lunar = convertSolar2Lunar(dd, mm, yy);
    const jd = lunar.jd;

    const canYearIdx = (lunar.year + 6) % 10;
    const chiYearIdx = (lunar.year + 8) % 12;

    const canMonthIdx = (lunar.year * 12 + lunar.month + 3) % 10;
    const chiMonthIdx = (lunar.month + 1) % 12;

    const canDayIdx = (jd + 9) % 10;
    const chiDayIdx = (jd + 1) % 12;

    // Can giờ Tý đầu ngày
    const canHourTyIdx = (canDayIdx * 2) % 10;

    return {
      lunar,
      jd,
      year: {
        canIdx: canYearIdx,
        chiIdx: chiYearIdx,
        name: `${CAN[canYearIdx]} ${CHI[chiYearIdx]}`,
        conGiap: CON_GIAP[chiYearIdx],
        napAm: getNapAm(canYearIdx, chiYearIdx)
      },
      month: {
        canIdx: canMonthIdx,
        chiIdx: chiMonthIdx,
        name: `${CAN[canMonthIdx]} ${CHI[chiMonthIdx]}`,
        napAm: getNapAm(canMonthIdx, chiMonthIdx)
      },
      day: {
        canIdx: canDayIdx,
        chiIdx: chiDayIdx,
        name: `${CAN[canDayIdx]} ${CHI[chiDayIdx]}`,
        napAm: getNapAm(canDayIdx, chiDayIdx)
      },
      hourTy: {
        canIdx: canHourTyIdx,
        name: `${CAN[canHourTyIdx]} Tý`
      },
      tietKhi: TIET_KHI[getTietKhiIndex(jd)]
    };
  }

  // Tính Giờ Hoàng Đạo trong ngày theo Địa Chi của Ngày
  function getGioHoangDao(chiDayIdx) {
    // Bảng giờ Hoàng đạo theo Chi ngày
    const patternMap = {
      0: [0, 1, 3, 6, 8, 9],   // Tý, Ngọ -> Tý, Sửu, Mão, Ngọ, Thân, Dậu
      6: [0, 1, 3, 6, 8, 9],
      1: [2, 3, 5, 8, 10, 11], // Sửu, Mùi -> Dần, Mão, Tỵ, Thân, Tuất, Hợi
      7: [2, 3, 5, 8, 10, 11],
      2: [0, 1, 4, 5, 7, 10],  // Dần, Thân -> Tý, Sửu, Thìn, Tỵ, Mùi, Tuất
      8: [0, 1, 4, 5, 7, 10],
      3: [0, 2, 3, 6, 7, 9],   // Mão, Dậu -> Tý, Dần, Mão, Ngọ, Mùi, Dậu
      9: [0, 2, 3, 6, 7, 9],
      4: [2, 4, 5, 8, 9, 11],  // Thìn, Tuất -> Dần, Thìn, Tỵ, Thân, Dậu, Hợi
      10: [2, 4, 5, 8, 9, 11],
      5: [1, 4, 6, 7, 10, 11], // Tỵ, Hợi -> Sửu, Thìn, Ngọ, Mùi, Tuất, Hợi
      11: [1, 4, 6, 7, 10, 11]
    };
    const goodHours = patternMap[chiDayIdx] || [0, 1, 3, 6, 8, 9];
    return goodHours.map((hIdx) => ({
      chiIdx: hIdx,
      chiName: CHI[hIdx],
      timeRange: GIO_CHI_TIME[hIdx]
    }));
  }

  // Tính Ngày Hoàng Đạo / Hắc Đạo theo Tháng Âm lịch và Chi Ngày
  function getDayHoangDaoStatus(lunarMonth, chiDayIdx) {
    // Tháng 1,7 khởi Tý(0); 2,8 khởi Dần(2); 3,9 khởi Thìn(4); 4,10 khởi Ngọ(6); 5,11 khởi Thân(8); 6,12 khởi Tuất(10)
    const startChi = ((lunarMonth - 1) % 6) * 2;
    const offset = (chiDayIdx - startChi + 12) % 12;
    const stars = [
      { name: 'Thanh Long Hoàng Đạo', isHoangDao: true, desc: 'Mọi việc hanh thông, cát tường, thuận lợi cho khởi sự và tài lộc.' },
      { name: 'Minh Đường Hoàng Đạo', isHoangDao: true, desc: 'Quý nhân phù trợ, lợi cho gặp gỡ đối tác, ký kết, trình báo.' },
      { name: 'Thiên Hình Hắc Đạo', isHoangDao: false, desc: 'Tránh tranh chấp pháp lý, nóng nảy, kiện tụng.' },
      { name: 'Chu Tước Hắc Đạo', isHoangDao: false, desc: 'Đề phòng thị phi, lời ăn tiếng nói, rà soát kỹ văn bản giấy tờ.' },
      { name: 'Kim Quỹ Hoàng Đạo', isHoangDao: true, desc: 'Vượng tài lộc, rất tốt cho thu hồi công nợ, giao dịch tài chính, tích lũy.' },
      { name: 'Kim Đường Hoàng Đạo', isHoangDao: true, desc: 'Đại cát, công việc thuận buồm xuôi gió, gia đạo an vui.' },
      { name: 'Bạch Hổ Hắc Đạo', isHoangDao: false, desc: 'Cẩn trọng khi di chuyển, vận hành máy móc, tránh mạo hiểm.' },
      { name: 'Ngọc Đường Hoàng Đạo', isHoangDao: true, desc: 'Tốt cho công danh, học tập, lập kế hoạch, báo cáo cấp trên.' },
      { name: 'Thiên Lao Hắc Đạo', isHoangDao: false, desc: 'Không nên bốc đồng, giữ tâm tĩnh lặng, tránh đầu tư rủi ro.' },
      { name: 'Nguyên Vũ Hắc Đạo', isHoangDao: false, desc: 'Cẩn thận thất thoát tiền bạc, kiểm tra kỹ chứng từ thanh toán.' },
      { name: 'Tư Mệnh Hoàng Đạo', isHoangDao: true, desc: 'Tốt cho cầu phúc, cúng lễ, giải quyết công việc quan trọng.' },
      { name: 'Câu Trận Hắc Đạo', isHoangDao: false, desc: 'Dễ chậm trễ tiến độ, nên dự phòng thêm thời gian cho công việc.' }
    ];
    return stars[offset];
  }

  // Tính Trực của ngày
  function getTrucOfDay(lunarMonth, chiDayIdx) {
    // Tháng 1 khởi Kiến tại Dần (chi=2), Tháng 2 tại Mão (chi=3)...
    const monthChi = (lunarMonth + 1) % 12;
    const trucIdx = (chiDayIdx - monthChi + 12) % 12;
    return TRUC_LIST[trucIdx];
  }

  // Hướng xuất hành (Hỷ Thần & Tài Thần) theo Thiên Can của Ngày
  function getHuongXuatHanh(canDayIdx) {
    // Giáp(0), Ất(1), Bính(2), Đinh(3), Mậu(4), Kỷ(5), Canh(6), Tân(7), Nhâm(8), Quý(9)
    const hyThan = ['Đông Bắc', 'Tây Bắc', 'Tây Nam', 'Chính Nam', 'Đông Nam', 'Đông Bắc', 'Tây Bắc', 'Tây Nam', 'Chính Nam', 'Đông Nam'];
    const taiThan = ['Đông Nam', 'Đông Nam', 'Chính Đông', 'Chính Đông', 'Chính Bắc', 'Chính Nam', 'Tây Nam', 'Tây Nam', 'Chính Tây', 'Tây Bắc'];
    return {
      hyThan: hyThan[canDayIdx],
      taiThan: taiThan[canDayIdx]
    };
  }

  // Tính Cung Phi Bát Trạch theo Năm sinh Âm lịch và Giới tính
  function getCungPhi(lunarBirthYear, gender = 'Nam') {
    let sum = String(lunarBirthYear).split('').reduce((acc, d) => acc + parseInt(d, 10), 0);
    while (sum > 9) {
      sum = String(sum).split('').reduce((acc, d) => acc + parseInt(d, 10), 0);
    }
    let cungNum;
    if (lunarBirthYear < 2000) {
      if (gender === 'Nam') {
        cungNum = 11 - sum;
      } else {
        cungNum = 4 + sum;
      }
    } else {
      if (gender === 'Nam') {
        cungNum = 10 - sum;
      } else {
        cungNum = 5 + sum;
      }
    }
    while (cungNum > 9) cungNum -= 9;
    if (cungNum <= 0) cungNum += 9;

    const mapCung = {
      1: { name: 'Khảm', element: 'Thủy', group: 'Đông Tứ Mệnh', goodDirs: 'Đông Nam (Sinh Khí), Đông (Thiên Y), Nam (Diên Niên), Bắc (Phục Vị)' },
      2: { name: 'Khôn', element: 'Thổ', group: 'Tây Tứ Mệnh', goodDirs: 'Đông Bắc (Sinh Khí), Tây (Thiên Y), Tây Bắc (Diên Niên), Tây Nam (Phục Vị)' },
      3: { name: 'Chấn', element: 'Mộc', group: 'Đông Tứ Mệnh', goodDirs: 'Nam (Sinh Khí), Bắc (Thiên Y), Đông Nam (Diên Niên), Đông (Phục Vị)' },
      4: { name: 'Tốn', element: 'Mộc', group: 'Đông Tứ Mệnh', goodDirs: 'Bắc (Sinh Khí), Nam (Thiên Y), Đông (Diên Niên), Đông Nam (Phục Vị)' },
      5: gender === 'Nam'
        ? { name: 'Khôn', element: 'Thổ', group: 'Tây Tứ Mệnh', goodDirs: 'Đông Bắc (Sinh Khí), Tây (Thiên Y), Tây Bắc (Diên Niên), Tây Nam (Phục Vị)' }
        : { name: 'Cấn', element: 'Thổ', group: 'Tây Tứ Mệnh', goodDirs: 'Tây Nam (Sinh Khí), Tây Bắc (Thiên Y), Tây (Diên Niên), Đông Bắc (Phục Vị)' },
      6: { name: 'Càn', element: 'Kim', group: 'Tây Tứ Mệnh', goodDirs: 'Tây (Sinh Khí), Đông Bắc (Thiên Y), Tây Nam (Diên Niên), Tây Bắc (Phục Vị)' },
      7: { name: 'Đoài', element: 'Kim', group: 'Tây Tứ Mệnh', goodDirs: 'Tây Bắc (Sinh Khí), Tây Nam (Thiên Y), Đông Bắc (Diên Niên), Tây (Phục Vị)' },
      8: { name: 'Cấn', element: 'Thổ', group: 'Tây Tứ Mệnh', goodDirs: 'Tây Nam (Sinh Khí), Tây Bắc (Thiên Y), Tây (Diên Niên), Đông Bắc (Phục Vị)' },
      9: { name: 'Ly', element: 'Hỏa', group: 'Đông Tứ Mệnh', goodDirs: 'Đông (Sinh Khí), Đông Nam (Thiên Y), Bắc (Diên Niên), Nam (Phục Vị)' }
    };
    return mapCung[cungNum] || mapCung[1];
  }

  // Quan hệ Ngũ Hành: Sinh / Khắc
  const SINH_MAP = { 'Kim': 'Thủy', 'Thủy': 'Mộc', 'Mộc': 'Hỏa', 'Hỏa': 'Thổ', 'Thổ': 'Kim' };
  const KHAC_MAP = { 'Kim': 'Mộc', 'Mộc': 'Thổ', 'Thổ': 'Thủy', 'Thủy': 'Hỏa', 'Hỏa': 'Kim' };

  const COLOR_BY_ELEMENT = {
    'Kim': {
      tuongSinh: 'Vàng trầm, Nâu đất (hành Thổ sinh Kim)',
      banMenh: 'Trắng, Bạc, Ghi sáng, Ánh kim',
      kiengKy: 'Đỏ rực, Cam đậm, Hồng (hành Hỏa khắc Kim)'
    },
    'Mộc': {
      tuongSinh: 'Xanh dương, Đen, Xanh than (hành Thủy sinh Mộc)',
      banMenh: 'Xanh lá cây, Xanh ngọc lục bảo',
      kiengKy: 'Trắng ánh kim, Bạc (hành Kim khắc Mộc)'
    },
    'Thủy': {
      tuongSinh: 'Trắng, Bạc, Ghi sáng (hành Kim sinh Thủy)',
      banMenh: 'Xanh dương, Đen, Xanh navy',
      kiengKy: 'Vàng đất, Nâu sẫm (hành Thổ khắc Thủy)'
    },
    'Hỏa': {
      tuongSinh: 'Xanh lá cây, Xanh rêu (hành Mộc sinh Hỏa)',
      banMenh: 'Đỏ, Tím, Cam, Hồng ấm',
      kiengKy: 'Đen, Xanh nước biển đậm (hành Thủy khắc Hỏa)'
    },
    'Thổ': {
      tuongSinh: 'Đỏ, Hồng, Tím, Cam (hành Hỏa sinh Thổ)',
      banMenh: 'Vàng, Nâu đất, Be ấm',
      kiengKy: 'Xanh lá cây đậm (hành Mộc khắc Thổ)'
    }
  };

  function evaluateElementRelation(userElem, dayElem) {
    if (SINH_MAP[dayElem] === userElem) {
      return {
        type: 'Ngày Sinh Bản Mệnh (Đại Cát)',
        scoreDelta: 18,
        badge: 'good',
        advice: `Ngũ hành của ngày (${dayElem}) tương sinh trực tiếp cho bản mệnh của anh (${userElem}). Sinh khí dồi dào, tinh thần minh mẫn, dễ gặp quý nhân hỗ trợ trong công việc và tài chính.`
      };
    }
    if (userElem === dayElem) {
      return {
        type: 'Ngũ Hành Tương Hòa (Cát)',
        scoreDelta: 12,
        badge: 'good',
        advice: `Ngũ hành của ngày (${dayElem}) đồng hành với bản mệnh của anh (${userElem}). Mọi việc diễn ra ổn định, thuận lợi cho hợp tác, bàn bạc kế hoạch và củng cố nội lực.`
      };
    }
    if (SINH_MAP[userElem] === dayElem) {
      return {
        type: 'Bản Mệnh Sinh Ngày (Tiết Khí nhẹ)',
        scoreDelta: 4,
        badge: 'neutral',
        advice: `Bản mệnh của anh (${userElem}) sinh xuất cho ngũ hành ngày (${dayElem}). Công việc vẫn thuận nhưng anh sẽ phải bỏ nhiều tâm sức, chủ động gánh vác nhiều việc hơn; chú ý giữ sức khỏe, tránh ôm đồm quá sức.`
      };
    }
    if (KHAC_MAP[userElem] === dayElem) {
      return {
        type: 'Bản Mệnh Khắc Chế Ngày (Chủ Động Tài Lộc)',
        scoreDelta: 8,
        badge: 'good',
        advice: `Bản mệnh của anh (${userElem}) chế ngự được ngũ hành ngày (${dayElem}). Trong phong thủy mệnh lý, "Ta khắc Ngày" là thế làm chủ hoàn cảnh và cầu tài được tài — thuận lợi cho kiểm soát chi phí, đàm phán và quyết đoán công việc.`
      };
    }
    // dayElem khắc userElem
    return {
      type: 'Ngũ Hành Ngày Khắc Bản Mệnh (Cần Thận Trọng)',
      scoreDelta: -15,
      badge: 'warn',
      advice: `Ngũ hành của ngày (${dayElem}) tương khắc với bản mệnh của anh (${userElem}). Hôm nay không nên nóng vội hay mạo hiểm tài chính; ưu tiên xử lý công việc theo quy trình an toàn, kiểm tra kỹ số liệu và giữ tâm bình tĩnh.`
    };
  }

  function evaluateChiRelation(userChiIdx, dayChiIdx) {
    const u = userChiIdx;
    const d = dayChiIdx;

    // Lục Hợp: Tý-Sửu(0-1), Dần-Hợi(2-11), Mão-Tuất(3-10), Thìn-Dậu(4-9), Tỵ-Thân(5-8), Ngọ-Mùi(6-7)
    const lucHopPairs = [[0, 1], [2, 11], [3, 10], [4, 9], [5, 8], [6, 7]];
    for (const [a, b] of lucHopPairs) {
      if ((u === a && d === b) || (u === b && d === a)) {
        return {
          type: `Lục Hợp (${CHI[u]} - ${CHI[d]})`,
          scoreDelta: 18,
          badge: 'good',
          advice: `Địa chi ngày ${CHI[d]} Lục Hợp với tuổi ${CHI[u]} của anh. Nhân duyên hòa hợp, giao dịch dễ đạt đồng thuận, ký kết hoặc đề xuất thanh toán/kế hoạch dễ được thông qua.`
        };
      }
    }

    // Tam Hợp: Thân-Tý-Thìn (8,0,4), Dần-Ngọ-Tuất (2,6,10), Hợi-Mão-Mùi (11,3,7), Tỵ-Dậu-Sửu (5,9,1)
    const tamHopGroups = [[8, 0, 4], [2, 6, 10], [11, 3, 7], [5, 9, 1]];
    for (const grp of tamHopGroups) {
      if (u !== d && grp.includes(u) && grp.includes(d)) {
        return {
          type: `Tam Hợp Quý Nhân (${CHI[u]} - ${CHI[d]})`,
          scoreDelta: 20,
          badge: 'good',
          advice: `Ngày ${CHI[d]} nằm trong cục Tam Hợp với tuổi ${CHI[u]} của anh. Cát khí hội tụ, rất tốt để triển khai việc quan trọng, kết nối đối tác, chốt kế hoạch tài chính hoặc cầu tài lộc.`
        };
      }
    }

    // Lục Xung: cách nhau 6 vị trí
    if (Math.abs(u - d) === 6) {
      return {
        type: `Lục Xung (${CHI[u]} xung ${CHI[d]})`,
        scoreDelta: -22,
        badge: 'bad',
        advice: `Ngày ${CHI[d]} trực xung (Lục Xung) với tuổi ${CHI[u]} của anh. Tâm lý dễ bị tác động hoặc gặp việc phát sinh trái ý. Hôm nay tuyệt đối tránh tranh cãi, hạn chế ký hợp đồng mới hoặc giải ngân/đầu tư mạo hiểm; đi lại cẩn trọng.`
      };
    }

    // Lục Hại: Tý-Mùi(0-7), Sửu-Ngọ(1-6), Dần-Tỵ(2-5), Mão-Thìn(3-4), Thân-Hợi(8-11), Dậu-Tuất(9-10)
    const lucHaiPairs = [[0, 7], [1, 6], [2, 5], [3, 4], [8, 11], [9, 10]];
    for (const [a, b] of lucHaiPairs) {
      if ((u === a && d === b) || (u === b && d === a)) {
        return {
          type: `Tương Hại (${CHI[u]} - ${CHI[d]})`,
          scoreDelta: -12,
          badge: 'warn',
          advice: `Ngày ${CHI[d]} có thế Tương Hại với tuổi ${CHI[u]} của anh. Cần đề phòng tiểu nhân hoặc hiểu lầm trong giao tiếp; làm việc gì cũng nên có văn bản, chứng từ rõ ràng.`
        };
      }
    }

    return {
      type: `Địa Chi Bình Hòa (${CHI[u]} - ${CHI[d]})`,
      scoreDelta: 6,
      badge: 'neutral',
      advice: `Địa chi ngày ${CHI[d]} bình hòa, không xung khắc với tuổi ${CHI[u]} của anh. Anh hoàn toàn chủ động sắp xếp và thúc đẩy tiến độ các công việc theo kế hoạch.`
    };
  }

  function evaluateCanRelation(userCanIdx, dayCanIdx) {
    // Thiên Can Ngũ Hợp: Giáp-Kỷ(0-5), Ất-Canh(1-6), Bính-Tân(2-7), Đinh-Nhâm(3-8), Mậu-Quý(4-9)
    if (Math.abs(userCanIdx - dayCanIdx) === 5) {
      return {
        type: `Thiên Can Tương Hợp (${CAN[userCanIdx]} hợp ${CAN[dayCanIdx]})`,
        scoreDelta: 12,
        badge: 'good',
        advice: `Thiên can ngày ${CAN[dayCanIdx]} tương hợp với thiên can tuổi ${CAN[userCanIdx]} của anh, giúp tư duy sáng suốt, thuận lợi khi làm việc với cấp trên hoặc cơ quan/đối tác.`
      };
    }
    // Thiên Can Tương Phá/Xung: cách 4 hoặc 6 cùng âm dương
    if (Math.abs(userCanIdx - dayCanIdx) === 6) {
      return {
        type: `Thiên Can Tương Xung (${CAN[userCanIdx]} - ${CAN[dayCanIdx]})`,
        scoreDelta: -8,
        badge: 'warn',
        advice: `Thiên can ngày có sự xung nhẹ với can tuổi, nên tránh quyết định vội vàng khi chưa kiểm chứng đủ thông tin.`
      };
    }
    return {
      type: `Thiên Can Bình Hòa (${CAN[userCanIdx]} - ${CAN[dayCanIdx]})`,
      scoreDelta: 4,
      badge: 'neutral',
      advice: `Thiên can ngày hài hòa với thiên can tuổi của anh.`
    };
  }

  /**
   * Phân tích Hồ sơ Bản mệnh từ thông tin Ngày sinh của người dùng
   */
  function getUserSpiritualProfile(profileInput) {
    const p = profileInput || {};
    const name = p.name || 'Anh Quốc Tú';
    const gender = p.gender || 'Nam';
    const calendarType = p.calendarType || 'solar'; // 'solar' or 'lunar'
    let bDay = parseInt(p.birthDay, 10) || 15;
    let bMonth = parseInt(p.birthMonth, 10) || 8;
    let bYear = parseInt(p.birthYear, 10) || 1985;
    const birthHourChi = p.birthHourChi !== undefined ? parseInt(p.birthHourChi, 10) : -1;

    let solarBirth, lunarBirth;
    if (calendarType === 'lunar') {
      const converted = convertLunar2Solar(bDay, bMonth, bYear, 0);
      solarBirth = converted.year > 0 ? converted : { day: bDay, month: bMonth, year: bYear };
      lunarBirth = convertSolar2Lunar(solarBirth.day, solarBirth.month, solarBirth.year);
    } else {
      solarBirth = { day: bDay, month: bMonth, year: bYear };
      lunarBirth = convertSolar2Lunar(bDay, bMonth, bYear);
    }

    const canYearIdx = (lunarBirth.year + 6) % 10;
    const chiYearIdx = (lunarBirth.year + 8) % 12;
    const napAm = getNapAm(canYearIdx, chiYearIdx);
    const cungPhi = getCungPhi(lunarBirth.year, gender);

    const canMonthIdx = (lunarBirth.year * 12 + lunarBirth.month + 3) % 10;
    const chiMonthIdx = (lunarBirth.month + 1) % 12;
    const canDayIdx = (lunarBirth.jd + 9) % 10;
    const chiDayIdx = (lunarBirth.jd + 1) % 12;

    return {
      name,
      gender,
      calendarType,
      solarBirth,
      lunarBirth,
      canYearIdx,
      chiYearIdx,
      tuoiCanChi: `${CAN[canYearIdx]} ${CHI[chiYearIdx]}`,
      conGiap: CON_GIAP[chiYearIdx],
      monthCanChi: `${CAN[canMonthIdx]} ${CHI[chiMonthIdx]}`,
      dayCanChi: `${CAN[canDayIdx]} ${CHI[chiDayIdx]}`,
      birthHourName: birthHourChi >= 0 ? `Giờ ${CHI[birthHourChi]} (${GIO_CHI_TIME[birthHourChi]})` : 'Chưa chọn giờ sinh',
      napAm,
      cungPhi,
      colors: COLOR_BY_ELEMENT[napAm.element]
    };
  }

  /**
   * Phân tích toàn diện Ngày đang xem theo đúng Tuổi thật của người dùng
   */
  function analyzeDayForUser(dd, mm, yy, profileInput) {
    const user = getUserSpiritualProfile(profileInput);
    const dayInfo = getCanChiOfDate(dd, mm, yy);
    const lunar = dayInfo.lunar;

    const hoangDaoStatus = getDayHoangDaoStatus(lunar.month, dayInfo.day.chiIdx);
    const truc = getTrucOfDay(lunar.month, dayInfo.day.chiIdx);
    const gioHoangDao = getGioHoangDao(dayInfo.day.chiIdx);
    const huong = getHuongXuatHanh(dayInfo.day.canIdx);

    const elemRel = evaluateElementRelation(user.napAm.element, dayInfo.day.napAm.element);
    const chiRel = evaluateChiRelation(user.chiYearIdx, dayInfo.day.chiIdx);
    const canRel = evaluateCanRelation(user.canYearIdx, dayInfo.day.canIdx);

    // Điểm tổng hợp cho riêng tuổi của người dùng (0 - 100)
    let score = 60 + elemRel.scoreDelta + chiRel.scoreDelta + canRel.scoreDelta;
    if (hoangDaoStatus.isHoangDao) score += 8;
    else score -= 6;
    if (truc.rating === 'Đại Cát') score += 8;
    else if (truc.rating === 'Tốt') score += 4;
    else if (truc.rating === 'Xấu') score -= 8;

    score = Math.max(25, Math.min(98, score));

    let overallVerdict = 'Ngày Bình Hòa';
    let verdictClass = 'neutral';
    if (score >= 82) {
      overallVerdict = 'Ngày Đại Cát Với Tuổi Của Anh';
      verdictClass = 'excellent';
    } else if (score >= 68) {
      overallVerdict = 'Ngày Thuận Lợi Với Tuổi Của Anh';
      verdictClass = 'good';
    } else if (score < 52) {
      overallVerdict = 'Ngày Xung / Cần Thận Trọng';
      verdictClass = 'caution';
    }

    // Lọc các giờ Hoàng Đạo hợp nhất với tuổi của người dùng (tránh giờ Lục Xung với tuổi)
    const bestPersonalHours = gioHoangDao.map((g) => {
      const isXungTuoi = Math.abs(g.chiIdx - user.chiYearIdx) === 6;
      return {
        ...g,
        isBestForUser: !isXungTuoi,
        note: isXungTuoi ? 'Giờ Hoàng Đạo nhưng xung nhẹ với tuổi' : 'Giờ đại cát hợp tuổi anh'
      };
    });

    // Kiểm tra ngày Tâm linh Âm lịch đặc biệt (Mùng 1, Ngày Rằm, Ngày 14, Ngày cuối tháng, Lễ Tết)
    const festivalKey = `${lunar.day}-${lunar.month}`;
    const festival = LUNAR_FESTIVALS[festivalKey] || null;
    const spiritualReminders = [];

    if (lunar.day === 1) {
      spiritualReminders.push({
        type: 'Mùng 1 Đầu Tháng Âm Lịch (Ngày Sóc)',
        icon: '🌑',
        highlight: true,
        guidance: `Hôm nay là Mùng 1 tháng ${lunar.month} Âm lịch. Theo tuổi ${user.tuoiCanChi} (${user.napAm.name}), anh nên thắp hương gia tiên/Thần Tài vào khung giờ đẹp sáng sớm (${bestPersonalHours[1]?.timeRange || '05:00 - 07:00'} hoặc ${bestPersonalHours[2]?.timeRange || '07:00 - 09:00'}), giữ tâm thế hoan hỷ, nói lời cát tường, hạn chế xuất tiền cho vay mượn đầu tháng.`
      });
    } else if (lunar.day === 15) {
      spiritualReminders.push({
        type: 'Ngày Rằm 15 Âm Lịch (Ngày Vọng)',
        icon: '🌕',
        highlight: true,
        guidance: `Hôm nay là Rằm tháng ${lunar.month} Âm lịch — ngày trăng tròn hội tụ năng lượng. Anh nên dâng hương hoa quả thanh tịnh cúng Phật và Gia tiên, hướng tâm làm việc thiện, tránh sát sinh hoặc nóng giận để tích phúc lộc cho bản mệnh ${user.napAm.name}.`
      });
    } else if (lunar.day === 14) {
      spiritualReminders.push({
        type: 'Ngày Mai Là Rằm Âm Lịch (15 ÂL)',
        icon: '🕯️',
        highlight: false,
        guidance: `Nhắc trước: Ngày mai là Rằm tháng ${lunar.month} Âm lịch. Hôm nay anh nhớ bao sái bàn thờ, chuẩn bị hương hoa, trái cây tươi để sáng mai thắp hương đúng giờ cát.`
      });
    } else if (lunar.day === lunar.monthLength) {
      spiritualReminders.push({
        type: 'Ngày Mai Là Mùng 1 Đầu Tháng Âm Lịch',
        icon: '🕯️',
        highlight: false,
        guidance: `Nhắc trước: Hôm nay là ngày cuối tháng Âm lịch (${lunar.day}/${lunar.month} ÂL), ngày mai là Mùng 1 đầu tháng mới. Anh chuẩn bị hương hoa, lễ vật và hoàn tất các việc tồn đọng trong tháng.`
      });
    }

    if (festival) {
      spiritualReminders.push({
        type: festival.name,
        icon: '🏮',
        highlight: true,
        guidance: festival.spiritual
      });
    }

    // Gợi ý chuyên biệt theo 3 trụ cột của anh: Công việc/Quản trị - Tài chính/Đầu tư - Tâm linh/Sức khỏe
    let workAdvice = '';
    let financeAdvice = '';
    let spiritualAction = '';

    if (score >= 70) {
      workAdvice = `Ngày rất hợp với tuổi ${user.tuoiCanChi}: Anh nên ưu tiên xử lý các đầu việc quan trọng nhất, ký kết văn bản, nghiệm thu hồ sơ, họp bàn kế hoạch hoặc tháo gỡ các vướng mắc tồn đọng.`;
      financeAdvice = `Khí vận Tài lộc thuận lợi (${elemRel.type}). Thích hợp để thu hồi công nợ, trình duyệt thanh toán, giải ngân theo kế hoạch hoặc tìm kiếm cơ hội đầu tư có chọn lọc. Khi giao dịch quan trọng nên hướng về phía ${huong.taiThan} (hướng Tài Thần).`;
      spiritualAction = `Giữ năng lượng tích cực, mặc trang phục hoặc dùng phụ kiện tông màu ${user.colors.tuongSinh} hoặc ${user.colors.banMenh} để kích hoạt cát khí cho mệnh ${user.napAm.element}.`;
    } else if (score >= 53) {
      workAdvice = `Ngày bình hòa với tuổi ${user.tuoiCanChi}: Thuận lợi cho công tác quản trị thường nhật, rà soát sổ sách kế toán, kiểm soát chi phí vật tư/công trường và đôn đốc tiến độ đội ngũ.`;
      financeAdvice = `Quản lý tài chính theo hướng chắc chắn, ưu tiên đối chiếu số liệu, cân đối dòng tiền. Nếu đầu tư chứng khoán/tài chính nên tuân thủ kỷ luật điểm mua - điểm cắt lỗ, không FOMO.`;
      spiritualAction = `Khởi đầu ngày mới vào giờ Hoàng Đạo hợp tuổi (${bestPersonalHours.find(h => h.isBestForUser)?.chiName || 'Mão'} ${bestPersonalHours.find(h => h.isBestForUser)?.timeRange || '05:00 - 07:00'}), giữ tâm bình ổn, làm việc có thứ tự ưu tiên rõ ràng.`;
    } else {
      workAdvice = `Hôm nay địa chi/ngũ hành ngày có điểm xung khắc với tuổi ${user.tuoiCanChi} (${chiRel.type}). Anh nên làm việc chắc chắn, hạn chế khởi sự dự án lớn hay tranh luận gay gắt; tập trung kiểm tra, hoàn thiện hồ sơ nội bộ.`;
      financeAdvice = `Thận trọng về tiền bạc: Tránh cho vay mượn, hạn chế giải ngân các khoản chưa đủ chứng từ chặt chẽ, tránh dùng đòn bẩy cao hoặc giao dịch mạo hiểm trong ngày hôm nay.`;
      spiritualAction = `Hóa giải xung khắc bằng cách giữ tâm tĩnh, nhẫn nại, sử dụng màu sắc tương sinh bản mệnh (${user.colors.tuongSinh}), tránh màu ${user.colors.kiengKy}. Có thể niệm tâm cầu an hoặc làm một việc thiện nhỏ trong ngày.`;
    }

    // Tổng hợp danh sách Việc nên làm & Kiêng kỵ cá nhân hóa
    const shouldDo = [...truc.good];
    const shouldAvoid = [...truc.bad];

    if (chiRel.scoreDelta > 10) {
      shouldDo.unshift(`Ký kết, thương thảo, gặp gỡ quý nhân (nhờ cát khí ${chiRel.type})`);
    }
    if (chiRel.scoreDelta < -10) {
      shouldAvoid.unshift(`Tránh quyết định nóng vội, tranh chấp hoặc đi xa mạo hiểm (do ${chiRel.type})`);
    }
    if (lunar.day === 1 || lunar.day === 15) {
      shouldDo.unshift('Thắp hương gia tiên, cầu an, ăn chay hoặc khởi tâm thiện lành');
      shouldAvoid.unshift('Tránh nói lời xui rủi, nóng giận, vay mượn đầu tháng/ngày Rằm');
    }

    return {
      solar: { day: dd, month: mm, year: yy },
      lunar,
      dayInfo,
      user,
      hoangDaoStatus,
      truc,
      gioHoangDao: bestPersonalHours,
      huong,
      relations: {
        element: elemRel,
        chi: chiRel,
        can: canRel
      },
      score,
      overallVerdict,
      verdictClass,
      spiritualReminders,
      personalAdvice: {
        work: workAdvice,
        finance: financeAdvice,
        spiritual: spiritualAction
      },
      shouldDo: [...new Set(shouldDo)],
      shouldAvoid: [...new Set(shouldAvoid)]
    };
  }

  /**
   * Tìm danh sách các ngày Mùng 1 và Ngày Rằm (15 ÂL) sắp tới tính từ ngày hiện tại
   */
  function getUpcomingLunarMilestones(fromDate = new Date(), daysAhead = 65) {
    const milestones = [];
    const start = new Date(fromDate.getFullYear(), fromDate.getMonth(), fromDate.getDate());

    for (let i = 0; i <= daysAhead; i++) {
      const cur = new Date(start);
      cur.setDate(start.getDate() + i);
      const dd = cur.getDate();
      const mm = cur.getMonth() + 1;
      const yy = cur.getFullYear();
      const lunar = convertSolar2Lunar(dd, mm, yy);

      if (lunar.day === 1 || lunar.day === 15) {
        const isRam = lunar.day === 15;
        const festKey = `${lunar.day}-${lunar.month}`;
        const fest = LUNAR_FESTIVALS[festKey];
        milestones.push({
          daysLeft: i,
          solarDateStr: `${String(dd).padStart(2, '0')}/${String(mm).padStart(2, '0')}/${yy}`,
          isoDate: `${yy}-${String(mm).padStart(2, '0')}-${String(dd).padStart(2, '0')}`,
          lunarDateStr: `${lunar.day}/${lunar.month}${lunar.leap ? ' (Nhuận)' : ''} Âm lịch`,
          title: fest ? fest.name : (isRam ? `Ngày Rằm Tháng ${lunar.month} Âm Lịch` : `Mùng 1 Tháng ${lunar.month} Âm Lịch`),
          icon: isRam ? '🌕' : '🌑',
          type: isRam ? 'ram' : 'mung1',
          note: fest ? fest.spiritual : (isRam ? 'Chuẩn bị hương hoa, lễ vật cúng Rằm, giữ tâm thanh tịnh.' : 'Thắp hương đầu tháng cầu bình an, tài lộc hanh thông.')
        });
      }
    }
    return milestones;
  }

  /**
   * Tính ngày Dương lịch tiếp theo của một sự kiện/sinh nhật (theo lịch Dương hoặc lịch Âm)
   */
  function getNextOccurrenceOfEvent(eventItem, refDate = new Date()) {
    const today = new Date(refDate.getFullYear(), refDate.getMonth(), refDate.getDate());
    const curYear = today.getFullYear();
    const d = parseInt(eventItem.day, 10);
    const m = parseInt(eventItem.month, 10);
    const origYear = parseInt(eventItem.year, 10) || curYear;

    let targetSolarDate = null;
    let displayLunarStr = '';

    if (eventItem.calendarType === 'lunar') {
      // Tìm trong năm âm lịch hiện tại và năm âm lịch tiếp theo
      const curLunar = convertSolar2Lunar(today.getDate(), today.getMonth() + 1, curYear);
      for (let ly = curLunar.year; ly <= curLunar.year + 2; ly++) {
        let s = convertLunar2Solar(d, m, ly, 0);
        // Nếu ngày 30 âm lịch mà tháng thiếu (29 ngày) thì lấy ngày 29
        if (s.year === 0 && d === 30) {
          s = convertLunar2Solar(29, m, ly, 0);
        }
        if (s.year > 0) {
          const candidate = new Date(s.year, s.month - 1, s.day);
          if (candidate >= today) {
            targetSolarDate = candidate;
            displayLunarStr = `${String(d).padStart(2, '0')}/${String(m).padStart(2, '0')} Âm lịch`;
            break;
          }
        }
      }
    } else {
      for (let sy = curYear; sy <= curYear + 2; sy++) {
        const candidate = new Date(sy, m - 1, d);
        if (candidate >= today) {
          targetSolarDate = candidate;
          const l = convertSolar2Lunar(candidate.getDate(), candidate.getMonth() + 1, candidate.getFullYear());
          displayLunarStr = `${l.day}/${l.month} ÂL`;
          break;
        }
      }
    }

    if (!targetSolarDate) {
      targetSolarDate = today;
    }

    const diffMs = targetSolarDate.getTime() - today.getTime();
    const daysLeft = Math.round(diffMs / (1000 * 60 * 60 * 24));
    const yearsCount = origYear ? (targetSolarDate.getFullYear() - origYear) : null;

    const sDay = targetSolarDate.getDate();
    const sMonth = targetSolarDate.getMonth() + 1;
    const sYear = targetSolarDate.getFullYear();

    return {
      daysLeft,
      yearsCount,
      nextSolarDateStr: `${String(sDay).padStart(2, '0')}/${String(sMonth).padStart(2, '0')}/${sYear}`,
      nextIsoDate: `${sYear}-${String(sMonth).padStart(2, '0')}-${String(sDay).padStart(2, '0')}`,
      displayLunarStr
    };
  }

  /**
   * Lấy các ngày Lễ (Âm lịch & Dương lịch) trùng vào 1 ngày Dương lịch cụ thể
   */
  function getHolidaysOnDate(dd, mm, yy) {
    const res = [];
    const sKey = `${dd}-${mm}`;
    if (SOLAR_HOLIDAYS[sKey]) {
      const h = SOLAR_HOLIDAYS[sKey];
      res.push({
        calendarType: 'solar',
        name: h.name,
        isPublicHoliday: !!h.isPublicHoliday,
        icon: h.icon || '🎉',
        note: h.note
      });
    }
    const lunar = convertSolar2Lunar(dd, mm, yy);
    const lKey = `${lunar.day}-${lunar.month}`;
    if (lunar.leap === 0 && LUNAR_FESTIVALS[lKey]) {
      const f = LUNAR_FESTIVALS[lKey];
      res.push({
        calendarType: 'lunar',
        name: f.name,
        isPublicHoliday: !!f.isPublicHoliday,
        icon: '🏮',
        note: f.spiritual
      });
    } else if (lunar.leap === 0 && lunar.month === 12 && lunar.day === lunar.monthLength) {
      res.push({
        calendarType: 'lunar',
        name: `Lễ Tất Niên & Đêm Giao Thừa (${lunar.day} Tết)`,
        isPublicHoliday: true,
        icon: '🧨',
        note: 'Cúng tất niên, cúng Giao thừa ngoài trời và trong nhà, sum họp đón năm mới an khang.'
      });
    }
    return res;
  }

  /**
   * Lấy toàn bộ danh sách các Ngày Lễ Trong Năm (Cả Âm lịch & Dương lịch) trong 365 ngày tới
   */
  function getYearlyHolidaysList(fromDate = new Date(), daysAhead = 365) {
    const list = [];
    const start = new Date(fromDate.getFullYear(), fromDate.getMonth(), fromDate.getDate());
    for (let i = 0; i <= daysAhead; i++) {
      const cur = new Date(start);
      cur.setDate(start.getDate() + i);
      const dd = cur.getDate();
      const mm = cur.getMonth() + 1;
      const yy = cur.getFullYear();
      const holidays = getHolidaysOnDate(dd, mm, yy);
      if (holidays.length > 0) {
        const lunar = convertSolar2Lunar(dd, mm, yy);
        holidays.forEach((h) => {
          list.push({
            ...h,
            daysLeft: i,
            solarDateStr: `${String(dd).padStart(2, '0')}/${String(mm).padStart(2, '0')}/${yy}`,
            isoDate: `${yy}-${String(mm).padStart(2, '0')}-${String(dd).padStart(2, '0')}`,
            lunarDateStr: `${lunar.day}/${lunar.month}${lunar.leap ? ' (Nhuận)' : ''} ÂL`
          });
        });
      }
    }
    return list;
  }

  /**
   * CÔNG CỤ QUÉT & CHỌN NGÀY ĐẠI CÁT THEO MỤC ĐÍCH & TUỔI THẬT
   */
  const PURPOSE_CONFIG = {
    ky_hop_dong: {
      label: 'Ký Hợp Đồng / Chốt Thương Vụ / Giao Dịch Lớn',
      goodTrucs: ['Thành', 'Khai', 'Mãn', 'Định'],
      avoidTrucs: ['Phá', 'Nguy', 'Bế']
    },
    tai_chinh: {
      label: 'Giải Ngân / Đầu Tư / Thu Hồi Công Nợ / Cầu Tài',
      goodTrucs: ['Thu', 'Mãn', 'Thành', 'Khai', 'Định'],
      avoidTrucs: ['Phá', 'Nguy', 'Bế']
    },
    khoi_cong: {
      label: 'Khởi Công / Động Thổ / Mở Dự Án Mới',
      goodTrucs: ['Khai', 'Thành', 'Kiến', 'Mãn'],
      avoidTrucs: ['Phá', 'Nguy', 'Bế', 'Chấp']
    },
    mua_tai_san: {
      label: 'Mua Xe / Mua Nhà Đất / Giao Dịch Tài Sản Lớn',
      goodTrucs: ['Thành', 'Định', 'Khai', 'Mãn', 'Thu'],
      avoidTrucs: ['Phá', 'Nguy', 'Bế']
    },
    xuat_hanh: {
      label: 'Xuất Hành / Công Tác Xa / Gặp Đối Tác Quan Trọng',
      goodTrucs: ['Khai', 'Kiến', 'Mãn', 'Thành', 'Bình'],
      avoidTrucs: ['Phá', 'Nguy', 'Bế']
    },
    tam_linh: {
      label: 'Cúng Lễ / Nhập Trạch / Sang Cát / Cầu An Gia Đạo',
      goodTrucs: ['Trừ', 'Định', 'Thành', 'Khai', 'Mãn'],
      avoidTrucs: ['Phá', 'Nguy']
    }
  };

  function findBestDaysForPurpose(purpose = 'ky_hop_dong', daysAhead = 45, profileInput = null, fromDate = new Date()) {
    const cfg = PURPOSE_CONFIG[purpose] || PURPOSE_CONFIG.ky_hop_dong;
    const start = new Date(fromDate.getFullYear(), fromDate.getMonth(), fromDate.getDate());
    const candidates = [];

    for (let i = 0; i <= daysAhead; i++) {
      const cur = new Date(start);
      cur.setDate(start.getDate() + i);
      const dd = cur.getDate();
      const mm = cur.getMonth() + 1;
      const yy = cur.getFullYear();

      const analysis = analyzeDayForUser(dd, mm, yy, profileInput);
      // Loại bỏ tuyệt đối ngày Lục Xung hoặc Trực đại kỵ mục đích
      if (analysis.relations.chi.badge === 'bad') continue;
      if (cfg.avoidTrucs.includes(analysis.truc.name)) continue;

      let purposeScore = analysis.score;
      const reasons = [];

      if (cfg.goodTrucs.includes(analysis.truc.name)) {
        purposeScore += 12;
        reasons.push(`Trực ${analysis.truc.name} (${analysis.truc.rating}) rất đắc cách cho việc này`);
      }
      if (analysis.hoangDaoStatus.isHoangDao) {
        purposeScore += 8;
        reasons.push(`Ngày ${analysis.hoangDaoStatus.name}`);
      }
      if (analysis.relations.chi.badge === 'good') {
        purposeScore += 10;
        reasons.push(analysis.relations.chi.type);
      }
      if (analysis.relations.element.badge === 'good') {
        purposeScore += 8;
        reasons.push(analysis.relations.element.type);
      }
      if (analysis.relations.can.badge === 'good') {
        purposeScore += 5;
        reasons.push(analysis.relations.can.type);
      }

      const finalScore = Math.min(99, purposeScore);
      if (finalScore >= 72) {
        const weekdays = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];
        candidates.push({
          isoDate: `${yy}-${String(mm).padStart(2, '0')}-${String(dd).padStart(2, '0')}`,
          solarDateStr: `${String(dd).padStart(2, '0')}/${String(mm).padStart(2, '0')}/${yy}`,
          weekday: weekdays[cur.getDay()],
          daysLeft: i,
          lunarDateStr: `${analysis.lunar.day}/${analysis.lunar.month}${analysis.lunar.leap ? ' (Nhuận)' : ''} ÂL`,
          dayCanChi: `${analysis.dayInfo.day.name} (${analysis.dayInfo.day.napAm.name})`,
          trucName: analysis.truc.name,
          hoangDaoName: analysis.hoangDaoStatus.name,
          score: finalScore,
          reasons,
          huong: analysis.huong,
          bestHours: analysis.gioHoangDao.filter((h) => h.isBestForUser).slice(0, 4)
        });
      }
    }

    return {
      purposeLabel: cfg.label,
      daysAhead,
      results: candidates.sort((a, b) => b.score - a.score || a.daysLeft - b.daysLeft).slice(0, 6)
    };
  }

  /**
   * BỘ MÁY TỬ VI TRỌN ĐỜI 60 HOA GIÁP & SAO HẠN CỬU DIỆU - TAM TAI - KIM LÂU - HOANG ỐC
   */
  const CUU_DIEU_NAM = [
    null,
    { name: 'La Hầu', level: 'Hung tinh (Xấu)', color: '#dc2626', desc: 'Chủ về khẩu thiệt, thị phi, tranh chấp giấy tờ hoặc hao tài nhẹ. Nên cẩn trọng lời ăn tiếng nói, giữ hồ sơ tài chính chặt chẽ, kỵ tháng 1 và tháng 7 Âm lịch.' },
    { name: 'Thổ Tú', level: 'Trung bình', color: '#d97706', desc: 'Chủ về lo âu nội tâm, dễ có trở ngại nhỏ khi xuất hành hoặc gặp tiểu nhân ganh ghét. Giữ tâm tĩnh, làm chắc từng bước sẽ bình an, lưu ý tháng 4 và tháng 8 ÂL.' },
    { name: 'Thủy Diệu', level: 'Cát tinh (Tốt vừa)', color: '#2563eb', desc: 'Chủ về tài lộc, hỷ sự, đi xa có lợi. Tuy nhiên cần tránh đi sông nước mạo hiểm và tránh tranh cãi tháng 4, tháng 8 ÂL.' },
    { name: 'Thái Bạch', level: 'Hung tinh (Hao tài)', color: '#dc2626', desc: 'Chủ về hao tốn tiền bạc ("Thái Bạch quét sạch cửa nhà"), nên phòng tránh đầu tư đòn bẩy rủi ro cao, kiểm soát chặt công nợ và chi phí. Hợp việc tích lũy tài sản cố định hoặc làm việc thiện hóa giải. Lưu ý tháng 2, 5, 8 ÂL.' },
    { name: 'Thái Dương', level: 'Đại Cát Tinh (Rất Tốt)', color: '#10b981', desc: 'An khang thịnh vượng, công danh thăng tiến, làm ăn phát đạt, gặp quý nhân phù trợ. Đặc biệt tốt vào tháng 6 và tháng 10 Âm lịch.' },
    { name: 'Vân Hớn', level: 'Trung bình', color: '#d97706', desc: 'Công việc ở mức ổn định, cần giữ gìn sức khỏe, tránh nóng nảy hay kiện tụng giấy tờ vào tháng 2 và tháng 8 Âm lịch.' },
    { name: 'Kế Đô', level: 'Hung tinh (Xấu)', color: '#dc2626', desc: 'Chủ về áp lực tinh thần, dễ buồn phiền hoặc hao tốn nhẹ; nhưng nếu đi công tác xa hoặc tập trung quản trị nội bộ, làm việc thiện sẽ chuyển hung thành cát. Lưu ý tháng 3, tháng 9 ÂL.' },
    { name: 'Thái Âm', level: 'Đại Cát Tinh (Rất Tốt)', color: '#10b981', desc: 'Vượng tài lộc, đặc biệt tốt cho bất động sản, mua bán đất đai, đầu tư tài chính và hỷ sự gia đạo. Đẹp nhất tháng 9 Âm lịch.' },
    { name: 'Mộc Đức', level: 'Đại Cát Tinh (Rất Tốt)', color: '#10b981', desc: 'Chủ về an vui, hòa hợp, công việc hanh thông, quý nhân nâng đỡ, tài lộc dồi dào. Cát lợi nhất vào tháng 10 và tháng 12 Âm lịch.' }
  ];

  const CUU_DIEU_NU = [
    null,
    CUU_DIEU_NAM[7], // 1 -> Kế Đô
    CUU_DIEU_NAM[6], // 2 -> Vân Hớn
    CUU_DIEU_NAM[9], // 3 -> Mộc Đức
    CUU_DIEU_NAM[8], // 4 -> Thái Âm
    CUU_DIEU_NAM[2], // 5 -> Thổ Tú
    CUU_DIEU_NAM[1], // 6 -> La Hầu
    CUU_DIEU_NAM[5], // 7 -> Thái Dương
    CUU_DIEU_NAM[4], // 8 -> Thái Bạch
    CUU_DIEU_NAM[3]  // 9 -> Thủy Diệu
  ];

  const BAT_HAN_INFO = {
    'Huỳnh Tuyền': 'Cần đặc biệt chú ý sức khỏe, đau đầu, huyết áp và nghỉ ngơi điều độ; tránh đầu tư/bảo lãnh người khác đường sông nước.',
    'Tam Kheo': 'Chú ý xương khớp, tay chân, mắt và giữ tâm bình hòa, tránh nơi đông người chen lấn.',
    'Ngũ Mộ': 'Cẩn thận về tiền bạc, mua bán đồ đạc cần rõ nguồn gốc hóa đơn chứng từ, không cho vay mượn thiếu đảm bảo.',
    'Thiên Tinh': 'Chú ý vấn đề tiêu hóa, ăn uống và kiểm tra kỹ văn bản hợp đồng pháp lý tránh kiện tụng/sai sót.',
    'Toán Tận': 'Đề phòng hao tài đột xuất hoặc tai nạn giao thông, tránh mang quá nhiều tiền mặt hay đầu tư mạo hiểm.',
    'Thiên La': 'Chủ về áp lực tâm lý, lo nghĩ nhiều dẫn đến mất ngủ; nên giữ tinh thần thư thái, chia sẻ với người thân.',
    'Địa Võng': 'Cẩn trọng lời ăn tiếng nói, tránh thị phi nơi công sở và hạn chế đi xa vào ban đêm.',
    'Diêm Vương': 'Chú ý sức khỏe và gia đạo, nhưng với người làm ăn kinh doanh chăm chỉ lại có cơ hội gặp tài lộc nếu biết giữ kỷ luật.'
  };

  function getBatHan(tuoiMu, gender = 'Nam') {
    const namMap = {
      0: 'Huỳnh Tuyền', 1: 'Tam Kheo', 2: 'Ngũ Mộ', 3: 'Thiên Tinh',
      4: 'Toán Tận', 5: 'Thiên La', 6: 'Địa Võng', 7: 'Diêm Vương'
    };
    const nuMap = {
      0: 'Toán Tận', 1: 'Thiên Tinh', 2: 'Ngũ Mộ', 3: 'Tam Kheo',
      4: 'Huỳnh Tuyền', 5: 'Diêm Vương', 6: 'Địa Võng', 7: 'Thiên La'
    };
    const idx = ((tuoiMu - 10) % 8 + 8) % 8;
    const name = gender === 'Nam' ? namMap[idx] : nuMap[idx];
    return { name, desc: BAT_HAN_INFO[name] };
  }

  function evaluateYearFortune(birthLunarYear, gender, targetYear) {
    const tuoiMu = targetYear - birthLunarYear + 1;
    const birthChiIdx = (birthLunarYear + 8) % 12;
    const targetChiIdx = (targetYear + 8) % 12;
    const targetCanIdx = (targetYear + 6) % 10;
    const targetCanChi = `${CAN[targetCanIdx]} ${CHI[targetChiIdx]}`;

    // Cửu Diệu (1..9)
    let rem = tuoiMu % 9;
    if (rem === 0) rem = 9;
    const sao = gender === 'Nam' ? CUU_DIEU_NAM[rem] : CUU_DIEU_NU[rem];
    const han = getBatHan(tuoiMu, gender);

    // Tam Tai theo Tam Hợp
    // Thân-Tý-Thìn(8,0,4) -> Dần-Mão-Thìn(2,3,4)
    // Dần-Ngọ-Tuất(2,6,10) -> Thân-Dậu-Tuất(8,9,10)
    // Hợi-Mão-Mùi(11,3,7) -> Tỵ-Ngọ-Mùi(5,6,7)
    // Tỵ-Dậu-Sửu(5,9,1) -> Hợi-Tý-Sửu(11,0,1)
    let tamTaiYears = [];
    if ([8, 0, 4].includes(birthChiIdx)) tamTaiYears = [2, 3, 4];
    else if ([2, 6, 10].includes(birthChiIdx)) tamTaiYears = [8, 9, 10];
    else if ([11, 3, 7].includes(birthChiIdx)) tamTaiYears = [5, 6, 7];
    else tamTaiYears = [11, 0, 1];
    const tamTaiIdx = tamTaiYears.indexOf(targetChiIdx);
    const tamTai = tamTaiIdx >= 0
      ? { isBad: true, label: `Phạm Tam Tai năm thứ ${tamTaiIdx + 1} (${CHI[targetChiIdx]})`, note: 'Không nên khởi công đại sự mạo hiểm hay đầu tư dàn trải; chú trọng phòng thủ, tích lũy và giữ gìn sức khỏe.' }
      : { isBad: false, label: 'Không phạm Tam Tai (Tốt)', note: 'Khí vận năm ổn định, thuận lợi cho phát triển bền vững.' };

    // Kim Lâu: tuổi mụ chia 9 dư 1 (Thân), 3 (Thê), 6 (Tử), 8 (Lục Súc)
    const klMap = {
      1: 'Phạm Kim Lâu Thân (kỵ bản thân khi làm nhà)',
      3: 'Phạm Kim Lâu Thê (kỵ vợ/chồng khi làm nhà)',
      6: 'Phạm Kim Lâu Tử (kỵ con cái khi làm nhà)',
      8: 'Phạm Kim Lâu Lục Súc (kỵ vật nuôi/kinh doanh khi làm nhà)'
    };
    const kimLau = klMap[tuoiMu % 9]
      ? { isBad: true, label: klMap[tuoiMu % 9] }
      : { isBad: false, label: 'Không phạm Kim Lâu (Tốt)' };

    // Hoang Ốc (6 cung: Nhất Cát, Nhị Nghi, Tam Địa Sát, Tứ Tấn Tài, Ngũ Thọ Tử, Lục Hoang Ốc)
    const hoNames = [
      { name: 'Nhất Cát', isBad: false, desc: 'Làm nhà đại cát, mọi việc hanh thông.' },
      { name: 'Nhị Nghi', isBad: false, desc: 'Làm nhà hưng vượng, giàu có.' },
      { name: 'Tam Địa Sát', isBad: true, desc: 'Phạm Hoang Ốc xấu, dễ ốm đau nếu tự đứng tuổi động thổ.' },
      { name: 'Tứ Tấn Tài', isBad: false, desc: 'Phúc lộc dồi dào, tài lộc tiến tới.' },
      { name: 'Ngũ Thọ Tử', isBad: true, desc: 'Phạm Hoang Ốc đại kỵ, không nên tự đứng tuổi làm nhà.' },
      { name: 'Lục Hoang Ốc', isBad: true, desc: 'Phạm Hoang Ốc xấu, dễ khó thành đạt nếu tự động thổ.' }
    ];
    const tens = Math.floor(tuoiMu / 10);
    const ones = tuoiMu % 10;
    // 10->0(Nhất Cát), 20->1(Nhị Nghi), 30->2, 40->3, 50->4, 60->5, 70->0...
    const startIdx = ((tens - 1) % 6 + 6) % 6;
    const hoIdx = (startIdx + ones) % 6;
    const hoangOc = hoNames[hoIdx];

    return {
      targetYear,
      targetCanChi,
      tuoiMu,
      sao,
      han,
      tamTai,
      kimLau,
      hoangOc
    };
  }

  function getLifetimeHoroscope(profileInput, refYear = new Date().getFullYear()) {
    const sp = getUserSpiritualProfile(profileInput);
    const elem = sp.napAm.element;
    const chiIdx = sp.chiYearIdx;
    const canIdx = sp.canYearIdx;

    // Phân tích đặc trưng 5 hành Nạp Âm
    const ELEMENT_PERSONALITY = {
      'Hỏa': {
        core: 'Người mang mệnh Hỏa (đặc biệt như Lư Trung Hỏa / Sơn Đầu Hỏa / Phú Đăng Hỏa) sở hữu nội lực mạnh mẽ, nhiệt huyết, tư duy nhạy bén, quyết đoán và có tố chất lãnh đạo bẩm sinh. Trong công việc luôn xông xáo, dám nghĩ dám làm, có tầm nhìn chiến lược và trọng chữ tín.',
        strengths: 'Tư duy nhanh nhạy, bản lĩnh vượt khó, khả năng truyền lửa và điều phối tập thể tốt, có duyên với công việc quản trị, tài chính, dự án và đầu tư.',
        improve: 'Đôi khi quá cầu toàn hoặc nóng tính khi công việc chậm tiến độ. Nếu biết rèn thêm chữ "Nhẫn", dùng sự điềm tĩnh của hành Thổ/Mộc để cân bằng ngọn lửa nhiệt huyết thì sự nghiệp càng lên cao bền vững.',
        careerPath: 'Hợp nhất với các vai trò quản lý, tài chính – kế toán quản trị, xây dựng – hạ tầng, bất động sản, đầu tư chứng khoán, kinh doanh thương mại. Tiền vận phải tự lực cánh sinh, nhiều va vấp rèn luyện bản lĩnh; từ 35 tuổi trở đi công danh tài lộc khởi sắc mạnh mẽ, hậu vận an nhàn sung túc.'
      },
      'Kim': {
        core: 'Người mang mệnh Kim có khí chất cương trực, tư duy logic sắc bén, kỷ luật cao và trọng nguyên tắc. Làm việc luôn có kế hoạch rõ ràng, dứt khoát và đáng tin cậy.',
        strengths: 'Khả năng phân tích sắc sảo, quản trị rủi ro tốt, bền bỉ theo đuổi mục tiêu đến cùng và giỏi tích lũy tài sản.',
        improve: 'Cần giữ sự mềm dẻo trong giao tiếp, tránh quá cứng nhắc hoặc tự tạo áp lực lớn cho bản thân.',
        careerPath: 'Rất hợp các ngành tài chính, ngân hàng, kỹ thuật, cơ khí, quản trị doanh nghiệp, pháp lý và đầu tư giá trị. Càng lớn tuổi uy tín và tài sản càng vững chắc.'
      },
      'Mộc': {
        core: 'Người mang mệnh Mộc giàu lòng nhân ái, tư duy sáng tạo, linh hoạt thích nghi và có sức sống bền bỉ như cây xanh vươn mình trước gió.',
        strengths: 'Giỏi kết nối con người, tầm nhìn phát triển dài hạn, biết biến khó khăn thành cơ hội và luôn có quý nhân phù trợ.',
        improve: 'Tránh ôm đồm quá nhiều hướng cùng lúc; tập trung vào 1–2 mũi nhọn cốt lõi sẽ tạo đột phá lớn.',
        careerPath: 'Thuận lợi trong kinh doanh, quản lý dự án, giáo dục, thương mại, nông lâm, bất động sản và đầu tư tăng trưởng.'
      },
      'Thủy': {
        core: 'Người mang mệnh Thủy thông minh, khéo léo, thấu hiểu tâm lý người khác và có khả năng ứng biến tuyệt vời trước mọi biến động.',
        strengths: 'Tư duy chiến lược linh hoạt, giao tiếp thuyết phục, nhạy bén với dòng tiền và cơ hội thị trường.',
        improve: 'Cần giữ sự kiên định, tránh cả nể hoặc suy nghĩ quá nhiều làm chậm quyết định quan trọng.',
        careerPath: 'Đắc địa trong thương mại, tài chính, logistics, đầu tư chứng khoán, ngoại giao và quản trị điều hành.'
      },
      'Thổ': {
        core: 'Người mang mệnh Thổ điềm đạm, chắc chắn, sống tình nghĩa, giàu trách nhiệm và là chỗ dựa vững vàng cho gia đình cũng như tập thể.',
        strengths: 'Bền bỉ, đáng tin cậy, quản lý nguồn lực chặt chẽ và có duyên tích lũy đất đai, tài sản bền vững.',
        improve: 'Nên cởi mở đón nhận công nghệ và cơ hội mới nhanh hơn, tránh quá thận trọng mà bỏ lỡ thời điểm vàng.',
        careerPath: 'Cực hợp bất động sản, xây dựng – hạ tầng, tài chính – kế toán, sản xuất và quản trị tài sản dài hạn.'
      }
    };

    const elemProfile = ELEMENT_PERSONALITY[elem] || ELEMENT_PERSONALITY['Hỏa'];

    // Phân tích mùa sinh theo Tháng Âm lịch
    const m = sp.lunarBirth.month;
    let seasonDesc = '';
    if (m >= 1 && m <= 3) {
      seasonDesc = `Sinh tháng ${m} Âm lịch (Mùa Xuân – vượng hành Mộc). ${elem === 'Hỏa' ? 'Mộc sinh Hỏa — ĐẮC MÙA SINH! Năng lượng bản mệnh được mùa Xuân tiếp sức dồi dào, cả đời hay gặp quý nhân nâng đỡ và có sức bật mạnh mẽ.' : 'Mùa Xuân mang khí sinh sôi, giúp bản mệnh giàu sức sống và có nhiều cơ hội khởi nghiệp mới.'}`;
    } else if (m >= 4 && m <= 6) {
      seasonDesc = `Sinh tháng ${m} Âm lịch (Mùa Hạ – vượng hành Hỏa). Khí thế mạnh mẽ, quyết liệt, làm việc nhiệt tình và có chí lớn.`;
    } else if (m >= 7 && m <= 9) {
      seasonDesc = `Sinh tháng ${m} Âm lịch (Mùa Thu – vượng hành Kim). Tư duy sắc sảo, chín chắn, biết tích lũy và thu hoạch thành quả vững bền.`;
    } else {
      seasonDesc = `Sinh tháng ${m} Âm lịch (Mùa Đông – vượng hành Thủy). Nội tâm sâu sắc, kiên cường, càng trải qua thử thách càng thành công rực rỡ.`;
    }

    // Tính Tuổi Hợp Làm Ăn / Kết Hôn & Tuổi Đại Kỵ theo Tam Hợp / Lục Hợp / Lục Xung
    const tamHopGroups = [[8, 0, 4], [2, 6, 10], [11, 3, 7], [5, 9, 1]];
    const myTamHop = (tamHopGroups.find((g) => g.includes(chiIdx)) || []).filter((c) => c !== chiIdx).map((c) => CHI[c]);
    const lucHopPairs = [[0, 1], [2, 11], [3, 10], [4, 9], [5, 8], [6, 7]];
    let myLucHop = '';
    for (const [a, b] of lucHopPairs) {
      if (a === chiIdx) myLucHop = CHI[b];
      if (b === chiIdx) myLucHop = CHI[a];
    }
    const xungChi = CHI[(chiIdx + 6) % 12];
    const tuHanhXung = [[0, 6, 3, 9], [2, 8, 5, 11], [4, 10, 1, 7]];
    const myKy = (tuHanhXung.find((g) => g.includes(chiIdx)) || []).filter((c) => c !== chiIdx).map((c) => CHI[c]);

    // Con số may mắn theo hành Bản Mệnh
    const LUCKY_NUMS = {
      'Kim': '6, 7 (Hành Kim) và 2, 5, 8 (Hành Thổ tương sinh)',
      'Mộc': '3, 4 (Hành Mộc) và 0, 1 (Hành Thủy tương sinh)',
      'Thủy': '0, 1 (Hành Thủy) và 6, 7 (Hành Kim tương sinh)',
      'Hỏa': '9 (Hành Hỏa) và 3, 4 (Hành Mộc tương sinh)',
      'Thổ': '2, 5, 8 (Hành Thổ) và 9 (Hành Hỏa tương sinh)'
    };

    // Các mốc đại vận cuộc đời
    const stages = [
      {
        period: 'Tiền vận (20 – 32 tuổi): Rèn Luyện & Khẳng Định Bản Lĩnh',
        desc: `Giai đoạn tích lũy kinh nghiệm chuyên môn, trải qua nhiều thử thách thực tế để tôi luyện ý chí. Tuy có những lúc vất vả, tài lộc tụ rồi lại tán nhưng chính nền tảng này tạo nên uy tín vững chắc về sau.`
      },
      {
        period: 'Trung vận (33 – 48 tuổi): Giai Đoạn Vàng Bứt Phá Công Danh & Tài Lộc',
        desc: `Bản mệnh ${sp.tuoiCanChi} (${sp.napAm.name}) bước vào chu kỳ chín muồi cả về năng lực quản trị lẫn nhân mạch quý nhân. Từ tuổi 38–45 có nhiều cơ hội nắm trọng trách lớn, mở rộng tài sản tích lũy và đầu tư sinh lời nếu giữ vững kỷ luật tài chính.`
      },
      {
        period: 'Hậu vận (Từ 49 tuổi trở đi): Vững Vàng Gia Đạo – An Khang Thịnh Vượng',
        desc: `Càng về hậu vận càng đắc phúc lộc nhờ biết tích đức và chăm lo gia đình. Con cái trưởng thành hiếu thảo, tài chính ổn định, tinh thần an yên và được mọi người kính trọng.`
      }
    ];

    // Vận hạn 4 năm liên tiếp từ năm hiện tại
    const yearlyForecasts = [0, 1, 2, 3].map((offset) =>
      evaluateYearFortune(sp.lunarBirth.year, sp.gender, refYear + offset)
    );

    const bestDailyDeparture = sp.napAm.element === 'Hỏa'
      ? 'Ngày chẵn, giờ lẻ và các khung giờ Mão (05-07h), Ngọ (11-13h), Mùi (13-15h), Tuất (19-21h)'
      : 'Các khung giờ Hoàng Đạo hợp hành bản mệnh và tránh giờ trực xung tuổi ' + xungChi;

    return {
      profile: sp,
      overview: `${sp.name} (${sp.gender} mạng) tuổi ${sp.tuoiCanChi} (${sp.lunarBirth.year} ÂL), mang bản mệnh ${sp.napAm.name} (${sp.napAm.desc} – Hành ${elem}), thuộc Cung Phi ${sp.cungPhi.name} (${sp.cungPhi.group}). ${elemProfile.core}`,
      seasonDesc,
      strengths: elemProfile.strengths,
      improve: elemProfile.improve,
      careerPath: elemProfile.careerPath,
      familyLove: `Người tuổi ${sp.tuoiCanChi} sống rất trọng tình cảm gia đình, có trách nhiệm cao với vợ con và cha mẹ. Để gia đạo luôn êm ấm, anh nên cân bằng giữa áp lực công việc với thời gian trò chuyện, chia sẻ cùng người bạn đời; nhớ kỹ các ngày kỷ niệm, sinh nhật người thân sẽ càng gia tăng hòa khí sinh tài.`,
      compatibility: {
        tamHop: myTamHop.join(', '),
        lucHop: myLucHop,
        tuoiHopLamAn: `Rất hợp kết hợp làm ăn, đầu tư với người tuổi ${myTamHop.join(', ')}, ${myLucHop} và người mang mệnh tương sinh (${Object.keys(SINH_MAP).find(k => SINH_MAP[k] === elem)} hoặc ${SINH_MAP[elem]}).`,
        tuoiKy: `Cần cẩn trọng, rõ ràng hợp đồng khi hợp tác với tuổi trực xung ${xungChi} (nhóm Tứ Hành Xung: ${myKy.join(', ')}).`
      },
      luckyNumbers: LUCKY_NUMS[elem] || '3, 4, 9',
      bestDailyDeparture,
      stages,
      yearlyForecasts,
      goldenAdvice: `Gốc rễ bền vững nhất của mệnh ${sp.napAm.name} là "Tâm Tĩnh Sinh Trí – Đức Dày Tải Lộc". Duy trì thói quen kỷ luật tài chính, kiểm soát rủi ro chặt chẽ, giữ chữ tín với đối tác, hiếu kính gia tiên vào ngày Rằm/Mùng 1 và tích cực giúp đỡ người xung quanh thì mọi hạn xấu đều tự hóa nhẹ, phúc lộc trường tồn.`
    };
  }

  return {
    CAN,
    CHI,
    CON_GIAP,
    GIO_CHI_TIME,
    PURPOSE_CONFIG,
    convertSolar2Lunar,
    convertLunar2Solar,
    getCanChiOfDate,
    getUserSpiritualProfile,
    analyzeDayForUser,
    getUpcomingLunarMilestones,
    getNextOccurrenceOfEvent,
    getHolidaysOnDate,
    getYearlyHolidaysList,
    findBestDaysForPurpose,
    evaluateYearFortune,
    getLifetimeHoroscope
  };
})();
