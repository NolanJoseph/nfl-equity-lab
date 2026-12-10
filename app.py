import streamlit as st
import pandas as pd

st.set_page_config(page_title="NFL Equity Lab", page_icon="🏈", layout="wide")

# ==============================================================================
# 1eH-bWkyFZyS4ygVn_Vmn_LxcplXLb4AvqnmAWaARzSs
# ==============================================================================
SHEET_ID = "1eH-bWkyFZyS4ygVn_Vmn_LxcplXLb4AvqnmAWaARzSs"

def load_tab(tab_name):
    encoded_tab = tab_name.replace(" ", "%20").replace("&", "%26")
    def load_tab(tab_name):
def load_tab(tab_name):
    encoded_tab = tab_name.replace(" ", "%20").replace("&", "%26")
    url = f"https://google.com{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={encoded_tab}"
    return pd.read_csv(url)




def highlight_edges(val):
    if isinstance(val, str) and "VALUE:" in val:
        return "background-color: #163820; color: #6ee7b7; font-weight: bold;"
    return ""

# Header Banner
st.title("🏈 NFL Equity Lab")
st.caption("2026–27 Predictive Power Ratings, Quarterback Efficiency, Monte Carlo Super Bowl Odds & Market Edges")

# Top Navigation Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🏆 Power Rankings",
    "🎯 Weekly Predictions & Edges",
    "🎲 Super Bowl LXI Simulator",
    "📊 QB Ratings & 4th-Down Risk"
])

with tab1:
    st.subheader("2026–27 Team Power Rankings")
    st.write("Combines historical Elo ratings, garbage-time-filtered play-by-play efficiency, and active starter QB Elo.")
    try:
        st.dataframe(load_tab("Power Rankings"), use_container_width=True, hide_index=True)
    except Exception:
        st.error("Could not load 'Power Rankings'. Double-check that your Google Sheet is set to 'Anyone with the link (Viewer)' and your SHEET_ID is pasted correctly.")

with tab2:
    st.subheader("Model vs. Vegas Line Edge Finder")
    week_num = st.number_input("Select NFL Week", min_value=1, max_value=22, value=15)
    try:
        df_week = load_tab(f"Week {week_num} Predictions & Edge")
        styled_week = df_week.style.map(highlight_edges, subset=["Market_Signal"])
        st.dataframe(styled_week, use_container_width=True, hide_index=True)
    except Exception:
        st.info(f"No tab found for Week {week_num}. Run your Colab notebook to sync the latest week's schedule.")

with tab3:
    st.subheader("10,000-Run Monte Carlo Playoff & Super Bowl LXI Odds")
    st.write("Simulates the remaining 2026–27 regular season and playoff bracket 10,000 times using current ratings and rest differentials.")
    try:
        st.dataframe(load_tab("Playoff & SB LXI Odds"), use_container_width=True, hide_index=True)
    except Exception:
        st.error("Could not load 'Playoff & SB LXI Odds' tab.")

with tab4:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Quarterback Elo Leaderboard")
        try:
            st.dataframe(load_tab("QB Elo Leaderboard"), use_container_width=True, hide_index=True)
        except Exception:
            st.error("Could not load 'QB Elo Leaderboard' tab.")
    with col2:
        st.subheader("4th-Down Coaching Risk Equity")
        try:
            st.dataframe(load_tab("4th Down Risk Report"), use_container_width=True, hide_index=True)
        except Exception:
            st.error("Could not load '4th Down Risk Report' tab.")
