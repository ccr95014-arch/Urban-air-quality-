/**
 * PranaRakshak / Vayu-Rakshak (प्राणरक्षक / वायु-रक्षक) Frontend Application Logic.
 * Dual-Mode: Seamlessly connects to FastAPI backend or operates 100% client-side on Vercel Edge!
 */

// Embedded Domain Defaults (ensures 100% instant load even before API responds)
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

// Global state
const state = {
  currentCity: "Delhi-NCR",
  presets: { ...DEFAULT_PRESETS },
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
document.addEventListener("DOMContentLoaded", () => {
  initLucide();
  initTabs();
  populateCitySelect();
  updateDashboardData(state.currentCity);
  initPresets(); // background sync with API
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
      const data = await res.json();
      state.presets = { ...DEFAULT_PRESETS, ...data };
      populateCitySelect();
      updateDashboardData(state.currentCity);
    }
  } catch (err) {
    console.log("Using embedded city presets (offline/edge mode).");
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
  const data = state.presets[cityName] || DEFAULT_PRESETS["Delhi-NCR"];
  state.currentAqi = data.current_aqi;

  const topVal = document.getElementById("topAqiVal");
  const topBadge = document.getElementById("topAqiBadge");
  if (topVal) topVal.textContent = data.current_aqi;
  if (topBadge) {
    topBadge.className = "flex items-center px-3.5 py-1.5 rounded-xl text-white font-bold text-sm shadow-md transition-all " +
      (data.current_aqi > 400 ? "badge-severe air-pulse-severe" : (data.current_aqi > 250 ? "bg-red-600" : (data.current_aqi > 150 ? "bg-orange-600" : "bg-emerald-600")));
  }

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
  
  const cigs = (data.pm25 / 22.0).toFixed(1);
  if (dashCigEquiv) dashCigEquiv.textContent = cigs;

  if (dashInversionStatus) {
    dashInversionStatus.textContent = data.current_aqi > 350 ? "Severe Morning Cap" : "Moderate Boundary Layer";
  }
  if (dashTemp) dashTemp.textContent = `${data.temp_c}°C`;
  if (dashWindSpeed) dashWindSpeed.textContent = `${data.wind_speed_kmh} km/h`;

  loadDiurnalForecast(data.current_aqi);
  calculateHealthImpact();
}

// Diurnal Forecast Chart with Client-Side Math Fallback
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

async function loadDiurnalForecast(aqi) {
  try {
    const res = await fetch(`/api/inversion-forecast?aqi=${aqi}`);
    if (res.ok) {
      const json = await res.json();
      renderDiurnalChart(json.hourly_curve);
      return;
    }
  } catch (err) {
    // Graceful fallback to client-side math
  }
  const localCurve = calculateLocalDiurnalCurve(aqi);
  renderDiurnalChart(localCurve);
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

// CADR Sizer with Client-Side Math Fallback
function calculateLocalCADR(l, w, h, cfm, filterType, numFilters) {
  const volume = l * w * h;
  const filterEff = filterType === "HEPA-H13" ? 0.9997 : (filterType === "MERV-11" ? 0.65 : 0.85);
  const pressureFactors = { 1: 0.45, 2: 0.65, 4: 0.80, 5: 0.85 };
  const pressureFactor = pressureFactors[numFilters] || 0.75;
  const effectiveCfm = cfm * pressureFactor * 1.15;
  const cadr = Math.round(effectiveCfm * filterEff * 10) / 10;
  const ach = Math.round((cadr * 60 / volume) * 100) / 100;
  const diyCost = 1800 + (numFilters * 650);
  const commercialCost = Math.max(14000, cadr * 60);

  let rating = "Good (Optimal Severe Smog Protection)";
  if (ach >= 6) rating = "Excellent (Hospital/Cleanroom Grade)";
  else if (ach < 3) rating = "Insufficient (High Risk for Vulnerable Inhabitants)";
  else if (ach < 4.5) rating = "Moderate (Acceptable for Mild Pollution)";

  return {
    room_volume_cuft: volume,
    estimated_cadr: cadr,
    ach_achieved: ach,
    is_sufficient: ach >= 5.0,
    rating: rating,
    estimated_cost_inr: diyCost,
    commercial_purifier_equiv_cost_inr: commercialCost
  };
}

function initCADRSliders() {
  const inputs = [
    document.getElementById("roomLengthInput"),
    document.getElementById("roomWidthInput"),
    document.getElementById("roomHeightInput"),
    document.getElementById("fanCfmInput"),
    document.getElementById("filterTypeSelect"),
    document.getElementById("numFiltersSelect")
  ];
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

  const lVal = document.getElementById("roomLengthVal");
  const wVal = document.getElementById("roomWidthVal");
  const hVal = document.getElementById("roomHeightVal");
  const cfmVal = document.getElementById("fanCfmVal");

  if (lVal) lVal.textContent = `${l} ft`;
  if (wVal) wVal.textContent = `${w} ft`;
  if (hVal) hVal.textContent = `${h} ft`;
  if (cfmVal) cfmVal.textContent = `${cfm} CFM`;

  let calc = calculateLocalCADR(l, w, h, cfm, filterType, numFilters);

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
      calc = await res.json();
    }
  } catch (err) {
    // Local calculation already computed
  }

  const resAch = document.getElementById("resAch");
  const resCadr = document.getElementById("resCadr");
  const resVolume = document.getElementById("resVolume");
  const resCommercialCost = document.getElementById("resCommercialCost");
  const diyCostEst = document.getElementById("diyCostEst");
  const resRatingBadge = document.getElementById("resRatingBadge");

  if (resAch) resAch.textContent = `${calc.ach_achieved} ACH`;
  if (resCadr) resCadr.textContent = `${calc.estimated_cadr} CFM`;
  if (resVolume) resVolume.textContent = `${calc.room_volume_cuft.toLocaleString()} cu.ft`;
  if (resCommercialCost) resCommercialCost.textContent = `₹${Math.round(calc.commercial_purifier_equiv_cost_inr).toLocaleString()}`;
  if (diyCostEst) diyCostEst.textContent = `₹${calc.estimated_cost_inr.toLocaleString()} (~$${Math.round(calc.estimated_cost_inr/83)})`;
  if (resRatingBadge) {
    resRatingBadge.textContent = calc.rating;
    resRatingBadge.className = calc.is_sufficient
      ? "p-2.5 rounded-lg bg-emerald-950/60 border border-emerald-500/30 text-xs text-center font-bold text-emerald-300"
      : "p-2.5 rounded-lg bg-amber-950/60 border border-amber-500/30 text-xs text-center font-bold text-amber-300";
  }
}

