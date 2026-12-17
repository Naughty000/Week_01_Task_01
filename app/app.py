import os

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Hotel Booking Dashboard", page_icon="🏨", layout="wide")

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
MONTH_ORDER = {"arrival_month": MONTHS}


# ------------------------------------------------------------------ data
@st.cache_data
def load_data() -> pd.DataFrame:
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, "..", "dataset", "hotel_bookings_cleaned.csv")
    df = pd.read_csv(path, parse_dates=["arrival_date", "reservation_status_date"])
    df["arrival_month"] = pd.Categorical(df["arrival_month"], categories=MONTHS, ordered=True)
    df["status"] = df["is_cancelled"].map({0: "Kept", 1: "Cancelled"})
    return df


try:
    df = load_data()
except FileNotFoundError:
    st.error("Could not find dataset/hotel_bookings_cleaned.csv. "
             "Run the cleaning part of the notebook and save the file in the dataset/ folder.")
    st.stop()

# --------------------------------------------------------------- sidebar
st.sidebar.header("Filters")

hotels = st.sidebar.multiselect("Hotel", sorted(df["hotel"].unique()), default=sorted(df["hotel"].unique()))
years = st.sidebar.multiselect("Arrival year", sorted(df["arrival_year"].unique()),
                               default=sorted(df["arrival_year"].unique()))
segments = st.sidebar.multiselect("Market segment", sorted(df["market_segment"].unique()),
                                  default=sorted(df["market_segment"].unique()))
customers = st.sidebar.multiselect("Customer type", sorted(df["customer_type"].unique()),
                                   default=sorted(df["customer_type"].unique()))
lt_min, lt_max = int(df["lead_time"].min()), int(df["lead_time"].max())
lead_range = st.sidebar.slider("Lead time (days)", lt_min, lt_max, (lt_min, lt_max))

f = df[
    df["hotel"].isin(hotels)
    & df["arrival_year"].isin(years)
    & df["market_segment"].isin(segments)
    & df["customer_type"].isin(customers)
    & df["lead_time"].between(*lead_range)
]

st.title("🏨 Hotel Booking Demand Dashboard")
st.caption("Devixo Solutions AI/ML Internship | Task 01 | Data Analysis & Visualization")

if f.empty:
    st.warning("No bookings match the selected filters. Please widen your selection.")
    st.stop()

# ------------------------------------------------------------------ KPIs
st.subheader("Dataset overview")
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total records", f"{len(f):,}")
c2.metric("Total columns", f"{f.shape[1]}")
c3.metric("Cancellation rate", f"{f['is_cancelled'].mean() * 100:.1f}%")
c4.metric("Avg daily rate", f"{f['avg_daily_rate'].mean():.2f}")
c5.metric("Avg lead time", f"{f['lead_time'].mean():.0f} days")
c6.metric("Avg stay", f"{f['total_nights'].mean():.1f} nights")

tab1, tab2, tab3, tab4 = st.tabs(["📊 Charts", "📈 Statistics", "🔗 Correlation", "💡 Key insights"])

# ---------------------------------------------------------------- charts
with tab1:
    left, right = st.columns(2)

    with left:
        dep = (f.groupby("deposit_type")["is_cancelled"].mean() * 100).reset_index()
        dep.columns = ["deposit_type", "cancellation_rate"]
        fig = px.bar(dep, x="deposit_type", y="cancellation_rate", text_auto=".1f",
                     title="Cancellation rate (%) by deposit type",
                     labels={"deposit_type": "Deposit type", "cancellation_rate": "Cancellation rate (%)"})
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.pie(f, names="market_segment", title="Share of bookings by market segment", hole=0.35)
        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)

    with left:
        fig = px.histogram(f, x="arrival_month", color="hotel", barmode="group",
                           category_orders=MONTH_ORDER, title="Bookings by arrival month",
                           labels={"arrival_month": "Arrival month", "count": "Number of bookings"})
        st.plotly_chart(fig, use_container_width=True)

    with right:
        monthly = f.groupby(["arrival_month", "hotel"], observed=True)["avg_daily_rate"].mean().reset_index()
        fig = px.line(monthly, x="arrival_month", y="avg_daily_rate", color="hotel", markers=True,
                      category_orders=MONTH_ORDER, title="Average daily rate by month",
                      labels={"arrival_month": "Arrival month", "avg_daily_rate": "Average daily rate"})
        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)

    with left:
        fig = px.histogram(f, x="lead_time", nbins=50, color="status", barmode="overlay", opacity=0.6,
                           title="Lead time distribution (kept vs cancelled)",
                           labels={"lead_time": "Lead time (days)"})
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.box(f[f["avg_daily_rate"] < 500], x="hotel", y="avg_daily_rate", color="hotel",
                     title="Average daily rate by hotel",
                     labels={"hotel": "Hotel", "avg_daily_rate": "Average daily rate"})
        st.plotly_chart(fig, use_container_width=True)

    sample = f.sample(min(5000, len(f)), random_state=42)
    fig = px.scatter(sample, x="lead_time", y="avg_daily_rate", color="status", opacity=0.5,
                     title="Lead time vs average daily rate (random sample)",
                     labels={"lead_time": "Lead time (days)", "avg_daily_rate": "Average daily rate"})
    fig.update_yaxes(range=[0, 500])
    st.plotly_chart(fig, use_container_width=True)

