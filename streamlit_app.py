
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(
    page_title="APL Logistics Margin Intelligence Dashboard",
    layout="wide"
)

# 1. Load Dataset
@st.cache_data
def load_data():
    df = pd.read_csv('APL_Logistics .csv', encoding='latin1')
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()

# Dashboard Header
st.title("‑‑‑ APL Logistics Margin Intelligence Dashboard ‑‑‑")
st.markdown("### Supporting Government and Corporate Stakeholders with Financial Transparency")

# 2. Sidebar Filter Controls
st.sidebar.header("Global Filter Panel")

selected_market = st.sidebar.multiselect(
    "Select Market",
    options=sorted(df['Market'].unique()),
    default=sorted(df['Market'].unique())
)

selected_segment = st.sidebar.multiselect(
    "Customer Segment",
    options=sorted(df['Customer Segment'].unique()),
    default=sorted(df['Customer Segment'].unique())
)

# Apply Global Sidebar Filters to a working dataframe copy
filtered_df = df[
    (df['Market'].isin(selected_market)) &
    (df['Customer Segment'].isin(selected_segment))
]

# Dashboard Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "‑ Revenue & Profit Overview ‑",
    "‑ Customer Value Dashboard ‑",
    "‑ Product & Category Performance ‑",
    "‑ Discount Impact Analyzer ‑"
])

# --- TAB 1: Revenue & Profit Overview ---
with tab1:
    st.subheader("Global Financial Overview & KPIs")
    total_revenue = filtered_df['Sales'].sum()
    total_profit = filtered_df['Order Profit Per Order'].sum()
    overall_margin = (total_profit / total_revenue * 100) if total_revenue != 0 else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Sales", f"${total_revenue:,.2f}")
    col2.metric("Total Profit", f"${total_profit:,.2f}")
    col3.metric("Profit Margin (%)", f"{overall_margin:.2f}%")

    # Regional and Market breakdown visualization
    st.subheader("Profitability across Regions & Markets")
    fig, ax = plt.subplots(1, 2, figsize=(14, 5))

    market_grp = filtered_df.groupby('Market')['Order Profit Per Order'].sum().reset_index()
    sns.barplot(data=market_grp, x='Market', y='Order Profit Per Order', ax=ax[0], palette='viridis')
    ax[0].set_title('Profit Contribution by Market')

    region_grp = filtered_df.groupby('Order Region')['Order Profit Per Order'].sum().reset_index().sort_values(by='Order Profit Per Order', ascending=False).head(5)
    sns.barplot(data=region_grp, y='Order Region', x='Order Profit Per Order', ax=ax[1], palette='rocket')
    ax[1].set_title('Top 5 Most Profitable Regions')

    plt.tight_layout()
    st.pyplot(fig)

# --- TAB 2: Customer Value Dashboard ---
with tab2:
    st.subheader("Customer Contribution Analytics")
    st.write("Identifying top positive value creators and loss-making accounts.")

    cust_df = filtered_df.groupby(['Customer Id', 'Customer Fname', 'Customer Lname']).agg(
        Total_Sales=('Sales', 'sum'),
        Total_Profit=('Order Profit Per Order', 'sum'),
        Order_Count=('Sales', 'count')
    ).reset_index()

    col_top, col_bot = st.columns(2)

    with col_top:
        st.markdown("#### Top 5 Most Profitable Customer Accounts")
        st.dataframe(cust_df.sort_values(by='Total_Profit', ascending=False).head(5), use_container_width=True)

    with col_bot:
        st.markdown("#### Top 5 Loss-Making Customer Accounts")
        st.dataframe(cust_df.sort_values(by='Total_Profit', ascending=True).head(5), use_container_width=True)

# --- TAB 3: Product & Category Performance ---
with tab3:
    st.subheader("Product-Level Profitability and Category Overviews")

    cat_df = filtered_df.groupby('Category Name').agg(
        Total_Sales=('Sales', 'sum'),
        Total_Profit=('Order Profit Per Order', 'sum')
    ).reset_index()
    cat_df['Profit Margin (%)'] = (cat_df['Total_Profit'] / cat_df['Total_Sales']) * 100

    st.markdown("#### Product Categories Performance Overview")
    st.dataframe(cat_df.sort_values(by='Total_Profit', ascending=False), use_container_width=True)

# --- TAB 4: Discount Impact Analyzer ---
with tab4:
    st.subheader("Interactive What-If Discount Diagnostics")

    discount_slider = st.slider(
        "Select Maximum Allowable Discount Rate (%)",
        min_value=0.0,
        max_value=1.0,
        value=0.25,
        step=0.05
    )

    # Simulating standard behavior versus capped discount model
    sim_df = filtered_df.copy()
    sim_df['Adjusted_Discount_Rate'] = sim_df['Order Item Discount Rate'].clip(upper=discount_slider)

    st.markdown(f"Simulating your profit optimization if discount rates were capped at **{discount_slider * 100:.0f}%**.")
    st.info("Note: Capping discount levels minimizes margin leakage on high-volume transactions.")
