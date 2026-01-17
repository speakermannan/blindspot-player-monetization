"""
app.py - Mini Agent: Player Intelligence Platform
Version 1.0 - Gaming/Enterprise UI Redesign

A visually stunning interface combining enterprise-grade analytics
with video game aesthetics.
"""

import streamlit as st
import pandas as pd
from agent_logic import analyze_dataframe, write_audit_log, get_recommendation_summary

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="NEXUS • Player Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS - DARK GAMING THEME WITH NEON ACCENTS
# ============================================================

def inject_custom_css():
    st.markdown("""
    <style>
    /* ===== IMPORTS ===== */
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800;900&family=Rajdhani:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600&display=swap');

    /* ===== ROOT VARIABLES ===== */
    :root {
        --bg-primary: #0a0a0f;
        --bg-secondary: #12121a;
        --bg-card: #1a1a2e;
        --bg-card-hover: #242442;
        --neon-cyan: #00f5ff;
        --neon-magenta: #ff00ff;
        --neon-purple: #b829ff;
        --neon-green: #00ff88;
        --neon-orange: #ff6b35;
        --neon-yellow: #ffd700;
        --text-primary: #ffffff;
        --text-secondary: #a0a0b0;
        --text-muted: #606070;
        --border-glow: rgba(0, 245, 255, 0.3);
        --gradient-cyber: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --gradient-neon: linear-gradient(135deg, #00f5ff 0%, #ff00ff 100%);
        --gradient-fire: linear-gradient(135deg, #ff6b35 0%, #f7931e 100%);
    }

    /* ===== MAIN CONTAINER ===== */
    .stApp {
        background: linear-gradient(180deg, #0a0a0f 0%, #0f0f1a 50%, #0a0a0f 100%);
    }

    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ===== SIDEBAR ===== */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #12121a 0%, #1a1a2e 100%);
        border-right: 1px solid rgba(0, 245, 255, 0.2);
    }

    [data-testid="stSidebar"] .stMarkdown {
        color: #a0a0b0;
    }

    /* ===== TYPOGRAPHY ===== */
    h1, h2, h3 {
        font-family: 'Orbitron', monospace !important;
        color: #ffffff !important;
        text-transform: uppercase;
        letter-spacing: 2px;
    }

    h1 {
        background: linear-gradient(135deg, #00f5ff 0%, #ff00ff 50%, #00f5ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 2.5rem !important;
        font-weight: 800 !important;
        text-shadow: 0 0 30px rgba(0, 245, 255, 0.5);
        animation: glow 2s ease-in-out infinite alternate;
    }

    @keyframes glow {
        from { filter: drop-shadow(0 0 5px #00f5ff); }
        to { filter: drop-shadow(0 0 20px #00f5ff); }
    }

    p, span, div {
        font-family: 'Rajdhani', sans-serif !important;
    }

    /* ===== CUSTOM COMPONENTS ===== */
    .hero-banner {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        border: 1px solid rgba(0, 245, 255, 0.3);
        border-radius: 20px;
        padding: 40px;
        margin-bottom: 30px;
        position: relative;
        overflow: hidden;
    }

    .hero-banner::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, #00f5ff, #ff00ff, #00f5ff, transparent);
        animation: scan 3s linear infinite;
    }

    @keyframes scan {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }

    .logo-text {
        font-family: 'Orbitron', monospace;
        font-size: 3rem;
        font-weight: 900;
        background: linear-gradient(135deg, #00f5ff 0%, #ff00ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 50px rgba(0, 245, 255, 0.8);
        letter-spacing: 8px;
        margin: 0;
    }

    .tagline {
        font-family: 'Rajdhani', sans-serif;
        color: #a0a0b0;
        font-size: 1.2rem;
        letter-spacing: 4px;
        text-transform: uppercase;
        margin-top: 10px;
    }

    /* ===== STAT CARDS ===== */
    .stat-card {
        background: linear-gradient(145deg, #1a1a2e 0%, #242442 100%);
        border: 1px solid rgba(0, 245, 255, 0.2);
        border-radius: 16px;
        padding: 25px;
        text-align: center;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }

    .stat-card:hover {
        transform: translateY(-5px);
        border-color: #00f5ff;
        box-shadow: 0 10px 40px rgba(0, 245, 255, 0.2);
    }

    .stat-card::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #00f5ff, #ff00ff);
    }

    .stat-value {
        font-family: 'Orbitron', monospace;
        font-size: 2.5rem;
        font-weight: 700;
        color: #00f5ff;
        text-shadow: 0 0 20px rgba(0, 245, 255, 0.5);
    }

    .stat-value.magenta { color: #ff00ff; text-shadow: 0 0 20px rgba(255, 0, 255, 0.5); }
    .stat-value.green { color: #00ff88; text-shadow: 0 0 20px rgba(0, 255, 136, 0.5); }
    .stat-value.orange { color: #ff6b35; text-shadow: 0 0 20px rgba(255, 107, 53, 0.5); }

    .stat-label {
        font-family: 'Rajdhani', sans-serif;
        font-size: 0.9rem;
        color: #a0a0b0;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-top: 10px;
    }

    /* ===== RECOMMENDATION BADGES ===== */
    .rec-badge {
        display: inline-block;
        padding: 8px 16px;
        border-radius: 25px;
        font-family: 'Rajdhani', sans-serif;
        font-weight: 600;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .rec-discount {
        background: linear-gradient(135deg, rgba(0, 245, 255, 0.2) 0%, rgba(0, 245, 255, 0.1) 100%);
        border: 1px solid #00f5ff;
        color: #00f5ff;
    }

    .rec-premium {
        background: linear-gradient(135deg, rgba(255, 0, 255, 0.2) 0%, rgba(255, 0, 255, 0.1) 100%);
        border: 1px solid #ff00ff;
        color: #ff00ff;
    }

    .rec-none {
        background: linear-gradient(135deg, rgba(96, 96, 112, 0.2) 0%, rgba(96, 96, 112, 0.1) 100%);
        border: 1px solid #606070;
        color: #606070;
    }

    /* ===== CONFIDENCE INDICATORS ===== */
    .conf-high {
        color: #00ff88;
        text-shadow: 0 0 10px rgba(0, 255, 136, 0.5);
    }

    .conf-medium {
        color: #ffd700;
        text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
    }

    .conf-low {
        color: #ff6b35;
        text-shadow: 0 0 10px rgba(255, 107, 53, 0.5);
    }

    /* ===== BUTTONS ===== */
    .stButton > button {
        background: linear-gradient(135deg, #00f5ff 0%, #0099ff 100%) !important;
        color: #0a0a0f !important;
        font-family: 'Orbitron', monospace !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 2px !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 15px 30px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 5px 20px rgba(0, 245, 255, 0.4) !important;
    }

    .stButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 10px 40px rgba(0, 245, 255, 0.6) !important;
    }

    /* ===== FILE UPLOADER ===== */
    [data-testid="stFileUploader"] {
        background: linear-gradient(145deg, #1a1a2e 0%, #242442 100%);
        border: 2px dashed rgba(0, 245, 255, 0.3);
        border-radius: 16px;
        padding: 20px;
    }

    [data-testid="stFileUploader"]:hover {
        border-color: #00f5ff;
    }

    /* ===== DATA TABLES ===== */
    [data-testid="stDataFrame"] {
        background: #1a1a2e;
        border-radius: 12px;
        overflow: hidden;
    }

    /* ===== EXPANDER ===== */
    .streamlit-expanderHeader {
        background: linear-gradient(145deg, #1a1a2e 0%, #242442 100%) !important;
        border: 1px solid rgba(0, 245, 255, 0.2) !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        font-family: 'Rajdhani', sans-serif !important;
    }

    /* ===== METRICS ===== */
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #1a1a2e 0%, #242442 100%);
        border: 1px solid rgba(0, 245, 255, 0.2);
        border-radius: 12px;
        padding: 20px;
    }

    [data-testid="stMetricValue"] {
        font-family: 'Orbitron', monospace !important;
        color: #00f5ff !important;
    }

    [data-testid="stMetricLabel"] {
        font-family: 'Rajdhani', sans-serif !important;
        color: #a0a0b0 !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
    }

    /* ===== SLIDER ===== */
    .stSlider > div > div {
        background: #00f5ff !important;
    }

    /* ===== SECTION DIVIDER ===== */
    .section-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(0, 245, 255, 0.5), rgba(255, 0, 255, 0.5), rgba(0, 245, 255, 0.5), transparent);
        margin: 40px 0;
    }

    /* ===== GLOW EFFECTS ===== */
    .glow-box {
        box-shadow: 0 0 20px rgba(0, 245, 255, 0.3),
                    inset 0 0 20px rgba(0, 245, 255, 0.1);
    }

    /* ===== STEP INDICATORS ===== */
    .step-indicator {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 40px;
        height: 40px;
        background: linear-gradient(135deg, #00f5ff 0%, #0099ff 100%);
        border-radius: 50%;
        font-family: 'Orbitron', monospace;
        font-weight: 700;
        color: #0a0a0f;
        margin-right: 15px;
        box-shadow: 0 0 20px rgba(0, 245, 255, 0.5);
    }

    .step-title {
        font-family: 'Orbitron', monospace;
        font-size: 1.3rem;
        color: #ffffff;
        text-transform: uppercase;
        letter-spacing: 2px;
    }

    /* ===== SUCCESS/ERROR MESSAGES ===== */
    .stSuccess {
        background: linear-gradient(145deg, rgba(0, 255, 136, 0.1) 0%, rgba(0, 255, 136, 0.05) 100%) !important;
        border: 1px solid #00ff88 !important;
        color: #00ff88 !important;
    }

    .stError {
        background: linear-gradient(145deg, rgba(255, 107, 53, 0.1) 0%, rgba(255, 107, 53, 0.05) 100%) !important;
        border: 1px solid #ff6b35 !important;
    }

    /* ===== SCROLLBAR ===== */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }

    ::-webkit-scrollbar-track {
        background: #0a0a0f;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #00f5ff 0%, #ff00ff 100%);
        border-radius: 4px;
    }

    /* ===== DOWNLOAD BUTTON ===== */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #ff00ff 0%, #b829ff 100%) !important;
        color: #ffffff !important;
        font-family: 'Orbitron', monospace !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 12px !important;
        box-shadow: 0 5px 20px rgba(255, 0, 255, 0.4) !important;
    }

    .stDownloadButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 10px 40px rgba(255, 0, 255, 0.6) !important;
    }

    /* ===== MULTISELECT ===== */
    .stMultiSelect > div {
        background: #1a1a2e !important;
        border: 1px solid rgba(0, 245, 255, 0.3) !important;
        border-radius: 12px !important;
    }

    /* ===== INFO BOX ===== */
    .info-box {
        background: linear-gradient(145deg, rgba(0, 245, 255, 0.1) 0%, rgba(0, 245, 255, 0.05) 100%);
        border-left: 4px solid #00f5ff;
        border-radius: 0 12px 12px 0;
        padding: 20px;
        margin: 20px 0;
    }

    .info-box p {
        color: #a0a0b0;
        margin: 0;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================================
# CUSTOM HTML COMPONENTS
# ============================================================

def render_hero():
    """Render the hero banner with logo and tagline."""
    st.markdown("""
    <div class="hero-banner">
        <p class="logo-text">⚡ NEXUS</p>
        <p class="tagline">Player Intelligence Platform • Monetization Engine</p>
    </div>
    """, unsafe_allow_html=True)


def render_step_header(step_num: int, title: str):
    """Render a step header with number indicator."""
    st.markdown(f"""
    <div style="display: flex; align-items: center; margin: 30px 0 20px 0;">
        <div class="step-indicator">{step_num}</div>
        <span class="step-title">{title}</span>
    </div>
    """, unsafe_allow_html=True)


def render_section_divider():
    """Render a glowing section divider."""
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


def render_stat_card(value, label, color_class=""):
    """Render a stat card with value and label."""
    return f"""
    <div class="stat-card">
        <div class="stat-value {color_class}">{value}</div>
        <div class="stat-label">{label}</div>
    </div>
    """


def render_recommendation_badge(recommendation: str) -> str:
    """Return HTML for a recommendation badge."""
    if recommendation == "Offer 10% discount":
        return f'<span class="rec-badge rec-discount">💎 {recommendation}</span>'
    elif recommendation == "Premium bundle, no discount":
        return f'<span class="rec-badge rec-premium">👑 {recommendation}</span>'
    else:
        return f'<span class="rec-badge rec-none">— {recommendation}</span>'


def render_confidence_badge(confidence: str) -> str:
    """Return HTML for a confidence indicator."""
    if confidence == "High":
        return f'<span class="conf-high">● HIGH</span>'
    elif confidence == "Medium":
        return f'<span class="conf-medium">● MEDIUM</span>'
    else:
        return f'<span class="conf-low">● LOW</span>'


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def validate_csv(df: pd.DataFrame) -> tuple[bool, str]:
    """Validate that the uploaded CSV has all required columns."""
    required_columns = [
        'player_id',
        'last_purchase_days_ago',
        'total_spend',
        'sessions_last_7_days'
    ]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        return False, f"Missing required columns: {', '.join(missing)}"

    try:
        df['last_purchase_days_ago'] = df['last_purchase_days_ago'].astype(int)
        df['total_spend'] = df['total_spend'].astype(float)
        df['sessions_last_7_days'] = df['sessions_last_7_days'].astype(int)
    except ValueError as e:
        return False, f"Data type error: {str(e)}"

    return True, ""


def display_summary_metrics(df: pd.DataFrame):
    """Display summary metrics in custom stat cards."""
    summary = get_recommendation_summary(df)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(render_stat_card(len(df), "Total Players", ""), unsafe_allow_html=True)

    with col2:
        st.markdown(render_stat_card(
            summary.get("Offer 10% discount", 0),
            "Discount Offers",
            ""
        ), unsafe_allow_html=True)

    with col3:
        st.markdown(render_stat_card(
            summary.get("Premium bundle, no discount", 0),
            "Premium Targets",
            "magenta"
        ), unsafe_allow_html=True)

    with col4:
        st.markdown(render_stat_card(
            summary.get("No action", 0),
            "No Action",
            "orange"
        ), unsafe_allow_html=True)


# ============================================================
# SIDEBAR
# ============================================================

def render_sidebar():
    """Render the sidebar with instructions and rules."""
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 30px;">
            <p style="font-family: 'Orbitron', monospace; font-size: 1.5rem;
               background: linear-gradient(135deg, #00f5ff 0%, #ff00ff 100%);
               -webkit-background-clip: text; -webkit-text-fill-color: transparent;
               font-weight: 700; letter-spacing: 3px;">
               ⚡ NEXUS
            </p>
            <p style="color: #606070; font-size: 0.8rem; letter-spacing: 2px;">v1.0.0</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 📋 MISSION BRIEF")
        st.markdown("""
        <div class="info-box">
        <p><strong>1.</strong> Upload player intel (CSV)</p>
        <p><strong>2.</strong> Verify data integrity</p>
        <p><strong>3.</strong> Execute analysis protocol</p>
        <p><strong>4.</strong> Deploy recommendations</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 📊 REQUIRED INTEL")
        st.code("""
player_id          (string)
last_purchase_days (int)
total_spend        (float)
sessions_7_days    (int)
        """, language=None)

        render_section_divider()

        st.markdown("### ⚔️ DECISION MATRIX")

        st.markdown("""
        <div style="background: linear-gradient(145deg, rgba(0, 245, 255, 0.1), rgba(0, 245, 255, 0.05));
             border-left: 3px solid #00f5ff; padding: 15px; border-radius: 0 8px 8px 0; margin: 10px 0;">
            <p style="color: #00f5ff; font-weight: 600; margin: 0;">💎 DISCOUNT PROTOCOL</p>
            <p style="color: #a0a0b0; font-size: 0.85rem; margin: 5px 0 0 0;">
            Last purchase ≥ 14 days<br/>AND sessions ≥ 3/week</p>
        </div>

        <div style="background: linear-gradient(145deg, rgba(255, 0, 255, 0.1), rgba(255, 0, 255, 0.05));
             border-left: 3px solid #ff00ff; padding: 15px; border-radius: 0 8px 8px 0; margin: 10px 0;">
            <p style="color: #ff00ff; font-weight: 600; margin: 0;">👑 PREMIUM PROTOCOL</p>
            <p style="color: #a0a0b0; font-size: 0.85rem; margin: 5px 0 0 0;">
            Top 5% spender tier</p>
        </div>

        <div style="background: linear-gradient(145deg, rgba(96, 96, 112, 0.1), rgba(96, 96, 112, 0.05));
             border-left: 3px solid #606070; padding: 15px; border-radius: 0 8px 8px 0; margin: 10px 0;">
            <p style="color: #606070; font-weight: 600; margin: 0;">— STANDBY</p>
            <p style="color: #a0a0b0; font-size: 0.85rem; margin: 5px 0 0 0;">
            No intervention required</p>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():
    """Main application function."""

    # Inject custom CSS
    inject_custom_css()

    # Render sidebar
    render_sidebar()

    # ---- HERO SECTION ----
    render_hero()

    # ---- FILE UPLOAD SECTION ----
    render_step_header(1, "Upload Intel")

    uploaded_file = st.file_uploader(
        "Drop your player data file here",
        type=['csv'],
        help="Upload a CSV file with player intelligence data"
    )

    # ---- PROCESS UPLOAD ----
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
        except Exception as e:
            st.error(f"⚠️ INTEL CORRUPTED: {str(e)}")
            return

        is_valid, error_msg = validate_csv(df)

        if not is_valid:
            st.error(f"⚠️ VALIDATION FAILED: {error_msg}")
            st.markdown("""
            <div class="info-box">
                <p>Check the sidebar for required data format specifications.</p>
            </div>
            """, unsafe_allow_html=True)
            return

        st.success(f"✅ INTEL LOADED: {len(df)} player profiles detected")

        render_section_divider()

        # ---- DATA PREVIEW SECTION ----
        render_step_header(2, "Intel Preview")

        preview_rows = st.slider(
            "Records to display",
            min_value=5,
            max_value=min(50, len(df)),
            value=min(10, len(df))
        )

        st.dataframe(
            df.head(preview_rows),
            use_container_width=True,
            hide_index=True
        )

        with st.expander("📈 STATISTICAL ANALYSIS"):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**💰 Spend Distribution**")
                st.dataframe(df['total_spend'].describe(), use_container_width=True)
            with col2:
                st.markdown("**🎮 Session Activity**")
                st.dataframe(df['sessions_last_7_days'].describe(), use_container_width=True)

        render_section_divider()

        # ---- ANALYZE SECTION ----
        render_step_header(3, "Execute Analysis")

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            analyze_clicked = st.button(
                "⚡ INITIATE ANALYSIS PROTOCOL",
                type="primary",
                use_container_width=True
            )

        if analyze_clicked:
            with st.spinner("🔄 Processing player intelligence..."):
                results_df = analyze_dataframe(df)
                audit_entry = write_audit_log(uploaded_file.name, results_df)

            st.session_state['results'] = results_df
            st.session_state['audit'] = audit_entry

        # ---- RESULTS SECTION ----
        if 'results' in st.session_state:
            render_section_divider()
            render_step_header(4, "Mission Results")

            results_df = st.session_state['results']

            # Summary metrics
            display_summary_metrics(results_df)

            st.markdown("<br>", unsafe_allow_html=True)

            # Filter options
            st.markdown("### 🎯 Filter Results")
            filter_recommendation = st.multiselect(
                "Select recommendation types:",
                options=["Offer 10% discount", "Premium bundle, no discount", "No action"],
                default=["Offer 10% discount", "Premium bundle, no discount", "No action"]
            )

            filtered_df = results_df[results_df['recommendation'].isin(filter_recommendation)]

            # Create display dataframe with styled badges
            display_df = filtered_df[[
                'player_id',
                'last_purchase_days_ago',
                'total_spend',
                'sessions_last_7_days',
                'recommendation',
                'confidence',
                'explanation'
            ]].copy()

            display_df.columns = [
                'PLAYER ID',
                'DAYS SINCE PURCHASE',
                'TOTAL SPEND ($)',
                'SESSIONS (7D)',
                'RECOMMENDATION',
                'CONFIDENCE',
                'ANALYSIS'
            ]

            st.markdown("### 📊 Recommendation Matrix")
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "TOTAL SPEND ($)": st.column_config.NumberColumn(format="$%.2f"),
                    "RECOMMENDATION": st.column_config.TextColumn(width="medium"),
                    "CONFIDENCE": st.column_config.TextColumn(width="small"),
                    "ANALYSIS": st.column_config.TextColumn(width="large"),
                }
            )

            # Download section
            st.markdown("<br>", unsafe_allow_html=True)
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                csv_output = filtered_df[[
                    'player_id', 'recommendation', 'confidence', 'explanation'
                ]].to_csv(index=False)

                st.download_button(
                    label="📥 EXPORT INTEL REPORT",
                    data=csv_output,
                    file_name="nexus_recommendations.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            # Audit log
            render_section_divider()
            with st.expander("📝 AUDIT LOG ENTRY"):
                st.json(st.session_state['audit'])
                st.markdown("""
                <div class="info-box">
                    <p>Full audit trail saved to: <code>./audit_log.jsonl</code></p>
                </div>
                """, unsafe_allow_html=True)

    else:
        st.markdown("""
        <div class="info-box">
            <p>👆 Upload a CSV file to begin analysis. A <code>sample.csv</code> is included for testing.</p>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# RUN THE APP
# ============================================================

if __name__ == "__main__":
    main()
