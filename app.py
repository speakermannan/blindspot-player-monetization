"""
app.py - NEXUS: Player Intelligence Platform v2.0
Dynamic Rule Builder + Space/VR Enhanced UI

Features:
- Dynamic rule creation without code changes
- Visual rule builder interface
- Space-themed UI with particle effects
- Holographic card designs
- VR-inspired HUD elements
"""

import streamlit as st
import pandas as pd
import json
from rule_engine import (
    load_rules, save_rules, reset_to_defaults,
    analyze_dataframe_dynamic, write_audit_log_dynamic,
    get_recommendation_summary_dynamic, create_new_rule,
    get_available_fields, get_available_operators,
    get_action_types, get_badge_colors, DEFAULT_RULES,
    # v2 imports
    analyze_dataframe_v2, write_audit_log_v2, get_decision_summary_v2,
    RULES_VERSION, SHADOW_MODE
)

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="NEXUS • Command Center",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# ENHANCED CSS - SPACE/VR THEME
# ============================================================

def inject_custom_css():
    st.markdown("""
    <style>
    /* ===== IMPORTS ===== */
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800;900&family=Rajdhani:wght@300;400;500;600;700&family=Share+Tech+Mono&display=swap');

    /* ===== ROOT VARIABLES ===== */
    :root {
        --bg-void: #030308;
        --bg-space: #0a0a12;
        --bg-nebula: #12101f;
        --bg-card: rgba(20, 20, 40, 0.8);
        --bg-card-glass: rgba(30, 30, 60, 0.4);
        --neon-cyan: #00f5ff;
        --neon-magenta: #ff00ff;
        --neon-purple: #b829ff;
        --neon-green: #00ff88;
        --neon-orange: #ff6b35;
        --neon-yellow: #ffd700;
        --neon-blue: #4d7cff;
        --hologram: rgba(0, 245, 255, 0.1);
        --text-primary: #ffffff;
        --text-secondary: #8888aa;
        --text-muted: #555566;
        --grid-line: rgba(0, 245, 255, 0.05);
    }

    /* ===== ANIMATED STARFIELD BACKGROUND ===== */
    .stApp {
        background:
            radial-gradient(ellipse at 20% 80%, rgba(102, 51, 153, 0.15) 0%, transparent 50%),
            radial-gradient(ellipse at 80% 20%, rgba(0, 100, 150, 0.15) 0%, transparent 50%),
            radial-gradient(ellipse at 50% 50%, rgba(20, 20, 40, 1) 0%, rgba(3, 3, 8, 1) 100%);
        background-attachment: fixed;
    }

    .stApp::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background-image:
            radial-gradient(1px 1px at 20px 30px, rgba(255,255,255,0.8), transparent),
            radial-gradient(1px 1px at 40px 70px, rgba(255,255,255,0.6), transparent),
            radial-gradient(1px 1px at 50px 160px, rgba(255,255,255,0.7), transparent),
            radial-gradient(1px 1px at 90px 40px, rgba(255,255,255,0.5), transparent),
            radial-gradient(1px 1px at 130px 80px, rgba(255,255,255,0.6), transparent),
            radial-gradient(2px 2px at 160px 120px, rgba(0,245,255,0.8), transparent),
            radial-gradient(1px 1px at 200px 50px, rgba(255,255,255,0.5), transparent),
            radial-gradient(1px 1px at 250px 140px, rgba(255,255,255,0.6), transparent),
            radial-gradient(2px 2px at 300px 90px, rgba(255,0,255,0.6), transparent),
            radial-gradient(1px 1px at 350px 180px, rgba(255,255,255,0.5), transparent);
        background-size: 400px 400px;
        animation: starfield 60s linear infinite;
        pointer-events: none;
        z-index: 0;
        opacity: 0.6;
    }

    @keyframes starfield {
        from { transform: translateY(0); }
        to { transform: translateY(-400px); }
    }

    /* Ensure content is above stars */
    .main .block-container {
        position: relative;
        z-index: 1;
    }

    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ===== SIDEBAR - CONTROL DECK ===== */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg,
            rgba(10, 10, 20, 0.95) 0%,
            rgba(20, 15, 35, 0.95) 50%,
            rgba(10, 10, 20, 0.95) 100%);
        border-right: 1px solid rgba(0, 245, 255, 0.2);
        backdrop-filter: blur(10px);
    }

    [data-testid="stSidebar"]::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #00f5ff, #ff00ff, #00f5ff);
        animation: pulse-line 2s ease-in-out infinite;
    }

    @keyframes pulse-line {
        0%, 100% { opacity: 0.5; }
        50% { opacity: 1; }
    }

    /* ===== TYPOGRAPHY ===== */
    h1, h2, h3 {
        font-family: 'Orbitron', monospace !important;
        color: #ffffff !important;
        text-transform: uppercase;
        letter-spacing: 3px;
    }

    h1 {
        background: linear-gradient(135deg, #00f5ff 0%, #ff00ff 50%, #00f5ff 100%);
        background-size: 200% 200%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 2.5rem !important;
        font-weight: 900 !important;
        animation: gradient-shift 3s ease infinite;
    }

    @keyframes gradient-shift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    p, span, div, label {
        font-family: 'Rajdhani', sans-serif !important;
    }

    code, .stCode {
        font-family: 'Share Tech Mono', monospace !important;
    }

    /* ===== HERO BANNER - HOLOGRAPHIC ===== */
    .hero-hologram {
        background: linear-gradient(135deg,
            rgba(0, 245, 255, 0.05) 0%,
            rgba(255, 0, 255, 0.05) 50%,
            rgba(0, 245, 255, 0.05) 100%);
        border: 1px solid rgba(0, 245, 255, 0.3);
        border-radius: 20px;
        padding: 50px 40px;
        margin-bottom: 30px;
        position: relative;
        overflow: hidden;
        backdrop-filter: blur(10px);
    }

    .hero-hologram::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg,
            transparent,
            rgba(0, 245, 255, 0.1),
            rgba(255, 0, 255, 0.1),
            transparent);
        animation: hologram-scan 4s ease-in-out infinite;
    }

    @keyframes hologram-scan {
        0% { left: -100%; }
        100% { left: 100%; }
    }

    .hero-hologram::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: repeating-linear-gradient(
            0deg,
            transparent,
            transparent 2px,
            rgba(0, 245, 255, 0.03) 2px,
            rgba(0, 245, 255, 0.03) 4px
        );
        pointer-events: none;
        animation: scanlines 0.5s linear infinite;
    }

    @keyframes scanlines {
        from { background-position: 0 0; }
        to { background-position: 0 4px; }
    }

    .logo-text {
        font-family: 'Orbitron', monospace;
        font-size: 3.5rem;
        font-weight: 900;
        background: linear-gradient(135deg, #00f5ff 0%, #ffffff 50%, #ff00ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: 12px;
        margin: 0;
        text-shadow: 0 0 60px rgba(0, 245, 255, 0.8);
        animation: logo-glow 2s ease-in-out infinite alternate;
    }

    @keyframes logo-glow {
        from { filter: drop-shadow(0 0 10px rgba(0, 245, 255, 0.5)); }
        to { filter: drop-shadow(0 0 30px rgba(0, 245, 255, 0.8)) drop-shadow(0 0 60px rgba(255, 0, 255, 0.4)); }
    }

    .tagline {
        font-family: 'Share Tech Mono', monospace;
        color: #00f5ff;
        font-size: 1rem;
        letter-spacing: 6px;
        text-transform: uppercase;
        margin-top: 15px;
        opacity: 0.8;
    }

    .version-badge {
        display: inline-block;
        background: linear-gradient(135deg, rgba(255, 0, 255, 0.2), rgba(255, 0, 255, 0.1));
        border: 1px solid #ff00ff;
        border-radius: 20px;
        padding: 5px 15px;
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.75rem;
        color: #ff00ff;
        margin-top: 15px;
        letter-spacing: 2px;
    }

    /* ===== GLASSMORPHIC CARDS ===== */
    .glass-card {
        background: rgba(20, 20, 40, 0.6);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(0, 245, 255, 0.2);
        border-radius: 16px;
        padding: 25px;
        position: relative;
        overflow: hidden;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }

    .glass-card:hover {
        transform: translateY(-8px) scale(1.02);
        border-color: rgba(0, 245, 255, 0.5);
        box-shadow:
            0 20px 40px rgba(0, 0, 0, 0.4),
            0 0 30px rgba(0, 245, 255, 0.2),
            inset 0 0 30px rgba(0, 245, 255, 0.05);
    }

    .glass-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(0, 245, 255, 0.5), transparent);
    }

    /* ===== STAT CARDS - HUD STYLE ===== */
    .hud-stat {
        background: linear-gradient(145deg, rgba(20, 20, 40, 0.8), rgba(30, 30, 60, 0.6));
        border: 1px solid rgba(0, 245, 255, 0.3);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        position: relative;
        overflow: hidden;
    }

    .hud-stat::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 2px;
        background: var(--stat-color, #00f5ff);
        box-shadow: 0 0 10px var(--stat-color, #00f5ff);
    }

    .hud-stat::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 60%;
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--stat-color, #00f5ff), transparent);
    }

    .stat-value {
        font-family: 'Orbitron', monospace;
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(180deg, var(--stat-color, #00f5ff), rgba(255,255,255,0.8));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 30px var(--stat-color, #00f5ff);
        line-height: 1;
    }

    .stat-label {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.75rem;
        color: #8888aa;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-top: 10px;
    }

    /* ===== RULE BUILDER CARDS ===== */
    .rule-card {
        background: linear-gradient(145deg, rgba(20, 20, 45, 0.9), rgba(30, 25, 50, 0.8));
        border: 1px solid rgba(0, 245, 255, 0.2);
        border-left: 4px solid var(--rule-color, #00f5ff);
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        transition: all 0.3s ease;
    }

    .rule-card:hover {
        border-color: var(--rule-color, #00f5ff);
        box-shadow: 0 5px 30px rgba(0, 0, 0, 0.3), 0 0 20px rgba(0, 245, 255, 0.1);
    }

    .rule-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 15px;
    }

    .rule-name {
        font-family: 'Orbitron', monospace;
        font-size: 1.1rem;
        color: var(--rule-color, #00f5ff);
        letter-spacing: 1px;
    }

    .rule-priority {
        background: rgba(0, 245, 255, 0.1);
        border: 1px solid rgba(0, 245, 255, 0.3);
        border-radius: 20px;
        padding: 3px 12px;
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.7rem;
        color: #00f5ff;
    }

    .rule-conditions {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.85rem;
        color: #8888aa;
        background: rgba(0, 0, 0, 0.3);
        border-radius: 8px;
        padding: 10px 15px;
        margin: 10px 0;
    }

    /* ===== BUTTONS - CYBER STYLE ===== */
    .stButton > button {
        background: linear-gradient(135deg, rgba(0, 245, 255, 0.8) 0%, rgba(0, 150, 255, 0.8) 100%) !important;
        color: #000 !important;
        font-family: 'Orbitron', monospace !important;
        font-weight: 700 !important;
        font-size: 0.9rem !important;
        text-transform: uppercase !important;
        letter-spacing: 2px !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 12px 25px !important;
        position: relative !important;
        overflow: hidden !important;
        transition: all 0.3s ease !important;
        box-shadow:
            0 5px 20px rgba(0, 245, 255, 0.3),
            inset 0 0 20px rgba(255, 255, 255, 0.1) !important;
    }

    .stButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow:
            0 10px 40px rgba(0, 245, 255, 0.5),
            inset 0 0 30px rgba(255, 255, 255, 0.2) !important;
    }

    .stButton > button::before {
        content: '' !important;
        position: absolute !important;
        top: 0 !important;
        left: -100% !important;
        width: 100% !important;
        height: 100% !important;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent) !important;
        transition: left 0.5s ease !important;
    }

    .stButton > button:hover::before {
        left: 100% !important;
    }

    /* ===== TABS - NAVIGATION ===== */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(20, 20, 40, 0.6);
        border-radius: 12px;
        padding: 5px;
        gap: 5px;
    }

    .stTabs [data-baseweb="tab"] {
        font-family: 'Orbitron', monospace !important;
        font-size: 0.85rem !important;
        letter-spacing: 1px !important;
        color: #8888aa !important;
        background: transparent !important;
        border-radius: 8px !important;
        padding: 10px 20px !important;
        transition: all 0.3s ease !important;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(0, 245, 255, 0.2), rgba(0, 245, 255, 0.1)) !important;
        color: #00f5ff !important;
        border: 1px solid rgba(0, 245, 255, 0.3) !important;
    }

    /* ===== FILE UPLOADER - PORTAL STYLE ===== */
    [data-testid="stFileUploader"] {
        background: linear-gradient(145deg, rgba(20, 20, 40, 0.8), rgba(30, 30, 60, 0.6));
        border: 2px dashed rgba(0, 245, 255, 0.3);
        border-radius: 16px;
        padding: 30px;
        position: relative;
        overflow: hidden;
        transition: all 0.3s ease;
    }

    [data-testid="stFileUploader"]:hover {
        border-color: #00f5ff;
        box-shadow: 0 0 30px rgba(0, 245, 255, 0.2);
    }

    [data-testid="stFileUploader"]::before {
        content: '◈ DATA PORTAL ◈';
        position: absolute;
        top: 10px;
        left: 50%;
        transform: translateX(-50%);
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.7rem;
        color: rgba(0, 245, 255, 0.5);
        letter-spacing: 3px;
    }

    /* ===== DATA TABLES - HOLOGRAPHIC ===== */
    [data-testid="stDataFrame"] {
        background: rgba(20, 20, 40, 0.6) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(0, 245, 255, 0.2) !important;
        overflow: hidden !important;
    }

    /* ===== INPUTS - TECH STYLE ===== */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div {
        background: rgba(20, 20, 40, 0.8) !important;
        border: 1px solid rgba(0, 245, 255, 0.3) !important;
        border-radius: 8px !important;
        color: #ffffff !important;
        font-family: 'Rajdhani', sans-serif !important;
    }

    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        border-color: #00f5ff !important;
        box-shadow: 0 0 15px rgba(0, 245, 255, 0.3) !important;
    }

    /* ===== EXPANDER - COLLAPSIBLE PANELS ===== */
    .streamlit-expanderHeader {
        background: linear-gradient(145deg, rgba(20, 20, 40, 0.8), rgba(30, 30, 60, 0.6)) !important;
        border: 1px solid rgba(0, 245, 255, 0.2) !important;
        border-radius: 12px !important;
        font-family: 'Orbitron', monospace !important;
        color: #00f5ff !important;
    }

    /* ===== SECTION DIVIDER - SCANNER LINE ===== */
    .scanner-line {
        height: 2px;
        background: linear-gradient(90deg,
            transparent,
            rgba(0, 245, 255, 0.3),
            rgba(0, 245, 255, 0.8),
            rgba(255, 0, 255, 0.8),
            rgba(0, 245, 255, 0.8),
            rgba(0, 245, 255, 0.3),
            transparent);
        margin: 40px 0;
        position: relative;
        animation: scanner-pulse 2s ease-in-out infinite;
    }

    @keyframes scanner-pulse {
        0%, 100% { opacity: 0.5; transform: scaleX(0.95); }
        50% { opacity: 1; transform: scaleX(1); }
    }

    /* ===== STEP INDICATORS - HUD MARKERS ===== */
    .hud-marker {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 45px;
        height: 45px;
        background: linear-gradient(135deg, rgba(0, 245, 255, 0.2), rgba(0, 245, 255, 0.1));
        border: 2px solid #00f5ff;
        border-radius: 50%;
        font-family: 'Orbitron', monospace;
        font-weight: 700;
        font-size: 1.1rem;
        color: #00f5ff;
        margin-right: 15px;
        box-shadow: 0 0 20px rgba(0, 245, 255, 0.4), inset 0 0 15px rgba(0, 245, 255, 0.1);
        animation: marker-pulse 2s ease-in-out infinite;
    }

    @keyframes marker-pulse {
        0%, 100% { box-shadow: 0 0 20px rgba(0, 245, 255, 0.4), inset 0 0 15px rgba(0, 245, 255, 0.1); }
        50% { box-shadow: 0 0 30px rgba(0, 245, 255, 0.6), inset 0 0 20px rgba(0, 245, 255, 0.2); }
    }

    .hud-title {
        font-family: 'Orbitron', monospace;
        font-size: 1.3rem;
        color: #ffffff;
        text-transform: uppercase;
        letter-spacing: 3px;
    }

    /* ===== DOWNLOAD BUTTON ===== */
    .stDownloadButton > button {
        background: linear-gradient(135deg, rgba(255, 0, 255, 0.8), rgba(180, 40, 255, 0.8)) !important;
        box-shadow: 0 5px 20px rgba(255, 0, 255, 0.3) !important;
    }

    .stDownloadButton > button:hover {
        box-shadow: 0 10px 40px rgba(255, 0, 255, 0.5) !important;
    }

    /* ===== TOGGLE SWITCH ===== */
    .stCheckbox > label > span {
        color: #8888aa !important;
    }

    /* ===== INFO BOXES ===== */
    .info-panel {
        background: linear-gradient(145deg, rgba(0, 245, 255, 0.08), rgba(0, 245, 255, 0.03));
        border-left: 3px solid #00f5ff;
        border-radius: 0 12px 12px 0;
        padding: 20px;
        margin: 15px 0;
        font-family: 'Rajdhani', sans-serif;
        color: #8888aa;
    }

    .warning-panel {
        background: linear-gradient(145deg, rgba(255, 107, 53, 0.08), rgba(255, 107, 53, 0.03));
        border-left: 3px solid #ff6b35;
        border-radius: 0 12px 12px 0;
        padding: 20px;
        margin: 15px 0;
    }

    /* ===== COLOR BADGES ===== */
    .badge-cyan { --rule-color: #00f5ff; --stat-color: #00f5ff; }
    .badge-magenta { --rule-color: #ff00ff; --stat-color: #ff00ff; }
    .badge-green { --rule-color: #00ff88; --stat-color: #00ff88; }
    .badge-yellow { --rule-color: #ffd700; --stat-color: #ffd700; }
    .badge-orange { --rule-color: #ff6b35; --stat-color: #ff6b35; }
    .badge-purple { --rule-color: #b829ff; --stat-color: #b829ff; }
    .badge-gray { --rule-color: #555566; --stat-color: #555566; }

    /* ===== SCROLLBAR ===== */
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: rgba(10, 10, 20, 0.5); }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #00f5ff, #ff00ff);
        border-radius: 4px;
    }

    /* ===== RADAR ANIMATION ===== */
    .radar-container {
        position: relative;
        width: 100%;
        height: 150px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 20px 0;
    }

    .radar {
        width: 120px;
        height: 120px;
        border: 2px solid rgba(0, 245, 255, 0.3);
        border-radius: 50%;
        position: relative;
        background: radial-gradient(circle, rgba(0, 245, 255, 0.05) 0%, transparent 70%);
    }

    .radar::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 50%;
        height: 2px;
        background: linear-gradient(90deg, #00f5ff, transparent);
        transform-origin: left center;
        animation: radar-sweep 3s linear infinite;
    }

    @keyframes radar-sweep {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }

    .radar::after {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 8px;
        height: 8px;
        background: #00f5ff;
        border-radius: 50%;
        box-shadow: 0 0 10px #00f5ff;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================================
# CUSTOM COMPONENTS
# ============================================================

def render_hero():
    """Render holographic hero banner."""
    st.markdown("""
    <div class="hero-hologram">
        <p class="logo-text">🚀 NEXUS</p>
        <p class="tagline">Player Intelligence Command Center</p>
        <span class="version-badge">v2.0 • Dynamic Rule Engine</span>
    </div>
    """, unsafe_allow_html=True)


def render_hud_header(step: int, title: str):
    """Render HUD-style step header."""
    st.markdown(f"""
    <div style="display: flex; align-items: center; margin: 30px 0 20px 0;">
        <div class="hud-marker">{step}</div>
        <span class="hud-title">{title}</span>
    </div>
    """, unsafe_allow_html=True)


def render_scanner_line():
    """Render animated scanner divider."""
    st.markdown('<div class="scanner-line"></div>', unsafe_allow_html=True)


def render_stat_hud(value, label, color="cyan"):
    """Render HUD-style stat card."""
    return f"""
    <div class="hud-stat badge-{color}">
        <div class="stat-value">{value}</div>
        <div class="stat-label">{label}</div>
    </div>
    """


def render_rule_card(rule: dict) -> str:
    """Render a rule as a card."""
    color = rule.get('action', {}).get('badge_color', 'cyan')
    conditions = rule.get('conditions', [])
    logic = rule.get('condition_logic', 'AND')

    cond_strs = []
    for c in conditions:
        cond_strs.append(f"{c['field']} {c['operator']} {c['value']}")
    conditions_text = f" {logic} ".join(cond_strs)

    enabled_badge = "● ACTIVE" if rule.get('enabled', True) else "○ DISABLED"
    enabled_color = "#00ff88" if rule.get('enabled', True) else "#555566"

    return f"""
    <div class="rule-card badge-{color}">
        <div class="rule-header">
            <span class="rule-name">{rule.get('name', 'Unnamed Rule')}</span>
            <span class="rule-priority">P{rule.get('priority', 99)}</span>
        </div>
        <div style="color: {enabled_color}; font-size: 0.75rem; margin-bottom: 10px; font-family: 'Share Tech Mono', monospace;">{enabled_badge}</div>
        <div style="color: #8888aa; font-size: 0.85rem; margin-bottom: 10px;">{rule.get('description', '')}</div>
        <div class="rule-conditions">IF {conditions_text}</div>
        <div style="color: {get_color_hex(color)}; font-size: 0.9rem; margin-top: 10px;">
            → {rule.get('action', {}).get('recommendation', 'Action')}
            {f" ({rule.get('action', {}).get('discount_percent', 0)}% off)" if rule.get('action', {}).get('discount_percent', 0) > 0 else ""}
        </div>
    </div>
    """


def get_color_hex(color_name: str) -> str:
    """Get hex color from color name."""
    colors = {
        "cyan": "#00f5ff",
        "magenta": "#ff00ff",
        "green": "#00ff88",
        "yellow": "#ffd700",
        "orange": "#ff6b35",
        "purple": "#b829ff",
        "gray": "#555566"
    }
    return colors.get(color_name, "#00f5ff")


def render_radar():
    """Render radar animation."""
    st.markdown("""
    <div class="radar-container">
        <div class="radar"></div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def validate_csv(df: pd.DataFrame) -> tuple[bool, str]:
    """Validate uploaded CSV."""
    required = ['player_id', 'last_purchase_days_ago', 'total_spend', 'sessions_last_7_days']
    missing = [c for c in required if c not in df.columns]
    if missing:
        return False, f"Missing columns: {', '.join(missing)}"
    try:
        df['last_purchase_days_ago'] = df['last_purchase_days_ago'].astype(int)
        df['total_spend'] = df['total_spend'].astype(float)
        df['sessions_last_7_days'] = df['sessions_last_7_days'].astype(int)
    except ValueError as e:
        return False, f"Data type error: {str(e)}"
    return True, ""


def display_summary_metrics(df: pd.DataFrame):
    """Display summary metrics."""
    cols = st.columns(4)

    # v2: Use 'decision' column (with fallback to 'recommendation' for compatibility)
    decision_col = 'decision' if 'decision' in df.columns else 'recommendation'

    metrics = [
        (len(df), "Total Players", "cyan"),
        (sum(1 for r in df[decision_col] if 'discount' in r.lower()), "Discount Offers", "cyan"),
        (sum(1 for r in df[decision_col] if 'premium' in r.lower() or 'vip' in r.lower()), "Premium/VIP", "magenta"),
        (sum(1 for r in df[decision_col] if 'no action' in r.lower()), "No Action", "gray")
    ]

    for col, (value, label, color) in zip(cols, metrics):
        with col:
            st.markdown(render_stat_hud(value, label, color), unsafe_allow_html=True)


# ============================================================
# RULE BUILDER UI
# ============================================================

def render_rule_builder():
    """Render the dynamic rule builder interface."""
    st.markdown("### 🛠️ Rule Builder")

    # Initialize session state for rules
    if 'rules' not in st.session_state:
        st.session_state.rules = load_rules()

    # Rule builder tabs
    builder_tab, existing_tab = st.tabs(["➕ Create New Rule", "📋 Manage Rules"])

    with builder_tab:
        st.markdown("""
        <div class="info-panel">
            <p>Create custom rules to define how players should be targeted. Rules are evaluated in priority order.</p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            rule_name = st.text_input("Rule Name", placeholder="e.g., Weekend Warriors Bonus")
            rule_desc = st.text_area("Description", placeholder="What does this rule do?", height=80)
            rule_priority = st.number_input("Priority", min_value=1, max_value=100, value=10,
                                           help="Lower number = higher priority")

        with col2:
            action_types = get_action_types()
            action_type = st.selectbox("Action Type",
                                       options=[a['type'] for a in action_types],
                                       format_func=lambda x: next((a['label'] for a in action_types if a['type'] == x), x))

            recommendation = st.text_input("Recommendation Text",
                                          placeholder="e.g., Special Weekend Offer")

            discount = st.slider("Discount %", 0, 50, 0)

            badge_color = st.selectbox("Badge Color", get_badge_colors())

        st.markdown("#### Conditions")
        st.markdown("Define when this rule should trigger:")

        condition_logic = st.radio("Condition Logic", ["AND", "OR"], horizontal=True,
                                   help="AND = all conditions must match, OR = any condition matches")

        # Dynamic condition builder
        if 'new_rule_conditions' not in st.session_state:
            st.session_state.new_rule_conditions = [{"field": "last_purchase_days_ago", "operator": ">=", "value": 14}]

        fields = get_available_fields()
        operators = get_available_operators()

        conditions_to_remove = []

        for i, cond in enumerate(st.session_state.new_rule_conditions):
            col1, col2, col3, col4 = st.columns([3, 2, 2, 1])

            with col1:
                field = st.selectbox(f"Field {i+1}",
                                    options=[f['field'] for f in fields],
                                    format_func=lambda x: next((f['label'] for f in fields if f['field'] == x), x),
                                    key=f"field_{i}",
                                    index=[f['field'] for f in fields].index(cond['field']) if cond['field'] in [f['field'] for f in fields] else 0)
                st.session_state.new_rule_conditions[i]['field'] = field

            with col2:
                op = st.selectbox(f"Operator {i+1}",
                                 options=[o['op'] for o in operators],
                                 format_func=lambda x: next((o['label'] for o in operators if o['op'] == x), x),
                                 key=f"op_{i}",
                                 index=[o['op'] for o in operators].index(cond['operator']) if cond['operator'] in [o['op'] for o in operators] else 0)
                st.session_state.new_rule_conditions[i]['operator'] = op

            with col3:
                val = st.number_input(f"Value {i+1}", value=float(cond['value']), key=f"val_{i}")
                st.session_state.new_rule_conditions[i]['value'] = val

            with col4:
                if st.button("🗑️", key=f"del_{i}"):
                    conditions_to_remove.append(i)

        # Remove conditions marked for deletion
        for i in sorted(conditions_to_remove, reverse=True):
            st.session_state.new_rule_conditions.pop(i)

        if st.button("➕ Add Condition"):
            st.session_state.new_rule_conditions.append({"field": "total_spend", "operator": ">=", "value": 0})
            st.rerun()

        st.markdown("#### Message Template")
        message = st.text_area("Message to Player",
                              placeholder="Use {discount}, {player_id}, {total_spend}, {sessions}, {days_since_purchase}",
                              value=f"Special offer: {'{discount}'}% off your next purchase!")

        st.markdown("---")

        if st.button("💾 Save Rule", type="primary", use_container_width=True):
            if rule_name and recommendation:
                selected_action = next((a for a in action_types if a['type'] == action_type), action_types[0])

                new_rule = create_new_rule(
                    name=rule_name,
                    description=rule_desc,
                    priority=rule_priority,
                    conditions=st.session_state.new_rule_conditions.copy(),
                    condition_logic=condition_logic,
                    action={
                        "type": action_type,
                        "recommendation": recommendation,
                        "discount_percent": discount,
                        "message": message,
                        "badge_color": badge_color
                    }
                )

                st.session_state.rules.append(new_rule)
                save_rules(st.session_state.rules)

                # Reset form
                st.session_state.new_rule_conditions = [{"field": "last_purchase_days_ago", "operator": ">=", "value": 14}]

                st.success(f"✅ Rule '{rule_name}' created successfully!")
                st.rerun()
            else:
                st.error("Please fill in Rule Name and Recommendation Text")

    with existing_tab:
        st.markdown("""
        <div class="info-panel">
            <p>Manage your existing rules. Toggle rules on/off or delete them.</p>
        </div>
        """, unsafe_allow_html=True)

        if not st.session_state.rules:
            st.info("No rules configured. Create your first rule above!")
        else:
            for i, rule in enumerate(sorted(st.session_state.rules, key=lambda x: x.get('priority', 99))):
                st.markdown(render_rule_card(rule), unsafe_allow_html=True)

                col1, col2, col3 = st.columns([2, 1, 1])

                with col1:
                    enabled = st.checkbox(
                        "Enabled" if rule.get('enabled', True) else "Disabled",
                        value=rule.get('enabled', True),
                        key=f"toggle_{rule['id']}"
                    )
                    if enabled != rule.get('enabled', True):
                        rule['enabled'] = enabled
                        save_rules(st.session_state.rules)
                        st.rerun()

                with col3:
                    if st.button("🗑️ Delete", key=f"delete_{rule['id']}"):
                        st.session_state.rules = [r for r in st.session_state.rules if r['id'] != rule['id']]
                        save_rules(st.session_state.rules)
                        st.rerun()

                st.markdown("---")

        st.markdown("### ⚙️ Rule Management")
        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔄 Reset to Defaults", use_container_width=True):
                st.session_state.rules = reset_to_defaults()
                st.success("Rules reset to defaults!")
                st.rerun()

        with col2:
            rules_json = json.dumps(st.session_state.rules, indent=2)
            st.download_button(
                "📥 Export Rules",
                data=rules_json,
                file_name="nexus_rules.json",
                mime="application/json",
                use_container_width=True
            )


# ============================================================
# SIDEBAR
# ============================================================

def render_sidebar():
    """Render control deck sidebar."""
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 30px;">
            <p style="font-family: 'Orbitron', monospace; font-size: 1.5rem;
               background: linear-gradient(135deg, #00f5ff 0%, #ff00ff 100%);
               -webkit-background-clip: text; -webkit-text-fill-color: transparent;
               font-weight: 700; letter-spacing: 3px;">
               🚀 NEXUS
            </p>
            <p style="color: #555566; font-size: 0.7rem; letter-spacing: 2px; font-family: 'Share Tech Mono', monospace;">
            COMMAND CENTER v2.0</p>
        </div>
        """, unsafe_allow_html=True)

        render_radar()

        st.markdown("### 📡 System Status")

        rules = st.session_state.get('rules', load_rules())
        active_rules = len([r for r in rules if r.get('enabled', True)])

        st.markdown(f"""
        <div class="info-panel">
            <p><strong>Active Rules:</strong> {active_rules}</p>
            <p><strong>Total Rules:</strong> {len(rules)}</p>
            <p><strong>Engine:</strong> Dynamic v2.0</p>
        </div>
        """, unsafe_allow_html=True)

        render_scanner_line()

        st.markdown("### 📋 Quick Guide")
        st.markdown("""
        <div style="color: #8888aa; font-size: 0.85rem;">
        <p><strong>1.</strong> Configure rules in Rule Builder</p>
        <p><strong>2.</strong> Upload player data (CSV)</p>
        <p><strong>3.</strong> Run analysis</p>
        <p><strong>4.</strong> Export recommendations</p>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():
    """Main application."""
    inject_custom_css()
    render_sidebar()
    render_hero()

    # Main tabs
    tab1, tab2 = st.tabs(["🎯 Analyze Players", "🛠️ Rule Builder"])

    with tab1:
        render_hud_header(1, "Upload Intel")

        uploaded_file = st.file_uploader(
            "Drop player data file",
            type=['csv'],
            help="CSV with player_id, last_purchase_days_ago, total_spend, sessions_last_7_days"
        )

        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)
            except Exception as e:
                st.error(f"⚠️ Error reading file: {str(e)}")
                return

            is_valid, error = validate_csv(df)
            if not is_valid:
                st.error(f"⚠️ Validation failed: {error}")
                return

            st.success(f"✅ Loaded {len(df)} player profiles")

            render_scanner_line()
            render_hud_header(2, "Data Preview")

            st.dataframe(df.head(10), use_container_width=True, hide_index=True)

            render_scanner_line()
            render_hud_header(3, "Execute Analysis")

            # v2: Use hardcoded rules by default with fairness guardrails
            st.markdown(f"""
            <div class="info-panel">
                <p>Analysis engine: <strong>Rules {RULES_VERSION}</strong> | Shadow Mode: <strong>{'ON' if SHADOW_MODE else 'OFF'}</strong></p>
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("⚡ INITIATE ANALYSIS", type="primary", use_container_width=True):
                    with st.spinner("🔄 Processing with v2 rules..."):
                        # Use v2 analysis with fairness guardrails
                        results_df = analyze_dataframe_v2(df)
                        audit = write_audit_log_v2(uploaded_file.name, results_df)

                    st.session_state['results'] = results_df
                    st.session_state['audit'] = audit

            if 'results' in st.session_state:
                render_scanner_line()
                render_hud_header(4, "Mission Results")

                results_df = st.session_state['results']
                display_summary_metrics(results_df)

                st.markdown("<br>", unsafe_allow_html=True)

                # Results table - v2: added risk_level and recommended_send_time
                display_cols = ['player_id', 'matched_rule', 'decision', 'confidence',
                               'risk_level', 'recommended_send_time', 'explanation']

                st.markdown("### 📊 Recommendations")
                st.dataframe(
                    results_df[display_cols],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "player_id": "Player",
                        "matched_rule": "Rule",
                        "decision": "Decision",
                        "confidence": "Confidence",
                        "risk_level": "Risk",
                        "recommended_send_time": st.column_config.TextColumn("Send Time", width="medium"),
                        "explanation": st.column_config.TextColumn("Explanation", width="large")
                    }
                )

                # Download
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    csv_out = results_df[display_cols].to_csv(index=False)
                    st.download_button(
                        "📥 EXPORT RESULTS",
                        data=csv_out,
                        file_name="nexus_recommendations_v2.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

                # Audit
                with st.expander("📝 Audit Log"):
                    st.json(st.session_state['audit'])

        else:
            st.markdown("""
            <div class="info-panel">
                <p>👆 Upload a CSV file to begin. Sample file: <code>sample.csv</code></p>
            </div>
            """, unsafe_allow_html=True)

    with tab2:
        render_rule_builder()


if __name__ == "__main__":
    main()