// Health Impact Dosimetry Calculation
function calculateLocalHealthImpact(profile, aqi, actions) {
  let pm25Conc = aqi * 0.9;
  if (aqi <= 100) pm25Conc = aqi * 0.35;
  else if (aqi <= 200) pm25Conc = 35.5 + (aqi - 100) * 1.15;
  else if (aqi <= 300) pm25Conc = 150.5 + (aqi - 200) * 1.0;
  else pm25Conc = 250.5 + (aqi - 300) * 1.0;

  const actionWeights = {
    diy_purifier: 0.55,
    commercial_purifier: 0.65,
    inversion_timed_vent: 0.15,
    window_seal_hacks: 0.18,
    damp_mopping: 0.10,
    n95_commute: 0.70,
    carpool_transit: 0.20,
    zero_burn_heating: 0.25
  };

  let combinedMitigation = 0.0;
  actions.forEach(a => {
    const w = actionWeights[a] || 0.08;
    combinedMitigation = combinedMitigation + w * (1.0 - combinedMitigation);
  });

  const baselineIndoor = profile.window_sealing === "Poor (Visible Gaps)" ? 0.75 : 0.60;
  const mitigatedIndoor = baselineIndoor * (1.0 - combinedMitigation);

  let totalAvoidedUg = 0.0;
  const membersBreakdown = profile.members.map(m => {
    const respRate = m.age <= 2 ? 0.35 : (m.age <= 6 ? 0.45 : (m.age <= 12 ? 0.60 : (m.age >= 68 ? 0.65 : 0.75)));
    const outdoorHrs = m.daily_outdoor_hours || 2.0;
    const indoorHrs = Math.max(0, 24 - outdoorHrs);

    const baseDose = (outdoorHrs * respRate * pm25Conc) + (indoorHrs * respRate * pm25Conc * baselineIndoor);
    const maskFactor = actions.includes("n95_commute") ? 0.30 : 1.0;
    const mitDose = (outdoorHrs * respRate * pm25Conc * maskFactor) + (indoorHrs * respRate * pm25Conc * mitigatedIndoor);

    const avoided = Math.max(0, baseDose - mitDose);
    totalAvoidedUg += avoided;
    const cigsSaved = Math.round((avoided / 396.0) * 10) / 10;

    let tier = "Standard";
    if (m.is_asthmatic || m.is_pregnant) tier = "High Vulnerability";
    else if (m.age <= 5 || m.age >= 68) tier = "Severe Pediatric/Geriatric";

    return {
      member_name: m.name,
      age: m.age,
      vulnerability_tier: tier,
      baseline_inhaled_ug: baseDose,
      mitigated_inhaled_ug: mitDose,
      avoided_inhaled_ug: avoided,
      cigarettes_equivalent_avoided: cigsSaved
    };
  });

  let co2 = 0.0;
  if (actions.includes("carpool_transit")) co2 += 3.2;
  if (actions.includes("zero_burn_heating")) co2 += 2.8;
  if (actions.includes("inversion_timed_vent")) co2 += 0.4;

  const totalCigs = Math.round(membersBreakdown.reduce((sum, m) => sum + m.cigarettes_equivalent_avoided, 0) * 10) / 10;
  const expCut = Math.round(Math.min(88, combinedMitigation * 100) * 10) / 10;

  return {
    household_avoided_pm25_ug: totalAvoidedUg,
    cigarettes_equivalent_saved_total: totalCigs,
    co2_kg_avoided_daily: co2,
    exposure_reduction_pct: expCut,
    members_breakdown: membersBreakdown
  };
}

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
  let data = calculateLocalHealthImpact(state.householdProfile, state.currentAqi, actions);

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
      data = await res.json();
    }
  } catch (err) {
    // Local calculation used
  }
  updateImpactUI(data);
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

