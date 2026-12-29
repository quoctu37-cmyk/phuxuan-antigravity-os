const state = {
  mode: "edit", // 'edit' | 't2v'
  editFiles: [],
  t2vFiles: [],
  pollingTimer: null,
};

const $ = (id) => document.getElementById(id);

async function initStudio() {
  bindModeTabs();
  bindDropzone("editDropzone", "editFileInput", "editFiles", "editFileList");
  bindDropzone("t2vDropzone", "t2vFileInput", "t2vFiles", "t2vFileList");
  bindSliders();
  bindSubModes();
  bindSourceCards();
  bindTtsProviders();
  bindPresets();
  bindSettingsModal();

  $("btnSyncElVoices").addEventListener("click", syncElevenLabsVoices);
  $("btnPreviewElVoice").addEventListener("click", previewElevenLabsVoice);

  $("btnParsePrompt").addEventListener("click", handleParsePrompt);
  $("btnRender").addEventListener("click", handleStartRender);
  $("btnRefreshLib").addEventListener("click", loadResources);
  $("musicUploadInput").addEventListener("change", handleUploadMusic);

  $("editSubSource").addEventListener("change", () => {
    const manual = $("editSubSource").value === "manual_text";
    $("editManualSub").classList.toggle("hidden", !manual);
  });

  $("btnSampleCredit").addEventListener("click", () => {
    $("t2vScript").value =
      "Cuối năm rồi, để tiền ngủ yên hay để tiền sinh lời? " +
      "Quỹ Tín Dụng Nhân Dân Tân Sơn luôn sẵn sàng đồng hành cùng bà con. " +
      "Gửi tiết kiệm lãi suất cạnh tranh, an toàn tuyệt đối, thủ tục nhanh gọn chỉ trong 5 phút. " +
      "Cho vay phát triển kinh tế, hồ sơ tinh gọn, giải ngân siêu tốc. " +
      "Liên hệ ngay Hotline hoặc Zalo 0986 906 786 để được tư vấn tận tình!";
    $("hookText").value = "CUỐI NĂM: TIỀN NHÀN RỖI ĐỂ ĐÂU LÃI CAO?";
    $("marqueeText").value = "QUỸ TÍN DỤNG NHÂN DÂN TÂN SƠN — Xóm Tân Hùng, Văn Hiến, Nghệ An — Hotline/Zalo: 0986.906.786";
    $("t2vBgTheme").value = "emerald_finance";
    setRadio("subMode", "clean_box");
    $("subColor").value = "emerald";
  });

  $("btnSampleTrend").addEventListener("click", () => {
    $("t2vScript").value =
      "Đừng chờ đến khi mọi thứ hoàn hảo mới bắt đầu. " +
      "Mỗi bước đi nhỏ hôm nay đều đang xây nền tảng vững chắc cho thành công ngày mai. " +
      "Cứ kiên trì làm tốt việc của mình, kết quả xứng đáng sẽ tự tìm đến!";
    $("hookText").value = "MỘT BÍ MẬT KHIẾN BẠN THAY ĐỔI HÔM NAY";
    $("marqueeText").value = "";
    $("t2vBgTheme").value = "midnight_studio";
    setRadio("subMode", "karaoke_viral");
    $("subColor").value = "gold";
  });

  await loadResources();
}

function setRadio(name, value) {
  document.querySelectorAll(`input[name="${name}"]`).forEach((el) => {
    el.checked = el.value === value;
    el.closest("label")?.classList.toggle("active", el.checked);
  });
  if (name === "subMode") updateSubOptionsVisibility();
}

function getRadio(name) {
  const el = document.querySelector(`input[name="${name}"]:checked`);
  return el ? el.value : "";
}

function bindModeTabs() {
  document.querySelectorAll(".mode-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      state.mode = tab.dataset.mode;
      document.querySelectorAll(".mode-tab").forEach((t) => t.classList.toggle("active", t === tab));
      $("pane-edit").classList.toggle("active", state.mode === "edit");
      $("pane-t2v").classList.toggle("active", state.mode === "t2v");
      $("editSubSourceBox").classList.toggle("hidden", state.mode !== "edit");
    });
  });
}

