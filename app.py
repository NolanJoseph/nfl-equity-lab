import streamlit as st
import pandas as pd

# 1. Page Configuration
st.set_page_config(
    page_title="NFL Equity Lab | Predictive Analytics",
    page_icon="🏈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

SHEET_ID = "1eH-bWkyFZyS4ygVn_Vmn_LxcplXLb4AvqnmAWaARzSs"

# 2. Custom Sleek Dark-Mode CSS Styling
st.markdown("""
<style>
    .stApp {
        background-color: #0b0f19;
        color: #f8fafc;
    }
    .hero-box {
        background: linear-gradient(135deg, #111827 0%, #1e293b 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 24px 28px;
        margin-bottom: 20px;
    }
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #ffffff;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-sub {
        font-size: 1rem;
        color: #94a3b8;
        margin-top: 6px;
        margin-bottom: 0;
    }
    div[data-testid="metric-container"] {
        background-color: #111827;
        border: 1px solid #1e293b;
        border-radius: 10px;
        padding: 14px 18px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #111827;
        padding: 6px;
        border-radius: 10px;
        border: 1px solid #1e293b;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 18px;
        font-weight: 600;
        color: #94a3b8;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2563eb !important;
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# 3. Data Loader with Caching (makes tab switching instantaneous)
@st.cache_data(ttl=300)
def load_tab(tab_name):
    encoded_tab = tab_name.replace(" ", "%20").replace("&", "%26")
    host = ".".join(["docs", "google", "com"])
    url = f"https://{host}/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={encoded_tab}"
    return pd.read_csv(url)

def highlight_edges(val):
    if isinstance(val, str) and "VALUE:" in val:
        return "background-color: rgba(16, 185, 129, 0.2); color: #34d399; font-weight: 700;"
    return "color: #94a3b8;"

# 4. Hero Header
st.markdown("""
<div class="hero-box">
    <p class="hero-title">🏈 NFL EQUITY LAB</p>
    <p class="hero-sub">2026–27 Elo Power Ratings • Quarterback Efficiency • 10,000-Run Monte Carlo Odds • Vegas Market Edges</p>
</div>
""", unsafe_allow_html=True)

# Load Core Datasets
try:
    df_ranks = load_tab("Power Rankings")
    df_mc = load_tab("Playoff & SB LXI Odds")
    df_qb = load_tab("QB Elo Leaderboard")
    df_risk = load_tab("4th Down Risk Report")
    data_loaded = True
except Exception as e:
    st.error(f"Error connecting to Google Sheet: {e}")
    data_loaded = False

# 5. Top KPI Highlight Cards
if data_loaded:
    top_team = df_ranks.iloc[0]
    sb_fav = df_mc.iloc[0]
    top_qb = df_qb.iloc[0]
    top_coach = df_risk.iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Power Rating #1", f"{top_team['Team']}", f"{top_team['Final_Rating']} Rating")
    c2.metric("Super Bowl LXI Favorite", f"{sb_fav['Team']}", f"{sb_fav['Win_SB_LXI%']}% Title Odds")
    c3.metric("Top Quarterback Elo", f"{top_qb['Quarterback']} ({top_qb['Team']})", f"+{top_qb['QB_Elo_Value']} QB Elo")
    c4.metric("Best 4th-Down Decision Team", f"{top_coach['posteam']}", f"+{top_coach['Total_WP_Gained%']}% WP Gained")
    st.write("")

# 6. Sleek Navigation Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏆 Power Rankings",
    "🎯 Weekly Predictions & Edges",
    "🎲 Super Bowl LXI Odds",
    "⚡ Live Matchup Simulator",
    "📊 QB & 4th-Down Lab"
])

with tab1:
    st.subheader("2026–27 Composite Power Rankings")
    if data_loaded:
        st.dataframe(
            df_ranks,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Rank": st.column_config.NumberColumn("#", format="%d", width="small"),
                "Final_Rating": st.column_config.ProgressColumn(
                    "Composite Rating",
                    format="%.1f",
                    min_value=1300,
                    max_value=1750,
                ),
                "Base_Elo": st.column_config.NumberColumn("Base Elo", format="%.1f"),
                "Weighted_EPA_Bonus": st.column_config.NumberColumn("Efficiency Bonus", format="%+.1f"),
                "QB_Elo_Value": st.column_config.NumberColumn("Active QB Elo", format="%+.1f"),
            }
        )

with tab2:
    col_head, col_input = st.columns([3, 1])
    with col_head:
        st.subheader("Model vs. Vegas Line Edge Finder")
        st.caption("Green highlights indicate games where NFL Equity Lab finds a 3.0+ point edge over Vegas.")
    with col_input:
        week_num = st.number_input("NFL Week", min_value=1, max_value=22, value=15)

    try:
        df_week = load_tab(f"Week {week_num} Predictions & Edge")
        styled_week = df_week.style.map(highlight_edges, subset=["Market_Signal"])
        st.dataframe(styled_week, use_container_width=True, hide_index=True)
    except Exception:
        st.info(f"No tab published yet for Week {week_num}. Run your Colab notebook to sync that week.")

with tab3:
    st.subheader("10,000-Run Monte Carlo Playoff & Super Bowl LXI Projections")
    if data_loaded:
        conf_filter = st.radio("Filter Conference:", ["All NFL", "AFC", "NFC"], horizontal=True)
        mc_view = df_mc if conf_filter == "All NFL" else df_mc[df_mc["Conf"] == conf_filter]
        st.dataframe(
            mc_view,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Rank": st.column_config.NumberColumn("#", format="%d", width="small"),
                "Proj_Wins": st.column_config.NumberColumn("Proj. Wins", format="%.1f"),
                "Playoff%": st.column_config.ProgressColumn("Make Playoffs", format="%.1f%%", min_value=0, max_value=100),
                "Win_Div%": st.column_config.ProgressColumn("Win Division", format="%.1f%%", min_value=0, max_value=100),
                "Win_SB_LXI%": st.column_config.ProgressColumn("Win Super Bowl LXI", format="%.1f%%", min_value=0, max_value=40),
            }
        )

with tab4:
    st.subheader("Interactive Head-to-Head Matchup Simulator")
    st.caption("Test custom matchups, neutral fields, or starting quarterback injuries using live ratings.")
    if data_loaded:
        teams_list = sorted(df_ranks["Team"].tolist())
        ratings_map = dict(zip(df_ranks["Team"], df_ranks["Final_Rating"]))

        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            away_t = st.selectbox("Away Team", teams_list, index=0)
            away_qb_out = st.checkbox(f"{away_t} Starting QB Out (-65 Elo)")
        with sc2:
            home_t = st.selectbox("Home Team", teams_list, index=1)
            home_qb_out = st.checkbox(f"{home_t} Starting QB Out (-65 Elo)")
        with sc3:
            neutral = st.checkbox("Neutral Field (No +48 Home Advantage)")
            rest_diff = st.slider("Rest Advantage (Home minus Away days)", -7, 7, 0)

        if away_t == home_t:
            st.warning("Select two different teams to simulate a matchup.")
        else:
            r_home = ratings_map[home_t] - (65 if home_qb_out else 0)
            r_away = ratings_map[away_t] - (65 if away_qb_out else 0)
            hfa = 0 if neutral else 48
            diff = (r_home + hfa + (rest_diff * 3.5)) - r_away
            home_wp = 1 / (1 + 10 ** (-diff / 400))
            spread = diff / 25.0
            spread_txt = f"{home_t} -{abs(spread):.1f}" if spread > 0 else (f"{away_t} -{abs(spread):.1f}" if spread < 0 else "Pick'em (0.0)")

            st.divider()
            m1, m2, m3 = st.columns(3)
            m1.metric(f"{away_t} Win Probability", f"{(1 - home_wp)*100:.1f}%")
            m2.metric(f"{home_t} Win Probability", f"{home_wp*100:.1f}%")
            m3.metric("Projected Point Spread", spread_txt)

with tab5:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Quarterback Elo Leaderboard")
        if data_loaded:
            st.dataframe(
                df_qb,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Rank": st.column_config.NumberColumn("#", format="%d", width="small"),
                    "QB_Elo_Value": st.column_config.NumberColumn("QB Elo Impact", format="%+.1f"),
                    "EPA_per_Play": st.column_config.NumberColumn("EPA / Dropback", format="%+.3f"),
                    "CPOE": st.column_config.NumberColumn("CPOE %", format="%+.1f%%"),
                }
            )
    with col2:
        st.subheader("4th-Down Coaching Risk Equity")
        if data_loaded:
            st.dataframe(
                df_risk,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Rank": st.column_config.NumberColumn("#", format="%d", width="small"),
                    "Total_WP_Gained%": st.column_config.NumberColumn("Net WP Gained", format="%+.1f%%"),
                    "Conversion%": st.column_config.NumberColumn("Conv. %", format="%.1f%%"),
                }
            )
