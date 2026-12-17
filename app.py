import streamlit as st
import pandas as pd
import plotly.express as px
import requests

st.set_page_config(
    page_title="NFL Equity Lab | Grades, Elos & Matchup Search",
    page_icon="🏈",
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
    slug = TEAM_INFO.get(t, ("nfl", "#0ea5e9"))[0]
    cdn = ".".join(["a", "espncdn", "com"])
    return f"https://{cdn}/i/teamlogos/nfl/500/{slug}.png"

def team_badge(team, size=20, bold=True):
    t = str(team).strip().upper()
    w = "700" if bold else "500"
    return f"<span style='display:inline-flex;align-items:center;gap:6px;'><img src='{get_logo(t)}' width='{size}' height='{size}' style='object-fit:contain;'><span style='font-weight:{w};color:#111827;'>{t}</span></span>"

def elo_to_grade(val):
    v = float(val)
    return max(35.0, min(99.0, 68.0 + ((v - 1500.0) * 0.16)))

def elo_pill(val):
    v = float(val)
    g = elo_to_grade(v)
    if g >= 85:
        bg, fg = "#047857", "#ffffff"
    elif g >= 76:
        bg, fg = "#16a34a", "#ffffff"
    elif g >= 66:
        bg, fg = "#eab308", "#111827"
    elif g >= 56:
        bg, fg = "#ea580c", "#ffffff"
    else:
        bg, fg = "#dc2626", "#ffffff"
    return (
        f'<span style="display:inline-flex;align-items:center;gap:4px;">'
        f'<span style="background:{bg};color:{fg};padding:2px 6px;border-radius:3px;font-weight:800;font-family:monospace;font-size:0.78rem;">{g:.1f}</span>'
        f'<span style="color:#64748b;font-family:monospace;font-size:0.72rem;">{v:.0f}</span>'
        f'</span>'
    )

st.markdown("""
<style>
.stApp { background-color: #f4f5f7; color: #111827; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 0.7rem; padding-bottom: 2rem; max-width: 1320px; }
.lab-topbar { background: #111317; color: #f9fafb; border-bottom: 3px solid #16a34a; padding: 11px 18px; border-radius: 5px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
.table-wrap { width: 100%; overflow-x: auto; border: 1px solid #d1d5db; border-radius: 5px; background: #ffffff; margin-bottom: 12px; }
.pro-table { width: 100%; border-collapse: collapse; font-size: 0.82rem; background: #ffffff; }
.pro-table th { position: sticky; top: 0; z-index: 2; background: #1e2229; color: #e5e7eb; font-size: 0.7rem; font-weight: 700; letter-spacing: 0.5px; text-transform: uppercase; padding: 9px 10px; text-align: left; border-bottom: 2px solid #16a34a; white-space: nowrap; }
.pro-table td { padding: 7px 10px; border-bottom: 1px solid #e5e7eb; color: #111827; vertical-align: middle; white-space: nowrap; }
.pro-table tr:nth-child(even) td { background: #f9fafb; }
.pro-table tr:hover td { background: #ecfdf5; }
.stTabs [data-baseweb="tab-list"] { gap: 4px; background: #e5e7eb; padding: 4px; border-radius: 5px; border: 1px solid #d1d5db; flex-wrap: wrap; }
.stTabs [data-baseweb="tab"] { border-radius: 4px; padding: 8px 15px; font-weight: 700; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.3px; }
.stTabs [data-baseweb="tab"] p { color: #1f2937 !important; }
.stTabs [aria-selected="true"] { background: #111317 !important; border-bottom: 2px solid #16a34a !important; }
.stTabs [aria-selected="true"] p { color: #ffffff !important; font-weight: 800 !important; }
.stButton > button, .stDownloadButton > button { background: #ffffff !important; border: 1px solid #9ca3af !important; border-radius: 4px !important; }
.stButton > button p, .stDownloadButton > button p { color: #111827 !important; font-weight: 700 !important; font-size: 0.78rem !important; }
.stButton > button:hover, .stDownloadButton > button:hover { background: #16a34a !important; border-color: #16a34a !important; }
.stButton > button:hover p, .stDownloadButton > button:hover p { color: #ffffff !important; }
.match-card { background: #ffffff; border: 1px solid #d1d5db; border-radius: 5px; padding: 12px 14px; margin-bottom: 10px; color: #111827; }
.match-card-edge { border: 2px solid #16a34a; background: #f0fdf4; }
</style>
""", unsafe_allow_html=True)
@st.cache_data(ttl=300)
def load_tab(tab_name):
    encoded_tab = tab_name.replace(" ", "%20").replace("&", "%26")
    host = ".".join(["docs", "google", "com"])
    url = f"https://{host}/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={encoded_tab}"
    return pd.read_csv(url)

try:
    df_meta_hdr = load_tab("Meta Info")
    sync_label = f"Updated {df_meta_hdr.iloc[0]['Last_Updated']} • Thru Wk {int(df_meta_hdr.iloc[0]['Through_Week'])}" if not df_meta_hdr.empty else "Live Sheet Sync"
except Exception:
    sync_label = "Live Sheet Sync"

n_left, n_right = st.columns([5.2, 1])
with n_left:
    st.markdown(
        f"<div class='lab-topbar'>"
        f"<div><span style='font-size:1.15rem;font-weight:900;letter-spacing:0.5px;'>NFL EQUITY <span style='color:#22c55e;'>LAB</span></span>"
        f"<span style='color:#9ca3af;font-size:0.78rem;margin-left:12px;'>Unit Grades & Elos • Play-by-Play Search • Funnel Edges • Odds</span></div>"
        f"<span style='color:#d1d5db;font-size:0.73rem;font-family:monospace;'>{sync_label}</span>"
        f"</div>",
        unsafe_allow_html=True
    )
with n_right:
    if st.button("Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

@st.cache_data(ttl=60)
def fetch_live_nfl_scoreboard():
    try:
        host = ".".join(["site", "api", "espn", "com"])
        url = f"https://{host}/apis/site/v2/sports/football/nfl/scoreboard"
        res = requests.get(url, timeout=5).json()
        wk_num = res.get("week", {}).get("number", "")
        games_out = []
        for ev in res.get("events", []):
            comp = ev.get("competitions", [{}])[0]
            status_obj = comp.get("status", {}).get("type", {})
            state = status_obj.get("state", "pre")
            detail = status_obj.get("shortDetail", "TBD")
            competitors = comp.get("competitors", [])
            away = next((c for c in competitors if c.get("homeAway") == "away"), {})
            home = next((c for c in competitors if c.get("homeAway") == "home"), {})
            a_abbr = away.get("team", {}).get("abbreviation", "AWY")
            h_abbr = home.get("team", {}).get("abbreviation", "HME")
            if a_abbr == "WSH": a_abbr = "WAS"
            if h_abbr == "WSH": h_abbr = "WAS"
            if a_abbr == "LAR": a_abbr = "LA"
            if h_abbr == "LAR": h_abbr = "LA"
            odds_list = comp.get("odds", [])
            odds_str = odds_list[0].get("details", "") if odds_list else ""
            games_out.append({
                "state": state, "detail": detail,
                "away": a_abbr, "away_score": away.get("score", "0"),
                "home": h_abbr, "home_score": home.get("score", "0"),
                "odds": odds_str
            })
        return wk_num, games_out
    except Exception:
        return "", []

live_wk, live_games = fetch_live_nfl_scoreboard()
if live_games:
    strip = []
    for lg in live_games:
        st_type = lg["state"]
        a_sc = lg["away_score"] if st_type != "pre" else "-"
        h_sc = lg["home_score"] if st_type != "pre" else "-"
        tag_col = "#dc2626" if st_type == "in" else "#4b5563"
        strip.append(
            f"<div style='min-width:146px;background:#ffffff;border:1px solid #d1d5db;border-radius:4px;padding:6px 9px;flex-shrink:0;font-size:0.75rem;'>"
            f"<div style='display:flex;justify-content:space-between;margin-bottom:3px;'><span style='color:{tag_col};font-weight:700;font-size:0.65rem;'>{lg['detail']}</span><span style='color:#047857;font-family:monospace;font-size:0.64rem;font-weight:700;'>{lg['odds']}</span></div>"
            f"<div style='display:flex;justify-content:space-between;'><span>{team_badge(lg['away'], size=14)}</span><b>{a_sc}</b></div>"
            f"<div style='display:flex;justify-content:space-between;margin-top:2px;'><span>{team_badge(lg['home'], size=14)}</span><b>{h_sc}</b></div>"
            f"</div>"
        )
    st.markdown(
        f"<div style='display:flex;gap:6px;overflow-x:auto;padding-bottom:6px;margin-bottom:8px;'>{''.join(strip)}</div>",
        unsafe_allow_html=True
    )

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
    summary_bar = (
        f"<div style='background:#ffffff;border:1px solid #d1d5db;border-left:4px solid #16a34a;border-radius:4px;padding:8px 14px;margin-bottom:10px;"
        f"display:flex;justify-content:space-around;flex-wrap:wrap;gap:12px;font-size:0.82rem;color:#111827;'>"
        f"<span><b>#1 Overall:</b> {team_badge(t1['Team'], size=16)} {elo_pill(t1['Final_Rating'])}</span>"
        f"<span><b>#1 Offense:</b> {team_badge(best_off['Team'], size=16)} {elo_pill(best_off['Offense_Elo'])}</span>"
        f"<span><b>#1 Defense:</b> {team_badge(best_def['Team'], size=16)} {elo_pill(best_def['Defense_Elo'])}</span>"
        f"<span><b>SB LXI Fav:</b> {team_badge(sb1['Team'], size=16)} <b style='color:#047857;font-family:monospace;'>{sb1['Win_SB_LXI%']:.1f}%</b></span>"
        f"</div>"
    )
    st.markdown(summary_bar, unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Players & Search",
    "Matchups & Funnels",
    "Power Rankings",
    "Team & H2H",
    "Playoffs & Accuracy"
])
with tab1:
    sub_p1, sub_p2, sub_p3, sub_p4 = st.tabs([
        "Position Grades & Elos",
        "Team Offense Splits",
        "Team Defense Splits",
        "QB Efficiency"
    ])
    with sub_p1:
        try:
            df_pos = load_tab("Position Elos")
            f1, f2, f3 = st.columns([1.0, 1.0, 2.2])
            with f1:
                pos_flt = st.selectbox("Position:", ["ALL", "QB", "RB", "WR", "TE", "OL", "DL", "LB", "DB"])
            with f2:
                tm_opts = ["ALL"] + sorted(df_pos["Team"].dropna().astype(str).unique().tolist())
                tm_p_flt = st.selectbox("Team:", tm_opts, key="pos_tm_flt")
            with f3:
                p_search = st.text_input("Search Player or Team:", placeholder="e.g., Gibbs, DET, Hutchinson...")

            sub_p = df_pos.copy()
            if pos_flt != "ALL":
                sub_p = sub_p[sub_p["Pos"] == pos_flt]
            if tm_p_flt != "ALL":
                sub_p = sub_p[sub_p["Team"] == tm_p_flt]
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
                    f"<td style='color:#64748b;font-weight:700;'>{idx+1}</td>"
                    f"<td><span style='background:#e2e8f0;color:#0f172a;padding:2px 6px;border-radius:3px;font-weight:700;font-size:0.74rem;'>{r['Pos']}</span></td>"
                    f"<td style='font-weight:700;color:#0f172a;'>{r['Player']}</td>"
                    f"<td>{team_badge(r['Team'], size=18)}</td>"
                    f"<td style='font-family:monospace;color:#475569;'>{r['Volume']}</td>"
                    f"<td>{elo_pill(r['Pos_Elo'])}</td>"
                    f"<td style='color:#334155;font-size:0.8rem;'>{r['Key_Metric']}</td>"
                    f"</tr>"
                )
            pos_html = (
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>POS</th><th>PLAYER / UNIT</th><th>TEAM</th><th>VOL</th><th>GRADE / ELO</th><th>KEY PRODUCTION</th>"
                "</tr></thead><tbody>" + "".join(p_rows) + "</tbody></table></div>"
            )
            st.markdown(pos_html, unsafe_allow_html=True)
            st.download_button("Export Position Grades CSV", sub_p.to_csv(index=False), f"nfl_position_grades_{pos_flt}.csv", "text/csv")
        except Exception as e:
            st.info(f"Position Elos loading error: {e}")

    with sub_p2:
        try:
            df_off = load_tab("Team Micro Macro").sort_values(by="Off_EPA_Play", ascending=False).reset_index(drop=True)
            o_rows = []
            for idx, r in df_off.iterrows():
                o_rows.append(
                    f"<tr>"
                    f"<td style='color:#64748b;font-weight:700;'>{idx+1}</td>"
                    f"<td>{team_badge(r['Team'], size=18)}</td>"
                    f"<td style='font-family:monospace;font-weight:700;color:#047857;'>{r['Off_EPA_Play']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Pass_EPA']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Rush_EPA']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Off_Success_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_Explosive_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_3rd_Conv']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_RZ_TD_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;color:#b91c1c;font-weight:700;'>{int(r['Turnovers_Lost'])}</td>"
                    f"</tr>"
                )
            st.markdown(
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>TEAM</th><th>OFF EPA/PLAY</th><th>PASS EPA</th><th>RUSH EPA</th><th>SUCCESS%</th><th>EXPLOSIVE%</th><th>3RD%</th><th>RZ TD%</th><th>GIVEAWAYS</th>"
                "</tr></thead><tbody>" + "".join(o_rows) + "</tbody></table></div>",
                unsafe_allow_html=True
            )
        except Exception as e:
            st.info(f"Offense stats loading error: {e}")
    with sub_p3:
        try:
            df_def = load_tab("Team Micro Macro").sort_values(by="Def_EPA_Allowed", ascending=True).reset_index(drop=True)
            d_rows = []
            for idx, r in df_def.iterrows():
                d_rows.append(
                    f"<tr>"
                    f"<td style='color:#64748b;font-weight:700;'>{idx+1}</td>"
                    f"<td>{team_badge(r['Team'], size=18)}</td>"
                    f"<td style='font-family:monospace;font-weight:700;color:#047857;'>{r['Def_EPA_Allowed']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Def_Success_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_Explosive_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_3rd_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_RZ_TD_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_Sack_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;color:#047857;font-weight:700;'>{int(r['Takeaways'])}</td>"
                    f"<td style='font-family:monospace;font-weight:700;'>{int(r['Turnover_Diff']):+d}</td>"
                    f"</tr>"
                )
            st.markdown(
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>TEAM</th><th>DEF EPA ALLOWED</th><th>SUCC ALLOW%</th><th>EXP ALLOW%</th><th>3RD ALLOW%</th><th>RZ TD ALLOW%</th><th>SACK%</th><th>TAKEAWAYS</th><th>TO DIFF</th>"
                "</tr></thead><tbody>" + "".join(d_rows) + "</tbody></table></div>",
                unsafe_allow_html=True
            )
        except Exception as e:
            st.info(f"Defense stats loading error: {e}")

    with sub_p4:
        try:
            df_qb_mm = load_tab("QB Micro Macro").sort_values(by="EPA_Play", ascending=False).reset_index(drop=True)
            q_rows = []
            for idx, r in df_qb_mm.iterrows():
                q_rows.append(
                    f"<tr>"
                    f"<td style='color:#64748b;font-weight:700;'>{idx+1}</td>"
                    f"<td style='font-weight:700;color:#0f172a;'>{r['Quarterback']}</td>"
                    f"<td>{team_badge(r['Team'], size=18)}</td>"
                    f"<td style='font-family:monospace;'>{int(r['Dropbacks'])}</td>"
                    f"<td style='font-family:monospace;font-weight:700;color:#047857;'>{r['EPA_Play']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Success_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['CPOE']:+.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Air_Yards']:.1f} / {r['YAC']:.1f}</td>"
                    f"<td style='font-family:monospace;'>{r['Sack_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{int(r['Pass_TDs'])} / {int(r['INTs'])}</td>"
                    f"</tr>"
                )
            st.markdown(
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>QUARTERBACK</th><th>TEAM</th><th>DB</th><th>EPA/PLAY</th><th>SUCC%</th><th>CPOE</th><th>AIR / YAC</th><th>SACK%</th><th>TD / INT</th>"
                "</tr></thead><tbody>" + "".join(q_rows) + "</tbody></table></div>",
                unsafe_allow_html=True
            )
        except Exception as e:
            st.info(f"QB stats loading error: {e}")