function bindSliders() {
  $("editSpeed").addEventListener("input", (e) => ($("editSpeedVal").textContent = `${Number(e.target.value).toFixed(2)}x`));
  $("editOrigVol").addEventListener("input", (e) => ($("editOrigVolVal").textContent = `${Math.round(e.target.value * 100)}%`));
  $("editMusicVol").addEventListener("input", (e) => ($("editMusicVolVal").textContent = `${Math.round(e.target.value * 100)}%`));
  $("t2vRate").addEventListener("input", (e) => {
    const v = Number(e.target.value);
    $("t2vRateVal").textContent = `${v >= 0 ? "+" : ""}${v}%`;
  });
  $("t2vMusicVol").addEventListener("input", (e) => ($("t2vMusicVolVal").textContent = `${Math.round(e.target.value * 100)}%`));
  $("subScale").addEventListener("input", (e) => ($("subScaleVal").textContent = `${Math.round(e.target.value * 100)}%`));
  $("elStyle").addEventListener("input", (e) => ($("elStyleVal").textContent = `${Math.round(e.target.value * 100)}%`));
  $("elStability").addEventListener("input", (e) => ($("elStabilityVal").textContent = `${Math.round(e.target.value * 100)}%`));
}

function bindTtsProviders() {
  document.querySelectorAll('input[name="ttsProvider"]').forEach((inp) => {
    inp.addEventListener("change", () => {
      document.querySelectorAll('input[name="ttsProvider"]').forEach((el) => {
        el.closest(".source-card")?.classList.toggle("active", el.checked);
      });
      const isEl = inp.value === "elevenlabs";
      $("elevenlabsVoiceBox").classList.toggle("hidden", !isEl);
      $("edgeVoiceBox").classList.toggle("hidden", isEl);
    });
  });
}

function populateElevenLabsVoices(voices) {
  const sel = $("elVoiceSelect");
  const prev = sel.value;
  sel.innerHTML = (voices || [])
    .map((v) => `<option value="${escapeHtml(v.voice_id)}">${escapeHtml(v.name)}</option>`)
    .join("");
  if (prev && [...sel.options].some((o) => o.value === prev)) sel.value = prev;
}

async function syncElevenLabsVoices() {
  const btn = $("btnSyncElVoices");
  btn.textContent = "⏳...";
  try {
    const res = await fetch("/api/elevenlabs/voices");
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Không tải được danh sách giọng.");
    populateElevenLabsVoices(data.voices);
    $("elBoxHint").textContent = data.synced
      ? `✅ Đã đồng bộ ${data.voices.length} giọng từ tài khoản ElevenLabs của anh!`
      : "⚠️ Chưa dán ElevenLabs API Key — đang hiển thị 6 giọng mẫu mặc định.";
    $("elBoxHint").style.color = data.synced ? "#34d399" : "#fbbf24";
  } catch (e) {
    alert(e.message);
  } finally {
    btn.textContent = "🔄 Tải giọng";
  }
}

