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

# Convert raw Elo into PFF-style 50.0 to 99.9 Grade
def to_pff_grade(val, min_v=1320, max_v=1720):
    scaled = 50.0 + ((val - min_v) / (max_v - min_v)) * 49.9
    return round(max(45.0, min(99.9, scaled)), 1)

# PFF Signature Grade Color Coding
def style_pff_grade(val):
    try:
        v = float(val)
        if v >= 90.0:
            return "background-color: #059669; color: #ffffff; font-weight: 800;"  # Elite Emerald
        elif v >= 80.0:
            return "background-color: #10b981; color: #052e16; font-weight: 800;"  # High Quality Green
        elif v >= 70.0:
            return "background-color: #eab308; color: #09090b; font-weight: 800;"  # Above Avg Gold
        elif v >= 60.0:
            return "background-color: #f97316; color: #ffffff; font-weight: 800;"  # Average Orange
        else:
            return "background-color: #dc2626; color: #ffffff; font-weight: 800;"  # Poor Red
    except Exception:
        return ""

# PFF-Inspired Carbon Black & Emerald Pro Analytics CSS
st.markdown("""
<style>
@import url('https://googleapis.com');

.stApp {
    background-color: #09090b;
    color: #fafafa;
    font-family: 'Inter', sans-serif;
}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {background: transparent !important;}

h1, h2, h3 {
    font-family: 'Barlow Condensed', sans-serif !important;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: #ffffff !important;
}
p, span, label, div {
    color: #f4f4f5;
}
[data-testid="stMetricValue"] {
    font-family: 'Barlow Condensed', sans-serif !important;
    font-size: 2rem !important;
    color: #ffffff !important;
}
[data-testid="stMetricLabel"] p {
    color: #a1a1aa !important;
    font-size: 0.78rem !important;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

/* Sharp PFF Carbon Cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #121216;
    border: 1px solid #27272a;
    border-radius: 8px;
    padding: 14px;
}

/* Pro Top Navigation Bar */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background-color: #121216;
    padding: 4px;
    border-radius: 8px;
    border: 1px solid #27272a;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 6px;
    padding: 8px 18px;
    font-weight: 700;
    font-size: 0.88rem;
    text-transform: uppercase;
    color: #a1a1aa !important;
}
.stTabs [aria-selected="true"] {
    background-color: #10b981 !important;
    color: #052e16 !important;
}

.stButton > button {
    background-color: #18181b !important;
    color: #10b981 !important;
    border: 1px solid #10b981 !important;
    border-radius: 6px !important;
    font-weight: 700 !important;
    text-transform: uppercase;
}
.stButton > button:hover {
    background-color: #10b981 !important;
    color: #052e16 !important;
}
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_tab(tab_name):
    encoded_tab = tab_name.replace(" ", "%20").replace("&", "%26")
    host = ".".join(["docs", "google", "com"])
    url = f"https://{host}/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={encoded_tab}"
    return pd.read_csv(url)

# Top Broadcast Bar
with st.container(border=True):
    b1, b2 = st.columns([5, 1])
    with b1:
        st.title("📊 NFL EQUITY LAB // 2026–27 PRO ANALYTICS")
        st.caption("PFF-STYLE TEAM GRADES • QUARTERBACK EFFICIENCY • MONTE CARLO SIMULATIONS • MARKET EDGES")
    with b2:
        st.write("")
        if st.button("↻ REFRESH DATA", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

try:
    df_ranks = load_tab("Power Rankings")
    df_mc = load_tab("Playoff & SB LXI Odds")
    df_qb = load_tab("QB Elo Leaderboard")
    df_risk = load_tab("4th Down Risk Report")
    data_loaded = True
except Exception as e:
    st.error(f"Error loading data: {e}")
    data_loaded = False

if data_loaded:
    df_ranks["Overall_Grade"] = df_ranks["Final_Rating"].apply(lambda x: to_pff_grade(x, 1320, 1720))
    df_ranks["Off_Def_Grade"] = df_ranks["Weighted_EPA_Bonus"].apply(lambda x: to_pff_grade(x, -65, 65))
    df_ranks["QB_Grade"] = df_ranks["QB_Elo_Value"].apply(lambda x: to_pff_grade(x, -85, 85))

    t1, sb1, qb1, rk1 = df_ranks.iloc[0], df_mc.iloc[0], df_qb.iloc[0], df_risk.iloc[0]
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])
            c1.image(get_logo(t1["Team"]), width=46)
            c2.metric("#1 Graded Team", t1["Team"], f"{t1['Overall_Grade']} Grade")
    with k2:
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])
            c1.image(get_logo(sb1["Team"]), width=46)
            c2.metric("Super Bowl LXI Fav", sb1["Team"], f"{sb1['Win_SB_LXI%']}% Odds")
    with k3:
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])
            c1.image(get_logo(qb1["Team"]), width=46)
            c2.metric("#1 Graded QB", qb1["Quarterback"], f"{to_pff_grade(qb1['QB_Elo_Value'], -85, 85)} Grade")
    with k4:
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])
            c1.image(get_logo(rk1["posteam"]), width=46)
            c2.metric("4th-Down Aggression #1", rk1["posteam"], f"+{rk1['Total_WP_Gained%']}% WP")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "TEAM GRADES & TIERS",
    "WEEKLY BETTING & LINE EDGES",
    "PLAYOFF & SB LXI ODDS",
    "MATCHUP SIMULATOR",
    "QB & COACHING ANALYTICS"
])

with tab1:
    col_tbl, col_viz = st.columns([1.35, 1])
    with col_tbl:
        st.subheader("2026–27 NFL Team Grades (0–100 Scale)")
        if data_loaded:
            disp = df_ranks[["Rank", "Team", "Active_QB", "Overall_Grade", "Off_Def_Grade", "QB_Grade", "Final_Rating"]].copy()
            disp.insert(1, "Logo", disp["Team"].apply(get_logo))
            styled_disp = disp.style.map(style_pff_grade, subset=["Overall_Grade", "Off_Def_Grade", "QB_Grade"]).format({
                "Overall_Grade": "{:.1f}", "Off_Def_Grade": "{:.1f}", "QB_Grade": "{:.1f}", "Final_Rating": "{:.1f}"
            })
            st.dataframe(
                styled_disp,
                use_container_width=True,
                hide_index=True,
                height=680,
                column_config={
                    "Rank": st.column_config.NumberColumn("#", width="small"),
                    "Logo": st.column_config.ImageColumn("", width="small"),
                    "Overall_Grade": st.column_config.NumberColumn("OVR GRADE"),
                    "Off_Def_Grade": st.column_config.NumberColumn("EFFICIENCY"),
                    "QB_Grade": st.column_config.NumberColumn("QB GRADE"),
                    "Final_Rating": st.column_config.NumberColumn("RAW ELO"),
                }
            )
    with col_viz:
        st.subheader("Efficiency vs. Resume Tier Map")
        if data_loaded:
            fig = px.scatter(
                df_ranks,
                x="Base_Elo",
                y="Weighted_EPA_Bonus",
                text="Team",
                color="Overall_Grade",
                color_continuous_scale=["#dc2626", "#eab308", "#10b981"],
                template="plotly_dark",
                height=680
            )
            fig.update_traces(textposition="top center", marker=dict(size=12, line=dict(width=1, color="white")))
            fig.update_layout(
                paper_bgcolor="#121216",
                plot_bgcolor="#09090b",
                xaxis_title="Resume Rating (Base Elo)",
                yaxis_title="Play-by-Play Efficiency Bonus",
                coloraxis_showscale=False,
                margin=dict(l=10, r=10, t=20, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)
with tab2:
    c_head, c_wk = st.columns([4, 1])
    with c_head:
        st.subheader("Weekly Model Projections vs. Market Spreads")
        st.caption("Emerald cards indicate a 3.0+ point model edge over Vegas closing/current lines.")
    with c_wk:
        week_num = st.number_input("NFL Week", min_value=1, max_value=22, value=15)

    try:
        df_week = load_tab(f"Week {week_num} Predictions & Edge")
        for _, row in df_week.iterrows():
            away, home = row["Away"], row["Home"]
            is_edge = "VALUE:" in str(row["Market_Signal"])
            with st.container(border=True):
                m1, m2, m3, m4, m5 = st.columns([1.3, 2.4, 2, 1.5, 1.5])
                with m1:
                    st.caption(f"{row['Date']}")
                    if is_edge:
                        st.success(f"EDGE: {row['Market_Signal']}")
                    else:
                        st.info("NO EDGE")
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
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Quarterback Grades (0–100 Scale)")
        if data_loaded:
            qb_disp = df_qb.copy()
            qb_disp["QB_Grade"] = qb_disp["QB_Elo_Value"].apply(lambda x: to_pff_grade(x, -85, 85))
            qb_disp.insert(1, "Logo", qb_disp["Team"].apply(get_logo))
            qb_disp = qb_disp[["Rank", "Logo", "Quarterback", "Team", "QB_Grade", "EPA_per_Play", "CPOE", "Dropbacks"]]
            styled_qb = qb_disp.style.map(style_pff_grade, subset=["QB_Grade"]).format({
                "QB_Grade": "{:.1f}", "EPA_per_Play": "{:+.3f}", "CPOE": "{:+.1f}%"
            })
            st.dataframe(styled_qb, use_container_width=True, hide_index=True, height=620)
    with col2:
        st.subheader("4th-Down Coaching Decision Equity")
        if data_loaded:
            rk_disp = df_risk.copy()
            rk_disp.insert(1, "Logo", rk_disp["posteam"].apply(get_logo))
            st.dataframe(
                rk_disp,
                use_container_width=True,
                hide_index=True,
                height=620,
                column_config={
                    "Rank": st.column_config.NumberColumn("#", width="small"),
                    "Logo": st.column_config.ImageColumn("", width="small"),
                    "posteam": st.column_config.TextColumn("Team"),
                    "Total_WP_Gained%": st.column_config.NumberColumn("Net WP Gained", format="%+.1f%%"),
                    "Conversion%": st.column_config.NumberColumn("Conv. %", format="%.1f%%"),
                }
            )
