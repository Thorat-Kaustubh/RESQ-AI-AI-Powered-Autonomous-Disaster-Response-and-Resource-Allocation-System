"""
visualization/charts.py
-----------------------
Purpose:
    Generates clean Plotly charts for RESQ AI:
    - Genetic Algorithm fitness improvement across generations
    - Priority scores breakdown across affected zones
    - Resource demand vs. allocation comparison
    - Performance analytics charts
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def plot_fitness_history(ga_results):
    """
    Renders the Genetic Algorithm fitness convergence curve.
    """
    history = ga_results.get("fitness_history", {})
    best_vals = history.get("best", [])
    avg_vals = history.get("average", [])

    if not best_vals:
        return go.Figure()

    generations = list(range(1, len(best_vals) + 1))

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=generations,
        y=best_vals,
        mode="lines+markers",
        name="Best Solution Fitness",
        line=dict(color="#0d6efd", width=3)
    ))
    fig.add_trace(go.Scatter(
        x=generations,
        y=avg_vals,
        mode="lines",
        name="Population Average",
        line=dict(color="#6c757d", dash="dash", width=2)
    ))

    fig.update_layout(
        title="Genetic Algorithm Optimization Progress",
        xaxis_title="Generation",
        yaxis_title="Fitness Score (Reward - Penalty)",
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=40, r=40, t=50, b=40)
    )
    return fig


def plot_priority_bar_chart(fuzzy_ranking_df):
    """
    Renders a bar chart of disaster zones sorted by their AI priority scores.
    """
    if fuzzy_ranking_df.empty:
        return go.Figure()

    color_map = {
        "Critical": "#dc3545",
        "High": "#fd7e14",
        "Moderate": "#ffc107",
        "Low": "#28a745"
    }
    colors = [color_map.get(cat, "#0d6efd") for cat in fuzzy_ranking_df["Category"]]

    fig = go.Figure(go.Bar(
        x=fuzzy_ranking_df["Zone"],
        y=fuzzy_ranking_df["Priority Score (0-100)"],
        text=fuzzy_ranking_df["Priority Score (0-100)"].astype(str) + " (" + fuzzy_ranking_df["Category"] + ")",
        textposition="outside",
        marker_color=colors
    ))

    fig.update_layout(
        title="Emergency Priority Scores (Fuzzy Inference)",
        xaxis_title="Disaster Zone",
        yaxis_title="Priority Score (0–100)",
        yaxis_range=[0, 110],
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40)
    )
    return fig


def plot_demand_vs_coverage(zones_dict, ga_results):
    """
    Plots affected population vs. assigned rescue team capacity per zone.
    """
    zone_names = list(zones_dict.keys())
    affected = [zones_dict[z].get("people_affected", 0) for z in zone_names]
    trapped = [zones_dict[z].get("people_trapped", 0) for z in zone_names]

    # Calculate allocated capacity (100 people per team)
    zone_team_map = ga_results.get("zone_team_map", {})
    capacity = [len(zone_team_map.get(z, [])) * 100 for z in zone_names]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Affected People",
        x=zone_names,
        y=affected,
        marker_color="#6c757d"
    ))
    fig.add_trace(go.Bar(
        name="Trapped People",
        x=zone_names,
        y=trapped,
        marker_color="#dc3545"
    ))
    fig.add_trace(go.Bar(
        name="Rescue Team Capacity Dispatched",
        x=zone_names,
        y=capacity,
        marker_color="#0d6efd"
    ))

    fig.update_layout(
        barmode="group",
        title="Population Impact vs. Dispatched Team Capacity",
        xaxis_title="Disaster Zone",
        yaxis_title="Number of People",
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40)
    )
    return fig
