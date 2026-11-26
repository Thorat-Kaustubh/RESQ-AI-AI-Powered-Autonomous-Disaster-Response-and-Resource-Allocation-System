"""
algorithms/astar.py
-------------------
Purpose:
    A* Search Algorithm for computing optimal rescue dispatch routes on a disaster road network.
    Evaluates:
        f(n) = g(n) + h(n)
        where:
            g(n) = exact travel distance from start node to node n
            h(n) = admissible heuristic (straight-line distance to destination)
            f(n) = estimated total path cost through node n

    Handles dynamic road blockages and detects when emergency zones are isolated.
"""

import math
import heapq


def calculate_heuristic(node_a, node_b, node_coords):
    """
    Computes straight-line Euclidean distance (in km) between two nodes
    based on latitude and longitude coordinates.
    Since straight-line distance is always <= actual winding road distance,
    this heuristic is mathematically ADMISSIBLE (guarantees shortest path).
    """
    if node_a not in node_coords or node_b not in node_coords:
        return 0.0

    lat1, lon1 = node_coords[node_a]
    lat2, lon2 = node_coords[node_b]

    # Convert degree differences to approximate kilometers
    # 1 degree latitude ~ 111 km; 1 degree longitude ~ 111 * cos(lat) km
    d_lat = (lat1 - lat2) * 111.0
    mean_lat_rad = math.radians((lat1 + lat2) / 2.0)
    d_lon = (lon1 - lon2) * 111.0 * math.cos(mean_lat_rad)

    return math.sqrt(d_lat * d_lat + d_lon * d_lon)


def build_adjacency_list(road_network):
    """
    Builds an undirected adjacency list from the road network edges.
    Skips blocked road segments.
    """
    adj = {node: [] for node in road_network.get("nodes", {})}

    for edge in road_network.get("edges", []):
        u = edge["from"]
        v = edge["to"]
        dist = float(edge.get("distance", 1.0))
        is_blocked = edge.get("blocked", False)

        # Only traversable roads are added to the active search graph
        if not is_blocked:
            if u in adj:
                adj[u].append((v, dist))
            if v in adj:
                adj[v].append((u, dist))

    return adj


def astar_search(start_node, goal_node, road_network):
    """
    Executes A* search from start_node to goal_node.

    Returns:
        dict:
            - success (bool)
            - path (list of node names from start to goal)
            - total_distance (float in km)
            - visited_count (int)
            - explanation (str)
    """
    nodes = road_network.get("nodes", {})
    if start_node not in nodes:
        return {
            "success": False,
            "path": [],
            "total_distance": 0.0,
            "explanation": f"Start location '{start_node}' does not exist in road network."
        }
    if goal_node not in nodes:
        return {
            "success": False,
            "path": [],
            "total_distance": 0.0,
            "explanation": f"Destination '{goal_node}' does not exist in road network."
        }

    if start_node == goal_node:
        return {
            "success": True,
            "path": [start_node],
            "total_distance": 0.0,
            "explanation": f"Already at destination '{goal_node}'."
        }

    adj = build_adjacency_list(road_network)

    # Priority queue storing tuples: (f_score, counter, current_node)
    counter = 0
    open_heap = []
    h_start = calculate_heuristic(start_node, goal_node, nodes)
    heapq.heappush(open_heap, (h_start, counter, start_node))

    # Tracks lowest g_score (actual cost from start) seen so far
    g_score = {node: float("inf") for node in nodes}
    g_score[start_node] = 0.0

    # Tracks path reconstruction predecessors
    came_from = {}
    visited_nodes = set()

    while open_heap:
        current_f, _, current_node = heapq.heappop(open_heap)

        if current_node == goal_node:
            # Reconstruct path by walking backwards
            path = [goal_node]
            curr = goal_node
            while curr in came_from:
                curr = came_from[curr]
                path.append(curr)
            path.reverse()

            total_dist = round(g_score[goal_node], 2)
            route_str = " -> ".join(path)
            return {
                "success": True,
                "path": path,
                "total_distance": total_dist,
                "visited_count": len(visited_nodes),
                "explanation": f"Optimal route found: {route_str} (Distance: {total_dist} km)."
            }

        visited_nodes.add(current_node)

        # Explore all traversable neighbors
        for neighbor, edge_dist in adj.get(current_node, []):
            tentative_g = g_score[current_node] + edge_dist

            if tentative_g < g_score[neighbor]:
                came_from[neighbor] = current_node
                g_score[neighbor] = tentative_g
                h_neighbor = calculate_heuristic(neighbor, goal_node, nodes)
                f_neighbor = tentative_g + h_neighbor

                counter += 1
                heapq.heappush(open_heap, (f_neighbor, counter, neighbor))

    # If the queue empties and goal was never reached
    return {
        "success": False,
        "path": [],
        "total_distance": float("inf"),
        "visited_count": len(visited_nodes),
        "explanation": f"NO ROUTE AVAILABLE: All paths from '{start_node}' to '{goal_node}' are blocked by flood water."
    }


def find_routes_for_all_teams(allocations, road_network, default_start="Depot 1"):
    """
    Calculates A* routes for all teams based on their assigned destination zones.

    Parameters:
        allocations (list): List of dicts with 'team_id' and 'assigned_zone'
        road_network (dict): The road network nodes and edges
        default_start (str): Team starting depot

    Returns:
        dict: Mapping of team_id -> route search result
    """
    team_routes = {}
    for alloc in allocations:
        team_id = alloc["team_id"]
        destination = alloc["assigned_zone"]
        route_result = astar_search(default_start, destination, road_network)
        team_routes[team_id] = {
            "start": default_start,
            "destination": destination,
            **route_result
        }
    return team_routes
