import streamlit as st
import pandas as pd
import sqlite3

# Page config
st.set_page_config(page_title="Food Delivery Analytics", layout="wide")

# Title
st.title("🍽️ Food Delivery Analytics Dashboard")
st.markdown("---")

# ---------- Load Data ----------
@st.cache_resource
def load_data():
    orders = pd.read_csv("orders.csv")
    users = pd.read_json("users.json")

    conn = sqlite3.connect(":memory:")
    with open("restaurants.sql", "r") as f:
        sql_script = f.read()
    conn.executescript(sql_script)

    restaurants = pd.read_sql("SELECT * FROM restaurants", conn)

    final_df = orders.merge(users, on="user_id", how="left") \
                     .merge(restaurants, on="restaurant_id", how="left")
    return final_df

try:
    final_df = load_data()

    # ---------- Sidebar Filters ----------
    st.sidebar.header("📋 Filters")

    city_filter = st.sidebar.multiselect(
        "Select City",
        options=final_df["city"].dropna().unique(),
        default=final_df["city"].dropna().unique()
    )

    membership_filter = st.sidebar.multiselect(
        "Select Membership",
        options=final_df["membership"].dropna().unique(),
        default=final_df["membership"].dropna().unique()
    )

    cuisine_filter = st.sidebar.multiselect(
        "Select Cuisine",
        options=final_df["cuisine"].dropna().unique(),
        default=final_df["cuisine"].dropna().unique()
    )

    filtered_df = final_df[
        (final_df["city"].isin(city_filter)) &
        (final_df["membership"].isin(membership_filter)) &
        (final_df["cuisine"].isin(cuisine_filter))
    ]

    # ---------- Key Metrics ----------
    st.subheader("📊 Key Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Orders", filtered_df.shape[0])

    with col2:
        st.metric("Distinct Users", filtered_df["user_id"].nunique())

    with col3:
        st.metric("Total Revenue", f"₹ {round(filtered_df['total_amount'].sum())}")

    with col4:
        gold_aov = round(
            filtered_df[filtered_df["membership"] == "Gold"]["total_amount"].mean(), 2
        )
        st.metric("Gold Avg Order Value", f"₹ {gold_aov}")

    st.markdown("---")

    # ---------- City-wise Revenue ----------
    st.subheader("🏙️ Revenue by City")
    city_revenue = filtered_df.groupby("city")["total_amount"].sum().sort_values(ascending=False)
    st.bar_chart(city_revenue)

    # ---------- Cuisine-wise Revenue ----------
    st.subheader("🍜 Revenue by Cuisine")
    cuisine_revenue = filtered_df.groupby("cuisine")["total_amount"].sum().sort_values(ascending=False)
    st.bar_chart(cuisine_revenue)

    # ---------- Rating Filter ----------
    st.subheader("⭐ High Rated Restaurant Orders")

    rating_threshold = st.slider(
        "Select minimum restaurant rating",
        min_value=3.0,
        max_value=5.0,
        value=4.5,
        step=0.1
    )

    high_rating_orders = filtered_df[filtered_df["rating"] >= rating_threshold]

    st.write(f"Orders with rating ≥ {rating_threshold}: **{high_rating_orders.shape[0]}**")
    st.dataframe(high_rating_orders, use_container_width=True)

    # ---------- Dataset Preview ----------
    st.markdown("---")
    st.subheader("📁 Final Merged Dataset")
    st.dataframe(filtered_df, use_container_width=True)

except Exception as e:
    st.error(f"❌ Error: {e}")
    st.info("Please check that all files are in the same folder as app.py")
