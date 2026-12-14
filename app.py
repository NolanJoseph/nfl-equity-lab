import streamlit as st
import pandas as pd
import plotly.express as px
import requests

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
    return f'<span style="background:{bg};color:{fg};padding:3px 9px;border-radius:6px;font-weight:800;font-family:monospace;font-size:0.84rem;">{v:.1f}</span>'

st.markdown("""
<style>
.stApp { background-color: #09090b; color: #f4f4f5; font-family: 'Inter', -apple-system, sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.1rem; padding-bottom: 2.5rem; max-width: 1420px; }
.table-wrap { width: 100%; overflow-x: auto; border-radius: 10px; border: 1px solid #27272a; background: #111115; margin-bottom: 12px; }
.pro-table { width: 100%; border-collapse: collapse; font-size: 0.86rem; background: #111115; }
.pro-table th { position: sticky; top: 0; z-index: 2; background: #18181d; color: #a1a1aa; font-size: 0.75rem; letter-spacing: 0.8px; text-transform: uppercase; padding: 11px 12px; text-align: left; border-bottom: 2px solid #27272a; white-space: nowrap; }
.pro-table td { padding: 9px 12px; border-bottom: 1px solid #1f1f26; color: #ffffff; vertical-align: middle; white-space: nowrap; }
.pro-table tr:hover { background: #1c1c24; transition: background 0.15s ease; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; background: #121216; padding: 6px; border-radius: 12px; border: 1px solid #27272a; flex-wrap: wrap; }
.stTabs [data-baseweb="tab"] { border-radius: 8px; padding: 10px 18px; font-weight: 700; text-transform: uppercase; font-size: 0.8rem; letter-spacing: 0.4px; }
.stTabs [data-baseweb="tab"] p { color: #a1a1aa !important; }
.stTabs [aria-selected="true"] { background: #10b981 !important; box-shadow: 0 2px 10px rgba(16, 185, 129, 0.25); }
.stTabs [aria-selected="true"] p { color: #000000 !important; font-weight: 800 !important; }
.stButton > button, .stDownloadButton > button { background: #18181d !important; border: 1px solid #27272a !important; border-radius: 8px !important; transition: all 0.15s ease; }
.stButton > button:hover, .stDownloadButton > button:hover { border-color: #10b981 !important; background: #10b981 !important; }
.stButton > button p, .stDownloadButton > button p { color: #ffffff !important; font-weight: 700 !important; font-size: 0.82rem !important; }
.stButton > button:hover p, .stDownloadButton > button:hover p { color: #000000 !important; }
.match-card { background: linear-gradient(160deg, #121217 0%, #0e0e12 100%); border: 1px solid #27272a; border-radius: 12px; padding: 16px 20px; margin-bottom: 14px; }
.match-card-edge { border: 1px solid #10b981; box-shadow: 0 0 16px rgba(16, 185, 129, 0.14); }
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
    sync_label = f"Updated: {df_meta_hdr.iloc[0]['Last_Updated']} • Through Week {int(df_meta_hdr.iloc[0]['Through_Week'])}" if not df_meta_hdr.empty else "Live Google Sheets Sync"
except Exception:
    sync_label = "Live Google Sheets Sync"

c_hero, c_btn = st.columns([5, 1])
with c_hero:
    hero = (
        f'<div style="background:linear-gradient(120deg,#121218,#181822);border:1px solid #27272a;border-left:5px solid #10b981;border-radius:12px;padding:16px 24px;margin-bottom:14px;">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">'
        f'<span style="color:#10b981;font-size:0.74rem;font-weight:800;letter-spacing:1.5px;text-transform:uppercase;">⚡ 2026–27 FRONT-OFFICE ANALYTICS</span>'
        f'<span style="background:#18181d;border:1px solid #27272a;color:#a1a1aa;padding:3px 10px;border-radius:999px;font-size:0.74rem;font-weight:600;">🕒 {sync_label}</span>'
        f'</div>'
        f'<div style="font-size:2.1rem;font-weight:800;color:#ffffff;line-height:1.1;margin-top:5px;">NFL EQUITY LAB</div>'
        f'<div style="color:#a1a1aa;font-size:0.88rem;margin-top:3px;">Matchup Edges & Funnels • Stylistic Unit Elos • Efficiency Lab • 10,000-Run Monte Carlo Odds</div>'
        f'</div>'
    )
    st.markdown(hero, unsafe_allow_html=True)
with c_btn:
    st.write("")
    st.write("")
    if st.button("↻ SYNC DATA", use_container_width=True):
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
    cards_ticker = []
    for lg in live_games:
        st_type = lg["state"]
        if st_type == "in":
            hdr_badge = f"<span style='background:#dc2626;color:#fff;padding:1px 6px;border-radius:4px;font-weight:800;font-size:0.65rem;'>● LIVE • {lg['detail']}</span>"
            bdr_col = "#dc2626"
        elif st_type == "post":
            hdr_badge = f"<span style='color:#60a5fa;font-weight:800;font-size:0.68rem;'>{lg['detail']}</span>"
            bdr_col = "#27272a"
        else:
            hdr_badge = f"<span style='color:#a1a1aa;font-weight:600;font-size:0.68rem;'>{lg['detail']}</span>"
            bdr_col = "#27272a"

        a_sc = lg["away_score"] if st_type != "pre" else "-"
        h_sc = lg["home_score"] if st_type != "pre" else "-"
        odds_tag = f"<span style='color:#10b981;font-family:monospace;font-size:0.66rem;font-weight:700;'>{lg['odds']}</span>" if lg["odds"] else ""

        cards_ticker.append(
            f"<div style='min-width:170px;background:#121216;border:1px solid {bdr_col};border-radius:10px;padding:8px 12px;flex-shrink:0;'>"
            f"<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:5px;'>{hdr_badge}{odds_tag}</div>"
            f"<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;'>"
            f"<div style='display:flex;align-items:center;gap:6px;'><img src='{get_logo(lg['away'])}' width='18'><span style='font-weight:800;font-size:0.85rem;'>{lg['away']}</span></div>"
            f"<span style='font-family:monospace;font-weight:800;font-size:0.88rem;'>{a_sc}</span></div>"
            f"<div style='display:flex;justify-content:space-between;align-items:center;'>"
            f"<div style='display:flex;align-items:center;gap:6px;'><img src='{get_logo(lg['home'])}' width='18'><span style='font-weight:800;font-size:0.85rem;'>{lg['home']}</span></div>"
            f"<span style='font-family:monospace;font-weight:800;font-size:0.88rem;'>{h_sc}</span></div>"
            f"</div>"
        )

    ticker_html = (
        f"<div style='margin-bottom:14px;'>"
        f"<div style='color:#a1a1aa;font-size:0.72rem;font-weight:800;letter-spacing:1px;text-transform:uppercase;margin-bottom:6px;'>📡 LIVE NFL SCOREBOARD & WEEK {live_wk} SCHEDULE</div>"
        f"<div style='display:flex;gap:10px;overflow-x:auto;padding-bottom:6px;'>{''.join(cards_ticker)}</div>"
        f"</div>"
    )
    st.markdown(ticker_html, unsafe_allow_html=True)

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
            f'<div style="background:#121216;border:1px solid #27272a;border-top:3px solid {accent};border-radius:10px;padding:12px 16px;margin-bottom:14px;">'
            f'<div style="color:#a1a1aa;font-size:0.7rem;font-weight:700;letter-spacing:1px;">{lbl}</div>'
            f'<div style="display:flex;align-items:center;justify-content:space-between;margin-top:6px;">'
            f'<div style="display:flex;align-items:center;gap:10px;"><img src="{get_logo(tm)}" width="34"><span style="font-size:1.35rem;font-weight:800;color:#fff;">{tm}</span></div>'
            f'<span style="background:rgba(255,255,255,0.08);color:{accent};padding:3px 9px;border-radius:6px;font-weight:800;font-family:monospace;">{stat}</span>'
            f'</div></div>'
        )
        cols[idx].markdown(card_html, unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📅 MATCHUPS & ODDS",
    "🏆 POWER RANKINGS",
    "🔬 EFFICIENCY & PLAYERS",
    "🏟️ TEAM & H2H LAB",
    "🎲 PLAYOFFS & ACCURACY"
])
with tab1:
    sub_m1, sub_m2 = st.tabs(["🎯 WEEKLY MATCHUPS, ODDS & INJURIES", "🔥 MATCHUP FUNNEL & PROP EDGES"])
    try:
        df_sched = load_tab("Full Season Schedule")
        df_meta = load_tab("Meta Info")
        avail_wks = sorted(df_sched["Week"].dropna().astype(int).unique().tolist())
        curr_wk = int(df_meta.iloc[0]["Current_Week"]) if (not df_meta.empty and "Current_Week" in df_meta.columns) else avail_wks[-1]
        def_idx = avail_wks.index(curr_wk) if curr_wk in avail_wks else len(avail_wks) - 1

        with sub_m1:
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
                val_only = st.checkbox("Only Show High-Edge Value Picks (Edge >= 3.0 pts)", value=False)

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
                    inj_pts = str(g["Injury_Net_Pts"]) if pd.notna(g["Injury_Net_Pts"]) else "Even (0.0 pts)"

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

            st.download_button(f"📥 Export Week {sel_wk} Matchups CSV", wk_games.to_csv(index=False), f"nfl_week_{sel_wk}_odds.csv", "text/csv")
        with sub_m2:
            st.markdown("""
            <div style="background:#121216;border:1px solid #27272a;border-left:4px solid #10b981;border-radius:10px;padding:12px 16px;margin-bottom:14px;font-size:0.83rem;line-height:1.45;">
                <div style="font-weight:800;color:#10b981;font-size:0.75rem;letter-spacing:1px;text-transform:uppercase;margin-bottom:5px;">📖 HOW TO READ MATCHUP FUNNELS & PROP EDGES</div>
                <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;color:#d4d4d8;">
                    <div><b style="color:#ffffff;">1. Pass & Rush Edge:</b> <code>Offense Elo − Opp Defense Elo</code>. <span style="color:#10b981;font-weight:700;">Green (+40+)</span> = major offensive mismatch; <span style="color:#f87171;font-weight:700;">Red (-40 or less)</span> favors the defense.</div>
                    <div><b style="color:#ffffff;">2. Game Script:</b> <span style="color:#38bdf8;font-weight:700;">🎯 PASS FUNNEL</span> favors QB/WR/TE Overs; <span style="color:#facc15;font-weight:700;">🚜 RUN FUNNEL</span> favors RB rushing & TD Overs.</div>
                    <div><b style="color:#ffffff;">3. Key Props:</b> Highlights each offense's highest-rated active skill players positioned to exploit the mismatch.</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            df_pos = load_tab("Position Elos")
            if "Roster_Status" in df_pos.columns:
                df_pos = df_pos[df_pos["Roster_Status"] == "ACTIVE"].copy()

            f_wk = st.selectbox("Select Slate Week for Funnel Analysis:", avail_wks, index=def_idx, key="funnel_wk")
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
                        qb_str = f"{top_qb.iloc[0]['Player']} ({top_qb.iloc[0]['Pos_Elo']:.0f})" if not top_qb.empty else "-"
                        wr_str = f"{top_wr.iloc[0]['Player']} ({top_wr.iloc[0]['Pos_Elo']:.0f})" if not top_wr.empty else "-"
                        rb_str = f"{top_rb.iloc[0]['Player']} ({top_rb.iloc[0]['Pos_Elo']:.0f})" if not top_rb.empty else "-"
                        funnel_rows.append({
                            "Offense": off_tm, "Defense": def_tm,
                            "Pass_Edge": p_adv, "Rush_Edge": r_adv,
                            "Best_Edge": max(p_adv, r_adv),
                            "Funnel_Type": "🎯 PASS FUNNEL" if p_adv > r_adv + 25 else ("🚜 RUN FUNNEL" if r_adv > p_adv + 25 else "⚖️ BALANCED"),
                            "Top_Pass_Targets": f"{qb_str} • {wr_str}",
                            "Top_Rush_Target": rb_str
                        })

            f_df = pd.DataFrame(funnel_rows).sort_values(by="Best_Edge", ascending=False).reset_index(drop=True)
            fn_html = []
            for idx, r in f_df.iterrows():
                p_col = "#10b981" if r["Pass_Edge"] >= 40 else ("#f87171" if r["Pass_Edge"] <= -40 else "#e4e4e7")
                r_col = "#10b981" if r["Rush_Edge"] >= 40 else ("#f87171" if r["Rush_Edge"] <= -40 else "#e4e4e7")
                fn_html.append(
                    f"<tr>"
                    f"<td style='color:#a1a1aa;font-weight:800;'>#{idx+1}</td>"
                    f"<td>{team_badge(r['Offense'], size=24)}</td>"
                    f"<td>{team_badge(r['Defense'], size=24)}</td>"
                    f"<td style='font-family:monospace;font-weight:800;color:{p_col};'>{r['Pass_Edge']:+.1f}</td>"
                    f"<td style='font-family:monospace;font-weight:800;color:{r_col};'>{r['Rush_Edge']:+.1f}</td>"
                    f"<td style='font-weight:700;'>{r['Funnel_Type']}</td>"
                    f"<td style='font-size:0.83rem;color:#d4d4d8;'>{r['Top_Pass_Targets']}</td>"
                    f"<td style='font-size:0.83rem;color:#d4d4d8;'>{r['Top_Rush_Target']}</td>"
                    f"</tr>"
                )
            st.markdown(
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>OFFENSE</th><th>VS DEF</th><th>PASS EDGE</th><th>RUSH EDGE</th><th>SCRIPT</th><th>KEY PASSING / RECEIVING PROPS</th><th>KEY RUSHING PROP</th>"
                "</tr></thead><tbody>" + "".join(fn_html) + "</tbody></table></div>",
                unsafe_allow_html=True
            )
    except Exception as e:
        st.info(f"Matchups & Funnel loading error: {e}")
with tab2:
    col_tbl, col_viz = st.columns([1.75, 1])
    with col_tbl:
        r_hdr, r_srt = st.columns([2, 1.3])
        with r_hdr:
            st.markdown("### 2026–27 UNIT POWER RANKINGS")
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
                    f"<td>{team_badge(r['Team'], size=26)}</td>"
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
                "<th>RK</th><th>TEAM</th><th>TEAM ELO</th><th>OFF ELO</th><th>DEF ELO</th><th>PASS OFF</th><th>RUSH OFF</th><th>PASS DEF</th><th>RUSH DEF</th><th>ST ELO</th>"
                "</tr></thead><tbody>" + "".join(rows_html) + "</tbody></table></div>"
            )
            st.markdown(table_html, unsafe_allow_html=True)
            st.download_button("📥 Export Power Rankings CSV", sorted_df.to_csv(index=False), "nfl_power_rankings_2026.csv", "text/csv")

    with col_viz:
        if data_loaded:
            st.markdown("### OFFENSE VS. DEFENSE QUADRANT")
            fig = px.scatter(
                df_ranks, x="Offense_Elo", y="Defense_Elo", text="Team",
                color="Final_Rating", color_continuous_scale=["#dc2626", "#facc15", "#10b981"]
            )
            fig.add_hline(y=1500, line_dash="dash", line_color="#3f3f46", layer="below")
            fig.add_vline(x=1500, line_dash="dash", line_color="#3f3f46", layer="below")
            fig.update_traces(
                textposition="top center",
                textfont=dict(size=11, color="#ffffff"),
                marker=dict(size=10, line=dict(width=1, color="#ffffff")),
                cliponaxis=False
            )
            x_pad = (df_ranks["Offense_Elo"].max() - df_ranks["Offense_Elo"].min()) * 0.12
            y_pad = (df_ranks["Defense_Elo"].max() - df_ranks["Defense_Elo"].min()) * 0.12
            fig.update_layout(
                paper_bgcolor="#111115", plot_bgcolor="#111115", font=dict(color="#ffffff"),
                height=560, margin=dict(l=20, r=20, t=30, b=20), coloraxis_showscale=False,
                xaxis=dict(range=[df_ranks["Offense_Elo"].min() - x_pad, df_ranks["Offense_Elo"].max() + x_pad], zeroline=False),
                yaxis=dict(range=[df_ranks["Defense_Elo"].min() - y_pad, df_ranks["Defense_Elo"].max() + y_pad], zeroline=False)
            )
            st.plotly_chart(fig, use_container_width=True)