// Vision Upload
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
  dropZone.addEventListener("dragleave", () => dropZone.classList.remove("border-emerald-500"));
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

  if (runBtn) runBtn.addEventListener("click", executeVisionAudit);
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
        profile: state.householdProfile
      })
    });
    if (res.ok) {
      const data = await res.json();
      displayVisionResults(data);
      return;
    }
  } catch (err) {
    // Client-side fallback audit
  } finally {
    if (runBtn) {
      runBtn.disabled = false;
      runBtn.innerHTML = `<i data-lucide="sparkles" class="w-4 h-4"></i><span>Run Gemini Vision Inspection</span>`;
      initLucide();
    }
  }

  // Fallback audit results
  displayVisionResults({
    audit_type: auditType,
    smog_or_risk_level: "High Risk Infiltration Detected",
    detected_elements: [
      "Window sash perimeter with potential sub-micron particulate infiltration",
      "Floor and perimeter dust accumulation reservoir",
      "Breathing zone requiring continuous 5+ ACH clean air circulation"
    ],
    critical_vulnerabilities: [
      "Unsealed frame joints allow cold nocturnal smog to enter via building stack effect",
      "Lack of centralized mechanical HEPA filtration in sleeping quarters"
    ],
    actionable_fixes: [
      "Apply silicone weatherstripping foam tape along the perimeter of window sashes",
      "Switch immediately from dry broom sweeping to damp microfiber wet mopping",
      "Position air cleaner or DIY Corsi-Rosenthal unit 2-3 feet from walls with uninhibited 360-degree intake"
    ],
    estimated_indoor_aqi_impact: "Targeted sealing and filtration reduces indoor PM2.5 levels by 60% to 75% within 45 minutes."
  });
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

  if (detectedList) detectedList.innerHTML = data.detected_elements.map(item => `<li>${item}</li>`).join("");
  if (vulnList) vulnList.innerHTML = data.critical_vulnerabilities.map(item => `<li>• ${item}</li>`).join("");
  if (fixesList) fixesList.innerHTML = data.actionable_fixes.map(item => `<li>✓ ${item}</li>`).join("");
  if (impactText) impactText.textContent = data.estimated_indoor_aqi_impact;
  initLucide();
}

// Chat Copilot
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
      if (audioText) audioText.textContent = state.audioEnabled ? "Voice Readout: On" : "Voice Readout: Off";
      if (!state.audioEnabled && window.speechSynthesis) window.speechSynthesis.cancel();
    });
  }
}

