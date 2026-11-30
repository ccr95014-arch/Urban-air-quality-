/**
 * Nirmala Amritvayu (निर्मला अमृतवायु) — Interactive Development Tracker Engine
 * SaaS-grade Project Management Dashboard for AI Clean Air Features
 * Supports LocalStorage persistence, subtask tracking, real-time filtering,
 * progress analytics, and direct jumping to live application modules.
 */

const TRACKER_STORAGE_KEY = "nirmala_amritvayu_dev_tracker_v1";

function safeEscape(value) {
  if (typeof escapeHtml === "function") return escapeHtml(value);
  return String(value == null ? "" : value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function formatTrackerTimestamp() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) + " IST";
}

function notifyTracker(message, isError = false) {
  if (typeof showToast === "function") {
    showToast(message, isError);
    return;
  }
  const announcer = document.getElementById("a11yLiveAnnouncer");
  if (announcer) announcer.textContent = message;
}

// Seamless migration from legacy storage key if present
try {
  if (typeof localStorage !== "undefined" && !localStorage.getItem(TRACKER_STORAGE_KEY)) {
    const legacyData = localStorage.getItem("vayu_rakshak_dev_tracker_v1");
    if (legacyData) {
      localStorage.setItem(TRACKER_STORAGE_KEY, legacyData);
    }
  }
} catch (e) {
  // Graceful fallback if localStorage is disabled
}

