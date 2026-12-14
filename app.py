
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales Analytics Dashboard")
st.caption("Interactive Sales Performance Analysis")

# Load existing dataset
DATA_PATH = Path(__file__).parent / "data" / "sales_data.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    return df

df = load_data()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

regions = st.sidebar.multiselect(
    "Select Region",
    options=sorted(df["Region"].dropna().unique()),
    default=sorted(df["Region"].dropna().unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    options=sorted(df["Category"].dropna().unique()),
    default=sorted(df["Category"].dropna().unique())
)

min_date = df["Order_Date"].min().date()
max_date = df["Order_Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered_df = df[
        (df["Region"].isin(regions)) &
        (df["Category"].isin(categories)) &
        (df["Order_Date"].dt.date >= start_date) &
        (df["Order_Date"].dt.date <= end_date)
    ]
else:
    filtered_df = df.iloc[0:0]

if filtered_df.empty:
    st.warning("No sales records found for the selected filters.")
    st.stop()

# KPI calculations
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order_ID"].nunique()
average_sales = filtered_df["Sales"].mean()

st.subheader("Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Sales", f"₹{total_sales:,.0f}")
col2.metric("Total Profit", f"₹{total_profit:,.0f}")
col3.metric("Total Orders", f"{total_orders:,}")
col4.metric("Average Sales", f"₹{average_sales:,.0f}")

st.divider()

# Monthly sales trend
st.subheader("Monthly Sales Trend")

monthly_sales = (
    filtered_df.assign(
        Month=filtered_df["Order_Date"].dt.to_period("M")
    )
    .groupby("Month")["Sales"]
    .sum()
)

fig, ax = plt.subplots(figsize=(12, 4))
ax.plot(
    monthly_sales.index.astype(str),
    monthly_sales.values,
    marker="o"
)
ax.set_xlabel("Month")
ax.set_ylabel("Sales")
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.3)
fig.tight_layout()

st.pyplot(fig)
plt.close(fig)

# Product and region analysis
col1, col2 = st.columns(2)

with col1:
    st.subheader("Top 10 Products by Sales")

    product_sales = (
        filtered_df.groupby("Product")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .sort_values()
    )

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(product_sales.index, product_sales.values)
    ax.set_xlabel("Sales")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.subheader("Region-wise Sales")

    region_sales = (
        filtered_df.groupby("Region")["Sales"]
        .sum()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.bar(region_sales.index, region_sales.values)
    ax.set_ylabel("Sales")
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# Category analysis
st.subheader("Category-wise Profit")

category_profit = (
    filtered_df.groupby("Category")["Profit"]
    .sum()
    .sort_values(ascending=False)
)

fig, ax = plt.subplots(figsize=(10, 4))
ax.bar(category_profit.index, category_profit.values)
ax.set_ylabel("Profit")
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

# Raw data
with st.expander("View Sales Dataset"):
    st.dataframe(filtered_df, use_container_width=True)

# Download filtered data
csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Filtered Sales Data",
    data=csv,
    file_name="filtered_sales_data.csv",
    mime="text/csv"
)

st.success("Sales dashboard loaded successfully!")
