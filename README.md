# 🌬️ Vayu-Rakshak / PranaRakshak (वायु-रक्षक / प्राणरक्षक)
### *GenAI-Powered Winter Smog & Urban Air Pollution Guardian for Families & Communities*

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Tailwind CSS](https://img.shields.io/badge/TailwindCSS-v3.4-38bdf8.svg)](https://tailwindcss.com/)
[![GenAI](https://img.shields.io/badge/Google%20GenAI-Gemini%202.5%20%7C%20Flash-emerald.svg)](https://ai.google.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📖 Overview

**Vayu-Rakshak (वायु-रक्षक)** is an intelligent, scientifically-grounded GenAI assistant engineered to help households and community collectives navigate hazardous urban winter smog, severe $\text{PM}_{2.5}$ spikes, and nocturnal thermal inversions.

Unlike passive AQI monitoring apps, **Vayu-Rakshak** empowers users with proactive, low-emission daily routines, indoor air quality (IAQ) hacks (including DIY Corsi-Rosenthal purifiers), multimodal room and smog vision audits, and quantifiable calculations of avoided toxic inhalation and emissions.

---

## ✨ Key Features for Users

### 1. 🕒 Diurnal Inversion Clock & Safe Ventilation Window
- **Thermal Inversion Forecasting**: Explains atmospheric boundary-layer compression. In winter, surface cooling traps high-density vehicular soot and biomass smoke between **6:00 AM and 10:30 AM** (morning peak hazard).
- **The Golden Ventilation Window (12:30 PM — 3:30 PM)**: Identifies solar convective mixing hours when outdoor $\text{PM}_{2.5}$ concentrations drop by **35% to 50%**, pinpointing the optimal 15-minute cross-ventilation period to purge indoor $\text{CO}_2$ safely.

### 2. 📅 AI Adaptive Daily Routine Planner
- Generates hour-by-hour schedules tailored to household profiles (infants, school children, pregnant women, asthmatics, and seniors).
- Recommends commute rerouting, school transit N95 masking, and shifts in physical workout timings to minimize deep alveolar particulate deposition.

### 3. 🛠️ Indoor Air Quality (IAQ) Hack Lab & DIY Purifier Sizer
- **Interactive Corsi-Rosenthal Box Sizer**: Input room dimensions ($L \times W \times H$), fan CFM, and filter grade (MERV-13 / HEPA) to compute Clean Air Delivery Rate (CADR) and Air Changes per Hour (ACH).
- **80% Cost Savings**: Delivers **350–450 CFM CADR (5+ ACH)** for **₹3,750 (~$45)** compared to ₹18,000–₹25,000 commercial units.
- **Cardboard Shroud Physics**: Teaches users how adding a 14-inch circular cardboard opening to the fan face eliminates blade-tip vortex backflow, boosting CADR by **~20%**.
- **Zero-Cost Home Hacks**:
  - *Damp Microfiber Wet-Mopping*: Traps settled fine soot without re-suspending particles into the breathing zone (unlike dry brooms).
  - *Cooking Exhaust Pre-Purge*: Turning on exhaust fans 2 minutes prior to cooking and isolating kitchen doors.
  - *Rolled Damp Towel Draft Stoppers*: Blocks cold negative-pressure smog drafts at door bottoms for ₹0.

### 4. 📷 Multimodal Vision Room & Smog Auditor
- **Indoor Room Audit**: Upload or snap a photo of any room. Gemini Vision detects unsealed window gaps, draft penetration points, unvented stove hazards, and optimal purifier placement.
- **Outdoor Smog Audit**: Analyzes horizon occlusion and visual contrast to assess photochemical winter smog severity versus clean water-droplet fog.

### 5. 📊 Direct Biological & Ecological Impact Quantifier
- **$\text{PM}_{2.5}$ Inhalation Dosimetry**: Calculates exact micrograms ($\mu\text{g}$) prevented from entering family lungs based on age-specific minute ventilation rates.
- **Cigarette Equivalence Index**: Converts avoided particulate inhalation into toxic cigarette equivalents saved daily (Berkeley Earth / Muller & Muller epidemiological formula: $22\,\mu\text{g/m}^3 \text{ over 24 hrs} \approx 1\text{ cigarette}$).
- **Emissions Reductions**: Measures daily $\text{CO}_2$ emissions eliminated through carpooling and clean electric winter heating.
- **Family Certificate**: Generates a shareable / printable **Clean Air Shield Guardian** family recognition certificate.

### 6. 🤝 Community Smog Action Hub
- **Open Burning Reporter**: Quickly formats and copies municipal complaint notices for illegal leaf or trash burning.
- **Neighborhood School-Pools**: Ready-to-use WhatsApp cluster templates to pool school commutes and eliminate toxic gate-idling plumes.

### 7. 🤖 Prana AI Copilot with Voice Accessibility
- Multi-agent conversational assistant with quick-action chips for emergency pediatric protocols, DIY building guides, and cooking smog prevention.
- Integrated with Web Speech API for audible voice readouts.

---

## 🚀 Quick Start Guide for Users

### Prerequisites
- **Python 3.10+** (Python 3.11, 3.12, 3.13, 3.14, 3.15 supported)
- Modern web browser (Chrome, Edge, Firefox, Safari)

### Installation Steps

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/indusiaa/Vayu-Rakshak.git
   cd Vayu-Rakshak
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **(Optional) Configure Gemini API Key**:
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_google_gemini_api_key_here
   ```
   > **Note**: Even without an API key, Vayu-Rakshak runs out-of-the-box with its built-in expert aerosol physics and medical advisory fallback engine! You can also enter your key directly inside the web UI anytime.

4. **Launch the Application**:
   ```bash
   python run.py
   ```

5. **Open in Browser**:
   Navigate to:
   ```
   http://127.0.0.1:8000
   ```

---

## 🏗️ Project Architecture

```
Vayu-Rakshak/
├── app/
│   ├── ai/
│   │   ├── gemini_client.py       # Google GenAI SDK wrapper (vision, chat, fallback)
│   │   ├── prompt_templates.py    # Multi-agent specialized system prompts
│   │   └── fallback_engine.py     # Domain-expert aerosol physics heuristic engine
│   ├── models/
│   │   ├── schemas.py             # Pydantic request/response models
│   │   ├── scientific_math.py     # CADR equations, PM2.5 dosimetry & cigarette formula
│   │   └── aqi_data.py            # Real-time city presets & diurnal inversion curves
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css          # Glassmorphism, pulse indicators & animations
│   │   └── js/
│   │       └── app.js             # Client state, Chart.js, sliders, audio synthesis
│   ├── templates/
│   │   └── index.html             # Responsive Single Page Application UI
│   └── main.py                    # FastAPI server & REST API endpoints
├── run.py                         # Startup script with auto-port detection
├── test_backend.py                # Scientific math & heuristic unit tests
├── test_api_endpoints.py         # Async REST API integration tests
├── requirements.txt               # Dependencies
└── README.md                      # Comprehensive user documentation
```

---

## 🧪 Running Tests

To verify all scientific calculations, CADR equations, and REST endpoints:

```bash
# Run unit tests
python test_backend.py

# Run API integration tests
python test_api_endpoints.py
```

---

## ⚕️ Medical & Physical Disclaimer

Vayu-Rakshak provides evidence-based environmental health and aerosol physics guidance. It complements, but **does not replace**, prescribed medical treatments, asthma inhalers, or physician triage during acute respiratory emergencies.

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
