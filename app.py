import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.graph_objects as go
from typing import Dict, Any, List, Optional
from datetime import date, timedelta

# Import services & helpers
from services.weather_service import get_current_weather, get_coordinates
from services.itinerary_service import get_itinerary
from services.hotel_service import get_hotel_recommendations
from services.flight_service import search_flights, CURRENCIES
from services.db_service import save_trip, get_saved_trips, delete_saved_trip
from services.translator_service import (
    translate_text, get_common_phrases_translated,
    SUPPORTED_LANGUAGES, get_suggested_language,
    get_ui_strings, UI_STRINGS_EN,
)
from utils.helpers import calculate_budget_breakdown, format_currency

# 1. Page Configuration
st.set_page_config(
    page_title="AI Travel Planner & Optimizer",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Session State Initialization ──────────────────────────────────
if "generated" not in st.session_state:
    st.session_state.generated = False
if "ui_language" not in st.session_state:
    st.session_state.ui_language = "English"
if "currency" not in st.session_state:
    st.session_state.currency = "USD"

# Image mapping for common destinations
DESTINATION_IMAGES: Dict[str, str] = {
    "tokyo": "https://images.unsplash.com/photo-1540959733332-eab4deceeaf7?auto=format&fit=crop&w=1200&q=80",
    "paris": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=1200&q=80",
    "new york": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?auto=format&fit=crop&w=1200&q=80",
    "london": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?auto=format&fit=crop&w=1200&q=80",
    "bali": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=1200&q=80",
    "rome": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?auto=format&fit=crop&w=1200&q=80",
    "sydney": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?auto=format&fit=crop&w=1200&q=80",
    "cairo": "https://images.unsplash.com/photo-1572252009286-268acec5ca0a?auto=format&fit=crop&w=1200&q=80",
    "dubai": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=1200&q=80",
    "singapore": "https://images.unsplash.com/photo-1525625293386-3f8f99389edd?auto=format&fit=crop&w=1200&q=80",
    "barcelona": "https://images.unsplash.com/photo-1539037116277-4db20889f2d4?auto=format&fit=crop&w=1200&q=80",
    "amsterdam": "https://images.unsplash.com/photo-1512470876302-972faa2aa9a4?auto=format&fit=crop&w=1200&q=80",
    "istanbul": "https://images.unsplash.com/photo-1524231757912-21f4fe3a7200?auto=format&fit=crop&w=1200&q=80",
    "bangkok": "https://images.unsplash.com/photo-1508009603885-50cf7c579365?auto=format&fit=crop&w=1200&q=80",
}
DEFAULT_IMAGE = "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=1200&q=80"

# Hotel thumbnails based on price tier
HOTEL_THUMBNAILS: Dict[str, str] = {
    "budget": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=400&q=80",
    "mid-range": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=400&q=80",
    "luxury": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=400&q=80"
}

def get_hotel_thumbnail(price: float) -> str:
    """Returns a hotel room thumbnail depending on price per night."""
    if price < 100:
        return HOTEL_THUMBNAILS["budget"]
    elif price <= 250:
        return HOTEL_THUMBNAILS["mid-range"]
    else:
        return HOTEL_THUMBNAILS["luxury"]

def get_dest_image(city: str) -> str:
    """Returns Unsplash image URL for a city name."""
    return DESTINATION_IMAGES.get(city.strip().lower(), DEFAULT_IMAGE)


# ── Global CSS Injection ──────────────────────────────────────────
def inject_global_css():
    """Injects a comprehensive dark space theme with glassmorphism, animations, and premium typography."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800;900&family=Inter:wght@300;400;500;600&display=swap');

    :root {
      --bg-primary: #050a1a;
      --bg-secondary: #080f1e;
      --bg-card: rgba(255,255,255,0.04);
      --accent-blue: #4B88FF;
      --accent-cyan: #00d4ff;
      --accent-green: #10b981;
      --accent-amber: #f59e0b;
      --text-primary: #e8f0ff;
      --text-secondary: #7a9cc7;
      --border-color: rgba(75,136,255,0.18);
      --glass-bg: rgba(8,18,50,0.65);
      --shadow-glow: 0 0 40px rgba(75,136,255,0.12);
      --shadow-card: 0 8px 32px rgba(0,0,0,0.4);
    }

    /* ── Base ─────────────────────────────── */
    html, body, .stApp {
      background: radial-gradient(ellipse at 15% 40%, #0d1b3e 0%, #050a1a 55%, #020710 100%) !important;
      font-family: 'Inter', sans-serif !important;
      color: var(--text-primary) !important;
    }

    /* Animated dot-grid background */
    .stApp::before {
      content: '';
      position: fixed;
      top: 0; left: 0; right: 0; bottom: 0;
      background-image: radial-gradient(circle, rgba(75,136,255,0.04) 1px, transparent 1px);
      background-size: 48px 48px;
      pointer-events: none;
      z-index: 0;
      animation: bgPulse 8s ease-in-out infinite;
    }
    @keyframes bgPulse {
      0%, 100% { opacity: 0.6; }
      50% { opacity: 1; }
    }

    .main .block-container {
      padding-top: 1.5rem !important;
      max-width: 1180px !important;
    }

    /* ── Typography ──────────────────────── */
    h1, h2, h3, h4, h5, h6 {
      font-family: 'Outfit', sans-serif !important;
      color: var(--text-primary) !important;
      letter-spacing: -0.3px !important;
    }
    p, li, span, label {
      font-family: 'Inter', sans-serif !important;
      color: var(--text-primary) !important;
    }

    /* ── Sidebar ─────────────────────────── */
    [data-testid="stSidebar"] {
      background: linear-gradient(180deg, #04091a 0%, #060c1e 100%) !important;
      border-right: 1px solid var(--border-color) !important;
    }
    [data-testid="stSidebar"] * {
      color: var(--text-primary) !important;
    }
    [data-testid="stSidebar"] img {
      border-radius: 14px !important;
      opacity: 0.88 !important;
    }
    [data-testid="stSidebar"] hr {
      border-color: rgba(75,136,255,0.12) !important;
      margin: 10px 0 !important;
    }

    /* ── Metric Cards ────────────────────── */
    [data-testid="stMetric"] {
      background: linear-gradient(135deg, rgba(75,136,255,0.08), rgba(0,212,255,0.04)) !important;
      border: 1px solid var(--border-color) !important;
      border-radius: 18px !important;
      padding: 18px 22px !important;
      backdrop-filter: blur(12px) !important;
      transition: transform 0.25s ease, box-shadow 0.25s ease !important;
      box-shadow: var(--shadow-card) !important;
    }
    [data-testid="stMetric"]:hover {
      transform: translateY(-4px) scale(1.01) !important;
      box-shadow: 0 12px 40px rgba(75,136,255,0.22) !important;
      border-color: rgba(75,136,255,0.4) !important;
    }
    [data-testid="stMetricValue"] {
      color: #ffffff !important;
      font-family: 'Outfit', sans-serif !important;
      font-weight: 700 !important;
      font-size: 1.6rem !important;
    }
    [data-testid="stMetricLabel"] {
      color: var(--text-secondary) !important;
      font-size: 0.78rem !important;
      text-transform: uppercase !important;
      letter-spacing: 0.8px !important;
    }

    /* ── Tabs ────────────────────────────── */
    .stTabs [data-baseweb="tab-list"] {
      background: rgba(255,255,255,0.03) !important;
      border-radius: 14px !important;
      padding: 5px !important;
      gap: 4px !important;
      border: 1px solid var(--border-color) !important;
      backdrop-filter: blur(8px) !important;
    }
    .stTabs [data-baseweb="tab"] {
      background: transparent !important;
      border-radius: 10px !important;
      color: var(--text-secondary) !important;
      font-family: 'Outfit', sans-serif !important;
      font-weight: 500 !important;
      font-size: 0.85rem !important;
      transition: all 0.25s ease !important;
      border: none !important;
      padding: 8px 16px !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
      color: var(--text-primary) !important;
      background: rgba(75,136,255,0.08) !important;
    }
    .stTabs [aria-selected="true"] {
      background: linear-gradient(135deg, rgba(75,136,255,0.35), rgba(0,212,255,0.2)) !important;
      color: white !important;
      box-shadow: 0 0 18px rgba(75,136,255,0.35) !important;
      border: 1px solid rgba(75,136,255,0.3) !important;
    }
    .stTabs [data-baseweb="tab-panel"] {
      animation: fadeSlideUp 0.4s ease forwards !important;
    }

    /* ── Containers / Cards ──────────────── */
    [data-testid="stContainer"] {
      background: var(--glass-bg) !important;
      border: 1px solid var(--border-color) !important;
      border-radius: 18px !important;
      backdrop-filter: blur(12px) !important;
      transition: all 0.3s ease !important;
      box-shadow: var(--shadow-card) !important;
    }
    [data-testid="stContainer"]:hover {
      border-color: rgba(75,136,255,0.35) !important;
      box-shadow: 0 8px 36px rgba(75,136,255,0.12) !important;
    }

    /* ── Buttons ─────────────────────────── */
    .stButton > button[kind="primary"] {
      background: linear-gradient(135deg, #3b6fd4, #4B88FF, #00c4ef) !important;
      background-size: 200% 200% !important;
      animation: gradientShift 4s ease infinite !important;
      border: none !important;
      border-radius: 12px !important;
      color: white !important;
      font-family: 'Outfit', sans-serif !important;
      font-weight: 600 !important;
      font-size: 0.92rem !important;
      letter-spacing: 0.4px !important;
      padding: 10px 24px !important;
      transition: transform 0.25s ease, box-shadow 0.25s ease !important;
      box-shadow: 0 4px 24px rgba(75,136,255,0.35) !important;
    }
    .stButton > button[kind="primary"]:hover {
      transform: translateY(-3px) scale(1.02) !important;
      box-shadow: 0 10px 36px rgba(75,136,255,0.55) !important;
    }
    .stButton > button[kind="primary"]:active {
      transform: translateY(-1px) !important;
    }
    @keyframes gradientShift {
      0% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
      100% { background-position: 0% 50%; }
    }
    .stButton > button:not([kind="primary"]) {
      background: rgba(255,255,255,0.05) !important;
      border: 1px solid var(--border-color) !important;
      border-radius: 10px !important;
      color: var(--text-primary) !important;
      font-family: 'Outfit', sans-serif !important;
      transition: all 0.22s ease !important;
    }
    .stButton > button:not([kind="primary"]):hover {
      background: rgba(75,136,255,0.12) !important;
      border-color: rgba(75,136,255,0.45) !important;
      transform: translateY(-1px) !important;
    }

    /* ── Download button ─────────────────── */
    .stDownloadButton > button {
      background: linear-gradient(135deg, rgba(16,185,129,0.2), rgba(0,212,255,0.1)) !important;
      border: 1px solid rgba(16,185,129,0.35) !important;
      border-radius: 12px !important;
      color: #6ee7b7 !important;
      font-family: 'Outfit', sans-serif !important;
      font-weight: 600 !important;
      transition: all 0.25s ease !important;
    }
    .stDownloadButton > button:hover {
      transform: translateY(-2px) !important;
      box-shadow: 0 6px 24px rgba(16,185,129,0.25) !important;
      border-color: rgba(16,185,129,0.55) !important;
    }

    /* ── Link buttons ────────────────────── */
    .stLinkButton > a {
      background: rgba(255,255,255,0.05) !important;
      border: 1px solid var(--border-color) !important;
      border-radius: 10px !important;
      color: var(--text-secondary) !important;
      transition: all 0.22s ease !important;
    }
    .stLinkButton > a:hover {
      background: rgba(75,136,255,0.12) !important;
      border-color: rgba(75,136,255,0.4) !important;
      color: white !important;
      text-decoration: none !important;
    }

    /* ── Inputs ──────────────────────────── */
    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input,
    .stDateInput input {
      background: rgba(255,255,255,0.05) !important;
      border: 1px solid var(--border-color) !important;
      border-radius: 10px !important;
      color: var(--text-primary) !important;
      font-family: 'Inter', sans-serif !important;
      transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }
    .stTextInput input:focus,
    .stTextArea textarea:focus {
      border-color: var(--accent-blue) !important;
      box-shadow: 0 0 0 3px rgba(75,136,255,0.18) !important;
    }
    [data-baseweb="input"] {
      background: rgba(255,255,255,0.04) !important;
    }

    /* ── Selectboxes ─────────────────────── */
    .stSelectbox > div > div,
    .stMultiSelect > div > div {
      background: rgba(255,255,255,0.05) !important;
      border: 1px solid var(--border-color) !important;
      border-radius: 10px !important;
      color: var(--text-primary) !important;
    }
    [data-baseweb="select"] {
      background: rgba(255,255,255,0.04) !important;
    }
    [data-baseweb="popover"] {
      background: #0d1b3e !important;
      border: 1px solid var(--border-color) !important;
      border-radius: 12px !important;
    }
    [data-baseweb="menu"] li {
      color: var(--text-primary) !important;
    }
    [data-baseweb="menu"] li:hover {
      background: rgba(75,136,255,0.15) !important;
    }

    /* ── Progress bars ───────────────────── */
    .stProgress > div > div {
      background: linear-gradient(90deg, #3b6fd4, #4B88FF, #00d4ff) !important;
      border-radius: 10px !important;
      animation: progressGlow 2s ease infinite alternate !important;
    }
    .stProgress > div {
      background: rgba(255,255,255,0.06) !important;
      border-radius: 10px !important;
      overflow: visible !important;
    }
    @keyframes progressGlow {
      from { box-shadow: 0 0 6px rgba(75,136,255,0.4); }
      to { box-shadow: 0 0 16px rgba(0,212,255,0.6); }
    }

    /* ── Alert boxes ─────────────────────── */
    [data-testid="stNotification"],
    .stSuccess {
      background: rgba(16,185,129,0.1) !important;
      border: 1px solid rgba(16,185,129,0.28) !important;
      border-radius: 12px !important;
      color: #6ee7b7 !important;
    }
    .stWarning {
      background: rgba(245,158,11,0.1) !important;
      border: 1px solid rgba(245,158,11,0.28) !important;
      border-radius: 12px !important;
    }
    .stInfo {
      background: rgba(75,136,255,0.08) !important;
      border: 1px solid rgba(75,136,255,0.22) !important;
      border-radius: 12px !important;
    }
    .stError {
      background: rgba(239,68,68,0.1) !important;
      border: 1px solid rgba(239,68,68,0.22) !important;
      border-radius: 12px !important;
    }

    /* ── Expanders ───────────────────────── */
    .streamlit-expanderHeader {
      background: rgba(255,255,255,0.03) !important;
      border: 1px solid var(--border-color) !important;
      border-radius: 10px !important;
      color: var(--text-primary) !important;
      font-family: 'Outfit', sans-serif !important;
      transition: background 0.2s ease !important;
    }
    .streamlit-expanderHeader:hover {
      background: rgba(75,136,255,0.08) !important;
    }
    .streamlit-expanderContent {
      border: 1px solid var(--border-color) !important;
      border-top: none !important;
      border-radius: 0 0 10px 10px !important;
      background: rgba(255,255,255,0.02) !important;
    }

    /* ── Slider ──────────────────────────── */
    [data-testid="stSlider"] div[role="slider"] {
      background: var(--accent-blue) !important;
      box-shadow: 0 0 10px rgba(75,136,255,0.5) !important;
    }
    [data-testid="stSlider"] div[data-baseweb="slider"] > div > div {
      background: linear-gradient(90deg, #4B88FF, #00d4ff) !important;
    }

    /* ── Dataframes ──────────────────────── */
    .stDataFrame {
      border: 1px solid var(--border-color) !important;
      border-radius: 14px !important;
      overflow: hidden !important;
    }
    .stDataFrame thead th {
      background: rgba(75,136,255,0.12) !important;
      color: var(--text-primary) !important;
      font-family: 'Outfit', sans-serif !important;
    }
    .stDataFrame tbody td {
      background: rgba(0,0,0,0.2) !important;
      color: var(--text-primary) !important;
    }
    .stDataFrame tbody tr:hover td {
      background: rgba(75,136,255,0.08) !important;
    }

    /* ── Dividers ────────────────────────── */
    hr {
      border: none !important;
      border-top: 1px solid var(--border-color) !important;
      margin: 18px 0 !important;
    }

    /* ── Caption / secondary text ────────── */
    .stCaption, small {
      color: var(--text-secondary) !important;
    }

    /* ── Spinner ─────────────────────────── */
    .stSpinner > div {
      border-top-color: var(--accent-blue) !important;
    }

    /* ── Toggle ──────────────────────────── */
    [data-testid="stToggle"] span {
      background-color: rgba(255,255,255,0.15) !important;
    }

    /* ── Entrance animation ──────────────── */
    @keyframes fadeSlideUp {
      from { opacity: 0; transform: translateY(18px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .stTabs [data-baseweb="tab-panel"] > div {
      animation: fadeSlideUp 0.4s ease forwards;
    }

    /* ── Plotly chart bg ─────────────────── */
    .js-plotly-plot .plotly {
      background: transparent !important;
    }
    .js-plotly-plot .bg {
      fill: transparent !important;
    }

    /* ── Custom Scrollbar ────────────────── */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #050a1a; }
    ::-webkit-scrollbar-thumb { background: rgba(75,136,255,0.35); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(75,136,255,0.6); }

    /* ── Section heading accent ──────────── */
    .section-title {
      font-family: 'Outfit', sans-serif;
      font-size: 1.55rem;
      font-weight: 700;
      background: linear-gradient(135deg, #ffffff 40%, #4B88FF 80%, #00d4ff 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin-bottom: 4px;
    }

    /* ── Badge chips ─────────────────────── */
    .badge-live {
      background: linear-gradient(135deg, rgba(16,185,129,0.25), rgba(0,212,255,0.15));
      border: 1px solid rgba(16,185,129,0.4);
      color: #6ee7b7;
      padding: 3px 10px;
      border-radius: 20px;
      font-size: 0.72rem;
      font-family: 'Outfit', sans-serif;
      font-weight: 600;
      letter-spacing: 0.5px;
    }
    .badge-local {
      background: rgba(245,158,11,0.18);
      border: 1px solid rgba(245,158,11,0.35);
      color: #fbbf24;
      padding: 3px 10px;
      border-radius: 20px;
      font-size: 0.72rem;
      font-family: 'Outfit', sans-serif;
      font-weight: 600;
      letter-spacing: 0.5px;
    }
    </style>
    """, unsafe_allow_html=True)


