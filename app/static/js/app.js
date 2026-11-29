/**
 * PranaRakshak (प्राणरक्षक) Frontend Application Logic.
 */

// Global state
const state = {
  currentCity: "Delhi-NCR",
  presets: {},
  currentAqi: 428,
  diurnalChart: null,
  audioEnabled: true,
  conversationHistory: [],
  householdProfile: {
    city: "Delhi-NCR",
    housing_type: "Apartment (Mid/High-Rise)",
    floor_level: 4,
    window_sealing: "Moderate",
    has_air_purifier: true,
    purifier_type: "DIY Box Fan",
    members: [
      { id: "1", name: "Aarav (Child)", age: 6, is_asthmatic: true, is_pregnant: false, has_cardiac_issue: false, daily_outdoor_hours: 2.5 },
      { id: "2", name: "Priya (Mother)", age: 34, is_asthmatic: false, is_pregnant: false, has_cardiac_issue: false, daily_outdoor_hours: 3.0 },
      { id: "3", name: "Ramesh (Grandparent)", age: 71, is_asthmatic: false, is_pregnant: false, has_cardiac_issue: true, daily_outdoor_hours: 1.0 }
    ]
  },
  visionImageBase64: null
};

// Initialize Application
document.addEventListener("DOMContentLoaded", async () => {
  initLucide();
  initTabs();
  initPresets();
  initCADRSliders();
  initVisionUpload();
  initChat();
  initImpactListeners();
  initApiKeyModal();
});

function initLucide() {
  if (window.lucide) {
    window.lucide.createIcons();
  }
}

// Tab Switching
function switchTab(tabId) {
  document.querySelectorAll(".tab-content").forEach(el => el.classList.add("hidden"));
  document.querySelectorAll(".nav-tab").forEach(el => {
    el.classList.remove("active", "text-emerald-400", "bg-emerald-950/40", "border-emerald-500/30");
    el.classList.add("text-slate-400");
  });

  const targetContent = document.getElementById(`tab-${tabId}`);
  if (targetContent) targetContent.classList.remove("hidden");

  const targetBtn = document.querySelector(`.nav-tab[data-tab="${tabId}"]`);
  if (targetBtn) {
    targetBtn.classList.add("active", "text-emerald-400", "bg-emerald-950/40", "border-emerald-500/30");
    targetBtn.classList.remove("text-slate-400");
  }

  // Refresh chart or icons if needed
  initLucide();
  if (tabId === "dashboard" && state.diurnalChart) {
    state.diurnalChart.resize();
  }
}

function initTabs() {
  document.querySelectorAll(".nav-tab").forEach(btn => {
    btn.addEventListener("click", () => {
      const tab = btn.getAttribute("data-tab");
      switchTab(tab);
    });
  });
}

// Presets & City Selection
async function initPresets() {
  try {
    const res = await fetch("/api/presets");
    if (res.ok) {
      state.presets = await res.json();
      populateCitySelect();
      updateDashboardData(state.currentCity);
    }
  } catch (err) {
    console.error("Failed to load presets:", err);
  }
}

function populateCitySelect() {
  const select = document.getElementById("citySelect");
  if (!select) return;
  select.innerHTML = "";
  Object.keys(state.presets).forEach(cityName => {
    const opt = document.createElement("option");
    opt.value = cityName;
    opt.textContent = `${cityName} (${state.presets[cityName].current_aqi})`;
    select.appendChild(opt);
  });
  select.value = state.currentCity;
  select.addEventListener("change", (e) => {
    state.currentCity = e.target.value;
    state.householdProfile.city = state.currentCity;
    updateDashboardData(state.currentCity);
  });
}

