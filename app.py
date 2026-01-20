import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Football Performance Dashboard",
    page_icon="⚽",
    layout="wide"
)

# -----------------------------
# Generate fake football data
# -----------------------------
@st.cache_data
def generate_players(seed=42):
    np.random.seed(seed)

    players = []
    positions = ["GK", "CB", "FB", "CM", "AM", "W", "ST"]

    for i in range(1, 26):
        pos = np.random.choice(positions)
        players.append({
            "Player": f"Player {i}",
            "Position": pos,
            "Minutes": np.random.randint(200, 2700),
            "Goals": np.random.poisson(6 if pos in ["ST", "W"] else 2),
            "xG": round(np.random.uniform(0.5, 15), 2),
            "Assists": np.random.poisson(4 if pos in ["AM", "W"] else 2),
            "Pass Accuracy (%)": round(np.random.uniform(72, 92), 1),
            "Duels Won (%)": round(np.random.uniform(40, 70), 1),
            "Distance (km)": round(np.random.uniform(120, 280), 1),
        })

    return pd.DataFrame(players)


df = generate_players()

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.title("⚙️ Filters")

position_filter = st.sidebar.multiselect(
    "Position",
    options=sorted(df["Position"].unique()),
    default=sorted(df["Position"].unique())
)

player_filter = st.sidebar.multiselect(
    "Player",
    options=df["Player"].tolist(),
    default=df["Player"].tolist()
)

filtered_df = df[
    (df["Position"].isin(position_filter)) &
    (df["Player"].isin(player_filter))
]

# -----------------------------
# Header
# -----------------------------
st.title("⚽ Football Performance Dashboard")
st.caption("Scouting & performance overview (demo data)")

# -----------------------------
# KPIs
# -----------------------------
c1, c2, c3, c4 = st.columns(4)

c1.metric("Players", len(filtered_df))
c2.metric("Total Goals", int(filtered_df["Goals"].sum()))
c3.metric("Avg Pass Accuracy", f"{filtered_df['Pass Accuracy (%)'].mean():.1f}%")
c4.metric("Avg Duels Won", f"{filtered_df['Duels Won (%)'].mean():.1f}%")

st.divider()

# -----------------------------
# Charts
# -----------------------------
left, right = st.columns(2)

with left:
    st.subheader("Goals per Player")
    st.bar_chart(
        filtered_df.set_index("Player")["Goals"]
    )

with right:
    st.subheader("xG vs Goals")
    st.scatter_chart(
        filtered_df,
        x="xG",
        y="Goals"
    )

st.divider()

# -----------------------------
# Data Table
# -----------------------------
st.subheader("Player Data")
st.dataframe(
    filtered_df.sort_values("Minutes", ascending=False),
    use_container_width=True,
    hide_index=True
)

# -----------------------------
# Scouting Insight
# -----------------------------
st.subheader("📌 Scouting Insight")

selected_player = st.selectbox(
    "Select player",
    filtered_df["Player"].unique()
)

p = filtered_df[filtered_df["Player"] == selected_player].iloc[0]

st.write(f"""
**Position:** {p['Position']}  
**Minutes played:** {p['Minutes']}  
**Goals / xG:** {p['Goals']} / {p['xG']}  
**Assists:** {p['Assists']}  
**Pass accuracy:** {p['Pass Accuracy (%)']}%  
**Duels won:** {p['Duels Won (%)']}%  
**Total distance:** {p['Distance (km)']} km  
""")

if p["Goals"] > p["xG"]:
    st.success("📈 Overperforming xG (clinical finisher)")
elif p["Goals"] < p["xG"]:
    st.warning("📉 Underperforming xG (finishing efficiency issue)")
else:
    st.info("⚖️ Goals in line with xG")
