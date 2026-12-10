import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="NFL Equity Lab | Predictive Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

SHEET_ID = "1eH-bWkyFZyS4ygVn_Vmn_LxcplXLb4AvqnmAWaARzSs"

LOGO_SLUGS = {
    "ARI": "ari", "ATL": "atl", "BAL": "bal", "BUF": "buf",
    "CAR": "car", "CHI": "chi", "CIN": "cin", "CLE": "cle",
    "DAL": "dal", "DEN": "den", "DET": "det", "GB": "gb",
    "HOU": "hou", "IND": "ind", "JAX": "jax", "KC": "kc",
    "LA": "lar", "LAC": "lac", "LV": "lv", "MIA": "mia",
    "MIN": "min", "NE": "ne", "NO": "no", "NYG": "nyg",
    "NYJ": "nyj", "PHI": "phi", "PIT": "pit", "SEA": "sea",
    "SF": "sf", "TB": "tb", "TEN": "ten", "WAS": "wsh"
}

def get_logo(team):
    slug = LOGO_SLUGS.get(team, "nfl")
    cdn = ".".join(["a", "espncdn", "com"])
    return f"https://{cdn}/i/teamlogos/nfl/500/{slug}.png"

st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at 15% 0%, #111d38 0%, #070b14 45%, #05070e 100%);
    color: #ffffff !important;
}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {background: transparent !important;}

h1, h2, h3, h4, h5, h6, p, span, label, div {
    color: #ffffff;
}
[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 800 !important;
}
[data-testid="stMetricLabel"] p {
    color: #cbd5e1 !important;
    font-weight: 600 !important;
}
[data-testid="stCaptionContainer"] p {
    color: #cbd5e1 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: rgba(15, 23, 42, 0.92);
    border: 1px solid rgba(56, 189, 248, 0.35);
    border-radius: 14px;
    padding: 14px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    background: rgba(15, 23, 42, 0.9);
    padding: 8px;
    border-radius: 14px;
    border: 1px solid rgba(148, 163, 184, 0.25);
    margin-bottom: 16px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    padding: 10px 20px;
    font-weight: 600;
    color: #e2e8f0 !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, #2563eb 0%, #0ea5e9 100%) !important;
    color: #ffffff !important;
    box-shadow: 0 4px 15px rgba(37, 99, 235, 0.45);
}

.stButton > button {
    background-color: #1e293b !important;
    color: #ffffff !important;
    border: 1px solid #38bdf8 !important;
    font-weight: 700 !important;
}
.stButton > button:hover {
    background-color: #2563eb !important;
    color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

    margin-bottom: 16px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    padding: 10px 20px;
    font-weight: 600;
    color: #e2e8f0 !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, #2563eb 0%, #0ea5e9 100%) !important;
    color: #ffffff !important;
    box-shadow: 0 4px 15px rgba(37, 99, 235, 0.45);
}

