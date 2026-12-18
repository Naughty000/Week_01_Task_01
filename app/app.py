import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Hotel Booking Dashboard", layout="wide",
                   initial_sidebar_state="expanded")

# ------------------------------------------------------------------ constants
NAVY, TEAL, CORAL, AMBER, SLATE = "#1F3A5F", "#2A9D8F", "#E76F51", "#E9C46A", "#64748B"
PALETTE = [NAVY, TEAL, CORAL, AMBER, "#6D597A", "#4CC9F0", "#94A3B8"]
HOTEL_COLORS = {"City Hotel": NAVY, "Resort Hotel": TEAL}
STATUS_COLORS = {"Kept": TEAL, "Cancelled": CORAL}
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
MONTH_ORDER = {"arrival_month": MONTHS}

# ------------------------------------------------------------------------ CSS
st.markdown(
    """
    <style>
    .block-container {padding-top: 1.4rem; padding-bottom: 2rem; max-width: 1400px;}
    #MainMenu, footer {visibility: hidden;}
    [data-testid="stSidebar"] {background: #EEF2F7;}
    .hero {background: linear-gradient(120deg, #1F3A5F 0%, #2A6F97 100%);
           padding: 1.5rem 1.8rem; border-radius: 14px; color: white; margin-bottom: 1.1rem;}
    .hero h1 {margin: 0; font-size: 1.9rem; font-weight: 700; color: white; padding: 0;}
    .hero p {margin: .35rem 0 0 0; font-size: .95rem; color: #D6E4F0;}
    .chip {display: inline-block; background: rgba(255,255,255,.16); padding: .22rem .7rem;
           border-radius: 999px; font-size: .8rem; margin-top: .7rem; color: white;}
    .kpi {background: white; border: 1px solid #E2E8F0; border-left: 5px solid var(--c);
          border-radius: 10px; padding: .85rem 1rem; height: 100%;}
    .kpi .label {font-size: .72rem; color: #64748B; text-transform: uppercase; letter-spacing: .05em;}
    .kpi .value {font-size: 1.65rem; font-weight: 700; color: #1F3A5F; line-height: 1.25;}
    .kpi .note {font-size: .75rem; color: #64748B;}
    .insight {background: white; border: 1px solid #E2E8F0; border-radius: 10px;
              padding: .9rem 1rem; height: 100%;}
    .insight .tag {font-size: .72rem; color: #2A9D8F; font-weight: 700;
                   text-transform: uppercase; letter-spacing: .05em;}
    .insight .text {font-size: .92rem; color: #1E293B; margin-top: .25rem;}
    .section-title {font-size: 1.05rem; font-weight: 700; color: #1F3A5F; margin: 1.1rem 0 .5rem 0;}
    div[data-baseweb="tab-list"] {gap: .4rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------------------------------------------------- data
@st.cache_data
def load_data() -> pd.DataFrame:
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, "..", "dataset", "hotel_bookings_cleaned.csv")
    data = pd.read_csv(path, parse_dates=["arrival_date", "reservation_status_date"])
    data["arrival_month"] = pd.Categorical(data["arrival_month"], categories=MONTHS, ordered=True)
    return data


try:
    df = load_data()
except FileNotFoundError:
    st.error("Could not find dataset/hotel_bookings_cleaned.csv. Run the cleaning part of the "
             "notebook and save the file in the dataset folder.")
    st.stop()

# -------------------------------------------------------------------- filters
OPTIONS = {
    "f_hotel": sorted(df["hotel"].unique()),
    "f_year": sorted(df["arrival_year"].unique()),
    "f_segment": sorted(df["market_segment"].unique()),
    "f_customer": sorted(df["customer_type"].unique()),
    "f_lead": (int(df["lead_time"].min()), int(df["lead_time"].max())),
}
for key, value in OPTIONS.items():
    st.session_state.setdefault(key, value)


def reset_filters():
    for k, v in OPTIONS.items():
        st.session_state[k] = list(v) if isinstance(v, list) else v


st.sidebar.markdown("### Filters")
st.sidebar.multiselect("Hotel", OPTIONS["f_hotel"], key="f_hotel")
st.sidebar.multiselect("Arrival year", OPTIONS["f_year"], key="f_year")
st.sidebar.multiselect("Market segment", OPTIONS["f_segment"], key="f_segment")
st.sidebar.multiselect("Customer type", OPTIONS["f_customer"], key="f_customer")
st.sidebar.slider("Lead time (days)", OPTIONS["f_lead"][0], OPTIONS["f_lead"][1], key="f_lead")
st.sidebar.button("Reset filters", on_click=reset_filters)
st.sidebar.caption("Every chart and number on the page follows these filters.")

f = df[
    df["hotel"].isin(st.session_state["f_hotel"])
    & df["arrival_year"].isin(st.session_state["f_year"])
    & df["market_segment"].isin(st.session_state["f_segment"])
    & df["customer_type"].isin(st.session_state["f_customer"])
    & df["lead_time"].between(*st.session_state["f_lead"])
]

# ----------------------------------------------------------------------- hero
st.markdown(
    f"""
    <div class="hero">
      <h1>Hotel Booking Demand</h1>
      <p>Cancellations, pricing and seasonality across a city hotel and a resort hotel in Portugal</p>
      <span class="chip">Showing {len(f):,} of {len(df):,} bookings</span>
    </div>
    """,
    unsafe_allow_html=True,
)

if f.empty:
    st.warning("No bookings match the current filters. Widen the selection or press Reset filters.")
    st.stop()

f = f.assign(status=f["is_cancelled"].map({0: "Kept", 1: "Cancelled"}))
filtered = len(f) != len(df)


# -------------------------------------------------------------------- helpers
def style(fig, title, height=380):
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=NAVY), x=0.01),
        height=height, margin=dict(l=10, r=10, t=55, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Segoe UI, Helvetica, Arial, sans-serif", size=12, color="#334155"),
        legend=dict(orientation="h", y=-0.2, x=0, title_text=""),
        hoverlabel=dict(bgcolor="white"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#CBD5E1", title_font=dict(size=12))
    fig.update_yaxes(gridcolor="#E2E8F0", title_font=dict(size=12))
    return fig


def show(fig):
    with st.container(border=True):
        st.plotly_chart(fig, config={"displaylogo": False})


def kpi(label, value, note, color):
    return (f'<div class="kpi" style="--c:{color}"><div class="label">{label}</div>'
            f'<div class="value">{value}</div><div class="note">{note}</div></div>')


def insight(tag, text):
    return f'<div class="insight"><div class="tag">{tag}</div><div class="text">{text}</div></div>'


def versus(current, base, unit=""):
    if not filtered:
        return "All bookings"
    return f"{current - base:+.1f}{unit} vs all bookings"


def rate_by(col, min_n=1):
    g = f.groupby(col, observed=True)["is_cancelled"].agg(["mean", "count"]).reset_index()
    g["rate"] = g["mean"] * 100
    return g[g["count"] >= min_n]


def rate_bar(g, col, title, color=NAVY, height=380):
    fig = px.bar(g, x=col, y="rate", custom_data=["count"], color_discrete_sequence=[color],
                 labels={col: col.replace("_", " ").capitalize(), "rate": "Cancellation rate (%)"})
    fig.update_traces(text=g["rate"].round(1).astype(str) + "%", textposition="outside",
                      hovertemplate="%{x}<br>Cancellation rate: %{y:.1f}%<br>Bookings: %{customdata[0]:,}<extra></extra>")
    fig.update_yaxes(range=[0, min(110, g["rate"].max() * 1.2 + 5)])
    return style(fig, title, height)



# ------------------------------------------------------------------ KPI cards
canc_f, canc_all = f["is_cancelled"].mean() * 100, df["is_cancelled"].mean() * 100
adr_f, adr_all = f["avg_daily_rate"].mean(), df["avg_daily_rate"].mean()
lead_f, lead_all = f["lead_time"].mean(), df["lead_time"].mean()
stay_f, stay_all = f["total_nights"].mean(), df["total_nights"].mean()

cards = st.columns(6)
cards[0].markdown(kpi("Total records", f"{len(f):,}", f"of {len(df):,} in the dataset", NAVY), unsafe_allow_html=True)
cards[1].markdown(kpi("Total columns", f"{df.shape[1]}", "cleaned dataset", SLATE), unsafe_allow_html=True)
cards[2].markdown(kpi("Cancellation rate", f"{canc_f:.1f}%", versus(canc_f, canc_all, " pts"), CORAL), unsafe_allow_html=True)
cards[3].markdown(kpi("Avg daily rate", f"{adr_f:.2f}", versus(adr_f, adr_all), TEAL), unsafe_allow_html=True)
cards[4].markdown(kpi("Avg lead time", f"{lead_f:.0f} days", versus(lead_f, lead_all, " days"), AMBER), unsafe_allow_html=True)
cards[5].markdown(kpi("Avg stay", f"{stay_f:.1f} nights", versus(stay_f, stay_all, " nights"), "#6D597A"), unsafe_allow_html=True)

st.write("")
tab_over, tab_canc, tab_price, tab_stats, tab_explore, tab_data = st.tabs(
    ["Overview", "Cancellations", "Pricing and demand", "Statistics", "Explore", "Data"])

# ------------------------------------------------------------------- overview
with tab_over:
    st.markdown('<div class="section-title">Key takeaways for the current selection</div>', unsafe_allow_html=True)
    count_m = f["arrival_month"].value_counts()
    price_m = f.groupby("arrival_month", observed=True)["avg_daily_rate"].mean()
    lt = f.groupby("status")["lead_time"].mean()
    seg = rate_by("market_segment", min_n=100)

    tiles = [("Busiest month", f"{count_m.idxmax()} has the most arrivals ({count_m.max():,} bookings).")]
    tiles.append(("Highest price", f"Rates peak in {price_m.idxmax()} at {price_m.max():.2f} per night."))
    if {"Cancelled", "Kept"} <= set(lt.index):
        tiles.append(("Lead time", f"Cancelled bookings were made {lt['Cancelled']:.0f} days ahead, "
                                   f"kept ones {lt['Kept']:.0f} days ahead."))
    if not seg.empty:
        top = seg.loc[seg["rate"].idxmax()]
        tiles.append(("Riskiest segment", f"{top['market_segment']} bookings cancel {top['rate']:.1f}% of the time."))
    for col, (tag, text) in zip(st.columns(len(tiles)), tiles):
        col.markdown(insight(tag, text), unsafe_allow_html=True)

    st.markdown('<div class="section-title">Demand and mix</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        m = f.groupby(["arrival_month", "hotel"], observed=True).size().reset_index(name="bookings")
        fig = px.bar(m, x="arrival_month", y="bookings", color="hotel", barmode="group",
                     category_orders=MONTH_ORDER, color_discrete_map=HOTEL_COLORS,
                     labels={"arrival_month": "Arrival month", "bookings": "Bookings"})
        show(style(fig, "Bookings by arrival month"))
    with c2:
        fig = px.pie(f, names="market_segment", hole=0.55, color_discrete_sequence=PALETTE)
        fig.update_traces(textposition="inside", textinfo="percent",
                          hovertemplate="%{label}<br>%{value:,} bookings<extra></extra>")
        show(style(fig, "Share of bookings by market segment"))

    c3, c4 = st.columns(2)
    with c3:
        fig = px.histogram(f, x="lead_time", nbins=50, color="status", barmode="overlay", opacity=0.7,
                           color_discrete_map=STATUS_COLORS, labels={"lead_time": "Lead time (days)"})
        fig.update_yaxes(title_text="Bookings")
        show(style(fig, "How far ahead guests book"))
    with c4:
        mp = f.groupby(["arrival_month", "hotel"], observed=True)["avg_daily_rate"].mean().reset_index()
        fig = px.line(mp, x="arrival_month", y="avg_daily_rate", color="hotel", markers=True,
                      category_orders=MONTH_ORDER, color_discrete_map=HOTEL_COLORS,
                      labels={"arrival_month": "Arrival month", "avg_daily_rate": "Average daily rate"})
        fig.update_traces(line=dict(width=3))
        show(style(fig, "Average daily rate by month"))

# ---------------------------------------------------------------- cancellations
with tab_canc:
    st.markdown('<div class="section-title">Who cancels?</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        show(rate_bar(rate_by("deposit_type").sort_values("rate", ascending=False),
                      "deposit_type", "Cancellation rate by deposit type", CORAL))
    with c2:
        show(rate_bar(rate_by("market_segment", min_n=100).sort_values("rate", ascending=False),
                      "market_segment", "Cancellation rate by market segment (100+ bookings)", NAVY))

    c3, c4 = st.columns(2)
    with c3:
        buckets = pd.cut(f["lead_time"], bins=[-1, 7, 30, 90, 180, 365, 10000],
                         labels=["0-7 days", "8-30", "31-90", "91-180", "181-365", "366+"])
        g = (f.assign(lead_bucket=buckets).groupby("lead_bucket", observed=True)["is_cancelled"]
             .agg(["mean", "count"]).reset_index())
        g["rate"] = g["mean"] * 100
        show(rate_bar(g, "lead_bucket", "Cancellation rate by lead time", TEAL))
    with c4:
        show(rate_bar(rate_by("customer_type").sort_values("rate", ascending=False),
                      "customer_type", "Cancellation rate by customer type", AMBER))

    c5, c6 = st.columns(2)
    with c5:
        rg = f.assign(guest=f["is_repeated_guest"].map({0: "First-time guest", 1: "Repeat guest"}))
        show(rate_bar(rg.groupby("guest")["is_cancelled"].agg(["mean", "count"])
                      .reset_index().assign(rate=lambda x: x["mean"] * 100),
                      "guest", "First-time vs repeat guests", "#6D597A", 340))
    with c6:
        sr = f.assign(requests=(f["special_requests"] > 0).map({False: "No special request", True: "1 or more requests"}))
        show(rate_bar(sr.groupby("requests")["is_cancelled"].agg(["mean", "count"])
                      .reset_index().assign(rate=lambda x: x["mean"] * 100),
                      "requests", "Special requests and cancellation", NAVY, 340))

# ------------------------------------------------------------- pricing and demand
with tab_price:
    st.markdown('<div class="section-title">What guests pay</div>', unsafe_allow_html=True)
    priced = f[f["avg_daily_rate"] < 500]
    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(priced, x="hotel", y="avg_daily_rate", color="hotel", color_discrete_map=HOTEL_COLORS,
                     labels={"hotel": "Hotel", "avg_daily_rate": "Average daily rate"})
        fig.update_layout(showlegend=False)
        show(style(fig, "Room rate by hotel (rates under 500)"))
    with c2:
        fig = px.violin(priced, x="customer_type", y="avg_daily_rate", color="customer_type", box=True,
                        color_discrete_sequence=PALETTE,
                        labels={"customer_type": "Customer type", "avg_daily_rate": "Average daily rate"})
        fig.update_layout(showlegend=False)
        show(style(fig, "Room rate by customer type"))

    sample = f.sample(min(5000, len(f)), random_state=42)
    fig = px.scatter(sample, x="lead_time", y="avg_daily_rate", color="status", opacity=0.55,
                     color_discrete_map=STATUS_COLORS,
                     labels={"lead_time": "Lead time (days)", "avg_daily_rate": "Average daily rate"})
    fig.update_yaxes(range=[0, 500])
    show(style(fig, "Lead time against room rate (random sample of up to 5,000 bookings)", 420))

# ------------------------------------------------------------------- statistics
with tab_stats:
    num_cols = ["lead_time", "avg_daily_rate", "total_nights", "total_guests", "booking_changes",
                "days_in_waiting_list", "special_requests", "parking_spaces", "previous_cancellations"]
    stats = f[num_cols].agg(["mean", "median", "std", "min", "max"]).T
    stats["mode"] = [f[c].mode().iloc[0] for c in num_cols]
    stats["cv_%"] = stats["std"] / stats["mean"].replace(0, float("nan")) * 100

    st.markdown('<div class="section-title">Summary statistics</div>', unsafe_allow_html=True)
    st.dataframe(stats.style.format("{:,.2f}"))
    st.caption("cv_% is the standard deviation divided by the mean. It lets you compare how variable "
               "columns with different units are.")

    c1, c2 = st.columns(2)
    with c1:
        cat = st.selectbox("Most common values in", ["hotel", "market_segment", "customer_type",
                                                      "deposit_type", "meal", "country", "arrival_month"])
        counts = f[cat].value_counts().head(10).reset_index()
        counts.columns = [cat, "bookings"]
        fig = px.bar(counts, x="bookings", y=cat, orientation="h", color_discrete_sequence=[TEAL],
                     labels={cat: cat.replace("_", " ").capitalize(), "bookings": "Bookings"})
        fig.update_yaxes(autorange="reversed")
        show(style(fig, f"Top values in {cat.replace('_', ' ')}", 400))
    with c2:
        corr_cols = ["is_cancelled", "lead_time", "avg_daily_rate", "total_nights", "total_guests",
                     "booking_changes", "special_requests", "parking_spaces",
                     "previous_cancellations", "days_in_waiting_list"]
        corr = f[corr_cols].corr().round(2)
        fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1, aspect="auto")
        fig.update_layout(coloraxis_colorbar=dict(title="r", thickness=12))
        show(style(fig, "Correlation heatmap", 480))
    st.caption("Values run from -1 (perfect negative) to +1 (perfect positive). A correlation shows two "
               "variables move together, not that one causes the other.")

# ------------------------------------------------------------------------- data
with tab_explore:
    st.caption("Free interactive tools. They run on your own data and need no account or key.")
    tool = st.radio("Tool", ["Chart builder", "Risk lookup", "Compare groups", "Animated view",
                             "World map", "Quick answers"],
                    horizontal=True, key="tool", label_visibility="collapsed")

    # ------------------------------------------------------------ chart builder
    if tool == "Chart builder":
        CAT = ["hotel", "market_segment", "customer_type", "deposit_type", "meal",
               "arrival_month", "arrival_year", "country", "status"]
        NUM = ["cancellation_rate_pct", "avg_daily_rate", "lead_time", "total_nights", "total_guests",
               "booking_changes", "special_requests", "days_in_waiting_list", "previous_cancellations"]
        nice = {k: k.replace("_pct", " (%)").replace("_", " ").capitalize() for k in CAT + NUM}
        data = f.assign(cancellation_rate_pct=f["is_cancelled"] * 100,
                        arrival_year=f["arrival_year"].astype(str))
        c1, c2, c3, c4 = st.columns(4)
        kind = c1.selectbox("Chart type", ["Bar", "Line", "Box", "Histogram", "Scatter"])
        color = c4.selectbox("Color by", ["None"] + CAT, format_func=lambda v: nice.get(v, v))
        color = None if color == "None" else color
        orders = MONTH_ORDER

        if kind in ("Bar", "Line", "Box"):
            x = c2.selectbox("Group by", CAT, index=1, format_func=nice.get)
            y = c3.selectbox("Measure", NUM, index=0, format_func=nice.get)
            if data[x].nunique() > 15:
                data = data[data[x].isin(data[x].value_counts().head(15).index)]
                st.caption(f"Showing the 15 most common values of {nice[x].lower()}.")
            if y == "avg_daily_rate":
                data = data[data["avg_daily_rate"] < 500]
            if kind == "Box":
                fig = px.box(data, x=x, y=y, color=color, category_orders=orders,
                             color_discrete_sequence=PALETTE, labels=nice)
                title = f"{nice[y]} by {nice[x].lower()}"
            else:
                agg = st.radio("Calculate", ["mean", "median", "sum", "count"], horizontal=True)
                keys = [x] + ([color] if color and color != x else [])
                g = data.groupby(keys, observed=True)[y].agg("size" if agg == "count" else agg).reset_index()
                if kind == "Bar":
                    fig = px.bar(g, x=x, y=y, color=color, barmode="group", category_orders=orders,
                                 color_discrete_sequence=PALETTE, labels=nice)
                else:
                    fig = px.line(g, x=x, y=y, color=color, markers=True, category_orders=orders,
                                  color_discrete_sequence=PALETTE, labels=nice)
                title = (f"Number of bookings by {nice[x].lower()}" if agg == "count"
                         else f"{agg.capitalize()} of {nice[y].lower()} by {nice[x].lower()}")
        elif kind == "Histogram":
            x = c2.selectbox("Column", NUM, index=2, format_func=nice.get)
            bins = c3.slider("Bins", 10, 100, 40)
            fig = px.histogram(data, x=x, color=color, nbins=bins, barmode="overlay", opacity=0.7,
                               category_orders=orders, color_discrete_sequence=PALETTE, labels=nice)
            title = f"Distribution of {nice[x].lower()}"
        else:
            x = c2.selectbox("X axis", NUM, index=2, format_func=nice.get)
            y = c3.selectbox("Y axis", NUM, index=1, format_func=nice.get)
            sample = data.sample(min(4000, len(data)), random_state=42)
            fig = px.scatter(sample, x=x, y=y, color=color, opacity=0.55, category_orders=orders,
                             color_discrete_sequence=PALETTE, labels=nice)
            title = f"{nice[y]} against {nice[x].lower()} (sample of up to 4,000 bookings)"
        show(style(fig, title, 460))

    # -------------------------------------------------------------- risk lookup
    elif tool == "Risk lookup":
        st.markdown('<div class="section-title">How often do bookings like this one get cancelled?</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        hotel_v = c1.selectbox("Hotel", sorted(df["hotel"].unique()))
        dep_v = c2.selectbox("Deposit type", sorted(df["deposit_type"].unique()))
        seg_v = c3.selectbox("Market segment", sorted(df["market_segment"].unique()), index=0)
        c4, c5, c6 = st.columns(3)
        cust_v = c4.selectbox("Customer type", sorted(df["customer_type"].unique()))
        lead_v = c5.selectbox("Lead time", ["0-7", "8-30", "31-90", "91-180", "181-365", "366+"], index=2)
        rep_v = c6.selectbox("Guest", ["First-time guest", "Repeat guest"])
        bins_all = pd.cut(df["lead_time"], bins=[-1, 7, 30, 90, 180, 365, 10000],
                          labels=["0-7", "8-30", "31-90", "91-180", "181-365", "366+"])
        hit = df[(df["hotel"] == hotel_v) & (df["deposit_type"] == dep_v) & (df["market_segment"] == seg_v)
                 & (df["customer_type"] == cust_v) & (bins_all == lead_v)
                 & (df["is_repeated_guest"] == int(rep_v == "Repeat guest"))]
        base = df["is_cancelled"].mean() * 100
        if hit.empty:
            st.warning("No past bookings match this exact combination. Try changing one choice.")
        else:
            rate = hit["is_cancelled"].mean() * 100
            gauge = go.Figure(go.Indicator(
                mode="gauge+number+delta", value=rate, number={"suffix": "%", "valueformat": ".1f"},
                delta={"reference": base, "suffix": " pts vs all bookings", "valueformat": ".1f",
                       "increasing": {"color": CORAL}, "decreasing": {"color": TEAL}},
                gauge={"axis": {"range": [0, 100]}, "bar": {"color": NAVY},
                       "steps": [{"range": [0, 20], "color": "#D8F0EC"},
                                 {"range": [20, 50], "color": "#FBEFC9"},
                                 {"range": [50, 100], "color": "#F9D9CF"}]}))
            gauge.update_layout(height=320, margin=dict(l=30, r=30, t=40, b=10),
                                paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#334155"))
            show(gauge)
            st.markdown(f"**{len(hit):,}** past bookings match this combination, and **{hit['is_cancelled'].sum():,}** were cancelled.")
            if len(hit) < 30:
                st.warning("Fewer than 30 bookings match, so treat this number with caution.")
        st.caption("This is a lookup of past bookings with the same details, not a prediction model. "
                   "It uses the whole dataset, not the sidebar filters.")

    # ----------------------------------------------------------- compare groups
    elif tool == "Compare groups":
        c1, c2, c3 = st.columns(3)
        col = c1.selectbox("Compare by", ["hotel", "market_segment", "customer_type", "deposit_type",
                                          "meal", "arrival_month", "country"])
        values = [str(v) for v in f[col].dropna().unique()]
        values = sorted(values, key=lambda v: MONTHS.index(v) if col == "arrival_month" else v)
        if len(values) < 2:
            st.info("The current filters leave fewer than two groups to compare.")
        else:
            va = c2.selectbox("Group A", values, index=0)
            vb = c3.selectbox("Group B", values, index=1)
            rows = {}
            for name, val in (("A: " + va, va), ("B: " + vb, vb)):
                s = f[f[col].astype(str) == val]
                rows[name] = {"Bookings": len(s), "Cancellation rate (%)": s["is_cancelled"].mean() * 100,
                              "Average daily rate": s["avg_daily_rate"].mean(),
                              "Average lead time (days)": s["lead_time"].mean(),
                              "Average stay (nights)": s["total_nights"].mean()}
            comp = pd.DataFrame(rows)
            st.dataframe(comp.style.format("{:,.1f}"))
            metric = st.radio("Chart", list(comp.index[1:]), horizontal=True)
            plot = comp.loc[[metric]].T.reset_index()
            plot.columns = ["Group", "Value"]
            fig = px.bar(plot, x="Group", y="Value", color="Group", text=plot["Value"].round(1),
                         color_discrete_sequence=[NAVY, CORAL])
            fig.update_traces(textposition="outside")
            fig.update_layout(showlegend=False)
            show(style(fig, metric, 360))

    # ------------------------------------------------------------ animated view
    elif tool == "Animated view":
        st.markdown('<div class="section-title">Cancellation rate by market segment, month by month</div>', unsafe_allow_html=True)
        st.caption("Press Play under the chart, or drag the slider to jump to a month.")
        g = f.groupby(["arrival_month", "market_segment"], observed=True)["is_cancelled"].agg(["mean", "count"]).reset_index()
        g = g[g["count"] >= 20]
        g["rate"] = g["mean"] * 100
        g["arrival_month"] = g["arrival_month"].astype(str)
        if g.empty:
            st.info("Not enough bookings per month and segment under the current filters.")
        else:
            fig = px.bar(g, x="market_segment", y="rate", color="market_segment", animation_frame="arrival_month",
                         category_orders=MONTH_ORDER, range_y=[0, 100], color_discrete_sequence=PALETTE,
                         labels={"market_segment": "Market segment", "rate": "Cancellation rate (%)"})
            fig.update_layout(showlegend=False)
            if fig.layout.updatemenus:
                fig.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = 900
            show(style(fig, "Cancellation rate by segment (segments with 20+ bookings that month)", 520))

    # ------------------------------------------------------------------ world map
    elif tool == "World map":
        c1, c2 = st.columns(2)
        metric = c1.selectbox("Show", ["Bookings", "Cancellation rate (%)", "Average daily rate"])
        min_n = c2.slider("Minimum bookings per country", 1, 500, 50)
        g = f.groupby("country", observed=True).agg(Bookings=("hotel", "size"),
                                                    cancel=("is_cancelled", "mean"),
                                                    rate=("avg_daily_rate", "mean")).reset_index()
        g["Cancellation rate (%)"] = g["cancel"] * 100
        g["Average daily rate"] = g["rate"]
        g = g[g["Bookings"] >= min_n]
        if g.empty:
            st.info("No country has enough bookings. Lower the minimum.")
        else:
            fig = px.choropleth(g, locations="country", color=metric, hover_name="country",
                                hover_data={"Bookings": ":,", "Cancellation rate (%)": ":.1f", "country": False},
                                color_continuous_scale="Blues" if metric == "Bookings" else "Reds")
            fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth",
                            landcolor="#EEF2F7", bgcolor="rgba(0,0,0,0)")
            show(style(fig, f"{metric} by guest country", 520))
            st.caption("Countries use the codes in the dataset. A few non-standard codes cannot be drawn.")

    # -------------------------------------------------------------- quick answers
    else:
        def top(col, label, min_n=100, high=True):
            g = rate_by(col, min_n).sort_values("rate", ascending=not high)
            r = g.iloc[0]
            word = "highest" if high else "lowest"
            return (f"The {word} cancellation rate is **{r[col]}** at {r['rate']:.1f}% ({int(r['count']):,} bookings).",
                    g[[col, "rate", "count"]].rename(columns={col: label, "rate": "Cancellation rate (%)", "count": "Bookings"}))

        def months():
            m = f.groupby("arrival_month", observed=True).size().rename("Bookings").reset_index()
            return (f"**{m.loc[m['Bookings'].idxmax(), 'arrival_month']}** is the busiest month "
                    f"({m['Bookings'].max():,} bookings) and **{m.loc[m['Bookings'].idxmin(), 'arrival_month']}** the quietest "
                    f"({m['Bookings'].min():,}).", m)

        def lead():
            lt = f.groupby("status")["lead_time"].mean()
            tbl = lt.rename("Average lead time (days)").reset_index()
            return (f"Cancelled bookings were made {lt.get('Cancelled', float('nan')):.0f} days ahead on average, "
                    f"kept ones {lt.get('Kept', float('nan')):.0f} days ahead.", tbl)

        def price():
            h = f.groupby("hotel")["avg_daily_rate"].mean().rename("Average daily rate").reset_index()
            hi = h.loc[h["Average daily rate"].idxmax()]
            return f"**{hi['hotel']}** has the higher average daily rate ({hi['Average daily rate']:.2f}).", h

        def repeat():
            g = f.assign(Guest=f["is_repeated_guest"].map({0: "First-time", 1: "Repeat"})).groupby("Guest")["is_cancelled"].mean().mul(100).rename("Cancellation rate (%)").reset_index()
            return "Compare the two rates below.", g

        def countries():
            c = f["country"].value_counts().head(10).rename("Bookings").reset_index()
            c.columns = ["Country", "Bookings"]
            return f"**{c.iloc[0]['Country']}** sends the most guests ({c.iloc[0]['Bookings']:,} bookings).", c

        questions = {
            "Which market segment cancels the most?": lambda: top("market_segment", "Market segment"),
            "Which deposit type is the riskiest?": lambda: top("deposit_type", "Deposit type", 1),
            "Which customer type cancels the least?": lambda: top("customer_type", "Customer type", 100, False),
            "Which months are busiest and quietest?": months,
            "Do cancelled bookings book earlier?": lead,
            "Which hotel is more expensive?": price,
            "Do repeat guests cancel less?": repeat,
            "Where do guests come from?": countries,
        }
        q = st.selectbox("Pick a question", list(questions))
        sentence, table = questions[q]()
        st.markdown(sentence)
        st.dataframe(table.style.format(precision=1, thousands=","), hide_index=True)
        st.caption("Answers are calculated from the filtered data and update when you change the sidebar.")

with tab_data:
    st.markdown('<div class="section-title">Filtered data</div>', unsafe_allow_html=True)
    st.write(f"{len(f):,} rows and {f.shape[1] - 1} columns match the current filters.")
    st.dataframe(f.drop(columns="status").head(200))
    st.download_button("Download filtered data as CSV", f.drop(columns="status").to_csv(index=False).encode("utf-8"),
                       file_name="filtered_hotel_bookings.csv", mime="text/csv")

st.caption("Data: Hotel Booking Demand (Kaggle). Built with Streamlit, Pandas and Plotly for the Devixo Solutions AI/ML Internship, Task 01.")
