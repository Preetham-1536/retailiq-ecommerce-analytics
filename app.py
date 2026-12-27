
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from streamlit_autorefresh import st_autorefresh

# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="RetailIQ - E-Commerce Analytics",
    page_icon="🛒",
    layout="wide"
)

# =====================================================
# CUSTOM STYLING
# =====================================================

css_file = BASE_DIR / "assets" / "style.css"

if css_file.exists():
    with open(css_file, encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

# =====================================================
# LOAD HISTORICAL DATA
# =====================================================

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

# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("◈ RetailIQ")
st.sidebar.caption("E-Commerce Intelligence Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Sales Overview",
        "Country Analysis",
        "Customer Analysis",
        "Advanced Analytics",
        "Live Analytics",
        "Market Analytics",
        "2027 Forecast"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Python | SQL | Power BI | Streamlit"
)

# =====================================================
# COMMON CHART FUNCTION
# =====================================================

def show_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#1E293B",
        plot_bgcolor="#1E293B",
        font_color="#FFFFFF",
        margin=dict(l=20, r=20, t=60, b=20)
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# =====================================================
# PAGE 1: SALES OVERVIEW
# =====================================================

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
        width="stretch"
    )

    st.download_button(
        "Download Sales Report",
        filtered.to_csv(index=False),
        file_name="sales_report.csv",
        mime="text/csv"
    )


# =====================================================
# PAGE 2: COUNTRY ANALYSIS
# =====================================================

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

    c2.metric(
        "UK Sales",
        f"£{uk_sales:,.2f}"
    )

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
            "TotalSales",
            ascending=False
        ),
        width="stretch"
    )

    st.download_button(
        "Download Country Report",
        country_sales.to_csv(index=False),
        file_name="country_report.csv",
        mime="text/csv"
    )


# =====================================================
# PAGE 3: CUSTOMER ANALYSIS
# =====================================================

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
        width="stretch"
    )

    st.download_button(
        "Download Customer Report",
        filtered.to_csv(index=False),
        file_name="customer_report.csv",
        mime="text/csv"
    )


# =====================================================
# PAGE 4: ADVANCED ANALYTICS
# =====================================================