// 10 Core Development Tasks Specification
const DEFAULT_DEVELOPMENT_TASKS = [
  {
    id: 1,
    title: "Real-time AQI with Source and Timestamp",
    category: "Data Ingestion & Monitoring",
    priority: "High",
    status: "Completed",
    tabLink: "dashboard",
    description: "Replace static AQI values with dynamic real-time particulate metrics, display authoritative monitoring source, and provide real-time last-updated timestamps.",
    subtasks: [
      { text: "Dynamic particulate streaming (PM2.5, PM10, Temp, Humidity, Wind)", completed: true },
      { text: "Display data source (CPCB / Regional Monitoring Stations)", completed: true },
      { text: "Live updated timestamp counter in top navigation bar & dashboard", completed: true }
    ],
    lastUpdated: "2026-11-29 10:20 IST"
  },
  {
    id: 2,
    title: "Multi-Agent AI Command Centre",
    category: "Autonomous Multi-Agent Swarm",
    priority: "Critical",
    status: "Completed",
    tabLink: "multiagent",
    description: "Decentralized multi-agent intelligence consisting of a Central Orchestrator and 6 specialized subagents orchestrating clean air defense with real-time consensus.",
    subtasks: [
      { text: "Main AI Orchestrator (threat aggregation & agent consensus engine)", completed: true },
      { text: "AQI & Inversion Meteorology Agent (nocturnal cap compression)", completed: true },
      { text: "Prediction Agent (3-hour flash & 24-hour diurnal trajectory)", completed: true },
      { text: "Family Agent (vulnerability profiling & minute ventilation)", completed: true },
      { text: "Health Agent (respiratory dosimetry & cigarette equivalence)", completed: true },
      { text: "Vision Agent (multimodal room leak & HEPA filter audit)", completed: true },
      { text: "Action Agent (zero-cost routine nudges & CADR calculations)", completed: true }
    ],
    lastUpdated: "2026-11-29 10:21 IST"
  },
  {
    id: 3,
    title: "AI Family Air Guardian",
    category: "Health & Personalization",
    priority: "Critical",
    status: "Completed",
    tabLink: "family",
    description: "Family member profiles, individualized pollution protection, and personalized daily recommendations based on clinical vulnerabilities.",
    subtasks: [
      { text: "Dynamic family member profiles (Infants, Asthmatic Seniors, Commuters)", completed: true },
      { text: "Biometric minute ventilation (Ve) respiratory dosimetry calculations", completed: true },
      { text: "Individualized daily action plans & Berkeley Earth cigarette equivalence", completed: true }
    ],
    lastUpdated: "2026-11-29 10:21 IST"
  },
  {
    id: 4,
    title: "Predictive Smog Alerts",
    category: "Forecasting & Inversion Dynamics",
    priority: "High",
    status: "Completed",
    tabLink: "dashboard",
    description: "3-hour pollution flash forecast, 24-hour diurnal planetary boundary layer trajectory, and convective solar ventilation window detection.",
    subtasks: [
      { text: "3-hour emergency flash surge alerts with wind deceleration triggers", completed: true },
      { text: "24-hour diurnal thermal inversion curve with Chart.js visualization", completed: true },
      { text: "Solar convective ventilation window detection (12 PM – 3 PM)", completed: true }
    ],
    lastUpdated: "2026-11-29 10:21 IST"
  },
  {
    id: 5,
    title: "AI Safe Route Navigator",
    category: "Urban Navigation & Exposure Minimization",
    priority: "High",
    status: "Completed",
    tabLink: "routes",
    description: "Multi-route particulate exposure comparison between arterial highways, tree canopy corridors, and underground metro networks.",
    subtasks: [
      { text: "Compare multiple route topologies (Highway vs Canopy vs Metro)", completed: true },
      { text: "Real-time inhaled dosage estimation (micrograms PM2.5 absorbed)", completed: true },
      { text: "Automated lowest-exposure travel recommendation engine", completed: true }
    ],
    lastUpdated: "2026-11-29 10:21 IST"
  },
  {
    id: 6,
    title: "What-if Pollution Simulator",
    category: "Interactive Scenario Analytics",
    priority: "Medium",
    status: "Completed",
    tabLink: "whatif",
    description: "Interactive scenario sandbox to simulate outdoor smog spikes, DIY purifiers, N95 respirators, and window sealing with instant environmental impact metrics.",
    subtasks: [
      { text: "Interactive scenario variable controls (Outdoor AQI, Purifier, Sealing, Mask)", completed: true },
      { text: "Live comparative particulate charts & delta calculation", completed: true },
      { text: "Quantified particulate mass avoided (micrograms) & % exposure reduction", completed: true }
    ],
    lastUpdated: "2026-11-29 10:21 IST"
  },
  {
    id: 7,
    title: "Voice Assistant in Hindi",
    category: "Multimodal Voice & NLP",
    priority: "High",
    status: "Completed",
    tabLink: "copilot",
    description: "Hands-free voice assistant supporting Hindi, English, and Hinglish speech recognition (STT) and natural audio synthesis (TTS).",
    subtasks: [
      { text: "Web Speech Recognition for hands-free Hindi / Hinglish input", completed: true },
      { text: "SpeechSynthesis audio response engine in clear Hindi accent", completed: true },
      { text: "Devanagari clean-air semantic parser with scientific heuristic fallback", completed: true }
    ],
    lastUpdated: "2026-11-29 10:21 IST"
  },
  {
    id: 8,
    title: "Indoor Air Quality Digital Twin",
    category: "Physics & Spatial Simulation",
    priority: "High",
    status: "Completed",
    tabLink: "digitaltwin",
    description: "Room-level air quality simulation modeling 60-minute spatial clearance decay curves, air changes per hour (ACH), and purifier placement optimization.",
    subtasks: [
      { text: "Room dimensions, ceiling height, and CADR first-order decay equation", completed: true },
      { text: "Optimal air purifier placement & cross-ventilation flow suggestions", completed: true },
      { text: "Room-level air quality timeline visualization & time-to-safe metric", completed: true }
    ],
    lastUpdated: "2026-11-29 10:21 IST"
  },
  {
    id: 9,
    title: "Community Clean Air Challenge",
    category: "Civic Participation & Gamification",
    priority: "Medium",
    status: "Completed",
    tabLink: "community",
    description: "Housing society & school clean air challenges, collective emission reductions, real-time leaderboard, and gamified achievement badges.",
    subtasks: [
      { text: "Society & neighborhood clean air leaderboard with real-time scoring", completed: true },
      { text: "Weekly community challenges (e.g., Carpool, DG Set Moratorium)", completed: true },
      { text: "Achievement badges (Clean Air Champion, Inversion Warrior)", completed: true }
    ],
    lastUpdated: "2026-11-29 10:21 IST"
  },
  {
    id: 10,
    title: "Offline Emergency Protection Mode",
    category: "System Resilience & High Availability",
    priority: "Critical",
    status: "Completed",
    tabLink: "dashboard",
    description: "Zero-network offline protection mode with client-side physics engines, cached emergency checklists, and last-updated AQI memory.",
    subtasks: [
      { text: "Offline safety guidance & protocol caching in localStorage", completed: true },
      { text: "Emergency winter smog survival checklist with one-tap offline view", completed: true },
      { text: "Last known AQI information preservation & offline fallback status badge", completed: true }
    ],
    lastUpdated: "2026-11-29 10:21 IST"
  }
];

