"""
pages/2_AI_Analysis.py
----------------------
Page 3: AI-Based Priority Analysis
Displays Expert System triage alerts, Mamdani Fuzzy Logic priority scores,
and detailed explainable AI reasoning.
"""

import streamlit as st
from services.decision_pipeline import DisasterDecisionService
from visualization.charts import plot_priority_bar_chart

st.set_page_config(page_title="AI Priority Analysis | RESQ AI", page_icon="🧠", layout="wide")

if "service" not in st.session_state:
    st.session_state.service = DisasterDecisionService()

service = st.session_state.service
service.run_pipeline()

st.title("🧠 AI Priority Analysis & Explainable Triage")
st.markdown("Dual-model assessment combining **Rule-Based Expert System** and **Mamdani Fuzzy Logic**.")

tab1, tab2, tab3 = st.tabs(["📊 Fuzzy Priority Ranking", "📋 Expert System Alerts", "🔬 Explainable AI Reasoning"])

with tab1:
    st.subheader("Fuzzy Logic Priority Ranking (0–100 Scale)")
    fuzzy_df = service.get_fuzzy_ranking_df()

    col_chart, col_tbl = st.columns([1, 1])
    with col_chart:
        fig = plot_priority_bar_chart(fuzzy_df)
        st.plotly_chart(fig, use_container_width=True)
    with col_tbl:
        st.dataframe(fuzzy_df[["Rank", "Zone", "Priority Score (0-100)", "Category"]], use_container_width=True)

    st.info(
        "**Priority Categories:** "
        "🔴 **Critical (76–100)**: Catastrophic danger requiring immediate boat rescue. | "
        "🟠 **High (51–75)**: Serious flooding needing priority dispatch. | "
        "🟡 **Moderate (26–50)**: Secondary impact area. | "
        "🟢 **Low (0–25)**: Stable, localized monitoring."
    )

with tab2:
    st.subheader("Rule-Based Expert System Triage Summary")
    expert_df = service.get_expert_df()
    st.dataframe(expert_df, use_container_width=True)

with tab3:
    st.subheader("🔬 Deep-Dive: Why Did Each Location Receive Its Score?")
    zone_choice = st.selectbox("Select Zone to Inspect Reasoning:", list(service.state.zones.keys()))

    if zone_choice:
        zone_data = service.state.zones[zone_choice]
        fz_info = service.current_plan["fuzzy_results"][zone_choice]
        exp_info = service.current_plan["expert_results"][zone_choice]

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"### Fuzzy Score: **{fz_info['priority_score']}** ({fz_info['category']})")
            st.markdown("#### Activated Fuzzy Rules:")
            for rule_name, strength in fz_info["details"]["rule_activations"].items():
                if strength > 0.0:
                    st.write(f"- `{rule_name}`: **Firing Strength = {strength}**")

            st.markdown("#### Fuzzified Category Strengths (Pre-Centroid):")
            st.json(fz_info["details"]["category_strengths"])

        with c2:
            st.markdown(f"### Expert Alert: **{exp_info['severity_level']}**")
            st.markdown(f"**Primary Reasoning:** {exp_info['primary_reason']}")
            st.markdown("#### Domain Warnings:")
            if exp_info["warnings"]:
                for w in exp_info["warnings"]:
                    st.warning(f"⚠️ **[{w['type']}]** {w['message']}")
            else:
                st.success("No critical warnings triggered.")
