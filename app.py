import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="NFL Equity Lab | Pro Football Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

SHEET_ID = "1eH-bWkyFZyS4ygVn_Vmn_LxcplXLb4AvqnmAWaARzSs"

TEAM_INFO = {
    "ARI": ("ari", "#97233F"), "ATL": ("atl", "#A71930"), "BAL": ("bal", "#241773"), "BUF": ("buf", "#00338D"),
    "CAR": ("car", "#0085CA"), "CHI": ("chi", "#C83803"), "CIN": ("cin", "#FB4F14"), "CLE": ("cle", "#FF3C00"),
    "DAL": ("dal", "#041E42"), "DEN": ("den", "#FB4F14"), "DET": ("det", "#0076B6"), "GB":  ("gb",  "#203731"),
    "HOU": ("hou", "#03202F"), "IND": ("ind", "#002C5F"), "JAX": ("jax", "#006778"), "KC":  ("kc",  "#E31837"),
    "LA":  ("lar", "#003594"), "LAC": ("lac", "#0080C6"), "LV":  ("lv",  "#A5ACAF"), "MIA": ("mia", "#008E97"),
    "MIN": ("min", "#4F2683"), "NE":  ("ne",  "#002244"), "NO":  ("no",  "#D3BC8D"), "NYG": ("nyg", "#0B2265"),
    "NYJ": ("nyj", "#125740"), "PHI": ("phi", "#004C54"), "PIT": ("pit", "#FFB612"), "SEA": ("sea", "#69BE28"),
    "SF":  ("sf",  "#AA0000"), "TB":  ("tb",  "#D50A0A"), "TEN": ("ten", "#4B92DB"), "WAS": ("wsh", "#5A1414")
}

def get_logo(team):
    slug = TEAM_INFO.get(team, ("nfl", "#3b82f6"))[0]
    cdn = ".".join(["a", "espncdn", "com"])
    return f"https://{cdn}/i/teamlogos/nfl/500/{slug}.png"

def get_color(team):
    return TEAM_INFO.get(team, ("nfl", "#3b82f6"))[1]

def elo_pill(val):
    v = float(val)
    if v >= 1600:
        bg, fg = "#059669", "#ffffff"
    elif v >= 1550:
        bg, fg = "#10b981", "#000000"
    elif v >= 1500:
        bg, fg = "#facc15", "#000000"
    elif v >= 1450:
        bg, fg = "#f97316", "#000000"
    else:
        bg, fg = "#dc2626", "#ffffff"
    return f'<span style="background:{bg};color:{fg};padding:4px 10px;border-radius:6px;font-weight:800;font-family:monospace;font-size:0.9rem;">{v:.1f}</span>'

