import streamlit as st
import pandas as pd

# 1. Page Configuration
st.set_page_config(
    page_title="NFL Equity Lab | Predictive Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

SHEET_ID = "1eH-bWkyFZyS4ygVn_Vmn_LxcplXLb4AvqnmAWaARzSs"

# Official NFL Team Logos & Primary Hex Colors
TEAM_META = {
    "ARI": ("https://espncdn.com", "#97233F"),
    "ATL": ("https://espncdn.com", "#A71930"),
    "BAL": ("https://espncdn.com", "#241773"),
    "BUF": ("https://espncdn.com", "#00338D"),
    "CAR": ("https://espncdn.com", "#0085CA"),
    "CHI": ("https://espncdn.com", "#C83803"),
    "CIN": ("https://espncdn.com", "#FB4F14"),
    "CLE": ("https://espncdn.com", "#FF3C00"),
    "DAL": ("https://espncdn.com", "#041E42"),
    "DEN": ("https://espncdn.com", "#FB4F14"),
    "DET": ("https://espncdn.com", "#0076B6"),
    "GB":  ("https://espncdn.com",  "#203731"),
    "HOU": ("https://espncdn.com", "#03202F"),
    "IND": ("https://espncdn.com", "#002C5F"),
    "JAX": ("https://espncdn.com", "#006778"),
    "KC":  ("https://espncdn.com",  "#E31837"),
    "LA":  ("https://espncdn.com", "#003594"),
    "LAC": ("https://espncdn.com", "#0080C6"),
    "LV":  ("https://espncdn.com",  "#A5ACAF"),
    "MIA": ("https://espncdn.com", "#008E97"),
    "MIN": ("https://espncdn.com", "#4F2683"),
    "NE":  ("https://espncdn.com",  "#002244"),
    "NO":  ("https://espncdn.com",  "#D3BC8D"),
    "NYG": ("https://espncdn.com", "#0B2265"),
    "NYJ": ("https://espncdn.com", "#125740"),
    "PHI": ("https://espncdn.com", "#004C54"),
    "PIT": ("https://espncdn.com", "#FFB612"),
    "SEA": ("https://espncdn.com", "#69BE28"),
    "SF":  ("https://espncdn.com",  "#AA0000"),
    "TB":  ("https://espncdn.com",  "#D50A0A"),
    "TEN": ("https://espncdn.com", "#4B92DB"),
    "WAS": ("https://espncdn.com", "#5A1414"),
}

def get_logo(team):
    return TEAM_META.get(team, ("https://espncdn.com", "#3b82f6"))[0]

def get_color(team):
    return TEAM_META.get(team, ("", "#3b82f6"))[1]

# 2. High-Contrast Modern CSS (Vibrant Gradients + Glassmorphism + Crisp Fonts)
st.markdown("""
<style>
    @import url('https://googleapis.com');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Deep Obsidian Background with Subtle Radial Glow */
    .stApp {
        background: radial-gradient(circle at 15% 0%, #111d38 0%, #070b14 45%, #05070e 100%);
        color: #f1f5f9;
    }

    /* Hide Streamlit Default Header/Footer Clutter */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {background: transparent !important;}

    /* Sleek Neon-Accented Hero Banner */
    .hero-banner {
        background: linear-gradient(120deg, rgba(17, 25, 45, 0.9) 0%, rgba(15, 23, 42, 0.85) 100%);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-left: 5px solid #00f5d4;
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 24px;
        box-shadow: 0 20px 40px -15px rgba(0, 0, 0, 0.7);
    }
    .hero-badge {
        display: inline-block;
        background: linear-gradient(90deg, rgba(0, 245, 212, 0.15), rgba(59, 130, 246, 0.15));
        border: 1px solid rgba(0, 245, 212, 0.4);
        color: #00f5d4;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 10px;
        text-transform: uppercase;
    }
    .hero-title {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #38bdf8 55%, #00f5d4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        letter-spacing: -1px;
    }
    .hero-sub {
        color: #94a3b8;
        font-size: 1rem;
        margin-top: 6px;
    }

    /* Custom KPI Cards with Glowing Top Accent */
    .kpi-card {
        background: rgba(15, 23, 42, 0.75);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 14px;
        padding: 18px 20px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: rgba(56, 189, 248, 0.5);
    }
    .kpi-label {
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #94a3b8;
        margin-bottom: 8px;
    }
    .kpi-main {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .kpi-value {
        font-size: 1.55rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.1;
    }
    .kpi-pill {
        display: inline-block;
        margin-top: 8px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 6px;
    }

    /* Pill Navigation Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background: rgba(15, 23, 42, 0.8);
        padding: 8px;
        border-radius: 14px;
        border: 1px solid rgba(148, 163, 184, 0.15);
        margin-bottom: 16px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: 600;
        color: #94a3b8;
        border: none !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #2563eb 0%, #0ea5e9 100%) !important;
        color: #ffffff !important;
        box-shadow: 0 4px 15px rgba(37, 99, 235, 0.45);
    }

    /* Matchup Card Styling */
    .match-card {
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 14px;
        padding: 18px 22px;
        margin-bottom: 14px;
    }
    .match-card-edge {
        border: 1px solid rgba(16, 185, 129, 0.6);
        box-shadow: 0 0 20px rgba(16, 185, 129, 0.12);
    }
    .mono {
        font-family: 'JetBrains Mono', monospace;
    }
</style>
""", unsafe_allow_html=True)

# 3. Data Loader
@st.cache_data(ttl=300)
def load_tab(tab_name):
    encoded_tab = tab_name.replace(" ", "%20").replace("&", "%26")
    host = ".".join(["docs", "google", "com"])
    url = f"https://{host}/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={encoded_tab}"
    return pd.read_csv(url)

# 4. Hero Section + Refresh Button
col_hero, col_btn = st.columns([5, 1])
with col_hero:
    st.markdown("""
    <div class="hero-banner">
        <div class="hero-badge">⚡ 2026–27 LIVE ANALYTICS ENGINE</div>
        <div class="hero-title">NFL EQUITY LAB</div>
        <div class="hero-sub">Elo Power Ratings • Quarterback Efficiency • 10,000-Run Monte Carlo Odds • Vegas Line Edges</div>
    </div>
    """, unsafe_allow_html=True)

with col_btn:
    st.write("")
    st.write("")
    if st.button("🔄 Sync Live Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# Load Datasets
try:
    df_ranks = load_tab("Power Rankings")
    df_mc = load_tab("Playoff & SB LXI Odds")
    df_qb = load_tab("QB Elo Leaderboard")
    df_risk = load_tab("4th Down Risk Report")
    data_loaded = True
except Exception as e:
    st.error(f"Error connecting to Google Sheet: {e}")
    data_loaded = False

# 5. Vibrant KPI Cards with Logos
if data_loaded:
    t1 = df_ranks.iloc[0]
    sb1 = df_mc.iloc[0]
    qb1 = df_qb.iloc[0]
    rk1 = df_risk.iloc[0]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
        <div class="kpi-card" style="border-top: 3px solid #38bdf8;">
            <div class="kpi-label">🏆 #1 Power Rating</div>
            <div class="kpi-main">
                <img src="{get_logo(t1['Team'])}" width="44">
                <div class="kpi-value">{t1['Team']}</div>
            </div>
            <div class="kpi-pill" style="background: rgba(56, 189, 248, 0.15); color: #38bdf8;">{t1['Final_Rating']} ELO</div>
        </div>
        """, unsafe_allow_html=True)

    with k2:
        st.markdown(f"""
        <div class="kpi-card" style="border-top: 3px solid #00f5d4;">
            <div class="kpi-label">🎲 Super Bowl LXI Favorite</div>
            <div class="kpi-main">
                <img src="{get_logo(sb1['Team'])}" width="44">
                <div class="kpi-value">{sb1['Team']}</div>
            </div>
            <div class="kpi-pill" style="background: rgba(0, 245, 212, 0.15); color: #00f5d4;">{sb1['Win_SB_LXI%']}% TITLE ODDS</div>
        </div>
        """, unsafe_allow_html=True)

    with k3:
        st.markdown(f"""
        <div class="kpi-card" style="border-top: 3px solid #a855f7;">
            <div class="kpi-label">🎯 Top Quarterback Elo</div>
            <div class="kpi-main">
                <img src="{get_logo(qb1['Team'])}" width="44">
