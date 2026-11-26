"""
tests/test_stage3_data.py
-------------------------
Verifies Stage 3:
1. Scenario loading from demo_flood.json
2. Conversion of zones to DataFrame
3. SimulationState operations (add emergency zone, block/unblock road, team status)
"""

from simulation.disaster_generator import (
    load_scenario,
    create_new_emergency_zone,
    get_zones_dataframe
)
from simulation.state import SimulationState


def test_load_default_scenario():
    data = load_scenario()
    assert data is not None
    assert "zones" in data
    assert len(data["zones"]) == 5
    assert "Zone A" in data["zones"]
    assert "depots" in data
    assert "rescue_teams" in data
    assert "road_network" in data


def test_zones_dataframe_conversion():
    data = load_scenario()
    df = get_zones_dataframe(data["zones"])
    assert len(df) == 5
    assert "Zone" in df.columns
    assert "Water Level (m)" in df.columns
    assert "People Affected" in df.columns


def test_simulation_state_modifications():
    state = SimulationState()
    assert len(state.zones) == 5

    # Test blocking road
    success_block = state.block_road("Depot 1", "Zone A")
    assert success_block is True

    # Check blocked edge
    blocked_edges = [
        e for e in state.road_network["edges"]
        if (e["from"] == "Depot 1" and e["to"] == "Zone A") or
           (e["from"] == "Zone A" and e["to"] == "Depot 1")
    ]
    assert len(blocked_edges) == 1
    assert blocked_edges[0]["blocked"] is True

    # Test unblocking road
    success_unblock = state.unblock_road("Depot 1", "Zone A")
    assert success_unblock is True
    assert blocked_edges[0]["blocked"] is False

    # Test adding dynamic emergency zone
    new_zone = create_new_emergency_zone(
        name="Zone F",
        lat=13.0400,
        lon=80.2500,
        water_level=3.5,
        people_affected=150,
        people_trapped=25,
        infrastructure_damage=0.75,
        accessibility=0.30,
        medical_emergencies=8
    )
    state.add_emergency_zone(new_zone, connect_to_node="Junction 3", distance_km=2.1)
    assert "Zone F" in state.zones
    assert len(state.zones) == 6
    assert "Zone F" in state.road_network["nodes"]