function updateDashboardData(cityName) {
  const data = state.presets[cityName];
  if (!data) return;
  state.currentAqi = data.current_aqi;

  // Top Nav Badge
  const topVal = document.getElementById("topAqiVal");
  const topBadge = document.getElementById("topAqiBadge");
  if (topVal) topVal.textContent = data.current_aqi;
  if (topBadge) {
    topBadge.className = "flex items-center px-3.5 py-1.5 rounded-xl text-white font-bold text-sm shadow-md transition-all " +
      (data.current_aqi > 400 ? "badge-severe air-pulse-severe" : (data.current_aqi > 250 ? "bg-red-600" : (data.current_aqi > 150 ? "bg-orange-600" : "bg-emerald-600")));
  }

  // Dashboard Metrics
  const dashAqiVal = document.getElementById("dashAqiVal");
  const dashCategoryBadge = document.getElementById("dashCategoryBadge");
  const dashPrimaryPollutant = document.getElementById("dashPrimaryPollutant");
  const dashPm25Val = document.getElementById("dashPm25Val");
  const dashWhoMultiple = document.getElementById("dashWhoMultiple");
  const dashCigEquiv = document.getElementById("dashCigEquiv");
  const dashInversionStatus = document.getElementById("dashInversionStatus");
  const dashTemp = document.getElementById("dashTemp");
  const dashWindSpeed = document.getElementById("dashWindSpeed");

  if (dashAqiVal) dashAqiVal.textContent = data.current_aqi;
  if (dashCategoryBadge) dashCategoryBadge.textContent = data.category;
  if (dashPrimaryPollutant) dashPrimaryPollutant.textContent = data.primary_pollutants.slice(0, 2).join(", ");
  if (dashPm25Val) dashPm25Val.innerHTML = `${data.pm25} <span class="text-lg font-normal text-slate-400">µg/m³</span>`;
  if (dashWhoMultiple) dashWhoMultiple.textContent = `${(data.pm25 / 15).toFixed(1)}x`;
  
  // Muller & Muller formula: ~22 ug/m3 24h = 1 cigarette
  const cigs = (data.pm25 / 22.0).toFixed(1);
  if (dashCigEquiv) dashCigEquiv.textContent = cigs;

  if (dashInversionStatus) {
    dashInversionStatus.textContent = data.current_aqi > 350 ? "Severe Morning Cap" : "Moderate Boundary Layer";
  }
  if (dashTemp) dashTemp.textContent = `${data.temp_c}°C`;
  if (dashWindSpeed) dashWindSpeed.textContent = `${data.wind_speed_kmh} km/h`;

  // Fetch and update diurnal forecast chart
  loadDiurnalForecast(data.current_aqi);

  // Recalculate health impact
  calculateHealthImpact();
}

// Diurnal Forecast Chart
async function loadDiurnalForecast(aqi) {
  try {
    const res = await fetch(`/api/inversion-forecast?aqi=${aqi}`);
    if (!res.ok) return;
    const json = await res.json();
    renderDiurnalChart(json.hourly_curve);
  } catch (err) {
    console.error("Forecast error:", err);
  }
}

function renderDiurnalChart(curve) {
  const ctx = document.getElementById("diurnalChart");
  if (!ctx) return;

  const labels = curve.map(c => c.label);
  const dataPoints = curve.map(c => c.aqi);
  const pointBgColors = curve.map(c => c.is_optimal_window ? "#10b981" : c.color);
  const pointRadius = curve.map(c => c.is_optimal_window ? 8 : 4);

  if (state.diurnalChart) {
    state.diurnalChart.destroy();
  }

  state.diurnalChart = new Chart(ctx, {
    type: "line",
    data: {
      labels: labels,
      datasets: [{
        label: "Projected AQI",
        data: dataPoints,
        borderColor: "#f59e0b",
        borderWidth: 3,
        tension: 0.35,
        fill: true,
        backgroundColor: "rgba(245, 158, 11, 0.08)",
        pointBackgroundColor: pointBgColors,
        pointBorderColor: "#ffffff",
        pointBorderWidth: 1.5,
        pointRadius: pointRadius,
        pointHoverRadius: 9
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: "#0f172a",
          titleColor: "#10b981",
          bodyColor: "#e2e8f0",
          borderColor: "#334155",
          borderWidth: 1,
          padding: 12,
          callbacks: {
            title: function(items) {
              const idx = items[0].dataIndex;
              return `${curve[idx].label} — ${curve[idx].phase}`;
            },
            label: function(item) {
              const idx = item.dataIndex;
              return [
                `AQI: ${curve[idx].aqi} (${curve[idx].status})`,
                `Guidance: ${curve[idx].safety}`
              ];
            }
          }
        }
      },
      scales: {
        x: {
          grid: { color: "rgba(255, 255, 255, 0.05)" },
          ticks: { color: "#94a3b8", font: { size: 11 } }
        },
        y: {
          grid: { color: "rgba(255, 255, 255, 0.05)" },
          ticks: { color: "#94a3b8", font: { size: 11 } },
          min: 0
        }
      }
    }
  });
}

