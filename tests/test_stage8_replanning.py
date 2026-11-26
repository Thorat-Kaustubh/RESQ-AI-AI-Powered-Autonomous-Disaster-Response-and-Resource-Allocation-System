"""
tests/test_stage8_replanning.py
-------------------------------
Verifies Stage 8: Dynamic Replanning Engine
"""

from simulation.state import SimulationState
from simulation.disaster_generator import create_new_emergency_zone
from algorithms.dynamic_replanning import execute_full_pipeline, handle_dynamic_event


def test_full_pipeline_execution():
    state = SimulationState()
    plan = execute_full_pipeline(state)

    assert plan["pipeline_status"] == "Success"
    assert len(plan["expert_results"]) == 5
    assert len(plan["fuzzy_results"]) == 5
    assert len(plan["ga_results"]["allocations"]) == 3
    assert len(plan["team_routes"]) == 3


def test_road_blocked_event_triggers_only_astar():
    state = SimulationState()
    initial_plan = execute_full_pipeline(state)

    replan_result = handle_dynamic_event(
        state=state,
        event_type="ROAD_BLOCKED",
        event_data=("Depot 1", "Zone A"),
        previous_plan=initial_plan
    )

    assert replan_result["triggered_algorithms"] == ["A* Search"]
    # Verify that the road edge in state is actually blocked
    blocked_edges = [
        e for e in state.road_network["edges"]
        if (e["from"] == "Depot 1" and e["to"] == "Zone A") or (e["from"] == "Zone A" and e["to"] == "Depot 1")
    ]
    assert blocked_edges[0]["blocked"] is True


def test_new_emergency_event_triggers_full_replanning():
    state = SimulationState()
    initial_plan = execute_full_pipeline(state)

    new_zone = create_new_emergency_zone(
        name="Zone Critical X",
        lat=13.0400,
        lon=80.2500,
        water_level=4.8,
        people_affected=600,
        people_trapped=120,
        infrastructure_damage=0.9,
        accessibility=0.1,
        medical_emergencies=30
    )

    replan_result = handle_dynamic_event(
        state=state,
        event_type="NEW_EMERGENCY",
        event_data={"zone": new_zone, "connect_to": "Junction 3", "distance_km": 1.5},
        previous_plan=initial_plan
    )

    assert "Genetic Algorithm" in replan_result["triggered_algorithms"]
    assert "Fuzzy Logic" in replan_result["triggered_algorithms"]
    assert "Zone Critical X" in replan_result["updated_plan"]["fuzzy_results"]
    assert replan_result["updated_plan"]["fuzzy_results"]["Zone Critical X"]["category"] == "Critical"
