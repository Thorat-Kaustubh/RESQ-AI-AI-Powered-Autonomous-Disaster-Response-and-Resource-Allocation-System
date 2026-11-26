"""
evaluation/metrics.py
---------------------
Purpose:
    Computes rigorous, empirical performance metrics from live simulation data:
    - Average response time (minutes)
    - Resource and team utilization (%)
    - Population and trapped coverage (%)
    - Priority satisfaction rate (%)
    - Route efficiency ratio
    - Real algorithm execution runtimes (ms)
"""

import time
from algorithms.expert_system import evaluate_all_zones
from algorithms.fuzzy_logic import calculate_all_fuzzy_priorities
from algorithms.genetic_algorithm import run_genetic_algorithm
from algorithms.astar import find_routes_for_all_teams, calculate_heuristic


def compute_simulation_metrics(state, current_plan, average_speed_kmh=40.0):
    """
    Computes all standard performance metrics directly from the current simulation state
    and decision plan.
    """
    zones = state.zones
    rescue_teams = state.rescue_teams
    team_routes = current_plan.get("team_routes", {})
    ga_results = current_plan.get("ga_results", {})
    fuzzy_results = current_plan.get("fuzzy_results", {})

    # 1. Response Times (minutes at 40 km/h emergency transit)
    transit_times = []
    total_travel_distance = 0.0
    for team_id, rinfo in team_routes.items():
        if rinfo.get("success") and rinfo.get("total_distance", 0) > 0:
            dist = rinfo["total_distance"]
            total_travel_distance += dist
            time_mins = (dist / average_speed_kmh) * 60.0
            transit_times.append(time_mins)

    avg_response_time = round(sum(transit_times) / len(transit_times), 1) if transit_times else 0.0

    # 2. Team and Resource Utilization
    available_teams = [t for t in rescue_teams.values() if t.get("status") == "available"]
    num_available = len(available_teams)
    num_dispatched = len([t for t in ga_results.get("allocations", []) if t.get("assigned_zone")])
    team_utilization = round((num_dispatched / num_available) * 100.0, 1) if num_available > 0 else 0.0

    # 3. Population and Trapped Coverage
    total_trapped = sum(z.get("people_trapped", 0) for z in zones.values())
    total_affected = sum(z.get("people_affected", 0) for z in zones.values())

    covered_trapped = 0
    covered_affected = 0
    assigned_zones = set(t["assigned_zone"] for t in ga_results.get("allocations", []))

    for z_name in assigned_zones:
        if z_name in zones:
            covered_trapped += zones[z_name].get("people_trapped", 0)
            covered_affected += zones[z_name].get("people_affected", 0)

    trapped_coverage_pct = round((covered_trapped / total_trapped) * 100.0, 1) if total_trapped > 0 else 100.0
    affected_coverage_pct = round((covered_affected / total_affected) * 100.0, 1) if total_affected > 0 else 100.0

    # 4. Critical Priority Satisfaction
    critical_zones = [z for z, info in fuzzy_results.items() if info.get("category") == "Critical"]
    critical_covered = [z for z in critical_zones if z in assigned_zones]
    critical_satisfaction_pct = (
        round((len(critical_covered) / len(critical_zones)) * 100.0, 1)
        if critical_zones else 100.0
    )

    # 5. Route Efficiency (Ideal Euclidean vs. Actual Road Distance)
    efficiency_ratios = []
    nodes = state.road_network.get("nodes", {})
    for team_id, rinfo in team_routes.items():
        if rinfo.get("success") and rinfo.get("total_distance", 0) > 0:
            start_node = rinfo.get("start", "Depot 1")
            dest_node = rinfo.get("destination")
            ideal_dist = calculate_heuristic(start_node, dest_node, nodes)
            actual_dist = rinfo["total_distance"]
            if actual_dist > 0:
                efficiency_ratios.append(ideal_dist / actual_dist)

    avg_route_efficiency = (
        round((sum(efficiency_ratios) / len(efficiency_ratios)) * 100.0, 1)
        if efficiency_ratios else 100.0
    )

    return {
        "avg_response_time_minutes": avg_response_time,
        "total_travel_distance_km": round(total_travel_distance, 1),
        "team_utilization_pct": team_utilization,
        "trapped_coverage_pct": trapped_coverage_pct,
        "affected_coverage_pct": affected_coverage_pct,
        "critical_satisfaction_pct": critical_satisfaction_pct,
        "route_efficiency_pct": avg_route_efficiency,
        "num_dispatched_teams": num_dispatched,
        "num_active_zones": len(zones)
    }


def benchmark_algorithm_runtimes(state, default_depot="Depot 1"):
    """
    Measures empirical runtime execution speed (in milliseconds)
    for each individual algorithm module.
    """
    runtimes = {}

    # 1. Expert System
    t0 = time.perf_counter()
    evaluate_all_zones(state.zones)
    runtimes["expert_system_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)

    # 2. Fuzzy Logic
    t0 = time.perf_counter()
    fuzzy_res = calculate_all_fuzzy_priorities(state.zones)
    runtimes["fuzzy_logic_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)

    # 3. Genetic Algorithm
    priority_scores = {k: v["priority_score"] for k, v in fuzzy_res.items()}
    t0 = time.perf_counter()
    ga_res = run_genetic_algorithm(
        zones_dict=state.zones,
        teams_dict=state.rescue_teams,
        priority_scores=priority_scores,
        generations=30
    )
    runtimes["genetic_algorithm_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)

    # 4. A* Search
    t0 = time.perf_counter()
    find_routes_for_all_teams(ga_res["allocations"], state.road_network, default_depot)
    runtimes["astar_search_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)

    # Total Pipeline Execution Time
    runtimes["total_pipeline_ms"] = round(sum(runtimes.values()), 2)
    return runtimes