// CADR Interactive Sizer
function initCADRSliders() {
  const lIn = document.getElementById("roomLengthInput");
  const wIn = document.getElementById("roomWidthInput");
  const hIn = document.getElementById("roomHeightInput");
  const fanIn = document.getElementById("fanCfmInput");
  const filterSel = document.getElementById("filterTypeSelect");
  const numSel = document.getElementById("numFiltersSelect");

  const inputs = [lIn, wIn, hIn, fanIn, filterSel, numSel];
  inputs.forEach(el => {
    if (el) el.addEventListener("input", triggerCADRCalc);
  });

  triggerCADRCalc();
}

async function triggerCADRCalc() {
  const l = parseFloat(document.getElementById("roomLengthInput")?.value || 16);
  const w = parseFloat(document.getElementById("roomWidthInput")?.value || 14);
  const h = parseFloat(document.getElementById("roomHeightInput")?.value || 9.5);
  const cfm = parseFloat(document.getElementById("fanCfmInput")?.value || 450);
  const filterType = document.getElementById("filterTypeSelect")?.value || "MERV-13";
  const numFilters = parseInt(document.getElementById("numFiltersSelect")?.value || 4);

  // Update labels
  const lVal = document.getElementById("roomLengthVal");
  const wVal = document.getElementById("roomWidthVal");
  const hVal = document.getElementById("roomHeightVal");
  const cfmVal = document.getElementById("fanCfmVal");

  if (lVal) lVal.textContent = `${l} ft`;
  if (wVal) wVal.textContent = `${w} ft`;
  if (hVal) hVal.textContent = `${h} ft`;
  if (cfmVal) cfmVal.textContent = `${cfm} CFM`;

  try {
    const res = await fetch("/api/cadr-calculate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        room_length_ft: l,
        room_width_ft: w,
        ceiling_height_ft: h,
        fan_cfm: cfm,
        filter_type: filterType,
        num_filters: numFilters,
        target_ach: 5.0
      })
    });

    if (res.ok) {
      const calc = await res.json();
      const resAch = document.getElementById("resAch");
      const resCadr = document.getElementById("resCadr");
      const resVolume = document.getElementById("resVolume");
      const resCommercialCost = document.getElementById("resCommercialCost");
      const diyCostEst = document.getElementById("diyCostEst");
      const resRatingBadge = document.getElementById("resRatingBadge");

      if (resAch) resAch.textContent = `${calc.ach_achieved} ACH`;
      if (resCadr) resCadr.textContent = `${calc.estimated_cadr} CFM`;
      if (resVolume) resVolume.textContent = `${calc.room_volume_cuft.toLocaleString()} cu.ft`;
      if (resCommercialCost) resCommercialCost.textContent = `₹${calc.commercial_purifier_equiv_cost_inr.toLocaleString()}`;
      if (diyCostEst) diyCostEst.textContent = `₹${calc.estimated_cost_inr.toLocaleString()} (~$${Math.round(calc.estimated_cost_inr/83)})`;
      if (resRatingBadge) {
        resRatingBadge.textContent = calc.rating;
        resRatingBadge.className = calc.is_sufficient
          ? "p-2.5 rounded-lg bg-emerald-950/60 border border-emerald-500/30 text-xs text-center font-bold text-emerald-300"
          : "p-2.5 rounded-lg bg-amber-950/60 border border-amber-500/30 text-xs text-center font-bold text-amber-300";
      }
    }
  } catch (err) {
    console.error("CADR calc error:", err);
  }
}