with tab2:
    sub_m1, sub_m2 = st.tabs(["Weekly Matchups & Odds", "Matchup Funnels & Prop Edges"])
    try:
        df_sched = load_tab("Full Season Schedule")
        df_meta = load_tab("Meta Info")
        avail_wks = sorted(df_sched["Week"].dropna().astype(int).unique().tolist())
        curr_wk = int(df_meta.iloc[0]["Current_Week"]) if (not df_meta.empty and "Current_Week" in df_meta.columns) else avail_wks[-1]
        def_idx = avail_wks.index(curr_wk) if curr_wk in avail_wks else len(avail_wks) - 1

        with sub_m1:
            c_w1, c_w2, c_w3 = st.columns([1.2, 1.2, 1.8])
            with c_w1:
                sel_wk = st.selectbox(
                    "Week:",
                    avail_wks,
                    index=def_idx,
                    format_func=lambda w: f"Week {w} {'(Current)' if w == curr_wk else ('(Final)' if w < curr_wk else '(Upcoming)')}"
                )
            with c_w2:
                tm_flt = st.selectbox("Team Filter:", ["All Teams"] + sorted(df_sched["Home"].dropna().unique().tolist()))
            with c_w3:
                st.write("")
                val_only = st.checkbox("Value Picks Only (Edge >= 3.0 pts)", value=False)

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
                    sig_bg = "#047857" if is_edge else ("#1e293b" if g["Status"] == "FINAL" else "#e2e8f0")
                    sig_fg = "#ffffff" if (is_edge or g["Status"] == "FINAL") else "#334155"

                    ou_str = g["Over_Under"] if pd.notna(g["Over_Under"]) and str(g["Over_Under"]).strip() != "" else "TBD"
                    aml_str = g["Away_ML"] if pd.notna(g["Away_ML"]) and str(g["Away_ML"]).strip() != "" else "-"
                    hml_str = g["Home_ML"] if pd.notna(g["Home_ML"]) and str(g["Home_ML"]).strip() != "" else "-"
                    inj_txt = str(g["Injury_Report"]) if pd.notna(g["Injury_Report"]) else "Healthy / No Major Outs"
                    inj_pts = str(g["Injury_Net_Pts"]) if pd.notna(g["Injury_Net_Pts"]) else "Even (0.0 pts)"

                    if inj_txt != "Healthy / No Major Outs":
                        items_html = []
                        for item in inj_txt.split(" | "):
                            part_tm = item.split(":")[0].strip() if ":" in item else ""
                            logo_tag = f"<img src='{get_logo(part_tm)}' width='14' style='vertical-align:middle;margin-right:4px;'>" if part_tm in TEAM_INFO else ""
                            items_html.append(f"<div style='margin-top:2px;'>{logo_tag}<span style='color:#7f1d1d;'>{item}</span></div>")
                        inj_banner = (
                            f"<div style='background:#fef2f2;border-left:3px solid #dc2626;padding:6px 9px;border-radius:0 3px 3px 0;margin-top:8px;font-size:0.76rem;'>"
                            f"<div style='color:#991b1b;font-weight:700;'>Injuries ({inj_pts})</div>"
                            f"{''.join(items_html)}</div>"
                        )
                    else:
                        inj_banner = "<div style='background:#f0fdf4;border-left:3px solid #16a34a;padding:5px 9px;border-radius:0 3px 3px 0;margin-top:8px;font-size:0.75rem;color:#166534;'>Healthy / No Major Star Outs</div>"

                    card_html = (
                        f"<div class='{card_cls}'>"
                        f"<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;'>"
                        f"<span style='color:#475569;font-size:0.74rem;font-weight:600;'>{g['Date']} • {g['Score_Time']} • {g['Weather_Context']}</span>"
                        f"<span style='background:{sig_bg};color:{sig_fg};padding:2px 8px;border-radius:3px;font-size:0.7rem;font-weight:700;'>{g['Signal_Result']}</span>"
                        f"</div>"
                        f"<div style='display:flex;justify-content:space-between;align-items:center;'>"
                        f"<div style='display:flex;align-items:center;gap:8px;'><img src='{get_logo(a_tm)}' width='28'><b style='font-size:1.05rem;'>{a_tm}</b><span style='color:#1d4ed8;font-family:monospace;font-weight:700;'>{a_wp:.1f}%</span></div>"
                        f"<span style='color:#94a3b8;font-weight:700;font-size:0.8rem;'>@</span>"
                        f"<div style='display:flex;align-items:center;gap:8px;'><span style='color:#047857;font-family:monospace;font-weight:700;'>{h_wp:.1f}%</span><b style='font-size:1.05rem;'>{h_tm}</b><img src='{get_logo(h_tm)}' width='28'></div>"
                        f"</div>"
                        f"<div style='width:100%;height:6px;background:#e2e8f0;border-radius:3px;overflow:hidden;margin:8px 0;display:flex;'>"
                        f"<div style='width:{a_wp}%;background:#2563eb;'></div><div style='width:{h_wp}%;background:#16a34a;'></div>"
                        f"</div>"
                        f"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:6px;'>"
                        f"<div style='background:#f8fafc;border:1px solid #e2e8f0;padding:5px;border-radius:3px;text-align:center;'><div style='color:#64748b;font-size:0.63rem;font-weight:700;'>MODEL</div><b style='font-family:monospace;font-size:0.78rem;'>{g['Model_Spread']}</b></div>"
                        f"<div style='background:#f8fafc;border:1px solid #e2e8f0;padding:5px;border-radius:3px;text-align:center;'><div style='color:#64748b;font-size:0.63rem;font-weight:700;'>VEGAS</div><b style='font-family:monospace;font-size:0.78rem;'>{g['Vegas_Spread']}</b></div>"
                        f"<div style='background:#f8fafc;border:1px solid #e2e8f0;padding:5px;border-radius:3px;text-align:center;'><div style='color:#64748b;font-size:0.63rem;font-weight:700;'>TOTAL</div><b style='font-family:monospace;font-size:0.78rem;'>{ou_str}</b></div>"
                        f"<div style='background:#f8fafc;border:1px solid #e2e8f0;padding:5px;border-radius:3px;text-align:center;'><div style='color:#64748b;font-size:0.63rem;font-weight:700;'>ML</div><b style='font-family:monospace;font-size:0.74rem;'>{aml_str} / {hml_str}</b></div>"
                        f"</div>"
                        f"{inj_banner}"
                        f"</div>"
                    )
                    st.markdown(card_html, unsafe_allow_html=True)

            st.download_button(f"Export Week {sel_wk} Matchups CSV", wk_games.to_csv(index=False), f"nfl_week_{sel_wk}_odds.csv", "text/csv")
        with sub_m2:
            st.markdown(
                "<div style='background:#ffffff;border:1px solid #d1d5db;border-left:4px solid #16a34a;border-radius:4px;padding:9px 14px;margin-bottom:10px;font-size:0.8rem;color:#334155;'>"
                "<b>Pass & Rush Edge</b> = Offense Elo minus Opponent Defense Elo. "
                "<b>PASS FUNNEL</b> flags pass-heavy scripts (QB/WR/TE props); <b>RUN FUNNEL</b> flags ground-heavy scripts (RB props)."
                "</div>",
                unsafe_allow_html=True
            )
            df_pos = load_tab("Position Elos")
            if "Roster_Status" in df_pos.columns:
                df_pos = df_pos[df_pos["Roster_Status"] == "ACTIVE"].copy()

            f_wk = st.selectbox("Slate Week:", avail_wks, index=def_idx, key="funnel_wk")
            slate_f = df_sched[df_sched["Week"] == f_wk].copy()
            lk = df_ranks.set_index("Team").to_dict("index")

            funnel_rows = []
            for _, g in slate_f.iterrows():
                for off_tm, def_tm in [(g["Away"], g["Home"]), (g["Home"], g["Away"])]:
                    if off_tm in lk and def_tm in lk:
                        p_adv = round(lk[off_tm]["Pass_Off"] - lk[def_tm]["Pass_Def"], 1)
                        r_adv = round(lk[off_tm]["Rush_Off"] - lk[def_tm]["Rush_Def"], 1)
                        top_qb = df_pos[(df_pos["Team"] == off_tm) & (df_pos["Pos"] == "QB")].sort_values("Pos_Elo", ascending=False)
                        top_wr = df_pos[(df_pos["Team"] == off_tm) & (df_pos["Pos"].isin(["WR", "TE"]))].sort_values("Pos_Elo", ascending=False)
                        top_rb = df_pos[(df_pos["Team"] == off_tm) & (df_pos["Pos"] == "RB")].sort_values("Pos_Elo", ascending=False)
                        qb_str = f"{top_qb.iloc[0]['Player']} ({elo_to_grade(top_qb.iloc[0]['Pos_Elo']):.1f})" if not top_qb.empty else "-"
                        wr_str = f"{top_wr.iloc[0]['Player']} ({elo_to_grade(top_wr.iloc[0]['Pos_Elo']):.1f})" if not top_wr.empty else "-"
                        rb_str = f"{top_rb.iloc[0]['Player']} ({elo_to_grade(top_rb.iloc[0]['Pos_Elo']):.1f})" if not top_rb.empty else "-"
                        funnel_rows.append({
                            "Offense": off_tm, "Defense": def_tm,
                            "Pass_Edge": p_adv, "Rush_Edge": r_adv,
                            "Best_Edge": max(p_adv, r_adv),
                            "Funnel_Type": "PASS FUNNEL" if p_adv > r_adv + 25 else ("RUN FUNNEL" if r_adv > p_adv + 25 else "BALANCED"),
                            "Top_Pass_Targets": f"{qb_str} • {wr_str}",
                            "Top_Rush_Target": rb_str
                        })

            f_df = pd.DataFrame(funnel_rows).sort_values(by="Best_Edge", ascending=False).reset_index(drop=True)
            fn_html = []
            for idx, r in f_df.iterrows():
                p_col = "#047857" if r["Pass_Edge"] >= 40 else ("#b91c1c" if r["Pass_Edge"] <= -40 else "#334155")
                r_col = "#047857" if r["Rush_Edge"] >= 40 else ("#b91c1c" if r["Rush_Edge"] <= -40 else "#334155")
                fn_html.append(
                    f"<tr>"
                    f"<td style='color:#64748b;font-weight:700;'>{idx+1}</td>"
                    f"<td>{team_badge(r['Offense'], size=18)}</td>"
                    f"<td>{team_badge(r['Defense'], size=18)}</td>"
                    f"<td style='font-family:monospace;font-weight:700;color:{p_col};'>{r['Pass_Edge']:+.1f}</td>"
                    f"<td style='font-family:monospace;font-weight:700;color:{r_col};'>{r['Rush_Edge']:+.1f}</td>"
                    f"<td style='font-weight:700;font-size:0.75rem;'>{r['Funnel_Type']}</td>"
                    f"<td style='font-size:0.79rem;color:#1e293b;'>{r['Top_Pass_Targets']}</td>"
                    f"<td style='font-size:0.79rem;color:#1e293b;'>{r['Top_Rush_Target']}</td>"
                    f"</tr>"
                )
            st.markdown(
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>OFFENSE</th><th>VS DEF</th><th>PASS EDGE</th><th>RUSH EDGE</th><th>SCRIPT</th><th>KEY PASS PROPS (GRADE)</th><th>KEY RUSH PROP (GRADE)</th>"
                "</tr></thead><tbody>" + "".join(fn_html) + "</tbody></table></div>",
                unsafe_allow_html=True
            )
    except Exception as e:
        st.info(f"Matchups & Funnel loading error: {e}")