st.markdown("""
<style>
@import url('https://googleapis.com');
.stApp { background-color: #09090b; color: #ffffff; font-family: 'Inter', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.pro-table { width: 100%; border-collapse: collapse; font-size: 0.9rem; background: #111115; border-radius: 10px; overflow: hidden; }
.pro-table th { background: #18181d; color: #a1a1aa; font-family: 'Barlow Condensed', sans-serif; font-size: 0.88rem; letter-spacing: 1px; text-transform: uppercase; padding: 11px 12px; text-align: left; border-bottom: 2px solid #27272a; }
.pro-table td { padding: 10px 12px; border-bottom: 1px solid #1f1f26; color: #ffffff; vertical-align: middle; }
.pro-table tr:hover { background: #1a1a22; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; background: #121216; padding: 6px; border-radius: 10px; border: 1px solid #27272a; }
.stTabs [data-baseweb="tab"] { border-radius: 8px; padding: 10px 16px; font-weight: 700; text-transform: uppercase; font-size: 0.82rem; }
.stTabs [data-baseweb="tab"] p { color: #a1a1aa !important; }
.stTabs [aria-selected="true"] { background: #10b981 !important; }
.stTabs [aria-selected="true"] p { color: #000000 !important; font-weight: 800 !important; }
.stButton > button { background: #18181d !important; border: 1px solid #10b981 !important; border-radius: 8px !important; }
.stButton > button p { color: #ffffff !important; font-weight: 700 !important; }
.stButton > button:hover { background: #10b981 !important; }
.stButton > button:hover p { color: #000000 !important; }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_tab(tab_name):
    encoded_tab = tab_name.replace(" ", "%20").replace("&", "%26")
    host = ".".join(["docs", "google", "com"])
    url = f"https://{host}/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={encoded_tab}"
    return pd.read_csv(url)

c_hero, c_btn = st.columns([5, 1])
with c_hero:
    hero = (
        '<div style="background:linear-gradient(120deg,#121218,#181822);border:1px solid #27272a;border-left:5px solid #10b981;border-radius:12px;padding:20px 26px;margin-bottom:16px;">'
        '<div style="color:#10b981;font-size:0.75rem;font-weight:800;letter-spacing:1.5px;text-transform:uppercase;">⚡ 2026–27 FRONT-OFFICE ANALYTICS</div>'
        '<div style="font-family:Barlow Condensed,sans-serif;font-size:2.4rem;font-weight:800;color:#ffffff;line-height:1.1;margin-top:4px;">NFL EQUITY LAB</div>'
        '<div style="color:#a1a1aa;font-size:0.92rem;margin-top:4px;">Unit Elo Rankings • Micro & Macro Efficiency Lab • 10,000-Run Monte Carlo Odds • Market Edges</div>'
        '</div>'
    )
    st.markdown(hero, unsafe_allow_html=True)
with c_btn:
    st.write("")
    st.write("")
    if st.button("↻ SYNC DATA", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

try:
    df_ranks = load_tab("Power Rankings")
    df_mc = load_tab("Playoff & SB LXI Odds")
    df_risk = load_tab("4th Down Risk Report")
    data_loaded = True
except Exception as e:
    st.error(f"Error connecting to data: {e}")
    data_loaded = False

if data_loaded:
    t1 = df_ranks.iloc[0]
    best_off = df_ranks.sort_values("Offense_Elo", ascending=False).iloc[0]
    best_def = df_ranks.sort_values("Defense_Elo", ascending=False).iloc[0]
    sb1 = df_mc.iloc[0]

    cards_data = [
        ("#1 OVERALL TEAM", t1["Team"], f"{t1['Final_Rating']:.1f} ELO", "#10b981"),
        ("#1 OFFENSE UNIT", best_off["Team"], f"{best_off['Offense_Elo']:.1f} OFF", "#38bdf8"),
        ("#1 DEFENSE UNIT", best_def["Team"], f"{best_def['Defense_Elo']:.1f} DEF", "#a855f7"),
        ("SUPER BOWL LXI FAV", sb1["Team"], f"{sb1['Win_SB_LXI%']:.1f}% ODDS", "#f59e0b"),
    ]
    cols = st.columns(4)
    for idx, (lbl, tm, stat, accent) in enumerate(cards_data):
        card_html = (
            f'<div style="background:#121216;border:1px solid #27272a;border-top:3px solid {accent};border-radius:10px;padding:14px 18px;margin-bottom:14px;">'
            f'<div style="color:#a1a1aa;font-size:0.72rem;font-weight:700;letter-spacing:1px;">{lbl}</div>'
            f'<div style="display:flex;align-items:center;justify-content:space-between;margin-top:8px;">'
            f'<div style="display:flex;align-items:center;gap:10px;"><img src="{get_logo(tm)}" width="38"><span style="font-size:1.45rem;font-weight:800;color:#fff;">{tm}</span></div>'
            f'<span style="background:rgba(255,255,255,0.08);color:{accent};padding:4px 10px;border-radius:6px;font-weight:800;font-family:monospace;">{stat}</span>'
            f'</div></div>'
        )
        cols[idx].markdown(card_html, unsafe_allow_html=True)
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🏆 POWER RANKINGS",
    "🔬 MICRO & MACRO STATS",
    "🎯 WEEKLY MATCHUPS",
    "🎲 SUPER BOWL ODDS",
    "⚡ SIMULATOR",
    "📊 POSITION ELOS",
    "📈 ACCURACY"
])

with tab1:
    col_tbl, col_viz = st.columns([1.5, 1])
    with col_tbl:
        r_hdr, r_srt = st.columns([2, 1.4])
        with r_hdr:
            st.markdown("### 2026–27 STYLISTIC & UNIT POWER RANKINGS")
        with r_srt:
            sort_opts = {
                "Team Elo (Overall)": "Final_Rating",
                "Offense Elo": "Offense_Elo",
                "Defense Elo": "Defense_Elo",
                "Pass Offense Elo": "Pass_Off",
                "Rush Offense Elo": "Rush_Off",
                "Pass Defense Elo": "Pass_Def",
                "Rush Defense Elo": "Rush_Def",
                "Special Teams Elo": "ST_Elo"
            }
            avail_opts = {k: v for k, v in sort_opts.items() if data_loaded and v in df_ranks.columns}
            sort_choice = st.selectbox("Sort Rankings By:", list(avail_opts.keys()))

        if data_loaded:
            sort_col = avail_opts[sort_choice]
            sorted_df = df_ranks.sort_values(by=sort_col, ascending=False).reset_index(drop=True)
            rows_html = []
            for idx, r in sorted_df.iterrows():
                tm = r["Team"]
                rows_html.append(
                    f"<tr>"
                    f"<td style='font-weight:900;color:#10b981;font-size:1.05rem;'>#{idx+1}</td>"
                    f"<td><div style='display:flex;align-items:center;gap:10px;'><img src='{get_logo(tm)}' width='28'><span style='font-weight:800;'>{tm}</span></div></td>"
                    f"<td>{elo_pill(r['Final_Rating'])}</td>"
                    f"<td>{elo_pill(r['Offense_Elo'])}</td>"
                    f"<td>{elo_pill(r['Defense_Elo'])}</td>"
                    f"<td>{elo_pill(r['Pass_Off'])}</td>"
                    f"<td>{elo_pill(r['Rush_Off'])}</td>"
                    f"<td>{elo_pill(r['Pass_Def'])}</td>"
                    f"<td>{elo_pill(r['Rush_Def'])}</td>"
                    f"</tr>"
                )
            tbl = f"<div style='max-height:680px;overflow-y:auto;border:1px solid #27272a;border-radius:10px;'><table class='pro-table'><thead><tr><th>Rank</th><th>Team</th><th>Team Elo</th><th>Offense</th><th>Defense</th><th>Pass Off</th><th>Rush Off</th><th>Pass Def</th><th>Rush Def</th></tr></thead><tbody>{''.join(rows_html)}</tbody></table></div>"
            st.markdown(tbl, unsafe_allow_html=True)

    with col_viz:
        st.markdown("### OFFENSE VS. DEFENSE TIER MAP")
        if data_loaded:
            fig = px.scatter(
                df_ranks, x="Offense_Elo", y="Defense_Elo", text="Team",
                color="Final_Rating", color_continuous_scale=["#dc2626", "#facc15", "#10b981"],
                template="plotly_dark", height=680
            )
            fig.add_hline(y=1500, line_dash="dash", line_color="#3f3f46")
            fig.add_vline(x=1500, line_dash="dash", line_color="#3f3f46")
            fig.update_traces(textposition="top center", textfont=dict(color="#ffffff", size=11), marker=dict(size=12, line=dict(width=1, color="#ffffff")))
            fig.update_layout(paper_bgcolor="#111115", plot_bgcolor="#09090b", font=dict(color="#ffffff"), coloraxis_showscale=False, margin=dict(l=10, r=10, t=20, b=10))
            st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.markdown("### 🔬 2026–27 OFFENSE, DEFENSE & QB MICRO / MACRO STATS LAB")
    try:
        df_tm_stats = load_tab("Team Micro Macro")
        df_qb_stats = load_tab("QB Micro Macro")
        m_tab1, m_tab2, m_tab3 = st.tabs(["⚡ OFFENSE MICRO/MACRO", "🛡️ DEFENSE MICRO/MACRO", "🎯 QUARTERBACK MICRO/MACRO"])

        with m_tab1:
            off_sort = st.selectbox("Sort Offense By:", ["Off_EPA_Play", "Off_Success_Rate", "Off_Explosive_Rate", "Pass_EPA", "Rush_EPA", "Off_3rd_Conv", "Off_RZ_TD_Rate", "Turnover_Diff"])
            off_s = df_tm_stats.sort_values(by=off_sort, ascending=False).reset_index(drop=True)
            o_rows = []
            for idx, r in off_s.iterrows():
                tm = r["Team"]
                o_rows.append(
                    f"<tr><td style='color:#10b981;font-weight:800;'>#{idx+1}</td>"
                    f"<td><div style='display:flex;align-items:center;gap:8px;'><img src='{get_logo(tm)}' width='24'><b>{tm}</b></div></td>"
                    f"<td style='font-family:monospace;font-weight:800;color:#38bdf8;'>{r['Off_EPA_Play']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Off_Success_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_Explosive_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Pass_EPA']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Rush_EPA']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Off_3rd_Conv']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_RZ_TD_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;font-weight:800;'>{int(r['Turnover_Diff']):+d}</td></tr>"
                )
            st.markdown(f"<div style='overflow-x:auto;border:1px solid #27272a;border-radius:10px;'><table class='pro-table'><thead><tr><th>#</th><th>Team</th><th>EPA/Play</th><th>Success%</th><th>Explosive%</th><th>Pass EPA</th><th>Rush EPA</th><th>3rd Down%</th><th>RedZone TD%</th><th>TO Diff</th></tr></thead><tbody>{''.join(o_rows)}</tbody></table></div>", unsafe_allow_html=True)

        with m_tab2:
            def_sort = st.selectbox("Sort Defense By (Lower Allowed = Better):", ["Def_EPA_Allowed", "Def_Success_Allowed", "Def_Explosive_Allowed", "Def_3rd_Allowed", "Def_RZ_TD_Allowed", "Def_Sack_Rate", "Takeaways"])
            asc_flag = False if def_sort in ["Def_Sack_Rate", "Takeaways"] else True
            def_s = df_tm_stats.sort_values(by=def_sort, ascending=asc_flag).reset_index(drop=True)
            d_rows = []
            for idx, r in def_s.iterrows():
                tm = r["Team"]
                d_rows.append(
                    f"<tr><td style='color:#10b981;font-weight:800;'>#{idx+1}</td>"
                    f"<td><div style='display:flex;align-items:center;gap:8px;'><img src='{get_logo(tm)}' width='24'><b>{tm}</b></div></td>"
                    f"<td style='font-family:monospace;font-weight:800;color:#a855f7;'>{r['Def_EPA_Allowed']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Def_Success_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_Explosive_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_Sack_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_3rd_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_RZ_TD_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;font-weight:800;'>{int(r['Takeaways'])}</td></tr>"
                )
            st.markdown(f"<div style='overflow-x:auto;border:1px solid #27272a;border-radius:10px;'><table class='pro-table'><thead><tr><th>#</th><th>Team</th><th>EPA Allowed</th><th>Success Allowed%</th><th>Explosive Allowed%</th><th>Sack Rate%</th><th>3rd Down Allowed%</th><th>RZ TD Allowed%</th><th>Takeaways</th></tr></thead><tbody>{''.join(d_rows)}</tbody></table></div>", unsafe_allow_html=True)

        with m_tab3:
            qb_sort = st.selectbox("Sort Quarterbacks By:", ["EPA_Play", "Success_Rate", "CPOE", "Air_Yards", "YAC", "Pass_TDs", "Sack_Rate"])
            qb_s = df_qb_stats.sort_values(by=qb_sort, ascending=(qb_sort == "Sack_Rate")).reset_index(drop=True)
            q_rows = []
            for idx, r in qb_s.iterrows():
                tm = r["Team"]
                q_rows.append(
                    f"<tr><td style='color:#10b981;font-weight:800;'>#{idx+1}</td>"
                    f"<td><div style='display:flex;align-items:center;gap:8px;'><img src='{get_logo(tm)}' width='24'><b>{r['Quarterback']}</b></div></td>"
                    f"<td style='color:#a1a1aa;'>{tm}</td>"
                    f"<td style='font-family:monospace;'>{int(r['Dropbacks'])}</td>"
                    f"<td style='font-family:monospace;font-weight:800;color:#10b981;'>{r['EPA_Play']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Success_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['CPOE']:+.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Air_Yards']:.1f}</td>"
                    f"<td style='font-family:monospace;'>{r['YAC']:.1f}</td>"
                    f"<td style='font-family:monospace;'>{r['Sack_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{int(r['Pass_TDs'])} / {int(r['INTs'])}</td></tr>"
                )
            st.markdown(f"<div style='overflow-x:auto;border:1px solid #27272a;border-radius:10px;'><table class='pro-table'><thead><tr><th>#</th><th>Quarterback</th><th>Team</th><th>Dropbacks</th><th>EPA/Play</th><th>Success%</th><th>CPOE%</th><th>Air Yds</th><th>YAC</th><th>Sack%</th><th>TD / INT</th></tr></thead><tbody>{''.join(q_rows)}</tbody></table></div>", unsafe_allow_html=True)
    except Exception:
        st.info("Run Step 18 in Google Colab to sync the 'Team Micro Macro' and 'QB Micro Macro' tabs!")


with tab3:
    c_h, c_w = st.columns([4, 1])
    with c_h:
        st.markdown("### WEEKLY SLATE, WEATHER, INJURIES & VEGAS EDGES")
    with c_w:
        week_num = st.number_input("NFL Week", min_value=1, max_value=22, value=15)

    try:
        df_week = load_tab(f"Week {week_num} Predictions & Edge")
        for _, r in df_week.iterrows():
            a, h = r["Away"], r["Home"]
            is_edge = "VALUE:" in str(r["Market_Signal"])
            wx = r["Weather"] if "Weather" in df_week.columns else ""
            inj_txt = r["Injury_Notes"] if "Injury_Notes" in df_week.columns else ""
            h_col = get_color(h)
            badge = f"<span style='background:#059669;color:#fff;padding:4px 12px;border-radius:999px;font-size:0.78rem;font-weight:800;'>🔥 {r['Market_Signal']} (+{r['Point_Edge']} PTS)</span>" if is_edge else f"<span style='background:#27272a;color:#a1a1aa;padding:4px 12px;border-radius:999px;font-size:0.78rem;font-weight:700;'>ALIGNED ({r['Point_Edge']} PTS)</span>"
            inj_bar = f"<div style='margin-top:10px;padding-top:8px;border-top:1px solid #1f1f26;color:#fbbf24;font-size:0.8rem;font-weight:600;'>🏥 Injury Impact: {inj_txt}</div>" if inj_txt and inj_txt != "Healthy / No Major Outs" else ""
            card = (
                f"<div style='background:#121216;border:1px solid {'#10b981' if is_edge else '#27272a'};border-top:4px solid {h_col};border-radius:12px;padding:16px 22px;margin-bottom:12px;'>"
                f"<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;'>"
                f"<span style='color:#a1a1aa;font-size:0.82rem;font-weight:700;'>📅 {r['Date']} &nbsp;•&nbsp; {wx}</span>{badge}</div>"
                f"<div style='display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:16px;'>"
                f"<div style='display:flex;align-items:center;gap:14px;'>"
                f"<img src='{get_logo(a)}' width='38'><span style='font-size:1.35rem;font-weight:800;'>{a}</span>"
                f"<span style='color:#71717a;font-weight:800;'>@</span>"
                f"<img src='{get_logo(h)}' width='38'><span style='font-size:1.35rem;font-weight:800;'>{h}</span></div>"
                f"<div style='display:flex;gap:28px;align-items:center;'>"
                f"<div><div style='color:#a1a1aa;font-size:0.7rem;font-weight:700;'>WIN PROBABILITY</div><div style='font-weight:800;font-size:1rem;'>{a} {r['Away_Win%']} &nbsp;|&nbsp; {h} {r['Home_Win%']}</div></div>"
                f"<div><div style='color:#a1a1aa;font-size:0.7rem;font-weight:700;'>MODEL LINE</div><div style='font-weight:800;font-size:1.1rem;color:#10b981;font-family:monospace;'>{r['Model_Spread']}</div></div>"
                f"<div><div style='color:#a1a1aa;font-size:0.7rem;font-weight:700;'>VEGAS LINE</div><div style='font-weight:700;font-size:1.1rem;color:#e4e4e7;font-family:monospace;'>{r['Vegas_Spread']}</div></div>"
                f"</div></div>{inj_bar}</div>"
            )
            st.markdown(card, unsafe_allow_html=True)
    except Exception:
        st.info(f"No schedule tab published yet for Week {week_num}.")


with tab4:
    st.markdown("### 10,000-RUN MONTE CARLO PLAYOFF & SUPER BOWL LXI SIMULATOR")
    if data_loaded:
        conf_f = st.radio("Conference:", ["All NFL", "AFC", "NFC"], horizontal=True)
        mc_v = df_mc if conf_f == "All NFL" else df_mc[df_mc["Conf"] == conf_f]
        mc_rows = []
        for idx, r in mc_v.reset_index(drop=True).iterrows():
            tm = r["Team"]
            sb_w = min(100, float(r["Win_SB_LXI%"]) * 2.5)
            mc_rows.append(
                f"<tr><td style='color:#10b981;font-weight:800;'>#{idx+1}</td>"
                f"<td><div style='display:flex;align-items:center;gap:10px;'><img src='{get_logo(tm)}' width='26'><span style='font-weight:800;'>{tm}</span></div></td>"
                f"<td>{r['Conf']}</td><td style='font-weight:800;font-family:monospace;'>{r['Proj_Wins']:.1f}</td>"
                f"<td style='font-weight:700;color:#38bdf8;'>{r['Playoff%']:.1f}%</td>"
                f"<td style='font-weight:700;'>{r['Win_Div%']:.1f}%</td>"
                f"<td><div style='display:flex;align-items:center;gap:8px;'><div style='width:90px;background:#27272a;height:8px;border-radius:4px;'><div style='width:{sb_w}%;background:#10b981;height:8px;border-radius:4px;'></div></div><span style='font-weight:800;color:#10b981;font-family:monospace;'>{r['Win_SB_LXI%']:.1f}%</span></div></td></tr>"
            )
        st.markdown(f"<table class='pro-table'><thead><tr><th>Rank</th><th>Team</th><th>Conf</th><th>Proj. Wins</th><th>Make Playoffs</th><th>Win Div</th><th>Win Super Bowl LXI</th></tr></thead><tbody>{''.join(mc_rows)}</tbody></table>", unsafe_allow_html=True)

with tab5:
    st.markdown("### ⚡ HEAD-TO-HEAD MATCHUP & INJURY SIMULATOR")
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
            neutral = st.checkbox("Neutral Field (No +48 Home Edge)")
            rest_diff = st.slider("Rest Advantage (Home - Away Days)", -7, 7, 0)

        if away_t != home_t:
            r_h = ratings_map[home_t] - (65 if home_qb_out else 0)
            r_a = ratings_map[away_t] - (65 if away_qb_out else 0)
            diff = (r_h + (0 if neutral else 48) + (rest_diff * 3.5)) - r_a
            h_wp = 1 / (1 + 10 ** (-diff / 400))
            a_wp = 1 - h_wp
            sp = diff / 25.0
            sp_txt = f"{home_t} -{abs(sp):.1f}" if sp > 0 else (f"{away_t} -{abs(sp):.1f}" if sp < 0 else "PICK'EM")
            sim_box = (
                f"<div style='background:#121216;border:1px solid #27272a;border-radius:14px;padding:24px;margin-top:16px;'>"
                f"<div style='display:flex;justify-content:space-around;align-items:center;text-align:center;'>"
                f"<div><img src='{get_logo(away_t)}' width='72'><div style='font-size:1.6rem;font-weight:800;margin-top:6px;'>{away_t}</div><div style='font-size:1.5rem;font-weight:800;color:#38bdf8;font-family:monospace;'>{a_wp*100:.1f}%</div></div>"
                f"<div><div style='color:#a1a1aa;font-size:0.75rem;font-weight:700;letter-spacing:1px;'>PROJECTED SPREAD</div><div style='font-size:2.4rem;font-weight:900;color:#10b981;font-family:monospace;margin:6px 0;'>{sp_txt}</div><div style='color:#71717a;font-size:0.85rem;'>{'NEUTRAL FIELD' if neutral else f'{home_t} HOME (+48 ELO)'}</div></div>"
                f"<div><img src='{get_logo(home_t)}' width='72'><div style='font-size:1.6rem;font-weight:800;margin-top:6px;'>{home_t}</div><div style='font-size:1.5rem;font-weight:800;color:#10b981;font-family:monospace;'>{h_wp*100:.1f}%</div></div>"
                f"</div></div>"
            )
            st.markdown(sim_box, unsafe_allow_html=True)

with tab6:
    st.markdown("### 2026–27 POSITION-BY-POSITION ELO LEADERBOARDS")
    try:
        df_pos = load_tab("Position Elos")
        team_filter = st.selectbox("Filter by Team:", ["All NFL Teams"] + sorted(df_ranks["Team"].tolist()))
        pos_tabs = st.tabs(["QB", "RB", "WR", "TE", "OL (UNITS)", "DL / EDGE", "LB", "DB", "4TH-DOWN RISK"])
        pos_keys = ["QB", "RB", "WR", "TE", "OL", "DL", "LB", "DB"]
        for idx, p_key in enumerate(pos_keys):
            with pos_tabs[idx]:
                sub = df_pos[df_pos["Pos"] == p_key].copy()
                if team_filter != "All NFL Teams":
                    sub = sub[sub["Team"] == team_filter]
                sub = sub.sort_values("Pos_Elo", ascending=False).reset_index(drop=True)
                p_rows = []
                for r_i, r in sub.iterrows():
                    p_rows.append(
                        f"<tr><td style='color:#10b981;font-weight:800;'>#{r_i+1}</td>"
                        f"<td><div style='display:flex;align-items:center;gap:10px;'><img src='{get_logo(r['Team'])}' width='26'><span style='font-weight:800;'>{r['Player']}</span></div></td>"
                        f"<td style='color:#a1a1aa;font-weight:700;'>{r['Team']}</td>"
                        f"<td>{elo_pill(r['Pos_Elo'])}</td>"
                        f"<td style='font-family:monospace;'>{int(r['Volume'])}</td>"
                        f"<td style='color:#d4d4d8;'>{r['Key_Metric']}</td></tr>"
                    )
                tbl_html = f"<div style='max-height:620px;overflow-y:auto;border:1px solid #27272a;border-radius:10px;'><table class='pro-table'><thead><tr><th>Rank</th><th>Player / Unit</th><th>Team</th><th>Pos Elo</th><th>Volume</th><th>Efficiency Breakdown</th></tr></thead><tbody>{''.join(p_rows)}</tbody></table></div>"
                st.markdown(tbl_html, unsafe_allow_html=True)
        with pos_tabs[8]:
            st.dataframe(df_risk, use_container_width=True, hide_index=True)
    except Exception:
        st.info("Run the Elite Upgrade cells in Google Colab to sync 'Position Elos'.")

with tab7:
    st.markdown("### 2026–27 MODEL ACCURACY & VEGAS ATS LOG")
    try:
        df_acc = load_tab("Model Accuracy")
        acc_rows = []
        for _, r in df_acc.iterrows():
            acc_rows.append(
                f"<tr><td style='font-weight:800;'>Week {int(r['Week'])}</td>"
                f"<td>{int(r['Games'])}</td>"
                f"<td style='font-weight:700;'>{r['Straight_Up']}</td>"
                f"<td><span style='color:#38bdf8;font-weight:800;font-family:monospace;'>{r['SU_Win%']:.1f}%</span></td>"
                f"<td style='font-weight:700;'>{r['ATS_Record']}</td>"
                f"<td><span style='color:#10b981;font-weight:800;font-family:monospace;'>{r['ATS_Win%']:.1f}%</span></td></tr>"
            )
        acc_tbl = f"<table class='pro-table'><thead><tr><th>Week</th><th>Games</th><th>Straight Up</th><th>SU Win %</th><th>Against Spread</th><th>ATS Win %</th></tr></thead><tbody>{''.join(acc_rows)}</tbody></table>"
        st.markdown(acc_tbl, unsafe_allow_html=True)
    except Exception:
        st.info("Run Colab Part 2 to generate the 'Model Accuracy' tab.")
