const state = {
  workspaceRoot: "",
  currentDir: "",
  parentDir: null,
  destinations: [],
  roles: [],
  attachedFiles: new Map(), // path -> { name, is_excel }
  lastOutputRaw: "",
  pollTimer: null,
};

const $ = (id) => document.getElementById(id);

function showToast(msg, ms = 3200) {
  const el = $("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.add("hidden"), ms);
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/**
 * Bộ render Markdown an toàn (không cần thư viện ngoài, chống XSS):
 * Hỗ trợ: tiêu đề (#, ##, ###), bảng Markdown, khối code ```, in đậm/nghiêng, code nội dòng, gạch đầu dòng & đường kẻ ngang.
 */
function renderMarkdown(mdText) {
  const raw = String(mdText || "");
  const codeBlocks = [];
  let text = raw.replace(/```([\s\S]*?)```/g, (_, body) => {
    const idx = codeBlocks.length;
    codeBlocks.push(`<pre>${escapeHtml(body.replace(/^\w+\n/, ""))}</pre>`);
    return `@@CODEBLOCK_${idx}@@`;
  });

  const lines = text.split(/\r?\n/);
  const out = [];
  let i = 0;

  const fmtInline = (s) =>
    escapeHtml(s)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/\*([^*]+)\*/g, "<em>$1</em>");

  while (i < lines.length) {
    const line = lines[i];

    // Code block placeholder
    const cbMatch = line.trim().match(/^@@CODEBLOCK_(\d+)@@$/);
    if (cbMatch) {
      out.push(codeBlocks[Number(cbMatch[1])]);
      i++;
      continue;
    }

    // Horizontal rule
    if (/^\s*---+\s*$/.test(line)) {
      out.push("<hr/>");
      i++;
      continue;
    }

    // Headings
    const hMatch = line.match(/^(#{1,3})\s+(.+)$/);
    if (hMatch) {
      const lvl = hMatch[1].length;
      out.push(`<h${lvl}>${fmtInline(hMatch[2])}</h${lvl}>`);
      i++;
      continue;
    }

    // Markdown Table
    if (line.includes("|") && i + 1 < lines.length && /^\s*\|?[\s:-]+\|[\s|:-]*$/.test(lines[i + 1])) {
      const splitRow = (r) => r.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
      const headers = splitRow(line);
      i += 2;
      let tbl = "<table><thead><tr>" + headers.map((h) => `<th>${fmtInline(h)}</th>`).join("") + "</tr></thead><tbody>";
      while (i < lines.length && lines[i].includes("|") && lines[i].trim() !== "") {
        const cols = splitRow(lines[i]);
        tbl += "<tr>" + cols.map((c) => `<td>${fmtInline(c)}</td>`).join("") + "</tr>";
        i++;
      }
      tbl += "</tbody></table>";
      out.push(tbl);
      continue;
    }

    // Unordered list
    if (/^\s*[-*•]\s+/.test(line)) {
      let ul = "<ul>";
      while (i < lines.length && /^\s*[-*•]\s+/.test(lines[i])) {
        ul += `<li>${fmtInline(lines[i].replace(/^\s*[-*•]\s+/, ""))}</li>`;
        i++;
      }
      ul += "</ul>";
      out.push(ul);
      continue;
    }

    // Ordered list
    if (/^\s*\d+\.\s+/.test(line)) {
      let ol = "<ol>";
      while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
        ol += `<li>${fmtInline(lines[i].replace(/^\s*\d+\.\s+/, ""))}</li>`;
        i++;
      }
      ol += "</ol>";
      out.push(ol);
      continue;
    }

    if (line.trim() === "") {
      i++;
      continue;
    }

    out.push(`<p>${fmtInline(line)}</p>`);
    i++;
  }

  return out.join("\n") || "<p>(Không có nội dung)</p>";
}

function setOutput(title, meta, rawText, statusClass = "") {
  state.lastOutputRaw = rawText || "";
  $("output-title").textContent = title;
  $("output-meta").textContent = meta || "";
  const box = $("output-box");
  box.className = `output-box markdown-body ${statusClass}`;
  box.innerHTML = renderMarkdown(rawText || "");
}

async function fetchJson(url, opts = {}) {
  const res = await fetch(url, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

// ============================================================================
// 1. TRẠNG THÁI HỆ THỐNG & GIAO DIỆN SÁNG / TỐI
// ============================================================================
function initTheme() {
  const saved = localStorage.getItem("px_theme") || "dark";
  document.body.classList.toggle("light-theme", saved === "light");
  $("btn-theme").textContent = saved === "light" ? "🌙 Tối" : "☀️ Sáng";
}

function toggleTheme() {
  const isLight = document.body.classList.toggle("light-theme");
  localStorage.setItem("px_theme", isLight ? "light" : "dark");
  $("btn-theme").textContent = isLight ? "🌙 Tối" : "☀️ Sáng";
}

async function loadStatus() {
  const data = await fetchJson("/api/status");
  state.workspaceRoot = data.workspace_root;
  state.destinations = data.destinations;
  state.roles = data.roles;

  const pPlugin = $("pill-plugin");
  pPlugin.textContent = data.plugin_active ? "Phú Xuân OS: BẬT" : "Phú Xuân OS: Tắt";
  pPlugin.className = `pill ${data.plugin_active ? "pill-ok" : "pill-warn"}`;

  const pAi = $("pill-ai");
  if (data.ai_ready) {
    pAi.textContent = `AI: ${data.ai_backend.toUpperCase()} (${data.ai_model})`;
    pAi.className = "pill pill-ok";
    $("active-model-badge").textContent = `${data.ai_backend.toUpperCase()} • ${data.ai_model}`;
  } else {
    pAi.textContent = "AI: Chưa có Key";
    pAi.className = "pill pill-warn";
    $("active-model-badge").textContent = "Offline Excel COM + Copy Antigravity";
  }

  const totalInbox = Object.values(data.inbox_counts || {}).reduce((a, b) => a + b, 0);
  $("pill-inbox").textContent = `Inbox: ${totalInbox} file`;
  $("pill-session").textContent = `Trí nhớ: ${data.session_turns || 0} lượt`;

  // Populate Destinations
  const destSel = $("dest-select");
  const prevDest = destSel.value;
  destSel.innerHTML = "";
  const groups = {};
  data.destinations.forEach((d) => {
    if (!groups[d.group]) groups[d.group] = [];
    groups[d.group].push(d);
  });
  Object.entries(groups).forEach(([gName, list]) => {
    const og = document.createElement("optgroup");
    og.label = gName;
    list.forEach((d) => {
      const opt = document.createElement("option");
      opt.value = d.path;
      opt.textContent = d.label;
      opt.dataset.label = d.label;
      og.appendChild(opt);
    });
    destSel.appendChild(og);
  });
  if (prevDest && [...destSel.options].some((o) => o.value === prevDest)) {
    destSel.value = prevDest;
  }
  if (!state.currentDir) state.currentDir = destSel.value;

  // Populate Roles
  const roleSel = $("role-select");
  const prevRole = roleSel.value;
  roleSel.innerHTML = "";
  data.roles.forEach((r) => {
    const opt = document.createElement("option");
    opt.value = r.id;
    opt.textContent = r.label;
    roleSel.appendChild(opt);
  });
  if (prevRole) roleSel.value = prevRole;

  await loadFiles();
}

// ============================================================================
// 2. TRÌNH DUYỆT FILE, KÉO-THẢ, CTRL+V DÁN ẢNH & LƯU KHO
// ============================================================================
async function loadFiles(customDir = null) {
  const dir = customDir || state.currentDir || $("dest-select").value;
  if (!dir) return;
  state.currentDir = dir;
  const q = $("file-search").value.trim();

  $("current-path-bar").textContent = dir;
  $("current-path-bar").title = dir;
  const listEl = $("file-list");
  listEl.innerHTML = `<div class="empty-state">Đang quét thư mục...</div>`;

  try {
    const data = await fetchJson(`/api/files?dir=${encodeURIComponent(dir)}&q=${encodeURIComponent(q)}`);
    state.parentDir = data.parent;
    $("btn-dir-up").disabled = !data.parent;

    if (!data.folders.length && !data.files.length) {
      listEl.innerHTML = `<div class="empty-state">${q ? "Không có kết quả khớp từ khóa lọc." : "Thư mục trống. Kéo-thả file hoặc Ctrl+V dán ảnh vào đây."}</div>`;
      return;
    }

    listEl.innerHTML = "";

    // Hiển thị thư mục con (bấm mở trực tiếp)
    data.folders.forEach((fd) => {
      const fRow = document.createElement("div");
      fRow.className = "folder-item";
      fRow.innerHTML = `<span>📁 ${escapeHtml(fd.name)}</span><span class="file-meta">Mở →</span>`;
      fRow.addEventListener("click", () => {
        $("file-search").value = "";
        loadFiles(fd.path);
      });
      listEl.appendChild(fRow);
    });

    // Hiển thị danh sách file
    data.files.forEach((f) => {
      const isSelected = state.attachedFiles.has(f.path);
      const icon = f.is_excel ? "📊" : f.is_image ? "🖼️" : "📄";
      const row = document.createElement("div");
      row.className = `file-item ${isSelected ? "selected" : ""}`;
      row.innerHTML = `
        <label class="file-left" title="${escapeHtml(f.path)}">
          <input type="checkbox" ${isSelected ? "checked" : ""} />
          <div style="min-width:0;">
            <div class="file-name">${icon} ${escapeHtml(f.name)}</div>
            <div class="file-meta">${f.size_kb} KB • ${f.mtime}</div>
          </div>
        </label>
        <div class="file-btns">
          ${f.is_excel ? `<button class="btn btn-xs btn-qa" data-action="qa" title="Kiểm toán Excel COM thật">QA</button>` : ""}
          ${data.in_inbox ? `<button class="btn btn-xs btn-ghost" data-action="archive" title="Chuyển vào 99_DA_XU_LY">🗄️</button>` : ""}
          <button class="btn btn-xs btn-ghost" data-action="open" title="Mở file trên Windows">Mở</button>
        </div>
      `;

      const cb = row.querySelector("input[type=checkbox]");
      cb.addEventListener("change", () => {
        if (cb.checked) state.attachedFiles.set(f.path, { name: f.name, is_excel: f.is_excel });
        else state.attachedFiles.delete(f.path);
        row.classList.toggle("selected", cb.checked);
        renderAttachedChips();
      });

      const qaBtn = row.querySelector('[data-action="qa"]');
      if (qaBtn) qaBtn.addEventListener("click", () => runExcelGate(f.path, f.name));
      const arcBtn = row.querySelector('[data-action="archive"]');
      if (arcBtn) arcBtn.addEventListener("click", () => archiveFile(f.path, f.name));
      row.querySelector('[data-action="open"]').addEventListener("click", () => openLocal(f.path, "file"));
      listEl.appendChild(row);
    });
  } catch (err) {
    listEl.innerHTML = `<div class="empty-state">Lỗi: ${escapeHtml(err.message)}</div>`;
  }
}

function renderAttachedChips() {
  const wrap = $("attached-chips");
  $("attached-count").textContent = state.attachedFiles.size;
  const excelCount = [...state.attachedFiles.values()].filter((v) => v.is_excel).length;
  const batchBtn = $("btn-batch-qa");
  batchBtn.classList.toggle("hidden", excelCount === 0);
  if (excelCount > 0) batchBtn.textContent = `✅ QA Hàng loạt (${excelCount} Excel)`;

  if (!state.attachedFiles.size) {
    wrap.innerHTML = `<span class="chip-placeholder">Tick chọn file ở Cột 1, kéo-thả file hoặc bấm Ctrl+V dán ảnh để tự động đính kèm</span>`;
    return;
  }
  wrap.innerHTML = "";
  state.attachedFiles.forEach((meta, path) => {
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.title = path;
    chip.innerHTML = `<span>${meta.is_excel ? "📊" : "📎"} ${escapeHtml(meta.name)}</span><button title="Gỡ file">×</button>`;
    chip.querySelector("button").addEventListener("click", () => {
      state.attachedFiles.delete(path);
      renderAttachedChips();
      loadFiles();
    });
    wrap.appendChild(chip);
  });
}

async function uploadFiles(fileList) {
  if (!fileList || !fileList.length) return;
  const targetDir = state.currentDir || $("dest-select").value;
  const destSel = $("dest-select");
  const targetLabel = destSel.options[destSel.selectedIndex]?.dataset.label || targetDir;
  const fb = $("upload-feedback");
  fb.className = "feedback";
  fb.textContent = `⏳ Đang nạp ${fileList.length} file vào hệ thống...`;
  fb.classList.remove("hidden");

  const form = new FormData();
  form.append("target_dir", targetDir);
  form.append("target_label", targetLabel);
  form.append("project_tag", $("project-tag").value.trim());
  form.append("add_timestamp", $("chk-timestamp").checked ? "true" : "false");
  for (const f of fileList) form.append("files", f);

  try {
    const data = await fetchJson("/api/upload", { method: "POST", body: form });
    (data.saved || []).forEach((s) => state.attachedFiles.set(s.path, { name: s.saved_name, is_excel: s.is_excel }));
    renderAttachedChips();
    let msg = `✅ Đã nạp ${data.saved.length} file & tự động đính kèm vào khung lệnh.`;
    if (data.skipped && data.skipped.length) msg += ` Bỏ qua: ${data.skipped.join(", ")}`;
    fb.textContent = msg;
    showToast(`Đã nạp ${data.saved.length} file thành công!`);
    await loadStatus();
    await loadHistory();
  } catch (err) {
    fb.className = "feedback error";
    fb.textContent = `❌ Lỗi nạp file: ${err.message}`;
  }
}

async function archiveFile(path, name) {
  try {
    const res = await fetchJson("/api/archive-file", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path }),
    });
    state.attachedFiles.delete(path);
    renderAttachedChips();
    showToast(`Đã lưu kho "${name}" vào 99_DA_XU_LY!`);
    await loadStatus();
  } catch (err) {
    showToast(`Lỗi lưu kho: ${err.message}`);
  }
}

// ============================================================================
// 3. EXCEL COM GATE (ĐƠN & HÀNG LOẠT), AI AGENT & PIPELINE 2 BƯỚC
// ============================================================================
async function runExcelGate(filePath, fileName) {
  setOutput(`🔍 Đang kiểm toán Excel COM thật: ${fileName}`, "Đang mở Excel tính lại công thức...", "Đang chạy `verify_completion_gate.py`, vui lòng chờ vài giây...");
  try {
    const res = await fetchJson("/api/excel-gate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: filePath }),
    });
    const title = res.passed ? `✅ NGHIỆM THU EXCEL PASS: ${fileName}` : `🔴 NGHIỆM THU EXCEL FAIL: ${fileName}`;
    setOutput(title, `${(res.duration_ms / 1000).toFixed(1)}s • Offline Excel COM`, "```\n" + (res.output || "") + "\n```", res.passed ? "pass" : "fail");
    showToast(res.passed ? "Excel Gate: PASS 100%!" : "Excel Gate phát hiện lỗi cần sửa!");
    await loadHistory();
  } catch (err) {
    setOutput("❌ Lỗi kiểm toán Excel", "", `Lỗi: ${err.message}`, "fail");
  }
}

