import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Melbourne Housing EDA", layout="wide", page_icon="🏠")

@st.cache_data
def load_data():
    df = pd.read_csv('melbourne_eda.csv')
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    return df

df = load_data()

# Sidebar filters
st.sidebar.header("🔍 Filter Options")
suburbs = st.sidebar.multiselect("Select Suburb(s)", options=sorted(df['Suburb'].dropna().unique()), default=None)
types = st.sidebar.multiselect("Property Type", options=['h', 't', 'u'], default=['h', 't', 'u'])
rooms_range = st.sidebar.slider("Number of Rooms", int(df['Rooms'].min()), int(df['Rooms'].max()), (int(df['Rooms'].min()), int(df['Rooms'].max())))
price_min, price_max = int(df['Price'].min()), int(df['Price'].max())
price_range = st.sidebar.slider("Price Range (AUD)", price_min, price_max, (price_min, price_max), step=10000)

# Apply filters
filtered_df = df.copy()
if suburbs:
    filtered_df = filtered_df[filtered_df['Suburb'].isin(suburbs)]
if types:
    filtered_df = filtered_df[filtered_df['Type'].isin(types)]
filtered_df = filtered_df[
    (filtered_df['Rooms'] >= rooms_range[0]) & (filtered_df['Rooms'] <= rooms_range[1]) &
    (filtered_df['Price'] >= price_range[0]) & (filtered_df['Price'] <= price_range[1])
]

# Dashboard
st.title("🏠 Melbourne Housing Market - EDA Dashboard")
st.markdown("---")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Listings", f"{len(filtered_df):,}")
with col2:
    st.metric("Median Price", f"${filtered_df['Price'].median():,.0f}")
with col3:
    st.metric("Avg Rooms", f"{filtered_df['Rooms'].mean():.1f}")
with col4:
    st.metric("Avg Distance to CBD", f"{filtered_df['Distance'].mean():.1f} km")

st.markdown("---")
st.subheader("💰 Price Distribution")

col1, col2 = st.columns(2)
with col1:
    fig_type = px.box(filtered_df, x='Type', y='Price', color='Type', title="Price by Property Type")
    st.plotly_chart(fig_type, use_container_width=True)
with col2:
    fig_hist = px.histogram(filtered_df, x='Price', nbins=50, title="Price Distribution")
    st.plotly_chart(fig_hist, use_container_width=True)

st.subheader("🏘️ Top 20 Suburbs by Median Price")
top_suburbs = filtered_df.groupby('Suburb')['Price'].median().sort_values(ascending=False).head(20).reset_index()
fig_suburbs = px.bar(top_suburbs, x='Suburb', y='Price', labels={'Price': 'Median Price (AUD)'}, color='Price')
fig_suburbs.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_suburbs, use_container_width=True)

st.subheader("📊 Price vs Distance to CBD")
fig_dist = px.scatter(filtered_df.sample(min(1000, len(filtered_df))), x='Distance', y='Price', color='Type', opacity=0.6, title="Price vs Distance")
st.plotly_chart(fig_dist, use_container_width=True)
