"""
tests/test_starter.py
---------------------
Unified Smoke Test for RESQ AI:
Tests end-to-end execution of:
1. Scenario Loading
2. Expert System Triage
3. Fuzzy Logic Prioritization
4. Genetic Algorithm Team Allocation
5. A* Search Navigation
6. Dynamic Replanning on Road Blockage and New Emergencies
7. Empirical Performance Metrics
"""

from services.decision_pipeline import DisasterDecisionService
from simulation.disaster_generator import create_new_emergency_zone
from evaluation.metrics import compute_simulation_metrics


def test_complete_resq_ai_system():
    # 1. Initialize Service & Baseline Pipeline
    service = DisasterDecisionService()
    assert service.current_plan is not None
    assert service.current_plan["pipeline_status"] == "Success"

    # 2. Check Priorities
    fuzzy_rankings = service.current_plan["fuzzy_results"]
    assert "Zone A" in fuzzy_rankings
    assert fuzzy_rankings["Zone A"]["category"] == "Critical"
    assert fuzzy_rankings["Zone E"]["category"] == "Low"

    # 3. Check Allocations
    allocations = service.current_plan["ga_results"]["allocations"]
    assert len(allocations) == 3
    assigned_zones = [a["assigned_zone"] for a in allocations]
    assert "Zone A" in assigned_zones
    assert "Zone B" in assigned_zones

    # 4. Check Routes
    routes = service.current_plan["team_routes"]
    assert len(routes) == 3
    assert all(r["success"] for r in routes.values())

    # 5. Test Dynamic Road Blockage Replanning
    replan_block = service.apply_event("ROAD_BLOCKED", ("Depot 1", "Zone A"))
    assert replan_block["triggered_algorithms"] == ["A* Search"]
    # Check that route was updated and detoured around the blockage
    new_team1_route = service.current_plan["team_routes"]["Team 1"]
    assert new_team1_route["success"] is True
    assert "Junction 1" in new_team1_route["path"]

    # 6. Test New Emergency Injection Replanning
    new_zone = create_new_emergency_zone(
        name="Zone Critical Demo",
        lat=13.0450,
        lon=80.2550,
        water_level=4.5,
        people_affected=400,
        people_trapped=70,
        infrastructure_damage=0.8,
        accessibility=0.2,
        medical_emergencies=20
    )
    replan_emergency = service.apply_event(
        "NEW_EMERGENCY",
        {"zone": new_zone, "connect_to": "Junction 2", "distance_km": 1.2}
    )
    assert "Genetic Algorithm" in replan_emergency["triggered_algorithms"]
    assert "Zone Critical Demo" in service.state.zones

    # 7. Check Performance Metrics
    metrics = compute_simulation_metrics(service.state, service.current_plan)
    assert metrics["team_utilization_pct"] == 100.0
    assert metrics["avg_response_time_minutes"] > 0.0
