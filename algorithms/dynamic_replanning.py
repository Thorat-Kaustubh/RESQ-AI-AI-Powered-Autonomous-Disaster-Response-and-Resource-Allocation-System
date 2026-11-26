"""
algorithms/dynamic_replanning.py
--------------------------------
Purpose:
    Dynamic Replanning Engine for disaster response.
    Monitors simulation events (new emergency, road blocked, road restored, team breakdown,
    severity escalation) and intelligently re-executes only the necessary AI algorithms
    (Expert System, Fuzzy Logic, Genetic Algorithm, A* Search) to keep the rescue response optimal.
"""

from algorithms.expert_system import evaluate_all_zones
from algorithms.fuzzy_logic import calculate_all_fuzzy_priorities
from algorithms.genetic_algorithm import run_genetic_algorithm
from algorithms.astar import find_routes_for_all_teams


def execute_full_pipeline(state, default_depot="Depot 1"):
    """
    Executes the complete end-to-end AI decision pipeline on the current simulation state:
    1. Expert System triage
    2. Fuzzy Logic continuous priority scoring
    3. Genetic Algorithm team allocation
    4. A* Search route planning
    """
    # 1. Expert System
    expert_results = evaluate_all_zones(state.zones)

    # 2. Fuzzy Logic Scoring
    fuzzy_results = calculate_all_fuzzy_priorities(state.zones)
    priority_scores = {k: v["priority_score"] for k, v in fuzzy_results.items()}

    # Filter only available teams for allocation
    available_teams = {
        tid: tinfo for tid, tinfo in state.rescue_teams.items()
        if tinfo.get("status", "available") == "available"
    }

    # 3. Genetic Algorithm
    ga_results = run_genetic_algorithm(
        zones_dict=state.zones,
        teams_dict=available_teams,
        priority_scores=priority_scores
    )

    # 4. A* Route Planning
    team_routes = find_routes_for_all_teams(
        allocations=ga_results.get("allocations", []),
        road_network=state.road_network,
        default_start=default_depot
    )

    return {
        "expert_results": expert_results,
        "fuzzy_results": fuzzy_results,
        "priority_scores": priority_scores,
        "ga_results": ga_results,
        "team_routes": team_routes,
        "pipeline_status": "Success"
    }


def handle_dynamic_event(
    state,
    event_type,
    event_data,
    previous_plan=None,
    default_depot="Depot 1"
):
    """
    Handles a dynamic event by mutating state and executing targeted replanning.

    Event Types:
    - "NEW_EMERGENCY": event_data is a zone dict + optional connection info
    - "ROAD_BLOCKED": event_data is (from_node, to_node)
    - "ROAD_RESTORED": event_data is (from_node, to_node)
    - "TEAM_STATUS": event_data is (team_id, new_status)
    - "SEVERITY_UPDATE": event_data is (zone_name, parameter_updates_dict)

    Returns:
        dict:
            - event_summary (str)
            - triggered_algorithms (list of str)
            - explanation (str)
            - updated_plan (dict)
    """
    triggered_algorithms = []
    explanation = ""

    # -------------------------------------------------------------
    # CASE 1: NEW EMERGENCY ZONE APPEARS
    # -------------------------------------------------------------
    if event_type == "NEW_EMERGENCY":
        zone_dict = event_data["zone"]
        connect_node = event_data.get("connect_to", "Junction 3")
        distance = event_data.get("distance_km", 2.0)

        state.add_emergency_zone(zone_dict, connect_to_node=connect_node, distance_km=distance)
        triggered_algorithms = ["Expert System", "Fuzzy Logic", "Genetic Algorithm", "A* Search"]
        explanation = (
            f"New emergency '{zone_dict['name']}' reported. Re-evaluating expert alerts, "
            f"calculating fuzzy priorities, reallocating rescue teams via Genetic Algorithm, "
            f"and routing vehicles with A*."
        )
        updated_plan = execute_full_pipeline(state, default_depot)

    # -------------------------------------------------------------
    # CASE 2: ROAD SEGMENT BLOCKED
    # -------------------------------------------------------------
    elif event_type == "ROAD_BLOCKED":
        from_node, to_node = event_data
        state.block_road(from_node, to_node)

        # Priorities and allocations do not change; only routes need recalculation
        triggered_algorithms = ["A* Search"]
        explanation = (
            f"Road {from_node} <-> {to_node} impassable due to flood debris. "
            f"Priorities and team assignments remain unchanged. "
            f"Re-executing A* Search to find detour routes."
        )

        allocations = previous_plan.get("ga_results", {}).get("allocations", []) if previous_plan else []
        new_routes = find_routes_for_all_teams(allocations, state.road_network, default_depot)

        updated_plan = previous_plan.copy() if previous_plan else {}
        updated_plan["team_routes"] = new_routes

    # -------------------------------------------------------------
    # CASE 3: ROAD RESTORED
    # -------------------------------------------------------------
    elif event_type == "ROAD_RESTORED":
        from_node, to_node = event_data
        state.unblock_road(from_node, to_node)

        triggered_algorithms = ["A* Search"]
        explanation = (
            f"Road {from_node} <-> {to_node} cleared and reopened. "
            f"Re-executing A* Search to take advantage of faster routes."
        )

        allocations = previous_plan.get("ga_results", {}).get("allocations", []) if previous_plan else []
        new_routes = find_routes_for_all_teams(allocations, state.road_network, default_depot)

        updated_plan = previous_plan.copy() if previous_plan else {}
        updated_plan["team_routes"] = new_routes

    # -------------------------------------------------------------
    # CASE 4: RESCUE TEAM BECOMES UNAVAILABLE / RESTORED
    # -------------------------------------------------------------
    elif event_type == "TEAM_STATUS":
        team_id, new_status = event_data
        state.set_team_status(team_id, new_status)

        # Team pool changed: must re-run GA and A*
        triggered_algorithms = ["Genetic Algorithm", "A* Search"]
        explanation = (
            f"{team_id} status changed to '{new_status}'. Available rescue fleet altered. "
            f"Re-running Genetic Algorithm to redistribute remaining teams across highest-priority zones."
        )
        updated_plan = execute_full_pipeline(state, default_depot)

    # -------------------------------------------------------------
    # CASE 5: EXISTING ZONE ESCALATION
    # -------------------------------------------------------------
    elif event_type == "SEVERITY_UPDATE":
        zone_name, updates = event_data
        if zone_name in state.zones:
            state.zones[zone_name].update(updates)

        triggered_algorithms = ["Expert System", "Fuzzy Logic", "Genetic Algorithm", "A* Search"]
        explanation = (
            f"Conditions in {zone_name} changed. Recalculating fuzzy priority "
            f"and re-optimizing resource allocation."
        )
        updated_plan = execute_full_pipeline(state, default_depot)

    else:
        triggered_algorithms = []
        explanation = f"Unknown event type '{event_type}'."
        updated_plan = previous_plan

    return {
        "event_type": event_type,
        "event_summary": f"Event processed: {event_type}",
        "triggered_algorithms": triggered_algorithms,
        "explanation": explanation,
        "updated_plan": updated_plan
    }