async function previewElevenLabsVoice() {
  const btn = $("btnPreviewElVoice");
  const vid = $("elCustomVoiceId").value.trim() || $("elVoiceSelect").value;
  const sample = ($("t2vScript").value.trim().split(/[.!?\n]/)[0] || "").trim();
  btn.textContent = "⏳...";
  try {
    const res = await fetch("/api/elevenlabs/preview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        voice_id: vid,
        model_id: $("elModelSelect").value,
        stability: Number($("elStability").value),
        style: Number($("elStyle").value),
        speed: Number((1 + Number($("t2vRate").value) / 100).toFixed(2)),
        sample_text: sample.length > 10 ? sample : "Dọn bếp cuối năm đừng cọ đến đau tay nữa! Chỉ cần ba phút là sạch bong như mới!",
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Không tạo được mẫu nghe thử.");
    const audio = $("elPreviewAudio");
    audio.src = data.audio_url;
    audio.classList.remove("hidden");
    audio.play().catch(() => {});
  } catch (e) {
    alert(e.message);
  } finally {
    btn.textContent = "🔊 Thử";
  }
}

function bindSubModes() {
  document.querySelectorAll('input[name="subMode"]').forEach((inp) => {
    inp.addEventListener("change", () => {
      document.querySelectorAll(".sub-pill").forEach((p) => p.classList.remove("active"));
      inp.closest(".sub-pill").classList.add("active");
      updateSubOptionsVisibility();
    });
  });
  updateSubOptionsVisibility();
}

function updateSubOptionsVisibility() {
  const mode = getRadio("subMode");
  $("subOptionsBox").classList.toggle("hidden", mode === "none");
  $("editSubSourceBox").classList.toggle("hidden", state.mode !== "edit" || mode === "none");
}

function bindSourceCards() {
  document.querySelectorAll('input[name="t2vSource"]').forEach((inp) => {
    inp.addEventListener("change", () => {
      document.querySelectorAll(".source-card").forEach((c) => c.classList.remove("active"));
      inp.closest(".source-card").classList.add("active");
      const val = inp.value;
      $("t2vUploadedBox").classList.toggle("hidden", val !== "uploaded");
      $("t2vBgBox").classList.toggle("hidden", val !== "animated_bg");
      $("t2vStockBox").classList.toggle("hidden", val !== "stock");
    });
  });
}

function bindPresets() {
  document.querySelectorAll(".preset-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = btn.dataset.preset;
      if (p === "tiktok_viral") {
        $("editAntiDup").checked = true;
        $("editMirror").checked = true;
        $("editSpeed").value = 1.03;
        $("editSpeedVal").textContent = "1.03x";
        $("commonAspect").value = "9:16";
        $("commonFitMode").value = "cover";
        $("commonColorGrade").value = "vivid";
        setRadio("subMode", "karaoke_viral");
      } else if (p === "promo_pro") {
        $("editAntiDup").checked = false;
        $("editMirror").checked = false;
        $("editSpeed").value = 1.0;
        $("editSpeedVal").textContent = "1.00x";
        $("commonFitMode").value = "blur_bg";
        $("commonColorGrade").value = "bright_clean";
        $("commonTransition").value = "fade";
        setRadio("subMode", "clean_box");
        $("subColor").value = "emerald";
      } else if (p === "clean_vertical") {
        $("editAntiDup").checked = false;
        $("editMirror").checked = false;
        $("commonAspect").value = "9:16";
        $("commonFitMode").value = "cover";
        $("commonColorGrade").value = "bright_clean";
        setRadio("subMode", "none");
      }
    });
  });
}

function bindDropzone(dzId, inputId, stateKey, listId) {
  const dz = $(dzId);
  const input = $(inputId);

  const uploadFiles = async (fileList) => {
    if (!fileList || fileList.length === 0) return;
    const fd = new FormData();
    for (const f of fileList) fd.append("files", f);
    dz.classList.add("dragover");
    try {
      const res = await fetch("/api/upload", { method: "POST", body: fd });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Tải tệp thất bại");
      state[stateKey].push(...data.files);
      renderFileList(stateKey, listId);
    } catch (e) {
      alert("Lỗi tải file: " + e.message);
    } finally {
      dz.classList.remove("dragover");
      input.value = "";
    }
  };

  input.addEventListener("change", () => uploadFiles(input.files));
  dz.addEventListener("dragover", (e) => { e.preventDefault(); dz.classList.add("dragover"); });
  dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
  dz.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadFiles(e.dataTransfer.files);
  });
}

function renderFileList(stateKey, listId) {
  const box = $(listId);
  const arr = state[stateKey];
  if (!arr.length) {
    box.innerHTML = "";
    return;
  }
  box.innerHTML = arr
    .map((f, idx) => {
      const meta = f.is_image ? "Ảnh" : `${f.duration}s · ${f.width}x${f.height}`;
      return `
        <div class="file-chip">
          <span>${f.is_image ? "🖼️" : "🎬"} ${escapeHtml(f.orig_name)}</span>
          <span class="chip-meta">${meta}</span>
          <button type="button" onclick="removeFile('${stateKey}','${listId}',${idx})">✕</button>
        </div>`;
    })
    .join("");
}

window.removeFile = (stateKey, listId, idx) => {
  state[stateKey].splice(idx, 1);
  renderFileList(stateKey, listId);
};