function getLocalChatResponse(query) {
  const q = query.toLowerCase();
  const aqi = state.currentAqi;
  if (q.includes("baby") || q.includes("infant") || q.includes("child") || q.includes("kid")) {
    return `**Pediatric Airway Shield Protocol (Current AQI: ${aqi})**\n\nChildren inhale 2-3 times more air per kilogram of body weight than adults.\n\n1. **Zero Morning Outdoors**: Cancel outdoor play between 6:00 AM and 10:30 AM during peak thermal inversion.\n2. **Certified Pediatric N95**: Ensure a tight seal over the nasal bridge without chin gaps.\n3. **Sanctuary Bedroom**: Run a DIY Corsi-Rosenthal box or HEPA unit continuously to maintain < 25 µg/m³ PM2.5.\n4. **Warm Saline Mist**: Gently rinse nasal passages to clear mucosal particulate trapping.`;
  } else if (q.includes("diy") || q.includes("purifier") || q.includes("box fan") || q.includes("cadr")) {
    return `**DIY Air Purifier Engineering Guide (Corsi-Rosenthal Box)**\n\nBuild a 400+ CADR cleaner for ₹3,750 ($45):\n\n1. **Parts**: 1 20-inch Box Fan + 4 MERV-13 filters (20x20) + Duct Tape + Cardboard.\n2. **Airflow**: Tape the 4 filters into a cube with arrows pointing INWARD. Place fan on top blowing OUTWARD.\n3. **Cardboard Shroud**: Cut a 14-inch circular cardboard opening and tape it to the front face of the fan to eliminate blade vortex backflow (+20% CADR!).`;
  } else if (q.includes("cook") || q.includes("fry") || q.includes("kitchen") || q.includes("roti")) {
    return `**Clean Kitchen Smog Management Protocol**\n\n1. **Pre-Purge**: Turn exhaust fan on 2 minutes before lighting gas burners.\n2. **Isolate Living Areas**: Keep kitchen doors closed to prevent cooking aerosols from migrating to bedrooms.\n3. **Cover Frying Pans**: Traps aerosolized oils and fine combustion particulates.`;
  } else {
    return `**Thermal Inversion-Aware Daily Guidance (AQI: ${aqi})**\n\n1. **Morning Inversion (6:00 - 10:30 AM)**: Keep all windows firmly sealed with damp towel draft stoppers.\n2. **Golden Ventilation Window (1:00 - 3:30 PM)**: Safest 15-minute cross-ventilation period to purge indoor CO2 safely.\n3. **Evening Cooling (6:00 PM onwards)**: Shift to bedroom HEPA circulation and avoid high-traffic corridors.`;
  }
}

async function handleSendMessage(overrideMsg = null) {
  const chatInput = document.getElementById("chatInput");
  const message = (overrideMsg || chatInput?.value || "").trim();
  if (!message) return;

  if (chatInput) chatInput.value = "";
  appendChatMessage("user", message);

  const typingId = appendTypingIndicator();

  let replyText = "";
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
    if (res.ok) {
      const data = await res.json();
      replyText = data.reply;
    }
  } catch (err) {
    // API offline, use client domain fallback
  }

  if (!replyText) {
    replyText = getLocalChatResponse(message);
  }

  removeTypingIndicator(typingId);
  state.conversationHistory.push({ role: "user", content: message });
  state.conversationHistory.push({ role: "assistant", content: replyText });
  appendChatMessage("assistant", replyText);

  if (state.audioEnabled) {
    speakResponse(replyText);
  }
}

function appendChatMessage(role, content) {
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
    let formatted = content
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\n\n/g, '<br><br>')
      .replace(/\n1\./g, '<br>1.')
      .replace(/\n2\./g, '<br>2.')
      .replace(/\n3\./g, '<br>3.')
      .replace(/\n4\./g, '<br>4.')
      .replace(/\n- /g, '<br>• ');

    msgDiv.innerHTML = `
      <div class="w-8 h-8 rounded-lg bg-emerald-600 flex items-center justify-center text-white shrink-0 shadow-md">
        <i data-lucide="shield" class="w-4 h-4"></i>
      </div>
      <div class="bg-slate-900 border border-slate-800 rounded-2xl rounded-tl-none p-4 max-w-2xl text-xs sm:text-sm text-slate-200 space-y-2 shadow-sm">
        <div class="flex items-center justify-between">
          <span class="font-bold text-emerald-400 text-xs">PranaRakshak AI</span>
          <span class="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full border bg-emerald-950 text-emerald-400 border-emerald-800">Active Shield</span>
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
      <span class="text-xs text-slate-400 font-mono ml-2">Analyzing aerosol physics...</span>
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
  const clean = text.replace(/[*#_`]/g, '').slice(0, 300);
  const utterance = new SpeechSynthesisUtterance(clean);
  utterance.rate = 1.05;
  utterance.pitch = 1.0;
  window.speechSynthesis.speak(utterance);
}

// Community Micro-Actions
function submitCommunityReport() {
  const loc = document.getElementById("reportLocation")?.value || "";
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
        await fetch("/api/set-api-key", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ api_key: key })
        });
      } catch (err) {}
      localStorage.setItem("GEMINI_API_KEY", key);
      alert("Gemini GenAI configured successfully!");
      modal.classList.add("hidden");
    });
  }
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}
