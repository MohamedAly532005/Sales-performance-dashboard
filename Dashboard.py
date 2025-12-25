import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

# ==============================
# PAGE CONFIG
# ==============================
st.set_page_config(
    page_title="Sales Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

# ==============================
# CUSTOM CSS (KPI CARDS)
# ==============================
st.markdown("""
<style>
.stMetric {
    background-color: #0f172a;
    padding: 18px;
    border-radius: 12px;
    box-shadow: 0 8px 20px rgba(0,0,0,0.35);
}
.stMetric label {
    color: #cbd5e1;
}
.stMetric div {
    color: white;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# ==============================
# LOAD DATA
# ==============================
@st.cache_data
def load_data():
    df = pd.read_excel("Data (1).xlsx")
    df["Date"] = pd.to_datetime(df["Date"])
    df["DayOfWeek"] = df["Date"].dt.day_name()
    return df

df = load_data()

# ==============================
# SIDEBAR FILTERS
# ==============================
# ==============================
# SIDEBAR FILTERS
# ==============================
st.sidebar.header("🔍 Filters")

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(df["Date"].min(), df["Date"].max()),
    min_value=df["Date"].min(),
    max_value=df["Date"].max()
)

channels = ["All"] + sorted(df["Channel"].dropna().unique().tolist())
selected_channel = st.sidebar.selectbox("Select Channel", channels)

customer_types = ["All"] + sorted(df["Customer Type"].dropna().unique().tolist())
selected_customer = st.sidebar.selectbox("Select Customer Type", customer_types)

times_of_day = ["All"] + sorted(df["Time of Day"].dropna().unique().tolist())
selected_time = st.sidebar.selectbox("Select Time of Day", times_of_day)



# ==============================
# APPLY FILTERS SAFELY
# ==============================
# ==============================
# APPLY FILTERS
# ==============================
filtered_df = df.copy()

if len(date_range) == 2:
    filtered_df = filtered_df[
        (filtered_df["Date"] >= pd.to_datetime(date_range[0])) &
        (filtered_df["Date"] <= pd.to_datetime(date_range[1]))
    ]

if selected_channel != "All":
    filtered_df = filtered_df[filtered_df["Channel"] == selected_channel]

if selected_customer != "All":
    filtered_df = filtered_df[filtered_df["Customer Type"] == selected_customer]

if selected_time != "All":
    filtered_df = filtered_df[filtered_df["Time of Day"] == selected_time]


# ==============================
# KPI CALCULATIONS (SAFE)
# ==============================
total_revenue = filtered_df["Revenue"].sum()
total_transactions = len(filtered_df)
avg_order_value = filtered_df["Average Order Size"].mean() if total_transactions > 0 else 0
total_conversions = filtered_df["Conversions"].sum()
conversion_rate = (filtered_df["Conversions"] > 0).mean() * 100 if total_transactions > 0 else 0
return_rate = (filtered_df["Conversions"] == 0).mean() * 100 if total_transactions > 0 else 0

# ==============================
# KPI DISPLAY
# ==============================
st.title("📊 Sales Performance Dashboard")
st.markdown("---")
st.header("📈 Key Performance Indicators")

c1, c2, c3, c4, c5, c6 = st.columns(6)

c1.metric("💰 Total Revenue", f"${total_revenue:,.2f}")
c2.metric("🛒 Transactions", f"{total_transactions:,}")
c3.metric("📦 Avg Order Value", f"${avg_order_value:,.2f}")
c4.metric("✅ Conversions", f"{int(total_conversions):,}")
c5.metric("📊 Conversion Rate", f"{conversion_rate:.1f}%")
c6.metric("↩️ Return Rate", f"{return_rate:.1f}%")

# ==============================
# REVENUE BY CHANNEL (BAR)
# ==============================
st.markdown("---")
st.subheader("💼 Revenue by Channel")

channel_revenue = (
    filtered_df
    .groupby("Channel", as_index=False)["Revenue"]
    .sum()
    .sort_values("Revenue")
)

if channel_revenue.empty:
    st.info("No data available for selected filters.")
else:
    fig1 = px.bar(
        channel_revenue,
        x="Revenue",
        y="Channel",
        orientation="h",
        color="Revenue",
        color_continuous_scale="Blues"
    )
    st.plotly_chart(fig1, use_container_width=True)

# ==============================
# REVENUE TREND OVER TIME (LINE)
# ==============================
st.markdown("---")
st.subheader("📅 Revenue Trend Over Time")

monthly_revenue = (
    filtered_df
    .groupby(filtered_df["Date"].dt.to_period("M"))["Revenue"]
    .sum()
    .reset_index()
)

if not monthly_revenue.empty:
    monthly_revenue["Date"] = monthly_revenue["Date"].dt.to_timestamp()

    fig2 = px.line(
        monthly_revenue,
        x="Date",
        y="Revenue",
        markers=True
    )
    st.plotly_chart(fig2, use_container_width=True)
else:
    st.info("No trend data available.")

# ==============================
# SALES REP EFFECTIVENESS
# ==============================
st.markdown("---")
st.header("👥 Sales Rep Effectiveness")

rep_performance = (
    filtered_df
    .groupby("Sales Rep", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Conversions=("Conversions", "sum"),
        Avg_Order_Size=("Average Order Size", "mean"),
        Transaction_Count=("Sales Rep", "count")
    )
)

rep_performance["Conversion Rate %"] = (
    (rep_performance["Conversions"] > 0).astype(int)
    / rep_performance["Transaction_Count"]
    * 100
)

rep_performance = rep_performance.sort_values("Revenue", ascending=False)

top_10_reps = rep_performance.head(10)

col1, col2 = st.columns(2)

# ------------------------------
# TOP 10 SALES REPS BY REVENUE
# ------------------------------
with col1:
    st.subheader("🏆 Top 10 Sales Reps by Revenue")

    if top_10_reps.empty:
        st.info("No sales rep data available.")
    else:
        fig_rep_rev = px.bar(
            top_10_reps,
            x="Revenue",
            y="Sales Rep",
            orientation="h",
            color="Revenue",
            color_continuous_scale="Greens"
        )
        st.plotly_chart(fig_rep_rev, use_container_width=True)

# ------------------------------
# CONVERSION RATE BY TOP 10 REPS
# ------------------------------
with col2:
    st.subheader("📈 Conversion Rate - Top 10 Reps")

    if top_10_reps.empty:
        st.info("No conversion data available.")
    else:
        fig_rep_conv = px.bar(
            top_10_reps,
            x="Conversion Rate %",
            y="Sales Rep",
            orientation="h",
            color="Conversion Rate %",
            color_continuous_scale="Oranges"
        )
        st.plotly_chart(fig_rep_conv, use_container_width=True)

# ------------------------------
# DETAILED SALES REP TABLE
# ------------------------------
st.subheader("📋 Detailed Sales Rep Performance")

rep_display = rep_performance.copy()
rep_display["Revenue"] = rep_display["Revenue"].map("${:,.2f}".format)
rep_display["Avg_Order_Size"] = rep_display["Avg_Order_Size"].map("${:,.2f}".format)
rep_display["Conversion Rate %"] = rep_display["Conversion Rate %"].map("{:.2f}%".format)

st.dataframe(rep_display, use_container_width=True, height=350)

# ==============================
# TIME & CHANNEL ANALYSIS
# ==============================
st.markdown("---")
st.header("⏰ Time & Channel Analysis")

col1, col2 = st.columns(2)

# ------------------------------
# PERFORMANCE BY TIME OF DAY
# ------------------------------
with col1:
    st.subheader("⏰ Performance by Time of Day")

    time_performance = (
        filtered_df
        .groupby("Time of Day", as_index=False)["Revenue"]
        .sum()
    )

    if time_performance.empty:
        st.info("No data available for Time of Day analysis.")
    else:
        fig_time = px.pie(
            time_performance,
            values="Revenue",
            names="Time of Day",
            hole=0.45,
            color_discrete_sequence=px.colors.sequential.RdBu
        )
        fig_time.update_traces(textinfo="percent+label")
        st.plotly_chart(fig_time, use_container_width=True)

# ------------------------------
# PERFORMANCE BY DAY OF WEEK
# ------------------------------
with col2:
    st.subheader("📅 Performance by Day of Week")

    day_order = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    day_performance = (
        filtered_df
        .groupby("DayOfWeek", as_index=False)["Revenue"]
        .sum()
    )

    day_performance["DayOfWeek"] = pd.Categorical(
        day_performance["DayOfWeek"],
        categories=day_order,
        ordered=True
    )

    day_performance = day_performance.sort_values("DayOfWeek")

    if day_performance.empty:
        st.info("No data available for Day of Week analysis.")
    else:
        fig_day = px.bar(
            day_performance,
            x="DayOfWeek",
            y="Revenue",
            color="Revenue",
            color_continuous_scale="Purples"
        )
        st.plotly_chart(fig_day, use_container_width=True)# ==============================
# RETURN RATE ANALYSIS
# ==============================
st.markdown("---")
st.header("↩️ Return Rate Analysis")

col1, col2 = st.columns(2)

# ------------------------------
# RETURN RATE BY CHANNEL
# ------------------------------
with col1:
    st.subheader("📉 Return Rate by Channel")

    return_by_channel = (
        filtered_df
        .groupby("Channel")
        .apply(lambda x: (x["Conversions"] == 0).mean() * 100)
        .reset_index(name="Return Rate %")
        .sort_values("Return Rate %", ascending=False)
    )

    if return_by_channel.empty:
        st.info("No return data available by channel.")
    else:
        fig_return_channel = px.bar(
            return_by_channel,
            x="Channel",
            y="Return Rate %",
            color="Return Rate %",
            color_continuous_scale="Reds"
        )
        fig_return_channel.update_layout(
            yaxis_title="Return Rate (%)",
            xaxis_title="Channel"
        )
        st.plotly_chart(fig_return_channel, use_container_width=True)

# ------------------------------
# RETURN RATE BY CUSTOMER TYPE
# ------------------------------
with col2:
    st.subheader("👤 Return Rate by Customer Type")

    return_by_customer = (
        filtered_df
        .groupby("Customer Type")
        .apply(lambda x: (x["Conversions"] == 0).mean() * 100)
        .reset_index(name="Return Rate %")
    )

    if return_by_customer.empty:
        st.info("No return data available by customer type.")
    else:
        fig_return_customer = px.bar(
            return_by_customer,
            x="Customer Type",
            y="Return Rate %",
            color="Return Rate %",
            color_continuous_scale="OrRd"
        )
        fig_return_customer.update_layout(
            yaxis_title="Return Rate (%)",
            xaxis_title="Customer Type"
        )
        st.plotly_chart(fig_return_customer, use_container_width=True)

# ==============================
# CUSTOMER ANALYSIS
# ==============================
st.markdown("---")
st.header("👥 Customer Analysis")

col1, col2 = st.columns(2)

# ------------------------------
# REVENUE BY CUSTOMER TYPE
# ------------------------------
with col1:
    st.subheader("💰 Revenue by Customer Type")

    customer_revenue = (
        filtered_df
        .groupby("Customer Type", as_index=False)["Revenue"]
        .sum()
    )

    if customer_revenue.empty:
        st.info("No customer revenue data available.")
    else:
        fig_customer_revenue = px.pie(
            customer_revenue,
            values="Revenue",
            names="Customer Type",
            hole=0.45,
            color_discrete_sequence=["#66c2a5", "#fc8d62"]
        )
        fig_customer_revenue.update_traces(textinfo="percent+label")
        st.plotly_chart(fig_customer_revenue, use_container_width=True)

# ------------------------------
# AVG ORDER SIZE BY CUSTOMER TYPE
# ------------------------------
with col2:
    st.subheader("📦 Avg Order Size by Customer Type")

    customer_avg_order = (
        filtered_df
        .groupby("Customer Type", as_index=False)["Average Order Size"]
        .mean()
    )

    if customer_avg_order.empty:
        st.info("No average order size data available.")
    else:
        fig_customer_avg = px.bar(
            customer_avg_order,
            x="Customer Type",
            y="Average Order Size",
            color="Average Order Size",
            color_continuous_scale="Teal"
        )
        fig_customer_avg.update_layout(
            yaxis_title="Avg Order Size ($)",
            xaxis_title="Customer Type"
        )
        st.plotly_chart(fig_customer_avg, use_container_width=True)


# ==============================
# ACTIONABLE INSIGHTS (SAFE)
# ==============================
st.markdown("---")
st.header("💡 Actionable Insights & Recommendations")

if channel_revenue.empty:
    best_channel = "N/A"
    best_channel_revenue = 0
else:
    best_channel = channel_revenue.iloc[-1]["Channel"]
    best_channel_revenue = channel_revenue.iloc[-1]["Revenue"]

st.info(f"""
**🎯 Channel Performance**

• Best Channel: **{best_channel}**  
• Revenue: **${best_channel_revenue:,.2f}**

**Recommendation:** Increase focus on this channel to maximize ROI.
""")

st.success(f"""
**📊 Overall Performance**

• Conversion Rate: **{conversion_rate:.1f}%**  
• Return Rate: **{return_rate:.1f}%**

**Recommendation:** Improve customer experience to reduce returns.
""")

# ==============================
# FOOTER
# ==============================
st.markdown("---")
st.caption("Sales Dashboard | Built with Streamlit & Plotly")

