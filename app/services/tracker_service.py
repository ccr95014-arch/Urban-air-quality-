"""
Development Tracker Service.
Manages the canonical 10-feature task definitions and progress calculations.
Decouples persistent project state and metadata from presentation routes.
"""

from ..models.schemas import TrackerStatusResponse, TrackerSubtask, TrackerTask

CANONICAL_TASKS: list[TrackerTask] = [
    TrackerTask(
        id=1,
        title="Real-time AQI with Source and Timestamp",
        category="Data Ingestion & Monitoring",
        priority="High",
        status="Completed",
        tabLink="dashboard",
        description="Replace static AQI values with dynamic real-time particulate metrics, display authoritative monitoring source, and provide real-time last-updated timestamps.",
        subtasks=[
            TrackerSubtask(text="Dynamic particulate streaming (PM2.5, PM10, Temp, Humidity, Wind)", completed=True),
            TrackerSubtask(text="Display data source (CPCB / Regional Monitoring Stations)", completed=True),
            TrackerSubtask(text="Live updated timestamp counter in top navigation bar & dashboard", completed=True),
        ],
        lastUpdated="2026-11-29 10:20 IST",
    ),
    TrackerTask(
        id=2,
        title="Multi-Agent AI Command Centre",
        category="Autonomous Multi-Agent Swarm",
        priority="Critical",
        status="Completed",
        tabLink="multiagent",
        description="Decentralized multi-agent intelligence consisting of a Central Orchestrator and 6 specialized subagents orchestrating clean air defense with real-time consensus.",
        subtasks=[
            TrackerSubtask(text="Main AI Orchestrator (threat aggregation & agent consensus engine)", completed=True),
            TrackerSubtask(text="AQI & Inversion Meteorology Agent (nocturnal cap compression)", completed=True),
            TrackerSubtask(text="Prediction Agent (3-hour flash & 24-hour diurnal trajectory)", completed=True),
            TrackerSubtask(text="Family Agent (vulnerability profiling & minute ventilation)", completed=True),
            TrackerSubtask(text="Health Agent (respiratory dosimetry & cigarette equivalence)", completed=True),
            TrackerSubtask(text="Vision Agent (multimodal room leak & HEPA filter audit)", completed=True),
            TrackerSubtask(text="Action Agent (zero-cost routine nudges & CADR calculations)", completed=True),
        ],
        lastUpdated="2026-11-29 10:21 IST",
    ),
    TrackerTask(
        id=3,
        title="AI Family Air Guardian",
        category="Health & Personalization",
        priority="Critical",
        status="Completed",
        tabLink="family",
        description="Family member profiles, individualized pollution protection, and personalized daily recommendations based on clinical vulnerabilities.",
        subtasks=[
            TrackerSubtask(
                text="Dynamic family member profiles (Infants, Asthmatic Seniors, Commuters)", completed=True
            ),
            TrackerSubtask(text="Biometric minute ventilation (Ve) respiratory dosimetry calculations", completed=True),
            TrackerSubtask(
                text="Individualized daily action plans & Berkeley Earth cigarette equivalence", completed=True
            ),
        ],
        lastUpdated="2026-11-29 10:21 IST",
    ),
    TrackerTask(
        id=4,
        title="Predictive Smog Alerts",
        category="Forecasting & Inversion Dynamics",
        priority="High",
        status="Completed",
        tabLink="dashboard",
        description="3-hour pollution flash forecast, 24-hour diurnal planetary boundary layer trajectory, and convective solar ventilation window detection.",
        subtasks=[
            TrackerSubtask(text="3-hour emergency flash surge alerts with wind deceleration triggers", completed=True),
            TrackerSubtask(text="24-hour diurnal thermal inversion curve with Chart.js visualization", completed=True),
            TrackerSubtask(text="Solar convective ventilation window detection (12 PM – 3 PM)", completed=True),
        ],
        lastUpdated="2026-11-29 10:21 IST",
    ),
    TrackerTask(
        id=5,
        title="AI Safe Route Navigator",
        category="Urban Navigation & Exposure Minimization",
        priority="High",
        status="Completed",
        tabLink="routes",
        description="Multi-route particulate exposure comparison between arterial highways, tree canopy corridors, and underground metro networks.",
        subtasks=[
            TrackerSubtask(text="Compare multiple route topologies (Highway vs Canopy vs Metro)", completed=True),
            TrackerSubtask(text="Real-time inhaled dosage estimation (micrograms PM2.5 absorbed)", completed=True),
            TrackerSubtask(text="Automated lowest-exposure travel recommendation engine", completed=True),
        ],
        lastUpdated="2026-11-29 10:21 IST",
    ),
    TrackerTask(
        id=6,
        title="What-if Pollution Simulator",
        category="Interactive Scenario Analytics",
        priority="Medium",
        status="Completed",
        tabLink="whatif",
        description="Interactive scenario sandbox to simulate outdoor smog spikes, DIY purifiers, N95 respirators, and window sealing with instant environmental impact metrics.",
        subtasks=[
            TrackerSubtask(
                text="Interactive scenario variable controls (Outdoor AQI, Purifier, Sealing, Mask)", completed=True
            ),
            TrackerSubtask(text="Live comparative particulate charts & delta calculation", completed=True),
            TrackerSubtask(
                text="Quantified particulate mass avoided (micrograms) & % exposure reduction", completed=True
            ),
        ],
        lastUpdated="2026-11-29 10:21 IST",
    ),
    TrackerTask(
        id=7,
        title="Voice Assistant in Hindi",
        category="Multimodal Voice & NLP",
        priority="High",
        status="Completed",
        tabLink="copilot",
        description="Hands-free voice assistant supporting Hindi, English, and Hinglish speech recognition (STT) and natural audio synthesis (TTS).",
        subtasks=[
            TrackerSubtask(text="Web Speech Recognition for hands-free Hindi / Hinglish input", completed=True),
            TrackerSubtask(text="SpeechSynthesis audio response engine in clear Hindi accent", completed=True),
            TrackerSubtask(
                text="Devanagari clean-air semantic parser with scientific heuristic fallback", completed=True
            ),
        ],
        lastUpdated="2026-11-29 10:21 IST",
    ),
    TrackerTask(
        id=8,
        title="Indoor Air Quality Digital Twin",
        category="Physics & Spatial Simulation",
        priority="High",
        status="Completed",
        tabLink="digitaltwin",
        description="Room-level air quality simulation modeling 60-minute spatial clearance decay curves, air changes per hour (ACH), and purifier placement optimization.",
        subtasks=[
            TrackerSubtask(text="Room dimensions, ceiling height, and CADR first-order decay equation", completed=True),
            TrackerSubtask(text="Optimal air purifier placement & cross-ventilation flow suggestions", completed=True),
            TrackerSubtask(text="Room-level air quality timeline visualization & time-to-safe metric", completed=True),
        ],
        lastUpdated="2026-11-29 10:21 IST",
    ),
    TrackerTask(
        id=9,
        title="Community Clean Air Challenge",
        category="Civic Participation & Gamification",
        priority="Medium",
        status="Completed",
        tabLink="community",
        description="Housing society & school clean air challenges, collective emission reductions, real-time leaderboard, and gamified achievement badges.",
        subtasks=[
            TrackerSubtask(text="Society & neighborhood clean air leaderboard with real-time scoring", completed=True),
            TrackerSubtask(text="Weekly community challenges (e.g., Carpool, DG Set Moratorium)", completed=True),
            TrackerSubtask(text="Achievement badges (Clean Air Champion, Inversion Warrior)", completed=True),
        ],
        lastUpdated="2026-11-29 10:21 IST",
    ),
    TrackerTask(
        id=10,
        title="Offline Emergency Protection Mode",
        category="System Resilience & High Availability",
        priority="Critical",
        status="Completed",
        tabLink="dashboard",
        description="Zero-network offline protection mode with client-side physics engines, cached emergency checklists, and last-updated AQI memory.",
        subtasks=[
            TrackerSubtask(text="Offline safety guidance & protocol caching in localStorage", completed=True),
            TrackerSubtask(text="Emergency winter smog survival checklist with one-tap offline view", completed=True),
            TrackerSubtask(
                text="Last known AQI information preservation & offline fallback status badge", completed=True
            ),
        ],
        lastUpdated="2026-11-29 10:21 IST",
    ),
]


def get_tracker_status() -> TrackerStatusResponse:
    """Returns canonical tracker status computed across all planned deliverables."""
    total = len(CANONICAL_TASKS)
    completed = sum(1 for t in CANONICAL_TASKS if t.status == "Completed")
    in_progress = sum(1 for t in CANONICAL_TASKS if t.status == "In Progress")
    not_started = sum(1 for t in CANONICAL_TASKS if t.status == "Not Started")
    pct = round((completed / total) * 100) if total > 0 else 100

    return TrackerStatusResponse(
        total_tasks=total,
        completed_tasks=completed,
        in_progress_tasks=in_progress,
        not_started_tasks=not_started,
        percentage=pct,
        tasks=CANONICAL_TASKS,
    )
