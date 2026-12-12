"""
APL Logistics - Profitability Dashboard (Streamlit entry point)
Run locally from the project folder:   streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components


st.set_page_config(page_title="APL Logistics | Profitability", page_icon="📊", layout="wide")

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "dashboard_data.csv.gz"
POWERBI_IMAGES = ROOT / "assets" / "powerbi"

# After you publish your Power BI report, paste its public link here (inside the quotes).
POWERBI_EMBED_URL = ""

BAND_ORDER = ["0%", "1-5%", "6-10%", "11-15%", "16-20%", "21-25%"]
GREEN, RED, BLUE, ORANGE = "#2e9e6b", "#e5534b", "#2f6fdb", "#f08c3a"

# ------------------------------------------------------------------ look and feel
st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem;}
    [data-testid="stMetric"] {
        background: #f3f6fb; border: 1px solid #e1e8f3; border-radius: 12px;
        padding: 14px 16px; box-shadow: 0 1px 2px rgba(16,24,40,.05);
    }
    [data-testid="stMetricLabel"] {font-size: 0.85rem; color: #5b6475;}
    h1 {font-weight: 700; letter-spacing: -0.5px;}
    </style>
    """,
    unsafe_allow_html=True,
)


def style(fig, height=380):
    """One consistent chart style for the whole dashboard."""
    fig.update_layout(template="plotly_white", height=height, showlegend=False,
                      margin=dict(l=10, r=10, t=55, b=10), title_font_size=16)
    return fig


# ------------------------------------------------------------------ data
@st.cache_data
def get_data() -> pd.DataFrame:
    """Read the file once; Streamlit reuses it on every click."""
    return pd.read_csv(DATA)


# ------------------------------------------------------------------ metrics
# Margin % = total profit / total net revenue (after discount). SUM first, then divide.
def summarize(data: pd.DataFrame, by) -> pd.DataFrame:
    """Group `data` by column(s) `by`; return sales, profit, margin and loss share."""
    g = data.groupby(by).agg(
        lines=("profit", "size"),
        sales=("sales", "sum"),
        net_revenue=("net_revenue", "sum"),
        profit=("profit", "sum"),
        loss_lines=("is_loss", "sum"),
    ).reset_index()
    g["margin_pct"] = g["profit"] / g["net_revenue"] * 100
    g["loss_share_pct"] = g["loss_lines"] / g["lines"] * 100
    return g


def loss_severity(data: pd.DataFrame) -> pd.DataFrame:
    """Loss dollars grouped by how deep each loss is (as % of the line's revenue)."""
    loss = data[data["is_loss"]].copy()
    if loss.empty:
        return pd.DataFrame(columns=["severity", "loss_dollars"])
    loss["severity"] = pd.cut(loss["order_item_profit_ratio"], [-3, -1, -0.5, -0.25, 0],
                              labels=["Worse than -100%", "-100% to -50%", "-50% to -25%", "-25% to 0%"])
    out = loss.groupby("severity", observed=True)["profit"].sum().abs().reset_index()
    out.columns = ["severity", "loss_dollars"]
    return out


def discount_cap_scenario(data: pd.DataFrame, cap: float) -> dict:
    """What-if: hand back any discount above `cap`.

    Assumes customers buy the same quantity and costs do not change,
    so this is an UPPER BOUND, not a forecast.
    """
    over = data["order_item_discount_rate"] > cap
    extra = (data.loc[over, "sales"] * (data.loc[over, "order_item_discount_rate"] - cap)).sum()
    total = data["profit"].sum()
    return {"lines": int(over.sum()), "extra_profit": extra,
            "uplift_pct": extra / total * 100 if total else 0.0}


if not DATA.exists():
    st.error(f"Data file not found: {DATA.name}. Upload dashboard_data.csv.gz to the same GitHub folder as app.py.")
    st.stop()

df = get_data()

# ------------------------------------------------------------------ sidebar filters
st.sidebar.title("Filters")


def pick(label: str, column: str):
    options = sorted(df[column].unique())
    return st.sidebar.multiselect(label, options, default=options)


