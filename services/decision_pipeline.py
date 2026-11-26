"""
services/decision_pipeline.py
-----------------------------
Purpose:
    Service layer providing unified access to the disaster simulation,
    AI decision pipeline, dynamic replanning, and performance metrics.
    Acts as the clean bridge between algorithms and the Streamlit frontend.
"""

from simulation.state import SimulationState
from algorithms.dynamic_replanning import execute_full_pipeline, handle_dynamic_event
from algorithms.expert_system import get_expert_summary_dataframe
from algorithms.fuzzy_logic import get_fuzzy_ranking_dataframe
from algorithms.genetic_algorithm import get_allocation_dataframe
from simulation.disaster_generator import get_zones_dataframe


class DisasterDecisionService:
    """
    Central service coordinator managing simulation state and AI decisions.
    """

    def __init__(self, scenario_path=None):
        self.state = SimulationState(scenario_path)
        self.current_plan = None
        self.last_event_log = None
        # Run initial pipeline execution
        self.run_pipeline()

    def reset_simulation(self):
        """Resets the disaster environment to default scenario."""
        self.state.reset_to_default()
        self.run_pipeline()
        self.last_event_log = {"event_type": "RESET", "explanation": "Simulation reset to default flood scenario."}

    def run_pipeline(self):
        """Executes full decision pipeline (Expert -> Fuzzy -> GA -> A*)."""
        self.current_plan = execute_full_pipeline(self.state)
        return self.current_plan

    def apply_event(self, event_type, event_data):
        """Processes a dynamic disaster event with targeted replanning."""
        result = handle_dynamic_event(
            state=self.state,
            event_type=event_type,
            event_data=event_data,
            previous_plan=self.current_plan
        )
        self.current_plan = result["updated_plan"]
        self.last_event_log = result
        return result

    # -------------------------------------------------------------
    # Convenience Data Accessors for Streamlit UI
    # -------------------------------------------------------------
    def get_zones_df(self):
        return get_zones_dataframe(self.state.zones)

    def get_expert_df(self):
        if not self.current_plan:
            self.run_pipeline()
        return get_expert_summary_dataframe(self.current_plan["expert_results"])

    def get_fuzzy_ranking_df(self):
        if not self.current_plan:
            self.run_pipeline()
        return get_fuzzy_ranking_dataframe(self.current_plan["fuzzy_results"])

    def get_allocation_df(self):
        if not self.current_plan:
            self.run_pipeline()
        return get_allocation_dataframe(self.current_plan["ga_results"])

    def get_team_routes(self):
        if not self.current_plan:
            self.run_pipeline()
        return self.current_plan.get("team_routes", {})

    def get_road_edges(self):
        return self.state.road_network.get("edges", [])

    def get_road_nodes(self):
        return self.state.road_network.get("nodes", {})


# Helper function to get service from Streamlit session_state
def get_decision_service():
    """
    Creates or retrieves the singleton instance of DisasterDecisionService.
    """
    return DisasterDecisionService()
