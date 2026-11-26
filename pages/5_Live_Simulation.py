"""
pages/5_Live_Simulation.py
--------------------------
Page 6: Live Disaster Simulation
Interactive control cockpit allowing users to trigger dynamic events:
- Introduce a new emergency zone
- Block or unblock a road segment
- Toggle rescue team availability
- Trigger intelligent dynamic replanning
"""

import streamlit as st
from services.decision_pipeline import DisasterDecisionService
from simulation.disaster_generator import create_new_emergency_zone
from visualization.route_visualization import get_routes_summary_dataframe

st.set_page_config(page_title="Live Simulation | RESQ AI", page_icon="⚡", layout="wide")

if "service" not in st.session_state:
    st.session_state.service = DisasterDecisionService()

service = st.session_state.service
service.run_pipeline()

st.title("⚡ Live Disaster Simulation & Dynamic Replanning")
st.markdown("Inject real-time changes into the disaster environment and observe autonomous AI adaptation.")

# Event Notification Box
if service.last_event_log:
    st.info(
        f"**Latest Event:** `{service.last_event_log.get('event_type')}` | "
        f"**Triggered AI Models:** {', '.join(service.last_event_log.get('triggered_algorithms', []))}\n\n"
        f"**System Explanation:** {service.last_event_log.get('explanation')}"
    )

st.markdown("---")

col_left, col_right = st.columns(2)

# -------------------------------------------------------------
# CONTROL 1: INTRODUCE A NEW EMERGENCY ZONE
# -------------------------------------------------------------
with col_left:
    st.subheader("🚨 1. Introduce New Emergency Zone")
    with st.form("new_emergency_form"):
        new_name = st.text_input("Zone Name", value="Zone F (Flash Flood)")
        c1, c2 = st.columns(2)
        with c1:
            water = st.slider("Flood Water Level (m)", 0.5, 5.0, 4.0, 0.1)
            pop = st.number_input("People Affected", min_value=10, max_value=2000, value=350)
            trapped = st.number_input("People Trapped", min_value=0, max_value=500, value=65)
        with c2:
            damage = st.slider("Infrastructure Damage", 0.0, 1.0, 0.85, 0.05)
            access = st.slider("Accessibility Ratio", 0.0, 1.0, 0.20, 0.05)
            med_cases = st.number_input("Medical Emergencies", min_value=0, max_value=100, value=15)

        connect_junction = st.selectbox("Connect Road to Junction:", ["Junction 1", "Junction 2", "Junction 3"])
        submitted_zone = st.form_submit_button("⚡ Inject Emergency & Replan", use_container_width=True)

        if submitted_zone:
            new_zone_obj = create_new_emergency_zone(
                name=new_name,
                lat=13.0400,
                lon=80.2500,
                water_level=water,
                people_affected=pop,
                people_trapped=trapped,
                infrastructure_damage=damage,
                accessibility=access,
                medical_emergencies=med_cases
            )
            event_data = {
                "zone": new_zone_obj,
                "connect_to": connect_junction,
                "distance_km": 1.8
            }
            res = service.apply_event("NEW_EMERGENCY", event_data)
            st.success(f"Emergency '{new_name}' added. Full AI replanning completed!")
            st.rerun()

# -------------------------------------------------------------
# CONTROL 2: BLOCK OR RESTORE ROADS
# -------------------------------------------------------------
with col_right:
    st.subheader("🚧 2. Road Network Blockage Controls")

    edges = service.get_road_edges()
    edge_options = [f"{e['from']} <-> {e['to']} (Blocked: {e.get('blocked', False)})" for e in edges]
    chosen_edge_idx = st.selectbox("Select Road Edge to Modify:", range(len(edges)), format_func=lambda i: edge_options[i])

    chosen_edge = edges[chosen_edge_idx]
    u, v = chosen_edge["from"], chosen_edge["to"]
    is_blocked = chosen_edge.get("blocked", False)

    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        if st.button(f"🚫 Block Road ({u} ↔ {v})", disabled=is_blocked, use_container_width=True):
            service.apply_event("ROAD_BLOCKED", (u, v))
            st.warning(f"Road {u} <-> {v} is now BLOCKED. A* routes updated!")
            st.rerun()

    with btn_col2:
        if st.button(f"✅ Clear Road ({u} ↔ {v})", disabled=not is_blocked, use_container_width=True):
            service.apply_event("ROAD_RESTORED", (u, v))
            st.success(f"Road {u} <-> {v} RESTORED. A* routes updated!")
            st.rerun()

    st.markdown("---")
    st.subheader("🚒 3. Rescue Fleet Status Toggle")
    teams = list(service.state.rescue_teams.keys())
    selected_team = st.selectbox("Select Rescue Team:", teams)
    current_status = service.state.rescue_teams[selected_team].get("status", "available")
    new_status = st.radio("Team Status:", ["available", "busy", "unavailable"], horizontal=True, index=["available", "busy", "unavailable"].index(current_status))

    if st.button("Update Team Status", use_container_width=True):
        if new_status != current_status:
            service.apply_event("TEAM_STATUS", (selected_team, new_status))
            st.info(f"{selected_team} status set to {new_status}. Genetic Algorithm reallocated fleet!")
            st.rerun()

st.markdown("---")
st.subheader("📊 Current Replanned Routes")
current_routes_df = get_routes_summary_dataframe(service.get_team_routes())
st.dataframe(current_routes_df, use_container_width=True)