async function runBatchExcelGate() {
  const excelPaths = [...state.attachedFiles.entries()].filter(([, m]) => m.is_excel).map(([p]) => p);
  if (!excelPaths.length) return;
  const btn = $("btn-batch-qa");
  btn.disabled = true;
  setOutput(`🔍 Đang kiểm toán hàng loạt ${excelPaths.length} file Excel...`, "Excel COM thật", "Đang kiểm tra lần lượt từng file Excel đính kèm, vui lòng chờ...");
  try {
    const res = await fetchJson("/api/excel-gate-batch", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ paths: excelPaths }),
    });
    const title = res.all_passed
      ? `✅ QA HÀNG LOẠT PASS (${res.passed_count}/${res.total_count})`
      : `🔴 QA HÀNG LOẠT CÓ LỖI (${res.passed_count}/${res.total_count} PASS)`;
    setOutput(title, `${(res.duration_ms / 1000).toFixed(1)}s • Batch Excel COM`, res.report_md, res.all_passed ? "pass" : "fail");
    showToast(title);
    await loadHistory();
  } catch (err) {
    setOutput("❌ Lỗi QA Hàng loạt", "", err.message, "fail");
  } finally {
    btn.disabled = false;
  }
}

async function runAgentCommand() {
  const prompt = $("prompt-input").value.trim();
  if (!prompt) {
    showToast("Anh vui lòng nhập câu lệnh trước khi gửi!");
    return;
  }
  const role = $("role-select").value;
  const mode = $("mode-select").value;
  const pipelineQa = $("chk-pipeline-qa").checked;
  const attached = [...state.attachedFiles.keys()];

  const btn = $("btn-run-agent");
  btn.disabled = true;
  setOutput(
    pipelineQa ? "⚡ Bước 1/2: Chuyên viên đang xử lý..." : "⏳ AI Agent đang xử lý yêu cầu...",
    `Vai: ${role} • Quyền: ${mode}${pipelineQa ? " • Liên hoàn QA" : ""}`,
    "Đang thực thi qua Antigravity SDK trên máy tính của anh..."
  );

  try {
    const startRes = await fetchJson("/api/run-command", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ role, mode, prompt, attached_files: attached, pipeline_qa: pipelineQa }),
    });
    pollJob(startRes.job_id);
  } catch (err) {
    btn.disabled = false;
    setOutput("❌ Lỗi gửi lệnh", "", err.message, "fail");
  }
}