with tab3:
    col_tbl, col_viz = st.columns([1.85, 1])
    with col_tbl:
        r_hdr, r_srt = st.columns([1.8, 1.2])
        with r_hdr:
            st.markdown("#### Team Grade & Unit Elo Table")
        with r_srt:
            sort_opts = {
                "Overall Rating": "Final_Rating",
                "Offense": "Offense_Elo",
                "Defense": "Defense_Elo",
                "Pass Offense": "Pass_Off",
                "Rush Offense": "Rush_Off",
                "Pass Defense": "Pass_Def",
                "Rush Defense": "Rush_Def",
                "Special Teams": "ST_Elo"
            }
            avail_opts = {k: v for k, v in sort_opts.items() if data_loaded and v in df_ranks.columns}
            sort_choice = st.selectbox("Sort By:", list(avail_opts.keys()))

        if data_loaded:
            sort_col = avail_opts[sort_choice]
            sorted_df = df_ranks.sort_values(by=sort_col, ascending=False).reset_index(drop=True)
            rows_html = []
            for idx, r in sorted_df.iterrows():
                rows_html.append(
                    f"<tr>"
                    f"<td style='color:#64748b;font-weight:700;'>{idx+1}</td>"
                    f"<td>{team_badge(r['Team'], size=20)}</td>"
                    f"<td>{elo_pill(r['Final_Rating'])}</td>"
                    f"<td>{elo_pill(r['Offense_Elo'])}</td>"
                    f"<td>{elo_pill(r['Defense_Elo'])}</td>"
                    f"<td>{elo_pill(r['Pass_Off'])}</td>"
                    f"<td>{elo_pill(r['Rush_Off'])}</td>"
                    f"<td>{elo_pill(r['Pass_Def'])}</td>"
                    f"<td>{elo_pill(r['Rush_Def'])}</td>"
                    f"<td>{elo_pill(r['ST_Elo'])}</td>"
                    f"</tr>"
                )
            table_html = (
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>TEAM</th><th>OVERALL</th><th>OFF</th><th>DEF</th><th>PASS OFF</th><th>RUSH OFF</th><th>PASS DEF</th><th>RUSH DEF</th><th>ST</th>"
                "</tr></thead><tbody>" + "".join(rows_html) + "</tbody></table></div>"
            )
            st.markdown(table_html, unsafe_allow_html=True)
            st.download_button("Export Power Rankings CSV", sorted_df.to_csv(index=False), "nfl_power_rankings_2026.csv", "text/csv")

    with col_viz:
        if data_loaded:
            st.markdown("#### Offense vs. Defense Elo")
            fig = px.scatter(
                df_ranks, x="Offense_Elo", y="Defense_Elo", text="Team",
                color="Final_Rating", color_continuous_scale=["#dc2626", "#eab308", "#047857"]
            )
            fig.add_hline(y=1500, line_dash="dash", line_color="#94a3b8", layer="below")
            fig.add_vline(x=1500, line_dash="dash", line_color="#94a3b8", layer="below")
            fig.update_traces(
                textposition="top center",
                textfont=dict(size=10, color="#0f172a"),
                marker=dict(size=9, line=dict(width=1, color="#ffffff")),
                cliponaxis=False
            )
            x_pad = (df_ranks["Offense_Elo"].max() - df_ranks["Offense_Elo"].min()) * 0.12
            y_pad = (df_ranks["Defense_Elo"].max() - df_ranks["Defense_Elo"].min()) * 0.12
            fig.update_layout(
                paper_bgcolor="#ffffff", plot_bgcolor="#f8fafc", font=dict(color="#0f172a"),
                height=540, margin=dict(l=20, r=20, t=20, b=20), coloraxis_showscale=False,
                xaxis=dict(range=[df_ranks["Offense_Elo"].min() - x_pad, df_ranks["Offense_Elo"].max() + x_pad], zeroline=False, gridcolor="#e2e8f0"),
                yaxis=dict(range=[df_ranks["Defense_Elo"].min() - y_pad, df_ranks["Defense_Elo"].max() + y_pad], zeroline=False, gridcolor="#e2e8f0")
            )
            st.plotly_chart(fig, use_container_width=True)
