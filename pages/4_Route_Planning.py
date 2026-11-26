"""
pages/4_Route_Planning.py
-------------------------
Page 5: Rescue Route Planning
Displays A* Search navigation routes from Central Depot to emergency destinations,
with interactive controls to inspect paths and road blockages.
"""

import streamlit as st
from streamlit_folium import st_folium
from services.decision_pipeline import DisasterDecisionService
from visualization.map_visualization import create_disaster_map
from visualization.route_visualization import get_routes_summary_dataframe, get_blocked_roads_dataframe

st.set_page_config(page_title="Route Planning | RESQ AI", page_icon="🛣️", layout="wide")

if "service" not in st.session_state:
    st.session_state.service = DisasterDecisionService()

service = st.session_state.service
service.run_pipeline()

st.title("🛣️ A* Rescue Route Navigation")
st.markdown("Optimal shortest path routing using $f(n) = g(n) + h(n)$ across the road network.")

team_routes = service.get_team_routes()
routes_df = get_routes_summary_dataframe(team_routes)

st.subheader("📋 Active Team Transit Routes")
st.dataframe(routes_df, use_container_width=True)

st.markdown("---")

col_map, col_details = st.columns([1.5, 1])

with col_map:
    st.subheader("🗺️ Live Route Map")
    route_map = create_disaster_map(service.state, service.current_plan)
    st_folium(route_map, width="100%", height=450)

with col_details:
    st.subheader("🔍 Route Deep Dive")
    selected_team = st.selectbox("Inspect Route for Team:", list(team_routes.keys()))

    if selected_team:
        r_info = team_routes[selected_team]
        if r_info.get("success"):
            st.success(f"**Path Found:** {' ➔ '.join(r_info['path'])}")
            st.metric("Total Travel Distance", f"{r_info['total_distance']} km")
            st.write(f"**Nodes Explored:** {r_info.get('visited_count', 0)}")
            st.info(r_info.get("explanation", ""))
        else:
            st.error(f"**Route Status:** {r_info.get('explanation')}")

    st.subheader("🚫 Currently Blocked Roads")
    blocked_df = get_blocked_roads_dataframe(service.state.road_network)
    if not blocked_df.empty:
        st.dataframe(blocked_df, use_container_width=True)
    else:
        st.write("No roads currently blocked.")