/* Sync Button Styling */
.stButton > button {
    background-color: #1e293b !important;
    color: #ffffff !important;
    border: 1px solid #38bdf8 !important;
    font-weight: 700 !important;
}
.stButton > button:hover {
    background-color: #2563eb !important;
    color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

.stApp {
    background: radial-gradient(circle at 15% 0%, #111d38 0%, #070b14 45%, #05070e 100%);
    color: #f1f5f9;
}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {background: transparent !important;}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 14px;
    padding: 14px;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    background: rgba(15, 23, 42, 0.85);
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
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, #2563eb 0%, #0ea5e9 100%) !important;
    color: #ffffff !important;
    box-shadow: 0 4px 15px rgba(37, 99, 235, 0.45);
}
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_tab(tab_name):
    encoded_tab = tab_name.replace(" ", "%20").replace("&", "%26")
    host = ".".join(["docs", "google", "com"])
    url = f"https://{host}/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={encoded_tab}"
    return pd.read_csv(url)

with st.container(border=True):
    h_col1, h_col2 = st.columns([5, 1])
    with h_col1:
        st.title("⚡ NFL EQUITY LAB")
        st.caption("2026–27 Elo Power Ratings • Quarterback Efficiency • 10,000-Run Monte Carlo Odds • Vegas Line Edges")
    with h_col2:
        st.write("")
        if st.button("🔄 Sync Live Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

try:
    df_ranks = load_tab("Power Rankings")
    df_mc = load_tab("Playoff & SB LXI Odds")
    df_qb = load_tab("QB Elo Leaderboard")
    df_risk = load_tab("4th Down Risk Report")
    data_loaded = True
except Exception as e:
    st.error(f"Error connecting to Google Sheet: {e}")
    data_loaded = False

if data_loaded:
    t1 = df_ranks.iloc[0]
    sb1 = df_mc.iloc[0]
    qb1 = df_qb.iloc[0]
    rk1 = df_risk.iloc[0]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        with st.container(border=True):
            c_img, c_txt = st.columns([1, 3])
            c_img.image(get_logo(t1["Team"]), width=48)
            c_txt.metric("🏆 #1 Power Rating", t1["Team"], f"{t1['Final_Rating']} Elo")
    with k2:
        with st.container(border=True):
            c_img, c_txt = st.columns([1, 3])
            c_img.image(get_logo(sb1["Team"]), width=48)
            c_txt.metric("🎲 Super Bowl LXI Fav", sb1["Team"], f"{sb1['Win_SB_LXI%']}% Odds")
    with k3:
        with st.container(border=True):
            c_img, c_txt = st.columns([1, 3])
            c_img.image(get_logo(qb1["Team"]), width=48)
            c_txt.metric("🎯 Top QB Elo", qb1["Quarterback"], f"+{qb1['QB_Elo_Value']} Elo")
    with k4:
        with st.container(border=True):
            c_img, c_txt = st.columns([1, 3])
            c_img.image(get_logo(rk1["posteam"]), width=48)
            c_txt.metric("🧠 Top 4th-Down Team", rk1["posteam"], f"+{rk1['Total_WP_Gained%']}% WP")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏆 Power Rankings",
    "🎯 Weekly Matchups & Edges",
    "🎲 Super Bowl LXI Odds",
    "⚡ Live Matchup Lab",
    "📊 QB & 4th-Down Metrics"
])

with tab1:
    st.subheader("2026–27 Composite Power Rankings")
    if data_loaded:
        df_r_display = df_ranks.copy()
        df_r_display.insert(1, "Logo", df_r_display["Team"].apply(get_logo))
        st.dataframe(
            df_r_display,
            use_container_width=True,
            hide_index=True,
            height=680,
            column_config={
                "Rank": st.column_config.NumberColumn("#", format="%d", width="small"),
                "Logo": st.column_config.ImageColumn("", width="small"),
                "Team": st.column_config.TextColumn("Team", width="small"),
                "Final_Rating": st.column_config.ProgressColumn("Composite Rating", format="%.1f", min_value=1300, max_value=1750),
                "Base_Elo": st.column_config.NumberColumn("Base Elo", format="%.1f"),
                "Weighted_EPA_Bonus": st.column_config.NumberColumn("Efficiency Bonus", format="%+.1f"),
                "QB_Elo_Value": st.column_config.NumberColumn("Active QB Elo", format="%+.1f"),
            }
        )


with tab2:
    c_head, c_wk = st.columns([3, 1])
    with c_head:
        st.subheader("Weekly Slate & Vegas Line Edge Finder")
        st.caption("Highlights games where NFL Equity Lab spots a 3.0+ point edge against Vegas.")
    with c_wk:
        week_num = st.number_input("NFL Week", min_value=1, max_value=22, value=15)

    try:
        df_week = load_tab(f"Week {week_num} Predictions & Edge")
        for _, row in df_week.iterrows():
            away, home = row["Away"], row["Home"]
            is_edge = "VALUE:" in str(row["Market_Signal"])
            with st.container(border=True):
                m1, m2, m3, m4, m5 = st.columns([1.2, 2.5, 2, 1.5, 1.8])
                with m1:
                    st.caption(f"📅 {row['Date']}")
                    if is_edge:
                        st.success(f"🔥 {row['Market_Signal']}")
                    else:
                        st.info("Aligned")
                with m2:
                    tc1, tc2, tc3 = st.columns([1, 1, 2])
                    tc1.image(get_logo(away), width=36)
                    tc2.image(get_logo(home), width=36)
                    tc3.markdown(f"**{away} @ {home}**")
                with m3:
                    st.metric("Win Probability", f"{home} {row['Home_Win%']}", f"{away} {row['Away_Win%']}", delta_color="off")
                with m4:
                    st.metric("Model Spread", row["Model_Spread"], f"Edge: {row['Point_Edge']} pts")
                with m5:
                    st.metric("Vegas Line", row["Vegas_Spread"])
    except Exception:
        st.info(f"No schedule tab published yet for Week {week_num}. Run your Colab notebook to sync that week.")

