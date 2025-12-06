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

# ========== SIDEBAR ==========
st.sidebar.header("🔍 Filter Options")
suburbs = st.sidebar.multiselect("Select Suburb(s)", options=sorted(df['Suburb'].dropna().unique()), default=None)
types = st.sidebar.multiselect("Property Type", options=['h', 't', 'u'], default=['h', 't', 'u'], 
                                format_func=lambda x: {'h': 'House', 't': 'Townhouse', 'u': 'Unit'}[x])
rooms_range = st.sidebar.slider("Number of Rooms", int(df['Rooms'].min()), int(df['Rooms'].max()), 
                                 (int(df['Rooms'].min()), int(df['Rooms'].max())))
price_min, price_max = int(df['Price'].min()), int(df['Price'].max())
price_range = st.sidebar.slider("Price Range (AUD)", price_min, price_max, (price_min, price_max), step=10000)
distance_range = st.sidebar.slider("Distance to CBD (km)", float(df['Distance'].min()), float(df['Distance'].max()), 
                                    (float(df['Distance'].min()), float(df['Distance'].max())))

# Apply filters
filtered_df = df.copy()
if suburbs:
    filtered_df = filtered_df[filtered_df['Suburb'].isin(suburbs)]
if types:
    filtered_df = filtered_df[filtered_df['Type'].isin(types)]
filtered_df = filtered_df[
    (filtered_df['Rooms'] >= rooms_range[0]) & (filtered_df['Rooms'] <= rooms_range[1]) &
    (filtered_df['Price'] >= price_range[0]) & (filtered_df['Price'] <= price_range[1]) &
    (filtered_df['Distance'] >= distance_range[0]) & (filtered_df['Distance'] <= distance_range[1])
]

# ========== MAIN ==========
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
    st.metric("Avg Distance", f"{filtered_df['Distance'].mean():.1f} km")

st.markdown("---")
st.subheader("💰 Price Distribution")

col1, col2 = st.columns(2)
with col1:
    fig_type = px.box(filtered_df, x='Type', y='Price', color='Type', title="Price by Property Type")
    fig_type.update_layout(showlegend=False)
    st.plotly_chart(fig_type, use_container_width=True)
with col2:
    fig_hist = px.histogram(filtered_df, x='Price', nbins=50, title="Price Distribution")
    st.plotly_chart(fig_hist, use_container_width=True)

st.markdown("---")

# ========== CONDITIONAL SUBURB SECTION ==========
if not suburbs:
    st.subheader("🏘️ Top 20 Suburbs by Median Price")
    top_suburbs = filtered_df.groupby('Suburb')['Price'].median().sort_values(ascending=False).head(20).reset_index()
    fig = px.bar(top_suburbs, x='Suburb', y='Price', color='Price', color_continuous_scale='Blues')
    fig.update_layout(xaxis_tickangle=-45, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.subheader(f"📍 Selected Suburb Analysis: {', '.join(suburbs)}")
    
    col1, col2 = st.columns(2)
    with col1:
        fig_rooms = px.box(filtered_df, x='Rooms', y='Price', color='Suburb' if len(suburbs) > 1 else None, 
                           title="Price by Number of Rooms")
        st.plotly_chart(fig_rooms, use_container_width=True)
    with col2:
        type_count = filtered_df.groupby(['Suburb', 'Type']).size().reset_index(name='Count')
        fig_type = px.bar(type_count, x='Suburb', y='Count', color='Type', barmode='group', 
                          title="Property Type Distribution")
        fig_type.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_type, use_container_width=True)
    
    if 'BuildingArea' in filtered_df.columns:
        building_filtered = filtered_df[(filtered_df['BuildingArea'] > 0) & (filtered_df['BuildingArea'] < 500)]
        if len(building_filtered) > 0:
            fig_building = px.scatter(building_filtered, x='BuildingArea', y='Price', 
                                       color='Suburb' if len(suburbs) > 1 else 'Type', 
                                       title="Price vs Building Area", opacity=0.6)
            st.plotly_chart(fig_building, use_container_width=True)

st.markdown("---")
st.subheader("📊 Key Relationships")

col1, col2 = st.columns(2)
with col1:
    fig_dist = px.scatter(filtered_df.sample(min(1000, len(filtered_df))), x='Distance', y='Price', 
                          color='Type', opacity=0.6, title="Price vs Distance to CBD")
    st.plotly_chart(fig_dist, use_container_width=True)
with col2:
    fig_rooms = px.box(filtered_df, x='Rooms', y='Price', title="Price by Number of Rooms")
    st.plotly_chart(fig_rooms, use_container_width=True)

st.markdown("---")
st.subheader("🗺️ Regional Analysis")
region_summary = filtered_df.groupby('Regionname').agg({'Price': 'median', 'Suburb': 'count'}).rename(
    columns={'Price': 'Median Price', 'Suburb': 'Count'}).sort_values('Median Price', ascending=False).reset_index()
fig_region = px.bar(region_summary, x='Regionname', y='Median Price', color='Median Price', 
                    color_continuous_scale='Viridis', title="Median Price by Region")
fig_region.update_layout(xaxis_tickangle=-45, showlegend=False)
st.plotly_chart(fig_region, use_container_width=True)

st.markdown("---")
st.caption("📈 Melbourne Housing Dataset | Built with Streamlit & Plotly")
