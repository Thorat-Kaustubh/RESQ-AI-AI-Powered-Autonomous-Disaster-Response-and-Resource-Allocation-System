"""
app.py
------
RESQ AI: AI-Powered Autonomous Disaster Response and Resource Allocation System
Main Application Entry Point & Project Overview Dashboard
"""

import streamlit as st
from services.decision_pipeline import DisasterDecisionService

# Set page configuration
st.set_page_config(
    page_title="RESQ AI – Disaster Response System",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize global disaster decision service in session state
if "service" not in st.session_state:
    st.session_state.service = DisasterDecisionService()

service = st.session_state.service

# Top Header
st.title("🚨 RESQ AI")
st.subheader("Autonomous Disaster Response and Resource Allocation System")
st.markdown(
    "**An AI-driven decision support simulation for emergency disaster management, "
    "triage priority scoring, multi-team resource allocation, and dynamic rescue route navigation.**"
)
st.markdown("---")

# Quick Status Metrics
col1, col2, col3, col4 = st.columns(4)
num_zones = len(service.state.zones)
num_teams = len([t for t in service.state.rescue_teams.values() if t.get("status") == "available"])
depot_supplies = service.state.depots.get("Depot 1", {}).get("available_resources", {})
total_med = depot_supplies.get("medical_kits", 0)
total_food = depot_supplies.get("food_packets", 0)

with col1:
    st.metric(label="Active Emergency Zones", value=num_zones, delta="Monitored")
with col2:
    st.metric(label="Available Rescue Teams", value=num_teams, delta="Ready")
with col3:
    st.metric(label="Depot Medical Kits", value=total_med)
with col4:
    st.metric(label="Depot Food Rations", value=total_food)

st.markdown("### 📋 System Architecture & Workflow")
st.info(
    "RESQ AI integrates four core AI paradigms into a synchronized autonomous loop:\n"
    "1. **Rule-Based Expert System:** Immediate condition triage, hazard categorization, and operational warnings.\n"
    "2. **Mamdani Fuzzy Logic:** Continuous uncertainty-aware priority scoring (0–100) combining water level, population, damage, and accessibility.\n"
    "3. **Genetic Algorithm:** Multi-team constrained optimization allocating scarce emergency personnel to high-severity zones.\n"
    "4. **A* Search Algorithm:** Dynamic shortest-path routing avoiding flood waters and impassable road blockages.\n"
    "5. **Dynamic Replanning Engine:** Instant recalculation whenever new emergencies emerge or roads collapse."
)

st.markdown("---")

# Scenario Overview Section
st.subheader("🌊 Active Disaster Scenario: Urban Monsoon Flash Flood")
col_scen1, col_scen2 = st.columns([2, 1])

with col_scen1:
    st.markdown("""
    - **Disaster Type:** Coastal Urban Flood Emergency
    - **Affected District:** Coastal Metro Sector (Zones A through E)
    - **Dispatch Center:** Central Relief Depot 1
    - **Target Objectives:**
      - Identify and prioritize trapped populations in high-risk zones.
      - Ensure 100% rescue team dispatch to Critical danger areas.
      - Maintain safe overland transit routes despite inundated infrastructure.
    """)

with col_scen2:
    st.markdown("#### 🚀 Quick Actions")
    if st.button("🔄 Reset to Default Scenario", use_container_width=True):
        service.reset_simulation()
        st.success("Simulation state reset to baseline flood scenario!")
        st.rerun()

st.markdown("---")
st.caption("RESQ AI — Educational and Academic AI Simulation Framework | Developed with Python 3.11 & Streamlit")