with tab3:
    sub_e1, sub_e2, sub_e3, sub_e4 = st.tabs([
        "📊 POSITION ELOS (ALL POSITIONS)",
        "⚔️ TEAM OFFENSE EFFICIENCY",
        "🛡️ TEAM DEFENSE EFFICIENCY",
        "🎯 QUARTERBACK MICRO STATS"
    ])
    with sub_e1:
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
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>POS</th><th>PLAYER / UNIT</th><th>TEAM</th><th>VOL</th><th>POS ELO</th><th>KEY PRODUCTION METRICS</th>"
                "</tr></thead><tbody>" + "".join(p_rows) + "</tbody></table></div>"
            )
            st.markdown(pos_html, unsafe_allow_html=True)
            st.download_button("📥 Export Position Elos CSV", sub_p.to_csv(index=False), f"nfl_position_elos_{pos_flt}.csv", "text/csv")
        except Exception as e:
            st.info(f"Position Elos loading error: {e}")

    with sub_e2:
        try:
            df_team_mm = load_tab("Team Micro Macro").sort_values(by="Off_EPA_Play", ascending=False).reset_index(drop=True)
            o_rows = []
            for idx, r in df_team_mm.iterrows():
                o_rows.append(
                    f"<tr>"
                    f"<td style='color:#a1a1aa;font-weight:800;'>#{idx+1}</td>"
                    f"<td>{team_badge(r['Team'], size=24)}</td>"
                    f"<td style='font-family:monospace;font-weight:800;color:#10b981;'>{r['Off_EPA_Play']:+.3f}</td>"
                    f"<td style='font-family:monospace;color:#38bdf8;'>{r['Pass_EPA']:+.3f}</td>"
                    f"<td style='font-family:monospace;color:#facc15;'>{r['Rush_EPA']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Off_Success_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_Explosive_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_3rd_Conv']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Off_RZ_TD_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;color:#f87171;'>{int(r['Turnovers_Lost'])}</td>"
                    f"</tr>"
                )
            st.markdown(
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>TEAM</th><th>OFF EPA/PLAY</th><th>PASS EPA</th><th>RUSH EPA</th><th>SUCCESS%</th><th>EXPLOSIVE%</th><th>3RD DOWN%</th><th>RED ZONE TD%</th><th>GIVEAWAYS</th>"
                "</tr></thead><tbody>" + "".join(o_rows) + "</tbody></table></div>",
                unsafe_allow_html=True
            )
        except Exception as e:
            st.info(f"Offense stats loading error: {e}")

    with sub_e3:
        try:
            df_team_mm = load_tab("Team Micro Macro").sort_values(by="Def_EPA_Allowed", ascending=True).reset_index(drop=True)
            d_rows = []
            for idx, r in df_team_mm.iterrows():
                d_rows.append(
                    f"<tr>"
                    f"<td style='color:#a1a1aa;font-weight:800;'>#{idx+1}</td>"
                    f"<td>{team_badge(r['Team'], size=24)}</td>"
                    f"<td style='font-family:monospace;font-weight:800;color:#38bdf8;'>{r['Def_EPA_Allowed']:+.3f}</td>"
                    f"<td style='font-family:monospace;'>{r['Def_Success_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_Explosive_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_3rd_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;'>{r['Def_RZ_TD_Allowed']:.1f}%</td>"
                    f"<td style='font-family:monospace;color:#a855f7;'>{r['Def_Sack_Rate']:.1f}%</td>"
                    f"<td style='font-family:monospace;color:#10b981;'>{int(r['Takeaways'])}</td>"
                    f"<td style='font-family:monospace;font-weight:800;'>{int(r['Turnover_Diff']):+d}</td>"
                    f"</tr>"
                )
            st.markdown(
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>TEAM</th><th>DEF EPA ALLOWED</th><th>SUCC ALLOWED%</th><th>EXP ALLOWED%</th><th>3RD ALLOWED%</th><th>RZ TD ALLOWED%</th><th>SACK RATE%</th><th>TAKEAWAYS</th><th>NET TO DIFF</th>"
                "</tr></thead><tbody>" + "".join(d_rows) + "</tbody></table></div>",
                unsafe_allow_html=True
            )
        except Exception as e:
            st.info(f"Defense stats loading error: {e}")

    with sub_e4:
        try:
            df_qb_mm = load_tab("QB Micro Macro").sort_values(by="EPA_Play", ascending=False).reset_index(drop=True)
            q_rows = []
            for idx, r in df_qb_mm.iterrows():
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
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>QUARTERBACK</th><th>TEAM</th><th>DB</th><th>EPA/PLAY</th><th>SUCC%</th><th>CPOE</th><th>AIR / YAC</th><th>SACK%</th><th>TD / INT</th>"
                "</tr></thead><tbody>" + "".join(q_rows) + "</tbody></table></div>",
                unsafe_allow_html=True
            )
        except Exception as e:
            st.info(f"QB stats loading error: {e}")