async function handleParsePrompt() {
  const prompt = $("editPrompt").value.trim();
  if (!prompt) return;
  const res = await fetch("/api/parse-prompt", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt }),
  });
  const data = await res.json();
  const c = data.config || {};

  if (c.trim_start !== undefined) $("editTrimStart").value = c.trim_start;
  if (c.trim_end !== undefined) $("editTrimEnd").value = c.trim_end;
  if (c.anti_dup !== undefined) $("editAntiDup").checked = c.anti_dup;
  if (c.mirror !== undefined) $("editMirror").checked = c.mirror;
  if (c.speed !== undefined) {
    $("editSpeed").value = c.speed;
    $("editSpeedVal").textContent = `${Number(c.speed).toFixed(2)}x`;
  }
  if (c.aspect) $("commonAspect").value = c.aspect;
  if (c.fit_mode) $("commonFitMode").value = c.fit_mode;
  if (c.color_grade) $("commonColorGrade").value = c.color_grade;
  if (c.transition) $("commonTransition").value = c.transition;
  if (c.sub_mode) setRadio("subMode", c.sub_mode);
  if (c.highlight_color) $("subColor").value = c.highlight_color;
  if (c.sub_position) $("subPosition").value = c.sub_position;
  if (c.hook_text) $("hookText").value = c.hook_text;
  if (c.marquee_text) $("marqueeText").value = c.marquee_text;
  if (c.orig_audio_volume !== undefined) {
    $("editOrigVol").value = c.orig_audio_volume;
    $("editOrigVolVal").textContent = `${Math.round(c.orig_audio_volume * 100)}%`;
  }
  if (c.music_volume !== undefined) {
    $("editMusicVol").value = c.music_volume;
    $("editMusicVolVal").textContent = `${Math.round(c.music_volume * 100)}%`;
  }

  const ul = $("promptNotes");
  ul.innerHTML = (data.summary || []).map((n) => `<li>${escapeHtml(n)}</li>`).join("");
  ul.classList.remove("hidden");
}

async function handleUploadMusic(e) {
  const file = e.target.files?.[0];
  if (!file) return;
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch("/api/upload-music", { method: "POST", body: fd });
  const data = await res.json();
  if (res.ok) {
    populateMusicSelect(data.tracks, data.id);
  } else {
    alert(data.detail || "Không tải được nhạc nền.");
  }
  e.target.value = "";
}

function populateMusicSelect(tracks, selectId = null) {
  const sel = $("commonMusic");
  const curVal = selectId ?? sel.value;
  sel.innerHTML = `<option value="">-- Không dùng nhạc nền --</option>` +
    tracks.map((t) => `<option value="${escapeHtml(t.id)}">🎵 ${escapeHtml(t.name)} (${t.size_mb}MB)</option>`).join("");
  if (curVal) sel.value = curVal;
}

async function loadResources() {
  const res = await fetch("/api/resources");
  const data = await res.json();

  // Populate voices
  const vSel = $("t2vVoice");
  if (!vSel.options.length) {
    vSel.innerHTML = data.voices
      .map((v) => `<option value="${v.key}">${escapeHtml(v.label)}</option>`)
      .join("");
  }

  // Populate ElevenLabs models & voices
  const mSel = $("elModelSelect");
  if (!mSel.options.length && data.elevenlabs_models) {
    mSel.innerHTML = data.elevenlabs_models
      .map((m) => `<option value="${escapeHtml(m.id)}">${escapeHtml(m.label)}</option>`)
      .join("");
  }
  if (!$("elVoiceSelect").options.length && data.elevenlabs_voices) {
    populateElevenLabsVoices(data.elevenlabs_voices);
  }

  const elBadge = $("elStatusBadge");
  if (data.has_elevenlabs_key) {
    elBadge.textContent = "✅ ElevenLabs: Đã kết nối giọng siêu thực";
    $("elBoxHint").textContent = "✅ Đã kết nối ElevenLabs! Bấm '🔄 Tải giọng' để lấy giọng Việt riêng hoặc '🔊 Thử' để nghe trước.";
    $("elBoxHint").style.color = "#34d399";
  } else {
    elBadge.textContent = "🎙️ ElevenLabs: Chưa dán Key";
  }

  populateMusicSelect(data.music_tracks || []);
  renderLibrary(data.outputs || []);

  const stockHint = $("stockStatusHint");
  if (data.has_pexels_key || data.has_pixabay_key) {
    stockHint.textContent = "✅ Đã kết nối kho Stock HD miễn phí! App sẽ tự tải video theo từ khóa của anh.";
    stockHint.style.color = "#34d399";
  }
}

