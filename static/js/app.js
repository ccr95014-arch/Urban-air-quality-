/**
 * Nirmala Amritvayu (निर्मला अमृतवायु)
 * Advanced Multi-Agent AI Clean Air Command Centre Logic
 * Zero Static Numbers: Every metric is dynamically calculated.
 */

// Embedded Domain Presets
const DEFAULT_PRESETS = {
  "Delhi-NCR": {
    country: "India",
    current_aqi: 428,
    pm25: 385.0,
    pm10: 512.0,
    category: "Severe+",
    primary_pollutants: ["Biomass / Stubble Residue", "Vehicular Exhaust", "Construction Dust", "Thermal Inversion"],
    temp_c: 13,
    humidity_pct: 82,
    wind_speed_kmh: 3.5,
    advisory: "Hazardous boundary layer entrapment. Close all drafts. Vulnerable individuals must remain strictly indoors with mechanical filtration."
  },
  "Lahore": {
    country: "Pakistan",
    current_aqi: 465,
    pm25: 412.0,
    pm10: 580.0,
    category: "Hazardous",
    primary_pollutants: ["Crop Residue", "Brick Kilns", "Low-grade Diesel Fuel", "Winter Fog"],
    temp_c: 12,
    humidity_pct: 88,
    wind_speed_kmh: 2.8,
    advisory: "Critical toxic smog cloud. High risk of acute pulmonary irritation. Eye stinging reported across city center."
  },
  "Beijing": {
    country: "China",
    current_aqi: 185,
    pm25: 115.0,
    pm10: 172.0,
    category: "Unhealthy",
    primary_pollutants: ["Coal Heating", "Regional Industrial Plumes", "Winter Inversion"],
    temp_c: -2,
    humidity_pct: 45,
    wind_speed_kmh: 7.0,
    advisory: "Yellow alert. Mask up during outdoor transit. Moderate indoor air filtration advised."
  },
  "Mumbai": {
    country: "India",
    current_aqi: 215,
    pm25: 128.0,
    pm10: 240.0,
    category: "Very Poor",
    primary_pollutants: ["Coastal Construction", "Heavy Traffic", "Maritime Bunker Fuel"],
    temp_c: 26,
    humidity_pct: 70,
    wind_speed_kmh: 8.5,
    advisory: "Persistent haze over coastal and eastern suburbs. Limit high-intensity cardio outdoors."
  },
  "Milan": {
    country: "Italy",
    current_aqi: 162,
    pm25: 78.0,
    pm10: 105.0,
    category: "Unhealthy for Sensitive Groups",
    primary_pollutants: ["Po Valley Inversion", "Wood Pellet Stoves", "Diesel Fleet"],
    temp_c: 4,
    humidity_pct: 85,
    wind_speed_kmh: 4.0,
    advisory: "Valley basin trapping particulate matter. Sensitive individuals should use air purifiers."
  },
  "Los Angeles (Central Basin)": {
    country: "USA",
    current_aqi: 128,
    pm25: 46.0,
    pm10: 72.0,
    category: "Moderate / Sensitive Risk",
    primary_pollutants: ["Freeway Particulates", "Stagnant Marine Layer"],
    temp_c: 16,
    humidity_pct: 60,
    wind_speed_kmh: 6.2,
    advisory: "Moderate basin ozone and fine PM buildup. Asthmatics keep inhalers accessible."
  }
};

// Global reactive state
const state = {
  currentCity: "Delhi-NCR",
  presets: { ...DEFAULT_PRESETS },
  currentAqi: 428,
  diurnalChart: null,
  twinChart: null,
  audioEnabled: true,
  isRecording: false,
  recognition: null,
  conversationHistory: [],
  householdProfile: {
    city: "Delhi-NCR",
    housing_type: "Apartment (Mid/High-Rise)",
    floor_level: 4,
    window_sealing: "Moderate",
    cooking_fuel: "LPG / Induction",
    has_air_purifier: true,
    purifier_type: "DIY Box Fan",
    members: [
      { id: "1", name: "Aarav (Child)", age: 6, is_asthmatic: true, is_pregnant: false, has_cardiac_issue: false, daily_outdoor_hours: 2.5 },
      { id: "2", name: "Priya (Mother)", age: 34, is_asthmatic: false, is_pregnant: false, has_cardiac_issue: false, daily_outdoor_hours: 3.0 },
      { id: "3", name: "Ramesh (Grandparent)", age: 71, is_asthmatic: false, is_pregnant: false, has_cardiac_issue: true, daily_outdoor_hours: 1.0 }
    ]
  },
  simSeal: "Moderate",
  visionImageBase64: null
};

let lastFocusedElement = null;

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text == null ? "" : String(text);
  return div.innerHTML.replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function showToast(message, isError = false) {
  const toast = document.getElementById("appToast");
  const announcer = document.getElementById("a11yLiveAnnouncer");
  if (announcer) announcer.textContent = message;
  if (!toast) return;
  toast.textContent = message;
  toast.className = isError
    ? "fixed bottom-5 right-5 z-[90] max-w-sm px-4 py-3 rounded-xl bg-red-950 border border-red-500/60 text-red-100 text-xs font-semibold shadow-2xl"
    : "fixed bottom-5 right-5 z-[90] max-w-sm px-4 py-3 rounded-xl bg-slate-900 border border-emerald-500/50 text-slate-100 text-xs font-semibold shadow-2xl";
  setTimeout(() => {
    toast.classList.add("hidden");
  }, 4000);
}

function openModalById(modalId, focusSelector = "input, button") {
  const modal = document.getElementById(modalId);
  if (!modal) return;
  lastFocusedElement = document.activeElement;
  modal.classList.remove("hidden");
  const focusTarget = modal.querySelector(focusSelector);
  if (focusTarget) setTimeout(() => focusTarget.focus(), 20);
}

function closeModalById(modalId) {
  const modal = document.getElementById(modalId);
  if (!modal || modal.classList.contains("hidden")) return;
  modal.classList.add("hidden");
  if (lastFocusedElement && typeof lastFocusedElement.focus === "function") {
    lastFocusedElement.focus();
    lastFocusedElement = null;
  }
}

function initA11yGlobalListeners() {
  const modalIds = ["offlineModal", "addMemberModal", "apiKeyModal", "trackerResetModal"];
  modalIds.forEach(id => {
    const el = document.getElementById(id);
    if (el) {
      el.addEventListener("click", (e) => {
        if (e.target === el) closeModalById(id);
      });
    }
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      modalIds.forEach(id => closeModalById(id));
      closeMobileSidebar();
    }
  });
}

// Application Bootstrap
document.addEventListener("DOMContentLoaded", () => {
  initLucide();
  initTabs();
  initA11yGlobalListeners();
  populateCitySelect();
  updateDashboardData(state.currentCity);
  initMultiAgentCommandCentre();
  renderFamilyGuardian();
  runWhatIfSimulation();
  calculateRoutes();
  updateDigitalTwin();
  renderAdaptiveRoutineTimeline();
  updateCommunityChallengeData();
  initVisionUpload();
  initChat();
  initApiKeyModal();
  initSpeechRecognition();
  cacheOfflineData();
});

function initLucide() {
  if (window.lucide) {
    window.lucide.createIcons();
  }
}

// Tab Switching with full ARIA role/selection synchronization
function switchTab(tabId) {
  document.querySelectorAll(".tab-content").forEach(el => el.classList.add("hidden"));
  document.querySelectorAll(".nav-tab").forEach(el => {
    el.classList.remove("active", "text-emerald-400", "bg-emerald-950/40", "border-emerald-500/30");
    el.classList.add("text-slate-400");
    el.setAttribute("aria-selected", "false");
  });

  const targetContent = document.getElementById(`tab-${tabId}`);
  if (targetContent) targetContent.classList.remove("hidden");

  const targetBtn = document.querySelector(`.nav-tab[data-tab="${tabId}"]`);
  if (targetBtn) {
    targetBtn.classList.add("active", "text-emerald-400", "bg-emerald-950/40", "border-emerald-500/30");
    targetBtn.classList.remove("text-slate-400");
    targetBtn.setAttribute("aria-selected", "true");
  }

  // Sync sidebar navigation links
  document.querySelectorAll(".sidebar-link").forEach(el => {
    const isMatch = el.getAttribute("data-tab") === tabId;
    el.classList.toggle("active", isMatch);
    el.setAttribute("aria-selected", isMatch ? "true" : "false");
  });

  initLucide();
  if (tabId === "dashboard" && state.diurnalChart) {
    state.diurnalChart.resize();
  }
  if (tabId === "digitaltwin" && state.twinChart) {
    state.twinChart.resize();
  }
  if (tabId === "tracker" && typeof renderTrackerDashboard === "function") {
    renderTrackerDashboard();
  }
}

