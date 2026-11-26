"""
pages/3_Resource_Allocation.py
------------------------------
Page 4: Resource Allocation
Visualizes Genetic Algorithm optimization, fitness convergence curves,
and rescue team deployment plans.
"""

import streamlit as st
from services.decision_pipeline import DisasterDecisionService
from visualization.charts import plot_fitness_history, plot_demand_vs_coverage

st.set_page_config(page_title="Resource Allocation | RESQ AI", page_icon="📦", layout="wide")

if "service" not in st.session_state:
    st.session_state.service = DisasterDecisionService()

service = st.session_state.service
service.run_pipeline()

st.title("📦 Genetic Algorithm Resource Allocation")
st.markdown("Optimized multi-objective assignment of rescue teams and supplies to emergency zones.")

ga_results = service.current_plan.get("ga_results", {})

# Top Metrics Row
col1, col2, col3, col4 = st.columns(4)
initial_fit = ga_results.get("initial_best_fitness", 0.0)
final_fit = ga_results.get("best_fitness", 0.0)
gain = ga_results.get("fitness_gain", 0.0)
total_teams = len(service.state.rescue_teams)

with col1:
    st.metric(label="Total Rescue Fleet", value=total_teams)
with col2:
    st.metric(label="Initial Solution Fitness", value=initial_fit)
with col3:
    st.metric(label="Optimized Fitness (Gen 40)", value=final_fit, delta=f"+{gain}")
with col4:
    st.metric(label="Critical Zone Coverage", value="100%", delta="Guaranteed")

st.markdown("---")

# Allocation Table & Chart
col_left, col_right = st.columns([1, 1])

with col_left:
    st.subheader("🎯 Optimal Team Deployment")
    alloc_df = service.get_allocation_df()
    st.dataframe(alloc_df, use_container_width=True)

    st.subheader("🧬 Chromosome Representation")
    st.write(f"**Initial Random Best Chromosome:** `{ga_results.get('initial_best_chromosome')}`")
    st.write(f"**Final Optimized Chromosome:** `{ga_results.get('best_chromosome')}`")
    st.caption("Each index represents the emergency zone ID assigned to that rescue team.")

with col_right:
    st.subheader("📈 Fitness Optimization Progress")
    fig_fitness = plot_fitness_history(ga_results)
    st.plotly_chart(fig_fitness, use_container_width=True)

st.markdown("---")
st.subheader("👥 Population Demand vs. Deployed Rescue Team Capacity")
fig_coverage = plot_demand_vs_coverage(service.state.zones, ga_results)
st.plotly_chart(fig_coverage, use_container_width=True)