function pollJob(jobId) {
  clearInterval(state.pollTimer);
  state.pollTimer = setInterval(async () => {
    try {
      const job = await fetchJson(`/api/job/${jobId}`);
      if (job.status === "running") {
        if (job.stage) $("output-title").textContent = `⏳ ${job.stage}`;
        return;
      }
      clearInterval(state.pollTimer);
      $("btn-run-agent").disabled = false;
      const toolsStr = (job.tools_used || []).length ? ` • Tools: ${job.tools_used.join(", ")}` : "";
      const title = job.status === "done"
        ? (job.pipeline_qa ? "✅ Hoàn thành Liên hoàn 2 bước (Đã qua QA Phản biện)" : "✅ AI Agent đã hoàn thành")
        : "⚠️ Kết thúc có cảnh báo / lỗi";
      setOutput(title, `${((job.duration_ms || 0) / 1000).toFixed(1)}s${toolsStr}`, job.result_text, job.status === "done" ? "pass" : "fail");
      await loadStatus();
      await loadHistory();
    } catch (err) {
      clearInterval(state.pollTimer);
      $("btn-run-agent").disabled = false;
      showToast(`Lỗi đọc trạng thái: ${err.message}`);
    }
  }, 1200);
}

async function resetSession() {
  await fetchJson("/api/reset-session", { method: "POST" });
  $("pill-session").textContent = "Trí nhớ: 0 lượt";
  showToast("Đã mở phiên hội thoại mới (xóa ngữ cảnh cũ)!");
}