function renderLibrary(items) {
  const box = $("outputList");
  if (!items.length) {
    box.innerHTML = `<p class="hint">Chưa có video nào được tạo.</p>`;
    return;
  }
  box.innerHTML = items
    .map(
      (it) => `
      <div class="output-item">
        <div class="output-item-info" onclick="previewOutput('${it.url}', '${escapeHtml(it.filename)}', '${it.resolution}', ${it.duration})">
          <strong>🎬 ${escapeHtml(it.filename)}</strong>
          <small>${it.duration}s · ${it.resolution} · ${it.size_mb}MB · ${it.created_at}</small>
        </div>
        <div class="output-item-actions">
          <a href="${it.url}" download title="Tải về">⬇️</a>
          <button class="del" type="button" onclick="deleteOutput('${escapeHtml(it.filename)}')" title="Xóa">🗑️</button>
        </div>
      </div>`
    )
    .join("");
}

window.previewOutput = (url, filename, resolution, duration) => {
  const v = $("previewVideo");
  v.src = url + "?t=" + Date.now();
  v.classList.remove("hidden");
  $("emptyStage").classList.add("hidden");
  $("previewMeta").textContent = `${duration}s · ${resolution}`;
  $("btnDownload").href = url;
  $("btnDownload").download = filename;
  $("outputPathLabel").textContent = filename;
  $("downloadBar").classList.remove("hidden");
  v.play().catch(() => {});
};

window.deleteOutput = async (filename) => {
  if (!confirm(`Xóa video "${filename}"?`)) return;
  await fetch(`/api/outputs/${encodeURIComponent(filename)}`, { method: "DELETE" });
  loadResources();
};

async function handleStartRender() {
  $("errorBox").classList.add("hidden");
  const btn = $("btnRender");

  let url = "";
  let payload = {};

  if (state.mode === "edit") {
    if (!state.editFiles.length) {
      showError("Anh vui lòng kéo thả ít nhất 1 video hoặc ảnh thô ở Bước 1 trước nhé!");
      return;
    }
    url = "/api/jobs/edit-video";
    payload = {
      file_ids: state.editFiles.map((f) => f.file_id),
      aspect: $("commonAspect").value,
      quality: $("commonQuality").value,
      fit_mode: $("commonFitMode").value,
      trim_start: $("editTrimStart").value ? Number($("editTrimStart").value) : null,
      trim_end: $("editTrimEnd").value ? Number($("editTrimEnd").value) : null,
      speed: Number($("editSpeed").value),
      mirror: $("editMirror").checked,
      anti_dup: $("editAntiDup").checked,
      color_grade: $("commonColorGrade").value,
      transition: $("commonTransition").value,
      music_path: $("commonMusic").value,
      orig_audio_volume: Number($("editOrigVol").value),
      music_volume: Number($("editMusicVol").value),
      sub_mode: getRadio("subMode"),
      sub_source: $("editSubSource").value,
      manual_sub_text: $("editManualSub").value,
      highlight_color: $("subColor").value,
      sub_position: $("subPosition").value,
      font_size_scale: Number($("subScale").value),
      hook_text: $("hookText").value,
      marquee_text: $("marqueeText").value,
      show_waveform: $("commonWaveform").checked,
      output_name: $("outputName").value,
    };
  } else {
    const script = $("t2vScript").value.trim();
    if (!script) {
      showError("Anh vui lòng nhập lời văn ở Bước 1 (hoặc bấm nút Mẫu để thử nhanh)!");
      return;
    }
    url = "/api/jobs/text-to-video";
    payload = {
      script_text: script,
      tts_provider: getRadio("ttsProvider") || "elevenlabs",
      voice_key: $("t2vVoice").value,
      elevenlabs_voice_id: $("elCustomVoiceId").value.trim() || $("elVoiceSelect").value,
      elevenlabs_model_id: $("elModelSelect").value,
      elevenlabs_stability: Number($("elStability").value),
      elevenlabs_style: Number($("elStyle").value),
      voice_rate: Number($("t2vRate").value),
      aspect: $("commonAspect").value,
      quality: $("commonQuality").value,
      fit_mode: $("commonFitMode").value,
      visual_source: getRadio("t2vSource"),
      file_ids: state.t2vFiles.map((f) => f.file_id),
      stock_query: $("t2vStockQuery").value,
      bg_theme: $("t2vBgTheme").value,
      color_grade: $("commonColorGrade").value,
      transition: $("commonTransition").value,
      music_path: $("commonMusic").value,
      music_volume: Number($("t2vMusicVol").value),
      sub_mode: getRadio("subMode"),
      highlight_color: $("subColor").value,
      sub_position: $("subPosition").value,
      font_size_scale: Number($("subScale").value),
      hook_text: $("hookText").value,
      marquee_text: $("marqueeText").value,
      show_waveform: $("commonWaveform").checked,
      output_name: $("outputName").value,
    };
  }

  btn.disabled = true;
  btn.textContent = "⏳ Đang dựng video mượt mà...";
  showProgress(5, "Đang gửi tác vụ đến bộ xử lý FFmpeg Studio...");

  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Không thể khởi tạo tác vụ.");
    pollJob(data.job_id);
  } catch (e) {
    showError(e.message);
    resetRenderBtn();
  }
}