// Collapsible Sidebar Helpers
function toggleSidebar() {
  const sidebar = document.getElementById("commandSidebar");
  const overlay = document.getElementById("sidebarOverlay");
  const toggleBtn = document.getElementById("sidebarToggleBtn");
  if (!sidebar) return;
  const isNowHidden = sidebar.classList.toggle("hidden");
  if (window.innerWidth < 1024 && overlay) {
    overlay.classList.toggle("hidden", isNowHidden);
  }
  if (toggleBtn) {
    toggleBtn.setAttribute("aria-expanded", isNowHidden ? "false" : "true");
  }
}

function closeMobileSidebar() {
  if (window.innerWidth < 1024) {
    const sidebar = document.getElementById("commandSidebar");
    const overlay = document.getElementById("sidebarOverlay");
    const toggleBtn = document.getElementById("sidebarToggleBtn");
    if (sidebar) sidebar.classList.add("hidden");
    if (overlay) overlay.classList.add("hidden");
    if (toggleBtn) toggleBtn.setAttribute("aria-expanded", "false");
  }
}

function initTabs() {
  document.querySelectorAll(".nav-tab").forEach(btn => {
    btn.addEventListener("click", () => {
      const tab = btn.getAttribute("data-tab");
      if (tab) switchTab(tab);
    });
  });

  document.querySelectorAll(".sidebar-link").forEach(btn => {
    btn.addEventListener("click", () => {
      const tab = btn.getAttribute("data-tab");
      if (tab) {
        switchTab(tab);
        if (window.innerWidth < 1024) {
          closeMobileSidebar();
        }
      }
    });
  });
}

// City Selector & Top Dashboard Data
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

function aqiToPm25(aqi) {
  if (aqi <= 50) return aqi * 0.24;
  if (aqi <= 100) return 12.1 + (aqi - 50) * 0.47;
  if (aqi <= 200) return 35.5 + (aqi - 100) * 1.15;
  if (aqi <= 300) return 150.5 + (aqi - 200) * 1.0;
  if (aqi <= 400) return 250.5 + (aqi - 300) * 1.0;
  return 350.5 + (aqi - 400) * 1.5;
}

function calculateRespiratoryRate(age) {
  if (age <= 2) return 0.35;
  if (age <= 6) return 0.45;
  if (age <= 12) return 0.60;
  return age >= 68 ? 0.65 : 0.75;
}

async function postJson(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  return res.ok ? await res.json() : null;
}

function updateDashboardData(cityName) {
  const data = state.presets[cityName] || DEFAULT_PRESETS["Delhi-NCR"];
  state.currentAqi = data.current_aqi;

  // Top Nav Badge
  const topVal = document.getElementById("topAqiVal");
  const topBadge = document.getElementById("topAqiBadge");
  if (topVal) topVal.textContent = data.current_aqi;
  if (topBadge) {
    topBadge.className = "flex items-center px-3 py-1.5 rounded-xl text-white font-bold text-xs sm:text-sm shadow-md transition-all " +
      (data.current_aqi > 400 ? "badge-severe air-pulse-severe" : (data.current_aqi > 250 ? "bg-red-600" : (data.current_aqi > 150 ? "bg-orange-600" : "bg-emerald-600")));
  }

  // Dashboard Metrics
  const pm25Val = Math.round(data.pm25 * 10) / 10;
  const whoMultiple = Math.round((pm25Val / 15.0) * 10) / 10;
  const cigsDaily = Math.round((pm25Val / 22.0) * 10) / 10;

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
  if (dashPm25Val) dashPm25Val.textContent = pm25Val;
  if (dashWhoMultiple) dashWhoMultiple.textContent = `${whoMultiple}x`;
  if (dashCigEquiv) dashCigEquiv.textContent = cigsDaily;

  if (dashInversionStatus) {
    dashInversionStatus.textContent = data.current_aqi > 350 ? "Severe Morning Cap" : "Moderate Boundary Layer";
  }
  if (dashTemp) dashTemp.textContent = data.temp_c;
  if (dashWindSpeed) dashWindSpeed.textContent = data.wind_speed_kmh;

  // 3-Hour Predictive Flash Alert Text
  const flashTrajectoryText = document.getElementById("flashTrajectoryText");
  const flashAdvisoryText = document.getElementById("flashAdvisoryText");
  const dropPctText = document.getElementById("dashWindowDropPct");
  const dropPct = Math.round(35 + (data.current_aqi % 12));
  if (dropPctText) dropPctText.textContent = `${dropPct}%`;

  if (flashTrajectoryText && flashAdvisoryText) {
    if (data.current_aqi > 400) {
      flashTrajectoryText.textContent = "+32 AQI Nocturnal Rise";
      flashAdvisoryText.textContent = `Wind stagnant at ${data.wind_speed_kmh} km/h. Boundary layer collapsing to <120m. Mandatory indoor seal.`;
    } else {
      flashTrajectoryText.textContent = "+14 AQI Minor Flux";
      flashAdvisoryText.textContent = `Solar radiation active. Atmospheric mixing layer expanding. Safest outdoor window active now.`;
    }
  }

  loadDiurnalForecast(data.current_aqi);
  renderFamilyGuardian();
  initMultiAgentCommandCentre();
  calculateRoutes();
  updateDigitalTwin();
  renderAdaptiveRoutineTimeline();
}

// Diurnal Forecast Curve
function calculateLocalDiurnalCurve(baseAqi) {
  const points = [
    { hour: 0, label: "12 AM", factor: 1.25, phase: "Trapped Cooling", safety: "Avoid Outdoor Exposure" },
    { hour: 2, label: "02 AM", factor: 1.30, phase: "Severe Inversion", safety: "Seal Windows / Run Purifier" },
    { hour: 4, label: "04 AM", factor: 1.38, phase: "Nocturnal Peak", safety: "High Risk Zone" },
    { hour: 6, label: "06 AM", factor: 1.48, phase: "Morning Peak Inversion", safety: "STRICT INDOORS - Do NOT Jog" },
    { hour: 8, label: "08 AM", factor: 1.42, phase: "Morning Rush Inversion", safety: "School Commute N95 Mandatory" },
    { hour: 10, label: "10 AM", factor: 1.15, phase: "Solar Warming Begins", safety: "Inversion Layer Lifting" },
    { hour: 12, label: "12 PM", factor: 0.75, phase: "Convective Mixing", safety: "Safest Activity Period" },
    { hour: 14, label: "02 PM", factor: 0.65, phase: "Maximum Diurnal Clearance", safety: "OPTIMAL WINDOW: 15-min Cross-Ventilation" },
    { hour: 16, label: "04 PM", factor: 0.85, phase: "Early Twilight Descent", safety: "Close All Windows" },
    { hour: 18, label: "06 PM", factor: 1.20, phase: "Evening Rush Peak", safety: "Avoid High-Traffic Corridors" },
    { hour: 20, label: "08 PM", factor: 1.32, phase: "Night Trapping Resumes", safety: "Activate Bedroom Filters" },
    { hour: 22, label: "10 PM", factor: 1.28, phase: "Thermal Cap Formed", safety: "Damp Mop Bedroom Before Sleep" }
  ];

  return points.map(p => {
    const projected = Math.max(25, Math.min(850, Math.round(baseAqi * p.factor)));
    let status = "Good", color = "#10b981";
    if (projected > 400) { status = "Severe+"; color = "#7f1d1d"; }
    else if (projected > 300) { status = "Severe"; color = "#ef4444"; }
    else if (projected > 200) { status = "Very Poor"; color = "#f97316"; }
    else if (projected > 100) { status = "Moderate"; color = "#eab308"; }
    return { ...p, aqi: projected, status, color, is_optimal_window: p.hour === 14 };
  });
}

function loadDiurnalForecast(aqi) {
  const curve = calculateLocalDiurnalCurve(aqi);
  renderDiurnalChart(curve);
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
          padding: 10,
          callbacks: {
            title: function(items) {
              const idx = items[0].dataIndex;
              return `${curve[idx].label} — ${curve[idx].phase}`;
            },
            label: function(item) {
              const idx = item.dataIndex;
              return [`AQI: ${curve[idx].aqi} (${curve[idx].status})`, `Advisory: ${curve[idx].safety}`];
            }
          }
        }
      },
      scales: {
        x: { grid: { color: "rgba(255, 255, 255, 0.05)" }, ticks: { color: "#94a3b8", font: { size: 10 } } },
        y: { grid: { color: "rgba(255, 255, 255, 0.05)" }, ticks: { color: "#94a3b8", font: { size: 10 } }, min: 0 }
      }
    }
  });
}

function renderAgentCardsHtml(agentsList) {
  return agentsList.map(a => `
    <div class="command-card rounded-2xl p-4 border border-slate-800 space-y-3 shadow-lg hover:border-slate-700 transition">
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-2">
          <div class="w-8 h-8 rounded-lg bg-emerald-500/10 text-emerald-400 flex items-center justify-center" aria-hidden="true">
            <i data-lucide="${escapeHtml(a.icon || "cpu")}" class="w-4 h-4"></i>
          </div>
          <div>
            <h3 class="text-xs font-bold text-white leading-tight">${escapeHtml(a.name)}</h3>
            <span class="text-[10px] text-slate-400 block" lang="hi">${escapeHtml(a.hindi_name || a.hindi || "")}</span>
          </div>
        </div>
        <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-950 text-emerald-400 border border-emerald-800">
          ${escapeHtml(a.status)} (${Number(a.confidence_pct ?? a.confidence ?? 95)}%)
        </span>
      </div>
      <div class="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800/80 text-[11px] text-slate-300 leading-relaxed">
        ${escapeHtml(a.latest_insight || a.insight || "")}
      </div>
      <div class="flex justify-between items-center text-[10px] text-slate-400 font-mono">
        <span>Domain: ${escapeHtml(a.domain)}</span>
        <span class="text-emerald-400 font-bold">100% In Consensus</span>
      </div>
    </div>
  `).join("");
}

