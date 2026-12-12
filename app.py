
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="E-Commerce Analytics",
    page_icon="🛒",
    layout="wide"
)
# RetailIQ Premium Dashboard Styling
css_file = BASE_DIR / "assets" / "style.css"

with open(css_file, encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )


@st.cache_data
def load_data():
    df = pd.read_csv(
        BASE_DIR / "data" / "cleaned_data.csv"
    )
    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"]
    )
    rfm = pd.read_csv(
        BASE_DIR / "outputs" / "rfm_customers.csv"
    )
    return df, rfm


df, rfm = load_data()

# Sidebar navigation
st.sidebar.title("◈ RetailIQ")
st.sidebar.caption("E-Commerce Intelligence Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Sales Overview",
        "Country Analysis",
        "Customer Analysis"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Python | SQL | Power BI | Streamlit"
)


def show_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#1E293B",
        plot_bgcolor="#1E293B",
        font_color="#FFFFFF",
        margin=dict(l=20, r=20, t=60, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)


# PAGE 1: SALES OVERVIEW
if page == "Sales Overview":

    st.title("📊 E-Commerce Sales Overview")
    st.caption("Interactive Business Performance Dashboard")

    countries = st.sidebar.multiselect(
        "Select Countries",
        sorted(df["Country"].unique())
    )

    filtered = df.copy()

    if countries:
        filtered = filtered[
            filtered["Country"].isin(countries)
        ]

    start_date = filtered["InvoiceDate"].min().date()
    end_date = filtered["InvoiceDate"].max().date()

    dates = st.sidebar.date_input(
        "Date Range",
        value=(start_date, end_date),
        min_value=start_date,
        max_value=end_date
    )

    if len(dates) == 2:
        filtered = filtered[
            (filtered["InvoiceDate"].dt.date >= dates[0])
            & (filtered["InvoiceDate"].dt.date <= dates[1])
        ]

    sales = filtered["TotalSales"].sum()
    orders = filtered["InvoiceNo"].nunique()
    customers = filtered["CustomerID"].nunique()
    aov = sales / orders if orders else 0

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Sales", f"£{sales:,.2f}")
    c2.metric("Total Orders", f"{orders:,}")
    c3.metric("Total Customers", f"{customers:,}")
    c4.metric("Average Order Value", f"£{aov:,.2f}")

    st.divider()

    monthly = filtered.groupby(
        "YearMonth", as_index=False
    )["TotalSales"].sum().sort_values("YearMonth")

    products = filtered.groupby(
        "Description", as_index=False
    )["TotalSales"].sum().nlargest(10, "TotalSales")

    left, right = st.columns(2)

    with left:
        fig = px.line(
            monthly,
            x="YearMonth",
            y="TotalSales",
            markers=True,
            title="Monthly Sales Trend",
            color_discrete_sequence=["#38BDF8"]
        )
        fig.update_yaxes(tickprefix="£")
        show_chart(fig)

    with right:
        fig = px.bar(
            products.sort_values("TotalSales"),
            x="TotalSales",
            y="Description",
            orientation="h",
            title="Top 10 Items by Sales",
            color_discrete_sequence=["#38BDF8"]
        )
        fig.update_xaxes(tickprefix="£")
        show_chart(fig)

    st.subheader("Transaction Data")
    st.dataframe(
        filtered.head(100),
        use_container_width=True
    )

    st.download_button(
        "Download Sales Report",
        filtered.to_csv(index=False),
        file_name="sales_report.csv",
        mime="text/csv"
    )