// Tracker Application State
let trackerState = {
  tasks: [],
  activeFilter: "all",
  searchQuery: "",
  lastSynced: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
};

/**
 * Initialize Tracker from LocalStorage or Defaults
 */
function initDevelopmentTracker() {
  try {
    const saved = localStorage.getItem(TRACKER_STORAGE_KEY);
    if (saved) {
      const parsed = JSON.parse(saved);
      if (Array.isArray(parsed) && parsed.length > 0) {
        // Merge with defaults to ensure all required fields exist
        trackerState.tasks = DEFAULT_DEVELOPMENT_TASKS.map(defaultTask => {
          const existing = parsed.find(t => t.id === defaultTask.id);
          if (existing) {
            return {
              ...defaultTask,
              ...existing,
              subtasks: defaultTask.subtasks.map((st, idx) => {
                const existingSt = existing.subtasks && existing.subtasks[idx];
                return existingSt ? { ...st, ...existingSt } : st;
              })
            };
          }
          return defaultTask;
        });
      } else {
        trackerState.tasks = JSON.parse(JSON.stringify(DEFAULT_DEVELOPMENT_TASKS));
      }
    } else {
      trackerState.tasks = JSON.parse(JSON.stringify(DEFAULT_DEVELOPMENT_TASKS));
    }
  } catch (err) {
    console.warn("Tracker localStorage load failed, using defaults:", err);
    trackerState.tasks = JSON.parse(JSON.stringify(DEFAULT_DEVELOPMENT_TASKS));
  }

  renderTrackerDashboard();
}

/**
 * Save current tracker state to localStorage
 */
function saveTrackerState() {
  try {
    localStorage.setItem(TRACKER_STORAGE_KEY, JSON.stringify(trackerState.tasks));
    trackerState.lastSynced = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  } catch (err) {
    console.error("Failed to save tracker state to localStorage:", err);
  }
}

/**
 * Calculate Overall Completion & Subtask Metrics
 */
function calculateTrackerMetrics() {
  const total = trackerState.tasks.length;
  let completedTasks = 0;
  let inProgressTasks = 0;
  let notStartedTasks = 0;
  let totalSubtasks = 0;
  let completedSubtasks = 0;

  trackerState.tasks.forEach(task => {
    if (task.status === "Completed") completedTasks++;
    else if (task.status === "In Progress") inProgressTasks++;
    else notStartedTasks++;

    if (task.subtasks && task.subtasks.length > 0) {
      task.subtasks.forEach(st => {
        totalSubtasks++;
        if (st.completed) completedSubtasks++;
      });
    }
  });

  // Balanced calculation: 70% task status weight + 30% granular subtask weight
  let pct = 0;
  if (total > 0) {
    const taskStatusScore = ((completedTasks * 1.0) + (inProgressTasks * 0.5)) / total;
    const subtaskScore = totalSubtasks > 0 ? (completedSubtasks / totalSubtasks) : taskStatusScore;
    pct = Math.round((taskStatusScore * 0.7 + subtaskScore * 0.3) * 100);
    if (pct > 100) pct = 100;
  }

  return {
    total,
    completedTasks,
    inProgressTasks,
    notStartedTasks,
    totalSubtasks,
    completedSubtasks,
    percentage: pct
  };
}