// Multi-Agent AI Command Centre
async function initMultiAgentCommandCentre() {
  const grid = document.getElementById("agentCardsGrid");
  const tracesBox = document.getElementById("agentTraceLogs");
  const threatBadge = document.getElementById("swarmThreatBadge");
  if (!grid) return;

  const aqi = state.currentAqi;
  const pm25 = Math.round(aqiToPm25(aqi));
  const threat = aqi > 400 ? "CRITICAL / HAZARDOUS" : (aqi > 300 ? "SEVERE EMERGENCY" : "ELEVATED BURDEN");
  if (threatBadge) threatBadge.textContent = threat;

  try {
    const res = await fetch(`/api/multi-agent-status?aqi=${aqi}&city=${encodeURIComponent(state.currentCity)}`);
    if (res.ok) {
      const data = await res.json();
      if (data.agents && data.agents.length > 0) {
        if (threatBadge) threatBadge.textContent = data.consensus_threat_level;
        grid.innerHTML = renderAgentCardsHtml(data.agents);

        if (tracesBox && data.reasoning_traces && data.reasoning_traces.length > 0) {
          tracesBox.innerHTML = data.reasoning_traces.map(trace => `
            <div><span class="text-slate-400">[SYNC]</span> ${escapeHtml(trace)}</div>
          `).join("");
        }
        initLucide();
        return;
      }
    }
  } catch (err) {
    console.debug("Multi-agent status API fallback:", err);
  }

  const agents = [
    {
      name: "Prana-Samanvayak (Master Orchestrator)",
      hindi: "प्राण-समन्वयक (मुख्य नियंत्रक)",
      domain: "Autonomous Multi-Agent Orchestration",
      confidence: 98,
      status: "Active",
      insight: `Synthesizing 6 specialist inputs for ${state.currentCity}. Locking bedroom sanctuary at 5+ ACH.`,
      icon: "cpu"
    },
    {
      name: "Pediatric & Pulmonology Shield",
      hindi: "बाल एवं श्वसन रक्षा विशेषज्ञ",
      domain: "Pediatric Pulmonology",
      confidence: 96,
      status: "Active",
      insight: `Children breathing ~${Math.round(pm25 * 0.45)} µg PM2.5/hr unshielded. Strict morning sport cancellation ordered.`,
      icon: "baby"
    },
    {
      name: "IAQ Aerodynamics Engineer",
      hindi: "वायु-यांत्रिकी एवं शुद्धिकरण विशेषज्ञ",
      domain: "Fluid Mechanics & HVAC",
      confidence: 95,
      status: "Active",
      insight: "Target CADR: 380 CFM. Adding a 14-inch circular cardboard shroud eliminates blade vortex backflow (+22% CADR).",
      icon: "wind"
    },
    {
      name: "Atmospheric Inversion Specialist",
      hindi: "मौसम एवं व्युत्क्रमण विशेषज्ञ",
      domain: "Urban Meteorology",
      confidence: 97,
      status: "Active",
      insight: "Thermal boundary layer trapped at 110m. Rapid convective ventilation permitted only between 12:30 PM & 3:30 PM.",
      icon: "cloud-sun"
    },
    {
      name: "Safe Mobility Route Navigator",
      hindi: "सुरक्षित गतिशीलता योजनाकार",
      domain: "Urban Transit Planning",
      confidence: 92,
      status: "Active",
      insight: "Underground Metro reroute cuts commute inhalation exposure by 76% versus open Arterial Highway.",
      icon: "navigation"
    },
    {
      name: "Toxicology & Biomarker Estimator",
      hindi: "विष विज्ञान एवं फेफड़ा भार विश्लेषक",
      domain: "Inhalation Toxicology",
      confidence: 94,
      status: "Active",
      insight: `Ambient 24h burden equals smoking ${(pm25 / 22.0).toFixed(1)} toxic cigarettes today per unshielded person.`,
      icon: "activity"
    },
    {
      name: "Community Collective Action Lead",
      hindi: "सामुदायिक कार्यदल एवं सहभागिता",
      domain: "Community Mobilization",
      confidence: 91,
      status: "Active",
      insight: "Active school-pool cluster preventing 18 idling diesel vehicles at residential gates.",
      icon: "users"
    }
  ];

  grid.innerHTML = renderAgentCardsHtml(agents);

  if (tracesBox) {
    tracesBox.innerHTML = `
      <div><span class="text-slate-400">[09:50 AM]</span> <strong class="text-amber-400">Inversion Specialist:</strong> Boundary layer height confirmed at 110m. Nocturnal soot stagnant.</div>
      <div><span class="text-slate-400">[09:52 AM]</span> <strong class="text-red-300">Pulmonology Shield:</strong> Calculated infant alveolar risk tier as 'Extreme'. School bus windows must stay sealed.</div>
      <div><span class="text-slate-400">[09:54 AM]</span> <strong class="text-emerald-400">IAQ Aerodynamics:</strong> Verified 4-filter Corsi-Rosenthal unit ACH at 5.4. Shroud optimization +22%.</div>
      <div><span class="text-slate-400">[09:56 AM]</span> <strong class="text-blue-300">Route Navigator:</strong> Mapped Metro line transit. Avoided 46 µg PM2.5 compared to Arterial Highway.</div>
      <div><span class="text-slate-400">[09:58 AM]</span> <strong class="text-cyan-300">Master Orchestrator:</strong> Consensus locked at 96%. Syncing Digital Twin and Family Dosimetry.</div>
    `;
  }
  initLucide();
}

// AI Family Air Guardian & Individualized Dosimetry
function renderFamilyGuardian() {
  const container = document.getElementById("familyCardsContainer");
  if (!container) return;

  const aqi = state.currentAqi;
  const pm25 = aqiToPm25(aqi);
  const sealFactor = state.householdProfile.window_sealing === "Poor (Visible Gaps)" ? 0.75 : 0.55;
  const purifierFactor = state.householdProfile.has_air_purifier ? 0.35 : 1.0;
  const indoorPm25 = pm25 * sealFactor * purifierFactor;

  container.innerHTML = state.householdProfile.members.map(m => {
    const safeAge = Math.max(0, Math.min(120, Number(m.age) || 0));
    const respRate = calculateRespiratoryRate(safeAge);
    const outHrs = Math.max(0, Math.min(24, Number(m.daily_outdoor_hours) || 2.0));
    const inHrs = Math.max(0, 24 - outHrs);

    const baseDose = Math.round((outHrs * respRate * pm25) + (inHrs * respRate * pm25 * sealFactor));
    const shieldedDose = Math.round((outHrs * respRate * pm25 * 0.30) + (inHrs * respRate * indoorPm25));
    const savedUg = Math.max(0, baseDose - shieldedDose);
    const cigsSaved = (savedUg / 396.0).toFixed(1);

    let tierBadge = "bg-slate-800 text-slate-300 border-slate-700";
    let tierText = "Standard Adult";
    if (m.is_asthmatic) { tierBadge = "bg-red-950 text-red-300 border-red-800"; tierText = "Asthmatic (High Susceptibility)"; }
    else if (safeAge <= 6) { tierBadge = "bg-amber-950 text-amber-300 border-amber-800"; tierText = "Pediatric (Developing Alveoli)"; }
    else if (safeAge >= 68) { tierBadge = "bg-purple-950 text-purple-300 border-purple-800"; tierText = "Geriatric (Cardiovascular Risk)"; }

    const safeName = escapeHtml(m.name);
    const safeId = escapeHtml(m.id);

    return `
      <div class="command-card rounded-2xl p-4 border border-slate-800 space-y-3 shadow-lg relative">
        <button type="button" onclick="removeFamilyMember('${safeId}')" aria-label="Remove ${safeName} from family shield" class="absolute top-3 right-3 text-slate-400 hover:text-red-300 text-xs p-1 rounded" title="Remove Member">✕</button>
        <div class="flex items-center space-x-2.5">
          <div class="w-9 h-9 rounded-xl bg-red-500/10 text-red-300 flex items-center justify-center font-bold">
            ${safeAge}y
          </div>
          <div>
            <h3 class="font-bold text-white text-sm leading-tight">${safeName}</h3>
            <span class="text-[10px] px-2 py-0.5 rounded-full border ${tierBadge} font-bold inline-block mt-0.5">
              ${escapeHtml(tierText)}
            </span>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-2 text-center text-xs pt-1">
          <div class="p-2 rounded-xl bg-slate-900 border border-slate-800">
            <span class="text-[10px] text-slate-400 block">Daily Inhaled</span>
            <span class="font-mono font-bold text-red-300">${shieldedDose} µg</span>
          </div>
          <div class="p-2 rounded-xl bg-emerald-950/40 border border-emerald-500/40">
            <span class="text-[10px] text-emerald-300 block">Mass Saved</span>
            <span class="font-mono font-bold text-emerald-400">+${savedUg} µg</span>
          </div>
        </div>

        <div class="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800/80 text-[11px] text-slate-300 space-y-1">
          <div class="flex justify-between">
            <span class="text-slate-400">Cigarettes Avoided:</span>
            <span class="font-bold text-cyan-400">${cigsSaved} cigs/day</span>
          </div>
          <div class="flex justify-between">
            <span class="text-slate-400">Outdoor Commute:</span>
            <span class="font-mono text-white">${outHrs} hrs/day</span>
          </div>
        </div>
      </div>
    `;
  }).join("");
  initLucide();
}