# ── 3D Globe Hero ─────────────────────────────────────────────────
GLOBE_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body {
  width: 100%; height: 100%;
  background: radial-gradient(ellipse at 20% 60%, #0d1b3e 0%, #050a1a 55%, #020710 100%);
  overflow: hidden;
  font-family: 'Outfit', 'Segoe UI', sans-serif;
}
canvas { display: block; position: absolute; top: 0; left: 0; }
#overlay {
  position: absolute; top: 0; left: 0; right: 0; bottom: 0;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  pointer-events: none;
  z-index: 10;
}
.hero-title {
  font-size: clamp(2rem, 5vw, 3.8rem);
  font-weight: 900;
  text-align: center;
  background: linear-gradient(135deg, #ffffff 20%, #6faeff 55%, #00d4ff 90%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: -1.5px;
  line-height: 1.1;
  opacity: 0;
  animation: fadeUp 1.0s 0.3s ease forwards;
  text-shadow: none;
}
.hero-sub {
  font-size: clamp(0.85rem, 2vw, 1.1rem);
  color: rgba(180, 210, 255, 0.72);
  margin-top: 14px;
  text-align: center;
  letter-spacing: 0.4px;
  opacity: 0;
  animation: fadeUp 1.0s 0.6s ease forwards;
}
.badge-row {
  display: flex; flex-wrap: wrap; gap: 10px;
  justify-content: center;
  margin-top: 22px;
  opacity: 0;
  animation: fadeUp 1.0s 0.9s ease forwards;
}
.badge {
  background: rgba(75,136,255,0.14);
  border: 1px solid rgba(75,136,255,0.35);
  border-radius: 22px;
  padding: 6px 16px;
  color: #93c5fd;
  font-size: 0.78rem;
  font-weight: 600;
  letter-spacing: 0.4px;
  backdrop-filter: blur(10px);
  transition: all 0.25s ease;
}
.scroll-hint {
  position: absolute;
  bottom: 20px;
  display: flex; flex-direction: column; align-items: center;
  color: rgba(255,255,255,0.3);
  font-size: 0.72rem;
  letter-spacing: 1px;
  opacity: 0;
  animation: fadeUp 1s 1.5s ease forwards;
}
.scroll-arrow {
  width: 20px; height: 20px;
  border-right: 2px solid rgba(75,136,255,0.5);
  border-bottom: 2px solid rgba(75,136,255,0.5);
  transform: rotate(45deg);
  margin-top: 6px;
  animation: bounce 2s infinite;
}
@keyframes bounce {
  0%, 100% { transform: rotate(45deg) translateY(0); }
  50% { transform: rotate(45deg) translateY(5px); }
}
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(28px); }
  to { opacity: 1; transform: translateY(0); }
}
/* Floating ambient orbs */
.orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(70px);
  pointer-events: none;
  opacity: 0.18;
  animation: orbFloat 12s ease-in-out infinite;
}
.orb1 { width: 350px; height: 350px; background: #3b5fc0; top: -80px; left: -100px; animation-delay: 0s; }
.orb2 { width: 280px; height: 280px; background: #00d4ff; bottom: -60px; right: -80px; animation-delay: -4s; }
.orb3 { width: 200px; height: 200px; background: #6b21a8; top: 40%; left: 10%; animation-delay: -8s; }
@keyframes orbFloat {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(30px, -20px) scale(1.08); }
  66% { transform: translate(-20px, 15px) scale(0.95); }
}
</style>
</head>
<body>
<div class="orb orb1"></div>
<div class="orb orb2"></div>
<div class="orb orb3"></div>
<canvas id="c"></canvas>
<div id="overlay">
  <h1 class="hero-title">🌍 AI Travel Planner</h1>
  <p class="hero-sub">Discover the world with intelligent AI planning &amp; live data</p>
  <div class="badge-row">
    <span class="badge">✈️ Live Flights</span>
    <span class="badge">🏨 Live Hotels</span>
    <span class="badge">🤖 AI Itinerary</span>
    <span class="badge">🌐 19 Languages</span>
    <span class="badge">💱 9 Currencies</span>
  </div>
</div>
<div class="scroll-hint">
  SCROLL DOWN
  <div class="scroll-arrow"></div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const W = window.innerWidth, H = window.innerHeight;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(48, W / H, 0.1, 1000);
camera.position.set(0, 0, 3.0);

const renderer = new THREE.WebGLRenderer({
  canvas: document.getElementById('c'),
  antialias: true, alpha: true
});
renderer.setSize(W, H);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setClearColor(0x000000, 0);

// ── Stars ──────────────────────────────────────────────────────
const starGeo = new THREE.BufferGeometry();
const N = 8000;
const starPos = new Float32Array(N * 3);
const starColors = new Float32Array(N * 3);
for (let i = 0; i < N; i++) {
  const r = 12 + Math.random() * 8;
  const theta = Math.random() * Math.PI * 2;
  const phi = Math.acos(2 * Math.random() - 1);
  starPos[i*3]   = r * Math.sin(phi) * Math.cos(theta);
  starPos[i*3+1] = r * Math.sin(phi) * Math.sin(theta);
  starPos[i*3+2] = r * Math.cos(phi);
  const brightness = 0.5 + Math.random() * 0.5;
  const hue = Math.random();
  if (hue < 0.7) { starColors[i*3]=brightness; starColors[i*3+1]=brightness; starColors[i*3+2]=brightness; }
  else if (hue < 0.85) { starColors[i*3]=brightness*0.7; starColors[i*3+1]=brightness*0.85; starColors[i*3+2]=brightness; }
  else { starColors[i*3]=brightness; starColors[i*3+1]=brightness*0.8; starColors[i*3+2]=brightness*0.6; }
}
starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
starGeo.setAttribute('color', new THREE.BufferAttribute(starColors, 3));
const starMat = new THREE.PointsMaterial({ size: 0.03, vertexColors: true, transparent: true, opacity: 0.85 });
scene.add(new THREE.Points(starGeo, starMat));

// ── Globe body ─────────────────────────────────────────────────
const globeGroup = new THREE.Group();
scene.add(globeGroup);

const bodyGeo = new THREE.SphereGeometry(1, 72, 72);
const bodyMat = new THREE.MeshPhongMaterial({
  color: 0x07153a,
  emissive: 0x030c24,
  specular: 0x4B88FF,
  shininess: 40
});
const globe = new THREE.Mesh(bodyGeo, bodyMat);
globeGroup.add(globe);

// Grid lines
const gridGeo = new THREE.SphereGeometry(1.004, 32, 32);
const gridMat = new THREE.MeshBasicMaterial({ color: 0x1a4aaa, wireframe: true, transparent: true, opacity: 0.13 });
globeGroup.add(new THREE.Mesh(gridGeo, gridMat));

// Outer atmosphere
const atm1Geo = new THREE.SphereGeometry(1.22, 64, 64);
const atm1Mat = new THREE.MeshBasicMaterial({ color: 0x4B88FF, transparent: true, opacity: 0.055, side: THREE.BackSide });
const atm1 = new THREE.Mesh(atm1Geo, atm1Mat);
globeGroup.add(atm1);

// Inner rim glow
const atm2Geo = new THREE.SphereGeometry(1.06, 64, 64);
const atm2Mat = new THREE.MeshBasicMaterial({ color: 0x00d4ff, transparent: true, opacity: 0.03, side: THREE.BackSide });
const atm2 = new THREE.Mesh(atm2Geo, atm2Mat);
globeGroup.add(atm2);

// Lights
scene.add(new THREE.AmbientLight(0x4466aa, 0.55));
const sun = new THREE.DirectionalLight(0xaaccff, 2.0);
sun.position.set(5, 3, 5);
scene.add(sun);
const fill = new THREE.DirectionalLight(0x002288, 0.5);
fill.position.set(-5, -3, -2);
scene.add(fill);

// ── Helper: lat/lon → 3D unit vector ──────────────────────────
function ll(lat, lon, r) {
  const phi = (90 - lat) * Math.PI / 180;
  const theta = (lon + 180) * Math.PI / 180;
  return new THREE.Vector3(
    -r * Math.sin(phi) * Math.cos(theta),
    r * Math.cos(phi),
    r * Math.sin(phi) * Math.sin(theta)
  );
}

// ── Cities ─────────────────────────────────────────────────────
const CITIES = [
  { lat: 35.69, lon: 139.69 },  // Tokyo
  { lat: 48.85, lon: 2.35 },    // Paris
  { lat: 40.71, lon: -74.01 },  // New York
  { lat: 51.51, lon: -0.13 },   // London
  { lat: -8.34, lon: 115.09 },  // Bali
  { lat: 41.89, lon: 12.49 },   // Rome
  { lat: 25.20, lon: 55.27 },   // Dubai
  { lat: 1.35,  lon: 103.82 },  // Singapore
  { lat: -33.87, lon: 151.21 }, // Sydney
  { lat: 30.04, lon: 31.24 },   // Cairo
  { lat: 19.07, lon: 72.87 },   // Mumbai
  { lat: 41.01, lon: 28.95 },   // Istanbul
];

CITIES.forEach(c => {
  const pos = ll(c.lat, c.lon, 1.015);
  // Green dot
  const dg = new THREE.SphereGeometry(0.016, 10, 10);
  const dm = new THREE.MeshBasicMaterial({ color: 0x00ff88 });
  const dot = new THREE.Mesh(dg, dm);
  dot.position.copy(pos);
  globeGroup.add(dot);
  // Glowing ring
  const rg = new THREE.RingGeometry(0.024, 0.038, 18);
  const rm = new THREE.MeshBasicMaterial({ color: 0x00ff88, transparent: true, opacity: 0.35, side: THREE.DoubleSide });
  const ring = new THREE.Mesh(rg, rm);
  ring.position.copy(pos);
  ring.lookAt(new THREE.Vector3(0, 0, 0));
  globeGroup.add(ring);
});

// ── Flight arcs ────────────────────────────────────────────────
const ARC_PAIRS = [[0,1],[2,3],[4,5],[6,7],[8,9],[10,11],[1,3],[0,4],[2,6],[5,8],[7,10],[3,9]];
const arcData = [];

ARC_PAIRS.forEach(([i, j]) => {
  const s = ll(CITIES[i].lat, CITIES[i].lon, 1);
  const e = ll(CITIES[j].lat, CITIES[j].lon, 1);
  const mid = s.clone().add(e).normalize().multiplyScalar(1.45 + Math.random() * 0.15);
  const curve = new THREE.QuadraticBezierCurve3(s, mid, e);
  const pts = curve.getPoints(70);
  const geo = new THREE.BufferGeometry().setFromPoints(pts);
  const arcColor = [0x00d4ff, 0x4B88FF, 0x00ff88, 0xa855f7][Math.floor(Math.random() * 4)];
  const mat = new THREE.LineBasicMaterial({ color: arcColor, transparent: true, opacity: 0 });
  const line = new THREE.Line(geo, mat);
  globeGroup.add(line);

  // Animated dot on arc
  const bdg = new THREE.SphereGeometry(0.014, 8, 8);
  const bdm = new THREE.MeshBasicMaterial({ color: arcColor });
  const bead = new THREE.Mesh(bdg, bdm);
  scene.add(bead);
  bead.visible = false;

  arcData.push({
    line, mat, pts, bead,
    progress: 0,
    speed: 0.007 + Math.random() * 0.006,
    delay: Math.random() * 6,
    color: arcColor
  });
});

// ── Mouse interaction ──────────────────────────────────────────
let mouseX = 0, mouseY = 0;
document.addEventListener('mousemove', e => {
  mouseX = (e.clientX / W - 0.5) * 0.5;
  mouseY = (e.clientY / H - 0.5) * 0.3;
});

// ── Animation loop ─────────────────────────────────────────────
let t = 0;
function animate() {
  requestAnimationFrame(animate);
  t += 0.01;

  // Auto-rotate + gentle mouse tilt
  globeGroup.rotation.y += 0.0018;
  globeGroup.rotation.x += (mouseY * 0.6 - globeGroup.rotation.x) * 0.04;
  globeGroup.rotation.y += (mouseX * 0.4 - (globeGroup.rotation.y - t * 0.0018)) * 0.008;

  // Breathe atmosphere
  atm1.material.opacity = 0.04 + 0.025 * Math.sin(t * 0.7);
  atm2.material.opacity = 0.025 + 0.015 * Math.sin(t * 1.1 + 1);

  // Animate arcs
  arcData.forEach(a => {
    if (t < a.delay) return;
    a.progress = Math.min(1, a.progress + a.speed);
    a.mat.opacity = Math.min(0.6, a.progress * 2.0);
    const idx = Math.min(Math.floor(a.progress * (a.pts.length - 1)), a.pts.length - 1);
    const worldPt = a.pts[idx].clone().applyMatrix4(globeGroup.matrixWorld);
    a.bead.position.copy(worldPt);
    a.bead.visible = a.progress > 0.02 && a.progress < 0.98;
    if (a.progress >= 1) {
      a.progress = 0; a.mat.opacity = 0;
      a.delay = t + 2 + Math.random() * 5;
    }
  });

  renderer.render(scene, camera);
}
animate();

window.addEventListener('resize', () => {
  const w = window.innerWidth, h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
});
</script>
</body>
</html>
"""


# ── 2. Sidebar Configuration ──────────────────────────────────────
def setup_sidebar(ui: Dict[str, str]) -> Dict[str, Any]:
    """Sets up the sidebar with translated UI labels.
    
    Args:
        ui: The translated UI strings dictionary.
        
    Returns:
        A dictionary of all user-selected inputs.
    """
    st.sidebar.image(
        "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=300&q=80",
        width="stretch"
    )

    # ── Language Selector (top of sidebar) ──────────────────────
    all_languages = ["English"] + list(SUPPORTED_LANGUAGES.keys())
    current_lang_idx = (
        all_languages.index(st.session_state.ui_language)
        if st.session_state.ui_language in all_languages else 0
    )
    selected_lang = st.sidebar.selectbox(
        ui.get("ui_language", "🌐 App Language"),
        options=all_languages,
        index=current_lang_idx,
        help="Select a language to translate the entire UI. Requires a Gemini API key for full translation."
    )
    if selected_lang != st.session_state.ui_language:
        st.session_state.ui_language = selected_lang
        # Clear cached UI strings to force re-translation
        for key in list(st.session_state.keys()):
            if key.startswith("ui_strings_") or key.startswith("ui_partial_mymemory_"):
                del st.session_state[key]
        st.rerun()

    # ── Currency Selector ────────────────────────────────────────
    currency_list = list(CURRENCIES.keys())
    current_currency_idx = currency_list.index(st.session_state.currency) if st.session_state.currency in currency_list else 0
    selected_currency = st.sidebar.selectbox(
        ui.get("currency_selector", "💱 Currency"),
        options=currency_list,
        index=current_currency_idx,
        help=ui.get("currency_help", "Select currency for price display."),
        format_func=lambda c: f"{c} ({CURRENCIES[c]})"
    )
    if selected_currency != st.session_state.currency:
        st.session_state.currency = selected_currency
        # Clear all flight and hotel caches when currency changes
        for key in list(st.session_state.keys()):
            if key.startswith("flights_") or key.startswith("live_hotels_"):
                del st.session_state[key]

    st.sidebar.markdown("---")

    # ── Planner Controls ─────────────────────────────────────────
    st.sidebar.title(ui.get("sidebar_title", "✈️ Planner Controls"))
    
    # Destination selector
    predefined_cities = [
        "Tokyo", "Paris", "New York", "London", "Bali", "Rome",
        "Sydney", "Cairo", "Dubai", "Singapore", "Barcelona", "Amsterdam",
        "Istanbul", "Bangkok"
    ]
    
    default_city_idx = 0
    if "load_dest" in st.session_state and st.session_state.load_dest in predefined_cities:
        default_city_idx = predefined_cities.index(st.session_state.load_dest)
        
    dest_selection = st.sidebar.selectbox(
        ui.get("choose_destination", "Choose Destination"),
        options=predefined_cities + [ui.get("custom_destination", "Custom Destination...")],
        index=default_city_idx
    )
    
    custom_label = ui.get("custom_destination", "Custom Destination...")
    if dest_selection == custom_label:
        default_text = st.session_state.get("load_dest", "")
        destination = st.sidebar.text_input(
            ui.get("enter_destination", "Enter Destination City:"),
            value=default_text,
            placeholder="e.g. Kyoto, Barcelona"
        ).strip()
    else:
        destination = dest_selection
        
    st.sidebar.markdown("---")
    
    # ── Budget & Duration ────────────────────────────────────────
    default_budget = float(st.session_state.get("load_budget", 2000.0))
    budget = st.sidebar.number_input(
        ui.get("total_budget", "Total Budget (USD)"),
        min_value=100.0, 
        max_value=100000.0, 
        value=default_budget, 
        step=100.0,
        help=ui.get("budget_help", "Total budget for the entire duration of the trip.")
    )
    
    default_days = int(st.session_state.get("load_days", 5))
    num_days = st.sidebar.slider(
        ui.get("num_days", "Number of Days"),
        min_value=1, max_value=14, value=default_days, step=1
    )
    
    styles_list = ["Budget", "Luxury", "Adventure", "Relaxed", "Family"]
    default_style_idx = 2
    if "load_style" in st.session_state and st.session_state.load_style in styles_list:
        default_style_idx = styles_list.index(st.session_state.load_style)
        
    travel_style = st.sidebar.selectbox(
        ui.get("travel_style", "Travel Style"),
        options=styles_list,
        index=default_style_idx,
        help=ui.get("style_help", "Select a style to customize activities and budget allocations.")
    )

    st.sidebar.markdown("---")

    # ── Travel Dates ─────────────────────────────────────────────
    st.sidebar.subheader(ui.get("travel_dates", "📅 Travel Dates"))
    default_checkin = date.today() + timedelta(days=30)
    default_checkout = default_checkin + timedelta(days=num_days)

    checkin_date = st.sidebar.date_input(
        ui.get("checkin_date", "📅 Check-in Date"),
        value=default_checkin,
        min_value=date.today(),
        help="Check-in date for hotel and flight searches."
    )
    checkout_date = st.sidebar.date_input(
        ui.get("checkout_date", "📅 Check-out Date"),
        value=default_checkout,
        min_value=checkin_date + timedelta(days=1) if checkin_date else date.today() + timedelta(days=1),
        help="Check-out date for hotel searches."
    )

    # ── Flight Origin ────────────────────────────────────────────
    origin_city = st.sidebar.text_input(
        ui.get("departing_from", "🛫 Departing From"),
        value="",
        placeholder="e.g. New York, London, Mumbai",
        help=ui.get("departing_help", "City you are flying from (for flight search).")
    )

    # ── Passengers ───────────────────────────────────────────────
    num_adults = st.sidebar.number_input(
        ui.get("num_adults_sidebar", "👥 Passengers"),
        min_value=1, max_value=9, value=1, step=1,
        help=ui.get("num_adults_help", "Number of adult passengers for flight and hotel search.")
    )
    
    st.sidebar.markdown("---")

    # ── API Keys ─────────────────────────────────────────────────
    st.sidebar.subheader(ui.get("api_keys_section", "🔑 API Keys"))

    import os
    env_key = os.environ.get("GEMINI_API_KEY", "")
    api_key = st.sidebar.text_input(
        ui.get("gemini_api_key", "🔑 Gemini API Key"),
        value=env_key,
        type="password",
        help=ui.get("gemini_key_help", "Optional. Enter your Gemini API key to generate live itineraries and translate the UI.")
    )

    env_rapid_key = os.environ.get("RAPIDAPI_KEY", "")
    rapidapi_key = st.sidebar.text_input(
        ui.get("rapidapi_key", "🔑 RapidAPI Key"),
        value=env_rapid_key,
        type="password",
        help=ui.get("rapidapi_key_help", "Optional. Enter your RapidAPI key to search live hotel and flight data via Sky Scrapper API.")
    )
    
    # ── Generate Button ──────────────────────────────────────────
    if st.sidebar.button(ui.get("update_generate", "🔄 Update / Generate Plan"), type="primary"):
        st.session_state.generated = True
        # Clear triggers
        for trigger_key in ["trigger_flight_search", "trigger_hotel_search"]:
            if trigger_key in st.session_state:
                del st.session_state[trigger_key]
        # Clear loaded trip state
        for load_key in ["load_dest", "load_budget", "load_days", "load_style"]:
            if load_key in st.session_state:
                del st.session_state[load_key]
        st.rerun()
        
    st.sidebar.markdown("---")
    
    # ── Saved Trips Section ──────────────────────────────────────
    render_saved_trips_sidebar(ui)
    
    st.sidebar.caption(ui.get("made_with", "Made with ❤️ by Antigravity AI | v3.1"))
    
    return {
        "destination": destination,
        "budget": budget,
        "num_days": num_days,
        "travel_style": travel_style,
        "api_key": api_key,
        "rapidapi_key": rapidapi_key,
        "checkin_date": checkin_date.strftime("%Y-%m-%d") if checkin_date else "",
        "checkout_date": checkout_date.strftime("%Y-%m-%d") if checkout_date else "",
        "origin_city": origin_city.strip(),
        "num_adults": int(num_adults),
        "currency": st.session_state.currency,
    }


def render_saved_trips_sidebar(ui: Dict[str, str]):
    """Renders the saved trips logs in the sidebar, using translated labels."""
    st.sidebar.subheader(ui.get("saved_trips", "❤️ Saved Trips Favorites"))
    
    saved_trips = get_saved_trips()
    
    if not saved_trips:
        st.sidebar.info(ui.get("no_saved", "No saved plans yet. Generate a trip and click 'Save Trip' to store it here."))
        return
        
    for trip in saved_trips:
        with st.sidebar.container(border=True):
            st.markdown(f"**{trip['destination']}**")
            st.markdown(f"💰 {format_currency(trip['budget'])} | 📅 {trip['num_days']} {ui.get('days', 'Days')} | `{trip['travel_style']}`")
            
            col_load, col_del = st.columns(2)
            with col_load:
                if st.button(ui.get("load", "📂 Load"), key=f"load_{trip['id']}", use_container_width=True):
                    st.session_state.load_dest = trip["destination"]
                    st.session_state.load_budget = trip["budget"]
                    st.session_state.load_days = trip["num_days"]
                    st.session_state.load_style = trip["travel_style"]
                    st.session_state.generated = True
                    st.rerun()
            with col_del:
                if st.button(ui.get("delete", "🗑️ Delete"), key=f"del_{trip['id']}", use_container_width=True):
                    if delete_saved_trip(trip["id"]):
                        st.toast(ui.get("trip_deleted", "Trip deleted! 🗑️"))
                        st.rerun()


# ── 3. Content Renderers ──────────────────────────────────────────

def render_translation_status_banner(language: str, api_key: str, ui: Dict[str, str]):
    """Shows a banner about the current translation mode."""
    if language == "English":
        return
    if api_key and api_key.strip():
        st.success(ui.get("translation_full", "🌐 Full UI translation active via Gemini AI."))
    else:
        st.info(ui.get("translation_partial", "🌐 Partial translation active (major labels only). Add a Gemini API key for full UI translation."))


def render_hero_section(ui: Dict[str, str]):
    """Renders the 3D globe landing hero section."""
    # ── 3D Globe (Three.js) ─────────────────────────────────────
    components.html(GLOBE_HTML, height=560, scrolling=False)

    st.markdown("<div style='height: 12px'></div>", unsafe_allow_html=True)

    # ── Features grid ────────────────────────────────────────────
    st.markdown(
        """
        <div style='
          background: linear-gradient(135deg, rgba(75,136,255,0.06), rgba(0,212,255,0.03));
          border: 1px solid rgba(75,136,255,0.18);
          border-radius: 24px;
          padding: 32px 36px;
          backdrop-filter: blur(14px);
          margin-bottom: 8px;
        '>
          <h2 style='
            font-family: Outfit, sans-serif;
            font-size: 1.25rem;
            font-weight: 700;
            letter-spacing: 0.5px;
            color: #93c5fd;
            text-transform: uppercase;
            margin-bottom: 20px;
          '>✨ What's Included</h2>
          <div style='display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px;'>
        """,
        unsafe_allow_html=True
    )

    features = [
        ("⛅", "Live Weather", "Real-time forecasts & packing tips"),
        ("🏨", "Live Hotels", "RapidAPI-powered hotel search"),
        ("✈️", "Live Flights", "Real-time prices via Sky Scrapper"),
        ("📊", "Budget Planner", "Detailed allocation & pie charts"),
        ("📅", "AI Itinerary", "Gemini-crafted day-by-day plans"),
        ("🗺️", "Interactive Map", "GPS-resolved destination maps"),
        ("💾", "Saved Trips", "SQLite-backed favorites storage"),
        ("🌐", "19 Languages", "Full Gemini + MyMemory translation"),
    ]
    feature_html = ""
    for icon, title, desc in features:
        feature_html += f"""
        <div style='
          background: rgba(255,255,255,0.04);
          border: 1px solid rgba(75,136,255,0.14);
          border-radius: 14px;
          padding: 16px 18px;
          transition: all 0.25s ease;
        '>
          <div style='font-size: 1.6rem; margin-bottom: 6px;'>{icon}</div>
          <div style='font-family: Outfit, sans-serif; font-weight: 700; color: #e8f0ff; font-size: 0.95rem;'>{title}</div>
          <div style='color: #7a9cc7; font-size: 0.78rem; margin-top: 3px;'>{desc}</div>
        </div>
        """
    st.markdown(feature_html + "</div></div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 12px'></div>", unsafe_allow_html=True)

    # ── Generate button ───────────────────────────────────────────
    col_btn, col_info = st.columns([1, 2])
    with col_btn:
        if st.button(ui["generate_now"], type="primary", use_container_width=True):
            st.session_state.generated = True
            st.rerun()
    with col_info:
        st.markdown(
            """
            <div style='padding: 10px 0; color: #7a9cc7; font-size: 0.82rem; line-height: 1.6;'>
              🔑 No API key required to start — add Gemini &amp; RapidAPI keys in the sidebar to unlock live data.
            </div>
            """,
            unsafe_allow_html=True
        )


def render_weather(destination: str, ui: Dict[str, str]):
    """Fetches and displays current weather for the destination."""
    with st.spinner(ui["fetching_weather"]):
        weather = get_current_weather(destination)
        
    if weather["success"]:
        with st.container(border=True):
            col_icon, col_details = st.columns([1, 6])
            with col_icon:
                st.markdown(f"<h1 style='text-align: center; font-size: 3.5rem; margin: 0;'>{weather['emoji']}</h1>", unsafe_allow_html=True)
            with col_details:
                st.markdown(f"### {ui['current_weather'].format(city=destination.title())}")
                col_t, col_w, col_c = st.columns(3)
                col_t.metric(ui["temperature"], f"{weather['temperature']}°C")
                col_w.metric(ui["wind_speed"], f"{weather['windspeed']} km/h")
                col_c.metric(ui["conditions"], weather['description'])
    else:
        st.warning(f"⛅ Weather API Note: {weather['error_message']} Displaying default climate guide.")
        with st.container(border=True):
            col_icon, col_details = st.columns([1, 6])
            with col_icon:
                st.markdown("<h1 style='text-align: center; font-size: 3.5rem; margin: 0;'>🌡️</h1>", unsafe_allow_html=True)
            with col_details:
                st.markdown(f"### {ui['seasonal_guide'].format(city=destination.title())}")
                st.write(
                    "Unable to fetch live telemetry. Typically, temperatures range between "
                    "**18°C and 25°C** at this destination. We recommend packing light layers."
                )


def render_itinerary_tab(itinerary: List[Dict[str, Any]], travel_style: str, ui: Dict[str, str]):
    """Renders day-wise itinerary in a sleek timeline interface."""
    st.markdown(f"### {ui['itinerary_title']}")
    st.write(ui["itinerary_desc"].format(style=travel_style))
    
    for day in itinerary:
        with st.expander(f"📍 Day {day['day_number']}: {day['title']}", expanded=(day['day_number'] == 1)):
            st.markdown(f"#### 📅 Timeline Overview")
            
            timeline_items = [
                ("🌅 08:30 AM", "Morning Preparation", day['morning']),
                ("🍔 01:00 PM", "Lunch break", "Enjoy a localized dining spot suited for your budget and style."),
                ("☀️ 02:30 PM", "Afternoon activity", day['afternoon']),
                ("☕ 05:30 PM", "Afternoon rest", "Stop for local coffee, tea, or snack and recharge."),
                ("🌙 07:30 PM", "Evening activity", day['evening'])
            ]
            
            for idx, (time_tag, act_title, act_desc) in enumerate(timeline_items):
                with st.container(border=True):
                    col_time, col_act = st.columns([1, 4])
                    with col_time:
                        st.markdown(f"**{time_tag}**")
                    with col_act:
                        st.markdown(f"**{act_title}**")
                        st.write(act_desc)
                
                if idx < len(timeline_items) - 1:
                    st.markdown("<p style='text-align: center; font-size: 1.2rem; color: #4B88FF; margin: -5px 0 -5px 0;'>↓</p>", unsafe_allow_html=True)
            
            if day.get("style_tip"):
                st.markdown("<br>", unsafe_allow_html=True)
                st.info(day['style_tip'])


def render_hotels_tab(
    hotels: List[Dict[str, Any]], 
    daily_accommodation_budget: float, 
    destination: str,
    ui: Dict[str, str],
    rapidapi_key: str = "",
    checkin_date: str = "",
    checkout_date: str = "",
    num_adults: int = 1,
    num_rooms: int = 1,
    currency: str = "USD",
):
    """Displays hotel recommendations with filtering, sorting, and live search."""
    st.markdown(f"### {ui['hotels_title']}")
    st.write(ui["hotels_budget_desc"].format(price=format_currency(daily_accommodation_budget)))

    # ── Check-in / Check-out summary ────────────────────────────
    if checkin_date and checkout_date:
        c1, c2, c3 = st.columns(3)
        c1.metric(ui.get("hotel_checkin", "Check-in"), checkin_date)
        c2.metric(ui.get("hotel_checkout", "Check-out"), checkout_date)
        c3.metric(ui.get("hotel_guests", "Guests"), f"{num_adults} adult(s), {num_rooms} room(s)")

    st.markdown("---")

    # ── Live search section ───────────────────────────────────────
    if not rapidapi_key:
        st.info(
            f"{ui.get('rapidapi_needed', '💡 Enter a RapidAPI key in the sidebar to enable live hotel & flight search.')} "
            f"[{ui.get('signup_rapidapi', '🔗 Get a free RapidAPI key')}](https://rapidapi.com/DataCrawler/api/sky-scrapper)"
        )
    elif checkin_date and checkout_date:
        if not st.session_state.get("trigger_hotel_search"):
            if st.button(ui["search_live_hotels"], type="primary", use_container_width=True):
                st.session_state["trigger_hotel_search"] = True
                st.rerun()
    
    if not hotels:
        st.warning(
            f"ℹ️ {ui['no_hotels']}\n\n"
            f"{ui['hotels_coverage']} "
            f"For other cities, please search on [Booking.com](https://www.booking.com) or [Airbnb](https://www.airbnb.com) "
            f"for options under **{format_currency(daily_accommodation_budget)}/night**."
        )
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            dest_query = destination.replace(' ', '+') if destination else 'hotels'
            st.link_button("🌐 Search Booking.com", f"https://www.booking.com/search.html?ss={dest_query}", use_container_width=True)
        with col_b:
            st.link_button("🏠 Search Airbnb", "https://www.airbnb.com", use_container_width=True)
        with col_c:
            st.link_button("✈️ Search Agoda", "https://www.agoda.com", use_container_width=True)
        return

    # ── Filter & Sort Controls ───────────────────────────────────
    ctrl_col1, ctrl_col2 = st.columns(2)
    with ctrl_col1:
        sort_options = [
            ui.get("sort_rating", "Rating ↓ (Best rated first)"),
            ui.get("sort_price_asc", "Price ↑ (Cheapest first)"),
            ui.get("sort_price_desc", "Price ↓ (Most expensive first)"),
        ]
        sort_choice = st.selectbox(ui.get("sort_by", "Sort by"), sort_options, key="hotel_sort")
    with ctrl_col2:
        star_options = [
            ui.get("filter_all_stars", "All"),
            "3★+", "4★+", "5★"
        ]
        star_filter = st.selectbox(ui.get("filter_stars", "Minimum Stars"), star_options, key="hotel_stars")

    # Apply filter
    filtered_hotels = hotels[:]
    if star_filter == "3★+":
        filtered_hotels = [h for h in filtered_hotels if h.get("rating", 0) >= 3.0]
    elif star_filter == "4★+":
        filtered_hotels = [h for h in filtered_hotels if h.get("rating", 0) >= 4.0]
    elif star_filter == "5★":
        filtered_hotels = [h for h in filtered_hotels if h.get("rating", 0) >= 4.5]

    # Apply sort
    sort_label = sort_choice
    if sort_label == ui.get("sort_price_asc", "Price ↑ (Cheapest first)"):
        filtered_hotels.sort(key=lambda h: h.get("price_per_night", 0))
    elif sort_label == ui.get("sort_price_desc", "Price ↓ (Most expensive first)"):
        filtered_hotels.sort(key=lambda h: h.get("price_per_night", 0), reverse=True)
    else:
        filtered_hotels.sort(key=lambda h: h.get("rating", 0), reverse=True)

    st.success(ui["hotels_found"].format(count=len(filtered_hotels)))
    st.markdown("")
        
    for hotel in filtered_hotels:
        is_warn = hotel.get("over_budget_warning", False)
        is_live = hotel.get("is_live", False)
        
        with st.container(border=True):
            col_thumb, col_info, col_price = st.columns([1.5, 3.5, 1.5])
            
            with col_thumb:
                if is_live and hotel.get("image_url"):
                    st.image(hotel["image_url"], width="stretch")
                else:
                    thumb_url = get_hotel_thumbnail(hotel['price_per_night'])
                    st.image(thumb_url, width="stretch")
                
            with col_info:
                st.markdown(f"#### {hotel['hotel_name']}")
                stars = "⭐" * int(round(hotel["rating"]))
                st.markdown(f"{stars} **{hotel['rating']} / 5.0**")
                st.markdown(f"📍 {hotel['city']}")
                if is_live:
                    st.markdown(
                        f"<span style='background: #10b981; color: white; padding: 2px 8px; border-radius: 8px; font-size: 0.75rem;'>{ui['live_badge']}</span>",
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f"<span style='background: #f59e0b; color: white; padding: 2px 8px; border-radius: 8px; font-size: 0.75rem;'>{ui['local_badge']}</span>",
                        unsafe_allow_html=True
                    )
                
            with col_price:
                price_display = format_currency(hotel['price_per_night']) if hotel['price_per_night'] > 0 else "Price N/A"
                st.markdown(f"<h3 style='text-align: right; margin: 0;'>{price_display}</h3>", unsafe_allow_html=True)
                st.markdown(f"<p style='text-align: right; color: gray; margin: 0; font-size: 0.8rem;'>{ui['per_night']}</p>", unsafe_allow_html=True)
                
            if is_warn:
                st.warning(ui["budget_advisory"].format(price=format_currency(daily_accommodation_budget)))
                
            with st.expander(ui["view_details"]):
                st.write(hotel['description'])
                styles = str(hotel.get("style_match", "All")).split(";")
                tags = " ".join([f"`{s.strip()}`" for s in styles])
                st.markdown(f"**{ui['relevance_tags']}**: {tags}")


def render_flights_tab(
    origin_city: str,
    destination: str,
    departure_date: str,
    checkout_date: str,
    rapidapi_key: str,
    ui: Dict[str, str],
    num_adults: int = 1,
    currency: str = "USD",
):
    """Renders the live flight search tab with cabin class, round-trip, and sort."""
    st.markdown(f"### {ui['flights_title']}")
    st.write(ui["flights_desc"])
    st.markdown("---")

    # ── No API key notice ────────────────────────────────────────
    if not rapidapi_key:
        st.info(
            f"{ui.get('rapidapi_needed', '💡 Enter a RapidAPI key in the sidebar to enable live hotel & flight search.')} "
            f"[{ui.get('signup_rapidapi', '🔗 Get a free RapidAPI key')}](https://rapidapi.com/DataCrawler/api/sky-scrapper)"
        )
        return

    if not origin_city:
        st.info(ui["set_origin"])
        return

    # ── Flight Search Options ─────────────────────────────────────
    opt_col1, opt_col2, opt_col3 = st.columns(3)

    with opt_col1:
        cabin_options = {
            ui.get("cabin_economy", "Economy"): "economy",
            ui.get("cabin_premium", "Premium Economy"): "premium_economy",
            ui.get("cabin_business", "Business"): "business",
            ui.get("cabin_first", "First Class"): "first",
        }
        cabin_label = st.selectbox(
            ui.get("cabin_class", "Cabin Class"),
            options=list(cabin_options.keys()),
            key="cabin_class_select"
        )
        cabin_class = cabin_options[cabin_label]

    with opt_col2:
        passengers = st.number_input(
            ui.get("num_passengers", "Passengers"),
            min_value=1, max_value=9,
            value=num_adults, step=1,
            key="flight_passengers"
        )

    with opt_col3:
        is_round_trip = st.toggle(
            ui.get("return_trip", "Round Trip"),
            value=False,
            key="flight_round_trip"
        )

    # ── Return date (if round-trip) ───────────────────────────────
    return_date = ""
    if is_round_trip:
        default_return = date.today() + timedelta(days=37)
        if checkout_date:
            try:
                default_return = date.fromisoformat(checkout_date)
            except ValueError:
                pass
        ret_dt = st.date_input(
            ui.get("return_date", "📅 Return Date"),
            value=default_return,
            min_value=date.fromisoformat(departure_date) + timedelta(days=1) if departure_date else date.today() + timedelta(days=1),
            key="return_date_picker"
        )
        return_date = ret_dt.strftime("%Y-%m-%d") if ret_dt else ""

    # ── Route Info Summary ────────────────────────────────────────
    st.markdown("---")
    info_c1, info_c2, info_c3, info_c4 = st.columns(4)
    with info_c1:
        st.metric(ui["flight_from"], origin_city.title())
    with info_c2:
        st.metric(ui["flight_to"], destination.title())
    with info_c3:
        st.metric(ui["flight_departure"], departure_date)
    with info_c4:
        trip_type = ui.get("return_trip", "Round Trip") if is_round_trip else ui.get("one_way", "One Way")
        st.metric("Type", trip_type)

    st.markdown("---")

    # ── Search Button ─────────────────────────────────────────────
    if st.button(ui["search_flights"], type="primary", use_container_width=True):
        # Clear cache for new search parameters
        cache_key = f"flights_{origin_city}_{destination}_{departure_date}_{passengers}_{cabin_class}_{return_date}_{currency}"
        if cache_key in st.session_state:
            del st.session_state[cache_key]
        st.session_state["trigger_flight_search"] = True
        st.session_state["flight_search_params"] = {
            "cabin_class": cabin_class,
            "passengers": int(passengers),
            "return_date": return_date,
            "is_round_trip": is_round_trip,
        }
        st.rerun()

    if st.session_state.get("trigger_flight_search"):
        saved_params = st.session_state.get("flight_search_params", {})
        search_cabin = saved_params.get("cabin_class", cabin_class)
        search_passengers = saved_params.get("passengers", int(passengers))
        search_return = saved_params.get("return_date", return_date)
        search_round_trip = saved_params.get("is_round_trip", is_round_trip)

        with st.spinner("Searching flights..."):
            result = search_flights(
                origin_city=origin_city,
                destination_city=destination,
                departure_date=departure_date,
                adults=search_passengers,
                cabin_class=search_cabin,
                api_key=rapidapi_key,
                return_date=search_return,
                currency=currency,
            )

        if result["success"]:
            flights = result["flights"]
            origin_name = result.get("origin_name", origin_city)
            dest_name = result.get("destination_name", destination)

            # ── Sort flights ──────────────────────────────────────
            sort_flight_options = [
                ui.get("sort_flight_price", "Price (Lowest first)"),
                ui.get("sort_flight_duration", "Duration (Shortest first)"),
                ui.get("sort_flight_stops", "Stops (Fewest first)"),
            ]
            sort_flight = st.selectbox(
                ui.get("sort_flights", "Sort flights by"),
                sort_flight_options, key="flight_sort"
            )
            if sort_flight == ui.get("sort_flight_duration", "Duration (Shortest first)"):
                flights = sorted(flights, key=lambda f: f["duration_minutes"])
            elif sort_flight == ui.get("sort_flight_stops", "Stops (Fewest first)"):
                flights = sorted(flights, key=lambda f: f["stops"])
            else:
                flights = sorted(flights, key=lambda f: f["price"])

            currency_symbol = CURRENCIES.get(currency, "$")
            st.success(f"✅ Found **{len(flights)}** flight(s) · Route: **{origin_name}** → **{dest_name}**")

            for flight in flights:
                with st.container(border=True):
                    col_airline, col_route, col_details, col_price = st.columns([2, 2.5, 2, 1.5])

                    with col_airline:
                        if flight.get("logo_url"):
                            st.image(flight["logo_url"], width=50)
                        else:
                            st.markdown("✈️")
                        st.markdown(f"**{flight['airline']}**")

                    with col_route:
                        # Outbound
                        st.markdown(
                            f"**{flight['origin_airport']}** → **{flight['destination_airport']}**"
                        )
                        st.caption(
                            f"{ui.get('outbound_leg','Outbound')}: {flight['departure_time']} — {flight['arrival_time']}"
                        )
                        # Return leg (if round trip)
                        if search_round_trip and flight.get("return_origin"):
                            st.markdown(
                                f"**{flight['return_origin']}** → **{flight['return_destination']}**"
                            )
                            st.caption(
                                f"{ui.get('return_leg','Return')}: {flight['return_departure_time']} — {flight['return_arrival_time']}"
                            )

                    with col_details:
                        st.markdown(f"⏱️ {flight['duration_text']}")
                        stops_color = "#10b981" if flight["stops"] == 0 else "#f59e0b"
                        st.markdown(
                            f"<span style='background: {stops_color}; color: white; padding: 2px 8px; "
                            f"border-radius: 8px; font-size: 0.75rem;'>{flight['stops_text']}</span>",
                            unsafe_allow_html=True
                        )
                        if search_round_trip and flight.get("return_duration_text"):
                            st.caption(f"Return: {flight['return_duration_text']} · {flight['return_stops_text']}")

                    with col_price:
                        st.markdown(
                            f"<h3 style='text-align: right; margin: 0; color: #4B88FF;'>"
                            f"{flight['price_formatted']}</h3>",
                            unsafe_allow_html=True
                        )
                        st.markdown(
                            "<p style='text-align: right; color: gray; margin: 0; font-size: 0.75rem;'>per person</p>",
                            unsafe_allow_html=True
                        )
                        # Total cost for multiple passengers
                        if search_passengers > 1:
                            total_price = flight["price"] * search_passengers
                            st.markdown(
                                f"<p style='text-align: right; color: #10b981; margin: 0; font-size: 0.8rem;'>"
                                f"{ui.get('total_cost','Total ({n} pax)').format(n=search_passengers)}: "
                                f"{currency_symbol}{total_price:,.0f}</p>",
                                unsafe_allow_html=True
                            )
        else:
            if result["error"]:
                st.warning(f"⚠️ {result['error']}")
            else:
                st.info(ui["no_flights"])


def render_budget_tab(budget_data: Dict[str, Any], total_budget: float, num_days: int, ui: Dict[str, str]):
    """Renders charts and breakdown analyses of the trip budget."""
    st.markdown(f"### {ui['budget_title']}")
    
    breakdown = budget_data["breakdown"]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label=ui["total_trip_budget"], value=format_currency(total_budget))
    with col2:
        st.metric(label=ui["lodging_target"], value=format_currency(budget_data["max_hotel_price_per_night"]))
    with col3:
        st.metric(label=ui["daily_allowance"], value=format_currency(budget_data["daily_allowance"]))
        
    st.markdown("---")
    
    st.markdown(f"#### {ui['budget_share']}")
    for category, amt in breakdown.items():
        percentage = (amt / total_budget) * 100
        ratio = amt / total_budget
        st.write(f"**{category}** ({percentage:.1f}%) — {format_currency(amt)}")
        st.progress(ratio)
        
    st.markdown("---")
    
    chart_col, table_col = st.columns([3, 2])
    
    with chart_col:
        labels = list(breakdown.keys())
        values = list(breakdown.values())
        
        fig = go.Figure(data=[go.Pie(
            labels=labels, 
            values=values, 
            hole=.4,
            marker=dict(colors=["#4B88FF", "#10b981", "#f97316", "#06b6d4", "#ef4444"]),
            textinfo='percent+label',
            hoverinfo='label+value'
        )])
        
        fig.update_layout(
            title_text="Budget Allocation",
            annotations=[dict(text='Expenses', x=0.5, y=0.5, font_size=20, showarrow=False)],
            showlegend=False,
            margin=dict(t=40, b=10, l=10, r=10),
            height=320
        )
        st.plotly_chart(fig, use_container_width=True)
        
    with table_col:
        st.markdown(f"#### {ui['cost_categories']}")
        
        table_records = []
        for category, amt in breakdown.items():
            percentage = (amt / total_budget) * 100
            table_records.append({
                "Category": category,
                "Allocation (%)": f"{percentage:.1f}%",
                "Total Allocated": format_currency(amt)
            })
            
        df = pd.DataFrame(table_records)
        st.dataframe(df, hide_index=True, use_container_width=True)
        
        acc_rows = df.loc[df['Category'] == 'Accommodation', 'Allocation (%)']
        if not acc_rows.empty:
            accommodation_ratio = acc_rows.values[0]
            st.info(
                f"💡 **{ui['optimization_tip']}**: Accommodation consumes **{accommodation_ratio}** "
                "of your budget. If you find cheaper hotels, reallocate the remainder to **Activities** or **Food** to enrich your trip!"
            )


def render_translator_tab(destination: str, api_key: str, ui: Dict[str, str]):
    """Renders the Language Translator tab with custom text translation and travel phrasebook."""
    st.markdown(f"### {ui['translator_title']}")
    st.write(ui["translator_desc"])
    st.markdown("---")

    suggested_lang = get_suggested_language(destination)
    lang_list = list(SUPPORTED_LANGUAGES.keys())
    default_idx = lang_list.index(suggested_lang) if suggested_lang in lang_list else 0

    col_lang, col_info = st.columns([2, 3])
    with col_lang:
        target_language = st.selectbox(
            ui["target_language"],
            options=lang_list,
            index=default_idx,
            help="Auto-detected based on your destination. Change if needed."
        )
    with col_info:
        st.markdown(f"""<div style='background: linear-gradient(135deg, #1e3a5f, #2d6fa5); 
            border-radius: 12px; padding: 14px 18px; margin-top: 8px;'>
            <span style='font-size: 1.1rem;'>🧭 <b>Destination:</b> {destination.title()}</span><br>
            <span style='color: #93c5fd;'>Suggested language: <b>{suggested_lang}</b></span>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # Section 1: Custom Text Translator
    st.markdown(f"#### {ui['custom_translator']}")
    translate_col, result_col = st.columns(2)

    with translate_col:
        user_text = st.text_area(
            ui["enter_text"],
            placeholder="e.g. Where is the nearest subway station?",
            height=130,
            key="translator_input"
        )
        translate_btn = st.button(ui["translate_btn"], type="primary", use_container_width=True)

    with result_col:
        st.markdown(f"**{ui['translation_to'].format(lang=target_language)}**")
        if translate_btn and user_text.strip():
            with st.spinner("Translating..."):
                result = translate_text(user_text, target_language, api_key)
            if result["success"]:
                st.markdown(
                    f"""<div style='background: linear-gradient(135deg, #064e3b, #065f46); 
                    border-radius: 12px; padding: 16px; min-height: 90px; font-size: 1.2rem;'>
                    {result['translated_text']}
                    </div>""",
                    unsafe_allow_html=True
                )
                st.caption(f"Powered by: {result['source']}")
            else:
                st.error(f"❌ {result['error']}")
        elif translate_btn and not user_text.strip():
            st.warning("Please enter some text to translate.")
        else:
            st.markdown(
                """<div style='background: #1e293b; border-radius: 12px; padding: 16px; 
                min-height: 90px; color: #64748b; font-style: italic;'>
                Translation will appear here...
                </div>""",
                unsafe_allow_html=True
            )

    st.markdown("---")

    # Section 2: Travel Phrasebook
    st.markdown(f"#### {ui['phrasebook']}")
    st.write(f"Common travel phrases translated to **{target_language}** — handy for your trip to {destination.title()}.")

    if st.button(ui["load_phrases"], use_container_width=False):
        st.session_state["phrases_lang"] = target_language
        st.session_state["phrases_loaded"] = True
        st.rerun()

    if st.session_state.get("phrases_loaded") and st.session_state.get("phrases_lang") == target_language:
        with st.spinner(f"Fetching {target_language} translations..."):
            phrases = get_common_phrases_translated(target_language, api_key)

        context_icons = {
            "Greeting": "👋",
            "Politeness": "🙏",
            "Essential": "🚨",
            "Shopping": "🛍️",
            "Emergency": "🆘",
            "Communication": "💬",
            "Dining": "🍽️",
            "Navigation": "🗺️",
        }

        for phrase_data in phrases:
            icon = context_icons.get(phrase_data["context"], "💬")
            with st.container(border=True):
                p_col, t_col, c_col = st.columns([3, 3, 1])
                with p_col:
                    st.markdown(f"🇬🇧 **{phrase_data['phrase']}**")
                with t_col:
                    st.markdown(f"🌐 {phrase_data['translation']}")
                with c_col:
                    st.markdown(f"{icon} `{phrase_data['context']}`")

    elif not st.session_state.get("phrases_loaded"):
        st.info(f"💡 Click **{ui['load_phrases']}** to see common phrases translated to your selected language.")

    st.markdown("---")
    st.caption(ui["translator_privacy"])


def generate_markdown_export(
    destination: str, 
    total_budget: float, 
    num_days: int, 
    travel_style: str,
    itinerary: List[Dict[str, Any]], 
    hotels: List[Dict[str, Any]], 
    budget_data: Dict[str, Any],
    flights: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """Generates a downloadable markdown representation of the itinerary, including flights."""
    md = f"# AI Travel Planner Itinerary: {destination.title()}\n\n"
    md += f"- **Total Budget**: {format_currency(total_budget)}\n"
    md += f"- **Trip Duration**: {num_days} Days\n"
    md += f"- **Travel Style**: {travel_style.title()}\n\n"
    
    md += "## 📊 Budget Breakdown\n\n"
    md += f"- Suggested Max Nightly Hotel Budget: {format_currency(budget_data['max_hotel_price_per_night'])}\n"
    md += f"- Suggested Daily Spending Allowance (Food/Activities): {format_currency(budget_data['daily_allowance'])}\n\n"
    md += "| Category | Allocated Amount | Percentage |\n"
    md += "|---|---|---|\n"
    for cat, amt in budget_data["breakdown"].items():
        pct = (amt / total_budget) * 100
        md += f"| {cat} | {format_currency(amt)} | {pct:.1f}% |\n"
        
    md += "\n## 📅 Day-Wise Itinerary Plan\n\n"
    for day in itinerary:
        md += f"### Day {day['day_number']}: {day['title']}\n"
        md += f"- **🌅 Morning**: {day['morning']}\n"
        md += f"- **☀️ Afternoon**: {day['afternoon']}\n"
        md += f"- **🌙 Evening**: {day['evening']}\n"
        if day.get("style_tip"):
            md += f"- *Tip*: {day['style_tip']}\n"
        md += "\n"
        
    md += "## 🏨 Hotel Options Considered\n\n"
    if hotels:
        for idx, hotel in enumerate(hotels[:5]):
            source_tag = " (Live)" if hotel.get("is_live") else " (Local DB)"
            md += f"### {idx+1}. {hotel['hotel_name']}{source_tag}\n"
            md += f"- **Rate**: {format_currency(hotel['price_per_night'])} per night\n"
            md += f"- **Rating**: {'★' * int(round(hotel['rating']))} ({hotel['rating']}/5.0)\n"
            md += f"- **Description**: {hotel['description']}\n\n"
    else:
        md += "No exact matches in local hotel database.\n"

    # ── Include flight results if available ──────────────────────
    if flights:
        md += "\n## ✈️ Flight Options Found\n\n"
        md += "| Airline | Route | Departs | Arrives | Duration | Stops | Price |\n"
        md += "|---|---|---|---|---|---|---|\n"
        for f in flights[:5]:
            md += (
                f"| {f['airline']} | {f['origin_airport']} → {f['destination_airport']} | "
                f"{f['departure_time']} | {f['arrival_time']} | {f['duration_text']} | "
                f"{f['stops_text']} | {f['price_formatted']} |\n"
            )

    return md


# ── 4. Main Execution Flow ────────────────────────────────────────
def main():
    # Inject global CSS first (dark space theme, glassmorphism, animations)
    inject_global_css()

    # Load UI strings BEFORE setup_sidebar to break the chicken-and-egg problem.
    # We use the current language from session_state + any previously cached api_key from env.
    import os
    cached_api_key = os.environ.get("GEMINI_API_KEY", "")
    # Also check if we previously stored it (only possible after sidebar runs once)
    ui = get_ui_strings(st.session_state.ui_language, cached_api_key)

    # Setup sidebar with translated labels
    inputs = setup_sidebar(ui)
    destination = inputs["destination"]
    total_budget = inputs["budget"]
    num_days = inputs["num_days"]
    travel_style = inputs["travel_style"]
    api_key = inputs["api_key"]
    rapidapi_key = inputs["rapidapi_key"]
    checkin_date = inputs["checkin_date"]
    checkout_date = inputs["checkout_date"]
    origin_city = inputs["origin_city"]
    num_adults = inputs["num_adults"]
    currency = inputs["currency"]

    # Re-load UI strings now that we have the actual API key from the sidebar
    if api_key and api_key != cached_api_key:
        ui = get_ui_strings(st.session_state.ui_language, api_key)

    # Translation status banner
    render_translation_status_banner(st.session_state.ui_language, api_key, ui)

    # Conditional Layout based on "Generated" state
    if not st.session_state.generated:
        render_hero_section(ui)
        return

    # ── Guard: destination must be set ───────────────────────────
    if not destination or not destination.strip():
        st.warning(ui.get("enter_destination_warning", "⚠️ Please enter a destination city to generate your travel plan."))
        return
        
    # ── Calculations & Service Data ───────────────────────────────
    budget_data = calculate_budget_breakdown(total_budget, travel_style, num_days)
    itinerary = get_itinerary(city=destination, num_days=num_days, travel_style=travel_style, api_key=api_key)
    trigger_hotel_live = st.session_state.get("trigger_hotel_search", False)
    recommended_hotels = get_hotel_recommendations(
        destination, 
        budget_data["max_hotel_price_per_night"], 
        travel_style,
        rapidapi_key=rapidapi_key,
        checkin=checkin_date,
        checkout=checkout_date,
        adults=num_adults,
        rooms=1,  # default; could be a sidebar input in future
        trigger_live=trigger_hotel_live,
        currency=currency,
    )

    # Get cached flight results for export
    cached_flights = None
    if st.session_state.get("trigger_flight_search"):
        saved_params = st.session_state.get("flight_search_params", {})
        cache_key = (
            f"flights_{origin_city}_{destination}_{checkin_date}_"
            f"{saved_params.get('passengers', num_adults)}_"
            f"{saved_params.get('cabin_class', 'economy')}_"
            f"{saved_params.get('return_date', '')}_{currency}"
        )
        cached_flight_result = st.session_state.get(cache_key)
        if cached_flight_result and cached_flight_result.get("success"):
            cached_flights = cached_flight_result.get("flights", [])
    
    # ── Top Actions Bar ───────────────────────────────────────────
    col_reset, col_save, col_download = st.columns([1, 1, 1])
    
    with col_reset:
        if st.button(ui["new_search"], use_container_width=True):
            st.session_state.generated = False
            for trigger_key in ["trigger_flight_search", "trigger_hotel_search", "flight_search_params"]:
                if trigger_key in st.session_state:
                    del st.session_state[trigger_key]
            st.rerun()
            
    with col_save:
        if st.button(ui["save_trip"], use_container_width=True):
            if save_trip(destination, total_budget, num_days, travel_style):
                st.toast(ui["trip_saved"].format(dest=destination.title()))
                st.rerun()
            else:
                st.error(ui["error_saving"])
                
    with col_download:
        md_text = generate_markdown_export(
            destination, total_budget, num_days, travel_style,
            itinerary, recommended_hotels, budget_data,
            flights=cached_flights
        )
        st.download_button(
            label=ui["download_itinerary"],
            data=md_text,
            file_name=f"itinerary_{destination.lower().replace(' ', '_')}.md",
            mime="text/markdown",
            use_container_width=True
        )
        
    st.markdown("---")
    
    # ── Destination Header ────────────────────────────────────────
    st.title(f"{ui['explore']} {destination.title()}")
    is_dynamic = itinerary[0].get("is_dynamic", False) if itinerary else False
    if is_dynamic:
        st.success(ui["dynamic_mode"])
    else:
        st.info(ui["offline_mode"])
    st.caption(ui["plan_generated"])
    
    # Destination image
    image_url = get_dest_image(destination)
    st.image(image_url, width="stretch", caption=f"Beautiful vista in {destination.title()}")
    
    # Overview metrics
    metric_col1, metric_col2, metric_col3 = st.columns(3)
    with metric_col1:
        st.metric(ui["total_budget_label"], format_currency(total_budget))
    with metric_col2:
        st.metric(ui["trip_duration"], f"{num_days} {ui['days']}")
    with metric_col3:
        st.metric(ui["selected_style"], travel_style)
        
    st.markdown("---")
    
    # Weather widget
    render_weather(destination, ui)
    
    st.markdown("---")
    
    # Destination map
    st.subheader(ui["dest_map"])
    coords = get_coordinates(destination)
    if coords:
        lat, lon = coords
        map_df = pd.DataFrame({"lat": [lat], "lon": [lon]})
        st.map(map_df, zoom=11)
    else:
        st.info(ui["map_error"])
        
    st.markdown("---")
    
    # ── Navigation Tabs ───────────────────────────────────────────
    tab_itinerary, tab_hotels, tab_flights, tab_budget, tab_translator = st.tabs([
        ui["tab_itinerary"],
        ui["tab_hotels"],
        ui["tab_flights"],
        ui["tab_budget"],
        ui["tab_translator"],
    ])

    with tab_itinerary:
        render_itinerary_tab(itinerary, travel_style, ui)

    with tab_hotels:
        render_hotels_tab(
            recommended_hotels, 
            budget_data["max_hotel_price_per_night"], 
            destination,
            ui,
            rapidapi_key=rapidapi_key,
            checkin_date=checkin_date,
            checkout_date=checkout_date,
            num_adults=num_adults,
            currency=currency,
        )

    with tab_flights:
        render_flights_tab(
            origin_city=origin_city,
            destination=destination,
            departure_date=checkin_date,
            checkout_date=checkout_date,
            rapidapi_key=rapidapi_key,
            ui=ui,
            num_adults=num_adults,
            currency=currency,
        )

    with tab_budget:
        render_budget_tab(budget_data, total_budget, num_days, ui)

    with tab_translator:
        render_translator_tab(destination, api_key, ui)


if __name__ == "__main__":
    main()