/**
 * Render the Tracker Dashboard UI
 */
function renderTrackerDashboard() {
  const metrics = calculateTrackerMetrics();

  // Update Summary Metric Cards
  const pctEl = document.getElementById("trackerOverallPct");
  if (pctEl) pctEl.textContent = `${metrics.percentage}%`;

  const barEl = document.getElementById("trackerOverallBar");
  if (barEl) barEl.style.width = `${metrics.percentage}%`;

  const countCompletedEl = document.getElementById("trackerCountCompleted");
  if (countCompletedEl) countCompletedEl.textContent = `${metrics.completedTasks} / ${metrics.total}`;

  const countInProgressEl = document.getElementById("trackerCountInProgress");
  if (countInProgressEl) countInProgressEl.textContent = metrics.inProgressTasks;

  const countPendingEl = document.getElementById("trackerCountPending");
  if (countPendingEl) countPendingEl.textContent = metrics.notStartedTasks;

  const subtasksEl = document.getElementById("trackerCountSubtasks");
  if (subtasksEl) subtasksEl.textContent = `${metrics.completedSubtasks} of ${metrics.totalSubtasks} items`;

  const lastUpdatedEl = document.getElementById("trackerLastUpdatedTime");
  if (lastUpdatedEl) lastUpdatedEl.textContent = trackerState.lastSynced;

  // Update Top Nav Bar Tracker Badge
  const navBadge = document.getElementById("navTrackerBadge");
  if (navBadge) {
    navBadge.textContent = `${metrics.percentage}%`;
    if (metrics.percentage === 100) {
      navBadge.className = "ml-1 text-[10px] px-1.5 py-0.2 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-500 font-bold";
    } else {
      navBadge.className = "ml-1 text-[10px] px-1.5 py-0.2 rounded-full bg-slate-800 text-cyan-300 border border-cyan-800 font-bold";
    }
  }

  // Filter Tasks
  const container = document.getElementById("trackerTasksContainer");
  if (!container) return;

  const filter = trackerState.activeFilter.toLowerCase();
  const query = trackerState.searchQuery.toLowerCase().trim();

  const filteredTasks = trackerState.tasks.filter(task => {
    // Filter matching
    if (filter === "critical" && task.priority !== "Critical") return false;
    if (filter === "high" && task.priority !== "High") return false;
    if (filter === "medium" && task.priority !== "Medium") return false;
    if (filter === "completed" && task.status !== "Completed") return false;
    if (filter === "inprogress" && task.status !== "In Progress") return false;
    if (filter === "notstarted" && task.status !== "Not Started") return false;

    // Search query matching
    if (query) {
      const matchTitle = task.title.toLowerCase().includes(query);
      const matchDesc = task.description.toLowerCase().includes(query);
      const matchCat = task.category.toLowerCase().includes(query);
      const matchSub = task.subtasks && task.subtasks.some(st => st.text.toLowerCase().includes(query));
      if (!matchTitle && !matchDesc && !matchCat && !matchSub) return false;
    }

    return true;
  });

  if (filteredTasks.length === 0) {
    container.innerHTML = `
      <div class="col-span-full py-12 text-center bg-slate-900/40 rounded-2xl border border-slate-800">
        <i data-lucide="inbox" class="w-10 h-10 text-slate-500 mx-auto mb-2"></i>
        <h4 class="text-sm font-bold text-slate-300">No tasks match your filter criteria</h4>
        <p class="text-xs text-slate-500 mt-1">Try resetting the filter or clear your search term.</p>
        <button onclick="setTrackerFilter('all')" class="mt-4 px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-emerald-400 rounded-lg text-xs font-semibold transition">
          Clear Filters
        </button>
      </div>
    `;
    if (window.lucide) window.lucide.createIcons();
    return;
  }

  // Generate Task Cards HTML
  container.innerHTML = filteredTasks.map(task => {
    const isCompleted = task.status === "Completed";
    const isInProgress = task.status === "In Progress";
    
    // Priority Badge styling
    let priorityClass = "badge-priority-medium";
    if (task.priority === "Critical") priorityClass = "badge-priority-critical";
    else if (task.priority === "High") priorityClass = "badge-priority-high";

    // Status Badge styling
    let statusBadge = `
      <span class="inline-flex items-center space-x-1 text-[11px] px-2.5 py-1 rounded-full badge-status-completed font-semibold">
        <i data-lucide="check-circle" class="w-3 h-3 text-emerald-400"></i>
        <span>Completed</span>
      </span>
    `;
    if (isInProgress) {
      statusBadge = `
        <span class="inline-flex items-center space-x-1 text-[11px] px-2.5 py-1 rounded-full badge-status-inprogress font-semibold">
          <span class="w-2 h-2 rounded-full bg-cyan-400 animate-status-pulse"></span>
          <span>In Progress</span>
        </span>
      `;
    } else if (task.status === "Not Started") {
      statusBadge = `
        <span class="inline-flex items-center space-x-1 text-[11px] px-2.5 py-1 rounded-full badge-status-notstarted font-medium">
          <i data-lucide="circle-dashed" class="w-3 h-3 text-slate-400"></i>
          <span>Not Started</span>
        </span>
      `;
    }

    // Subtasks List
    const subtasksList = (task.subtasks || []).map((st, idx) => `
      <label class="flex items-start space-x-2.5 text-xs text-slate-300 hover:text-slate-100 cursor-pointer group py-0.5">
        <input type="checkbox" class="task-checkbox mt-0.5" 
               ${st.completed ? "checked" : ""} 
               onchange="toggleTrackerSubtask(${task.id}, ${idx})">
        <span class="${st.completed ? 'line-through text-slate-400 group-hover:text-slate-300' : ''}">
          ${safeEscape(st.text)}
        </span>
      </label>
    `).join("");

    const safeTitle = safeEscape(task.title);
    const safePriority = safeEscape(task.priority);
    const safeCategory = safeEscape(task.category);
    const safeDescription = safeEscape(task.description);
    const safeTabLink = safeEscape(task.tabLink || "");

    return `
      <div class="tracker-glass-card rounded-2xl p-5 flex flex-col justify-between relative overflow-hidden" data-task-id="${task.id}">
        <!-- Top Status & Priority Bar -->
        <div>
          <div class="flex items-center justify-between gap-2 mb-3">
            <div class="flex items-center space-x-2">
              <span class="text-[10px] font-bold px-2 py-0.5 rounded-full ${priorityClass} uppercase tracking-wider">
                ${safePriority}
              </span>
              <span class="text-[10px] font-medium text-slate-400 px-2 py-0.5 rounded bg-slate-900/80 border border-slate-800">
                ${safeCategory}
              </span>
            </div>
            <div>
              ${statusBadge}
            </div>
          </div>

          <!-- Title & Task Number -->
          <div class="flex items-start justify-between gap-3 mb-2">
            <h3 class="text-sm font-bold text-white flex items-center space-x-2 leading-snug">
              <span class="text-emerald-400 font-mono text-xs">#${task.id < 10 ? '0' + task.id : task.id}</span>
              <span>${safeTitle}</span>
            </h3>
          </div>

          <!-- Description -->
          <p class="text-xs text-slate-300 leading-relaxed mb-4">
            ${safeDescription}
          </p>

          <!-- Subtasks Checklist Section -->
          <div class="space-y-1.5 bg-slate-900/70 border border-slate-800/80 rounded-xl p-3 mb-4">
            <div class="flex items-center justify-between text-[11px] font-semibold text-slate-400 pb-1 mb-1 border-b border-slate-800/60">
              <span>Key Deliverables</span>
              <span class="text-[10px] font-mono text-emerald-400">
                ${(task.subtasks || []).filter(s => s.completed).length}/${(task.subtasks || []).length}
              </span>
            </div>
            <div class="space-y-1">
              ${subtasksList}
            </div>
          </div>
        </div>

        <!-- Card Footer & Action Controls -->
        <div class="pt-3 border-t border-slate-800/70 flex flex-wrap items-center justify-between gap-2 text-xs">
          <!-- Status Selector Pill Dropdown -->
          <div class="flex items-center space-x-1.5">
            <span class="text-[11px] text-slate-400">Status:</span>
            <select aria-label="Status for ${safeTitle}" class="bg-slate-900 text-xs font-semibold text-slate-200 border border-slate-700 rounded-lg px-2 py-1 outline-none cursor-pointer focus:border-emerald-500 transition"
                    onchange="changeTrackerTaskStatus(${task.id}, this.value)">
              <option value="Completed" ${task.status === "Completed" ? "selected" : ""}>Completed</option>
              <option value="In Progress" ${task.status === "In Progress" ? "selected" : ""}>In Progress</option>
              <option value="Not Started" ${task.status === "Not Started" ? "selected" : ""}>Not Started</option>
            </select>
          </div>

          <!-- Action Buttons: Jump to Live Module & Quick Mark -->
          <div class="flex items-center space-x-2">
            ${task.tabLink ? `
              <button type="button" onclick="switchTab('${safeTabLink}')" aria-label="Open ${safeTitle} module" class="px-2.5 py-1 rounded-lg bg-emerald-950/60 hover:bg-emerald-900/60 text-emerald-300 border border-emerald-500/30 text-[11px] font-medium flex items-center space-x-1 transition" title="Inspect working feature in application">
                <span>View Module</span>
                <i data-lucide="arrow-up-right" aria-hidden="true" class="w-3 h-3"></i>
              </button>
            ` : ''}
            <button type="button" onclick="toggleTrackerTaskComplete(${task.id})"
                    aria-label="${isCompleted ? `Mark ${safeTitle} in progress` : `Mark ${safeTitle} completed`}"
                    class="p-1.5 rounded-lg ${isCompleted ? 'bg-slate-800 text-slate-400 hover:text-white' : 'bg-emerald-600 text-white hover:bg-emerald-500'} transition"
                    title="${isCompleted ? 'Mark Incomplete' : 'Mark Completed'}">
              <i data-lucide="${isCompleted ? 'rotate-ccw' : 'check'}" aria-hidden="true" class="w-3.5 h-3.5"></i>
            </button>
          </div>
        </div>
      </div>
    `;
  }).join("");

  if (window.lucide) window.lucide.createIcons();
}

