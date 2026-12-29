/**
 * LOGIC ỨNG DỤNG QUẢN LÝ CÔNG VIỆC, LỊCH KẾ HOẠCH ÂM DƯƠNG, SỰ KIỆN & TÂM LINH THEO TUỔI THẬT
 */

const App = (() => {
  const STORAGE_KEY = 'QUOC_TU_SMART_ASSISTANT_DB_V1';

  let state = {
    profile: {
      name: 'Anh Quốc Tú',
      gender: 'Nam',
      calendarType: 'solar',
      birthDay: 15,
      birthMonth: 8,
      birthYear: 1985,
      birthHourChi: 4 // Giờ Thìn (07:00 - 09:00)
    },
    zalo: {
      enabled: false,
      botToken: '',
      chatId: '',
      geminiApiKey: '',
      dailyBriefEnabled: true,
      dailyBriefTime: '07:00',
      taskAlertEnabled: true
    },
    tasks: [],
    events: [],
    notes: [],
    chatHistory: [],
    ui: {
      activeTab: 'dashboard',
      taskCategory: 'all',
      noteCategory: 'all',
      holidayFilter: 'all',
      calViewMode: 'month', // 'month' | 'week' | 'day'
      calCursorDate: new Date(),
      selectedDateStr: formatIsoDate(new Date()),
      activeAlarmTaskId: null
    },
    firedAlarms: {}
  };

  let audioCtx = null;
  let alarmInterval = null;

  function formatIsoDate(dateObj) {
    const y = dateObj.getFullYear();
    const m = String(dateObj.getMonth() + 1).padStart(2, '0');
    const d = String(dateObj.getDate()).padStart(2, '0');
    return `${y}-${m}-${d}`;
  }

  function parseIsoDate(isoStr) {
    if (!isoStr) return new Date();
    const [y, m, d] = isoStr.split('-').map(Number);
    return new Date(y, m - 1, d);
  }

  function formatDisplayDate(isoStr) {
    if (!isoStr) return '';
    const [y, m, d] = isoStr.split('-');
    return `${d}/${m}/${y}`;
  }

  function getDefaultSeedData() {
    const today = new Date();
    const todayIso = formatIsoDate(today);

    const tomorrow = new Date(today);
    tomorrow.setDate(today.getDate() + 1);
    const tomorrowIso = formatIsoDate(tomorrow);

    // Tìm ngày 25 gần nhất
    let day25 = new Date(today.getFullYear(), today.getMonth(), 25);
    if (day25 < today) {
      day25 = new Date(today.getFullYear(), today.getMonth() + 1, 25);
    }
    const day25Iso = formatIsoDate(day25);

    return {
      profile: {
        name: 'Anh Quốc Tú',
        gender: 'Nam',
        calendarType: 'solar',
        birthDay: 15,
        birthMonth: 8,
        birthYear: 1985,
        birthHourChi: 4
      },
      tasks: [
        {
          id: 't_seed_1',
          title: 'Kiểm tra kế hoạch dòng tiền & duyệt hồ sơ thanh toán/tạm ứng trong ngày',
          category: 'Tài chính - Kế toán',
          priority: 'urgent',
          dueDate: todayIso,
          dueTime: '08:30',
          recurrence: 'daily',
          remindBefore: 15,
          desc: 'Rà soát định mức thẩm quyền thanh toán (50% - 75% - 100%), kiểm tra chứng từ gốc và công nợ nội bộ TK 136/336.',
          completed: false,
          createdAt: Date.now()
        },
        {
          id: 't_seed_2',
          title: 'Đo dầu tồn kho ngày 25 & chốt chi phí nhiên liệu, vật tư máy thi công',
          category: 'Công trường - Dự án',
          priority: 'urgent',
          dueDate: day25Iso,
          dueTime: '09:00',
          recurrence: 'monthly_solar',
          remindBefore: 60,
          desc: 'Lập biên bản đo dầu tồn thực tế tại công trường ngày 25 hàng tháng, đối chiếu định mức tiêu hao nhiên liệu & giờ máy hoạt động.',
          completed: false,
          createdAt: Date.now()
        },
        {
          id: 't_seed_3',
          title: 'Phân tích danh mục cổ phiếu cơ sở & kịch bản phái sinh VN30F1M',
          category: 'Đầu tư - Chứng khoán',
          priority: 'high',
          dueDate: todayIso,
          dueTime: '14:15',
          recurrence: 'daily',
          remindBefore: 15,
          desc: 'Quan sát dòng tiền VSA/Wyckoff, kiểm tra ngưỡng hỗ trợ/kháng cự, Basis & OI trước phiên ATC.',
          completed: false,
          createdAt: Date.now()
        },
        {
          id: 't_seed_4',
          title: 'Rà soát bảng tập hợp chi phí giá thành (TK 621, 622, 623, 627 -> 154)',
          category: 'Tài chính - Kế toán',
          priority: 'high',
          dueDate: tomorrowIso,
          dueTime: '10:00',
          recurrence: 'weekly',
          remindBefore: 60,
          desc: 'Đối chiếu số liệu tổng ngang - dọc, kiểm tra chi phí trích trước TK 335 và phân bổ giá vốn dự án.',
          completed: false,
          createdAt: Date.now()
        },
        {
          id: 't_seed_5',
          title: 'Sắm lễ hương hoa, trái cây tươi cúng ngày Rằm / Mùng 1 Âm lịch',
          category: 'Tâm linh & Lễ tiết',
          priority: 'normal',
          dueDate: tomorrowIso,
          dueTime: '07:00',
          recurrence: 'monthly_lunar',
          remindBefore: 1440,
          desc: 'Bao sái bàn thờ sạch sẽ, chuẩn bị hoa tươi, nước sạch, thắp hương vào giờ Hoàng Đạo hợp tuổi.',
          completed: false,
          createdAt: Date.now()
        }
      ],
      events: [
        {
          id: 'e_seed_1',
          title: 'Sinh nhật của Anh Quốc Tú',
          type: 'birthday',
          calendarType: 'solar',
          day: 15,
          month: 8,
          year: 1985,
          remindDays: 3,
          note: 'Ngày sinh nhật bản thân - Dành thời gian bên gia đình, tổng kết mục tiêu năm mới.'
        },
        {
          id: 'e_seed_2',
          title: 'Sinh nhật Bạn thân (Anh Minh)',
          type: 'birthday',
          calendarType: 'solar',
          day: ((today.getDate() + 4) % 28) + 1,
          month: today.getMonth() + 1,
          year: 1985,
          remindDays: 3,
          note: 'Nhắn tin/gọi điện chúc mừng buổi sáng và hẹn gặp mặt cuối tuần.'
        },
        {
          id: 'e_seed_3',
          title: 'Ngày Giỗ Gia Tiên (Tính theo Âm lịch)',
          type: 'memorial',
          calendarType: 'lunar',
          day: 18,
          month: 10,
          year: 2000,
          remindDays: 7,
          note: 'Nhắc trước 7 ngày để chuẩn bị lễ vật và sắp xếp lịch công tác về sum họp gia đình.'
        }
      ]
    };
  }

  async function loadData() {
    let loaded = null;
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        loaded = JSON.parse(raw);
      }
    } catch (e) {
      console.warn('LocalStorage read error:', e);
    }

    // Thử đồng bộ từ Server nội bộ nếu đang chạy qua server.py
    try {
      const res = await fetch('/api/data', { cache: 'no-store' });
      if (res.ok) {
        const serverData = await res.json();
        if (serverData && (serverData.tasks?.length || serverData.events?.length)) {
          loaded = serverData;
          localStorage.setItem(STORAGE_KEY, JSON.stringify(loaded));
        }
      }
    } catch (err) {
      // Chế độ offline hoặc mở trực tiếp
    }

    if (!loaded || (!loaded.tasks?.length && !loaded.events?.length)) {
      loaded = getDefaultSeedData();
      state.profile = loaded.profile;
      state.tasks = loaded.tasks;
      state.events = loaded.events;
      if (loaded.zalo) state.zalo = { ...state.zalo, ...loaded.zalo };
      state.notes = loaded.notes || getDefaultSeedNotes();
      await saveData();
    } else {
      state.profile = loaded.profile || getDefaultSeedData().profile;
      state.tasks = loaded.tasks || [];
      state.events = loaded.events || [];
      state.notes = Array.isArray(loaded.notes) ? loaded.notes : getDefaultSeedNotes();
      if (loaded.zalo) state.zalo = { ...state.zalo, ...loaded.zalo };
    }
  }

  function getDefaultSeedNotes() {
    return [
      {
        id: 'note_seed_1',
        title: 'Nguyên tắc kiểm soát chi phí & chứng từ công trường',
        category: 'Tài chính - Kế toán',
        pinned: true,
        content: '• Tách rõ giá trị Thực tế (chưa thuế) và Hóa đơn GTGT (8%/10%).\n• Chốt đo dầu tồn kho ngày 25 hàng tháng.\n• Lưu ý ngưỡng đại tu máy thi công (>= 4.000 giờ hoặc >= 150 triệu đồng).',
        updatedAt: Date.now()
      },
      {
        id: 'note_seed_2',
        title: 'Checklist theo dõi đầu tư cổ phiếu & phái sinh VN30F1M',
        category: 'Đầu tư - Chứng khoán',
        pinned: false,
        content: '• Kiểm tra dòng tiền VSA/Wyckoff trước khi giải ngân.\n• Tuân thủ điểm cắt lỗ kỷ luật, không trung bình giá xuống.\n• Theo dõi Basis và hợp đồng mở OI trước phiên ATC.',
        updatedAt: Date.now() - 3600000
      }
    ];
  }

  function buildTodaySpiritualBriefSnippet() {
    const now = new Date();
    const a = LunarSpiritualEngine.analyzeDayForUser(now.getDate(), now.getMonth() + 1, now.getFullYear(), state.profile);
    const bestHours = a.gioHoangDao
      .filter((h) => h.isBestForUser)
      .slice(0, 4)
      .map((h) => `${h.chiName} (${h.timeRange})`)
      .join(', ');
    let specialLine = '';
    if (a.spiritualReminders.length > 0) {
      specialLine = `\n🏮 LƯU Ý TÂM LINH: ${a.spiritualReminders[0].type} — ${a.spiritualReminders[0].guidance}`;
    }
    return (
      `🌕 Âm lịch: Ngày ${a.lunar.day}/${a.lunar.month} năm ${a.dayInfo.year.name} (Ngày ${a.dayInfo.day.name} - Trực ${a.truc.name})\n` +
      `☯️ Tuổi ${a.user.tuoiCanChi} (${a.user.napAm.name}): ${a.overallVerdict} (${a.score}/100 điểm)\n` +
      `⏰ Giờ Hoàng Đạo hợp tuổi: ${bestHours}\n` +
      `🧭 Hướng Tài Thần: ${a.huong.taiThan} | Hỷ Thần: ${a.huong.hyThan}\n` +
      `💡 Việc nên ưu tiên: ${a.personalAdvice.work}` +
      specialLine
    );
  }

  async function saveData() {
    const payload = {
      profile: state.profile,
      zalo: state.zalo,
      tasks: state.tasks,
      events: state.events,
      notes: state.notes,
      dailySpiritualSummary: buildTodaySpiritualBriefSnippet(),
      updatedAt: Date.now()
    };
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
    } catch (e) {
      console.warn('LocalStorage save error:', e);
    }

    try {
      await fetch('/api/data', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
    } catch (err) {
      // Offline mode OK
    }
  }

  function init() {
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('./sw.js').catch(() => {});
    }

    loadData().then(() => {
      const todayIso = formatIsoDate(new Date());
      state.ui.selectedDateStr = todayIso;
      const lookupInput = document.getElementById('spiritualLookupDate');
      if (lookupInput) lookupInput.value = todayIso;

      renderAll();
      startReminderMonitor();
    });
  }

  function renderAll() {
    renderProfileHeader();
    renderDashboardTab();
    renderTasksTab();
    renderNotesTab();
    renderCalendarTab();
    renderEventsTab();
    renderSpiritualTab();
    renderChatTab();
    updateNavBadges();
  }

  function renderProfileHeader() {
    const sp = LunarSpiritualEngine.getUserSpiritualProfile(state.profile);
    const sbName = document.getElementById('sidebarProfileName');
    const sbMeta = document.getElementById('sidebarProfileMeta');
    const topBtn = document.getElementById('topProfileBtnLabel');

    if (sbName) sbName.textContent = sp.name;
    if (sbMeta) sbMeta.textContent = `Tuổi ${sp.tuoiCanChi} (${sp.lunarBirth.year}) • ${sp.napAm.name}`;
    if (topBtn) topBtn.textContent = `Tuổi thật: ${sp.tuoiCanChi} (${sp.napAm.element})`;

    const topZaloLabel = document.getElementById('topZaloBtnLabel');
    if (topZaloLabel) {
      if (state.zalo?.enabled && state.zalo?.botToken && state.zalo?.chatId) {
        topZaloLabel.textContent = `Zalo: Đã bật (${state.zalo.dailyBriefTime || '07:00'})`;
      } else {
        topZaloLabel.textContent = 'Kết nối Zalo';
      }
    }
  }

  function updateNavBadges() {
    const pendingTasks = state.tasks.filter((t) => !t.completed).length;
    const navTaskBadge = document.getElementById('navTaskBadge');
    if (navTaskBadge) navTaskBadge.textContent = pendingTasks;

    const navNoteBadge = document.getElementById('navNoteBadge');
    if (navNoteBadge) navNoteBadge.textContent = (state.notes || []).length;

    const upcomingEvents = state.events.filter((e) => {
      const occ = LunarSpiritualEngine.getNextOccurrenceOfEvent(e);
      return occ.daysLeft <= 14;
    }).length;
    const navEventBadge = document.getElementById('navEventBadge');
    if (navEventBadge) navEventBadge.textContent = upcomingEvents;
  }

  // ==================== TAB 1: DASHBOARD ====================
  function renderDashboardTab() {
    const now = new Date();
    const dd = now.getDate();
    const mm = now.getMonth() + 1;
    const yy = now.getFullYear();
    const todayIso = formatIsoDate(now);

    const analysis = LunarSpiritualEngine.analyzeDayForUser(dd, mm, yy, state.profile);
    const weekdays = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];
    const wName = weekdays[now.getDay()];

    const heroEl = document.getElementById('heroTodayBanner');
    if (heroEl) {
      const bestHoursStr = analysis.gioHoangDao
        .filter((h) => h.isBestForUser)
        .slice(0, 4)
        .map((h) => `${h.chiName} (${h.timeRange})`)
        .join(' • ');

      heroEl.innerHTML = `
        <div class="hero-date-box">
          <div>
            <div class="hero-solar-label">☀️ HÔM NAY • ${wName}</div>
            <div class="hero-solar-big">Ngày ${String(dd).padStart(2, '0')}/${String(mm).padStart(2, '0')}/${yy}</div>
            <div class="hero-lunar-pill">
              🌕 Âm lịch: Ngày ${analysis.lunar.day} tháng ${analysis.lunar.month}${analysis.lunar.leap ? ' (Nhuận)' : ''} năm ${analysis.dayInfo.year.name}
            </div>
          </div>
          <div class="hero-canchi-details">
            <div>• <strong>Ngày:</strong> ${analysis.dayInfo.day.name} (${analysis.dayInfo.day.napAm.name})</div>
            <div>• <strong>Tháng:</strong> ${analysis.dayInfo.month.name} • <strong>Tiết khí:</strong> ${analysis.dayInfo.tietKhi}</div>
            <div>• <strong>Trực:</strong> Trực ${analysis.truc.name} (${analysis.truc.rating}) • <strong>Sao:</strong> ${analysis.hoangDaoStatus.name}</div>
          </div>
        </div>

        <div class="hero-spiritual-box">
          <div class="hero-verdict-row">
            <div>
              <span class="verdict-badge ${analysis.verdictClass}">☯️ ${analysis.overallVerdict}</span>
              <span style="font-size:12px;color:#cbd5e1;margin-left:6px;">
                (Bản mệnh: <strong>${analysis.user.tuoiCanChi} - ${analysis.user.napAm.name}</strong>)
              </span>
            </div>
            <div class="score-circle">Chỉ số hợp tuổi: ${analysis.score}/100</div>
          </div>

          <div class="hero-advice-text">
            <strong>💡 Lời khuyên hôm nay cho anh:</strong> ${analysis.personalAdvice.work}
          </div>

          <div class="hero-meta-grid">
            <div class="hero-meta-item">
              <strong>⏰ Giờ Hoàng Đạo Hợp Tuổi</strong>
              ${bestHoursStr}
            </div>
            <div class="hero-meta-item">
              <strong>🧭 Hướng Tốt Xuất Hành / Giao Dịch</strong>
              Tài Thần: ${analysis.huong.taiThan} • Hỷ Thần: ${analysis.huong.hyThan}
            </div>
            <div class="hero-meta-item">
              <strong>🎨 Màu May Mắn Hợp Mệnh</strong>
              ${analysis.user.colors.tuongSinh}
            </div>
          </div>
        </div>
      `;
    }

    // Thống kê 4 ô
    const pendingTasks = state.tasks.filter((t) => !t.completed);
    const todayOrOverdue = pendingTasks.filter((t) => t.dueDate <= todayIso);
    const urgentTasks = pendingTasks.filter((t) => t.priority === 'urgent' || t.priority === 'high');
    const recurTasks = state.tasks.filter((t) => t.recurrence && t.recurrence !== 'none');

    const lunarMilestones = LunarSpiritualEngine.getUpcomingLunarMilestones(now, 30);
    const upcomingCustomEvents = state.events
      .map((e) => ({ ...e, occ: LunarSpiritualEngine.getNextOccurrenceOfEvent(e, now) }))
      .filter((e) => e.occ.daysLeft <= 30);

    document.getElementById('statTodayCount').textContent = todayOrOverdue.length;
    document.getElementById('statUrgentCount').textContent = urgentTasks.length;
    document.getElementById('statRecurCount').textContent = recurTasks.length;
    document.getElementById('statUpcomingEventsCount').textContent = upcomingCustomEvents.length + lunarMilestones.length;

    // Danh sách công việc trên Dashboard
    const sortedDashTasks = [...pendingTasks].sort((a, b) => {
      const pWeight = { urgent: 0, high: 1, normal: 2, low: 3 };
      if (a.dueDate !== b.dueDate) return a.dueDate.localeCompare(b.dueDate);
      return (pWeight[a.priority] || 2) - (pWeight[b.priority] || 2);
    }).slice(0, 7);

    const dashTaskContainer = document.getElementById('dashboardTaskList');
    if (dashTaskContainer) {
      if (sortedDashTasks.length === 0) {
        dashTaskContainer.innerHTML = `<div style="text-align:center;padding:24px;color:var(--text-muted);">🎉 Tuyệt vời! Anh đã hoàn thành hết các công việc hiện tại.</div>`;
      } else {
        dashTaskContainer.innerHTML = sortedDashTasks.map((t) => renderTaskCardHTML(t, todayIso)).join('');
      }
    }

    // Danh sách Sinh nhật, Ngày Lễ & Ngày Rằm/Mùng 1 sắp tới trên Dashboard
    const upcomingHolidays30 = LunarSpiritualEngine.getYearlyHolidaysList(now, 30).slice(0, 3);
    const combinedMilestones = [
      ...upcomingCustomEvents.map((e) => ({
        title: e.title,
        daysLeft: e.occ.daysLeft,
        dateLabel: `${e.occ.nextSolarDateStr} (${e.occ.displayLunarStr})`,
        icon: e.type === 'birthday' ? '🎂' : (e.type === 'memorial' ? '🕯️' : '⭐'),
        note: e.note || (e.occ.yearsCount > 0 ? `Kỷ niệm ${e.occ.yearsCount} năm` : 'Sự kiện quan trọng')
      })),
      ...upcomingHolidays30.map((h) => ({
        title: `${h.name}${h.isPublicHoliday ? ' (Nghỉ lễ)' : ''}`,
        daysLeft: h.daysLeft,
        dateLabel: `${h.solarDateStr} (${h.lunarDateStr})`,
        icon: h.icon,
        note: h.note
      })),
      ...lunarMilestones.slice(0, 3).map((m) => ({
        title: m.title,
        daysLeft: m.daysLeft,
        dateLabel: `${m.solarDateStr} (${m.lunarDateStr})`,
        icon: m.icon,
        note: m.note
      }))
    ].sort((a, b) => a.daysLeft - b.daysLeft).slice(0, 6);

    const dashEventEl = document.getElementById('dashboardEventList');
    if (dashEventEl) {
      dashEventEl.innerHTML = combinedMilestones.map((item) => `
        <div class="event-card">
          <div class="event-left">
            <div class="event-avatar">${item.icon}</div>
            <div>
              <div style="font-weight:700;font-size:14px;">${escapeHTML(item.title)}</div>
              <div style="font-size:12px;color:var(--text-muted);">📅 ${item.dateLabel}</div>
              <div style="font-size:12px;color:#475569;margin-top:2px;">${escapeHTML(item.note)}</div>
            </div>
          </div>
          <div class="event-countdown">
            <div class="countdown-num ${item.daysLeft <= 1 ? 'today-highlight' : ''}">
              ${item.daysLeft === 0 ? 'HÔM NAY!' : (item.daysLeft === 1 ? 'NGÀY MAI' : `Còn ${item.daysLeft} ngày`)}
            </div>
          </div>
        </div>
      `).join('');
    }

    // Hộp chỉ dẫn tâm linh nhanh
    const quickSpirEl = document.getElementById('dashboardSpiritualQuick');
    if (quickSpirEl) {
      let specialBanner = '';
      if (analysis.spiritualReminders.length > 0) {
        specialBanner = analysis.spiritualReminders.map((r) => `
          <div style="background:#fef3c7;border:1px solid #f59e0b;padding:10px 12px;border-radius:8px;margin-bottom:10px;">
            <strong>${r.icon} ${r.type}:</strong> ${r.guidance}
          </div>
        `).join('');
      }
      quickSpirEl.innerHTML = `
        ${specialBanner}
        <div style="margin-bottom:6px;">• <strong>Quan hệ Ngũ hành:</strong> ${analysis.relations.element.type} — ${analysis.relations.element.advice}</div>
        <div style="margin-bottom:6px;">• <strong>Quan hệ Địa chi:</strong> ${analysis.relations.chi.type} — ${analysis.relations.chi.advice}</div>
        <div>• <strong>Tài chính & Đầu tư:</strong> ${analysis.personalAdvice.finance}</div>
      `;
    }
  }

  // ==================== TAB 2: TASKS ====================
  function renderTaskCardHTML(t, todayIso) {
    const isOverdue = !t.completed && t.dueDate < todayIso;
    const isToday = t.dueDate === todayIso;

    const prioMap = {
      urgent: { label: '🔥 Khẩn cấp', cls: 'badge-urgent' },
      high: { label: '⚡ Quan trọng', cls: 'badge-high' },
      normal: { label: '📌 Bình thường', cls: 'badge-normal' },
      low: { label: '🌱 Thấp', cls: 'badge-low' }
    };
    const recurMap = {
      none: '',
      daily: '🔄 Lặp hàng ngày',
      weekly: '🔄 Lặp hàng tuần',
      monthly_solar: '📅 Lặp hàng tháng (Dương lịch)',
      monthly_lunar: '🌕 Lặp hàng tháng (Âm lịch)',
      yearly_solar: '🎉 Lặp hàng năm'
    };

    const pInfo = prioMap[t.priority] || prioMap.normal;
    const recurLabel = recurMap[t.recurrence] || '';

    // Quy đổi ngày hạn sang Âm lịch để hiển thị kèm
    const dObj = parseIsoDate(t.dueDate);
    const lDate = LunarSpiritualEngine.convertSolar2Lunar(dObj.getDate(), dObj.getMonth() + 1, dObj.getFullYear());

    // Render Checklist việc con (Subtasks) + Thanh tiến độ %
    let subtasksHTML = '';
    const subs = Array.isArray(t.subtasks) ? t.subtasks : [];
    if (subs.length > 0) {
      const doneCnt = subs.filter((s) => s.done).length;
      const pct = Math.round((doneCnt / subs.length) * 100);
      subtasksHTML = `
        <div class="subtask-box">
          <div class="subtask-progress-row">
            <span>☑️ Tiến độ việc con: ${doneCnt}/${subs.length} (${pct}%)</span>
            <div class="progress-track"><div class="progress-fill" style="width:${pct}%;"></div></div>
          </div>
          <div class="subtask-list">
            ${subs.map((s, idx) => `
              <label class="subtask-row ${s.done ? 'done' : ''}">
                <input type="checkbox" ${s.done ? 'checked' : ''} onchange="App.toggleSubtask('${t.id}', ${idx})" />
                <span>${escapeHTML(s.text)}</span>
              </label>
            `).join('')}
          </div>
        </div>
      `;
    }

    return `
      <div class="task-item priority-${t.priority} ${t.completed ? 'completed' : ''}">
        <button class="task-check" onclick="App.toggleTaskComplete('${t.id}')" title="Đánh dấu hoàn thành">✓</button>
        <div class="task-body">
          <div class="task-title-row">
            <span class="task-title">${escapeHTML(t.title)}</span>
          </div>
          ${t.desc ? `<div class="task-desc">${escapeHTML(t.desc)}</div>` : ''}
          ${subtasksHTML}
          <div class="task-badges">
            <span class="badge ${pInfo.cls}">${pInfo.label}</span>
            <span class="badge badge-cat">📁 ${escapeHTML(t.category)}</span>
            ${t.assignee ? `<span class="badge badge-assignee">👤 ${escapeHTML(t.assignee)}</span>` : ''}
            <span class="badge ${isOverdue ? 'badge-overdue' : 'badge-cat'}">
              ⏰ ${isToday ? 'Hôm nay' : formatDisplayDate(t.dueDate)} lúc ${t.dueTime} (${lDate.day}/${lDate.month} ÂL)
              ${isOverdue ? ' • QUÁ HẠN!' : ''}
            </span>
            ${recurLabel ? `<span class="badge badge-recur">${recurLabel}</span>` : ''}
          </div>
        </div>
        <div class="task-actions">
          <button class="icon-btn" onclick="App.openTaskModal('${t.id}')" title="Sửa công việc">✎</button>
          <button class="icon-btn" onclick="App.deleteTask('${t.id}')" title="Xóa công việc">🗑️</button>
        </div>
      </div>
    `;
  }

  function toggleSubtask(taskId, subIdx) {
    const t = state.tasks.find((item) => item.id === taskId);
    if (!t || !Array.isArray(t.subtasks) || !t.subtasks[subIdx]) return;
    t.subtasks[subIdx].done = !t.subtasks[subIdx].done;
    saveData();
    renderAll();
  }

  function setTaskCategory(cat) {
    state.ui.taskCategory = cat;
    document.querySelectorAll('#categoryChips .chip').forEach((btn) => {
      btn.classList.toggle('active', btn.getAttribute('data-cat') === cat);
    });
    renderTasksTab();
  }

  function renderTasksTab() {
    const todayIso = formatIsoDate(new Date());
    const searchVal = (document.getElementById('taskSearchInput')?.value || '').trim().toLowerCase();
    const statusFilter = document.getElementById('taskFilterStatus')?.value || 'pending';
    const catFilter = state.ui.taskCategory;

    const filtered = state.tasks.filter((t) => {
      if (catFilter !== 'all' && t.category !== catFilter) return false;
      if (searchVal) {
        const hay = `${t.title} ${t.desc || ''} ${t.category}`.toLowerCase();
        if (!hay.includes(searchVal)) return false;
      }
      if (statusFilter === 'pending') return !t.completed;
      if (statusFilter === 'completed') return t.completed;
      if (statusFilter === 'today') return !t.completed && t.dueDate <= todayIso;
      if (statusFilter === 'urgent') return !t.completed && (t.priority === 'urgent' || t.priority === 'high');
      if (statusFilter === 'recurring') return t.recurrence && t.recurrence !== 'none';
      return true;
    }).sort((a, b) => {
      if (a.completed !== b.completed) return a.completed ? 1 : -1;
      if (a.dueDate !== b.dueDate) return a.dueDate.localeCompare(b.dueDate);
      return a.dueTime.localeCompare(b.dueTime);
    });

    const container = document.getElementById('fullTaskList');
    if (!container) return;
    if (filtered.length === 0) {
      container.innerHTML = `<div style="text-align:center;padding:32px;color:var(--text-muted);">Không có công việc nào khớp với bộ lọc hiện tại.</div>`;
    } else {
      container.innerHTML = filtered.map((t) => renderTaskCardHTML(t, todayIso)).join('');
    }
  }

  // ==================== TAB 3: CALENDAR (MONTH / WEEK / DAY) ====================
  function setCalendarViewMode(mode) {
    state.ui.calViewMode = mode;
    document.getElementById('calViewMonthBtn').className = `btn btn-sm ${mode === 'month' ? 'btn-primary' : 'btn-outline'}`;
    document.getElementById('calViewWeekBtn').className = `btn btn-sm ${mode === 'week' ? 'btn-primary' : 'btn-outline'}`;
    document.getElementById('calViewDayBtn').className = `btn btn-sm ${mode === 'day' ? 'btn-primary' : 'btn-outline'}`;
    renderCalendarTab();
  }

  function navigateCalendar(dir) {
    const cur = new Date(state.ui.calCursorDate);
    if (state.ui.calViewMode === 'month') {
      cur.setMonth(cur.getMonth() + dir);
    } else if (state.ui.calViewMode === 'week') {
      cur.setDate(cur.getDate() + dir * 7);
    } else {
      cur.setDate(cur.getDate() + dir);
      state.ui.selectedDateStr = formatIsoDate(cur);
    }
    state.ui.calCursorDate = cur;
    renderCalendarTab();
  }

  function goToTodayCalendar() {
    const now = new Date();
    state.ui.calCursorDate = now;
    state.ui.selectedDateStr = formatIsoDate(now);
    renderCalendarTab();
  }

  function selectCalendarDate(isoDate) {
    state.ui.selectedDateStr = isoDate;
    state.ui.calCursorDate = parseIsoDate(isoDate);
    renderCalendarTab();
  }

  function renderCalendarTab() {
    const container = document.getElementById('calendarContainer');
    const titleEl = document.getElementById('calTitleLabel');
    if (!container || !titleEl) return;

    const cursor = state.ui.calCursorDate;
    const todayIso = formatIsoDate(new Date());
    const mode = state.ui.calViewMode;

    if (mode === 'month') {
      const year = cursor.getFullYear();
      const month = cursor.getMonth();
      titleEl.textContent = `Tháng ${month + 1} / ${year}`;

      const firstDay = new Date(year, month, 1);
      // Chuyển sang Thứ Hai là cột đầu tuần (0 = Thứ 2 ... 6 = Chủ nhật)
      const startOffset = (firstDay.getDay() + 6) % 7;
      const startDate = new Date(year, month, 1 - startOffset);

      let html = `
        <div class="cal-grid-header">
          <div>T2</div><div>T3</div><div>T4</div><div>T5</div><div>T6</div><div>T7</div><div style="color:var(--danger);">CN</div>
        </div>
        <div class="cal-grid">
      `;

      for (let i = 0; i < 42; i++) {
        const cellDate = new Date(startDate);
        cellDate.setDate(startDate.getDate() + i);
        html += buildCalendarCellHTML(cellDate, month, todayIso);
      }
      html += `</div>`;
      container.innerHTML = html;
    } else if (mode === 'week') {
      const dayOfWeek = (cursor.getDay() + 6) % 7;
      const monday = new Date(cursor);
      monday.setDate(cursor.getDate() - dayOfWeek);
      const sunday = new Date(monday);
      sunday.setDate(monday.getDate() + 6);

      titleEl.textContent = `Tuần ${monday.getDate()}/${monday.getMonth() + 1} - ${sunday.getDate()}/${sunday.getMonth() + 1}/${sunday.getFullYear()}`;

      let html = `
        <div class="cal-grid-header">
          <div>T2</div><div>T3</div><div>T4</div><div>T5</div><div>T6</div><div>T7</div><div style="color:var(--danger);">CN</div>
        </div>
        <div class="cal-grid">
      `;
      for (let i = 0; i < 7; i++) {
        const cellDate = new Date(monday);
        cellDate.setDate(monday.getDate() + i);
        html += buildCalendarCellHTML(cellDate, cellDate.getMonth(), todayIso, true);
      }
      html += `</div>`;
      container.innerHTML = html;
    } else {
      // Chế độ xem Ngày (Day View)
      const selDate = parseIsoDate(state.ui.selectedDateStr);
      const d = selDate.getDate();
      const m = selDate.getMonth() + 1;
      const y = selDate.getFullYear();
      const analysis = LunarSpiritualEngine.analyzeDayForUser(d, m, y, state.profile);
      titleEl.textContent = `Ngày ${String(d).padStart(2, '0')}/${String(m).padStart(2, '0')}/${y}`;

      container.innerHTML = `
        <div style="background:#f8fafc;border:1px solid var(--border-color);border-radius:12px;padding:16px;">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
            <div>
              <strong style="font-size:16px;">☀️ Dương lịch: ${String(d).padStart(2, '0')}/${String(m).padStart(2, '0')}/${y}</strong>
              <span style="margin-left:12px;color:#d97706;font-weight:700;">
                🌕 Âm lịch: Ngày ${analysis.lunar.day}/${analysis.lunar.month} năm ${analysis.dayInfo.year.name} (Ngày ${analysis.dayInfo.day.name})
              </span>
            </div>
            <span class="verdict-badge ${analysis.verdictClass}">${analysis.overallVerdict} (${analysis.score}/100)</span>
          </div>
        </div>
      `;
    }

    renderSelectedDayPanel();
  }

  function buildCalendarCellHTML(cellDate, currentMonth, todayIso, isTall = false) {
    const d = cellDate.getDate();
    const m = cellDate.getMonth() + 1;
    const y = cellDate.getFullYear();
    const iso = formatIsoDate(cellDate);
    const isOtherMonth = cellDate.getMonth() !== currentMonth;
    const isToday = iso === todayIso;
    const isSelected = iso === state.ui.selectedDateStr;
    const isWeekend = cellDate.getDay() === 0 || cellDate.getDay() === 6;

    const lunar = LunarSpiritualEngine.convertSolar2Lunar(d, m, y);
    const isRamOrMung1 = lunar.day === 1 || lunar.day === 15;
    const lunarText = lunar.day === 1
      ? `🌑 1/${lunar.month}`
      : (lunar.day === 15 ? `🌕 15` : `${lunar.day}`);

    const dayTasks = state.tasks.filter((t) => t.dueDate === iso);
    const dayEvents = state.events.filter((e) => {
      const occ = LunarSpiritualEngine.getNextOccurrenceOfEvent(e, cellDate);
      return occ.nextIsoDate === iso;
    });
    const dayHolidays = LunarSpiritualEngine.getHolidaysOnDate(d, m, y);

    let pillsHTML = '';
    dayHolidays.slice(0, 1).forEach((h) => {
      pillsHTML += `<div class="cal-mini-pill holiday">${h.icon} ${escapeHTML(h.name)}</div>`;
    });
    if (lunar.day === 1) {
      pillsHTML += `<div class="cal-mini-pill lunar">🌑 Mùng 1 ÂL</div>`;
    } else if (lunar.day === 15) {
      pillsHTML += `<div class="cal-mini-pill lunar">🌕 Ngày Rằm</div>`;
    }

    dayEvents.slice(0, 2).forEach((ev) => {
      pillsHTML += `<div class="cal-mini-pill event">🎂 ${escapeHTML(ev.title)}</div>`;
    });

    const maxTasks = isTall ? 5 : 2;
    dayTasks.slice(0, maxTasks).forEach((tk) => {
      const cls = tk.priority === 'urgent' ? 'urgent' : 'task';
      pillsHTML += `<div class="cal-mini-pill ${cls}">${tk.completed ? '✓ ' : ''}${escapeHTML(tk.title)}</div>`;
    });
    if (dayTasks.length > maxTasks) {
      pillsHTML += `<div style="font-size:10px;color:var(--text-muted);font-weight:700;">+${dayTasks.length - maxTasks} việc nữa</div>`;
    }

    return `
      <div class="cal-cell ${isOtherMonth ? 'other-month' : ''} ${isToday ? 'today' : ''} ${isSelected ? 'selected' : ''} ${isWeekend ? 'weekend' : ''}"
           style="${isTall ? 'min-height:160px;' : ''}"
           onclick="App.selectCalendarDate('${iso}')">
        <div class="cal-cell-top">
          <span class="cal-solar-num">${d}</span>
          <span class="cal-lunar-num ${isRamOrMung1 ? 'special-lunar' : ''}">${lunarText}</span>
        </div>
        <div class="cal-dots">${pillsHTML}</div>
      </div>
    `;
  }

  function renderSelectedDayPanel() {
    const iso = state.ui.selectedDateStr;
    const selDate = parseIsoDate(iso);
    const d = selDate.getDate();
    const m = selDate.getMonth() + 1;
    const y = selDate.getFullYear();
    const todayIso = formatIsoDate(new Date());

    const analysis = LunarSpiritualEngine.analyzeDayForUser(d, m, y, state.profile);

    document.getElementById('selDayTasksTitle').textContent = `📌 Kế Hoạch Ngày ${String(d).padStart(2, '0')}/${String(m).padStart(2, '0')}/${y} (${analysis.lunar.day}/${analysis.lunar.month} ÂL)`;
    document.getElementById('selDaySpiritualTitle').textContent = `☯️ Tâm Linh Ngày ${String(d).padStart(2, '0')}/${String(m).padStart(2, '0')} Theo Tuổi ${analysis.user.tuoiCanChi}`;

    const dayTasks = state.tasks.filter((t) => t.dueDate === iso);
    const dayHolidays = LunarSpiritualEngine.getHolidaysOnDate(d, m, y);
    const taskListEl = document.getElementById('selDayTaskList');
    if (taskListEl) {
      let html = '';
      if (dayHolidays.length > 0) {
        html += dayHolidays.map((h) => `
          <div style="background:#ecfdf5;border:1px solid #10b981;padding:12px;border-radius:10px;font-size:13px;color:#065f46;">
            <strong>${h.icon} ${escapeHTML(h.name)} (${h.calendarType === 'lunar' ? 'Lễ Âm lịch' : 'Lễ Dương lịch'}):</strong> ${escapeHTML(h.note)}
          </div>
        `).join('');
      }
      if (analysis.spiritualReminders.length > 0) {
        html += analysis.spiritualReminders.map((r) => `
          <div style="background:#fef3c7;border:1px solid #f59e0b;padding:12px;border-radius:10px;font-size:13px;color:#78350f;">
            <strong>${r.icon} ${r.type}:</strong> ${r.guidance}
          </div>
        `).join('');
      }
      if (dayTasks.length === 0) {
        html += `<div style="padding:18px;text-align:center;color:var(--text-muted);font-size:13px;">Chưa có công việc nào được đặt lịch trong ngày này.</div>`;
      } else {
        html += dayTasks.map((t) => renderTaskCardHTML(t, todayIso)).join('');
      }
      taskListEl.innerHTML = html;
    }

    const spirBox = document.getElementById('selDaySpiritualBox');
    if (spirBox) {
      const goodHours = analysis.gioHoangDao
        .filter((h) => h.isBestForUser)
        .map((h) => `<span class="badge" style="background:#ecfdf5;color:#065f46;border:1px solid #a7f3d0;">${h.chiName} (${h.timeRange})</span>`)
        .join(' ');

      spirBox.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px;">
          <span class="verdict-badge ${analysis.verdictClass}">${analysis.overallVerdict}</span>
          <strong style="color:var(--primary);">Điểm hợp tuổi: ${analysis.score}/100</strong>
        </div>
        <div style="font-size:13px;display:flex;flex-direction:column;gap:8px;">
          <div>• <strong>Can Chi ngày:</strong> Ngày ${analysis.dayInfo.day.name} (${analysis.dayInfo.day.napAm.name}) • Trực ${analysis.truc.name} • ${analysis.hoangDaoStatus.name}</div>
          <div>• <strong>So với tuổi ${analysis.user.tuoiCanChi} (${analysis.user.napAm.name}):</strong> ${analysis.relations.chi.type}, ${analysis.relations.element.type}</div>
          <div>• <strong>Lời khuyên công việc:</strong> ${analysis.personalAdvice.work}</div>
          <div>• <strong>Tài chính & Đầu tư:</strong> ${analysis.personalAdvice.finance}</div>
          <div>• <strong>Giờ tốt hợp tuổi trong ngày:</strong><div style="margin-top:4px;display:flex;gap:4px;flex-wrap:wrap;">${goodHours}</div></div>
        </div>
      `;
    }
  }

  // ==================== TAB 4: EVENTS & LUNAR MILESTONES ====================
  function renderEventsTab() {
    const now = new Date();
    const customContainer = document.getElementById('customEventsList');
    if (customContainer) {
      const enriched = state.events.map((e) => ({
        ...e,
        occ: LunarSpiritualEngine.getNextOccurrenceOfEvent(e, now)
      })).sort((a, b) => a.occ.daysLeft - b.occ.daysLeft);

      if (enriched.length === 0) {
        customContainer.innerHTML = `<div style="text-align:center;padding:24px;color:var(--text-muted);">Chưa có ngày sinh nhật hoặc sự kiện nào. Anh bấm "+ Thêm Sinh Nhật / Sự Kiện" nhé!</div>`;
      } else {
        const iconMap = { birthday: '🎂', anniversary: '💍', memorial: '🕯️', work_milestone: '🏆' };
        customContainer.innerHTML = enriched.map((e) => `
          <div class="event-card">
            <div class="event-left">
              <div class="event-avatar">${iconMap[e.type] || '⭐'}</div>
              <div>
                <div style="font-weight:700;font-size:15px;">${escapeHTML(e.title)}</div>
                <div style="font-size:12px;color:var(--text-muted);margin-top:2px;">
                  📅 Ngày gốc: <strong>${String(e.day).padStart(2, '0')}/${String(e.month).padStart(2, '0')}${e.year ? '/' + e.year : ''} (${e.calendarType === 'lunar' ? 'Âm lịch' : 'Dương lịch'})</strong>
                  → Rơi vào Dương lịch: <strong>${e.occ.nextSolarDateStr}</strong> (${e.occ.displayLunarStr})
                </div>
                ${e.note ? `<div style="font-size:12px;color:#475569;margin-top:4px;">📝 ${escapeHTML(e.note)}</div>` : ''}
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:10px;">
              <div class="event-countdown">
                <div class="countdown-num ${e.occ.daysLeft <= 3 ? 'today-highlight' : ''}">
                  ${e.occ.daysLeft === 0 ? '🎉 HÔM NAY!' : (e.occ.daysLeft === 1 ? '⏰ NGÀY MAI' : `Còn ${e.occ.daysLeft} ngày`)}
                </div>
                ${e.occ.yearsCount > 0 ? `<div style="font-size:11px;color:var(--text-muted);">Kỷ niệm ${e.occ.yearsCount} năm</div>` : ''}
              </div>
              <div style="display:flex;flex-direction:column;gap:2px;">
                <button class="icon-btn" onclick="App.openEventModal('${e.id}')" title="Sửa">✎</button>
                <button class="icon-btn" onclick="App.deleteEvent('${e.id}')" title="Xóa">🗑️</button>
              </div>
            </div>
          </div>
        `).join('');
      }
    }

    const lunarContainer = document.getElementById('lunarMilestonesList');
    if (lunarContainer) {
      const milestones = LunarSpiritualEngine.getUpcomingLunarMilestones(now, 65);
      lunarContainer.innerHTML = milestones.map((m) => `
        <div class="event-card" style="background:${m.daysLeft <= 1 ? '#fffbeb' : '#fff'};border-color:${m.daysLeft <= 1 ? '#f59e0b' : 'var(--border-color)'};">
          <div class="event-left">
            <div class="event-avatar" style="background:#fef3c7;color:#d97706;">${m.icon}</div>
            <div>
              <div style="font-weight:700;font-size:15px;color:#92400e;">${m.title}</div>
              <div style="font-size:12px;color:var(--text-muted);">
                ☀️ Dương lịch: <strong>${m.solarDateStr}</strong> • 🌕 Âm lịch: <strong>${m.lunarDateStr}</strong>
              </div>
              <div style="font-size:12px;color:#78350f;margin-top:4px;">🕯️ ${m.note}</div>
            </div>
          </div>
          <div class="event-countdown">
            <div class="countdown-num ${m.daysLeft <= 1 ? 'today-highlight' : ''}">
              ${m.daysLeft === 0 ? 'HÔM NAY' : (m.daysLeft === 1 ? 'NGÀY MAI' : `Còn ${m.daysLeft} ngày`)}
            </div>
          </div>
        </div>
      `).join('');
    }

    renderYearlyHolidaysList();
  }

  function setHolidayFilter(filterVal) {
    state.ui.holidayFilter = filterVal;
    document.querySelectorAll('#holidayFilterChips .chip').forEach((btn) => {
      btn.classList.toggle('active', btn.getAttribute('data-hfilter') === filterVal);
    });
    renderYearlyHolidaysList();
  }

  function renderYearlyHolidaysList() {
    const container = document.getElementById('yearlyHolidaysList');
    if (!container) return;
    const allHolidays = LunarSpiritualEngine.getYearlyHolidaysList(new Date(), 365);
    const filter = state.ui.holidayFilter || 'all';
    const filtered = allHolidays.filter((h) => {
      if (filter === 'lunar') return h.calendarType === 'lunar';
      if (filter === 'solar') return h.calendarType === 'solar';
      if (filter === 'public') return h.isPublicHoliday;
      return true;
    });

    if (filtered.length === 0) {
      container.innerHTML = `<div style="color:var(--text-muted);font-size:13px;">Không có ngày lễ nào phù hợp bộ lọc.</div>`;
      return;
    }

    container.innerHTML = filtered.map((h) => `
      <div class="event-card" style="margin-bottom:0;align-items:flex-start;">
        <div class="event-left" style="align-items:flex-start;">
          <div class="event-avatar" style="background:${h.calendarType === 'lunar' ? '#fef3c7' : '#dcfce7'};">${h.icon}</div>
          <div>
            <div style="font-weight:700;font-size:14px;">${escapeHTML(h.name)}</div>
            <div style="display:flex;gap:5px;flex-wrap:wrap;margin:4px 0;">
              <span class="badge ${h.calendarType === 'lunar' ? 'badge-holiday-lunar' : 'badge-holiday-solar'}">
                ${h.calendarType === 'lunar' ? '🏮 Lễ Âm lịch' : '🎉 Lễ Dương lịch'}
              </span>
              ${h.isPublicHoliday ? `<span class="badge badge-holiday-public">🇻🇳 Nghỉ lễ</span>` : ''}
            </div>
            <div style="font-size:12px;color:var(--text-muted);">
              ☀️ ${h.solarDateStr} • 🌕 ${h.lunarDateStr}
            </div>
            <div style="font-size:12px;color:#475569;margin-top:4px;">${escapeHTML(h.note)}</div>
          </div>
        </div>
        <div class="event-countdown">
          <div class="countdown-num ${h.daysLeft <= 7 ? 'today-highlight' : ''}" style="font-size:13px;">
            ${h.daysLeft === 0 ? 'HÔM NAY!' : (h.daysLeft === 1 ? 'NGÀY MAI' : `Còn ${h.daysLeft} ngày`)}
          </div>
        </div>
      </div>
    `).join('');
  }

  // ==================== TAB 5: SPIRITUAL DEEP ANALYSIS BY REAL AGE ====================
  function setSpiritualDateToday() {
    const input = document.getElementById('spiritualLookupDate');
    if (input) {
      input.value = formatIsoDate(new Date());
      renderSpiritualTab();
    }
  }

  function renderSpiritualTab() {
    const sp = LunarSpiritualEngine.getUserSpiritualProfile(state.profile);
    const profBox = document.getElementById('fullProfileSummary');
    if (profBox) {
      profBox.innerHTML = `
        <div class="profile-summary-box">
          <div class="ps-row">
            <span class="ps-label">Chủ nhân bản mệnh:</span>
            <span class="ps-val">${escapeHTML(sp.name)} (${sp.gender})</span>
          </div>
          <div class="ps-row">
            <span class="ps-label">Ngày sinh Dương lịch:</span>
            <span class="ps-val">${String(sp.solarBirth.day).padStart(2, '0')}/${String(sp.solarBirth.month).padStart(2, '0')}/${sp.solarBirth.year}</span>
          </div>
          <div class="ps-row">
            <span class="ps-label">Ngày sinh Âm lịch:</span>
            <span class="ps-val">${String(sp.lunarBirth.day).padStart(2, '0')}/${String(sp.lunarBirth.month).padStart(2, '0')}/${sp.lunarBirth.year} (${sp.tuoiCanChi})</span>
          </div>
          <div class="ps-row">
            <span class="ps-label">Tứ trụ (Năm - Tháng - Ngày):</span>
            <span class="ps-val">Năm ${sp.tuoiCanChi} • Tháng ${sp.monthCanChi} • Ngày ${sp.dayCanChi}</span>
          </div>
          <div class="ps-row">
            <span class="ps-label">Giờ sinh:</span>
            <span class="ps-val">${sp.birthHourName}</span>
          </div>
          <div class="ps-row">
            <span class="ps-label">Mệnh Ngũ Hành Nạp Âm:</span>
            <span class="ps-val" style="color:#fde047;">${sp.napAm.name} (${sp.napAm.desc} - Mệnh ${sp.napAm.element})</span>
          </div>
          <div class="ps-row">
            <span class="ps-label">Cung Phi Bát Trạch:</span>
            <span class="ps-val">Cung ${sp.cungPhi.name} (Hành ${sp.cungPhi.element} - ${sp.cungPhi.group})</span>
          </div>
          <div class="ps-row">
            <span class="ps-label">Hướng hợp Bát Trạch:</span>
            <span class="ps-val">${sp.cungPhi.goodDirs}</span>
          </div>
          <div class="ps-row">
            <span class="ps-label">Màu sắc Tương Sinh:</span>
            <span class="ps-val" style="color:#86efac;">${sp.colors.tuongSinh}</span>
          </div>
          <div class="ps-row">
            <span class="ps-label">Màu Bản Mệnh / Màu Kỵ:</span>
            <span class="ps-val">Hợp: ${sp.colors.banMenh} | Tránh: ${sp.colors.kiengKy}</span>
          </div>
        </div>
      `;
    }

    const lookupIso = document.getElementById('spiritualLookupDate')?.value || formatIsoDate(new Date());
    const dObj = parseIsoDate(lookupIso);
    const analysis = LunarSpiritualEngine.analyzeDayForUser(dObj.getDate(), dObj.getMonth() + 1, dObj.getFullYear(), state.profile);

    const deepCard = document.getElementById('spiritualDeepAnalysisCard');
    if (deepCard) {
      deepCard.innerHTML = `
        <div class="card-header" style="border-bottom:1px solid var(--border-color);padding-bottom:14px;">
          <div>
            <div class="card-title">
              📜 Luận Giải Tâm Linh Ngày ${String(analysis.solar.day).padStart(2, '0')}/${String(analysis.solar.month).padStart(2, '0')}/${analysis.solar.year}
              (Âm lịch: ${analysis.lunar.day}/${analysis.lunar.month} năm ${analysis.dayInfo.year.name})
            </div>
            <div style="font-size:13px;color:var(--text-muted);margin-top:4px;">
              Ngày <strong>${analysis.dayInfo.day.name}</strong> (${analysis.dayInfo.day.napAm.name}) •
              Tháng <strong>${analysis.dayInfo.month.name}</strong> •
              Trực <strong>${analysis.truc.name} (${analysis.truc.rating})</strong> •
              Sao <strong>${analysis.hoangDaoStatus.name}</strong>
            </div>
          </div>
          <div style="text-align:right;">
            <span class="verdict-badge ${analysis.verdictClass}">${analysis.overallVerdict}</span>
            <div style="font-size:13px;font-weight:800;color:var(--primary);margin-top:4px;">Độ hợp tuổi: ${analysis.score} / 100 điểm</div>
          </div>
        </div>

        ${analysis.spiritualReminders.map((r) => `
          <div style="background:#fef3c7;border:1px solid #f59e0b;border-radius:12px;padding:14px;margin-bottom:16px;color:#78350f;">
            <div style="font-weight:800;font-size:14px;margin-bottom:4px;">${r.icon} ${r.type}</div>
            <div style="font-size:13px;">${r.guidance}</div>
          </div>
        `).join('')}

        <h4 style="font-size:15px;margin-bottom:10px;color:#1e1b4b;">1. Đối Chiếu Xung - Hợp Giữa Ngày ${analysis.dayInfo.day.name} Với Tuổi ${analysis.user.tuoiCanChi} Của Anh</h4>
        <div style="display:flex;flex-direction:column;gap:10px;margin-bottom:18px;">
          <div style="padding:12px;border-radius:10px;background:#f8fafc;border-left:4px solid var(--primary);font-size:13px;">
            <strong>• Ngũ Hành (${analysis.relations.element.type}):</strong> ${analysis.relations.element.advice}
          </div>
          <div style="padding:12px;border-radius:10px;background:#f8fafc;border-left:4px solid var(--spiritual-purple);font-size:13px;">
            <strong>• Địa Chi (${analysis.relations.chi.type}):</strong> ${analysis.relations.chi.advice}
          </div>
          <div style="padding:12px;border-radius:10px;background:#f8fafc;border-left:4px solid var(--accent-gold);font-size:13px;">
            <strong>• Thiên Can (${analysis.relations.can.type}):</strong> ${analysis.relations.can.advice}
          </div>
        </div>

        <h4 style="font-size:15px;margin-bottom:10px;color:#1e1b4b;">2. Tư Vấn Hành Động Trong Ngày Theo Tuổi Thật Của Anh</h4>
        <div style="display:flex;flex-direction:column;gap:10px;margin-bottom:18px;font-size:13px;">
          <div style="padding:12px;border-radius:10px;background:#eef2ff;color:#1e1b4b;">
            <strong>🏢 Về Công Việc & Quản Trị Dự Án:</strong> ${analysis.personalAdvice.work}
          </div>
          <div style="padding:12px;border-radius:10px;background:#ecfdf5;color:#064e3b;">
            <strong>💰 Về Tài Chính, Giải Ngân & Đầu Tư Chứng Khoán:</strong> ${analysis.personalAdvice.finance}
          </div>
          <div style="padding:12px;border-radius:10px;background:#faf5ff;color:#4c1d95;">
            <strong>🕯️ Về Tâm Linh, Phong Thủy & Giữ Tâm:</strong> ${analysis.personalAdvice.spiritual}
          </div>
        </div>

        <div class="do-avoid-grid">
          <div class="do-box">
            <h4>✅ Việc Nên Làm Trong Ngày Này</h4>
            <ul class="bullet-list">
              ${analysis.shouldDo.map((item) => `<li>• ${escapeHTML(item)}</li>`).join('')}
            </ul>
          </div>
          <div class="avoid-box">
            <h4>⚠️ Việc Nên Tránh / Kiêng Kỵ</h4>
            <ul class="bullet-list">
              ${analysis.shouldAvoid.map((item) => `<li>• ${escapeHTML(item)}</li>`).join('')}
            </ul>
          </div>
        </div>

        <h4 style="font-size:15px;margin:18px 0 8px;color:#1e1b4b;">3. Khung Giờ Hoàng Đạo & Hướng Xuất Hành Cát Lợi Trong Ngày</h4>
        <div style="font-size:13px;color:var(--text-muted);margin-bottom:8px;">
          🧭 <strong>Hướng Cầu Tài (Tài Thần):</strong> ${analysis.huong.taiThan} &nbsp;|&nbsp;
          <strong>Hướng Cầu Hỷ (Hỷ Thần):</strong> ${analysis.huong.hyThan}
        </div>
        <div class="hours-grid">
          ${analysis.gioHoangDao.map((h) => `
            <div class="hour-card ${h.isBestForUser ? 'best-user' : ''}">
              <div style="font-weight:800;color:#0f172a;">Giờ ${h.chiName} (${h.timeRange})</div>
              <div style="color:${h.isBestForUser ? '#047857' : '#b45309'};font-weight:600;margin-top:2px;">
                ${h.isBestForUser ? '★ Hợp tuổi anh' : '⚡ Xung nhẹ với tuổi'}
              </div>
            </div>
          `).join('')}
        </div>
      `;
    }

    runAuspiciousDayFinder();
    renderLifetimeHoroscope();
  }

  function renderLifetimeHoroscope() {
    const card = document.getElementById('lifetimeHoroscopeCard');
    if (!card) return;
    const h = LunarSpiritualEngine.getLifetimeHoroscope(state.profile, new Date().getFullYear());
    const sp = h.profile;

    card.innerHTML = `
      <div class="card-header" style="border-bottom:1px solid #fde68a;padding-bottom:14px;">
        <div>
          <div class="card-title" style="color:#92400e;font-size:18px;">
            📜 TỬ VI TRỌN ĐỜI: ${escapeHTML(sp.name).toUpperCase()} — TUỔI ${sp.tuoiCanChi.toUpperCase()} (${sp.lunarBirth.year} ÂL)
          </div>
          <div style="font-size:13px;color:#78350f;margin-top:4px;">
            ${sp.gender} mạng • Mệnh <strong>${sp.napAm.name}</strong> (${sp.napAm.desc}) • Cung Phi <strong>${sp.cungPhi.name} (${sp.cungPhi.group})</strong> • Giờ sinh: ${sp.birthHourName}
          </div>
        </div>
        <button class="btn btn-sm" style="background:#0068ff;color:#fff;" onclick="App.sendHoroscopeSummaryToZalo()">💬 Gửi Tóm Tắt Sang Zalo</button>
      </div>

      <div style="background:#fffbeb;border-left:4px solid #d97706;padding:14px 16px;border-radius:10px;font-size:13.5px;color:#78350f;margin-bottom:14px;line-height:1.6;">
        <strong>1. Tổng Quan Cuộc Đời & Cốt Cách Bản Mệnh:</strong><br/>
        ${escapeHTML(h.overview)}<br/><br/>
        <strong>🌱 Luận Mùa Sinh:</strong> ${escapeHTML(h.seasonDesc)}
      </div>

      <div class="horoscope-grid">
        <div class="horoscope-block">
          <h4>💎 2. Tính Cách & Điểm Mạnh – Điểm Cần Tu Dưỡng</h4>
          <p><strong>Điểm mạnh nổi trội:</strong> ${escapeHTML(h.strengths)}</p>
          <p style="margin-top:8px;"><strong>Điểm cần cân bằng:</strong> ${escapeHTML(h.improve)}</p>
        </div>

        <div class="horoscope-block">
          <h4>🏆 3. Công Danh – Sự Nghiệp – Tài Lộc</h4>
          <p>${escapeHTML(h.careerPath)}</p>
        </div>

        <div class="horoscope-block">
          <h4>🏡 4. Gia Đạo – Tình Duyên – Con Cái</h4>
          <p>${escapeHTML(h.familyLove)}</p>
        </div>

        <div class="horoscope-block">
          <h4>🤝 5. Tuổi Hợp Làm Ăn, Tuổi Đại Kỵ & Con Số May Mắn</h4>
          <p><strong>• Tam Hợp:</strong> ${h.compatibility.tamHop} &nbsp;|&nbsp; <strong>Lục Hợp:</strong> ${h.compatibility.lucHop}</p>
          <p style="margin-top:6px;"><strong>• Hợp làm ăn:</strong> ${escapeHTML(h.compatibility.tuoiHopLamAn)}</p>
          <p style="margin-top:6px;"><strong>• Cần thận trọng:</strong> ${escapeHTML(h.compatibility.tuoiKy)}</p>
          <p style="margin-top:6px;"><strong>• Con số hợp mệnh:</strong> ${escapeHTML(h.luckyNumbers)}</p>
          <p style="margin-top:6px;"><strong>• Giờ xuất hành cát lợi nhất:</strong> ${escapeHTML(h.bestDailyDeparture)}</p>
        </div>
      </div>

      <h4 style="font-size:15px;color:#1e1b4b;margin:18px 0 8px;">📈 6. Diễn Tiến 3 Chặng Đại Vận Cuộc Đời</h4>
      <div class="horoscope-grid" style="margin-top:0;">
        ${h.stages.map((st) => `
          <div class="horoscope-block" style="background:#f8fafc;">
            <h4>⭐ ${escapeHTML(st.period)}</h4>
            <p>${escapeHTML(st.desc)}</p>
          </div>
        `).join('')}
      </div>

      <h4 style="font-size:15px;color:#1e1b4b;margin:18px 0 8px;">🌠 7. Bảng Sao Chiếu Mệnh (Cửu Diệu), Bát Hạn, Tam Tai – Kim Lâu – Hoang Ốc (4 Năm Liên Tiếp)</h4>
      <div class="year-fortune-grid">
        ${h.yearlyForecasts.map((yf, idx) => `
          <div class="year-fortune-card" style="${idx === 0 ? 'border:2px solid #4f46e5;background:#eef2ff;' : ''}">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
              <strong style="font-size:14px;color:#1e1b4b;">Năm ${yf.targetYear} (${yf.targetCanChi})</strong>
              <span class="badge badge-normal">${yf.tuoiMu} tuổi mụ</span>
            </div>
            <div style="margin-bottom:6px;">
              <strong>• Sao chiếu:</strong> <span style="color:${yf.sao.color};font-weight:800;">Sao ${yf.sao.name}</span> (${yf.sao.level})
              <div style="color:#475569;margin-top:2px;">${escapeHTML(yf.sao.desc)}</div>
            </div>
            <div style="margin-bottom:6px;">
              <strong>• Hạn năm:</strong> Hạn <strong>${yf.han.name}</strong> — ${escapeHTML(yf.han.desc)}
            </div>
            <div style="display:flex;flex-direction:column;gap:3px;border-top:1px solid #cbd5e1;padding-top:6px;margin-top:6px;">
              <div style="color:${yf.tamTai.isBad ? '#b91c1c' : '#047857'};font-weight:700;">• Tam Tai: ${yf.tamTai.label}</div>
              <div style="color:${yf.kimLau.isBad ? '#b91c1c' : '#047857'};font-weight:700;">• Kim Lâu: ${yf.kimLau.label}</div>
              <div style="color:${yf.hoangOc.isBad ? '#b91c1c' : '#047857'};font-weight:700;">• Hoang Ốc: ${yf.hoangOc.name} (${yf.hoangOc.isBad ? 'Tránh tự làm nhà' : 'Tốt'})</div>
            </div>
          </div>
        `).join('')}
      </div>

      <div style="margin-top:16px;padding:14px 16px;border-radius:12px;background:linear-gradient(135deg,#1e1b4b,#312e81);color:#ffffff;font-size:13.5px;line-height:1.6;">
        <strong style="color:#fde047;">🌟 8. Lời Khuyên Vàng Tu Thân – Tích Phúc – Giữ Lộc Trọn Đời:</strong><br/>
        ${escapeHTML(h.goldenAdvice)}
      </div>
    `;
  }

  async function sendHoroscopeSummaryToZalo() {
    const h = LunarSpiritualEngine.getLifetimeHoroscope(state.profile, new Date().getFullYear());
    const sp = h.profile;
    const yf0 = h.yearlyForecasts[0];
    const yf1 = h.yearlyForecasts[1];
    const msg =
      `📜 TÓM TẮT TỬ VI TRỌN ĐỜI: ${sp.name}\n` +
      `☯️ Tuổi ${sp.tuoiCanChi} (${sp.lunarBirth.year} ÂL) • Mệnh ${sp.napAm.name}\n` +
      `🧭 Cung Phi: ${sp.cungPhi.name} (${sp.cungPhi.group}) • Hướng tốt: ${sp.cungPhi.goodDirs}\n` +
      `🤝 Hợp làm ăn: ${h.compatibility.tamHop}, ${h.compatibility.lucHop} • Số hợp: ${h.luckyNumbers}\n` +
      `━━━━━━━━━━━━━━━━━━━━\n` +
      `🌠 Năm ${yf0.targetYear} (${yf0.tuoiMu} tuổi mụ): Sao ${yf0.sao.name} (${yf0.sao.level}) | Hạn ${yf0.han.name} | ${yf0.tamTai.label} | ${yf0.kimLau.label}\n` +
      `🌠 Năm ${yf1.targetYear} (${yf1.tuoiMu} tuổi mụ): Sao ${yf1.sao.name} (${yf1.sao.level}) | Hạn ${yf1.han.name} | ${yf1.tamTai.label} | ${yf1.kimLau.label}\n` +
      `━━━━━━━━━━━━━━━━━━━━\n` +
      `🌟 ${h.goldenAdvice}`;

    try {
      const res = await fetch('/api/zalo/send', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: msg })
      });
      const data = await res.json();
      if (data.ok) {
        alert('✅ Đã gửi Tóm tắt Tử Vi Trọn Đời & Sao Hạn sang Zalo của anh thành công!');
      } else {
        alert('⚠️ Chưa gửi được sang Zalo: ' + (data.error || 'Anh kiểm tra cấu hình Zalo nhé!'));
      }
    } catch (e) {
      alert('Không kết nối được máy chủ gửi Zalo.');
    }
  }

  // ==================== TRÒ CHUYỆN TRỢ LÝ AI (TÂM LINH & LỊCH LÀM VIỆC) ====================
  function renderChatTab() {
    const box = document.getElementById('chatMessagesBox');
    if (!box) return;
    if (!state.chatHistory || state.chatHistory.length === 0) {
      const sp = LunarSpiritualEngine.getUserSpiritualProfile(state.profile);
      state.chatHistory = [
        {
          role: 'bot',
          text: `Dạ em chào ${sp.name}! Em là Trợ lý riêng về Lịch Làm Việc & Tử Vi – Tâm Linh (tuổi ${sp.tuoiCanChi} • ${sp.napAm.name}) của anh ạ.\n\nAnh có thể trò chuyện tự nhiên với em ngay tại đây (hoặc nhắn trực tiếp vào Zalo Bot Troly-tu trên điện thoại mọi lúc mọi nơi) về:\n• Lịch làm việc hôm nay, tuần này, thêm việc mới ("Nhắc anh 15h ngày mai...") hoặc tích hoàn thành ("Xong 1").\n• Tử vi trọn đời, Sao hạn Cửu Diệu, Tam Tai – Kim Lâu, xem ngày tốt xấu theo tuổi, ngày Rằm/Mùng 1 và các bài Văn khấn cổ truyền!\n\nAnh bấm 1 nút gợi ý bên dưới hoặc gõ câu hỏi để bắt đầu trò chuyện nhé!`
        }
      ];
    }
    box.innerHTML = state.chatHistory.map((m) => `
      <div class="chat-bubble ${m.role === 'user' ? 'user' : 'bot'}">${escapeHTML(m.text)}</div>
    `).join('');
    box.scrollTop = box.scrollHeight;
  }

  function sendQuickChat(text) {
    const inp = document.getElementById('chatInputField');
    if (inp) inp.value = text;
    sendChatMessage(text);
  }

  function submitChatForm(e) {
    e.preventDefault();
    const inp = document.getElementById('chatInputField');
    const txt = (inp?.value || '').trim();
    if (!txt) return;
    inp.value = '';
    sendChatMessage(txt);
  }

  function generateOfflineChatReply(txt) {
    const low = txt.toLowerCase();
    const now = new Date();
    const sp = LunarSpiritualEngine.getUserSpiritualProfile(state.profile);
    const todayA = LunarSpiritualEngine.analyzeDayForUser(now.getDate(), now.getMonth() + 1, now.getFullYear(), state.profile);
    const todayIso = formatIsoDate(now);

    // Thêm việc nhanh ngoại tuyến (+ ...)
    if (txt.startsWith('+') || /^(nhắc|nhac|thêm việc|them viec)/i.test(txt)) {
      const cleanTitle = txt.replace(/^(\+|nhắc\s+anh|nhac\s+anh|nhắc|nhac|thêm\s+việc|them\s+viec)\s*/i, '').trim();
      if (cleanTitle.length >= 2) {
        const newTask = {
          id: 'chat_off_' + Date.now(),
          title: cleanTitle,
          category: 'Cá nhân & Gia đình',
          priority: 'high',
          dueDate: todayIso,
          dueTime: `${String((now.getHours() + 1) % 24).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`,
          recurrence: 'none',
          remindBefore: 15,
          subtasks: [],
          desc: 'Thêm nhanh từ Trợ Lý Trò Chuyện',
          completed: false,
          createdAt: Date.now()
        };
        state.tasks.unshift(newTask);
        saveData();
        renderAll();
        return `✅ Đã ghi nhận ngay vào lịch làm việc!\n📌 ${cleanTitle}\n⏰ Hạn mặc định: ${newTask.dueTime} hôm nay (${formatDisplayDate(todayIso)}).`;
      }
    }

    // Xem ngày dd/mm/yyyy
    const mDate = low.match(/(\d{1,2})[/-](\d{1,2})(?:[/-](\d{4}))?/);
    if (mDate && /(ngày|ngay|tốt|tot|xấu|xau|âm|am|xem|đổi|doi)/.test(low)) {
      const dd = parseInt(mDate[1], 10);
      const mm = parseInt(mDate[2], 10);
      const yy = parseInt(mDate[3] || now.getFullYear(), 10);
      const a = LunarSpiritualEngine.analyzeDayForUser(dd, mm, yy, state.profile);
      const hrs = a.gioHoangDao.filter((h) => h.isBestForUser).slice(0, 4).map((h) => `${h.chiName} (${h.timeRange})`).join(', ');
      return `📜 Kết quả tra ngày ${String(dd).padStart(2, '0')}/${String(mm).padStart(2, '0')}/${yy} cho tuổi ${sp.tuoiCanChi} (${sp.napAm.name}):\n🌕 Âm lịch: ${a.lunar.day}/${a.lunar.month} năm ${a.dayInfo.year.name} (Ngày ${a.dayInfo.day.name} • Trực ${a.truc.name})\n☯️ Đánh giá: ${a.overallVerdict} (${a.score}/100 điểm)\n⏰ Giờ Hoàng Đạo hợp tuổi: ${hrs}\n🧭 Tài Thần: ${a.huong.taiThan} | Hỷ Thần: ${a.huong.hyThan}`;
    }

    // Văn khấn
    if (/(văn khấn|van khan|bài khấn|bai khan|cúng|cung)/.test(low)) {
      return `🙏 VĂN KHẤN MÙNG 1 / NGÀY RẰM (GIA TIÊN & THẦN LINH)\nNam mô A Di Đà Phật! (3 lần)\nCon kính lạy chín phương Trời, mười phương Chư Phật, Hoàng Thiên Hậu Thổ chư vị Tôn thần và Gia tiên tiền tổ nội ngoại.\nTín chủ con là: ${sp.name} (tuổi ${sp.tuoiCanChi}).\nHôm nay ngày ${todayA.lunar.day}/${todayA.lunar.month} năm ${todayA.dayInfo.year.name}, con thành tâm sửa biện hương hoa lễ vật dâng lên trước án, cầu xin phù hộ toàn gia bình an, sức khỏe dồi dào, công việc hanh thông, tài lộc vượng tiến.\nNam mô A Di Đà Phật! (3 lần)`;
    }

    // Tử vi & Sao hạn
    if (/(tử vi|tu vi|trọn đời|tron doi|sao hạn|sao han|tam tai|kim lâu|kim lau)/.test(low)) {
      const h = LunarSpiritualEngine.getLifetimeHoroscope(state.profile, now.getFullYear());
      const y0 = h.yearlyForecasts[0];
      const y1 = h.yearlyForecasts[1];
      return `☯️ TỬ VI & SAO HẠN CỦA ${sp.name.toUpperCase()} (${sp.tuoiCanChi} - ${sp.napAm.name}):\n• Năm ${y0.targetYear} (${y0.tuoiMu} tuổi mụ): Sao ${y0.sao.name} (${y0.sao.level}) | Hạn ${y0.han.name} | ${y0.tamTai.label} | ${y0.kimLau.label}\n• Năm ${y1.targetYear} (${y1.tuoiMu} tuổi mụ): Sao ${y1.sao.name} (${y1.sao.level}) | Hạn ${y1.han.name} | ${y1.tamTai.label}\n💡 Mở tab "☯️ Tử Vi Trọn Đời & Tâm Linh" để xem đầy đủ 8 mục chi tiết!`;
    }

    // Rằm & Mùng 1
    if (/(rằm|ram|mùng 1|mung 1)/.test(low)) {
      const ms = LunarSpiritualEngine.getUpcomingLunarMilestones(now, 40).slice(0, 3);
      return `🌕 Lịch Rằm & Mùng 1 sắp tới:\n` + ms.map((m) => `• ${m.icon} ${m.title} → ${m.solarDateStr} (${m.daysLeft === 0 ? 'Hôm nay' : 'Còn ' + m.daysLeft + ' ngày'})`).join('\n');
    }

    // Công việc hôm nay / tuần này
    if (/(hôm nay|hom nay|việc|viec|lịch|lich|tuần|tuan)/.test(low)) {
      const pending = state.tasks.filter((t) => !t.completed);
      if (pending.length === 0) return '✅ Hiện bạn không có công việc nào tồn đọng!';
      return `📋 Danh sách công việc đang cần xử lý (${pending.length} việc):\n` +
        pending.slice(0, 6).map((t, i) => `  ${i + 1}. [${formatDisplayDate(t.dueDate)} ${t.dueTime}] ${t.title}`).join('\n');
    }

    return `👋 Xin chào ${sp.name}! Hôm nay là ${formatDisplayDate(todayIso)} (Âm lịch: ${todayA.lunar.day}/${todayA.lunar.month} năm ${todayA.dayInfo.year.name}, độ hợp tuổi ${sp.tuoiCanChi}: ${todayA.score}/100).\nBạn có thể hỏi: "Hôm nay có việc gì?", "Tử vi & sao hạn năm nay", "Rằm & Mùng 1 sắp tới", "Văn khấn Mùng 1", "Xem ngày 15/12/2026" hoặc gõ "+ Tên công việc" để ghi việc ngay!`;
  }

  async function sendChatMessage(txt) {
    state.chatHistory.push({ role: 'user', text: txt });
    state.chatHistory.push({ role: 'bot', text: '⏳ Em đang tra cứu và trả lời...' });
    renderChatTab();

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: txt,
          history: state.chatHistory.slice(-8, -1)
        })
      });
      const data = await res.json();
      state.chatHistory.pop();
      if (data.ok && data.reply) {
        state.chatHistory.push({ role: 'bot', text: data.reply });
        if (data.mutated) {
          await loadData();
          renderAll();
        } else {
          renderChatTab();
        }
      } else {
        state.chatHistory.push({ role: 'bot', text: generateOfflineChatReply(txt) });
        renderChatTab();
      }
    } catch (err) {
      state.chatHistory.pop();
      state.chatHistory.push({ role: 'bot', text: generateOfflineChatReply(txt) });
      renderChatTab();
    }
  }

  function runAuspiciousDayFinder() {
    const container = document.getElementById('auspiciousFinderResults');
    if (!container) return;
    const purpose = document.getElementById('finderPurposeSelect')?.value || 'ky_hop_dong';
    const daysAhead = parseInt(document.getElementById('finderDaysAhead')?.value, 10) || 60;
    const scan = LunarSpiritualEngine.findBestDaysForPurpose(purpose, daysAhead, state.profile, new Date());

    if (!scan.results || scan.results.length === 0) {
      container.innerHTML = `<div style="padding:14px;color:var(--text-muted);font-size:13px;">Không tìm thấy ngày phù hợp trong khoảng thời gian này. Anh hãy thử mở rộng lên 90 ngày tới.</div>`;
      return;
    }

    container.innerHTML = scan.results.map((item, idx) => `
      <div class="auspicious-card">
        <div>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;">
            <span class="badge" style="background:#10b981;color:#fff;">🏆 TOP ${idx + 1} • ${item.score}/100 điểm</span>
            <span style="font-size:11px;font-weight:700;color:var(--primary);">
              ${item.daysLeft === 0 ? 'Hôm nay' : `Còn ${item.daysLeft} ngày`}
            </span>
          </div>
          <div style="font-size:16px;font-weight:800;color:#1e1b4b;">
            ${item.weekday}, ${item.solarDateStr}
          </div>
          <div style="font-size:12px;color:#d97706;font-weight:700;margin-bottom:8px;">
            🌕 Âm lịch: ${item.lunarDateStr} • Ngày ${item.dayCanChi}
          </div>
          <div style="font-size:12px;color:#334155;display:flex;flex-direction:column;gap:3px;margin-bottom:8px;">
            ${item.reasons.map((r) => `<div>✓ ${escapeHTML(r)}</div>`).join('')}
          </div>
          <div style="font-size:11px;color:#065f46;background:#ecfdf5;padding:7px 9px;border-radius:6px;">
            <strong>⏰ Giờ Hoàng Đạo hợp tuổi:</strong> ${item.bestHours.map((h) => `${h.chiName} (${h.timeRange})`).join(', ')}<br/>
            <strong>🧭 Tài Thần:</strong> ${item.huong.taiThan} • <strong>Hỷ Thần:</strong> ${item.huong.hyThan}
          </div>
        </div>
        <button class="btn btn-sm btn-primary" style="width:100%;" onclick="App.scheduleTaskOnDate('${item.isoDate}', '${escapeHTML(scan.purposeLabel)}')">
          ➕ Lên lịch công việc vào ngày này
        </button>
      </div>
    `).join('');
  }

  function scheduleTaskOnDate(isoDate, purposeLabel) {
    openTaskModal();
    document.getElementById('taskDueDate').value = isoDate;
    document.getElementById('taskTitle').value = `${purposeLabel} (Ngày Đại Cát hợp tuổi)`;
    document.getElementById('taskPriority').value = 'high';
  }

  // ==================== NAVIGATION & MODALS ====================
  function switchTab(tabId, quickFilter = null) {
    state.ui.activeTab = tabId;
    document.querySelectorAll('.tab-section').forEach((sec) => {
      sec.classList.toggle('active', sec.id === `tab-${tabId}`);
    });
    document.querySelectorAll('.nav-btn, .mob-nav-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.getAttribute('data-tab') === tabId);
    });

    if (tabId === 'tasks' && quickFilter) {
      const sel = document.getElementById('taskFilterStatus');
      if (sel) sel.value = quickFilter;
    }

    renderAll();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function openModal(id) {
    document.getElementById(id)?.classList.add('open');
  }

  function closeModal(id) {
    document.getElementById(id)?.classList.remove('open');
  }

  // CRUD Công việc
  function openTaskModal(taskId = null) {
    const form = document.getElementById('taskForm');
    form.reset();

    if (taskId) {
      const t = state.tasks.find((item) => item.id === taskId);
      if (!t) return;
      document.getElementById('taskModalTitle').textContent = '✎ Chỉnh Sửa Công Việc';
      document.getElementById('taskId').value = t.id;
      document.getElementById('taskTitle').value = t.title;
      document.getElementById('taskAssignee').value = t.assignee || '';
      document.getElementById('taskCategory').value = t.category;
      document.getElementById('taskPriority').value = t.priority;
      document.getElementById('taskDueDate').value = t.dueDate;
      document.getElementById('taskDueTime').value = t.dueTime;
      document.getElementById('taskRecurrence').value = t.recurrence || 'none';
      document.getElementById('taskRemindBefore').value = String(t.remindBefore || 0);
      document.getElementById('taskSubtasks').value = (t.subtasks || []).map((s) => s.text).join('\n');
      document.getElementById('taskDesc').value = t.desc || '';
    } else {
      document.getElementById('taskModalTitle').textContent = '➕ Thêm Công Việc & Lịch Nhắc Mới';
      document.getElementById('taskId').value = '';
      document.getElementById('taskAssignee').value = '';
      document.getElementById('taskSubtasks').value = '';
      document.getElementById('taskDueDate').value = formatIsoDate(new Date());
      document.getElementById('taskDueTime').value = '08:00';
    }
    openModal('taskModal');
  }

  function openTaskModalForSelectedDate() {
    openTaskModal();
    document.getElementById('taskDueDate').value = state.ui.selectedDateStr;
  }

  function saveTask(e) {
    e.preventDefault();
    const id = document.getElementById('taskId').value;
    const existingTask = id ? state.tasks.find((t) => t.id === id) : null;
    const oldSubMap = {};
    if (existingTask && Array.isArray(existingTask.subtasks)) {
      existingTask.subtasks.forEach((s) => { oldSubMap[s.text] = s.done; });
    }
    const rawSubs = (document.getElementById('taskSubtasks')?.value || '')
      .split('\n')
      .map((line) => line.trim())
      .filter(Boolean);
    const subtasks = rawSubs.map((txt) => ({ text: txt, done: !!oldSubMap[txt] }));

    const taskObj = {
      id: id || 'task_' + Date.now(),
      title: document.getElementById('taskTitle').value.trim(),
      assignee: (document.getElementById('taskAssignee')?.value || '').trim(),
      category: document.getElementById('taskCategory').value,
      priority: document.getElementById('taskPriority').value,
      dueDate: document.getElementById('taskDueDate').value,
      dueTime: document.getElementById('taskDueTime').value,
      recurrence: document.getElementById('taskRecurrence').value,
      remindBefore: parseInt(document.getElementById('taskRemindBefore').value, 10) || 0,
      subtasks,
      desc: document.getElementById('taskDesc').value.trim(),
      completed: false,
      createdAt: Date.now()
    };

    if (id) {
      const idx = state.tasks.findIndex((t) => t.id === id);
      if (idx !== -1) {
        taskObj.completed = state.tasks[idx].completed;
        state.tasks[idx] = taskObj;
      }
    } else {
      state.tasks.unshift(taskObj);
    }

    saveData();
    closeModal('taskModal');
    renderAll();
  }

  function computeNextRecurringDate(dueDateStr, recurrence) {
    const cur = parseIsoDate(dueDateStr);
    if (recurrence === 'daily') {
      cur.setDate(cur.getDate() + 1);
      return formatIsoDate(cur);
    }
    if (recurrence === 'weekly') {
      cur.setDate(cur.getDate() + 7);
      return formatIsoDate(cur);
    }
    if (recurrence === 'monthly_solar') {
      const targetDay = cur.getDate();
      cur.setMonth(cur.getMonth() + 1);
      cur.setDate(targetDay);
      return formatIsoDate(cur);
    }
    if (recurrence === 'yearly_solar') {
      cur.setFullYear(cur.getFullYear() + 1);
      return formatIsoDate(cur);
    }
    if (recurrence === 'monthly_lunar') {
      const l = LunarSpiritualEngine.convertSolar2Lunar(cur.getDate(), cur.getMonth() + 1, cur.getFullYear());
      let nextM = l.month + 1;
      let nextY = l.year;
      if (nextM > 12) {
        nextM = 1;
        nextY += 1;
      }
      let s = LunarSpiritualEngine.convertLunar2Solar(l.day, nextM, nextY, 0);
      if (s.year === 0 && l.day === 30) {
        s = LunarSpiritualEngine.convertLunar2Solar(29, nextM, nextY, 0);
      }
      if (s.year > 0) {
        return formatIsoDate(new Date(s.year, s.month - 1, s.day));
      }
    }
    return dueDateStr;
  }

  function toggleTaskComplete(taskId) {
    const t = state.tasks.find((item) => item.id === taskId);
    if (!t) return;

    if (!t.completed && t.recurrence && t.recurrence !== 'none') {
      // Nếu là việc lặp lại định kỳ, tự động đẩy sang kỳ kế tiếp
      const nextDate = computeNextRecurringDate(t.dueDate, t.recurrence);
      t.dueDate = nextDate;
      alert(`✅ Đã hoàn thành kỳ hiện tại! Công việc định kỳ "${t.title}" đã được tự động chuyển sang kỳ nhắc tiếp theo: ngày ${formatDisplayDate(nextDate)}.`);
    } else {
      t.completed = !t.completed;
    }

    saveData();
    renderAll();
  }

  function deleteTask(taskId) {
    if (!confirm('Anh có chắc muốn xóa công việc này?')) return;
    state.tasks = state.tasks.filter((t) => t.id !== taskId);
    saveData();
    renderAll();
  }

  // CRUD Sự kiện & Sinh nhật
  function openEventModal(eventId = null) {
    const form = document.getElementById('eventForm');
    form.reset();

    if (eventId) {
      const ev = state.events.find((item) => item.id === eventId);
      if (!ev) return;
      document.getElementById('eventModalTitle').textContent = '✎ Chỉnh Sửa Ngày Quan Trọng';
      document.getElementById('eventId').value = ev.id;
      document.getElementById('eventTitle').value = ev.title;
      document.getElementById('eventType').value = ev.type;
      document.getElementById('eventCalendarType').value = ev.calendarType;
      document.getElementById('eventDay').value = ev.day;
      document.getElementById('eventMonth').value = ev.month;
      document.getElementById('eventYear').value = ev.year || '';
      document.getElementById('eventRemindDays').value = String(ev.remindDays || 3);
      document.getElementById('eventNote').value = ev.note || '';
    } else {
      document.getElementById('eventModalTitle').textContent = '🎂 Thêm Sinh Nhật / Ngày Quan Trọng';
      document.getElementById('eventId').value = '';
    }
    openModal('eventModal');
  }

  function saveEvent(e) {
    e.preventDefault();
    const id = document.getElementById('eventId').value;
    const evObj = {
      id: id || 'ev_' + Date.now(),
      title: document.getElementById('eventTitle').value.trim(),
      type: document.getElementById('eventType').value,
      calendarType: document.getElementById('eventCalendarType').value,
      day: parseInt(document.getElementById('eventDay').value, 10),
      month: parseInt(document.getElementById('eventMonth').value, 10),
      year: parseInt(document.getElementById('eventYear').value, 10) || null,
      remindDays: parseInt(document.getElementById('eventRemindDays').value, 10) || 3,
      note: document.getElementById('eventNote').value.trim()
    };

    if (id) {
      const idx = state.events.findIndex((item) => item.id === id);
      if (idx !== -1) state.events[idx] = evObj;
    } else {
      state.events.unshift(evObj);
    }

    saveData();
    closeModal('eventModal');
    renderAll();
  }

  function deleteEvent(eventId) {
    if (!confirm('Anh có chắc muốn xóa ngày quan trọng này?')) return;
    state.events = state.events.filter((e) => e.id !== eventId);
    saveData();
    renderAll();
  }

  // Hồ sơ Bản mệnh (Tuổi thật của tôi)
  function openProfileModal() {
    const p = state.profile;
    document.getElementById('profName').value = p.name || 'Anh Quốc Tú';
    document.getElementById('profGender').value = p.gender || 'Nam';
    document.getElementById('profCalendarType').value = p.calendarType || 'solar';
    document.getElementById('profDay').value = p.birthDay || 15;
    document.getElementById('profMonth').value = p.birthMonth || 8;
    document.getElementById('profYear').value = p.birthYear || 1985;
    document.getElementById('profHourChi').value = String(p.birthHourChi !== undefined ? p.birthHourChi : -1);
    openModal('profileModal');
  }

  function saveProfile(e) {
    e.preventDefault();
    state.profile = {
      name: document.getElementById('profName').value.trim() || 'Anh Quốc Tú',
      gender: document.getElementById('profGender').value,
      calendarType: document.getElementById('profCalendarType').value,
      birthDay: parseInt(document.getElementById('profDay').value, 10),
      birthMonth: parseInt(document.getElementById('profMonth').value, 10),
      birthYear: parseInt(document.getElementById('profYear').value, 10),
      birthHourChi: parseInt(document.getElementById('profHourChi').value, 10)
    };
    saveData();
    closeModal('profileModal');
    renderAll();
  }

  // ==================== CHUÔNG BÁO & THÔNG BÁO ĐẨY (PUSH NOTIFICATION) ====================
  function playChimeSound() {
    try {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (!AudioContextClass) return;
      if (!audioCtx) audioCtx = new AudioContextClass();
      if (audioCtx.state === 'suspended') audioCtx.resume();

      const now = audioCtx.currentTime;
      const notes = [523.25, 659.25, 783.99, 1046.5]; // C5 - E5 - G5 - C6
      notes.forEach((freq, idx) => {
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(freq, now + idx * 0.16);
        gain.gain.setValueAtTime(0.001, now + idx * 0.16);
        gain.gain.exponentialRampToValueAtTime(0.25, now + idx * 0.16 + 0.04);
        gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.16 + 0.45);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(now + idx * 0.16);
        osc.stop(now + idx * 0.16 + 0.5);
      });
    } catch (e) {
      console.warn('Audio error:', e);
    }
  }

  function triggerAlarmBanner(title, desc, timeStr, taskId = null) {
    state.ui.activeAlarmTaskId = taskId;
    document.getElementById('alarmTitleLabel').textContent = title;
    document.getElementById('alarmDescLabel').textContent = desc || 'Đã đến giờ thực hiện kế hoạch công việc.';
    document.getElementById('alarmTimeLabel').textContent = timeStr;
    document.getElementById('alarmOverlay').classList.add('active');

    playChimeSound();
    if (alarmInterval) clearInterval(alarmInterval);
    alarmInterval = setInterval(playChimeSound, 4500);

    // Gửi Push Notification hệ điều hành / điện thoại
    if ('Notification' in window && Notification.permission === 'granted') {
      try {
        new Notification(`🔔 ${title}`, {
          body: desc || `Hạn lúc ${timeStr}`,
          icon: './icon.svg'
        });
      } catch (e) {}
    }
  }

  function dismissAlarm(action) {
    if (alarmInterval) {
      clearInterval(alarmInterval);
      alarmInterval = null;
    }
    document.getElementById('alarmOverlay').classList.remove('active');

    const taskId = state.ui.activeAlarmTaskId;
    if (action === 'done' && taskId) {
      toggleTaskComplete(taskId);
    } else if (action === 'snooze' && taskId) {
      const t = state.tasks.find((item) => item.id === taskId);
      if (t) {
        const snoozeDate = new Date(Date.now() + 10 * 60 * 1000);
        t.dueDate = formatIsoDate(snoozeDate);
        t.dueTime = `${String(snoozeDate.getHours()).padStart(2, '0')}:${String(snoozeDate.getMinutes()).padStart(2, '0')}`;
        saveData();
        renderAll();
      }
    }
    state.ui.activeAlarmTaskId = null;
  }

  function startReminderMonitor() {
    setInterval(() => {
      const now = new Date();
      const nowMs = now.getTime();

      state.tasks.forEach((t) => {
        if (t.completed) return;
        const [y, m, d] = t.dueDate.split('-').map(Number);
        const [hh, mm] = (t.dueTime || '08:00').split(':').map(Number);
        const targetDate = new Date(y, m - 1, d, hh, mm, 0);
        const triggerMs = targetDate.getTime() - (t.remindBefore || 0) * 60 * 1000;

        const alarmKey = `${t.id}_${t.dueDate}_${t.dueTime}`;
        if (!state.firedAlarms[alarmKey] && nowMs >= triggerMs && nowMs - triggerMs <= 120000) {
          state.firedAlarms[alarmKey] = true;
          triggerAlarmBanner(t.title, `${t.category} • ${t.desc || ''}`, `${t.dueTime} (${formatDisplayDate(t.dueDate)})`, t.id);
        }
      });
    }, 15000);
  }

  async function requestNotificationPermission() {
    if (!('Notification' in window)) {
      alert('Trình duyệt này không hỗ trợ Web Notification, nhưng Chuông báo âm thanh trong ứng dụng vẫn hoạt động bình thường.');
      return;
    }
    const perm = await Notification.requestPermission();
    if (perm === 'granted') {
      testAlarmAndNotification();
    } else {
      alert('Anh vui lòng bật cho phép Thông báo trong cài đặt trình duyệt để nhận thông báo đẩy nhé!');
    }
  }

  function testAlarmAndNotification() {
    const sp = LunarSpiritualEngine.getUserSpiritualProfile(state.profile);
    triggerAlarmBanner(
      `Kiểm tra Chuông nhắc việc cho ${sp.name}`,
      `Chuông báo âm thanh & Thông báo đẩy đã hoạt động tốt! Bản mệnh: ${sp.tuoiCanChi} - ${sp.napAm.name}.`,
      'Ngay bây giờ',
      null
    );
  }

  // ==================== SỔ GHI CHÚ NHANH & NHẬP BẰNG GIỌNG NÓI ====================
  function setNoteCategory(cat) {
    state.ui.noteCategory = cat;
    document.querySelectorAll('#noteCategoryChips .chip').forEach((btn) => {
      btn.classList.toggle('active', btn.getAttribute('data-cat') === cat);
    });
    renderNotesTab();
  }

  function renderNotesTab() {
    const container = document.getElementById('notesGridContainer');
    if (!container) return;
    const cat = state.ui.noteCategory || 'all';
    const q = (document.getElementById('noteSearchInput')?.value || '').trim().toLowerCase();

    const filtered = (state.notes || []).filter((n) => {
      if (cat !== 'all' && n.category !== cat) return false;
      if (q) {
        const hay = `${n.title} ${n.content} ${n.category}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    }).sort((a, b) => {
      if (!!a.pinned !== !!b.pinned) return a.pinned ? -1 : 1;
      return (b.updatedAt || 0) - (a.updatedAt || 0);
    });

    if (filtered.length === 0) {
      container.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:32px;color:var(--text-muted);">Chưa có ghi chú nào. Anh bấm "+ Thêm Ghi Chú Mới" để lưu nhanh biên bản họp, số liệu hoặc ý tưởng nhé!</div>`;
      return;
    }

    container.innerHTML = filtered.map((n) => {
      const dt = new Date(n.updatedAt || Date.now());
      const dtStr = `${String(dt.getDate()).padStart(2, '0')}/${String(dt.getMonth() + 1).padStart(2, '0')}/${dt.getFullYear()} ${String(dt.getHours()).padStart(2, '0')}:${String(dt.getMinutes()).padStart(2, '0')}`;
      return `
        <div class="note-card ${n.pinned ? 'pinned' : ''}">
          <div>
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:6px;">
              <div class="note-title">${n.pinned ? '📌 ' : ''}${escapeHTML(n.title)}</div>
              <span class="badge badge-cat" style="flex-shrink:0;">${escapeHTML(n.category)}</span>
            </div>
            <div class="note-content">${escapeHTML(n.content)}</div>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;border-top:1px solid var(--border-color);padding-top:10px;margin-top:4px;gap:6px;flex-wrap:wrap;">
            <span style="font-size:11px;color:var(--text-muted);">🕒 ${dtStr}</span>
            <div style="display:flex;gap:4px;">
              <button class="icon-btn" onclick="App.togglePinNote('${n.id}')" title="${n.pinned ? 'Bỏ ghim' : 'Ghim lên đầu'}">📌</button>
              <button class="icon-btn" onclick="App.convertNoteToTask('${n.id}')" title="Chuyển thành Công việc nhắc hạn">➡️</button>
              <button class="icon-btn" onclick="App.openNoteModal('${n.id}')" title="Sửa ghi chú">✎</button>
              <button class="icon-btn" onclick="App.deleteNote('${n.id}')" title="Xóa ghi chú">🗑️</button>
            </div>
          </div>
        </div>
      `;
    }).join('');
  }

  function openNoteModal(noteId = null) {
    document.getElementById('noteForm').reset();
    if (noteId) {
      const n = (state.notes || []).find((x) => x.id === noteId);
      if (!n) return;
      document.getElementById('noteModalTitle').textContent = '✎ Chỉnh Sửa Ghi Chú';
      document.getElementById('noteId').value = n.id;
      document.getElementById('noteTitle').value = n.title;
      document.getElementById('noteCategory').value = n.category;
      document.getElementById('notePinned').checked = !!n.pinned;
      document.getElementById('noteContent').value = n.content;
    } else {
      document.getElementById('noteModalTitle').textContent = '📝 Thêm Ghi Chú / Biên Bản Nhanh';
      document.getElementById('noteId').value = '';
    }
    openModal('noteModal');
  }

  function saveNote(e) {
    e.preventDefault();
    const id = document.getElementById('noteId').value;
    const obj = {
      id: id || 'note_' + Date.now(),
      title: document.getElementById('noteTitle').value.trim(),
      category: document.getElementById('noteCategory').value,
      pinned: document.getElementById('notePinned').checked,
      content: document.getElementById('noteContent').value.trim(),
      updatedAt: Date.now()
    };
    if (!Array.isArray(state.notes)) state.notes = [];
    if (id) {
      const idx = state.notes.findIndex((x) => x.id === id);
      if (idx !== -1) state.notes[idx] = obj;
    } else {
      state.notes.unshift(obj);
    }
    saveData();
    closeModal('noteModal');
    renderAll();
  }

  function togglePinNote(noteId) {
    const n = (state.notes || []).find((x) => x.id === noteId);
    if (!n) return;
    n.pinned = !n.pinned;
    saveData();
    renderAll();
  }

  function deleteNote(noteId) {
    if (!confirm('Anh có chắc muốn xóa ghi chú này?')) return;
    state.notes = (state.notes || []).filter((x) => x.id !== noteId);
    saveData();
    renderAll();
  }

  function convertNoteToTask(noteId) {
    const n = (state.notes || []).find((x) => x.id === noteId);
    if (!n) return;
    openTaskModal();
    document.getElementById('taskTitle').value = n.title;
    document.getElementById('taskDesc').value = n.content;
    if (['Tài chính - Kế toán', 'Công trường - Dự án', 'Đầu tư - Chứng khoán', 'Cá nhân & Gia đình'].includes(n.category)) {
      document.getElementById('taskCategory').value = n.category;
    }
  }

  function startVoiceInput(targetInputId, btnId, append = false) {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      alert('Trình duyệt hiện tại chưa hỗ trợ nhập giọng nói trực tiếp. Anh nên mở bằng Chrome trên điện thoại hoặc máy tính (Edge/Chrome) để dùng tính năng đọc tiếng Việt 🎤 nhé!');
      return;
    }
    const btn = document.getElementById(btnId);
    const input = document.getElementById(targetInputId);
    if (!input) return;

    const recognition = new SpeechRec();
    recognition.lang = 'vi-VN';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    if (btn) btn.classList.add('listening');

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      if (append && input.value.trim()) {
        input.value = `${input.value.trim()}\n${transcript}`;
      } else {
        input.value = transcript;
      }
      input.focus();
    };
    recognition.onerror = (err) => {
      if (btn) btn.classList.remove('listening');
      if (err.error === 'not-allowed') {
        alert('Anh vui lòng cấp quyền Micro (Microphone) cho trình duyệt để đọc ghi chú bằng giọng nói nhé!');
      }
    };
    recognition.onend = () => {
      if (btn) btn.classList.remove('listening');
    };
    recognition.start();
  }

  // ==================== KẾT NỐI ĐIỆN THOẠI (QR) & SAO LƯU TỰ ĐỘNG ====================
  async function openPhoneConnectModal() {
    openModal('phoneConnectModal');
    let lanUrl = window.location.href;
    try {
      const res = await fetch('/api/info');
      if (res.ok) {
        const info = await res.json();
        if (info.lanUrl) lanUrl = info.lanUrl;
      }
    } catch (e) {}

    const urlLabel = document.getElementById('lanUrlText');
    if (urlLabel) urlLabel.textContent = lanUrl;

    const qrImg = document.getElementById('lanQrImage');
    if (qrImg) {
      qrImg.src = `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${encodeURIComponent(lanUrl)}`;
    }
    loadServerBackups();
  }

  async function loadServerBackups() {
    const el = document.getElementById('serverBackupsList');
    if (!el) return;
    try {
      const res = await fetch('/api/backups', { cache: 'no-store' });
      if (!res.ok) throw new Error('Offline');
      const data = await res.json();
      const files = data.backups || [];
      if (files.length === 0) {
        el.innerHTML = `<div style="font-size:12px;color:var(--text-muted);">Chưa có bản sao lưu nào. Anh bấm "🛡️ Lưu Bản Dự Phòng Ngay" để tạo bản đầu tiên.</div>`;
        return;
      }
      el.innerHTML = files.map((b) => `
        <div class="backup-item">
          <div>
            <strong>📄 ${escapeHTML(b.name)}</strong>
            <div style="color:var(--text-muted);font-size:11px;">Cập nhật: ${escapeHTML(b.modified)} • ${b.sizeKb} KB</div>
          </div>
          <button class="btn btn-sm btn-outline" onclick="App.restoreServerBackup('${escapeHTML(b.name)}')">♻️ Khôi phục</button>
        </div>
      `).join('');
    } catch (e) {
      el.innerHTML = `<div style="font-size:12px;color:var(--text-muted);">Chế độ ngoại tuyến — Anh có thể dùng nút "⬇️ Tải File Sao Lưu (.json)" ở trên.</div>`;
    }
  }

  async function triggerServerBackupNow() {
    try {
      const res = await fetch('/api/backups/create', { method: 'POST' });
      const data = await res.json();
      if (data.ok) {
        alert(`✅ Đã tạo bản sao lưu an toàn: ${data.filename}`);
        loadServerBackups();
      } else {
        alert('Lỗi tạo sao lưu: ' + (data.error || ''));
      }
    } catch (e) {
      alert('Không kết nối được máy chủ sao lưu.');
    }
  }

  async function restoreServerBackup(filename) {
    if (!confirm(`Anh có chắc muốn khôi phục toàn bộ dữ liệu từ bản sao lưu "${filename}"?`)) return;
    try {
      const res = await fetch('/api/backups/restore', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename })
      });
      const data = await res.json();
      if (data.ok) {
        await loadData();
        renderAll();
        closeModal('phoneConnectModal');
        alert(`✅ Đã khôi phục thành công dữ liệu từ bản ${filename}!`);
      } else {
        alert('Lỗi khôi phục: ' + (data.error || ''));
      }
    } catch (e) {
      alert('Lỗi kết nối máy chủ khi khôi phục.');
    }
  }

  // ==================== KẾT NỐI ZALO BOT NHẮC HẸN & BÁO CÁO HẰNG NGÀY ====================
  function showZaloStatus(msg, isError = false) {
    const el = document.getElementById('zaloStatusMsg');
    if (!el) return;
    el.style.display = 'block';
    el.style.background = isError ? '#fee2e2' : '#dcfce7';
    el.style.color = isError ? '#991b1b' : '#166534';
    el.style.border = `1px solid ${isError ? '#fca5a5' : '#86efac'}`;
    el.textContent = msg;
  }

  function openZaloModal() {
    const z = state.zalo || {};
    document.getElementById('zaloEnabled').checked = !!z.enabled;
    document.getElementById('zaloBotToken').value = z.botToken || '';
    document.getElementById('zaloChatId').value = z.chatId || '';
    if (document.getElementById('zaloGeminiKey')) {
      document.getElementById('zaloGeminiKey').value = z.geminiApiKey || '';
    }
    document.getElementById('zaloDailyBriefEnabled').checked = z.dailyBriefEnabled !== false;
    document.getElementById('zaloDailyBriefTime').value = z.dailyBriefTime || '07:00';
    document.getElementById('zaloTaskAlertEnabled').checked = z.taskAlertEnabled !== false;
    const statusEl = document.getElementById('zaloStatusMsg');
    if (statusEl) statusEl.style.display = 'none';
    openModal('zaloModal');
  }

  async function saveZaloSettings(e) {
    e.preventDefault();
    state.zalo = {
      enabled: document.getElementById('zaloEnabled').checked,
      botToken: document.getElementById('zaloBotToken').value.trim(),
      chatId: document.getElementById('zaloChatId').value.trim(),
      geminiApiKey: (document.getElementById('zaloGeminiKey')?.value || '').trim(),
      dailyBriefEnabled: document.getElementById('zaloDailyBriefEnabled').checked,
      dailyBriefTime: document.getElementById('zaloDailyBriefTime').value || '07:00',
      taskAlertEnabled: document.getElementById('zaloTaskAlertEnabled').checked
    };
    await saveData();
    renderProfileHeader();
    showZaloStatus('✅ Đã lưu cấu hình Zalo & Trợ lý AI thành công! Hệ thống sẽ tự động nhắn Zalo khi đến giờ báo cáo sáng, giờ hẹn công việc và trả lời trò chuyện 2 chiều.');
  }

  async function detectZaloChatId() {
    const token = document.getElementById('zaloBotToken').value.trim();
    if (!token) {
      showZaloStatus('⚠️ Anh vui lòng dán Zalo Bot Token vào ô phía trên trước nhé!', true);
      return;
    }
    showZaloStatus('⏳ Đang kết nối Zalo Bot API để tìm Chat ID của anh...');
    try {
      const res = await fetch('/api/zalo/detect-chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ botToken: token })
      });
      const data = await res.json();
      if (data.ok && data.chat_id) {
        document.getElementById('zaloChatId').value = data.chat_id;
        document.getElementById('zaloEnabled').checked = true;
        showZaloStatus(`✅ Đã tìm thấy Chat ID Zalo của "${data.display_name || 'anh'}": ${data.chat_id}. Anh bấm "💾 Lưu Cấu Hình Zalo" hoặc "🚀 Gửi Bản Tin Hôm Nay" để thử ngay nhé!`);
      } else {
        showZaloStatus(`❌ ${data.error || 'Không tìm thấy Chat ID. Anh nhớ nhắn 1 chữ tới con Bot trên Zalo trước khi bấm nút này!'}`, true);
      }
    } catch (err) {
      showZaloStatus(`❌ Lỗi kết nối máy chủ: ${err.message}`, true);
    }
  }

  function buildFullTodayZaloMessage() {
    const now = new Date();
    const todayIso = formatIsoDate(now);
    const weekdays = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];
    const spiritualSnippet = buildTodaySpiritualBriefSnippet();
    const pending = state.tasks.filter((t) => !t.completed);
    const overdue = pending.filter((t) => t.dueDate < todayIso);
    const dueToday = pending.filter((t) => t.dueDate === todayIso).sort((a, b) => a.dueTime.localeCompare(b.dueTime));
    const prioIcon = { urgent: '🔥', high: '⚡', normal: '📌', low: '🌱' };

    const lines = [
      `☀️ BẢN TIN CÔNG VIỆC & TÂM LINH HẰNG NGÀY`,
      `👤 ${state.profile.name} • 📅 ${weekdays[now.getDay()]}, ${formatDisplayDate(todayIso)}`,
      `━━━━━━━━━━━━━━━━━━━━`,
      spiritualSnippet,
      `━━━━━━━━━━━━━━━━━━━━`
    ];

    if (overdue.length > 0) {
      lines.push(`🚨 VIỆC QUÁ HẠN (${overdue.length}):`);
      overdue.forEach((t, i) => lines.push(`  ${i + 1}. ${prioIcon[t.priority] || '📌'} ${t.title} (Hạn: ${formatDisplayDate(t.dueDate)} ${t.dueTime})`));
      lines.push('');
    }

    if (dueToday.length > 0) {
      lines.push(`📋 CÔNG VIỆC HÔM NAY (${dueToday.length}):`);
      dueToday.forEach((t, i) => lines.push(`  ${i + 1}. ${prioIcon[t.priority] || '📌'} [${t.dueTime}] ${t.title} (${t.category})`));
      lines.push('');
    } else if (overdue.length === 0) {
      lines.push(`✅ Hôm nay không có công việc quá hạn hay gấp.`);
      lines.push('');
    }

    const milestones = LunarSpiritualEngine.getUpcomingLunarMilestones(now, 15).slice(0, 2);
    const upcomingEvents = state.events
      .map((e) => ({ ...e, occ: LunarSpiritualEngine.getNextOccurrenceOfEvent(e, now) }))
      .filter((e) => e.occ.daysLeft <= 7)
      .sort((a, b) => a.occ.daysLeft - b.occ.daysLeft);

    if (upcomingEvents.length > 0 || milestones.length > 0) {
      lines.push(`🎂 SỰ KIỆN & NGÀY RẰM / MÙNG 1 SẮP TỚI:`);
      upcomingEvents.forEach((e) => {
        const dStr = e.occ.daysLeft === 0 ? 'HÔM NAY!' : (e.occ.daysLeft === 1 ? 'NGÀY MAI!' : `Còn ${e.occ.daysLeft} ngày`);
        lines.push(`  • ${e.title} (${e.occ.nextSolarDateStr}) — ${dStr}`);
      });
      milestones.forEach((m) => {
        const dStr = m.daysLeft === 0 ? 'HÔM NAY!' : (m.daysLeft === 1 ? 'NGÀY MAI!' : `Còn ${m.daysLeft} ngày`);
        lines.push(`  • ${m.icon} ${m.title} (${m.solarDateStr}) — ${dStr}`);
      });
    }

    return lines.join('\n');
  }

  async function sendZaloDailyBriefNow() {
    const token = document.getElementById('zaloBotToken').value.trim();
    const chatId = document.getElementById('zaloChatId').value.trim();
    if (!token || !chatId) {
      showZaloStatus('⚠️ Cần nhập đầy đủ Zalo Bot Token và Chat ID trước khi gửi sang Zalo!', true);
      return;
    }
    showZaloStatus('⏳ Đang gửi Bản tin Công việc & Tâm linh hôm nay sang Zalo của anh...');
    try {
      const fullText = buildFullTodayZaloMessage();
      const res = await fetch('/api/zalo/send', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ botToken: token, chatId: chatId, text: fullText })
      });
      const data = await res.json();
      if (data.ok) {
        showZaloStatus('✅ Đã gửi Bản tin Công việc & Tâm linh hôm nay sang Zalo thành công! Anh mở Zalo kiểm tra ngay nhé.');
      } else {
        showZaloStatus(`❌ Zalo trả về lỗi: ${data.error || JSON.stringify(data)}`, true);
      }
    } catch (err) {
      showZaloStatus(`❌ Không kết nối được máy chủ gửi Zalo: ${err.message}`, true);
    }
  }

  async function copyBriefingForZaloCloud() {
    const text = buildFullTodayZaloMessage();
    try {
      await navigator.clipboard.writeText(text);
      showZaloStatus('✅ Đã sao chép Bản tin hôm nay! Anh chỉ cần mở Zalo ("Cloud của tôi" hoặc nhóm công việc) rồi nhấn Dán (Paste) là gửi được ngay.');
    } catch (e) {
      prompt('Anh sao chép nội dung bên dưới để dán vào Zalo:', text);
    }
  }

  function exportBackupJSON() {
    const dataStr = JSON.stringify({ profile: state.profile, tasks: state.tasks, events: state.events, notes: state.notes }, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Sao_Luu_Cong_Viec_Tam_Linh_${formatIsoDate(new Date())}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }

  function importBackupJSON(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (evt) => {
      try {
        const parsed = JSON.parse(evt.target.result);
        if (parsed.profile) state.profile = parsed.profile;
        if (Array.isArray(parsed.tasks)) state.tasks = parsed.tasks;
        if (Array.isArray(parsed.events)) state.events = parsed.events;
        if (Array.isArray(parsed.notes)) state.notes = parsed.notes;
        saveData();
        renderAll();
        closeModal('phoneConnectModal');
        alert('✅ Đã khôi phục & đồng bộ dữ liệu thành công!');
      } catch (err) {
        alert('File không hợp lệ!');
      }
    };
    reader.readAsText(file);
  }

  // Xuất toàn bộ công việc và ngày Rằm/Mùng 1 sang chuẩn Lịch Điện Thoại (.ics) cho iPhone / Android
  function exportTasksToICS() {
    const lines = [
      'BEGIN:VCALENDAR',
      'VERSION:2.0',
      'PRODID:-//QuocTuSmartAssistant//VN',
      'CALSCALE:GREGORIAN',
      'METHOD:PUBLISH'
    ];

    state.tasks.filter((t) => !t.completed).forEach((t) => {
      const dClean = t.dueDate.replace(/-/g, '');
      const tClean = (t.dueTime || '08:00').replace(':', '') + '00';
      lines.push(
        'BEGIN:VEVENT',
        `UID:${t.id}@quoctu.assistant`,
        `DTSTART:${dClean}T${tClean}`,
        `DTEND:${dClean}T${tClean}`,
        `SUMMARY:[${t.category}] ${t.title}`,
        `DESCRIPTION:${(t.desc || '').replace(/\n/g, '\\n')}`,
        'BEGIN:VALARM',
        'TRIGGER:-PT15M',
        'ACTION:DISPLAY',
        'DESCRIPTION:Nhắc việc',
        'END:VALARM',
        'END:VEVENT'
      );
    });

    const milestones = LunarSpiritualEngine.getUpcomingLunarMilestones(new Date(), 60);
    milestones.forEach((m, idx) => {
      const dClean = m.isoDate.replace(/-/g, '');
      lines.push(
        'BEGIN:VEVENT',
        `UID:lunar_${idx}_${dClean}@quoctu.assistant`,
        `DTSTART:${dClean}T070000`,
        `DTEND:${dClean}T080000`,
        `SUMMARY:${m.icon} ${m.title}`,
        `DESCRIPTION:${m.note}`,
        'BEGIN:VALARM',
        'TRIGGER:-PT12H',
        'ACTION:DISPLAY',
        'DESCRIPTION:Nhắc lịch Rằm / Mùng 1 Âm lịch',
        'END:VALARM',
        'END:VEVENT'
      );
    });

    lines.push('END:VCALENDAR');
    const blob = new Blob([lines.join('\r\n')], { type: 'text/calendar;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Lich_Cong_Viec_Tam_Linh_Quoc_Tu.ics`;
    a.click();
    URL.revokeObjectURL(url);
  }

  function escapeHTML(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  document.addEventListener('DOMContentLoaded', init);

  return {
    switchTab,
    setTaskCategory,
    setNoteCategory,
    setHolidayFilter,
    renderTasksTab,
    renderNotesTab,
    setCalendarViewMode,
    navigateCalendar,
    goToTodayCalendar,
    selectCalendarDate,
    setSpiritualDateToday,
    renderSpiritualTab,
    runAuspiciousDayFinder,
    scheduleTaskOnDate,
    sendHoroscopeSummaryToZalo,
    submitChatForm,
    sendQuickChat,
    openModal,
    closeModal,
    openTaskModal,
    openTaskModalForSelectedDate,
    saveTask,
    toggleTaskComplete,
    toggleSubtask,
    deleteTask,
    openNoteModal,
    saveNote,
    togglePinNote,
    deleteNote,
    convertNoteToTask,
    startVoiceInput,
    openEventModal,
    saveEvent,
    deleteEvent,
    openProfileModal,
    saveProfile,
    dismissAlarm,
    requestNotificationPermission,
    testAlarmAndNotification,
    openPhoneConnectModal,
    loadServerBackups,
    triggerServerBackupNow,
    restoreServerBackup,
    openZaloModal,
    saveZaloSettings,
    detectZaloChatId,
    sendZaloDailyBriefNow,
    copyBriefingForZaloCloud,
    exportBackupJSON,
    importBackupJSON,
    exportTasksToICS
  };
})();
