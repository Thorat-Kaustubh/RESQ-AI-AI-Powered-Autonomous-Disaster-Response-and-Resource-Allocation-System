"""
visualization/route_visualization.py
------------------------------------
Purpose:
    Provides formatted summaries and step-by-step breakdowns
    of computed A* rescue routes and road blockage alerts.
"""

import pandas as pd


def get_routes_summary_dataframe(team_routes):
    """
    Formats the active team routes into a clean Pandas DataFrame.
    """
    rows = []
    for team_id, info in team_routes.items():
        if info.get("success"):
            path_str = " ➔ ".join(info.get("path", []))
            rows.append({
                "Rescue Team": team_id,
                "Start Location": info.get("start", "Depot 1"),
                "Destination": info.get("destination", "Unknown"),
                "Optimal Path": path_str,
                "Total Distance (km)": info.get("total_distance", 0.0),
                "Status": "ROUTE READY"
            })
        else:
            rows.append({
                "Rescue Team": team_id,
                "Start Location": info.get("start", "Depot 1"),
                "Destination": info.get("destination", "Unknown"),
                "Optimal Path": "NONE (BLOCKED)",
                "Total Distance (km)": "N/A",
                "Status": "ISOLATED"
            })

    return pd.DataFrame(rows)


def get_blocked_roads_dataframe(road_network):
    """
    Extracts all currently blocked road segments into a table.
    """
    rows = []
    for edge in road_network.get("edges", []):
        if edge.get("blocked", False):
            rows.append({
                "From": edge["from"],
                "To": edge["to"],
                "Distance (km)": edge["distance"],
                "Status": "BLOCKED"
            })
    return pd.DataFrame(rows)
