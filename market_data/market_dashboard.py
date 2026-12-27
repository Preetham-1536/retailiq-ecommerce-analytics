
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="RetailIQ Market Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("RetailIQ - India Market Analytics")
st.caption("2026 | Google Trends | Public Search Interest")

file_path = Path(__file__).parent / "google_trends_2026.csv"

df = pd.read_csv(file_path, parse_dates=["date"])

categories = [
    c for c in df.columns
    if c != "date" and c != "isPartial"
]

latest = df.dropna(subset=categories).iloc[-1]

st.subheader("Market Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Product Keywords", len(categories))
c2.metric("Data Points", len(df))
c3.metric("Latest Data", latest["date"].strftime("%d %b %Y"))

st.divider()

st.subheader("Product Search Interest")

selected = st.multiselect(
    "Select products",
    categories,
    default=categories[:5]
)

if selected:
    chart = px.line(
        df,
        x="date",
        y=selected,
        markers=True,
        title="Google Search Interest Trends - India"
    )
    chart.update_layout(
        xaxis_title="Week",
        yaxis_title="Search Interest (0-100)"
    )
    st.plotly_chart(chart, use_container_width=True)

st.subheader("Latest Product Interest Ranking")

ranking = latest[categories].sort_values(
    ascending=False
).reset_index()

ranking.columns = ["Product", "Search Interest"]

st.dataframe(ranking, use_container_width=True)

st.subheader("Complete Public Data")
st.dataframe(df, use_container_width=True)

st.info(
    "Source: Google Trends. Values are relative search-interest "
    "indices (0-100), not actual sales, revenue or orders. "
    "Searches are collected in separate batches, so scores "
    "across batches should not be treated as directly comparable."
)