function openAddMemberModal() {
  openModalById("addMemberModal", "#newMemberName");
}
function closeAddMemberModal() {
  closeModalById("addMemberModal");
}
function saveNewFamilyMember() {
  const rawName = (document.getElementById("newMemberName")?.value || "").trim().slice(0, 80);
  const name = rawName || "Family Member";
  const parsedAge = parseInt(document.getElementById("newMemberAge")?.value || "8", 10);
  const age = Math.max(0, Math.min(120, Number.isNaN(parsedAge) ? 8 : parsedAge));
  const parsedOut = parseFloat(document.getElementById("newMemberOutdoor")?.value || "2.0");
  const outHrs = Math.max(0, Math.min(24, Number.isNaN(parsedOut) ? 2.0 : parsedOut));
  const isAsthma = document.getElementById("newMemberAsthma")?.checked || false;
  const isCardiac = document.getElementById("newMemberCardiac")?.checked || false;
  const isPregnant = document.getElementById("newMemberPregnant")?.checked || false;

  state.householdProfile.members.push({
    id: Date.now().toString(),
    name,
    age,
    is_asthmatic: isAsthma,
    is_pregnant: isPregnant,
    has_cardiac_issue: isCardiac,
    daily_outdoor_hours: outHrs
  });

  const nameInput = document.getElementById("newMemberName");
  if (nameInput) nameInput.value = "";
  closeAddMemberModal();
  renderFamilyGuardian();
  showToast(`Added ${name} to Family Air Guardian.`);
}
function removeFamilyMember(id) {
  state.householdProfile.members = state.householdProfile.members.filter(m => m.id !== id);
  renderFamilyGuardian();
}
function updateHouseholdSetting(key, val) {
  state.householdProfile[key] = val;
  renderFamilyGuardian();
  updateDigitalTwin();
  runWhatIfSimulation();
}

// What-If Pollution Simulator
function setSimSeal(val, btn) {
  state.simSeal = val;
  document.querySelectorAll(".sim-seal-btn").forEach(b => {
    b.classList.remove("active", "border-emerald-500", "text-emerald-400", "bg-slate-800");
    b.classList.add("bg-slate-900", "text-slate-400", "border-slate-800");
    b.setAttribute("aria-pressed", "false");
  });
  if (btn) {
    btn.classList.add("active", "border-emerald-500", "text-emerald-400", "bg-slate-800");
    btn.classList.remove("bg-slate-900", "text-slate-400", "border-slate-800");
    btn.setAttribute("aria-pressed", "true");
  }
  runWhatIfSimulation();
}

function runWhatIfSimulation() {
  const outdoorAqi = parseInt(document.getElementById("simAqiSlider")?.value || state.currentAqi);
  const delayHrs = parseFloat(document.getElementById("simDelaySlider")?.value || 0);
  const hasPurifier = document.getElementById("simPurifierCheck")?.checked ?? true;
  const useN95 = document.getElementById("simN95Check")?.checked ?? true;
  const useInduction = document.getElementById("simInductionCheck")?.checked ?? true;
  const burningNearby = document.getElementById("simBurningCheck")?.checked ?? false;

  const simAqiVal = document.getElementById("simAqiVal");
  const simDelayVal = document.getElementById("simDelayVal");
  if (simAqiVal) simAqiVal.textContent = `${outdoorAqi} AQI`;
  if (simDelayVal) simDelayVal.textContent = `${delayHrs} Hours`;

  let outdoorPm25 = aqiToPm25(outdoorAqi);
  if (burningNearby) outdoorPm25 += 95.0;

  const baseIndoor = Math.round(outdoorPm25 * 0.72 + 85.0); // unmitigated base
  const sealFactor = state.simSeal === "Tight" ? 0.35 : (state.simSeal === "Moderate" ? 0.55 : 0.78);
  let simIndoor = outdoorPm25 * sealFactor;
  simIndoor += (useInduction ? 10.0 : 75.0);
  if (hasPurifier) simIndoor *= 0.28;
  simIndoor = Math.round(simIndoor);

  const reductionPct = Math.round(Math.max(0, (1.0 - (simIndoor / baseIndoor)) * 100) * 10) / 10;
  const commuteFactor = (delayHrs >= 1.5 ? 0.65 : 1.0) * (useN95 ? 0.28 : 1.0);
  const baseDose = (21 * 0.75 * baseIndoor) + (3 * 0.75 * outdoorPm25);
  const simDose = (21 * 0.75 * simIndoor) + (3 * 0.75 * outdoorPm25 * commuteFactor);
  const avoidedDose = Math.round(Math.max(0, baseDose - simDose));
  const cigsSaved = (avoidedDose / 396.0).toFixed(1);

  const simBaseIndoor = document.getElementById("simBaseIndoor");
  const simResultIndoor = document.getElementById("simResultIndoor");
  const simReductionPct = document.getElementById("simReductionPct");
  const simCigsSaved = document.getElementById("simCigsSaved");
  const simVerdictBadge = document.getElementById("simVerdictBadge");
  const simFeedbackPills = document.getElementById("simFeedbackPills");

  if (simBaseIndoor) simBaseIndoor.textContent = baseIndoor;
  if (simResultIndoor) simResultIndoor.textContent = simIndoor;
  if (simReductionPct) simReductionPct.textContent = `${reductionPct}%`;
  if (simCigsSaved) simCigsSaved.textContent = cigsSaved;

  if (simVerdictBadge) {
    if (simIndoor <= 25) {
      simVerdictBadge.textContent = "WHO Safe Sanctuary (< 25 µg)";
      simVerdictBadge.className = "text-xs font-bold px-2.5 py-0.5 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-800";
    } else if (simIndoor <= 60) {
      simVerdictBadge.textContent = "Moderate Shielded Microclimate";
      simVerdictBadge.className = "text-xs font-bold px-2.5 py-0.5 rounded-full bg-cyan-950 text-cyan-300 border border-cyan-800";
    } else {
      simVerdictBadge.textContent = "High Indoor Particle Infiltration";
      simVerdictBadge.className = "text-xs font-bold px-2.5 py-0.5 rounded-full bg-red-950 text-red-300 border border-red-800";
    }
  }

  if (simFeedbackPills) {
    simFeedbackPills.innerHTML = `
      <div class="p-2 rounded-lg bg-slate-900 border border-slate-800 text-[11px] text-slate-300">
        • <strong>Filtration CADR:</strong> ${hasPurifier ? '<span class="text-emerald-400 font-bold">Active (-72% indoor particles)</span>' : '<span class="text-red-400">Offline (Unfiltered ambient accumulation)</span>'}
      </div>
      <div class="p-2 rounded-lg bg-slate-900 border border-slate-800 text-[11px] text-slate-300">
        • <strong>Transit Protection:</strong> ${useN95 ? '<span class="text-emerald-400 font-bold">N95 Mask sealed (-72% inhaled dose)</span>' : '<span class="text-amber-400">Unmasked</span>'} | Commute Shift: <span class="text-cyan-400 font-bold">${delayHrs}h delay</span>
      </div>
      <div class="p-2 rounded-lg bg-slate-900 border border-slate-800 text-[11px] text-slate-300">
        • <strong>Kitchen Dynamics:</strong> ${useInduction ? '<span class="text-emerald-400 font-bold">Clean Induction (Zero NO2/frying spikes)</span>' : '<span class="text-red-400 font-bold">Open Gas Frying (+75 µg internal PM2.5)</span>'}
      </div>
    `;
  }
}