function copyCommandForAntigravity() {
  const prompt = $("prompt-input").value.trim();
  const roleLabel = $("role-select").options[$("role-select").selectedIndex]?.textContent || "Commander";
  const files = [...state.attachedFiles.keys()];
  const fileMentions = files.map((p) => `@[${p}]`).join("\n");
  const pipelineNote = $("chk-pipeline-qa").checked
    ? "\n\nYêu cầu bắt buộc: Chạy theo chuỗi liên hoàn 2 bước (Chuyên viên thực thi -> Kiểm toán Độc lập QA/CFO phản biện & chạy verify_completion_gate.py đạt PASS)."
    : "";

  const composed = [
    `[Vai trò: ${roleLabel}]`,
    fileMentions ? `Dữ liệu đầu vào:\n${fileMentions}` : "",
    (prompt || "Hãy xử lý các file đính kèm theo quy trình chuẩn và kiểm toán Excel COM đạt PASS.") + pipelineNote,
  ]
    .filter(Boolean)
    .join("\n\n");

  navigator.clipboard.writeText(composed).then(
    () => showToast("Đã copy lệnh chuẩn! Dán (Ctrl+V) vào Antigravity 2.0 ngay."),
    () => setOutput("📋 Lệnh chuẩn cho Antigravity 2.0", "", composed)
  );
}

