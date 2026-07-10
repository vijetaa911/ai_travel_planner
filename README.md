# 🌍 AI Travel Planner & Optimizer

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Gemini AI](https://img.shields.io/badge/Gemini_AI-2.5_Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)
![RapidAPI](https://img.shields.io/badge/RapidAPI-Sky_Scrapper-0055DA?style=for-the-badge&logo=rapidapi&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-10b981?style=for-the-badge)

**An intelligent, full-stack travel planning app powered by Google Gemini AI, live flight & hotel APIs, and a stunning 3D globe interface.**

[Features](#-features) · [Screenshots](#-screenshots) · [Quick Start](#-quick-start) · [Architecture](#-architecture) · [API Keys](#-api-keys) · [Usage](#-usage)

</div>

---

## ✨ Features

| Feature | Description |
|---|---|
| 🌍 **3D Globe Landing Page** | Interactive Three.js globe with rotating Earth, city dots, animated flight arcs, and star field |
| ✈️ **Live Flight Search** | Real-time flight prices, schedules, cabin classes, and round-trip support via Sky Scrapper API |
| 🏨 **Live Hotel Search** | Live hotel listings with images, ratings, and prices — with CSV fallback for offline use |
| 🤖 **AI Itinerary Generation** | Day-by-day itineraries crafted by Google Gemini 2.5 Flash with structured JSON output |
| ⛅ **Live Weather** | Current weather data with emoji and packing recommendations |
| 📊 **Budget Breakdown** | Visual pie charts and progress bars with travel-style-aware allocation |
| 🗺️ **Interactive Maps** | GPS-resolved destination maps via Streamlit's native map component |
| 🌐 **19 Languages** | Full UI translation via Gemini AI batch translation; partial fallback via MyMemory API |
| 💱 **9 Currencies** | USD, EUR, GBP, INR, JPY, AUD, CAD, SGD, AED — applied to all price displays |
| 💾 **Saved Trips** | SQLite-backed favorites with load and delete support |
| 📥 **Markdown Export** | Download your complete itinerary (with hotels and flights) as a `.md` file |
| 🎨 **Dark Space Theme** | Glassmorphism cards, animated gradient buttons, custom scrollbar, Outfit + Inter fonts |

---

## 🖼️ Screenshots

### Landing Page — 3D Globe
> Interactive rotating Earth with animated flight arcs connecting 12 cities, colored star field, and staggered entrance animations.

### Results View — Tabs
> Five-tab layout: Itinerary · Hotels · Flights · Budget · Translator — all using the selected language and currency.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- pip

### 1. Clone / Download the project
```bash
git clone https://github.com/your-username/ai-travel-planner.git
cd ai-travel-planner
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

> **No API keys are required to start.** The app works fully offline using template itineraries, the local hotel CSV database, and English UI. Add optional API keys to unlock live features.

---

## 🔑 API Keys

All API keys are entered directly in the **sidebar** of the app — no `.env` file is needed. They can also be set as environment variables for convenience.

| Key | Where to get it | Unlocks |
|---|---|---|
| **Gemini API Key** | [Google AI Studio](https://aistudio.google.com/app/apikey) | AI itinerary generation, full UI translation |
| **RapidAPI Key** | [RapidAPI — Sky Scrapper](https://rapidapi.com/DataCrawler/api/sky-scrapper) | Live flight search, live hotel search |

### Setting via environment variables (optional)
```bash
# Windows PowerShell
$env:GEMINI_API_KEY = "your-gemini-key-here"
$env:RAPIDAPI_KEY   = "your-rapidapi-key-here"

# macOS / Linux
export GEMINI_API_KEY="your-gemini-key-here"
export RAPIDAPI_KEY="your-rapidapi-key-here"
```

---

## 📦 Requirements

```
streamlit>=1.30.0
pandas>=2.0.0
requests>=2.31.0
plotly>=5.18.0
google-genai>=0.1.0
```

Install all at once:
```bash
pip install -r requirements.txt
```

---

## 🏗️ Architecture

```
ai-travel-planner/
│
├── app.py                        # Main Streamlit app — UI layout, CSS, 3D globe
│
├── services/
│   ├── __init__.py
│   ├── flight_service.py         # Sky Scrapper API — live flight search & parsing
│   ├── hotel_service.py          # Sky Scrapper API — live hotel search + CSV fallback
│   ├── itinerary_service.py      # Template & Gemini-powered day-by-day itineraries
│   ├── gemini_service.py         # Google Gemini structured JSON output wrapper
│   ├── translator_service.py     # UI catalog (146 keys), Gemini batch translation, MyMemory fallback
│   ├── weather_service.py        # Open-Meteo live weather + coordinate resolution
│   └── db_service.py             # SQLite saved trips (save, load, delete)
│
├── utils/
│   ├── __init__.py
│   └── helpers.py                # Budget allocation logic, currency formatting
│
├── data/
│   └── hotels.csv                # Offline hotel database (8 cities)
│
└── requirements.txt
```

---

## 🌐 Multi-Language Support

The app supports **19 languages** with a 3-tier priority system:

| Priority | Condition | Method | Coverage |
|---|---|---|---|
| 1 | Language = English | Direct catalog return | 100% |
| 2 | Non-English + Gemini key | Gemini batch JSON translation (single API call, cached) | 100% |
| 3 | Non-English, no Gemini key | MyMemory API (free, no key) | ~30 most-visible labels |

**Supported languages:** Japanese · French · Spanish · Italian · German · Portuguese · Arabic · Chinese (Simplified) · Hindi · Thai · Indonesian · Korean · Russian · Dutch · Turkish · Greek · Vietnamese · Swedish · Polish

**Auto-detection:** The app auto-suggests a language based on your destination city (45 cities mapped).

---

## 💱 Currency Support

Select your preferred currency from the sidebar. All hotel and flight prices are requested in and displayed in your chosen currency.

| Code | Symbol | Code | Symbol |
|---|---|---|---|
| USD | $ | JPY | ¥ |
| EUR | € | AUD | A$ |
| GBP | £ | CAD | C$ |
| INR | ₹ | SGD | S$ |
| AED | AED | | |

---

## ✈️ Flight Search Details

- **Engine**: Sky Scrapper API (RapidAPI) via `services/flight_service.py`
- **Cabin classes**: Economy · Premium Economy · Business · First Class
- **Trip types**: One-way and Round-trip (with return date picker)
- **Passengers**: 1–9 adults (total cost shown for multi-passenger bookings)
- **Sorting**: By price / duration / stops
- **Caching**: Results cached in session state per search parameter combination to save API quota

---

## 🏨 Hotel Search Details

- **Engine**: Sky Scrapper API (RapidAPI) via `services/hotel_service.py`
- **Fallback**: Local `data/hotels.csv` covering Tokyo, Paris, New York, London, Bali, Rome, Sydney, Cairo
- **Filtering**: By star rating (All / 3★+ / 4★+ / 5★)
- **Sorting**: By rating / price ascending / price descending
- **Budget warning**: Hotels exceeding your calculated nightly budget are flagged

---

## 📅 How Budget Allocation Works

The budget is split by travel style:

| Category | Budget | Luxury | Adventure | Relaxed | Family |
|---|---|---|---|---|---|
| Accommodation | 30% | 50% | 30% | 45% | 40% |
| Food | 20% | 20% | 15% | 25% | 20% |
| Activities | 15% | 15% | 35% | 15% | 20% |
| Transport | 25% | 10% | 15% | 10% | 12% |
| Miscellaneous | 10% | 5% | 5% | 5% | 8% |

---

## 🎨 UI Design

- **3D Globe**: [Three.js r128](https://threejs.org/) — rotating Earth with atmosphere glow, city dots, animated flight arcs, colored star field, mouse-tilt interaction
- **Theme**: Deep space dark background, electric blue/cyan accent palette
- **Typography**: [Outfit](https://fonts.google.com/specimen/Outfit) (headings) + [Inter](https://fonts.google.com/specimen/Inter) (body) via Google Fonts
- **Cards**: Glassmorphism — `backdrop-filter: blur`, semi-transparent backgrounds
- **Animations**: Gradient-shift buttons, progress bar glow, tab fade-slide-up, metric card lift on hover
- **Scrollbar**: Thin custom blue scrollbar

---

## 🔧 Feature Matrix

| Feature | No API Keys | Gemini Only | RapidAPI Only | Both Keys |
|---|:---:|:---:|:---:|:---:|
| Template itinerary | ✅ | ✅ | ✅ | ✅ |
| CSV hotel database | ✅ | ✅ | ✅ | ✅ |
| Budget charts | ✅ | ✅ | ✅ | ✅ |
| Live weather | ✅ | ✅ | ✅ | ✅ |
| Destination map | ✅ | ✅ | ✅ | ✅ |
| Partial UI translation | ✅ | ✅ | ✅ | ✅ |
| AI itinerary | | ✅ | | ✅ |
| Full UI translation | | ✅ | | ✅ |
| Live hotel search | | | ✅ | ✅ |
| Live flight search | | | ✅ | ✅ |

---

## 📄 License

MIT License — feel free to use, modify, and distribute.

---

<div align="center">
Made with ❤️ by <strong>Antigravity AI</strong> · v3.1
</div>
