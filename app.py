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
    t = str(team).strip().upper()
    slug = TEAM_INFO.get(t, ("nfl", "#3b82f6"))[0]
    cdn = ".".join(["a", "espncdn", "com"])
    return f"https://{cdn}/i/teamlogos/nfl/500/{slug}.png"

def team_badge(team, size=24, bold=True):
    t = str(team).strip().upper()
    w = "800" if bold else "600"
    return f"<div style='display:inline-flex;align-items:center;gap:8px;'><img src='{get_logo(t)}' width='{size}' height='{size}' style='object-fit:contain;'><span style='font-weight:{w};color:#ffffff;'>{t}</span></div>"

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
.stApp { background-color: #09090b; color: #ffffff; font-family: 'Inter', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.pro-table { width: 100%; border-collapse: collapse; font-size: 0.88rem; background: #111115; border-radius: 10px; overflow: hidden; }
.pro-table th { background: #18181d; color: #a1a1aa; font-size: 0.82rem; letter-spacing: 0.8px; text-transform: uppercase; padding: 10px 12px; text-align: left; border-bottom: 2px solid #27272a; }
.pro-table td { padding: 9px 12px; border-bottom: 1px solid #1f1f26; color: #ffffff; vertical-align: middle; }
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
.match-card { background: #121216; border: 1px solid #27272a; border-radius: 12px; padding: 16px 20px; margin-bottom: 14px; }
.match-card-edge { border: 1px solid #10b981; box-shadow: 0 0 14px rgba(16, 185, 129, 0.14); }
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
        '<div style="font-size:2.3rem;font-weight:800;color:#ffffff;line-height:1.1;margin-top:4px;">NFL EQUITY LAB</div>'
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
                rows_html.append(
                    f"<tr>"
                    f"<td style='color:#a1a1aa;font-weight:800;'>#{idx+1}</td>"
                    f"<td>{team_badge(r['Team'], size=28)}</td>"
                    f"<td>{elo_pill(r['Final_Rating'])}</td>"
                    f"<td>{elo_pill(r['Offense_Elo'])}</td>"
                    f"<td>{elo_pill(r['Defense_Elo'])}</td>"
                    f"<td style='color:#a1a1aa;font-family:monospace;'>{r['Pass_Off']:.0f} / {r['Rush_Off']:.0f}</td>"
                    f"<td style='color:#a1a1aa;font-family:monospace;'>{r['Pass_Def']:.0f} / {r['Rush_Def']:.0f}</td>"
                    f"<td style='color:#a1a1aa;font-family:monospace;'>{r['ST_Elo']:.0f}</td>"
                    f"</tr>"
                )
            table_html = (
                "<table class='pro-table'><thead><tr>"
                "<th>RK</th><th>TEAM</th><th>TEAM ELO</th><th>OFF ELO</th><th>DEF ELO</th><th>PASS/RUSH OFF</th><th>PASS/RUSH DEF</th><th>ST ELO</th>"
                "</tr></thead><tbody>" + "".join(rows_html) + "</tbody></table>"
            )
            st.markdown(table_html, unsafe_allow_html=True)

    with col_viz:
        if data_loaded:
            st.markdown("### OFFENSE VS. DEFENSE ELO QUADRANT")
            fig = px.scatter(
                df_ranks, x="Offense_Elo", y="Defense_Elo", text="Team",
                color="Final_Rating", color_continuous_scale=["#dc2626", "#facc15", "#10b981"]
            )
            fig.add_hline(y=1500, line_dash="dash", line_color="#3f3f46")
            fig.add_vline(x=1500, line_dash="dash", line_color="#3f3f46")
            fig.update_traces(textposition="top center", marker=dict(size=12, line=dict(width=1, color="#ffffff")))
            fig.update_layout(
                paper_bgcolor="#111115", plot_bgcolor="#111115", font=dict(color="#ffffff"),
                height=520, margin=dict(l=15, r=15, t=20, b=15), coloraxis_showscale=False
            )
            st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.markdown("### 🔬 TEAM & QUARTERBACK MICRO / MACRO EFFICIENCY LAB")
    try:
        df_team_mm = load_tab("Team Micro Macro").sort_values(by="Off_EPA_Play", ascending=False)
        df_qb_mm = load_tab("QB Micro Macro").sort_values(by="EPA_Play", ascending=False)
        sub_t, sub_q = st.tabs(["🏟️ TEAM OFFENSE & DEFENSE EFFICIENCY", "🎯 QUARTERBACK MICRO EFFICIENCY"])
        with sub_t:
            t_rows = []
            for _, r in df_team_mm.iterrows():
                t_rows.append(
                    f"<tr>"
                    f"<td>{team_badge(r['Team'], size=24)}</td>"
                    f"<td style='font-family:monospace;font-weight:700;color:#10b981;'>{r['Off_EPA_Play']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Off_Success_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_Explosive_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_3rd_Conv']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_RZ_TD_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;font-weight:700;color:#38bdf8;'>{r['Def_EPA_Allowed']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Def_Success_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_Sack_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;font-weight:700;'>{int(r['Turnover_Diff']):+d}</td>"
                    f"</tr>"
                )
            st.markdown(
                "<table class='pro-table'><thead><tr>"
                "<th>TEAM</th><th>OFF EPA</th><th>OFF SUCC%</th><th>EXP%</th><th>3RD%</th><th>RZ TD%</th><th>DEF EPA</th><th>DEF SUCC%</th><th>SACK%</th><th>TO DIFF</th>"
                "</tr></thead><tbody>" + "".join(t_rows) + "</tbody></table>",
                unsafe_allow_html=True
            )
        with sub_q:
            q_rows = []
            for idx, r in df_qb_mm.reset_index(drop=True).iterrows():
                q_rows.append(
                    f"<tr>"
                    f"<td style='color:#a1a1aa;font-weight:800;'>#{idx+1}</td>"
                    f"<td style='font-weight:700;'>{r['Quarterback']}</td>"
                    f"<td>{team_badge(r['Team'], size=24)}</td>"
                    f"<td style='font-family:monospace;'>{int(r['Dropbacks'])}</td>"
                    f"<td style='font-family:monospace;font-weight:700;color:#10b981;'>{r['EPA_Play']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Success_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['CPOE']:+.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Air_Yards']:.1f} / {r['YAC']:.1f}</td>"
                    f"<td style='font-family:monospace;'>{r['Sack_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{int(r['Pass_TDs'])} / {int(r['INTs'])}</td>"
                    f"</tr>"
                )
            st.markdown(
                "<table class='pro-table'><thead><tr>"
                "<th>RK</th><th>QUARTERBACK</th><th>TEAM</th><th>DB</th><th>EPA/PLAY</th><th>SUCC%</th><th>CPOE</th><th>AIR / YAC</th><th>SACK%</th><th>TD / INT</th>"
                "</tr></thead><tbody>" + "".join(q_rows) + "</tbody></table>",
                unsafe_allow_html=True
            )
    except Exception as e:
        st.info(f"Run Cell 3 & Cell 5 in Colab to populate Micro/Macro Efficiency tabs ({e}).")
with tab3:
    st.markdown("### 🎯 PAST & UPCOMING WEEKLY MATCHUPS, BETTING ODDS & INJURY IMPACT")
    try:
        df_sched = load_tab("Full Season Schedule")
        df_meta = load_tab("Meta Info")
        avail_wks = sorted(df_sched["Week"].dropna().astype(int).unique().tolist())
        curr_wk = int(df_meta.iloc[0]["Current_Week"]) if (not df_meta.empty and "Current_Week" in df_meta.columns) else avail_wks[-1]
        def_idx = avail_wks.index(curr_wk) if curr_wk in avail_wks else len(avail_wks) - 1

        c_w1, c_w2, c_w3 = st.columns([1.4, 1.4, 2])
        with c_w1:
            sel_wk = st.selectbox(
                "Select Week (Past & Upcoming):",
                avail_wks,
                index=def_idx,
                format_func=lambda w: f"Week {w} {'(Current)' if w == curr_wk else ('(Final)' if w < curr_wk else '(Upcoming)')}"
            )
        with c_w2:
            tm_flt = st.selectbox("Filter by Team:", ["All Teams"] + sorted(df_sched["Home"].dropna().unique().tolist()))
        with c_w3:
            st.write("")
            val_only = st.checkbox("Only Show High-Edge Value Picks (Edge ≥ 3.0 pts)", value=False)

        wk_games = df_sched[df_sched["Week"] == sel_wk].copy()
        if tm_flt != "All Teams":
            wk_games = wk_games[(wk_games["Home"] == tm_flt) | (wk_games["Away"] == tm_flt)]
        if val_only:
            wk_games = wk_games[pd.to_numeric(wk_games["Point_Edge"], errors="coerce") >= 3.0]

        g_cols = st.columns(2)
        for idx, (_, g) in enumerate(wk_games.iterrows()):
            with g_cols[idx % 2]:
                a_tm, h_tm = g["Away"], g["Home"]
                a_wp, h_wp = float(g["Away_Win%"]), float(g["Home_Win%"])
                edge_v = float(g["Point_Edge"]) if pd.notna(g["Point_Edge"]) else 0.0
                is_edge = edge_v >= 3.0 and g["Status"] == "UPCOMING"
                card_cls = "match-card match-card-edge" if is_edge else "match-card"
                sig_bg = "#059669" if is_edge else ("#2563eb" if g["Status"] == "FINAL" else "#27272a")
                sig_fg = "#ffffff" if (is_edge or g["Status"] == "FINAL") else "#a1a1aa"

                ou_str = g["Over_Under"] if pd.notna(g["Over_Under"]) and str(g["Over_Under"]).strip() != "" else "TBD"
                aml_str = g["Away_ML"] if pd.notna(g["Away_ML"]) and str(g["Away_ML"]).strip() != "" else "-"
                hml_str = g["Home_ML"] if pd.notna(g["Home_ML"]) and str(g["Home_ML"]).strip() != "" else "-"
                inj_txt = str(g["Injury_Report"]) if pd.notna(g["Injury_Report"]) else "Healthy / No Major Outs"
                inj_pts = str(g["Injury_Net_Pts"]) if pd.notna(g["Injury_Net_Pts"]) else "0.0 pts"

                if inj_txt != "Healthy / No Major Outs":
                    items_html = []
                    for item in inj_txt.split(" | "):
                        part_tm = item.split(":")[0].strip() if ":" in item else ""
                        logo_tag = f"<img src='{get_logo(part_tm)}' width='16' style='vertical-align:middle;margin-right:5px;'>" if part_tm in TEAM_INFO else ""
                        items_html.append(f"<div style='margin-top:4px;'>{logo_tag}<span style='color:#fca5a5;'>{item}</span></div>")
                    inj_banner = (
                        f"<div style='background:rgba(220,38,38,0.12);border-left:3px solid #dc2626;padding:8px 11px;border-radius:0 6px 6px 0;margin-top:10px;font-size:0.82rem;'>"
                        f"<div style='color:#f87171;font-weight:800;font-size:0.74rem;letter-spacing:0.5px;'>🏥 INJURY REPORT & SPREAD IMPACT ({inj_pts})</div>"
                        f"{''.join(items_html)}</div>"
                    )
                else:
                    inj_banner = "<div style='background:rgba(16,185,129,0.08);border-left:3px solid #10b981;padding:6px 11px;border-radius:0 6px 6px 0;margin-top:10px;font-size:0.8rem;color:#6ee7b7;'>✅ Healthy / No Major Star Outs</div>"

                card_html = (
                    f"<div class='{card_cls}'>"
                    f"<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;'>"
                    f"<span style='color:#a1a1aa;font-size:0.8rem;font-weight:600;'>{g['Date']} • {g['Score_Time']} • {g['Weather_Context']}</span>"
                    f"<span style='background:{sig_bg};color:{sig_fg};padding:3px 10px;border-radius:6px;font-size:0.76rem;font-weight:800;'>{g['Signal_Result']}</span>"
                    f"</div>"
                    f"<div style='display:flex;justify-content:space-between;align-items:center;'>"
                    f"<div style='display:flex;align-items:center;gap:10px;'><img src='{get_logo(a_tm)}' width='34'><span style='font-size:1.25rem;font-weight:800;'>{a_tm}</span><span style='color:#38bdf8;font-family:monospace;font-weight:700;'>{a_wp:.1f}%</span></div>"
                    f"<span style='color:#52525b;font-weight:800;'>@</span>"
                    f"<div style='display:flex;align-items:center;gap:10px;'><span style='color:#10b981;font-family:monospace;font-weight:700;'>{h_wp:.1f}%</span><span style='font-size:1.25rem;font-weight:800;'>{h_tm}</span><img src='{get_logo(h_tm)}' width='34'></div>"
                    f"</div>"
                    f"<div style='width:100%;height:7px;background:#27272a;border-radius:4px;overflow:hidden;margin:10px 0;display:flex;'>"
                    f"<div style='width:{a_wp}%;background:#38bdf8;'></div><div style='width:{h_wp}%;background:#10b981;'></div>"
                    f"</div>"
                    f"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:8px;'>"
                    f"<div style='background:#18181d;padding:6px;border-radius:6px;text-align:center;'><div style='color:#a1a1aa;font-size:0.68rem;'>MODEL SPREAD</div><b style='font-family:monospace;font-size:0.85rem;'>{g['Model_Spread']}</b></div>"
                    f"<div style='background:#18181d;padding:6px;border-radius:6px;text-align:center;'><div style='color:#a1a1aa;font-size:0.68rem;'>VEGAS SPREAD</div><b style='font-family:monospace;font-size:0.85rem;'>{g['Vegas_Spread']}</b></div>"
                    f"<div style='background:#18181d;padding:6px;border-radius:6px;text-align:center;'><div style='color:#a1a1aa;font-size:0.68rem;'>OVER / UNDER</div><b style='font-family:monospace;font-size:0.85rem;'>{ou_str}</b></div>"
                    f"<div style='background:#18181d;padding:6px;border-radius:6px;text-align:center;'><div style='color:#a1a1aa;font-size:0.68rem;'>MONEYLINE</div><b style='font-family:monospace;font-size:0.82rem;'>{aml_str} / {hml_str}</b></div>"
                    f"</div>"
                    f"{inj_banner}"
                    f"</div>"
                )
                st.markdown(card_html, unsafe_allow_html=True)
    except Exception as e:
        st.info(f"Run updated Cell 5 in Colab to populate 'Full Season Schedule' ({e}).")
with tab4:
    st.markdown("### 🎲 10,000-RUN MONTE CARLO PLAYOFF & SUPER BOWL LXI ODDS")
    if data_loaded:
        rows_mc = []
        for idx, r in df_mc.iterrows():
            rows_mc.append(
                f"<tr>"
                f"<td style='color:#a1a1aa;font-weight:800;'>#{idx+1}</td>"
                f"<td>{team_badge(r['Team'], size=26)}</td>"
                f"<td style='color:#a1a1aa;'>{r['Conf']}</td>"
                f"<td style='font-family:monospace;font-weight:700;'>{r['Proj_Wins']:.1f}</td>"
                f"<td style='font-family:monospace;color:#38bdf8;font-weight:700;'>{r['Playoff%']:.1f}%</td>"
                f"<td style='font-family:monospace;color:#a855f7;font-weight:700;'>{r['Win_Div%']:.1f}%</td>"
                f"<td><span style='background:#10b981;color:#000;padding:3px 9px;border-radius:5px;font-weight:800;font-family:monospace;'>{r['Win_SB_LXI%']:.1f}%</span></td>"
                f"</tr>"
            )
        mc_html = (
            "<table class='pro-table'><thead><tr>"
            "<th>RK</th><th>TEAM</th><th>CONF</th><th>PROJ WINS</th><th>MAKE PLAYOFFS%</th><th>WIN DIV%</th><th>WIN SB LXI%</th>"
            "</tr></thead><tbody>" + "".join(rows_mc) + "</tbody></table>"
        )
        st.markdown(mc_html, unsafe_allow_html=True)

with tab5:
    st.markdown("### ⚡ INTERACTIVE HEAD-TO-HEAD MATCHUP SIMULATOR")
    if data_loaded:
        tm_list = sorted(df_ranks["Team"].tolist())
        s1, s2, s3 = st.columns([1.5, 1.5, 1])
        with s1:
            away_sim = st.selectbox("Away Team", tm_list, index=tm_list.index("DET") if "DET" in tm_list else 0)
        with s2:
            home_sim = st.selectbox("Home Team", tm_list, index=tm_list.index("KC") if "KC" in tm_list else 1)
        with s3:
            st.write("")
            neutral_sim = st.checkbox("Neutral Site (No HFA)", value=False)

        lk = df_ranks.set_index("Team").to_dict("index")
        ad, hd = lk[away_sim], lk[home_sim]
        hfa_val = 0.0 if neutral_sim else float(hd.get("Venue_HFA", 48.0))
        sty = (0.62 * (hd["Pass_Off"] - ad["Pass_Def"]) + 0.38 * (hd["Rush_Off"] - ad["Rush_Def"])) - (
              0.62 * (ad["Pass_Off"] - hd["Pass_Def"]) + 0.38 * (ad["Rush_Off"] - hd["Rush_Def"]))
        diff = (0.60 * (hd["Final_Rating"] - ad["Final_Rating"])) + (0.40 * sty) + hfa_val
        h_prob = 1 / (1 + 10 ** (-diff / 400))
        sp = diff / 25.0
        fav_str = f"{home_sim} -{abs(sp):.1f}" if sp > 0 else (f"{away_sim} -{abs(sp):.1f}" if sp < 0 else "Pick'em")

        sim_banner = (
            f"<div style='background:#121216;border:1px solid #27272a;border-radius:12px;padding:18px 24px;margin-top:10px;display:flex;justify-content:space-around;align-items:center;'>"
            f"<div style='text-align:center;'><img src='{get_logo(away_sim)}' width='54'><div style='font-size:1.3rem;font-weight:800;margin-top:4px;'>{away_sim}</div><div style='color:#38bdf8;font-family:monospace;font-size:1.2rem;font-weight:800;'>{(1-h_prob)*100:.1f}%</div></div>"
            f"<div style='text-align:center;'><div style='color:#a1a1aa;font-size:0.75rem;font-weight:700;'>PROJECTED LINE</div><div style='background:#10b981;color:#000;padding:6px 16px;border-radius:8px;font-size:1.35rem;font-weight:800;font-family:monospace;margin-top:6px;'>{fav_str}</div></div>"
            f"<div style='text-align:center;'><img src='{get_logo(home_sim)}' width='54'><div style='font-size:1.3rem;font-weight:800;margin-top:4px;'>{home_sim}</div><div style='color:#10b981;font-family:monospace;font-size:1.2rem;font-weight:800;'>{h_prob*100:.1f}%</div></div>"
            f"</div>"
        )
        st.markdown(sim_banner, unsafe_allow_html=True)

with tab6:
    st.markdown("### 📊 POSITION ELO LEADERBOARDS (RATE + VOLUME Z-SCORE)")
    try:
        df_pos = load_tab("Position Elos")
        p1, p2 = st.columns([1.2, 2.8])
        with p1:
            pos_flt = st.selectbox("Position Group:", ["ALL", "QB", "RB", "WR", "TE", "OL", "DL", "LB", "DB"])
        with p2:
            p_search = st.text_input("Search Player or Team:", placeholder="e.g., Gibbs, DET, Hutchinson...")

        sub_p = df_pos.copy()
        if pos_flt != "ALL":
            sub_p = sub_p[sub_p["Pos"] == pos_flt]
        if p_search:
            sub_p = sub_p[
                sub_p["Player"].astype(str).str.contains(p_search, case=False, na=False) |
                sub_p["Team"].astype(str).str.contains(p_search, case=False, na=False)
            ]
        sub_p = sub_p.sort_values(by="Pos_Elo", ascending=False).reset_index(drop=True)
        p_rows = []
        for idx, r in sub_p.iterrows():
            p_rows.append(
                f"<tr>"
                f"<td style='color:#a1a1aa;font-weight:800;'>#{idx+1}</td>"
                f"<td><span style='background:#27272a;color:#10b981;padding:2px 8px;border-radius:4px;font-weight:800;font-size:0.78rem;'>{r['Pos']}</span></td>"
                f"<td style='font-weight:700;'>{r['Player']}</td>"
                f"<td>{team_badge(r['Team'], size=24)}</td>"
                f"<td style='font-family:monospace;color:#a1a1aa;'>{r['Volume']}</td>"
                f"<td>{elo_pill(r['Pos_Elo'])}</td>"
                f"<td style='color:#d4d4d8;font-size:0.84rem;'>{r['Key_Metric']}</td>"
                f"</tr>"
            )
        pos_html = (
            "<table class='pro-table'><thead><tr>"
            "<th>RK</th><th>POS</th><th>PLAYER / UNIT</th><th>TEAM</th><th>VOL</th><th>POS ELO</th><th>KEY PRODUCTION METRICS</th>"
            "</tr></thead><tbody>" + "".join(p_rows) + "</tbody></table>"
        )
        st.markdown(pos_html, unsafe_allow_html=True)
    except Exception as e:
        st.info(f"Position Elos tab loading error: {e}")

with tab7:
    c_a1, c_a2 = st.columns(2)
    with c_a1:
        st.markdown("### 📈 WEEKLY MODEL ACCURACY (SU & ATS)")
        try:
            df_acc = load_tab("Model Accuracy")
            a_rows = []
            for _, r in df_acc.iterrows():
                a_rows.append(
                    f"<tr>"
                    f"<td style='font-weight:800;'>Week {int(r['Week'])}</td>"
                    f"<td style='font-family:monospace;'>{int(r['Games'])}</td>"
                    f"<td style='font-family:monospace;color:#10b981;font-weight:700;'>{r['Straight_Up']} ({r['SU_Win%']:.1f}%)</td>"
                    f"<td style='font-family:monospace;color:#38bdf8;font-weight:700;'>{r['ATS_Record']} ({r['ATS_Win%']:.1f}%)</td>"
                    f"</tr>"
                )
            st.markdown(
                "<table class='pro-table'><thead><tr><th>WEEK</th><th>GAMES</th><th>STRAIGHT UP</th><th>AGAINST SPREAD</th></tr></thead><tbody>"
                + "".join(a_rows) + "</tbody></table>",
                unsafe_allow_html=True
            )
        except Exception as e:
            st.info(f"Accuracy tab unavailable: {e}")
    with c_a2:
        st.markdown("### 🧠 4TH-DOWN COACHING AGGRESSION & WP")
        if data_loaded:
            r_rows = []
            for idx, r in df_risk.reset_index(drop=True).iterrows():
                r_rows.append(
                    f"<tr>"
                    f"<td style='color:#a1a1aa;font-weight:800;'>#{idx+1}</td>"
                    f"<td>{team_badge(r['posteam'], size=24)}</td>"
                    f"<td style='font-family:monospace;'>{int(r['Attempts'])}</td>"
                    f"<td style='font-family:monospace;'>{r['Conversion%']:.1f}%</td>"
                    f"<td style='font-family:monospace;font-weight:700;color:#10b981;'>{r['Total_WP_Gained%']:+.1f}%</td>"
                    f"</tr>"
                )
            st.markdown(
                "<table class='pro-table'><thead><tr><th>RK</th><th>TEAM</th><th>ATT</th><th>CONV%</th><th>NET WP GAINED</th></tr></thead><tbody>"
                + "".join(r_rows) + "</tbody></table>",
                unsafe_allow_html=True
            )