// Multimodal Vision Upload
function initVisionUpload() {
  const dropZone = document.getElementById("dropZone");
  const fileInput = document.getElementById("visionFileInput");
  const preview = document.getElementById("imagePreview");
  const previewContainer = document.getElementById("previewContainer");
  const removeBtn = document.getElementById("removeImageBtn");
  const runBtn = document.getElementById("runVisionAuditBtn");

  if (!dropZone || !fileInput) return;

  dropZone.addEventListener("click", () => fileInput.click());

  fileInput.addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (file) handleImageFile(file);
  });

  dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropZone.classList.add("border-emerald-500");
  });
  dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("border-emerald-500");
  });
  dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("border-emerald-500");
    const file = e.dataTransfer.files[0];
    if (file) handleImageFile(file);
  });

  if (removeBtn) {
    removeBtn.addEventListener("click", () => {
      state.visionImageBase64 = null;
      preview.src = "";
      previewContainer.classList.add("hidden");
      dropZone.classList.remove("hidden");
      fileInput.value = "";
    });
  }

  if (runBtn) {
    runBtn.addEventListener("click", executeVisionAudit);
  }
}

function handleImageFile(file) {
  const reader = new FileReader();
  reader.onload = (e) => {
    state.visionImageBase64 = e.target.result;
    const preview = document.getElementById("imagePreview");
    const previewContainer = document.getElementById("previewContainer");
    const dropZone = document.getElementById("dropZone");

    if (preview) preview.src = state.visionImageBase64;
    if (dropZone) dropZone.classList.add("hidden");
    if (previewContainer) previewContainer.classList.remove("hidden");
    initLucide();
  };
  reader.readAsDataURL(file);
}

async function executeVisionAudit() {
  if (!state.visionImageBase64) return;
  const runBtn = document.getElementById("runVisionAuditBtn");
  const auditTypeRadio = document.querySelector('input[name="visionAuditType"]:checked');
  const auditType = auditTypeRadio ? auditTypeRadio.value : "room";
  const notes = document.getElementById("visionRoomNotes")?.value || "";

  if (runBtn) {
    runBtn.disabled = true;
    runBtn.innerHTML = `<i data-lucide="loader-2" class="w-4 h-4 animate-spin"></i><span>Analyzing with Gemini Vision...</span>`;
    initLucide();
  }

  try {
    const res = await fetch("/api/vision-audit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        image_base64: state.visionImageBase64,
        audit_type: auditType,
        room_notes: notes,
        profile: state.householdProfile
      })
    });

    if (res.ok) {
      const data = await res.json();
      displayVisionResults(data);
    }
  } catch (err) {
    console.error("Vision audit error:", err);
  } finally {
    if (runBtn) {
      runBtn.disabled = false;
      runBtn.innerHTML = `<i data-lucide="sparkles" class="w-4 h-4"></i><span>Run Gemini Vision Inspection</span>`;
      initLucide();
    }
  }
}

function displayVisionResults(data) {
  const placeholder = document.getElementById("visionPlaceholder");
  const content = document.getElementById("visionContent");
  const severityBadge = document.getElementById("visionSeverityBadge");
  const detectedList = document.getElementById("visionDetectedList");
  const vulnList = document.getElementById("visionVulnerabilitiesList");
  const fixesList = document.getElementById("visionFixesList");
  const impactText = document.getElementById("visionImpactText");

  if (placeholder) placeholder.classList.add("hidden");
  if (content) content.classList.remove("hidden");

  if (severityBadge) {
    severityBadge.textContent = data.smog_or_risk_level;
    severityBadge.className = "text-xs font-bold px-2.5 py-0.5 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-800";
  }

  if (detectedList) {
    detectedList.innerHTML = data.detected_elements.map(item => `<li>${item}</li>`).join("");
  }
  if (vulnList) {
    vulnList.innerHTML = data.critical_vulnerabilities.map(item => `<li>• ${item}</li>`).join("");
  }
  if (fixesList) {
    fixesList.innerHTML = data.actionable_fixes.map(item => `<li>✓ ${item}</li>`).join("");
  }
  if (impactText) {
    impactText.textContent = data.estimated_indoor_aqi_impact;
  }
  initLucide();
}

// Health Impact Calculation
function initImpactListeners() {
  document.querySelectorAll(".impact-action").forEach(cb => {
    cb.addEventListener("change", calculateHealthImpact);
  });
  
  const certBtn = document.getElementById("exportCertificateBtn");
  if (certBtn) {
    certBtn.addEventListener("click", showCertificate);
  }
}