function pollJob(jobId) {
  if (state.pollingTimer) clearInterval(state.pollingTimer);
  state.pollingTimer = setInterval(async () => {
    try {
      const res = await fetch(`/api/jobs/${jobId}`);
      const job = await res.json();
      showProgress(job.progress || 0, job.stage || "Đang xử lý...");
      if (job.status === "done") {
        clearInterval(state.pollingTimer);
        resetRenderBtn();
        previewOutput(job.output_url, job.output_filename, job.resolution, job.duration);
        loadResources();
      } else if (job.status === "error") {
        clearInterval(state.pollingTimer);
        resetRenderBtn();
        showError(job.error || "Có lỗi xảy ra khi xuất video.");
      }
    } catch (e) {
      clearInterval(state.pollingTimer);
      resetRenderBtn();
      showError("Mất kết nối tới server Studio.");
    }
  }, 900);
}

function showProgress(pct, stage) {
  $("progressBox").classList.remove("hidden");
  $("progressPct").textContent = `${pct}%`;
  $("progressStage").textContent = stage;
  $("progressFill").style.width = `${pct}%`;
}

function showError(msg) {
  $("errorBox").textContent = "❌ " + msg;
  $("errorBox").classList.remove("hidden");
}

function resetRenderBtn() {
  const btn = $("btnRender");
  btn.disabled = false;
  btn.textContent = "🚀 XUẤT VIDEO MƯỢT CHUẨN STUDIO";
}

function bindSettingsModal() {
  const modal = $("settingsModal");
  const open = () => modal.classList.remove("hidden");
  const close = () => modal.classList.add("hidden");
  $("btnOpenSettings").addEventListener("click", open);
  $("btnCloseSettings").addEventListener("click", close);
  $("closeModalBg").addEventListener("click", close);

  $("btnSaveSettings").addEventListener("click", async () => {
    const pexels = $("inputPexelsKey").value.trim() || "__KEEP__";
    const pixabay = $("inputPixabayKey").value.trim() || "__KEEP__";
    const elevenlabs = $("inputElevenLabsKey").value.trim() || "__KEEP__";
    const res = await fetch("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        pexels_api_key: pexels,
        pixabay_api_key: pixabay,
        elevenlabs_api_key: elevenlabs,
      }),
    });
    if (res.ok) {
      $("settingsMsg").textContent = "✅ Đã lưu thành công!";
      await loadResources();
      if (elevenlabs !== "__KEEP__") syncElevenLabsVoices();
      setTimeout(close, 800);
    }
  });
}

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

document.addEventListener("DOMContentLoaded", initStudio);