# PAGE 2: COUNTRY ANALYSIS
elif page == "Country Analysis":

    st.title("🌍 Country Sales Analysis")
    st.caption("Geographic Sales Performance")

    country_sales = df.groupby(
        "Country", as_index=False
    )["TotalSales"].sum()

    uk_sales = df.loc[
        df["Country"] == "United Kingdom",
        "TotalSales"
    ].sum()

    international_sales = df.loc[
        df["Country"] != "United Kingdom",
        "TotalSales"
    ].sum()

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Countries",
        df["Country"].nunique()
    )

    c2.metric("UK Sales", f"£{uk_sales:,.2f}")

    c3.metric(
        "International Sales",
        f"£{international_sales:,.2f}"
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        top = country_sales.nlargest(
            10, "TotalSales"
        )

        fig = px.bar(
            top.sort_values("TotalSales"),
            x="TotalSales",
            y="Country",
            orientation="h",
            title="Top 10 Countries by Sales",
            color_discrete_sequence=["#38BDF8"]
        )
        fig.update_xaxes(tickprefix="£")
        show_chart(fig)

    with right:
        international = country_sales[
            country_sales["Country"] != "United Kingdom"
        ].nlargest(10, "TotalSales")

        fig = px.bar(
            international.sort_values("TotalSales"),
            x="TotalSales",
            y="Country",
            orientation="h",
            title="Top International Markets",
            color_discrete_sequence=["#22C55E"]
        )
        fig.update_xaxes(tickprefix="£")
        show_chart(fig)

    st.subheader("Country Performance Report")

    st.dataframe(
        country_sales.sort_values(
            "TotalSales", ascending=False
        ),
        use_container_width=True
    )

    st.download_button(
        "Download Country Report",
        country_sales.to_csv(index=False),
        file_name="country_report.csv",
        mime="text/csv"
    )


# PAGE 3: CUSTOMER ANALYSIS
elif page == "Customer Analysis":

    st.title("👥 Customer Segmentation & Behaviour")
    st.caption("RFM Customer Intelligence Dashboard")

    segments = st.sidebar.multiselect(
        "Customer Segment",
        sorted(rfm["Segment"].unique())
    )

    filtered = rfm.copy()

    if segments:
        filtered = filtered[
            filtered["Segment"].isin(segments)
        ]

    total = filtered["CustomerID"].nunique()

    champions = filtered[
        filtered["Segment"] == "Champions"
    ]["CustomerID"].nunique()

    at_risk = filtered[
        filtered["Segment"] == "At Risk"
    ]["CustomerID"].nunique()

    repeat = filtered[
        filtered["Frequency"] > 1
    ]["CustomerID"].nunique()

    repeat_rate = repeat / total * 100 if total else 0

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Customers", f"{total:,}")
    c2.metric("Champions", f"{champions:,}")
    c3.metric("At Risk Customers", f"{at_risk:,}")
    c4.metric("Repeat Customer Rate", f"{repeat_rate:.2f}%")

    st.divider()

    summary = filtered.groupby("Segment").agg(
        Customers=("CustomerID", "nunique"),
        Sales=("Monetary", "sum")
    ).reset_index()

    left, right = st.columns(2)

    with left:
        fig = px.pie(
            summary,
            names="Segment",
            values="Customers",
            hole=0.55,
            title="Customer Segmentation",
            color="Segment",
            color_discrete_map={
                "Champions": "#22C55E",
                "At Risk": "#EF4444",
                "Hibernating": "#64748B",
                "Loyal Customers": "#14B8A6",
                "New Customers": "#FBBF24",
                "Regular Customers": "#38BDF8",
                "Potential Loyalists": "#A78BFA"
            }
        )
        show_chart(fig)

    with right:
        fig = px.bar(
            summary.sort_values("Sales"),
            x="Sales",
            y="Segment",
            orientation="h",
            title="Sales by Customer Segment",
            color_discrete_sequence=["#38BDF8"]
        )
        fig.update_xaxes(tickprefix="£")
        show_chart(fig)

    st.subheader("RFM Customer Report")

    st.dataframe(
        filtered,
        use_container_width=True
    )

    st.download_button(
        "Download Customer Report",
        filtered.to_csv(index=False),
        file_name="customer_report.csv",
        mime="text/csv"
    )


# Footer
st.divider()

st.caption(
    "Dataset: UCI Online Retail | 2010-2011 | "
    "Sales exclude returns and invalid transactions."
)

st.caption(
    "E-Commerce Sales & Customer Intelligence Analytics"
)