async function calculateHealthImpact() {
  const actions = Array.from(document.querySelectorAll(".impact-action:checked")).map(cb => cb.value);

  try {
    const res = await fetch("/api/health-impact", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        profile: state.householdProfile,
        current_aqi: state.currentAqi,
        actions_taken: actions
      })
    });

    if (res.ok) {
      const data = await res.json();
      updateImpactUI(data);
    }
  } catch (err) {
    console.error("Health impact error:", err);
  }
}

function updateImpactUI(data) {
  const impactAvoidedUg = document.getElementById("impactAvoidedUg");
  const impactCigsSaved = document.getElementById("impactCigsSaved");
  const impactCo2Saved = document.getElementById("impactCo2Saved");
  const impactExposurePct = document.getElementById("impactExposurePct");
  const tableBody = document.getElementById("memberImpactTableBody");

  if (impactAvoidedUg) impactAvoidedUg.innerHTML = `${Math.round(data.household_avoided_pm25_ug).toLocaleString()} <span class="text-sm font-normal text-slate-400">µg</span>`;
  if (impactCigsSaved) impactCigsSaved.innerHTML = `${data.cigarettes_equivalent_saved_total} <span class="text-sm font-normal text-slate-400">cigs</span>`;
  if (impactCo2Saved) impactCo2Saved.innerHTML = `${data.co2_kg_avoided_daily} <span class="text-sm font-normal text-slate-400">kg</span>`;
  if (impactExposurePct) impactExposurePct.textContent = `${data.exposure_reduction_pct}%`;

  if (tableBody && data.members_breakdown) {
    tableBody.innerHTML = data.members_breakdown.map(m => `
      <tr class="hover:bg-slate-900/50">
        <td class="p-3 font-semibold text-white">${m.member_name}</td>
        <td class="p-3">
          <span class="px-2 py-0.5 rounded text-[10px] font-bold ${m.vulnerability_tier.includes('High') || m.vulnerability_tier.includes('Severe') ? 'bg-red-950 text-red-400 border border-red-900/50' : 'bg-slate-800 text-slate-300'}">
            ${m.vulnerability_tier}
          </span>
        </td>
        <td class="p-3 font-mono">${Math.round(m.baseline_inhaled_ug)} µg</td>
        <td class="p-3 font-mono text-emerald-400 font-bold">${Math.round(m.mitigated_inhaled_ug)} µg</td>
        <td class="p-3 font-mono text-cyan-400 font-bold">+${Math.round(m.avoided_inhaled_ug)} µg</td>
        <td class="p-3 font-mono text-orange-400 font-bold">${m.cigarettes_equivalent_avoided} cigs</td>
      </tr>
    `).join("");
  }
}

function showCertificate() {
  const modal = document.getElementById("certModal");
  if (!modal) return;
  const certCity = document.getElementById("certCity");
  const certAvoidedUg = document.getElementById("certAvoidedUg");
  const certCigs = document.getElementById("certCigs");
  const certCo2 = document.getElementById("certCo2");

  const avoidedEl = document.getElementById("impactAvoidedUg");
  const cigsEl = document.getElementById("impactCigsSaved");
  const co2El = document.getElementById("impactCo2Saved");

  if (certCity) certCity.textContent = state.currentCity;
  if (certAvoidedUg && avoidedEl) certAvoidedUg.textContent = avoidedEl.innerText;
  if (certCigs && cigsEl) certCigs.textContent = cigsEl.innerText;
  if (certCo2 && co2El) certCo2.textContent = co2El.innerText;

  modal.classList.remove("hidden");
  initLucide();
}