async function exportReportMd() {
  if (!state.lastOutputRaw) {
    showToast("Chưa có kết quả nào để xuất file!");
    return;
  }
  const tag = $("project-tag").value.trim() || $("role-select").value || "Bao_Cao";
  try {
    const res = await fetchJson("/api/export-report", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: tag, content: state.lastOutputRaw }),
    });
    showToast(`Đã lưu báo cáo: ${res.name}`);
  } catch (err) {
    showToast(`Lỗi xuất báo cáo: ${err.message}`);
  }
}

async function sendToTelegram() {
  if (!state.lastOutputRaw) {
    showToast("Chưa có nội dung kết quả để gửi sang Telegram!");
    return;
  }
  const btn = $("btn-send-tg");
  btn.disabled = true;
  try {
    const res = await fetchJson("/api/send-telegram", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: state.lastOutputRaw }),
    });
    showToast(`✈️ Đã gửi báo cáo sang Telegram (${res.chunks_sent} tin nhắn)!`);
  } catch (err) {
    showToast(err.message, 4500);
  } finally {
    btn.disabled = false;
  }
}

// ============================================================================
// 4. RADAR 11 THƯ MỤC KHO, LỊCH SỬ & CÀI ĐẶT
// ============================================================================
let guideFilePath = "";

async function openGuideModal() {
  $("guide-modal").classList.remove("hidden");
  const box = $("guide-content");
  box.innerHTML = `<div class="empty-state">Đang tải sổ tay hướng dẫn...</div>`;
  try {
    const data = await fetchJson("/api/guide");
    guideFilePath = data.path || "";
    box.innerHTML = renderMarkdown(data.content || "");
  } catch (err) {
    box.innerHTML = `<div class="empty-state">Lỗi tải hướng dẫn: ${escapeHtml(err.message)}</div>`;
  }
}