with tab4:
    sub_t1, sub_t2 = st.tabs(["Team Profile", "Head-to-Head Simulator"])
    with sub_t1:
        if data_loaded:
            tm_sorted_list = sorted(df_ranks["Team"].tolist())
            sel_tm = st.selectbox("Select Team:", tm_sorted_list, index=tm_sorted_list.index("DET") if "DET" in tm_sorted_list else 0)
            tm_row = df_ranks[df_ranks["Team"] == sel_tm].iloc[0]
            mc_row = df_mc[df_mc["Team"] == sel_tm].iloc[0] if sel_tm in df_mc["Team"].values else None

            sb_meta = f"Proj Wins: <b>{mc_row['Proj_Wins']:.1f}</b> • Playoff Odds: <b>{mc_row['Playoff%']:.1f}%</b> • SB LXI: <b>{mc_row['Win_SB_LXI%']:.1f}%</b>" if mc_row is not None else ""
            profile_hdr = (
                f"<div style='background:#ffffff;border:1px solid #d1d5db;border-left:4px solid #16a34a;border-radius:5px;padding:12px 16px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;'>"
                f"<div style='display:flex;align-items:center;gap:10px;'><img src='{get_logo(sel_tm)}' width='42'>"
                f"<div><div style='font-size:1.2rem;font-weight:800;color:#111827;'>{sel_tm} Team Profile</div><div style='color:#475569;font-size:0.8rem;'>{sb_meta}</div></div></div>"
                f"<div style='display:flex;gap:10px;flex-wrap:wrap;'>"
                f"<div><div style='color:#64748b;font-size:0.64rem;font-weight:700;'>OVERALL</div>{elo_pill(tm_row['Final_Rating'])}</div>"
                f"<div><div style='color:#64748b;font-size:0.64rem;font-weight:700;'>PASS OFF</div>{elo_pill(tm_row['Pass_Off'])}</div>"
                f"<div><div style='color:#64748b;font-size:0.64rem;font-weight:700;'>RUSH OFF</div>{elo_pill(tm_row['Rush_Off'])}</div>"
                f"<div><div style='color:#64748b;font-size:0.64rem;font-weight:700;'>PASS DEF</div>{elo_pill(tm_row['Pass_Def'])}</div>"
                f"<div><div style='color:#64748b;font-size:0.64rem;font-weight:700;'>RUSH DEF</div>{elo_pill(tm_row['Rush_Def'])}</div>"
                f"</div></div>"
            )
            st.markdown(profile_hdr, unsafe_allow_html=True)

            c_p1, c_p2 = st.columns([1.15, 1])
            with c_p1:
                st.markdown("##### Roster Grades & Elos")
                df_pos = load_tab("Position Elos")
                tm_roster = df_pos[df_pos["Team"] == sel_tm].sort_values(by="Pos_Elo", ascending=False)
                pr_html = []
                for _, r in tm_roster.iterrows():
                    pr_html.append(
                        f"<tr>"
                        f"<td><span style='background:#e2e8f0;color:#0f172a;padding:2px 6px;border-radius:3px;font-weight:700;font-size:0.72rem;'>{r['Pos']}</span></td>"
                        f"<td style='font-weight:700;'>{r['Player']}</td>"
                        f"<td style='font-family:monospace;color:#475569;'>{r['Volume']}</td>"
                        f"<td>{elo_pill(r['Pos_Elo'])}</td>"
                        f"<td style='font-size:0.78rem;color:#334155;'>{r['Key_Metric']}</td>"
                        f"</tr>"
                    )
                st.markdown("<div class='table-wrap'><table class='pro-table'><thead><tr><th>POS</th><th>PLAYER</th><th>VOL</th><th>GRADE / ELO</th><th>PRODUCTION</th></tr></thead><tbody>" + "".join(pr_html) + "</tbody></table></div>", unsafe_allow_html=True)

            with c_p2:
                st.markdown("##### Season Schedule & Results")
                df_sched = load_tab("Full Season Schedule")
                tm_sched = df_sched[(df_sched["Home"] == sel_tm) | (df_sched["Away"] == sel_tm)].sort_values("Week")
                sc_html = []
                for _, g in tm_sched.iterrows():
                    opp = g["Away"] if g["Home"] == sel_tm else g["Home"]
                    loc = "vs" if g["Home"] == sel_tm else "@"
                    sc_html.append(
                        f"<tr>"
                        f"<td style='font-weight:700;'>Wk {int(g['Week'])}</td>"
                        f"<td>{loc} {team_badge(opp, size=18)}</td>"
                        f"<td style='font-family:monospace;font-size:0.78rem;'>{g['Score_Time']}</td>"
                        f"<td style='font-family:monospace;font-size:0.78rem;'>{g['Model_Spread']}</td>"
                        f"<td style='font-size:0.76rem;font-weight:700;color:#047857;'>{g['Signal_Result']}</td>"
                        f"</tr>"
                    )
                st.markdown("<div class='table-wrap'><table class='pro-table'><thead><tr><th>WK</th><th>OPP</th><th>SCORE/TIME</th><th>MODEL</th><th>RESULT</th></tr></thead><tbody>" + "".join(sc_html) + "</tbody></table></div>", unsafe_allow_html=True)

    with sub_t2:
        if data_loaded:
            tm_list = sorted(df_ranks["Team"].tolist())
            s1, s2, s3 = st.columns([1.5, 1.5, 1])
            with s1:
                away_sim = st.selectbox("Away Team", tm_list, index=tm_list.index("DET") if "DET" in tm_list else 0)
            with s2:
                home_sim = st.selectbox("Home Team", tm_list, index=tm_list.index("KC") if "KC" in tm_list else 1)
            with s3:
                st.write("")
                neutral_sim = st.checkbox("Neutral Site", value=False)

            lk = df_ranks.set_index("Team").to_dict("index")
            ad, hd = lk[away_sim], lk[home_sim]
            hfa_val = 0.0 if neutral_sim else float(hd.get("Venue_HFA", 48.0))
            sty = (0.62 * (hd["Pass_Off"] - ad["Pass_Def"]) + 0.38 * (hd["Rush_Off"] - ad["Rush_Def"])) - (
                  0.62 * (ad["Pass_Off"] - hd["Pass_Def"]) + 0.38 * (ad["Rush_Off"] - hd["Rush_Def"]))
            diff = (0.60 * (hd["Final_Rating"] - ad["Final_Rating"])) + (0.40 * sty) + hfa_val
            h_prob = 1 / (1 + 10 ** (-diff / 440))
            sp = diff / 28.0
            fav_str = f"{home_sim} -{abs(sp):.1f}" if sp > 0 else (f"{away_sim} -{abs(sp):.1f}" if sp < 0 else "Pick'em")

            sim_banner = (
                f"<div style='background:#ffffff;border:1px solid #d1d5db;border-radius:5px;padding:18px 24px;margin-top:8px;display:flex;justify-content:space-around;align-items:center;'>"
                f"<div style='text-align:center;'><img src='{get_logo(away_sim)}' width='48'><div style='font-size:1.2rem;font-weight:800;margin-top:4px;'>{away_sim}</div><div style='color:#1d4ed8;font-family:monospace;font-size:1.15rem;font-weight:800;'>{(1-h_prob)*100:.1f}%</div></div>"
                f"<div style='text-align:center;'><div style='color:#64748b;font-size:0.7rem;font-weight:700;'>PROJECTED SPREAD</div><div style='background:#111317;color:#22c55e;padding:6px 16px;border-radius:4px;font-size:1.25rem;font-weight:800;font-family:monospace;margin-top:6px;'>{fav_str}</div></div>"
                f"<div style='text-align:center;'><img src='{get_logo(home_sim)}' width='48'><div style='font-size:1.2rem;font-weight:800;margin-top:4px;'>{home_sim}</div><div style='color:#047857;font-family:monospace;font-size:1.15rem;font-weight:800;'>{h_prob*100:.1f}%</div></div>"
                f"</div>"
            )
            st.markdown(sim_banner, unsafe_allow_html=True)