// GenAI Copilot Chat & Voice Readout
function initChat() {
  const sendBtn = document.getElementById("sendChatBtn");
  const chatInput = document.getElementById("chatInput");
  const audioBtn = document.getElementById("toggleAudioBtn");
  const audioText = document.getElementById("audioStatusText");

  if (sendBtn && chatInput) {
    sendBtn.addEventListener("click", () => handleSendMessage());
    chatInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") handleSendMessage();
    });
  }

  // Quick Chips
  document.querySelectorAll(".quick-chip").forEach(chip => {
    chip.addEventListener("click", () => {
      const msg = chip.getAttribute("data-msg");
      if (msg) {
        switchTab("copilot");
        handleSendMessage(msg);
      }
    });
  });

  if (audioBtn) {
    audioBtn.addEventListener("click", () => {
      state.audioEnabled = !state.audioEnabled;
      if (audioText) {
        audioText.textContent = state.audioEnabled ? "Voice Readout: On" : "Voice Readout: Off";
      }
      if (!state.audioEnabled && window.speechSynthesis) {
        window.speechSynthesis.cancel();
      }
    });
  }
}

async function handleSendMessage(overrideMsg = null) {
  const chatInput = document.getElementById("chatInput");
  const message = (overrideMsg || chatInput?.value || "").trim();
  if (!message) return;

  if (chatInput) chatInput.value = "";
  appendChatMessage("user", message);

  // Show typing bubble
  const typingId = appendTypingIndicator();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: message,
        profile: state.householdProfile,
        current_aqi: state.currentAqi,
        conversation_history: state.conversationHistory
      })
    });

    removeTypingIndicator(typingId);

    if (res.ok) {
      const data = await res.json();
      state.conversationHistory.push({ role: "user", content: message });
      state.conversationHistory.push({ role: "assistant", content: data.reply });
      appendChatMessage("assistant", data.reply, data);

      if (state.audioEnabled) {
        speakResponse(data.reply);
      }
    } else {
      appendChatMessage("assistant", "Apologies, I encountered a connection issue. Please verify your settings or try again.");
    }
  } catch (err) {
    removeTypingIndicator(typingId);
    console.error("Chat error:", err);
    appendChatMessage("assistant", "Network error communicating with PranaRakshak AI.");
  }
}

function appendChatMessage(role, content, metadata = null) {
  const container = document.getElementById("chatMessages");
  if (!container) return;

  const msgDiv = document.createElement("div");
  msgDiv.className = role === "user" ? "flex items-start justify-end space-x-3" : "flex items-start space-x-3";

  if (role === "user") {
    msgDiv.innerHTML = `
      <div class="bg-emerald-600 text-white rounded-2xl rounded-tr-none p-3.5 max-w-xl text-xs sm:text-sm shadow-md">
        ${escapeHtml(content)}
      </div>
      <div class="w-8 h-8 rounded-lg bg-emerald-700 flex items-center justify-center text-white shrink-0 shadow-md">
        <i data-lucide="user" class="w-4 h-4"></i>
      </div>
    `;
  } else {
    // Markdown-like formatting (bolding, lists)
    let formatted = content
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\n\n/g, '<br><br>')
      .replace(/\n1\./g, '<br>1.')
      .replace(/\n2\./g, '<br>2.')
      .replace(/\n3\./g, '<br>3.')
      .replace(/\n4\./g, '<br>4.')
      .replace(/\n5\./g, '<br>5.')
      .replace(/\n- /g, '<br>• ');

    let badgeHtml = "";
    if (metadata && metadata.emergency_level) {
      const color = metadata.emergency_level === "Hazardous" ? "bg-red-950 text-red-400 border-red-800" : "bg-emerald-950 text-emerald-400 border-emerald-800";
      badgeHtml = `<span class="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full border ${color}">${metadata.emergency_level} Alert</span>`;
    }

    msgDiv.innerHTML = `
      <div class="w-8 h-8 rounded-lg bg-emerald-600 flex items-center justify-center text-white shrink-0 shadow-md">
        <i data-lucide="shield" class="w-4 h-4"></i>
      </div>
      <div class="bg-slate-900 border border-slate-800 rounded-2xl rounded-tl-none p-4 max-w-2xl text-xs sm:text-sm text-slate-200 space-y-2 shadow-sm">
        <div class="flex items-center justify-between">
          <span class="font-bold text-emerald-400 text-xs">PranaRakshak AI</span>
          ${badgeHtml}
        </div>
        <div class="prose prose-invert text-xs sm:text-sm leading-relaxed">${formatted}</div>
      </div>
    `;
  }

  container.appendChild(msgDiv);
  container.scrollTop = container.scrollHeight;
  initLucide();
}