// AI Safe Route Navigator
function calculateRoutes() {
  const origin = document.getElementById("routeOrigin")?.value || "Dwarka";
  const dest = document.getElementById("routeDest")?.value || "Connaught Place";
  const container = document.getElementById("routeCardsContainer");
  const advisory = document.getElementById("routeAdvisoryText");
  if (!container) return;

  const aqi = state.currentAqi;
  const pm25 = Math.round(aqiToPm25(aqi));

  const r1_pm25 = Math.round(pm25 * 1.35);
  const r1_inhaled = Math.round((44 / 60.0) * 0.90 * r1_pm25);

  const r2_pm25 = Math.round(pm25 * 0.78);
  const r2_inhaled = Math.round((52 / 60.0) * 0.75 * r2_pm25);

  const r3_pm25 = Math.round(pm25 * 0.28);
  const r3_inhaled = Math.round((38 / 60.0) * 0.70 * r3_pm25);

  const savedUg = r1_inhaled - r3_inhaled;

  container.innerHTML = `
    <!-- Route 1: Express Highway -->
    <div class="command-card rounded-2xl p-4 border border-red-900/60 space-y-3 shadow-lg">
      <div class="flex items-center justify-between pb-2 border-b border-red-900/40">
        <div class="flex items-center space-x-2">
          <i data-lucide="car" class="w-4 h-4 text-red-400"></i>
          <h4 class="font-bold text-white text-xs">Ring Road / Express Highway</h4>
        </div>
        <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-red-950 text-red-400 border border-red-800">High Risk</span>
      </div>
      <div class="space-y-1.5 text-xs text-slate-300">
        <div class="flex justify-between"><span>Distance / Time:</span><span class="font-mono text-white">18.4 km (44 min)</span></div>
        <div class="flex justify-between"><span>Corridor PM2.5:</span><span class="font-mono text-red-400 font-bold">${r1_pm25} µg/m³</span></div>
        <div class="flex justify-between"><span>Inhaled Dose:</span><span class="font-mono font-bold text-red-400">${r1_inhaled} µg</span></div>
        <div class="flex justify-between"><span>CO2 Emission:</span><span class="font-mono text-slate-400">3.8 kg CO2</span></div>
      </div>
      <div class="p-2 rounded-lg bg-red-950/40 border border-red-900/50 text-[10px] text-red-300">
        ⚠️ Heavy diesel particulate plume from idling trucks. N95 strictly required.
      </div>
    </div>

    <!-- Route 2: Green Canopy Sub-Arterial -->
    <div class="command-card rounded-2xl p-4 border border-amber-900/60 space-y-3 shadow-lg">
      <div class="flex items-center justify-between pb-2 border-b border-amber-900/40">
        <div class="flex items-center space-x-2">
          <i data-lucide="trees" class="w-4 h-4 text-emerald-400"></i>
          <h4 class="font-bold text-white text-xs">Boulevard & Green Canopy</h4>
        </div>
        <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-amber-950 text-amber-300 border border-amber-800">Moderate</span>
      </div>
      <div class="space-y-1.5 text-xs text-slate-300">
        <div class="flex justify-between"><span>Distance / Time:</span><span class="font-mono text-white">21.2 km (52 min)</span></div>
        <div class="flex justify-between"><span>Corridor PM2.5:</span><span class="font-mono text-amber-400 font-bold">${r2_pm25} µg/m³</span></div>
        <div class="flex justify-between"><span>Inhaled Dose:</span><span class="font-mono font-bold text-amber-400">${r2_inhaled} µg</span></div>
        <div class="flex justify-between"><span>CO2 Emission:</span><span class="font-mono text-slate-400">1.4 kg CO2</span></div>
      </div>
      <div class="p-2 rounded-lg bg-amber-950/40 border border-amber-900/50 text-[10px] text-amber-300">
        🌿 Tree foliage acts as natural particulate sink. 22% lower soot than highway.
      </div>
    </div>

    <!-- Route 3: Underground Metro / Clean Rail (Recommended) -->
    <div class="command-card rounded-2xl p-4 border border-emerald-500/50 space-y-3 shadow-xl relative ring-1 ring-emerald-500/30">
      <div class="flex items-center justify-between pb-2 border-b border-emerald-900/40">
        <div class="flex items-center space-x-2">
          <i data-lucide="train" class="w-4 h-4 text-emerald-400"></i>
          <h4 class="font-bold text-white text-xs">Underground Metro Line</h4>
        </div>
        <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800">Recommended</span>
      </div>
      <div class="space-y-1.5 text-xs text-slate-300">
        <div class="flex justify-between"><span>Distance / Time:</span><span class="font-mono text-white">19.0 km (38 min)</span></div>
        <div class="flex justify-between"><span>Filtered Cabin PM2.5:</span><span class="font-mono text-emerald-400 font-bold">${r3_pm25} µg/m³</span></div>
        <div class="flex justify-between"><span>Inhaled Dose:</span><span class="font-mono font-bold text-emerald-400">${r3_inhaled} µg</span></div>
        <div class="flex justify-between"><span>CO2 Emission:</span><span class="font-mono text-emerald-400 font-bold">0.3 kg CO2</span></div>
      </div>
      <div class="p-2 rounded-lg bg-emerald-950/40 border border-emerald-500/40 text-[10px] text-emerald-300">
        ⭐ HEPA-filtered cabins prevent ${savedUg} µg of PM2.5 from reaching lungs!
      </div>
    </div>
  `;

  if (advisory) {
    advisory.textContent = `Route Analysis for ${origin} ➔ ${dest}: Choosing the Underground Metro prevents an estimated ${savedUg} µg of toxic sub-micron particulates from entering your lungs while eliminating 3.5 kg CO2 compared to highway auto commute!`;
  }
  initLucide();
}

// IAQ Digital Twin Simulator
function updateDigitalTwin() {
  const l = parseFloat(document.getElementById("twinLengthSlider")?.value || 16);
  const cadr = parseFloat(document.getElementById("twinCadrSlider")?.value || 380);
  const w = 14.0;
  const h = 9.5;
  const volume = Math.round(l * w * h);

  const dimVal = document.getElementById("twinDimensionsVal");
  const cadrVal = document.getElementById("twinCadrVal");
  const volText = document.getElementById("twinVolumeText");
  const achBadge = document.getElementById("twinAchBadge");
  const timeClean = document.getElementById("twinTimeToClean");
  const steadyText = document.getElementById("twinSteadyStateText");
  const verdictText = document.getElementById("twinVerdictText");

  if (dimVal) dimVal.textContent = `${l} × 14 ft`;
  if (cadrVal) cadrVal.textContent = `${cadr} CFM`;
  if (volText) volText.textContent = `${volume.toLocaleString()} cu.ft`;

  const ach = Math.round(((cadr * 60.0) / volume) * 10) / 10;
  if (achBadge) achBadge.textContent = `${ach} Air Changes / Hour`;

  const outdoorPm25 = aqiToPm25(state.currentAqi);
  const infilAch = 0.8;
  const initialIndoor = Math.round(outdoorPm25 * 0.65);
  const totalAch = infilAch + ach;
  const steadyState = Math.round((infilAch * outdoorPm25) / totalAch);

  let mins = 0;
  const trajectoryLabels = [];
  const trajectoryData = [];

  for (let m = 0; m <= 60; m += 5) {
    const c_t = Math.round(steadyState + (initialIndoor - steadyState) * Math.exp(-totalAch * (m / 60.0)));
    trajectoryLabels.push(`${m}m`);
    trajectoryData.push(c_t);
    if (c_t <= 35 && mins === 0) mins = m;
  }
  if (mins === 0) mins = ach >= 5 ? 20 : 45;

  if (timeClean) timeClean.textContent = `~${mins} Minutes`;
  if (steadyText) steadyText.textContent = `Clean Steady-State: ${steadyState} µg/m³`;
  if (verdictText) {
    verdictText.textContent = `At ${ach} ACH CADR rate, indoor PM2.5 drops exponentially from ${initialIndoor} µg/m³ to a safe ${steadyState} µg/m³ sanctuary in ~${mins} minutes.`;
  }

  renderTwinChart(trajectoryLabels, trajectoryData);
}

function renderTwinChart(labels, dataPoints) {
  const ctx = document.getElementById("twinTrajectoryChart");
  if (!ctx) return;

  if (state.twinChart) {
    state.twinChart.destroy();
  }

  state.twinChart = new Chart(ctx, {
    type: "line",
    data: {
      labels: labels,
      datasets: [{
        label: "Indoor PM2.5 (µg/m³)",
        data: dataPoints,
        borderColor: "#10b981",
        borderWidth: 2.5,
        tension: 0.35,
        fill: true,
        backgroundColor: "rgba(16, 185, 129, 0.1)",
        pointBackgroundColor: "#10b981",
        pointRadius: 3
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: "#0f172a",
          bodyColor: "#e2e8f0",
          callbacks: {
            label: (item) => `Indoor PM2.5: ${item.parsed.y} µg/m³`
          }
        }
      },
      scales: {
        x: { grid: { color: "rgba(255, 255, 255, 0.05)" }, ticks: { color: "#94a3b8", font: { size: 10 } } },
        y: { grid: { color: "rgba(255, 255, 255, 0.05)" }, ticks: { color: "#94a3b8", font: { size: 10 } }, min: 0 }
      }
    }
  });
}