with tab4:
    sub_t1, sub_t2 = st.tabs(["🏟️ SINGLE-TEAM FRANCHISE DEEP-DIVE", "⚡ HEAD-TO-HEAD MATCHUP SIMULATOR"])
    with sub_t1:
        if data_loaded:
            tm_sorted_list = sorted(df_ranks["Team"].tolist())
            sel_tm = st.selectbox("Select NFL Franchise:", tm_sorted_list, index=tm_sorted_list.index("DET") if "DET" in tm_sorted_list else 0)
            tm_row = df_ranks[df_ranks["Team"] == sel_tm].iloc[0]
            mc_row = df_mc[df_mc["Team"] == sel_tm].iloc[0] if sel_tm in df_mc["Team"].values else None

            sb_meta = f"Proj Wins: <b>{mc_row['Proj_Wins']:.1f}</b> • Playoff Odds: <b>{mc_row['Playoff%']:.1f}%</b> • Super Bowl LXI: <b>{mc_row['Win_SB_LXI%']:.1f}%</b>" if mc_row is not None else ""
            profile_hdr = (
                f"<div style='background:#121216;border:1px solid #27272a;border-left:5px solid #10b981;border-radius:12px;padding:16px 22px;margin-bottom:14px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;'>"
                f"<div style='display:flex;align-items:center;gap:14px;'><img src='{get_logo(sel_tm)}' width='52'>"
                f"<div><div style='font-size:1.5rem;font-weight:800;'>{sel_tm} FRANCHISE PROFILE</div><div style='color:#a1a1aa;font-size:0.88rem;'>{sb_meta}</div></div></div>"
                f"<div style='display:flex;gap:12px;flex-wrap:wrap;'>"
                f"<div style='text-align:center;'><div style='color:#a1a1aa;font-size:0.68rem;'>TEAM ELO</div>{elo_pill(tm_row['Final_Rating'])}</div>"
                f"<div style='text-align:center;'><div style='color:#a1a1aa;font-size:0.68rem;'>PASS OFF</div>{elo_pill(tm_row['Pass_Off'])}</div>"
                f"<div style='text-align:center;'><div style='color:#a1a1aa;font-size:0.68rem;'>RUSH OFF</div>{elo_pill(tm_row['Rush_Off'])}</div>"
                f"<div style='text-align:center;'><div style='color:#a1a1aa;font-size:0.68rem;'>PASS DEF</div>{elo_pill(tm_row['Pass_Def'])}</div>"
                f"<div style='text-align:center;'><div style='color:#a1a1aa;font-size:0.68rem;'>RUSH DEF</div>{elo_pill(tm_row['Rush_Def'])}</div>"
                f"</div></div>"
            )
            st.markdown(profile_hdr, unsafe_allow_html=True)

            c_p1, c_p2 = st.columns([1.15, 1])
            with c_p1:
                st.markdown("#### 🎯 RATED ROSTER & POSITION ELOS")
                df_pos = load_tab("Position Elos")
                tm_roster = df_pos[df_pos["Team"] == sel_tm].sort_values(by="Pos_Elo", ascending=False)
                pr_html = []
                for _, r in tm_roster.iterrows():
                    pr_html.append(
                        f"<tr>"
                        f"<td><span style='background:#27272a;color:#10b981;padding:2px 7px;border-radius:4px;font-weight:800;font-size:0.75rem;'>{r['Pos']}</span></td>"
                        f"<td style='font-weight:700;'>{r['Player']}</td>"
                        f"<td style='font-family:monospace;color:#a1a1aa;'>{r['Volume']}</td>"
                        f"<td>{elo_pill(r['Pos_Elo'])}</td>"
                        f"<td style='font-size:0.8rem;color:#d4d4d8;'>{r['Key_Metric']}</td>"
                        f"</tr>"
                    )
                st.markdown("<div class='table-wrap'><table class='pro-table'><thead><tr><th>POS</th><th>PLAYER</th><th>VOL</th><th>ELO</th><th>PRODUCTION</th></tr></thead><tbody>" + "".join(pr_html) + "</tbody></table></div>", unsafe_allow_html=True)

            with c_p2:
                st.markdown("#### 📅 FULL 2026–27 SCHEDULE & RESULTS")
                df_sched = load_tab("Full Season Schedule")
                tm_sched = df_sched[(df_sched["Home"] == sel_tm) | (df_sched["Away"] == sel_tm)].sort_values("Week")
                sc_html = []
                for _, g in tm_sched.iterrows():
                    opp = g["Away"] if g["Home"] == sel_tm else g["Home"]
                    loc = "vs" if g["Home"] == sel_tm else "@"
                    sc_html.append(
                        f"<tr>"
                        f"<td style='font-weight:800;'>Wk {int(g['Week'])}</td>"
                        f"<td>{loc} {team_badge(opp, size=22)}</td>"
                        f"<td style='font-family:monospace;font-size:0.82rem;'>{g['Score_Time']}</td>"
                        f"<td style='font-family:monospace;font-size:0.82rem;'>{g['Model_Spread']}</td>"
                        f"<td style='font-size:0.8rem;font-weight:700;'>{g['Signal_Result']}</td>"
                        f"</tr>"
                    )
                st.markdown("<div class='table-wrap'><table class='pro-table'><thead><tr><th>WK</th><th>OPP</th><th>SCORE/TIME</th><th>MODEL LINE</th><th>GRADE/EDGE</th></tr></thead><tbody>" + "".join(sc_html) + "</tbody></table></div>", unsafe_allow_html=True)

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
                neutral_sim = st.checkbox("Neutral Site (No HFA)", value=False)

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
                f"<div style='background:#121216;border:1px solid #27272a;border-radius:12px;padding:18px 24px;margin-top:10px;display:flex;justify-content:space-around;align-items:center;'>"
                f"<div style='text-align:center;'><img src='{get_logo(away_sim)}' width='54'><div style='font-size:1.3rem;font-weight:800;margin-top:4px;'>{away_sim}</div><div style='color:#38bdf8;font-family:monospace;font-size:1.2rem;font-weight:800;'>{(1-h_prob)*100:.1f}%</div></div>"
                f"<div style='text-align:center;'><div style='color:#a1a1aa;font-size:0.75rem;font-weight:700;'>PROJECTED LINE</div><div style='background:#10b981;color:#000;padding:6px 16px;border-radius:8px;font-size:1.35rem;font-weight:800;font-family:monospace;margin-top:6px;'>{fav_str}</div></div>"
                f"<div style='text-align:center;'><img src='{get_logo(home_sim)}' width='54'><div style='font-size:1.3rem;font-weight:800;margin-top:4px;'>{home_sim}</div><div style='color:#10b981;font-family:monospace;font-size:1.2rem;font-weight:800;'>{h_prob*100:.1f}%</div></div>"
                f"</div>"
            )
            st.markdown(sim_banner, unsafe_allow_html=True)