function appendTypingIndicator() {
  const container = document.getElementById("chatMessages");
  if (!container) return "";
  const id = "typing-" + Date.now();
  const div = document.createElement("div");
  div.id = id;
  div.className = "flex items-start space-x-3";
  div.innerHTML = `
    <div class="w-8 h-8 rounded-lg bg-emerald-600 flex items-center justify-center text-white shrink-0">
      <i data-lucide="shield" class="w-4 h-4"></i>
    </div>
    <div class="bg-slate-900 border border-slate-800 rounded-2xl rounded-tl-none p-3.5 text-xs text-slate-400 flex items-center space-x-2">
      <span class="w-2 h-2 rounded-full bg-emerald-400 animate-bounce"></span>
      <span class="w-2 h-2 rounded-full bg-emerald-400 animate-bounce" style="animation-delay: 0.15s"></span>
      <span class="w-2 h-2 rounded-full bg-emerald-400 animate-bounce" style="animation-delay: 0.3s"></span>
      <span class="text-xs text-slate-400 font-mono ml-2">PranaRakshak is analyzing aerosol physics...</span>
    </div>
  `;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
  initLucide();
  return id;
}

function removeTypingIndicator(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

function speakResponse(text) {
  if (!('speechSynthesis' in window)) return;
  window.speechSynthesis.cancel();
  // Strip markdown symbols for clean speech
  const clean = text.replace(/[*#_`]/g, '').slice(0, 300);
  const utterance = new SpeechSynthesisUtterance(clean);
  utterance.rate = 1.05;
  utterance.pitch = 1.0;
  window.speechSynthesis.speak(utterance);
}

// Community Micro-Actions
function submitCommunityReport() {
  const loc = document.getElementById("reportLocation")?.value || "";
  const desc = document.getElementById("reportDescription")?.value || "";
  if (!loc) {
    alert("Please enter a landmark or street location.");
    return;
  }
  const notice = `⚠️ URGENT ANTI-SMOG NOTICE\nLocation: ${loc}\nViolation: Open waste / biomass burning\nReported via PranaRakshak Community Watch\nTimestamp: ${new Date().toLocaleString()}`;
  navigator.clipboard.writeText(notice);
  alert("Official Notice copied to clipboard! You can now paste and dispatch this to your municipal hotline, resident RWA group, or local environmental control board.");
}

function copyCarpoolTemplate() {
  const tpl = `🚗 Neighborhood School-Pool & Clean Commute Cluster\nHi Neighbors! AQI is currently hazardous. To protect our kids from toxic gate vehicle idling, we are organizing a shared school-pool. 4 kids per carpool = 75% fewer idling tailpipe emissions at the school entrance! Reply to join our route.`;
  navigator.clipboard.writeText(tpl);
  alert("Carpool invitation copied to clipboard! Ready to paste into your neighborhood WhatsApp/Telegram group.");
}

// API Key Modal
function initApiKeyModal() {
  const openBtn = document.getElementById("openApiKeyModal");
  const modal = document.getElementById("apiKeyModal");
  const closeBtn = document.getElementById("closeApiKeyModal");
  const cancelBtn = document.getElementById("cancelApiKeyBtn");
  const saveBtn = document.getElementById("saveApiKeyBtn");
  const input = document.getElementById("geminiApiKeyInput");

  if (openBtn) openBtn.addEventListener("click", () => modal.classList.remove("hidden"));
  if (closeBtn) closeBtn.addEventListener("click", () => modal.classList.add("hidden"));
  if (cancelBtn) cancelBtn.addEventListener("click", () => modal.classList.add("hidden"));

  if (saveBtn) {
    saveBtn.addEventListener("click", async () => {
      const key = input.value.trim();
      if (!key) {
        alert("Please enter a valid Gemini API key.");
        return;
      }
      try {
        const res = await fetch("/api/set-api-key", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ api_key: key })
        });
        if (res.ok) {
          alert("Gemini GenAI configured successfully!");
          modal.classList.add("hidden");
        }
      } catch (err) {
        console.error("API key config error:", err);
      }
    });
  }
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}