/**
 * Toggle a subtask checkbox inside a task
 */
function toggleTrackerSubtask(taskId, subtaskIdx) {
  const task = trackerState.tasks.find(t => t.id === taskId);
  if (!task || !task.subtasks || !task.subtasks[subtaskIdx]) return;

  task.subtasks[subtaskIdx].completed = !task.subtasks[subtaskIdx].completed;
  
  // Auto-update task status based on subtasks
  const allCompleted = task.subtasks.every(s => s.completed);
  const someCompleted = task.subtasks.some(s => s.completed);

  if (allCompleted) {
    task.status = "Completed";
  } else if (someCompleted) {
    task.status = "In Progress";
  } else {
    task.status = "Not Started";
  }

  task.lastUpdated = formatTrackerTimestamp();
  saveTrackerState();
  renderTrackerDashboard();
}

/**
 * Change task status via dropdown
 */
function changeTrackerTaskStatus(taskId, newStatus) {
  const task = trackerState.tasks.find(t => t.id === taskId);
  if (!task) return;

  task.status = newStatus;
  
  // If marked completed, mark all subtasks completed; if marked not started, uncheck all
  if (newStatus === "Completed" && task.subtasks) {
    task.subtasks.forEach(s => s.completed = true);
  } else if (newStatus === "Not Started" && task.subtasks) {
    task.subtasks.forEach(s => s.completed = false);
  }

  task.lastUpdated = formatTrackerTimestamp();
  saveTrackerState();
  renderTrackerDashboard();
}