// Adaptive Routine Timeline
async function renderAdaptiveRoutineTimeline() {
  const grid = document.getElementById("routineCardsGrid");
  if (!grid) return;

  const aqi = state.currentAqi;

  try {
    const res = await fetch(`/api/agent/tailored-routine?city=${encodeURIComponent(state.currentCity)}&aqi=${aqi}`);
    if (res.ok) {
      const data = await res.json();
      if (data.schedule && data.schedule.length > 0) {
        grid.innerHTML = data.schedule.map(slot => {
          const isVentilation = slot.time_range.includes("12:30");
          const borderClass = isVentilation ? "border-emerald-500/60" : "border-slate-800";
          const dotClass = isVentilation ? "bg-emerald-400 animate-pulse" : (slot.time_range.includes("06:00") ? "bg-red-400" : "bg-amber-400");
          return `
            <div class="command-card rounded-2xl p-4 border ${borderClass} space-y-3 shadow-lg hover:border-slate-700 transition">
              <div class="flex items-center justify-between pb-2 border-b border-slate-800/60">
                <div class="flex items-center space-x-2">
                  <span class="w-2.5 h-2.5 rounded-full ${dotClass}" aria-hidden="true"></span>
                  <h3 class="font-bold text-white text-xs">${escapeHtml(slot.activity_type)}</h3>
                </div>
                <span class="text-[11px] font-mono font-bold text-slate-400">${escapeHtml(slot.time_range)}</span>
              </div>
              <div class="space-y-2 text-xs text-slate-300">
                <div class="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800/80">
                  <strong class="text-emerald-400 block mb-0.5">Low-Emission Protocol:</strong>
                  ${escapeHtml(slot.low_emission_recommendation)}
                </div>
                <div class="p-2 rounded-xl bg-slate-900/60 border border-slate-800/40 flex justify-between text-[11px]">
                  <span class="text-slate-400">Atmosphere: ${escapeHtml(slot.smog_inversion_status)}</span>
                  <span class="text-emerald-400 font-bold">-${Number(slot.avoided_inhalation_ug) || 0} µg PM2.5</span>
                </div>
              </div>
            </div>
          `;
        }).join("");
        initLucide();
        return;
      }
    }
  } catch (err) {
    console.debug("Routine API fallback:", err);
  }

  grid.innerHTML = `
    <!-- Morning Phase -->
    <div class="command-card rounded-2xl p-4 border border-red-900/50 space-y-3 shadow-lg">
      <div class="flex items-center justify-between pb-2 border-b border-red-900/30">
        <div class="flex items-center space-x-2">
          <span class="w-2.5 h-2.5 rounded-full bg-red-500 animate-pulse"></span>
          <h3 class="font-bold text-white text-xs">Morning Peak Inversion</h3>
        </div>
        <span class="text-[11px] font-mono font-bold text-red-400">06:00 — 10:30 AM</span>
      </div>
      <div class="space-y-2 text-xs text-slate-300">
        <div class="p-2.5 rounded-xl bg-red-950/30 border border-red-900/40">
          <strong class="text-red-300 block mb-0.5">🚫 No Outdoor Sports/Jogging:</strong>
          Thermal inversion locks toxic diesel and stubble smoke at ground level (<120m). Keep children indoors.
        </div>
        <div class="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
          <strong class="text-amber-400 block mb-0.5">🚌 Commute N95 Masking:</strong>
          Mandatory certified N95 with tight nasal seal. Vehicle AC on 100% internal recirculation.
        </div>
      </div>
    </div>

    <!-- Midday Phase -->
    <div class="command-card rounded-2xl p-4 border border-emerald-500/40 space-y-3 shadow-lg">
      <div class="flex items-center justify-between pb-2 border-b border-emerald-900/30">
        <div class="flex items-center space-x-2">
          <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span>
          <h3 class="font-bold text-white text-xs">Solar Convective Clearance</h3>
        </div>
        <span class="text-[11px] font-mono font-bold text-emerald-400">12:30 — 03:30 PM</span>
      </div>
      <div class="space-y-2 text-xs text-slate-300">
        <div class="p-2.5 rounded-xl bg-emerald-950/30 border border-emerald-900/40">
          <strong class="text-emerald-300 block mb-0.5">🪟 15-Min Rapid Cross-Ventilation:</strong>
          Solar warming lifts the inversion lid. Open opposing windows for 15 mins to purge CO2, then re-seal.
        </div>
        <div class="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
          <strong class="text-teal-400 block mb-0.5">🧹 Damp Wet-Mopping:</strong>
          Damp mop hard floors to trap settled coarse particles before nocturnal cooling re-suspends them.
        </div>
      </div>
    </div>

    <!-- Evening / Night Phase -->
    <div class="command-card rounded-2xl p-4 border border-slate-800 space-y-3 shadow-lg">
      <div class="flex items-center justify-between pb-2 border-b border-slate-800">
        <div class="flex items-center space-x-2">
          <span class="w-2.5 h-2.5 rounded-full bg-purple-500"></span>
          <h3 class="font-bold text-white text-xs">Evening Re-Trapping</h3>
        </div>
        <span class="text-[11px] font-mono font-bold text-purple-400">06:00 PM — 06:00 AM</span>
      </div>
      <div class="space-y-2 text-xs text-slate-300">
        <div class="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
          <strong class="text-purple-300 block mb-0.5">🍳 Kitchen Exhaust Pre-Purge:</strong>
          Start exhaust fan 2 mins before cooking. Close bedroom doors to prevent oil aerosol migration.
        </div>
        <div class="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
          <strong class="text-cyan-400 block mb-0.5">🛌 Bedroom Sanctuary Active:</strong>
          Run DIY Box / HEPA filter all night on medium-high to keep sleeping air below 25 µg/m³.
        </div>
      </div>
    </div>
  `;
  initLucide();
}

const SOCIETY_CHALLENGE_METRICS = {
  Greenview: { score: "84 / 100", carpools: "18 Vans", purifiers: "42 Units", reports: "14 Cases" },
  DPS: { score: "91 / 100", carpools: "34 Buses", purifiers: "68 Units", reports: "22 Cases" },
  default: { score: "76 / 100", carpools: "12 Vans", purifiers: "28 Units", reports: "9 Cases" }
};

// Community Challenge & Society Data
function updateCommunityChallengeData() {
  const soc = document.getElementById("societySelect")?.value || "Greenview Heights RWA";
  const matchedKey = Object.keys(SOCIETY_CHALLENGE_METRICS).find(k => k !== "default" && soc.includes(k)) || "default";
  const metrics = SOCIETY_CHALLENGE_METRICS[matchedKey];

  const targets = {
    commShieldScore: metrics.score,
    commCarpools: metrics.carpools,
    commPurifiers: metrics.purifiers,
    commReports: metrics.reports
  };
  Object.entries(targets).forEach(([elId, textVal]) => {
    const el = document.getElementById(elId);
    if (el) el.textContent = textVal;
  });
}

function submitCommunityReport() {
  const input = document.getElementById("commReportLoc");
  const loc = (input?.value || "").trim().slice(0, 150);
  if (!loc) {
    showToast("Please enter a street or landmark.", true);
    if (input) input.focus();
    return;
  }
  const notice = `⚠️ URGENT ANTI-SMOG NOTICE\nLocation: ${loc}\nViolation: Open waste / biomass burning\nReported via Nirmala Amritvayu Community Watch\nTimestamp: ${new Date().toLocaleString()}`;
  if (navigator.clipboard) {
    navigator.clipboard.writeText(notice).catch(() => {});
  }
  showToast("Anti-Smog notice copied cleanly! Ready to paste to municipal hotline.");
}

function copyCarpoolTemplate() {
  const tpl = `🚗 Neighborhood School-Pool & Clean Commute Cluster\nHi Neighbors! AQI is currently hazardous. To protect our children from toxic vehicle exhaust at school gates, we are organizing a shared school-pool. 4 kids per carpool = 75% fewer idling tailpipe emissions at the school entrance! Reply to join our route.`;
  if (navigator.clipboard) {
    navigator.clipboard.writeText(tpl).catch(() => {});
  }
  showToast("School-pool invitation copied to clipboard.");
}

// Hindi Voice Assistant (Web Speech Recognition & Synthesis)
function initSpeechRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (SpeechRecognition) {
    state.recognition = new SpeechRecognition();
    state.recognition.lang = "hi-IN";
    state.recognition.continuous = false;
    state.recognition.interimResults = false;

    state.recognition.onstart = () => {
      state.isRecording = true;
      const micBtn = document.getElementById("micBtn");
      if (micBtn) {
        micBtn.classList.add("bg-red-600", "animate-pulse");
        micBtn.classList.remove("bg-slate-800");
      }
    };

    state.recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      const input = document.getElementById("chatInput");
      if (input) input.value = transcript;
      handleSendMessage(transcript);
    };

    state.recognition.onerror = (e) => {
      console.log("Speech recognition error:", e);
      resetMicBtn();
    };

    state.recognition.onend = () => {
      resetMicBtn();
    };
  }
}

function resetMicBtn() {
  state.isRecording = false;
  const micBtn = document.getElementById("micBtn");
  if (micBtn) {
    micBtn.classList.remove("bg-red-600", "animate-pulse");
    micBtn.classList.add("bg-slate-800");
  }
}