async function openRadarModal() {
  $("radar-modal").classList.remove("hidden");
  const grid = $("radar-grid");
  grid.innerHTML = `<div class="empty-state">Đang quét 11 thư mục kho...</div>`;
  try {
    const data = await fetchJson("/api/radar");
    grid.innerHTML = "";
    data.folders.forEach((fd) => {
      const card = document.createElement("div");
      card.className = "radar-card";
      card.innerHTML = `
        <div class="radar-title">📁 ${escapeHtml(fd.name)}</div>
        <div class="radar-stats">
          <span>📄 ${fd.total_files} file</span>
          <span>📊 ${fd.excel_files} Excel</span>
        </div>
        <div class="radar-latest" title="${escapeHtml(fd.latest_file)}">Mới nhất: ${escapeHtml(fd.latest_file || "Trống")}</div>
        <div class="file-meta">Cập nhật: ${escapeHtml(fd.latest_time)}</div>
      `;
      card.addEventListener("click", () => {
        $("radar-modal").classList.add("hidden");
        const destSel = $("dest-select");
        if ([...destSel.options].some((o) => o.value === fd.path)) destSel.value = fd.path;
        loadFiles(fd.path);
        showToast(`Đã mở: ${fd.name}`);
      });
      grid.appendChild(card);
    });
  } catch (err) {
    grid.innerHTML = `<div class="empty-state">Lỗi quét Radar: ${escapeHtml(err.message)}</div>`;
  }
}

async function openLocal(path, action = "folder") {
  try {
    await fetchJson("/api/open-local", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path, action }),
    });
  } catch (err) {
    showToast(`Không mở được: ${err.message}`);
  }
}