/**
 * Quick toggle full task completion
 */
function toggleTrackerTaskComplete(taskId) {
  const task = trackerState.tasks.find(t => t.id === taskId);
  if (!task) return;

  const nextStatus = task.status === "Completed" ? "In Progress" : "Completed";
  changeTrackerTaskStatus(taskId, nextStatus);
}

/**
 * Set active filter tab (all, critical, high, medium, inprogress, completed)
 */
function setTrackerFilter(filterName) {
  trackerState.activeFilter = filterName;

  document.querySelectorAll(".tracker-filter-btn").forEach(btn => {
    const isMatch = btn.getAttribute("data-filter") === filterName;
    btn.classList.toggle("active", isMatch);
    btn.setAttribute("aria-pressed", isMatch ? "true" : "false");
  });

  renderTrackerDashboard();
}

/**
 * Real-time search handler
 */
function handleTrackerSearch(query) {
  trackerState.searchQuery = query;
  renderTrackerDashboard();
}

/**
 * Mark all 10 tasks as Completed
 */
function markAllTrackerTasksCompleted() {
  trackerState.tasks.forEach(task => {
    task.status = "Completed";
    if (task.subtasks) {
      task.subtasks.forEach(s => s.completed = true);
    }
    task.lastUpdated = formatTrackerTimestamp();
  });

  saveTrackerState();
  renderTrackerDashboard();
  notifyTracker("All 10 development deliverables marked completed.");
}

