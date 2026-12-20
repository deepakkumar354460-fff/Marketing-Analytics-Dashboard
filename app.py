import streamlit as st
import pandas as pd
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="Marketing Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# Load Data
@st.cache_data
def load_data():
    df = pd.read_csv("marketing_dashboard_sample_data.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df

df = load_data()

# Sidebar Filters
st.sidebar.header("Dashboard Filters")

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

selected_sources = st.sidebar.multiselect(
    "Traffic Source",
    options=df["Traffic_Source"].unique(),
    default=df["Traffic_Source"].unique()
)

selected_devices = st.sidebar.multiselect(
    "Device Category",
    options=df["Device_Category"].unique(),
    default=df["Device_Category"].unique()
)

# Filter Dataset
if len(date_range) == 2:
    start_dt, end_dt = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    start_dt, end_dt = pd.to_datetime(min_date), pd.to_datetime(max_date)

filtered_df = df[
    (df["Date"] >= start_dt) &
    (df["Date"] <= end_dt) &
    (df["Traffic_Source"].isin(selected_sources)) &
    (df["Device_Category"].isin(selected_devices))
]

# Header
st.title("📊 Marketing Performance Dashboard")
st.markdown("Interactive marketing analytics tracking **Traffic, Sources, Conversions, Top Content, and Ad Spend**.")

if filtered_df.empty:
    st.warning("No data available for the selected filters. Please adjust your filter selection.")
    st.stop()

# KPI Summary Row
col1, col2, col3, col4 = st.columns(4)
total_sessions = int(filtered_df["Sessions"].sum())
total_conversions = int(filtered_df["Conversions"].sum())
conv_rate = (total_conversions / total_sessions * 100) if total_sessions > 0 else 0.0
total_spend = filtered_df["Ad_Spend_INR"].sum()

col1.metric("Total Sessions (Traffic)", f"{total_sessions:,}")
col2.metric("Total Conversions", f"{total_conversions:,}")
col3.metric("Conversion Rate", f"{conv_rate:.2f}%")
col4.metric("Total Ad Spend", f"₹{total_spend:,.2f}")

st.divider()

# Row 1: Chart 1 (Traffic) & Chart 2 (Sources)
c1, c2 = st.columns((6, 4))

with c1:
    st.subheader("1. Website Traffic Over Time")
    traffic_trend = filtered_df.groupby("Date", as_index=False)["Sessions"].sum()
    fig_traffic = px.line(
        traffic_trend,
        x="Date",
        y="Sessions",
        markers=True,
        template="plotly_white"
    )
    fig_traffic.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_traffic, use_container_width=True)

with c2:
    st.subheader("2. Traffic by Source")
    source_dist = filtered_df.groupby("Traffic_Source", as_index=False)["Sessions"].sum()
    fig_sources = px.pie(
        source_dist,
        names="Traffic_Source",
        values="Sessions",
        hole=0.45,
        template="plotly_white"
    )
    fig_sources.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_sources, use_container_width=True)

# Row 2: Chart 3 (Conversions) & Chart 4 (Top Content)
c3, c4 = st.columns(2)

with c3:
    st.subheader("3. Conversions by Channel")
    conv_channel = filtered_df.groupby("Traffic_Source", as_index=False)["Conversions"].sum().sort_values("Conversions", ascending=False)
    fig_conv = px.bar(
        conv_channel,
        x="Traffic_Source",
        y="Conversions",
        color="Traffic_Source",
        text_auto=True,
        template="plotly_white"
    )
    fig_conv.update_layout(showlegend=False, margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_conv, use_container_width=True)

with c4:
    st.subheader("4. Top Performing Content")
    top_content = filtered_df.groupby("Top_Content_Page", as_index=False)["Page_Views"].sum().sort_values("Page_Views", ascending=True)
    fig_content = px.bar(
        top_content,
        x="Page_Views",
        y="Top_Content_Page",
        orientation="h",
        text_auto=True,
        template="plotly_white"
    )
    fig_content.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_content, use_container_width=True)

# Row 3: Chart 5 (Ad Spend)
st.subheader("5. Campaign Ad Spend (INR)")
spend_campaign = filtered_df[filtered_df["Ad_Spend_INR"] > 0].groupby("Campaign", as_index=False)["Ad_Spend_INR"].sum().sort_values("Ad_Spend_INR", ascending=False)
if not spend_campaign.empty:
    fig_spend = px.bar(
        spend_campaign,
        x="Campaign",
        y="Ad_Spend_INR",
        color="Campaign",
        text_auto=".2s",
        template="plotly_white"
    )
    fig_spend.update_layout(showlegend=False, margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_spend, use_container_width=True)
else:
    st.info("No paid ad spend recorded for the selected traffic sources.")