# ------------------------------------------------------------ statistics
with tab2:
    num_cols = ["lead_time", "avg_daily_rate", "total_nights", "total_guests",
                "booking_changes", "days_in_waiting_list", "special_requests",
                "parking_spaces", "previous_cancellations"]
    stats = f[num_cols].agg(["mean", "median", "std", "min", "max"]).T.round(2)
    stats["mode"] = [f[c].mode().iloc[0] for c in num_cols]
    st.subheader("Summary statistics")
    st.dataframe(stats, use_container_width=True)

    st.subheader("Most frequent categories")
    cat = st.selectbox("Choose a column", ["hotel", "market_segment", "customer_type",
                                           "deposit_type", "meal", "country", "arrival_month"])
    counts = f[cat].value_counts().head(10).reset_index()
    counts.columns = [cat, "bookings"]
    st.plotly_chart(px.bar(counts, x=cat, y="bookings", text_auto=True,
                           title=f"Top categories in {cat}"), use_container_width=True)

    with st.expander("Preview filtered data"):
        st.dataframe(f.head(100), use_container_width=True)
    st.download_button("Download filtered data (CSV)", f.to_csv(index=False).encode("utf-8"),
                       file_name="filtered_hotel_bookings.csv", mime="text/csv")

# ----------------------------------------------------------- correlation
with tab3:
    corr_cols = ["is_cancelled", "lead_time", "avg_daily_rate", "total_nights", "total_guests",
                 "booking_changes", "special_requests", "parking_spaces",
                 "previous_cancellations", "days_in_waiting_list"]
    corr = f[corr_cols].corr().round(2)
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                    title="Correlation heatmap", aspect="auto")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Values range from -1 (perfect negative) through 0 (no linear relationship) "
               "to +1 (perfect positive). Correlation does not imply causation.")

# ---------------------------------------------------------- key insights
with tab4:
    st.subheader("Insights for the current selection")

    seg = f.groupby("market_segment")["is_cancelled"].agg(["mean", "count"])
    seg = seg[seg["count"] >= 100]
    price_m = f.groupby("arrival_month", observed=True)["avg_daily_rate"].mean()
    count_m = f["arrival_month"].value_counts()
    lt = f.groupby("status")["lead_time"].mean()

    st.markdown(f"- **{f['is_cancelled'].mean() * 100:.1f}%** of the {len(f):,} selected bookings were cancelled.")
    if not seg.empty:
        st.markdown(f"- Highest-cancelling segment: **{seg['mean'].idxmax()}** "
                    f"({seg['mean'].max() * 100:.1f}%). Lowest: **{seg['mean'].idxmin()}** "
                    f"({seg['mean'].min() * 100:.1f}%).")
    st.markdown(f"- Busiest arrival month: **{count_m.idxmax()}** ({count_m.max():,} bookings); "
                f"quietest: **{count_m.idxmin()}**.")
    st.markdown(f"- Highest average daily rate: **{price_m.idxmax()}** ({price_m.max():.2f}); "
                f"lowest: **{price_m.idxmin()}** ({price_m.min():.2f}).")
    if {"Cancelled", "Kept"} <= set(lt.index):
        st.markdown(f"- Cancelled bookings were made **{lt['Cancelled']:.0f} days** ahead on average "
                    f"versus **{lt['Kept']:.0f} days** for kept bookings.")
    st.markdown(f"- Most common country of origin: **{f['country'].mode()[0]}**.")

st.caption("Built with Streamlit, Pandas and Plotly | Dataset: Hotel Booking Demand (Kaggle)")