/**
 * Reset all tasks to default state (with modal confirmation)
 */
function confirmResetTrackerProgress() {
  if (typeof openModalById === "function") {
    openModalById("trackerResetModal", "button");
    return;
  }
  const modal = document.getElementById("trackerResetModal");
  if (modal) modal.classList.remove("hidden");
}

function closeTrackerResetModal() {
  if (typeof closeModalById === "function") {
    closeModalById("trackerResetModal");
    return;
  }
  const modal = document.getElementById("trackerResetModal");
  if (modal) modal.classList.add("hidden");
}

function executeTrackerReset() {
  localStorage.removeItem(TRACKER_STORAGE_KEY);
  trackerState.tasks = JSON.parse(JSON.stringify(DEFAULT_DEVELOPMENT_TASKS));
  trackerState.activeFilter = "all";
  trackerState.searchQuery = "";
  saveTrackerState();
  closeTrackerResetModal();
  renderTrackerDashboard();
  notifyTracker("Development tracker reset to baseline deliverables.");
}

/**
 * Export Tracker Progress as Markdown or JSON
 */
function exportTrackerProgressReport() {
  const metrics = calculateTrackerMetrics();
  let markdown = `# Nirmala Amritvayu — Development Progress Report\n`;
  markdown += `**Overall Project Progress:** ${metrics.percentage}%\n`;
  markdown += `**Completed Tasks:** ${metrics.completedTasks} / ${metrics.total}\n`;
  markdown += `**In Progress:** ${metrics.inProgressTasks} | **Pending:** ${metrics.notStartedTasks}\n`;
  markdown += `**Last Synchronized:** ${trackerState.lastSynced}\n\n`;
  markdown += `## Feature Breakdown\n`;

  trackerState.tasks.forEach(t => {
    const icon = t.status === "Completed" ? "✅" : (t.status === "In Progress" ? "🔄" : "⏳");
    markdown += `### ${icon} ${t.id}. ${t.title} [Priority: ${t.priority}] — ${t.status}\n`;
    markdown += `${t.description}\n`;
    if (t.subtasks && t.subtasks.length > 0) {
      markdown += `**Key Deliverables:**\n`;
      t.subtasks.forEach(s => {
        markdown += `- [${s.completed ? 'x' : ' '}] ${s.text}\n`;
      });
    }
    markdown += `\n`;
  });

  if (navigator.clipboard) {
    navigator.clipboard.writeText(markdown).then(() => {
      notifyTracker("Project progress report copied to clipboard in Markdown format!");
    }).catch(() => {
      notifyTracker("Clipboard permission blocked. Report summary ready in tracker view.", true);
    });
  } else {
    notifyTracker("Clipboard API unavailable in this browser context.", true);
  }
}

// Global bootstrap integration
document.addEventListener("DOMContentLoaded", () => {
  initDevelopmentTracker();
});