with tab5:
    sub_p1, sub_p2 = st.tabs(["🎲 PLAYOFF & SUPER BOWL LXI ODDS", "📈 MODEL ACCURACY & 4TH-DOWN RISK"])
    with sub_p1:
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
                "<div class='table-wrap'><table class='pro-table'><thead><tr>"
                "<th>RK</th><th>TEAM</th><th>CONF</th><th>PROJ WINS</th><th>MAKE PLAYOFFS%</th><th>WIN DIV%</th><th>WIN SB LXI%</th>"
                "</tr></thead><tbody>" + "".join(rows_mc) + "</tbody></table></div>"
            )
            st.markdown(mc_html, unsafe_allow_html=True)

    with sub_p2:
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
                    "<div class='table-wrap'><table class='pro-table'><thead><tr><th>WEEK</th><th>GAMES</th><th>STRAIGHT UP</th><th>AGAINST SPREAD</th></tr></thead><tbody>"
                    + "".join(a_rows) + "</tbody></table></div>",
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
                    "<div class='table-wrap'><table class='pro-table'><thead><tr><th>RK</th><th>TEAM</th><th>ATT</th><th>CONV%</th><th>NET WP GAINED</th></tr></thead><tbody>"
                    + "".join(r_rows) + "</tbody></table></div>",
                    unsafe_allow_html=True
                )