segments = pick("Customer segment", "customer_segment")
markets = pick("Market", "market")
categories = pick("Category", "category_name")
disc_lo, disc_hi = st.sidebar.slider("Discount rate range (%)", 0, 25, (0, 25))
exclude_incomplete = st.sidebar.checkbox("Exclude cancelled / suspected-fraud lines", value=False)
st.sidebar.caption("Margin % = profit / net revenue (after discount). One row = one order line item.")

rate_pct = (df["order_item_discount_rate"] * 100).round()
mask = (
    df["customer_segment"].isin(segments)
    & df["market"].isin(markets)
    & df["category_name"].isin(categories)
    & rate_pct.between(disc_lo, disc_hi)
)
if exclude_incomplete:
    mask &= ~df["is_incomplete"]
f = df[mask]

# ------------------------------------------------------------------ header and KPIs
st.title("📊 Customer, Product & Profitability Dashboard")
st.caption("APL Logistics | Which customers, products and markets create profit, and which destroy it?")

if f.empty:
    st.warning("No data matches these filters. Widen them in the sidebar.")
    st.stop()

sales, net_rev, profit = f["sales"].sum(), f["net_revenue"].sum(), f["profit"].sum()
gross_profit = f.loc[f["profit"] > 0, "profit"].sum()
gross_loss = f.loc[f["profit"] < 0, "profit"].sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Sales (before discount)", f"${sales:,.0f}")
k2.metric("Net revenue", f"${net_rev:,.0f}")
k3.metric("Profit", f"${profit:,.0f}")
k4.metric("Margin %", f"{profit / net_rev * 100:.1f}%")
k5.metric("Losing lines", f"{f['is_loss'].mean() * 100:.1f}%")

tab_over, tab_cust, tab_prod, tab_disc, tab_bi = st.tabs(
    ["Revenue & Profit", "Customer Value", "Product & Category", "Discount Impact", "Power BI"]
)

# ------------------------------------------------------------------ tab 1: overview
with tab_over:
    if gross_profit > 0:
        st.info(
            f"**Key insight:** losing lines cost **${-gross_loss:,.0f}**, which wipes out "
            f"**{-gross_loss / gross_profit * 100:.0f}%** of the ${gross_profit:,.0f} earned on profitable lines."
        )

    left, right = st.columns(2)
    by_market = summarize(f, "market").sort_values("profit", ascending=False)
    left.plotly_chart(style(px.bar(by_market, x="market", y="profit", title="Profit by market",
                                   color_discrete_sequence=[BLUE])))

    by_segment = summarize(f, "customer_segment")
    right.plotly_chart(style(px.bar(by_segment, x="customer_segment", y="margin_pct",
                                    title="Margin % by customer segment",
                                    color_discrete_sequence=[BLUE])))

    # How deep are the losses? (loss dollars by severity)
    sev = loss_severity(f)
    if not sev.empty:
        left2, right2 = st.columns(2)
        left2.plotly_chart(style(px.bar(sev, x="severity", y="loss_dollars",
                                        title="Loss dollars by severity of loss",
                                        color_discrete_sequence=[RED])))
        by_region = summarize(f, "order_region").sort_values("margin_pct")
        right2.plotly_chart(style(px.bar(by_region, x="margin_pct", y="order_region", orientation="h",
                                         title="Margin % by order region",
                                         color_discrete_sequence=[BLUE]), height=620))

# ------------------------------------------------------------------ tab 2: customers
with tab_cust:
    st.write("Customers are grouped by **customer id** because names are not unique.")
    min_lines = st.number_input("Minimum lines per customer", min_value=1, max_value=50, value=1)

    cust = f.groupby("customer_id").agg(
        customer_name=("customer_name", "first"),
        segment=("customer_segment", "first"),
        lines=("profit", "size"),
        sales=("sales", "sum"),
        profit=("profit", "sum"),
    ).reset_index()
    cust = cust[cust["lines"] >= min_lines]
    cust["label"] = cust["customer_name"] + " (#" + cust["customer_id"].astype(str) + ")"

    left, right = st.columns(2)
    top10 = cust.nlargest(10, "profit").sort_values("profit")
    bottom10 = cust.nsmallest(10, "profit").sort_values("profit", ascending=False)
    left.plotly_chart(style(px.bar(top10, x="profit", y="label", orientation="h",
                                   title="Top 10 customers by profit",
                                   color_discrete_sequence=[GREEN]), height=420))
    right.plotly_chart(style(px.bar(bottom10, x="profit", y="label", orientation="h",
                                    title="Bottom 10 customers by profit",
                                    color_discrete_sequence=[RED]), height=420))

    st.caption(f"{len(cust):,} customers shown; {(cust['profit'] < 0).sum():,} have negative total profit. "
               "Customers with few lines can look extreme by chance.")