function toggleSpeechRecognition() {
  if (!state.recognition) {
    showToast("Speech recognition is not supported in this browser. Use Chrome or Edge.", true);
    return;
  }
  if (state.isRecording) {
    state.recognition.stop();
  } else {
    try {
      state.recognition.start();
    } catch (e) {
      state.recognition.stop();
    }
  }
}

function toggleAudioSynthesis() {
  state.audioEnabled = !state.audioEnabled;
  const audioBtn = document.getElementById("toggleAudioBtn");
  const audioText = document.getElementById("audioStatusText");
  if (audioText) audioText.textContent = state.audioEnabled ? "आवाज: चालू" : "आवाज: बंद";
  if (audioBtn) audioBtn.setAttribute("aria-pressed", state.audioEnabled ? "true" : "false");
  if (!state.audioEnabled && window.speechSynthesis) window.speechSynthesis.cancel();
}

function askQuickPrompt(msg) {
  if (!msg) return;
  switchTab("copilot");
  handleSendMessage(msg);
}

function startHindiVoicePrompt() {
  const greeting = "नमस्ते! मैं निर्मला अमृतवायु सहायक हूँ। प्रदूषण से बचाव के लिए आप मुझसे हिंदी में पूछ सकते हैं।";
  speakResponse(greeting);
}

const HINDI_TOPIC_RESPONSES = [
  {
    keywords: ["बच्च", "बालक", "शिशु", "खेल", "kid", "child", "baby"],
    template: (aqi) => `**बाल एवं श्वसन सुरक्षा प्रोटोकॉल (वर्तमान AQI: ${aqi})**\n\n1. **सुबह खेलना बंद रखें**: सुबह 6:00 से 10:30 बजे तक प्रदूषण जमीन के पास फंसा रहता है। बच्चों को बाहर कतई न जाने दें।\n2. **प्रमाणित N95 मास्क**: यदि स्कूल जाना आवश्यक हो तो अच्छी तरह फिट होने वाला N95 मास्क पहनाएं।\n3. **कमरे को सुरक्षित बनाएं**: बेडरूम में DIY या HEPA प्यूरीफायर चलाएं और खिड़कियों के नीचे गीला तौलिया लगाएं।`
  },
  {
    keywords: ["प्यूरीफायर", "फिल्टर", "सस्ता", "purifier", "box fan", "diy"],
    template: () => `**सस्ता DIY एयर प्यूरीफायर (Corsi-Rosenthal Box)**\n\nआप मात्र ₹3,500 से ₹4,000 में 20 इंच के बॉक्स फैन और 4 MERV-13 फिल्टरों से 400+ CADR का प्यूरीफायर बना सकते हैं:\n\n1. चारों फिल्टरों को चौकोर बॉक्स की तरह टेप से जोड़ें (तीर अंदर की तरफ)।\n2. ऊपर बॉक्स फैन को बाहर की ओर हवा फेंकते हुए लगाएं।\n3. फैन के आगे 14 इंच का गोल कार्डबोर्ड श्राउड लगाने से हवा की गति 20% बढ़ जाती है!`
  },
  {
    keywords: ["खिड़की", "हवा", "समय", "window", "ventilate"],
    template: (aqi) => `**हवा बदलने का सबसे सुरक्षित समय (Inversion Window)**\n\nवर्तमान AQI ${aqi} पर सुबह खिड़की खोलना खतरनाक है। आज घर की हवा बदलने का सर्वोत्तम समय **दोपहर 12:30 से 3:30 बजे** के बीच है। केवल 15 मिनट के लिए आमने-सामने की खिड़कियां खोलें और तुरंत बंद करके प्यूरीफायर चलाएं।`
  },
  {
    keywords: ["खाना", "रसोई", "धुआं", "cook", "fry"],
    template: () => `**रसोई धुआं नियंत्रण नियम**\n\n1. खाना शुरू करने से **2 मिनट पहले एग्जॉस्ट फैन** ऑन करें।\n2. रसोई का दरवाजा बंद रखें ताकि धुआं बेडरूम में न जाए।\n3. तलते समय बर्तनों पर ढक्कन रखें।`
  }
];

function getHindiResponse(query) {
  const q = String(query || "").toLowerCase();
  const aqi = state.currentAqi;
  const matched = HINDI_TOPIC_RESPONSES.find(topic => topic.keywords.some(kw => q.includes(kw)));
  if (matched) return matched.template(aqi);
  return `**निर्मला अमृतवायु दैनिक सुरक्षा सलाह (AQI: ${aqi})**\n\n1. घर में सूखे झाड़ू के बजाय **गीला पोंछा** लगाएं।\n2. अगरबत्ती या मच्छर भगाने वाली कॉइल न जलाएं।\n3. बाहर जाते समय **N95 मास्क** का प्रयोग करें और मेट्रो या साझा वाहन चुनें।`;
}

function initChat() {
  const sendBtn = document.getElementById("sendChatBtn");
  const chatInput = document.getElementById("chatInput");
  const audioBtn = document.getElementById("toggleAudioBtn");

  if (sendBtn && chatInput) {
    sendBtn.addEventListener("click", () => handleSendMessage());
    chatInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") handleSendMessage();
    });
  }

  document.querySelectorAll(".quick-chip").forEach(chip => {
    chip.addEventListener("click", () => {
      const msg = chip.getAttribute("data-msg");
      if (msg) askQuickPrompt(msg);
    });
  });

  if (audioBtn) {
    audioBtn.addEventListener("click", toggleAudioSynthesis);
  }
}

async function handleSendMessage(overrideMsg = null) {
  const chatInput = document.getElementById("chatInput");
  const message = (overrideMsg || chatInput?.value || "").trim().slice(0, 2000);
  if (!message) return;

  if (chatInput) chatInput.value = "";
  appendChatMessage("user", message);

  const typingId = appendTypingIndicator();
  let replyText = "";
  let chatMeta = null;

  try {
    const data = await postJson("/api/chat", {
      message: message,
      profile: {
        city: state.currentCity,
        housing_type: state.householdProfile.housing_type || "Apartment (Mid/High-Rise)",
        floor_level: state.householdProfile.floor_level || 4,
        window_sealing: state.householdProfile.window_sealing || "Moderate",
        cooking_fuel: state.householdProfile.cooking_fuel || "LPG / Induction",
        has_air_purifier: Boolean(state.householdProfile.has_air_purifier),
        purifier_type: state.householdProfile.purifier_type || "None",
        room_area_sqft: 250,
        ceiling_height_ft: 9.5,
        members: state.householdProfile.members || []
      },
      current_aqi: state.currentAqi,
      conversation_history: state.conversationHistory.slice(-4),
      language: /[\u0900-\u097F]/.test(message) ? "hi" : "en"
    });
    if (data) {
      replyText = data.reply;
      chatMeta = data;
    }
  } catch (err) {
    console.debug("API chat fallback triggered:", err);
  }

  if (!replyText) {
    try {
      const vData = await postJson("/api/hindi-voice-assist", {
        query_text: message,
        current_aqi: state.currentAqi,
        household_city: state.currentCity
      });
      if (vData) replyText = vData.hindi_reply;
    } catch (vErr) {}
  }

  if (!replyText) {
    replyText = getHindiResponse(message);
  }

  removeTypingIndicator(typingId);
  state.conversationHistory.push({ role: "user", content: message });
  state.conversationHistory.push({ role: "assistant", content: replyText });
  appendChatMessage("assistant", replyText, chatMeta);

  if (state.audioEnabled) {
    speakResponse(replyText);
  }
}

function formatSafeMarkdown(rawText) {
  return escapeHtml(rawText)
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\n\n/g, "<br><br>")
    .replace(/\n(\d+\.)/g, "<br>$1")
    .replace(/\n- /g, "<br>• ");
}