async function loadHistory() {
  try {
    const data = await fetchJson("/api/history");
    const cmdBox = $("history-commands");
    if (!data.commands.length) {
      cmdBox.innerHTML = `<div class="empty-state">Chưa có lệnh nào được thực thi.</div>`;
    } else {
      cmdBox.innerHTML = "";
      data.commands.forEach((c) => {
        const card = document.createElement("div");
        card.className = "history-card";
        const icon = c.status === "done" ? "✅" : c.status === "running" ? "⏳" : "⚠️";
        card.innerHTML = `
          <div class="history-top">
            <span>${icon} ${escapeHtml(c.role)}</span>
            <span>${escapeHtml(c.created_at)}</span>
          </div>
          <div class="history-prompt">${escapeHtml(c.prompt)}</div>
        `;
        card.addEventListener("click", () => {
          $("prompt-input").value = c.prompt;
          setOutput(
            `${icon} Lịch sử lệnh (${c.created_at})`,
            `${((c.duration_ms || 0) / 1000).toFixed(1)}s • ${c.mode}`,
            c.result_text || "(Trống)",
            c.status === "done" ? "pass" : "fail"
          );
        });
        cmdBox.appendChild(card);
      });
    }

    const upBox = $("history-uploads");
    if (!data.uploads.length) {
      upBox.innerHTML = `<div class="empty-state">Chưa có file nào được nạp.</div>`;
    } else {
      upBox.innerHTML = "";
      data.uploads.forEach((u) => {
        const card = document.createElement("div");
        card.className = "history-card";
        card.innerHTML = `
          <div class="history-top">
            <span>📥 ${u.size_kb} KB</span>
            <span>${escapeHtml(u.created_at)}</span>
          </div>
          <div class="history-prompt">${escapeHtml(u.original_name)}</div>
          <div class="file-meta">${escapeHtml(u.target_label)}</div>
        `;
        card.addEventListener("click", () => openLocal(u.saved_path, "folder"));
        upBox.appendChild(card);
      });
    }
  } catch (err) {
    console.error(err);
  }
}

async function openSettingsModal() {
  const cfg = await fetchJson("/api/settings");
  $("cfg-backend").value = cfg.ai_backend || "gemini";
  $("cfg-gemini-key").value = "";
  $("cfg-key-status").textContent = cfg.has_gemini_key ? `Đã có key (${cfg.source})` : "Chưa có key";
  $("cfg-gemini-model").value = cfg.gemini_model || "gemini-2.5-flash";
  $("cfg-ollama-url").value = cfg.ollama_base_url || "http://localhost:11434/v1";
  $("cfg-ollama-model").value = cfg.ollama_model || "qwen2.5:7b";
  $("cfg-tg-token").value = "";
  $("cfg-tg-status").textContent = cfg.has_telegram_token ? "Đã có token" : "Chưa cấu hình";
  $("cfg-tg-chat").value = cfg.telegram_chat_id || "";
  $("settings-modal").classList.remove("hidden");
}

async function saveSettings() {
  await fetchJson("/api/settings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      ai_backend: $("cfg-backend").value,
      gemini_api_key: $("cfg-gemini-key").value.trim(),
      gemini_model: $("cfg-gemini-model").value.trim(),
      ollama_base_url: $("cfg-ollama-url").value.trim(),
      ollama_model: $("cfg-ollama-model").value.trim(),
      telegram_bot_token: $("cfg-tg-token").value.trim(),
      telegram_chat_id: $("cfg-tg-chat").value.trim(),
    }),
  });
  $("settings-modal").classList.add("hidden");
  showToast("Đã lưu cấu hình AI & Telegram thành công!");
  await loadStatus();
}