elif page == "Advanced Analytics":

    st.title("Advanced Analytics & Intelligence")

    st.caption(
        "Customer Retention | Lifetime Value | Sales Forecasting"
    )

    cohort_file = (
        BASE_DIR / "outputs" / "sql_results"
        / "cohort_retention.csv"
    )

    clv_file = (
        BASE_DIR / "outputs" / "sql_results"
        / "customer_lifetime_value.csv"
    )

    forecast_file = (
        BASE_DIR / "outputs" / "sales_forecast.csv"
    )

    evaluation_file = (
        BASE_DIR / "outputs" / "forecast_evaluation.csv"
    )

    comparison_file = (
        BASE_DIR / "outputs" / "forecast_model_comparison.csv"
    )

    required_files = [
        cohort_file,
        clv_file,
        forecast_file,
        evaluation_file,
        comparison_file
    ]

    missing_files = [
        str(file)
        for file in required_files
        if not file.exists()
    ]

    if missing_files:

        st.error("Some analytics output files are missing:")

        for file in missing_files:
            st.write(file)

    else:

        cohort = pd.read_csv(cohort_file)
        clv = pd.read_csv(clv_file)
        forecast = pd.read_csv(forecast_file)
        evaluation = pd.read_csv(evaluation_file)
        comparison = pd.read_csv(comparison_file)

        # SECTION 1: COHORT RETENTION

        st.header("1. Customer Cohort Retention")

        cohort_matrix = cohort.pivot(
            index="CohortMonth",
            columns="CohortIndex",
            values="RetentionPercentage"
        )

        fig = px.imshow(
            cohort_matrix,
            text_auto=".1f",
            aspect="auto",
            color_continuous_scale="Blues",
            labels={
                "x": "Months Since First Purchase",
                "y": "Customer Cohort",
                "color": "Retention (%)"
            },
            title="Customer Retention Heatmap"
        )

        show_chart(fig)

        st.caption(
            "Retention percentages show the share of each "
            "cohort purchasing again in a given month."
        )

        # SECTION 2: CUSTOMER LIFETIME VALUE

        st.divider()
        st.header("2. Customer Lifetime Value")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Total Customers",
            f"{len(clv):,}"
        )

        c2.metric(
            "Total Lifetime Revenue",
            f"£{clv['LifetimeRevenue'].sum():,.2f}"
        )

        c3.metric(
            "Average Lifetime Revenue",
            f"£{clv['LifetimeRevenue'].mean():,.2f}"
        )

        top10 = clv.nlargest(
            10, "LifetimeRevenue"
        ).copy()

        top10["CustomerID"] = (
            top10["CustomerID"].astype(str)
        )

        fig = px.bar(
            top10.sort_values("LifetimeRevenue"),
            x="LifetimeRevenue",
            y="CustomerID",
            orientation="h",
            title="Top 10 High-Value Customers",
            color_discrete_sequence=["#38BDF8"]
        )

        fig.update_xaxes(tickprefix="£")
        show_chart(fig)

        st.subheader("Customer Lifetime Value Report")

        st.dataframe(
            clv.head(100),
            width="stretch"
        )

        st.download_button(
            "Download CLV Report",
            clv.to_csv(index=False),
            file_name="customer_lifetime_value.csv",
            mime="text/csv"
        )

        # SECTION 3: SALES FORECAST

        st.divider()
        st.header("3. Monthly Sales Forecast")

        forecast["Month"] = pd.to_datetime(
            forecast["Month"]
        )

        fig = px.line(
            forecast,
            x="Month",
            y="ForecastSales",
            markers=True,
            title="Next 3 Months Sales Forecast",
            color_discrete_sequence=["#22C55E"]
        )

        fig.update_yaxes(tickprefix="£")
        show_chart(fig)

        st.subheader("Forecast Report")

        st.dataframe(
            forecast,
            width="stretch"
        )

        # SECTION 4: FORECAST MODEL EVALUATION

        st.divider()
        st.header("4. Forecast Model Evaluation")

        evaluation["Month"] = pd.to_datetime(
            evaluation["Month"]
        )

        fig = px.line(
            evaluation,
            x="Month",
            y=["ActualSales", "PredictedSales"],
            markers=True,
            title="Actual vs Predicted Sales"
        )

        fig.update_yaxes(tickprefix="£")
        show_chart(fig)

        actual = evaluation["ActualSales"]
        predicted = evaluation["PredictedSales"]

        mae = (actual - predicted).abs().mean()

        rmse = (
            ((actual - predicted) ** 2).mean()
        ) ** 0.5

        valid_actual = actual != 0

        mape = (
            (actual[valid_actual] - predicted[valid_actual])
            .abs()
            / actual[valid_actual]
        ).mean() * 100 if valid_actual.any() else 0

        c1, c2, c3 = st.columns(3)

        c1.metric("MAE", f"£{mae:,.2f}")
        c2.metric("RMSE", f"£{rmse:,.2f}")
        c3.metric("MAPE", f"{mape:.2f}%")

        # SECTION 5: MODEL COMPARISON

        st.divider()
        st.header("5. Forecast Model Comparison")

        comparison["Month"] = pd.to_datetime(
            comparison["Month"]
        )

        comparison_melted = comparison.melt(
            id_vars=["Month"],
            value_vars=[
                "LinearRegression",
                "MovingAverage"
            ],
            var_name="Model",
            value_name="ForecastSales"
        )

        fig = px.bar(
            comparison_melted,
            x="Month",
            y="ForecastSales",
            color="Model",
            barmode="group",
            title="Forecast Model Comparison",
            labels={
                "ForecastSales": "Forecast Sales (£)",
                "Month": "Month",
                "Model": "Forecast Model"
            }
        )

        fig.update_yaxes(tickprefix="£")
        show_chart(fig)

        st.subheader("Model Performance Report")

        st.dataframe(
            comparison,
            width="stretch"
        )

        st.caption(
            "Comparison shows Linear Regression and "
            "Moving Average forecast values for each test month."
        )

        st.caption(
            "Model evaluation uses only three test months. "
            "Results are exploratory and should not be treated "
            "as guaranteed future performance."
        )


# =====================================================
# PAGE 5: LIVE MARKET ANALYTICS
# =====================================================