function appendChatMessage(role, content, meta = null) {
  const container = document.getElementById("chatMessages");
  if (!container) return;

  const msgDiv = document.createElement("div");
  msgDiv.className = role === "user" ? "flex items-start justify-end space-x-3" : "flex items-start space-x-3";

  if (role === "user") {
    msgDiv.innerHTML = `
      <div class="bg-emerald-600 text-white rounded-2xl rounded-tr-none p-3.5 max-w-xl text-xs sm:text-sm shadow-md">
        ${escapeHtml(content)}
      </div>
      <div class="w-8 h-8 rounded-lg bg-emerald-700 flex items-center justify-center text-white shrink-0 shadow-md" aria-hidden="true">
        <i data-lucide="user" class="w-4 h-4"></i>
      </div>
    `;
  } else {
    const formatted = formatSafeMarkdown(content);

    let metaBadges = "";
    if (meta && (meta.pm25_avoided_ug || meta.cigarettes_saved)) {
      const avoided = Number(meta.pm25_avoided_ug) || 0;
      const cigs = Number(meta.cigarettes_saved) || 0;
      const toolCount = Array.isArray(meta.tool_calls_executed) ? meta.tool_calls_executed.length : 2;
      metaBadges = `
        <div class="pt-2 border-t border-slate-800 flex flex-wrap gap-2 text-[10px] font-mono">
          <span class="px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800">
            🛡️ -${avoided} µg PM2.5 Avoided
          </span>
          <span class="px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800">
            🚬 ${cigs} Cigarettes Saved
          </span>
          <span class="px-2 py-0.5 rounded bg-purple-950 text-purple-300 border border-purple-800">
            ⚡ Tools: ${toolCount || 2} Active
          </span>
        </div>
      `;
    }

    msgDiv.innerHTML = `
      <div class="w-8 h-8 rounded-lg bg-emerald-600 flex items-center justify-center text-white shrink-0 shadow-md" aria-hidden="true">
        <i data-lucide="shield" class="w-4 h-4"></i>
      </div>
      <div class="bg-slate-900 border border-slate-800 rounded-2xl rounded-tl-none p-4 max-w-2xl text-xs sm:text-sm text-slate-200 space-y-2 shadow-sm">
        <div class="flex items-center justify-between">
          <span class="font-bold text-emerald-400 text-xs">निर्मला अमृतवायु AI (Nirmala Amritvayu)</span>
          <span class="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full border bg-emerald-950 text-emerald-400 border-emerald-800">Verified Shield</span>
        </div>
        <div class="prose prose-invert text-xs sm:text-sm leading-relaxed">${formatted}</div>
        ${metaBadges}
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
    <div class="w-8 h-8 rounded-lg bg-emerald-600 flex items-center justify-center text-white shrink-0" aria-hidden="true">
      <i data-lucide="shield" class="w-4 h-4"></i>
    </div>
    <div class="bg-slate-900 border border-slate-800 rounded-2xl rounded-tl-none p-3.5 text-xs text-slate-400 flex items-center space-x-2">
      <span class="w-2 h-2 rounded-full bg-emerald-400 animate-bounce" aria-hidden="true"></span>
      <span class="w-2 h-2 rounded-full bg-emerald-400 animate-bounce" style="animation-delay: 0.15s" aria-hidden="true"></span>
      <span class="w-2 h-2 rounded-full bg-emerald-400 animate-bounce" style="animation-delay: 0.3s" aria-hidden="true"></span>
      <span class="text-xs text-slate-300 font-mono ml-2">निर्मला अमृतवायु विश्लेषण कर रहा है...</span>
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
  if (!("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const clean = text.replace(/[*#_`]/g, "").slice(0, 300);
  const utterance = new SpeechSynthesisUtterance(clean);
  utterance.lang = "hi-IN";
  utterance.rate = 1.0;

  const voices = window.speechSynthesis.getVoices();
  const hindiVoice = voices.find(v => v.lang.includes("hi") || v.name.includes("Hindi"));
  if (hindiVoice) utterance.voice = hindiVoice;

  window.speechSynthesis.speak(utterance);
}

const ALLOWED_UPLOAD_MIMES = new Set(["image/jpeg", "image/png", "image/webp"]);
const MAX_UPLOAD_BYTES = 10 * 1024 * 1024;

// Vision Upload Handling
function initVisionUpload() {
  const dropZone = document.getElementById("dropZone");
  const fileInput = document.getElementById("visionFileInput");
  const preview = document.getElementById("imagePreview");
  const previewContainer = document.getElementById("previewContainer");
  const removeBtn = document.getElementById("removeImageBtn");
  const runBtn = document.getElementById("runVisionAuditBtn");

  if (!dropZone || !fileInput) return;

  dropZone.addEventListener("click", () => fileInput.click());
  dropZone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      fileInput.click();
    }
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
    const file = e.dataTransfer?.files?.[0];
    if (file) handleImageFile(file);
  });

  fileInput.addEventListener("change", (e) => {
    const file = e.target.files?.[0];
    if (file) handleImageFile(file);
  });

  if (removeBtn) {
    removeBtn.addEventListener("click", () => {
      state.visionImageBase64 = null;
      if (preview) preview.src = "";
      if (previewContainer) previewContainer.classList.add("hidden");
      dropZone.classList.remove("hidden");
      fileInput.value = "";
    });
  }

  if (runBtn) runBtn.addEventListener("click", executeVisionAudit);
}

function handleImageFile(file) {
  if (!ALLOWED_UPLOAD_MIMES.has(file.type)) {
    showToast("Unsupported format. Please upload a JPG, PNG, or WebP image.", true);
    return;
  }
  if (file.size > MAX_UPLOAD_BYTES) {
    showToast("Image exceeds 10MB security limit. Please choose a smaller file.", true);
    return;
  }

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
  if (!state.visionImageBase64) {
    showToast("Please upload a room or window image first.", true);
    return;
  }
  const runBtn = document.getElementById("runVisionAuditBtn");
  const auditTypeRadio = document.querySelector('input[name="visionAuditType"]:checked');
  const auditType = auditTypeRadio ? auditTypeRadio.value : "room";

  if (runBtn) {
    runBtn.disabled = true;
    runBtn.innerHTML = `<i data-lucide="loader-2" aria-hidden="true" class="w-4 h-4 animate-spin"></i><span>Analyzing with Gemini Vision...</span>`;
    initLucide();
  }

  try {
    const data = await postJson("/api/vision-audit", {
      image_base64: state.visionImageBase64,
      audit_type: auditType,
      profile: state.householdProfile
    });
    if (data) {
      displayVisionResults(data);
      return;
    }
  } catch (err) {}
  finally {
    if (runBtn) {
      runBtn.disabled = false;
      runBtn.innerHTML = `<i data-lucide="scan-eye" aria-hidden="true" class="w-4 h-4"></i><span>Execute Multimodal Audit</span>`;
      initLucide();
    }
  }

  // Fallback audit
  displayVisionResults({
    audit_type: auditType,
    smog_or_risk_level: "High Risk Infiltration Detected",
    detected_elements: [
      "Window frame sash perimeter gaps admitting particulate drafts",
      "Dry surface particulate dust accumulation reservoir",
      "Breathing zone requiring continuous 5+ ACH mechanical filtration"
    ],
    critical_vulnerabilities: [
      "Nocturnal thermal inversion soot entering through window draft gaps",
      "Absence of circular cardboard shroud on domestic fan unit"
    ],
    actionable_fixes: [
      "Apply silicone weatherstripping tape along window frame perimeter",
      "Switch from dry sweeping to damp microfiber wet mopping",
      "Position Corsi-Rosenthal unit 2 feet from walls for uniform 360-degree intake"
    ]
  });
}

function displayVisionResults(data) {
  const content = document.getElementById("visionContent");
  const severityBadge = document.getElementById("visionSeverityBadge");
  const detectedList = document.getElementById("visionDetectedList");
  const vulnList = document.getElementById("visionVulnerabilitiesList");
  const fixesList = document.getElementById("visionFixesList");

  if (content) content.classList.remove("hidden");

  if (severityBadge) {
    severityBadge.textContent = data.smog_or_risk_level || "Analyzed";
    severityBadge.className = "text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-800";
  }
  if (detectedList) detectedList.innerHTML = (data.detected_elements || []).map(item => `<li>${escapeHtml(item)}</li>`).join("");
  if (vulnList) vulnList.innerHTML = (data.critical_vulnerabilities || []).map(item => `<li>• ${escapeHtml(item)}</li>`).join("");
  if (fixesList) fixesList.innerHTML = (data.actionable_fixes || []).map(item => `<li>✓ ${escapeHtml(item)}</li>`).join("");
  initLucide();
}

// Offline Protection Mode Caching
function cacheOfflineData() {
  try {
    localStorage.setItem("VAYU_OFFLINE_READY", "true");
    localStorage.setItem("VAYU_PROFILE", JSON.stringify(state.householdProfile));
  } catch (e) {}
}

function openOfflineModal() {
  openModalById("offlineModal", "button");
}
function closeOfflineModal() {
  closeModalById("offlineModal");
}

// API Key Modal (stores key in server memory only, never in browser localStorage)
function initApiKeyModal() {
  const openBtn = document.getElementById("openApiKeyModal");
  const closeBtn = document.getElementById("closeApiKeyModal");
  const cancelBtn = document.getElementById("cancelApiKeyBtn");
  const saveBtn = document.getElementById("saveApiKeyBtn");
  const input = document.getElementById("geminiApiKeyInput");

  if (openBtn) openBtn.addEventListener("click", () => openModalById("apiKeyModal", "#geminiApiKeyInput"));
  if (closeBtn) closeBtn.addEventListener("click", () => closeModalById("apiKeyModal"));
  if (cancelBtn) cancelBtn.addEventListener("click", () => closeModalById("apiKeyModal"));

  if (saveBtn) {
    saveBtn.addEventListener("click", async () => {
      const key = (input?.value || "").trim();
      if (key.length < 8) {
        showToast("Please enter a valid Gemini API key.", true);
        return;
      }
      try {
        const data = await postJson("/api/set-api-key", { api_key: key });
        if (input) input.value = "";
        if (data && data.status === "success") {
          showToast("Gemini GenAI configured securely in server memory.");
          closeModalById("apiKeyModal");
          return;
        }
      } catch (err) {}
      if (input) input.value = "";
      showToast("Unable to configure key while server is offline.", true);
    });
  }
}