with tab5:
    sub_o1, sub_o2 = st.tabs(["Playoff & Super Bowl LXI Odds", "Accuracy & 4th-Down Risk"])
    with sub_o1:
        if data_loaded:
            rows_mc = []
            for idx, r in df_mc.iterrows():
                rows_mc.append(
                    f"<tr>"
                    f"<td style='color:#64748b;font-weight:700;'>{idx+1}</td>"
                    f"<td>{team_badge(r['Team'], size=20)}</td>"
                    f"<td style='color:#475569;'>{r['Conf']}</td>"
                    f"<td style='font-family:monospace;font-weight:700;'>{r['Proj_Wins']:.1f}</td>"
                    f"<td style='font-family:monospace;color:#1d4ed8;font-weight:700;'>{r['Playoff%']:.1f}%</td>"
                    f"<td style='font-family:monospace;color:#6d28d9;font-weight:700;'>{r['Win_Div%']:.1f}%</td>"
                    f"<td><span style='background:#047857;color:#ffffff;padding:2px 8px;border-radius:3px;font-weight:700;font-family:monospace;'>{r['Win_SB_LXI%']:.1f}%</span></td>"
                    f"</tr>"
                )
            mc_html = (
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>TEAM</th><th>CONF</th><th>PROJ WINS</th><th>PLAYOFF%</th><th>WIN DIV%</th><th>WIN SB LXI%</th>"
                "</tr></thead><tbody>" + "".join(rows_mc) + "</tbody></table></div>"
            )
            st.markdown(mc_html, unsafe_allow_html=True)

    with sub_o2:
        c_a1, c_a2 = st.columns(2)
        with c_a1:
            st.markdown("##### Weekly Model Accuracy (SU & ATS)")
            try:
                df_acc = load_tab("Model Accuracy")
                a_rows = []
                for _, r in df_acc.iterrows():
                    a_rows.append(
                        f"<tr>"
                        f"<td style='font-weight:700;'>Week {int(r['Week'])}</td>"
                        f"<td style='font-family:monospace;'>{int(r['Games'])}</td>"
                        f"<td style='font-family:monospace;color:#047857;font-weight:700;'>{r['Straight_Up']} ({r['SU_Win%']:.1f}%)</td>"
                        f"<td style='font-family:monospace;color:#1d4ed8;font-weight:700;'>{r['ATS_Record']} ({r['ATS_Win%']:.1f}%)</td>"
                        f"</tr>"
                    )
                st.markdown(
                    "<div class='table-wrap'><table class='pro-table'><thead><tr><th>WEEK</th><th>GAMES</th><th>STRAIGHT UP</th><th>ATS</th></tr></thead><tbody>"
                    + "".join(a_rows) + "</tbody></table></div>",
                    unsafe_allow_html=True
                )
            except Exception as e:
                st.info(f"Accuracy tab unavailable: {e}")
                        with c_a2:
            st.markdown("##### 4th-Down Coaching Aggression & WP")
            if data_loaded:
                r_rows = []
                for idx, r in df_risk.reset_index(drop=True).iterrows():
                    r_rows.append(
                        f"<tr>"
                        f"<td style='color:#64748b;font-weight:700;'>{idx+1}</td>"
                        f"<td>{team_badge(r['posteam'], size=18)}</td>"
                        f"<td style='font-family:monospace;'>{int(r['Attempts'])}</td>"
                        f"<td style='font-family:monospace;'>{r['Conversion%']:.1f}%</td>"
                        f"<td style='font-family:monospace;font-weight:700;color:#047857;'>{r['Total_WP_Gained%']:+.1f}%</td>"
                        f"</tr>"
                    )
                st.markdown(
                    "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                    "<th>RK</th><th>TEAM</th><th>ATT</th><th>CONV%</th><th>NET WP</th>"
                    "</tr></thead><tbody>" + "".join(r_rows) + "</tbody></table></div>",
                    unsafe_allow_html=True
                )
