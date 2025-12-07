# ==============================
# Netflix Dashboard - Streamlit (Enhanced)
# ==============================

import streamlit as st
import pandas as pd
from snowflake.snowpark import Session
import plotly.express as px

# -------------------------------
# 1️⃣ Snowflake Connection
# -------------------------------
connection_parameters = {
    "account": "tm63666.eu-central-1",
    "user": "VISHNUGERMANY2016",
    "password": "Vishnugermany@2016",
    "warehouse": "NETFLIX_WH",
    "database": "NETFLIX_EXAM",
    "schema": "PUBLIC"
}

session = Session.builder.configs(connection_parameters).create()

# Ensure warehouse is running
warehouse_info = session.sql("SHOW WAREHOUSES LIKE 'NETFLIX_WH'").collect()
if warehouse_info:
    warehouse_state = warehouse_info[0]['state']
    if warehouse_state == 'SUSPENDED':
        session.sql("ALTER WAREHOUSE NETFLIX_WH RESUME").collect()
        st.info("Warehouse NETFLIX_WH resumed.")
    else:
        st.info("Warehouse NETFLIX_WH is already running.")
else:
    st.error("Warehouse NETFLIX_WH not found.")

# -------------------------------
# 2️⃣ Load data
# -------------------------------
df = session.table("NETFLIX_CLEAN").to_pandas()
df['DATE_ADDED_DATE'] = pd.to_datetime(df['DATE_ADDED_DATE'], errors='coerce')
df['YEAR_ADDED'] = df['DATE_ADDED_DATE'].dt.year

# -------------------------------
# 3️⃣ Sidebar Filters
# -------------------------------
st.sidebar.header("Filter Options")
countries = st.sidebar.multiselect("Select Countries", df['COUNTRY'].dropna().unique(), default=df['COUNTRY'].dropna().unique())
types = st.sidebar.multiselect("Select Types", df['TYPE'].dropna().unique(), default=df['TYPE'].dropna().unique())
years = st.sidebar.multiselect("Select Years", sorted(df['YEAR_ADDED'].dropna().unique()), default=sorted(df['YEAR_ADDED'].dropna().unique()))
ratings = st.sidebar.multiselect("Select Ratings", df['RATING'].dropna().unique(), default=df['RATING'].dropna().unique())
title_search = st.sidebar.text_input("Search Title (keyword)")

# Apply filters
filtered_df = df[(df['COUNTRY'].isin(countries)) &
                 (df['TYPE'].isin(types)) &
                 (df['YEAR_ADDED'].isin(years)) &
                 (df['RATING'].isin(ratings))]

if title_search:
    filtered_df = filtered_df[filtered_df['TITLE'].str.contains(title_search, case=False, na=False)]

# -------------------------------
# 4️⃣ Dashboard Metrics
# -------------------------------
st.title("Netflix Dashboard")
st.markdown("### Key Metrics")
st.write(f"Total Titles: {len(filtered_df)}")
st.write(f"Movies: {len(filtered_df[filtered_df['TYPE']=='Movie'])}")
st.write(f"TV Shows: {len(filtered_df[filtered_df['TYPE']=='TV Show'])}")
st.write(f"Unique Countries: {filtered_df['COUNTRY'].nunique()}")
st.write(f"Unique Directors: {filtered_df['DIRECTOR'].nunique()}")

# -------------------------------
# 5️⃣ Charts
# -------------------------------
# Titles by Country
country_counts = filtered_df['COUNTRY'].value_counts().reset_index()
country_counts.columns = ['COUNTRY', 'COUNT']
fig1 = px.bar(country_counts.head(10), x='COUNTRY', y='COUNT', title="Top 10 Countries by Titles")
st.plotly_chart(fig1)

# Titles by Type
type_counts = filtered_df['TYPE'].value_counts().reset_index()
type_counts.columns = ['TYPE', 'COUNT']
fig2 = px.bar(type_counts, x='TYPE', y='COUNT', title="Titles by Type")
st.plotly_chart(fig2)

# Titles Added per Year
year_counts = filtered_df['YEAR_ADDED'].value_counts().sort_index().reset_index()
year_counts.columns = ['YEAR_ADDED', 'COUNT']
fig3 = px.line(year_counts, x='YEAR_ADDED', y='COUNT', title="Titles Added Per Year")
st.plotly_chart(fig3)

# Top 10 Directors
top_directors = filtered_df['DIRECTOR'].value_counts().head(10).reset_index()
top_directors.columns = ['DIRECTOR', 'COUNT']
fig4 = px.bar(top_directors, x='DIRECTOR', y='COUNT', title="Top 10 Directors")
st.plotly_chart(fig4)

# -------------------------------
# 6️⃣ Download Button
# -------------------------------
csv = filtered_df.to_csv(index=False)
st.download_button("Download Filtered Data", csv, file_name="netflix_filtered.csv")

# -------------------------------
# 7️⃣ Insights
# -------------------------------
st.markdown("### Insights")
if len(filtered_df) > 0:
    st.markdown(f"- Country with most titles: {filtered_df['COUNTRY'].mode()[0]}")
    st.markdown(f"- Most common type: {filtered_df['TYPE'].mode()[0]}")
    st.markdown(f"- Year with most titles added: {filtered_df['YEAR_ADDED'].mode()[0]}")
    if filtered_df['DIRECTOR'].dropna().any():
        st.markdown(f"- Director with most titles: {filtered_df['DIRECTOR'].mode()[0]}")
else:
    st.write("No data available for selected filters.")
