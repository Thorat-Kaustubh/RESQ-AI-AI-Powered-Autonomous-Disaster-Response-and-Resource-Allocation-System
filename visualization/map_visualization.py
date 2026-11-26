"""
visualization/map_visualization.py
----------------------------------
Purpose:
    Renders an interactive Folium map showing:
    - Emergency zones (colored by fuzzy priority / severity)
    - Central relief depot
    - Road networks (normal vs. blocked)
    - Calculated A* rescue routes for active teams
"""

import folium


SEVERITY_COLORS = {
    "Critical": "#dc3545",  # Red
    "High": "#fd7e14",      # Orange
    "Moderate": "#ffc107",  # Yellow
    "Low": "#28a745"        # Green
}

TEAM_COLORS = {
    "Team 1": "#0d6efd",    # Blue
    "Team 2": "#6f42c1",    # Purple
    "Team 3": "#20c997"     # Teal
}


def create_disaster_map(state, current_plan=None):
    """
    Builds a Folium map visualizing zones, roads, blockages, and rescue routes.
    """
    nodes = state.road_network.get("nodes", {})
    edges = state.road_network.get("edges", [])
    zones = state.zones
    depots = state.depots

    # Center map on average coordinate
    if nodes:
        all_lats = [coords[0] for coords in nodes.values()]
        all_lons = [coords[1] for coords in nodes.values()]
        center_lat = sum(all_lats) / len(all_lats)
        center_lon = sum(all_lons) / len(all_lons)
    else:
        center_lat, center_lon = 13.06, 80.26

    m = folium.Map(location=[center_lat, center_lon], zoom_start=13, tiles="CartoDB positron")

    # 1. Draw Road Network (edges)
    for edge in edges:
        u = edge["from"]
        v = edge["to"]
        dist = edge.get("distance", 0.0)
        is_blocked = edge.get("blocked", False)

        if u in nodes and v in nodes:
            pt1 = nodes[u]
            pt2 = nodes[v]

            if is_blocked:
                folium.PolyLine(
                    locations=[pt1, pt2],
                    color="#dc3545",
                    weight=4,
                    opacity=0.9,
                    dash_array="6, 8",
                    tooltip=f"BLOCKED ROAD: {u} <-> {v} ({dist} km)"
                ).add_to(m)
            else:
                folium.PolyLine(
                    locations=[pt1, pt2],
                    color="#6c757d",
                    weight=2.5,
                    opacity=0.6,
                    tooltip=f"Road: {u} <-> {v} ({dist} km)"
                ).add_to(m)

    # 2. Draw Active A* Rescue Routes
    if current_plan and "team_routes" in current_plan:
        for team_id, route_info in current_plan["team_routes"].items():
            if route_info.get("success") and route_info.get("path"):
                path_nodes = route_info["path"]
                route_pts = [nodes[n] for n in path_nodes if n in nodes]
                color = TEAM_COLORS.get(team_id, "#000000")

                folium.PolyLine(
                    locations=route_pts,
                    color=color,
                    weight=5,
                    opacity=0.85,
                    tooltip=f"{team_id} Route -> {route_info['destination']} ({route_info['total_distance']} km)"
                ).add_to(m)

    # 3. Add Depots
    for depot_id, dinfo in depots.items():
        coords = [dinfo["lat"], dinfo["lon"]]
        supplies = dinfo.get("available_resources", {})
        popup_html = f"""
        <b>{dinfo.get('name', depot_id)}</b><br>
        Medical Kits: {supplies.get('medical_kits', 0)}<br>
        Food Packets: {supplies.get('food_packets', 0)}<br>
        Water Packets: {supplies.get('water_packets', 0)}
        """
        folium.Marker(
            location=coords,
            popup=popup_html,
            tooltip=f"Depot: {depot_id}",
            icon=folium.Icon(color="darkblue", icon="medkit", prefix="fa")
        ).add_to(m)

    # 4. Add Emergency Zones
    fuzzy_results = current_plan.get("fuzzy_results", {}) if current_plan else {}

    for zone_id, zinfo in zones.items():
        coords = [zinfo["lat"], zinfo["lon"]]
        fz_info = fuzzy_results.get(zone_id, {})
        category = fz_info.get("category", "Moderate")
        score = fz_info.get("priority_score", "N/A")
        color = SEVERITY_COLORS.get(category, "#ffc107")

        popup_html = f"""
        <b>{zinfo.get('name', zone_id)}</b><br>
        Priority: <b>{score} ({category})</b><br>
        Water Level: {zinfo.get('water_level', 0.0)}m<br>
        People Trapped: {zinfo.get('people_trapped', 0)}<br>
        Affected: {zinfo.get('people_affected', 0)}<br>
        Medical Cases: {zinfo.get('medical_emergencies', 0)}
        """
        folium.CircleMarker(
            location=coords,
            radius=12,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            popup=popup_html,
            tooltip=f"{zone_id} [{category} - Priority {score}]"
        ).add_to(m)

    # 5. Add Road Junctions
    for node_name, coords in nodes.items():
        if "Junction" in node_name:
            folium.CircleMarker(
                location=coords,
                radius=4,
                color="#343a40",
                fill=True,
                fill_color="#343a40",
                tooltip=node_name
            ).add_to(m)

    return m