// ============================================================================
// 5. GẮN SỰ KIỆN + HỖ TRỢ CTRL+V DÁN ẢNH TOÀN TRANG
// ============================================================================
document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  loadStatus();
  loadHistory();

  $("btn-theme").addEventListener("click", toggleTheme);
  $("dest-select").addEventListener("change", () => {
    $("file-search").value = "";
    loadFiles($("dest-select").value);
  });
  $("btn-dir-up").addEventListener("click", () => {
    if (state.parentDir) {
      $("file-search").value = "";
      loadFiles(state.parentDir);
    }
  });
  $("file-search").addEventListener("input", () => loadFiles());
  $("btn-refresh-files").addEventListener("click", () => loadFiles());
  $("btn-refresh-history").addEventListener("click", loadHistory);
  $("btn-open-ws").addEventListener("click", () => openLocal(state.workspaceRoot, "folder"));
  $("btn-open-dest").addEventListener("click", () => openLocal(state.currentDir || $("dest-select").value, "folder"));

  // Dropzone
  const dz = $("dropzone");
  const fi = $("file-input");
  dz.addEventListener("click", () => fi.click());
  fi.addEventListener("change", () => {
    uploadFiles(fi.files);
    fi.value = "";
  });
  dz.addEventListener("dragover", (e) => {
    e.preventDefault();
    dz.classList.add("dragover");
  });
  dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
  dz.addEventListener("drop", (e) => {
    e.preventDefault();
    dz.classList.remove("dragover");
    uploadFiles(e.dataTransfer.files);
  });

  // Hỗ trợ Ctrl+V dán trực tiếp ảnh chụp màn hình / Zalo vào thư mục hiện tại
  document.addEventListener("paste", (e) => {
    const items = e.clipboardData?.items;
    if (!items) return;
    const pastedImages = [];
    for (const item of items) {
      if (item.type && item.type.startsWith("image/")) {
        const blob = item.getAsFile();
        if (blob) {
          const ext = item.type.includes("png") ? "png" : "jpg";
          pastedImages.push(new File([blob], `anh_dan_zalo.${ext}`, { type: item.type }));
        }
      }
    }
    if (pastedImages.length) {
      e.preventDefault();
      uploadFiles(pastedImages);
    }
  });

  // Macros
  document.querySelectorAll(".macro-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      $("role-select").value = btn.dataset.role;
      $("prompt-input").value = btn.dataset.prompt;
      $("prompt-input").focus();
    });
  });

  // Actions
  $("btn-run-agent").addEventListener("click", runAgentCommand);
  $("btn-batch-qa").addEventListener("click", runBatchExcelGate);
  $("btn-reset-session").addEventListener("click", resetSession);
  $("btn-copy-agy").addEventListener("click", copyCommandForAntigravity);
  $("btn-export-md").addEventListener("click", exportReportMd);
  $("btn-send-tg").addEventListener("click", sendToTelegram);
  $("btn-clear-prompt").addEventListener("click", () => {
    $("prompt-input").value = "";
    state.attachedFiles.clear();
    renderAttachedChips();
    loadFiles();
  });
  $("btn-copy-output").addEventListener("click", () => {
    navigator.clipboard.writeText(state.lastOutputRaw || $("output-box").innerText).then(() => showToast("Đã copy kết quả!"));
  });
  $("prompt-input").addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      runAgentCommand();
    }
  });

  // Guide modal
  $("btn-open-guide").addEventListener("click", openGuideModal);
  $("btn-close-guide").addEventListener("click", () => $("guide-modal").classList.add("hidden"));
  $("btn-done-guide").addEventListener("click", () => $("guide-modal").classList.add("hidden"));
  $("btn-open-guide-file").addEventListener("click", () => {
    if (guideFilePath) openLocal(guideFilePath, "file");
  });

  // Radar modal
  $("btn-open-radar").addEventListener("click", openRadarModal);
  $("btn-refresh-radar").addEventListener("click", openRadarModal);
  $("btn-close-radar").addEventListener("click", () => $("radar-modal").classList.add("hidden"));
  $("btn-done-radar").addEventListener("click", () => $("radar-modal").classList.add("hidden"));

  // History Tabs
  document.querySelectorAll(".tab-btn").forEach((t) => {
    t.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      t.classList.add("active");
      const target = t.dataset.tab;
      $("history-commands").classList.toggle("hidden", target !== "commands");
      $("history-uploads").classList.toggle("hidden", target !== "uploads");
    });
  });

  // Settings modal
  $("btn-open-settings").addEventListener("click", openSettingsModal);
  $("btn-close-settings").addEventListener("click", () => $("settings-modal").classList.add("hidden"));
  $("btn-cancel-settings").addEventListener("click", () => $("settings-modal").classList.add("hidden"));
  $("btn-save-settings").addEventListener("click", saveSettings);
});