elif page == "Live Analytics":

    st.title("Live India Market Analytics")

    st.caption(
        "Current public market indicators | Google Trends"
    )

    st_autorefresh(
        interval=60_000,
        key="retailiq_market_refresh"
    )

    market_file = (
        BASE_DIR / "market_data"
        / "google_trends_2026.csv"
    )

    if not market_file.exists():

        st.error("Market data file not found.")
        st.stop()

    market_df = pd.read_csv(
        market_file,
        parse_dates=["date"]
    )

    products = [
        col for col in market_df.columns
        if col not in ["date", "isPartial"]
    ]

    latest = market_df.iloc[-1]

    st.info(
        f"Latest available Google Trends week: "
        f"{latest['date'].date()}"
    )

    st.info(
        "Data Source: Google Trends India. "
        "Automatic data collection is scheduled daily at 9:00 AM. "
        "These are public search-interest indicators, not actual "
        "sales, orders or revenue. Google Trends data is weekly, "
        "so values change only when new weekly data becomes available."
    )

    st.subheader("Current Market Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric("Product Keywords", len(products))
    c2.metric("Weekly Records", len(market_df))

    c3.metric(
        "Latest Data Date",
        latest["date"].strftime("%d %b %Y")
    )

    st.divider()

    st.subheader("Product Search Interest")

    selected = st.multiselect(
        "Choose products",
        products,
        default=products[:5],
        key="live_market_products"
    )

    if selected:

        st.line_chart(
            market_df.set_index("date")[selected],
            width="stretch"
        )

    # LATEST PRODUCT INDICATORS

    st.subheader("Latest Product Indicators")

    batch_groups = [
        products[i:i + 5]
        for i in range(0, len(products), 5)
    ]

    for batch_number, batch_products in enumerate(
        batch_groups,
        start=1
    ):

        st.markdown(
            f"**Google Trends Batch {batch_number}**"
        )

        batch_data = pd.DataFrame({
            "Product": batch_products,
            "Search Interest (0-100)": [
                latest[product]
                for product in batch_products
            ]
        })

        st.dataframe(
            batch_data,
            width="stretch",
            hide_index=True
        )

    st.caption(
        "Source: Google Trends India. Scores are relative "
        "within each five-keyword batch. Values across different "
        "batches must not be compared. These are search-interest "
        "indicators, not actual sales or revenue."
    )

    st.subheader("Recent Public Market Data")

    st.dataframe(
        market_df.tail(15),
        width="stretch"
    )


# =====================================================
# PAGE 6: MARKET ANALYTICS
# =====================================================

elif page == "Market Analytics":

    st.title("India Market Analytics")

    st.caption(
        "2026 | Google Trends | Public Search Interest"
    )

    market_file = (
        BASE_DIR / "market_data"
        / "google_trends_2026.csv"
    )

    if not market_file.exists():

        st.error("Google Trends data file not found.")
        st.stop()

    market_df = pd.read_csv(
        market_file,
        parse_dates=["date"]
    )

    products = [
        col for col in market_df.columns
        if col not in ["date", "isPartial"]
    ]

    latest = market_df.iloc[-1]

    st.subheader("Market Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Product Keywords", len(products))
    col2.metric("Weekly Data Points", len(market_df))

    col3.metric(
        "Latest Data",
        latest["date"].strftime("%d %b %Y")
    )

    st.divider()

    st.subheader("Product Search Interest")

    selected_products = st.multiselect(
        "Select products",
        products,
        default=products[:5],
        key="market_analytics_products"
    )

    if selected_products:

        chart_data = market_df.set_index("date")[
            selected_products
        ]

        st.line_chart(
            chart_data,
            width="stretch"
        )

    st.subheader("Latest Product Search Interest")

    st.dataframe(
        latest[products].to_frame(
            name="Search Interest (0-100)"
        ),
        width="stretch"
    )

    st.subheader("Complete Public Market Data")

    st.dataframe(
        market_df,
        width="stretch"
    )

    st.info(
        "Source: Google Trends India. Values represent "
        "relative search interest, not actual sales or revenue. "
        "Separate keyword batches use different scales, so "
        "scores across batches are not directly comparable."
    )


# =====================================================
# PAGE 7: 2027 PRODUCT DEMAND FORECAST
# =====================================================

elif page == "2027 Forecast":

    st.title("2027 Product Demand Forecast")

    st.caption(
        "Google Trends | Forecasted Public Search Interest"
    )

    forecast_file = (
        BASE_DIR / "market_data"
        / "google_trends_2027_forecast.csv"
    )

    if not forecast_file.exists():

        st.error("2027 forecast file not found.")
        st.stop()

    forecast_df = pd.read_csv(
        forecast_file,
        parse_dates=["date"]
    )

    forecast_products = sorted(
        forecast_df["product"].unique()
    )

    st.warning(
        "These values are exploratory forecasts of Google "
        "search interest, not actual or predicted sales."
    )

    st.subheader("2027 Forecast Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Products Forecasted",
        len(forecast_products)
    )

    c2.metric(
        "Forecast Records",
        len(forecast_df)
    )

    c3.metric(
        "Forecast Year",
        "2027"
    )

    st.divider()

    st.subheader("Product Forecast Chart")

    selected_product = st.selectbox(
        "Select product",
        forecast_products
    )

    product_forecast = forecast_df[
        forecast_df["product"] == selected_product
    ]

    fig = px.line(
        product_forecast,
        x="date",
        y="forecast_search_interest",
        title=(
            f"{selected_product} - "
            "2027 Search Interest Forecast"
        ),
        markers=True
    )

    fig.update_layout(
        xaxis_title="Forecast Week",
        yaxis_title="Forecast Search Interest (0-100)"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.subheader("2027 Forecast Data")

    st.dataframe(
        product_forecast,
        width="stretch",
        hide_index=True
    )

    st.caption(
        "Method: Simple linear trend extrapolation using "
        "the available Google Trends observations. Forecast "
        "uncertainty is not quantified. Scores are not comparable "
        "across the separate five-keyword batches. This is not "
        "a forecast of actual product sales."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "Dataset: UCI Online Retail | 2010-2011 | "
    "Sales exclude returns and invalid transactions."
)

st.caption(
    "RetailIQ | E-Commerce Sales & Customer Intelligence Analytics"
)
