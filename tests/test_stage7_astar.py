"""
tests/test_stage7_astar.py
--------------------------
Verifies Stage 7: A* Search Algorithm and Road Blockage Rerouting
"""

import copy
from simulation.disaster_generator import load_scenario
from algorithms.astar import astar_search, find_routes_for_all_teams


def test_astar_direct_route():
    data = load_scenario()
    road_network = data["road_network"]

    res = astar_search("Depot 1", "Zone A", road_network)
    assert res["success"] is True
    assert res["path"] == ["Depot 1", "Zone A"]
    assert res["total_distance"] == 3.0


def test_astar_rerouting_around_blockage():
    data = load_scenario()
    road_network = copy.deepcopy(data["road_network"])

    # Block direct road Depot 1 <-> Zone A
    for edge in road_network["edges"]:
        if (edge["from"] == "Depot 1" and edge["to"] == "Zone A") or \
           (edge["from"] == "Zone A" and edge["to"] == "Depot 1"):
            edge["blocked"] = True

    # Search should now detour through Junction 1
    res = astar_search("Depot 1", "Zone A", road_network)
    assert res["success"] is True
    assert res["path"] == ["Depot 1", "Junction 1", "Zone A"]
    assert res["total_distance"] == 3.7  # 2.2 + 1.5 km


def test_astar_isolated_destination():
    data = load_scenario()
    road_network = copy.deepcopy(data["road_network"])

    # Block all incoming roads to Zone A (from Depot 1 and from Junction 1)
    for edge in road_network["edges"]:
        if edge["from"] == "Zone A" or edge["to"] == "Zone A":
            edge["blocked"] = True

    res = astar_search("Depot 1", "Zone A", road_network)
    assert res["success"] is False
    assert res["path"] == []
    assert "NO ROUTE AVAILABLE" in res["explanation"]


def test_find_routes_for_all_teams():
    data = load_scenario()
    road_network = data["road_network"]
    allocations = [
        {"team_id": "Team 1", "assigned_zone": "Zone A"},
        {"team_id": "Team 2", "assigned_zone": "Zone B"},
        {"team_id": "Team 3", "assigned_zone": "Zone C"}
    ]
    routes = find_routes_for_all_teams(allocations, road_network, "Depot 1")
    assert len(routes) == 3
    assert routes["Team 1"]["success"] is True
    assert routes["Team 2"]["success"] is True
    assert routes["Team 3"]["success"] is True
