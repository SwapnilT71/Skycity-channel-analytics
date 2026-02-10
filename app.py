import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="SkyCity Channel Analytics", layout="wide")

df = pd.read_csv("processed_skycity_data.csv")

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
st.sidebar.header("Filters")

subregion = st.sidebar.multiselect(
    "Select Subregion",
    df["Subregion"].unique(),
    default=df["Subregion"].unique()
)

cuisine = st.sidebar.multiselect(
    "Select Cuisine",
    df["CuisineType"].unique(),
    default=df["CuisineType"].unique()
)

segment = st.sidebar.multiselect(
    "Select Segment",
    df["Segment"].unique(),
    default=df["Segment"].unique()
)

filtered_df = df[
    (df["Subregion"].isin(subregion)) &
    (df["CuisineType"].isin(cuisine)) &
    (df["Segment"].isin(segment))
]

# -----------------------------
# KPI CARDS
# -----------------------------
st.title("Order Channel Performance & Market Share Analytics")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Monthly Orders", int(filtered_df["MonthlyOrders"].sum()))
col2.metric("Avg Aggregator Dependence",
            round(filtered_df["AggregatorDependenceIndex"].mean(), 2))
col3.metric("Avg Diversification Score",
            round(filtered_df["ChannelDiversificationScore"].mean(), 2))
col4.metric("High Risk Restaurants",
            (filtered_df["ChannelRiskLevel"] == "High Risk").sum())

# -----------------------------
# CHANNEL SHARE DONUT
# -----------------------------
channel_data = pd.DataFrame({
    "Channel": ["In-Store", "Uber Eats", "DoorDash", "Self-Delivery"],
    "Orders": [
        filtered_df["InStoreOrdersCount"].sum(),
        filtered_df["UberEatsOrdersCount"].sum(),
        filtered_df["DoorDashOrdersCount"].sum(),
        filtered_df["SelfDeliveryOrdersCount"].sum()
    ]
})

fig = px.pie(
    channel_data,
    values="Orders",
    names="Channel",
    hole=0.45,
    title="Overall Channel Market Share"
)

st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# SUBREGION HEATMAP
# -----------------------------
heatmap_df = filtered_df.groupby("Subregion")[[
    "InStoreShare", "UE_share", "DD_share", "SD_share"
]].mean().reset_index()

fig2 = px.imshow(
    heatmap_df.set_index("Subregion"),
    title="Subregion-wise Channel Preference Heatmap",
    aspect="auto"
)

st.plotly_chart(fig2, use_container_width=True)

# -----------------------------
# CUISINE CHANNEL MIX
# -----------------------------
cuisine_df = filtered_df.groupby("CuisineType")[[
    "InStoreShare", "UE_share", "DD_share", "SD_share"
]].mean().reset_index()

fig3 = px.bar(
    cuisine_df,
    x="CuisineType",
    y=["InStoreShare", "UE_share", "DD_share", "SD_share"],
    title="Cuisine vs Channel Distribution",
    barmode="stack"
)

st.plotly_chart(fig3, use_container_width=True)

# -----------------------------
# RISK TABLE
# -----------------------------
st.subheader("Channel Dependency Risk Monitor")

st.dataframe(
    filtered_df[
        ["RestaurantName", "Subregion", "CuisineType",
         "AggregatorDependenceIndex", "ChannelRiskLevel"]
    ].sort_values("AggregatorDependenceIndex", ascending=False)
)
