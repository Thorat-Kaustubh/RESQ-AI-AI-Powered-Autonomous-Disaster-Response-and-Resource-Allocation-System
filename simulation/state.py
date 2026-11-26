"""
simulation/state.py
-------------------
Purpose:
    Maintains the live simulation state of the disaster scenario.
    Provides straightforward methods to add emergency zones, block or unblock
    roads, change rescue team status, and update depot resources.
"""

import copy
from simulation.disaster_generator import load_scenario


class SimulationState:
    """
    Holds the in-memory state of disaster zones, rescue teams, and road networks.
    Allows easy manipulation during live disaster simulation and dynamic replanning.
    """

    def __init__(self, scenario_path=None):
        self.scenario_path = scenario_path
        self.reset_to_default()

    def reset_to_default(self):
        """
        Reloads the baseline scenario data from disk.
        """
        if self.scenario_path:
            data = load_scenario(self.scenario_path)
        else:
            data = load_scenario()

        if data is None:
            raise FileNotFoundError("Could not load default disaster scenario.")

        self.scenario_info = copy.deepcopy(data.get("scenario_info", {}))
        self.zones = copy.deepcopy(data.get("zones", {}))
        self.depots = copy.deepcopy(data.get("depots", {}))
        self.rescue_teams = copy.deepcopy(data.get("rescue_teams", {}))
        self.road_network = copy.deepcopy(data.get("road_network", {}))
        self.history = []

    def add_emergency_zone(self, zone_dict, connect_to_node=None, distance_km=2.0):
        """
        Adds a new emergency zone dynamically during the simulation.
        Also connects it to an existing road junction or zone.
        """
        zone_name = zone_dict["name"]
        self.zones[zone_name] = copy.deepcopy(zone_dict)

        # Add node coordinates to the road network
        self.road_network["nodes"][zone_name] = [zone_dict["lat"], zone_dict["lon"]]

        # Connect road to nearest/specified node if provided
        if connect_to_node and connect_to_node in self.road_network["nodes"]:
            new_edge = {
                "from": connect_to_node,
                "to": zone_name,
                "distance": float(distance_km),
                "blocked": False
            }
            self.road_network["edges"].append(new_edge)

        self.history.append(f"Added new emergency: {zone_name}")

    def block_road(self, from_node, to_node):
        """
        Marks a road segment as blocked between two locations.
        """
        updated = False
        for edge in self.road_network["edges"]:
            # Check both directions because roads are two-way
            match_forward = (edge["from"] == from_node and edge["to"] == to_node)
            match_backward = (edge["from"] == to_node and edge["to"] == from_node)

            if match_forward or match_backward:
                edge["blocked"] = True
                updated = True
                self.history.append(f"Blocked road: {from_node} <-> {to_node}")
                break

        return updated

    def unblock_road(self, from_node, to_node):
        """
        Restores a blocked road segment to active status.
        """
        updated = False
        for edge in self.road_network["edges"]:
            match_forward = (edge["from"] == from_node and edge["to"] == to_node)
            match_backward = (edge["from"] == to_node and edge["to"] == from_node)

            if match_forward or match_backward:
                edge["blocked"] = False
                updated = True
                self.history.append(f"Restored road: {from_node} <-> {to_node}")
                break

        return updated

    def set_team_status(self, team_id, status):
        """
        Updates team availability ('available', 'busy', 'unavailable').
        """
        if team_id in self.rescue_teams:
            self.rescue_teams[team_id]["status"] = status
            self.history.append(f"Team {team_id} status changed to {status}")
            return True
        return False

    def update_resources(self, depot_id, resource_name, amount):
        """
        Updates resource inventory at a specific depot.
        """
        if depot_id in self.depots:
            resources = self.depots[depot_id].setdefault("available_resources", {})
            resources[resource_name] = max(0, amount)
            self.history.append(f"Updated {resource_name} at {depot_id} to {amount}")
            return True
        return False

    def to_dict(self):
        """
        Exports the entire current state as a serializable dictionary.
        """
        return {
            "scenario_info": self.scenario_info,
            "zones": self.zones,
            "depots": self.depots,
            "rescue_teams": self.rescue_teams,
            "road_network": self.road_network,
            "history": self.history
        }
