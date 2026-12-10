import streamlit as st
import pandas as pd
import urllib.parse

st.set_page_config(page_title="NFL Equity Lab | 2026-27", page_icon="🏈", layout="wide")

SHEET_ID = "1eH-bWkyFZyS4ygVn_Vmn_LxcplXLb4AvqnmAWaARzSs"

st.markdown("""
<style>
    .stApp { background-color: #0B0F19; color: #F1F5F9; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1380px; }
    .match-card {
        background: linear-gradient(145deg, #111827 0%, #0F172A 100%);
        border: 1px solid #1E293B;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.35);
    }
    .match-card-value {
        border: 1px solid #10B981;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.15);
    }
    .badge-value {
        background-color: rgba(16, 185, 129, 0.18);
        color: #34D399;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.78rem;
        border: 1px solid rgba(52, 211, 153, 0.35);
    }
    .badge-neutral {
        background-color: rgba(148, 163, 184, 0.14);
        color: #94A3B8;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.78rem;
    }
    .badge-final {
        background-color: rgba(59, 130, 246, 0.16);
        color: #60A5FA;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.78rem;
    }
    .inj-box {
        background-color: rgba(239, 68, 68, 0.08);
        border-left: 3px solid #EF4444;
        padding: 8px 12px;
        border-radius: 0 6px 6px 0;
        margin-top: 10px;
        font-size: 0.84rem;
        color: #FCA5A5;
    }
    .healthy-box {
        background-color: rgba(16, 185, 129, 0.06);
        border-left: 3px solid #10B981;
        padding: 6px 12px;
        border-radius: 0 6px 6px 0;
        margin-top: 10px;
        font-size: 0.82rem;
        color: #6EE7B7;
    }
    .wp-bar-bg {
        width: 100%; height: 8px; background-color: #1E293B;
        border-radius: 4px; overflow: hidden; margin: 8px 0; display: flex;
    }
    .stat-pill {
        background-color: #1E293B;
        padding: 6px 10px;
        border-radius: 6px;
        text-align: center;
        font-size: 0.82rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_tab(tab_name):
    encoded_tab = urllib.parse.quote(tab_name)
        url = f"https://google.com{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={encoded_tab}"
    try:
        return pd.read_csv(url)
    except Exception:
        return pd.DataFrame()

rankings_df = load_tab("Power Rankings")
positions_df = load_tab("Position Elos")
team_stats_df = load_tab("Team Micro Macro")
qb_stats_df = load_tab("QB Micro Macro")
playoffs_df = load_tab("Playoff & SB LXI Odds")
fourth_df = load_tab("4th Down Risk Report")
accuracy_df = load_tab("Model Accuracy")
schedule_df = load_tab("Full Season Schedule")
meta_df = load_tab("Meta Info")

col_title, col_sync = st.columns([5, 1])
with col_title:
    st.markdown("## 🏈 NFL EQUITY LAB — 2026–27 Analytics & Odds")
    if not meta_df.empty:
        m = meta_df.iloc[0]
        st.caption(f"Last Synced: **{m.get('Last_Updated', 'N/A')}** • Completed Through **Week {m.get('Through_Week', '')}**")
with col_sync:
    if st.button("↻ SYNC DATA", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

tabs = st.tabs([
    "📅 Weekly Matchups & Odds",
    "🏆 Power Rankings",
    "🎯 Position Elos",
    "📊 Team & QB Efficiency",
    "🎲 Super Bowl LXI Odds",
    "📈 4th Down & Accuracy"
])

with tabs[0]:
    if schedule_df.empty:
        st.warning("Make sure your Google Sheet is shared as 'Anyone with the link can view' and click SYNC DATA.")
    else:
        avail_weeks = sorted(schedule_df["Week"].dropna().astype(int).unique().tolist())
        curr_wk = int(meta_df.iloc[0]["Current_Week"]) if (not meta_df.empty and "Current_Week" in meta_df.columns) else avail_weeks[-1]
        default_idx = avail_weeks.index(curr_wk) if curr_wk in avail_weeks else len(avail_weeks) - 1

        f1, f2, f3 = st.columns([1.4, 1.4, 2.2])
        with f1:
            sel_week = st.selectbox(
                "Select Week (Past & Upcoming)",
                avail_weeks,
                index=default_idx,
                format_func=lambda w: f"Week {w} {'(Current)' if w == curr_wk else ('(Final)' if w < curr_wk else '(Upcoming)')}"
            )
        with f2:
            team_filter = st.selectbox("Filter by Team", ["All Teams"] + sorted(schedule_df["Home"].dropna().unique().tolist()))
        with f3:
            only_value = st.checkbox("Show High-Edge Value Picks Only (Edge ≥ 3.0 pts)", value=False)

        wk_df = schedule_df[schedule_df["Week"] == sel_week].copy()
        if team_filter != "All Teams":
            wk_df = wk_df[(wk_df["Home"] == team_filter) | (wk_df["Away"] == team_filter)]
        if only_value:
            wk_df = wk_df[pd.to_numeric(wk_df["Point_Edge"], errors="coerce") >= 3.0]

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Matchups Shown", len(wk_df))
        avg_edge = pd.to_numeric(wk_df["Point_Edge"], errors="coerce").mean() if not wk_df.empty else 0.0
        k2.metric("Avg Model vs Vegas Edge", f"{avg_edge:.1f} pts")
        val_cnt = (pd.to_numeric(wk_df["Point_Edge"], errors="coerce") >= 3.0).sum()
        k3.metric("Strong Value Edges (≥3 pts)", int(val_cnt))
        inj_games = (wk_df["Injury_Report"].fillna("") != "Healthy / No Major Outs").sum()
        k4.metric("Games w/ Key Injuries", int(inj_games))

        st.markdown("---")

        cols = st.columns(2)
        for idx, (_, row) in enumerate(wk_df.iterrows()):
            with cols[idx % 2]:
                edge_val = float(row["Point_Edge"]) if pd.notna(row["Point_Edge"]) else 0.0
                is_val = edge_val >= 3.0 and row["Status"] == "UPCOMING"
                card_cls = "match-card match-card-value" if is_val else "match-card"
                badge_cls = "badge-value" if is_val else ("badge-final" if row["Status"] == "FINAL" else "badge-neutral")
                
                a_wp = float(row["Away_Win%"])
                h_wp = float(row["Home_Win%"])
                inj_text = str(row["Injury_Report"]) if pd.notna(row["Injury_Report"]) else "Healthy / No Major Outs"
                inj_pts = str(row["Injury_Net_Pts"]) if pd.notna(row["Injury_Net_Pts"]) else "0.0 pts"
                ou_val = row["Over_Under"] if pd.notna(row["Over_Under"]) and str(row["Over_Under"]).strip() != "" else "TBD"
                aml_val = row["Away_ML"] if pd.notna(row["Away_ML"]) and str(row["Away_ML"]).strip() != "" else "-"
                hml_val = row["Home_ML"] if pd.notna(row["Home_ML"]) and str(row["Home_ML"]).strip() != "" else "-"
                
                inj_html = (
                    f'<div class="inj-box">🏥 <b>Injuries ({inj_pts}):</b> {inj_text}</div>'
                    if inj_text != "Healthy / No Major Outs"
                    else '<div class="healthy-box">✅ Healthy / No Major Star Outs</div>'
                )

                st.markdown(f"""
                <div class="{card_cls}">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                        <span style="color:#94A3B8; font-size:0.8rem;">{row['Date']} • {row['Score_Time']} • {row['Weather_Context']}</span>
                        <span class="{badge_cls}">{row['Signal_Result']}</span>
                    </div>
                    <div style="display:flex; justify-content:space-between; align-items:center; font-size:1.25rem; font-weight:800;">
                        <span>{row['Away']} <span style="color:#94A3B8; font-size:0.9rem; font-weight:600;">({a_wp:.1f}%)</span></span>
                        <span style="color:#64748B; font-size:0.9rem;">@</span>
                        <span><span style="color:#94A3B8; font-size:0.9rem; font-weight:600;">({h_wp:.1f}%)</span> {row['Home']}</span>
                    </div>
                    <div class="wp-bar-bg">
                        <div style="width:{a_wp}%; background-color:#38BDF8;"></div>
                        <div style="width:{h_wp}%; background-color:#818CF8;"></div>
                    </div>
                    <div style="display:grid; grid-template-columns: repeat(4, 1fr); gap:8px; margin-top:10px;">
                        <div class="stat-pill"><div style="color:#94A3B8; font-size:0.72rem;">MODEL LINE</div><b>{row['Model_Spread']}</b></div>
                        <div class="stat-pill"><div style="color:#94A3B8; font-size:0.72rem;">VEGAS LINE</div><b>{row['Vegas_Spread']}</b></div>
                        <div class="stat-pill"><div style="color:#94A3B8; font-size:0.72rem;">OVER / UNDER</div><b>{ou_val}</b></div>
                        <div class="stat-pill"><div style="color:#94A3B8; font-size:0.72rem;">MONEYLINE</div><b>{aml_val} / {hml_val}</b></div>
                    </div>
                    {inj_html}
                </div>
                """, unsafe_allow_html=True)
with tabs[1]:
    if not rankings_df.empty:
        st.dataframe(rankings_df, use_container_width=True, hide_index=True, height=750)

with tabs[2]:
    if not positions_df.empty:
        p_col1, p_col2 = st.columns([1.2, 2.8])
        with p_col1:
            sel_pos = st.selectbox("Position Group", ["ALL", "QB", "RB", "WR", "TE", "OL", "DL", "LB", "DB"])
        with p_col2:
            search_p = st.text_input("Search Player or Team", placeholder="e.g., Gibbs, DET, Hutchinson...")
        
        filtered_pos = positions_df.copy()
        if sel_pos != "ALL":
            filtered_pos = filtered_pos[filtered_pos["Pos"] == sel_pos]
        if search_p:
            filtered_pos = filtered_pos[
                filtered_pos["Player"].astype(str).str.contains(search_p, case=False, na=False) |
                filtered_pos["Team"].astype(str).str.contains(search_p, case=False, na=False)
            ]
        filtered_pos = filtered_pos.sort_values(by="Pos_Elo", ascending=False).reset_index(drop=True)
        filtered_pos.index += 1
        st.dataframe(filtered_pos, use_container_width=True, height=700)

with tabs[3]:
    st.subheader("Team Micro & Macro Efficiency")
    if not team_stats_df.empty:
        st.dataframe(team_stats_df, use_container_width=True, hide_index=True)
    st.subheader("Quarterback Micro Efficiency")
    if not qb_stats_df.empty:
        st.dataframe(qb_stats_df.sort_values(by="EPA_Play", ascending=False), use_container_width=True, hide_index=True)

with tabs[4]:
    if not playoffs_df.empty:
        st.dataframe(playoffs_df, use_container_width=True, hide_index=True, height=750)

with tabs[5]:
    c_left, c_right = st.columns(2)
    with c_left:
        st.subheader("4th-Down Coaching Aggression & WP Gained")
        if not fourth_df.empty:
            st.dataframe(fourth_df, use_container_width=True, hide_index=True, height=650)
    with c_right:
        st.subheader("Weekly Model Accuracy (SU & ATS)")
        if not accuracy_df.empty:
            st.dataframe(accuracy_df, use_container_width=True, hide_index=True, height=650)
