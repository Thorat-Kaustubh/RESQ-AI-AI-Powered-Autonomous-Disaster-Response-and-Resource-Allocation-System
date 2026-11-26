"""
pages/1_Emergency_Zones.py
--------------------------
Page 2: Emergency Monitoring
Displays the real-time list of disaster zones, water levels, damage, trapped people,
and an interactive Folium map visualization.
"""

import streamlit as st
from streamlit_folium import st_folium
from services.decision_pipeline import DisasterDecisionService
from visualization.map_visualization import create_disaster_map

st.set_page_config(page_title="Emergency Zones | RESQ AI", page_icon="📍", layout="wide")

if "service" not in st.session_state:
    st.session_state.service = DisasterDecisionService()

service = st.session_state.service

st.title("📍 Emergency Monitoring & Disaster Map")
st.markdown("Real-time monitoring of flood-affected locations, water depth, and civilian vulnerability.")

# Display Key Zone Metrics
zones_df = service.get_zones_df()

col1, col2, col3, col4 = st.columns(4)
total_pop = zones_df["People Affected"].sum()
total_trapped = zones_df["People Trapped"].sum()
total_med_emerg = zones_df["Medical Emergencies"].sum()
max_water = zones_df["Water Level (m)"].max()

with col1:
    st.metric(label="Total Population Affected", value=f"{total_pop:,}")
with col2:
    st.metric(label="Civililians Trapped", value=f"{total_trapped:,}", delta="Urgent Rescue")
with col3:
    st.metric(label="Medical Emergencies", value=total_med_emerg)
with col4:
    st.metric(label="Peak Flood Height", value=f"{max_water:.1f} m")

st.markdown("---")

# Layout: Map on left/top, Table below
st.subheader("🗺️ Live Interactive Geospatial Disaster Map")
st.caption("🔴 Red = Critical Zone | 🟠 Orange = High Zone | 🟡 Yellow = Moderate | 🟢 Green = Low | 🏥 Blue = Depot")

disaster_map = create_disaster_map(service.state, service.current_plan)
st_folium(disaster_map, width="100%", height=480)

st.markdown("---")
st.subheader("📊 Detailed Emergency Zone Registry")
st.dataframe(zones_df, use_container_width=True)
