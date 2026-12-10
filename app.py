import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="NFL Equity Lab | Pro Football Analytics",
    page_icon="📊",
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

def style_elo(val):
    try:
        v = float(val)
        if v >= 1600.0:
            return "background-color: #065f46; color: #ffffff; font-weight: 800;"
        elif v >= 1550.0:
            return "background-color: #10b981; color: #000000; font-weight: 800;"
        elif v >= 1500.0:
            return "background-color: #facc15; color: #000000; font-weight: 800;"
        elif v >= 1450.0:
            return "background-color: #fb923c; color: #000000; font-weight: 800;"
        else:
            return "background-color: #991b1b; color: #ffffff; font-weight: 800;"
    except Exception:
        return ""

st.markdown("""
<style>
.stApp {
    background-color: #09090b !important;
    color: #ffffff !important;
}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {background: transparent !important;}

.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp span, .stApp label {
    color: #ffffff !important;
}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] div {
    font-size: 1.85rem !important;
    font-weight: 800 !important;
    color: #ffffff !important;
}
[data-testid="stMetricLabel"] p {
    color: #d4d4d8 !important;
    font-size: 0.78rem !important;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}
[data-testid="stCaptionContainer"] p {
    color: #a1a1aa !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #141418 !important;
    border: 1px solid #27272a !important;
    border-radius: 8px;
    padding: 14px;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
input[type="number"],
input[type="text"] {
    background-color: #ffffff !important;
    color: #000000 !important;
    font-weight: 600 !important;
}
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
ul[role="listbox"] li,
ul[role="listbox"] span {
    color: #000000 !important;
    background-color: #ffffff !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background-color: #141418;
    padding: 6px;
    border-radius: 8px;
    border: 1px solid #27272a;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 700;
    font-size: 0.85rem;
    text-transform: uppercase;
    background-color: transparent !important;
}
.stTabs [data-baseweb="tab"] p {
    color: #ffffff !important;
}
.stTabs [aria-selected="true"] {
    background-color: #10b981 !important;
}
.stTabs [aria-selected="true"] p {
    color: #000000 !important;
    font-weight: 800 !important;
}

.stButton > button {
    background-color: #18181b !important;
    border: 1px solid #10b981 !important;
    border-radius: 6px !important;
}
.stButton > button p {
    color: #ffffff !important;
    font-weight: 700 !important;
    text-transform: uppercase;
}
.stButton > button:hover {
    background-color: #10b981 !important;
}
.stButton > button:hover p {
    color: #000000 !important;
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
    b1, b2 = st.columns([5, 1])
    with b1:
        st.title("📊 NFL EQUITY LAB // 2026–27 PRO ANALYTICS")
        st.caption("OPP-ADJUSTED TEAM, UNIT & POSITION ELOS • SPECIAL TEAMS • WEATHER • MODEL ACCURACY")
    with b2:
        st.write("")
        if st.button("↻ REFRESH DATA", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

try:
    df_ranks = load_tab("Power Rankings")
    df_mc = load_tab("Playoff & SB LXI Odds")
    df_risk = load_tab("4th Down Risk Report")
    data_loaded = True
except Exception as e:
    st.error(f"Error loading data: {e}")
    data_loaded = False

if data_loaded:
    t1 = df_ranks.iloc[0]
    best_off = df_ranks.sort_values("Offense_Elo", ascending=False).iloc[0]
    best_def = df_ranks.sort_values("Defense_Elo", ascending=False).iloc[0]
    best_qb = df_ranks.sort_values("QB_Elo", ascending=False).iloc[0]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])
            c1.image(get_logo(t1["Team"]), width=46)
            c2.metric("#1 Overall Team", t1["Team"], f"{t1['Final_Rating']:.1f} Elo")
    with k2:
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])
            c1.image(get_logo(best_off["Team"]), width=46)
            c2.metric("#1 Non-QB Offense", best_off["Team"], f"{best_off['Offense_Elo']:.1f} Off Elo")
    with k3:
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])
            c1.image(get_logo(best_def["Team"]), width=46)
            c2.metric("#1 Defense Unit", best_def["Team"], f"{best_def['Defense_Elo']:.1f} Def Elo")
    with k4:
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])
            c1.image(get_logo(best_qb["Team"]), width=46)
            c2.metric("#1 Starting QB", best_qb["Active_QB"], f"{best_qb['QB_Elo']:.1f} QB Elo")
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "TEAM & UNIT ELOS",
    "WEEKLY BETTING & WEATHER",
    "PLAYOFF & SB LXI ODDS",
    "MATCHUP SIMULATOR",
    "POSITION ELOS (8 POSITIONS)",
    "MODEL ACCURACY LOG"
])

with tab1:
    col_tbl, col_viz = st.columns([1.5, 1])
    with col_tbl:
        st.subheader("2026–27 De-Duplicated Team & Unit Elos (1500 = Avg)")
        if data_loaded:
            cols_want = [c for c in ["Rank", "Team", "Active_QB", "Final_Rating", "Offense_Elo", "Defense_Elo", "QB_Elo", "ST_Elo"] if c in df_ranks.columns]
            disp = df_ranks[cols_want].copy()
            disp.insert(1, "Logo", disp["Team"].apply(get_logo))
            elo_cols = [c for c in ["Final_Rating", "Offense_Elo", "Defense_Elo", "QB_Elo", "ST_Elo"] if c in disp.columns]
            styled_disp = disp.style.map(style_elo, subset=elo_cols).format({c: "{:.1f}" for c in elo_cols})
            st.dataframe(
                styled_disp,
                use_container_width=True,
                hide_index=True,
                height=680,
                column_config={
                    "Rank": st.column_config.NumberColumn("#", width="small"),
                    "Logo": st.column_config.ImageColumn("", width="small"),
                    "Final_Rating": st.column_config.NumberColumn("TEAM ELO"),
                    "Offense_Elo": st.column_config.NumberColumn("OFF ELO"),
                    "Defense_Elo": st.column_config.NumberColumn("DEF ELO"),
                    "QB_Elo": st.column_config.NumberColumn("QB ELO"),
                    "ST_Elo": st.column_config.NumberColumn("ST ELO"),
                }
            )
    with col_viz:
        st.subheader("Non-QB Offense vs. Defense Elo Map")
        if data_loaded:
            fig = px.scatter(
                df_ranks,
                x="Offense_Elo",
                y="Defense_Elo",
                text="Team",
                color="Final_Rating",
                color_continuous_scale=["#dc2626", "#facc15", "#10b981"],
                template="plotly_dark",
                height=680
            )
            fig.update_traces(textposition="top center", textfont=dict(color="#ffffff"), marker=dict(size=12, line=dict(width=1, color="#ffffff")))
            fig.update_layout(
                paper_bgcolor="#141418",
                plot_bgcolor="#09090b",
                font=dict(color="#ffffff"),
                xaxis_title="Non-QB Offensive Elo (1500 = Avg)",
                yaxis_title="Defensive Elo (1500 = Avg)",
                coloraxis_showscale=False,
                margin=dict(l=10, r=10, t=20, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)

with tab2:
    c_head, c_wk = st.columns([4, 1])
    with c_head:
        st.subheader("Weekly Model Projections, Weather & Vegas Line Edges")
        st.caption("Includes high-wind outdoor compression, rest differentials, and 3.0+ pt Vegas value signals.")
    with c_wk:
        week_num = st.number_input("NFL Week", min_value=1, max_value=22, value=15)

    try:
        df_week = load_tab(f"Week {week_num} Predictions & Edge")
        for _, row in df_week.iterrows():
            away, home = row["Away"], row["Home"]
            is_edge = "VALUE:" in str(row["Market_Signal"])
            wx = row["Weather"] if "Weather" in df_week.columns else ""
            with st.container(border=True):
                m1, m2, m3, m4, m5 = st.columns([1.4, 2.4, 2, 1.5, 1.5])
                with m1:
                    st.caption(f"{row['Date']} • {wx}")
                    if is_edge:
                        st.success(f"EDGE: {row['Market_Signal']}")
                    else:
                        st.info("ALIGNED")
                with m2:
                    tc1, tc2, tc3 = st.columns([1, 1, 2.2])
                    tc1.image(get_logo(away), width=36)
                    tc2.image(get_logo(home), width=36)
                    tc3.markdown(f"### {away} @ {home}")
                with m3:
                    st.metric("Win Probability", f"{home} {row['Home_Win%']}", f"{away} {row['Away_Win%']}", delta_color="off")
                with m4:
                    st.metric("Model Line", row["Model_Spread"], f"+{row['Point_Edge']} pts")
                with m5:
                    st.metric("Vegas Line", row["Vegas_Spread"])
    except Exception:
        st.info(f"No schedule tab found for Week {week_num}. Run your Colab notebook to sync this week.")

with tab3:
    st.subheader("10,000-Run Monte Carlo Playoff & Super Bowl LXI Odds")
    if data_loaded:
        conf_filter = st.radio("Conference Filter:", ["All NFL", "AFC", "NFC"], horizontal=True)
        mc_view = df_mc.copy() if conf_filter == "All NFL" else df_mc[df_mc["Conf"] == conf_filter].copy()
        mc_view.insert(1, "Logo", mc_view["Team"].apply(get_logo))
        st.dataframe(
            mc_view,
            use_container_width=True,
            hide_index=True,
            height=650,
            column_config={
                "Rank": st.column_config.NumberColumn("#", width="small"),
                "Logo": st.column_config.ImageColumn("", width="small"),
                "Proj_Wins": st.column_config.NumberColumn("Proj. Wins", format="%.1f"),
                "Playoff%": st.column_config.ProgressColumn("Playoff Prob", format="%.1f%%", min_value=0, max_value=100),
                "Win_Div%": st.column_config.ProgressColumn("Division Prob", format="%.1f%%", min_value=0, max_value=100),
                "Win_SB_LXI%": st.column_config.ProgressColumn("Super Bowl LXI", format="%.1f%%", min_value=0, max_value=40),
            }
        )

with tab4:
    st.subheader("Head-to-Head Matchup & Injury Simulator")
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
            neutral = st.checkbox("Neutral Site (No +48 Home Edge)")
            rest_diff = st.slider("Rest Advantage (Home - Away Days)", -7, 7, 0)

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
                    st.image(get_logo(away_t), width=64)
                    st.metric(f"{away_t} Win Prob", f"{away_wp*100:.1f}%")
                with r2:
                    st.metric("Projected Spread", spread_txt, "Neutral Field" if neutral else f"{home_t} Home (+48 Elo)")
                with r3:
                    st.image(get_logo(home_t), width=64)
                    st.metric(f"{home_t} Win Prob", f"{home_wp*100:.1f}%")

with tab5:
    st.subheader("2026–27 Opponent-Adjusted Position Elo Leaderboards (1500 = Avg)")
    try:
        df_pos = load_tab("Position Elos")
        pos_tabs = st.tabs(["QB", "RB", "WR", "TE", "OL (UNITS)", "DL / EDGE", "LB", "DB", "4TH-DOWN RISK"])
        pos_keys = ["QB", "RB", "WR", "TE", "OL", "DL", "LB", "DB"]

        for idx, p_key in enumerate(pos_keys):
            with pos_tabs[idx]:
                sub = df_pos[df_pos["Pos"] == p_key].sort_values("Pos_Elo", ascending=False).reset_index(drop=True)
                sub.index += 1
                sub.insert(0, "Rank", sub.index)
                sub.insert(1, "Logo", sub["Team"].apply(get_logo))
                disp_p = sub[["Rank", "Logo", "Player", "Team", "Pos_Elo", "Volume", "Key_Metric"]]
                styled_p = disp_p.style.map(style_elo, subset=["Pos_Elo"]).format({"Pos_Elo": "{:.1f}"})
                st.dataframe(
                    styled_p,
                    use_container_width=True,
                    hide_index=True,
                    height=600,
                    column_config={
                        "Rank": st.column_config.NumberColumn("#", width="small"),
                        "Logo": st.column_config.ImageColumn("", width="small"),
                        "Pos_Elo": st.column_config.NumberColumn("POS ELO"),
                        "Volume": st.column_config.NumberColumn("SNAPS / OPPS"),
                    }
                )

        with pos_tabs[8]:
            rk_disp = df_risk.copy()
            rk_disp.insert(1, "Logo", rk_disp["posteam"].apply(get_logo))
            st.dataframe(rk_disp, use_container_width=True, hide_index=True, height=600)
    except Exception:
        st.info("Run the Elite Upgrade cells in Google Colab to sync the updated 'Position Elos' tab!")

with tab6:
    st.subheader("2026–27 Season Model Performance & Vegas ATS Log")
    try:
        df_acc = load_tab("Model Accuracy")
        st.dataframe(df_acc, use_container_width=True, hide_index=True, height=600)
    except Exception:
        st.info("Run Colab Part 2 to generate the 'Model Accuracy' tab!")