with tab3:
    st.subheader("10,000-Run Monte Carlo Playoff & Super Bowl LXI Odds")
    if data_loaded:
        conf_filter = st.radio("Filter Conference:", ["All NFL", "AFC", "NFC"], horizontal=True)
        mc_view = df_mc.copy() if conf_filter == "All NFL" else df_mc[df_mc["Conf"] == conf_filter].copy()
        mc_view.insert(1, "Logo", mc_view["Team"].apply(get_logo))
        st.dataframe(
            mc_view,
            use_container_width=True,
            hide_index=True,
            height=650,
            column_config={
                "Rank": st.column_config.NumberColumn("#", format="%d", width="small"),
                "Logo": st.column_config.ImageColumn("", width="small"),
                "Proj_Wins": st.column_config.NumberColumn("Proj. Wins", format="%.1f"),
                "Playoff%": st.column_config.ProgressColumn("Make Playoffs", format="%.1f%%", min_value=0, max_value=100),
                "Win_Div%": st.column_config.ProgressColumn("Win Division", format="%.1f%%", min_value=0, max_value=100),
                "Win_SB_LXI%": st.column_config.ProgressColumn("Win Super Bowl LXI", format="%.1f%%", min_value=0, max_value=40),
            }
        )

with tab4:
    st.subheader("⚡ Interactive Head-to-Head Matchup Simulator")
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

        if away_t != home_t:
            r_home = ratings_map[home_t] - (65 if home_qb_out else 0)
            r_away = ratings_map[away_t] - (65 if away_qb_out else 0)
            hfa = 0 if neutral else 48
            diff = (r_home + hfa + (rest_diff * 3.5)) - r_away
            home_wp = 1 / (1 + 10 ** (-diff / 400))
            away_wp = 1 - home_wp
            spread = diff / 25.0
            spread_txt = f"{home_t} -{abs(spread):.1f}" if spread > 0 else (f"{away_t} -{abs(spread):.1f}" if spread < 0 else "Pick'em")

            with st.container(border=True):
                r1, r2, r3 = st.columns(3)
                with r1:
                    st.image(get_logo(away_t), width=60)
                    st.metric(f"{away_t} Win Prob", f"{away_wp*100:.1f}%")
                with r2:
                    st.metric("Projected Spread", spread_txt, "Neutral Site" if neutral else f"{home_t} Home (+48 Elo)")
                with r3:
                    st.image(get_logo(home_t), width=60)
                    st.metric(f"{home_t} Win Prob", f"{home_wp*100:.1f}%")

with tab5:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Quarterback Elo Leaderboard")
        if data_loaded:
            qb_disp = df_qb.copy()
            qb_disp.insert(1, "Logo", qb_disp["Team"].apply(get_logo))
            st.dataframe(
                qb_disp,
                use_container_width=True,
                hide_index=True,
                height=600,
                column_config={
                    "Rank": st.column_config.NumberColumn("#", format="%d", width="small"),
                    "Logo": st.column_config.ImageColumn("", width="small"),
                    "QB_Elo_Value": st.column_config.NumberColumn("QB Elo", format="%+.1f"),
                    "EPA_per_Play": st.column_config.NumberColumn("EPA/Play", format="%+.3f"),
                    "CPOE": st.column_config.NumberColumn("CPOE", format="%+.1f%%"),
                }
            )
    with col2:
        st.subheader("4th-Down Coaching Risk Equity")
        if data_loaded:
            rk_disp = df_risk.copy()
            rk_disp.insert(1, "Logo", rk_disp["posteam"].apply(get_logo))
            st.dataframe(
                rk_disp,
                use_container_width=True,
                hide_index=True,
                height=600,
                column_config={
                    "Rank": st.column_config.NumberColumn("#", format="%d", width="small"),
                    "Logo": st.column_config.ImageColumn("", width="small"),
                    "posteam": st.column_config.TextColumn("Team"),
                    "Total_WP_Gained%": st.column_config.NumberColumn("Net WP Gained", format="%+.1f%%"),
                    "Conversion%": st.column_config.NumberColumn("Conv. %", format="%.1f%%"),
                }
            )
