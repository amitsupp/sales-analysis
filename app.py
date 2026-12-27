"""Sales dashboard. Run with:  python -m streamlit run app.py"""
import pandas as pd
import plotly.express as px
import streamlit as st

from db import BASE_DIR, get_engine, using_mysql

BLUE = "#257de0"

st.set_page_config(page_title="Sales Dashboard", page_icon="📊", layout="wide")


@st.cache_data(ttl=600)  # remember the result for 10 minutes instead of re-querying
def load_sales():
    query = (BASE_DIR / "sql" / "dashboard.sql").read_text(encoding="utf-8")
    sales = pd.read_sql(query, get_engine())
    sales["order_date"] = pd.to_datetime(sales["order_date"])
    # MySQL returns exact decimals; convert to normal numbers for charts
    sales[["revenue", "profit"]] = sales[["revenue", "profit"]].astype(float)
    return sales


def bar_chart(data, value, label, title, number_format):
    fig = px.bar(data, x=value, y=label, orientation="h", title=title, text_auto=number_format)
    fig.update_traces(
        marker_color=BLUE, marker_cornerradius=4, textposition="outside", cliponaxis=False,
        hovertemplate="%{y}: %{x:" + number_format + "}<extra></extra>",
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(title=None)
    fig.update_layout(bargap=0.4, margin=dict(r=70))
    return fig


st.title("📊 Sales Dashboard")
st.caption("Practice data, not a real company. Source: " + ("MySQL" if using_mysql() else "CSV files (demo mode)"))

sales = load_sales()

# ---------- Filters ----------
first_day, last_day = sales["order_date"].min().date(), sales["order_date"].max().date()
col1, col2, col3 = st.columns(3)
dates = col1.date_input("Date range", (first_day, last_day), min_value=first_day, max_value=last_day)
regions = col2.multiselect("Region", sorted(sales["region"].unique()), placeholder="All regions")
categories = col3.multiselect("Category", sorted(sales["category"].unique()), placeholder="All categories")

if len(dates) != 2:
    st.info("Pick an end date too.")
    st.stop()

view = sales[sales["order_date"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]
if regions:
    view = view[view["region"].isin(regions)]
if categories:
    view = view[view["category"].isin(categories)]
if view.empty:
    st.warning("No sales match these filters.")
    st.stop()

# ---------- Headline numbers ----------
revenue, profit, orders = view["revenue"].sum(), view["profit"].sum(), view["order_id"].nunique()
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Revenue", f"${revenue:,.0f}")
k2.metric("Profit", f"${profit:,.0f}")
k3.metric("Profit margin", f"{profit / revenue:.1%}")
k4.metric("Orders", f"{orders:,}")
k5.metric("Average order value", f"${revenue / orders:,.2f}")

# ---------- Charts ----------
monthly = view.groupby(view["order_date"].dt.to_period("M").dt.to_timestamp())["revenue"].sum().reset_index()
fig = px.line(monthly, x="order_date", y="revenue", title="Monthly revenue", markers=True)
fig.update_traces(line=dict(color=BLUE, width=2), marker_size=8,
                  hovertemplate="%{x|%b %Y}: $%{y:,.0f}<extra></extra>")
fig.update_xaxes(title=None, showgrid=False)
fig.update_yaxes(title=None, tickprefix="$", rangemode="tozero")
st.plotly_chart(fig, width="stretch")

left, right = st.columns(2)
by_category = view.groupby("category")[["revenue", "profit"]].sum()
by_category["margin"] = by_category["profit"] / by_category["revenue"]
left.plotly_chart(
    bar_chart(by_category.sort_values("margin").reset_index(), "margin", "category",
              "Profit margin by category", ".1%"),
    width="stretch",
)
by_region = view.groupby("region")["revenue"].sum().sort_values().reset_index()
right.plotly_chart(
    bar_chart(by_region, "revenue", "region", "Revenue by region", "$,.0f"), width="stretch"
)

top_products = view.groupby("product_name")["revenue"].sum().nlargest(10).sort_values().reset_index()
st.plotly_chart(
    bar_chart(top_products, "revenue", "product_name", "Top 10 products by revenue", "$,.0f"),
    width="stretch",
)

with st.expander("See the data"):
    st.dataframe(view.sort_values("order_date", ascending=False), hide_index=True)
    st.download_button("Download as CSV", view.to_csv(index=False), "sales.csv", "text/csv")