# ------------------------------------------------------------------ tab 3: products
with tab_prod:
    min_prod_lines = st.number_input("Minimum lines per product or category (avoids small-sample noise)",
                                     min_value=1, max_value=1000, value=100)
    prod = summarize(f, "product_name")
    prod = prod[prod["lines"] >= min_prod_lines]

    if prod.empty:
        st.info("No products meet the minimum line count with these filters.")
    else:
        fig = px.scatter(prod, x="sales", y="margin_pct", size="lines", hover_name="product_name",
                         log_x=True, title="Products: sales vs margin % (bubble size = lines)",
                         color_discrete_sequence=[BLUE])
        fig.add_hline(y=profit / net_rev * 100, line_dash="dash", annotation_text="overall margin")
        st.plotly_chart(style(fig, height=450))

        cat = summarize(f, "category_name")
        cat = cat[cat["lines"] >= min_prod_lines].sort_values("margin_pct")
        st.plotly_chart(style(px.bar(cat, x="margin_pct", y="category_name", orientation="h",
                                     title="Margin % by category",
                                     color_discrete_sequence=[BLUE]), height=max(400, 24 * len(cat))))

        st.subheader("Lowest-margin products")
        st.dataframe(prod.sort_values("margin_pct").head(10)[["product_name", "lines", "sales", "profit", "margin_pct"]])

# ------------------------------------------------------------------ tab 4: discounts
with tab_disc:
    disc = summarize(f, "discount_band")
    disc["discount_band"] = pd.Categorical(disc["discount_band"], BAND_ORDER, ordered=True)
    disc = disc.sort_values("discount_band")

    left, right = st.columns(2)
    left.plotly_chart(style(px.bar(disc, x="discount_band", y="margin_pct",
                                   title="Margin % by discount band",
                                   color_discrete_sequence=[BLUE])))
    right.plotly_chart(style(px.line(disc, x="discount_band", y="loss_share_pct", markers=True,
                                     title="% of lines losing money, by discount band",
                                     color_discrete_sequence=[RED])))

    st.subheader("What-if: cap discounts")
    cap = st.slider("Cap discount rate at (%)", 0, 25, 10) / 100
    result = discount_cap_scenario(f, cap)

    m1, m2, m3 = st.columns(3)
    m1.metric("Lines affected", f"{result['lines']:,}")
    m2.metric("Extra profit (upper bound)", f"${result['extra_profit']:,.0f}")
    m3.metric("Profit change", f"{result['uplift_pct']:+.1f}%")
    st.caption("Assumptions: customers buy the same quantity at the lower discount and costs do not change. "
               "Real demand would likely fall, so treat this as a ceiling, not a forecast.")

# ------------------------------------------------------------------ tab 5: Power BI
with tab_bi:
    st.subheader("Power BI report")
    if POWERBI_EMBED_URL:
        st.link_button("Open the report in a new tab", POWERBI_EMBED_URL)
        components.html(
            f'<iframe title="Power BI report" width="100%" height="680" src="{POWERBI_EMBED_URL}" '
            'frameborder="0" allowFullScreen="true"></iframe>',
            height=700,
        )
    else:
        st.write("Screenshots of the Power BI report built from the same cleaned data.")
        images = sorted(POWERBI_IMAGES.glob("*.png")) if POWERBI_IMAGES.exists() else []
        if images:
            for img in images:
                st.image(str(img), caption=img.stem.replace("_", " "))
        else:
            st.info("Add PNG screenshots to assets/powerbi/ (or set POWERBI_EMBED_URL at the top of app.py).")
