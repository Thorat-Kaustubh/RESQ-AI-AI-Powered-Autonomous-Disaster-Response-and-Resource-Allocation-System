"""
tests/test_stage6_ga.py
-----------------------
Verifies Stage 6: Genetic Algorithm for Resource Allocation
"""

from simulation.disaster_generator import load_scenario
from algorithms.fuzzy_logic import calculate_all_fuzzy_priorities
from algorithms.genetic_algorithm import (
    initialize_population,
    crossover,
    mutate,
    run_genetic_algorithm,
    get_allocation_dataframe
)


def test_ga_operators():
    # Test population initialization
    pop = initialize_population(population_size=10, num_teams=3, num_zones=5)
    assert len(pop) == 10
    assert len(pop[0]) == 3
    assert all(0 <= gene < 5 for gene in pop[0])

    # Test crossover
    p1 = [0, 1, 2]
    p2 = [3, 4, 0]
    c1, c2 = crossover(p1, p2, crossover_rate=1.0)
    assert len(c1) == 3
    assert len(c2) == 3

    # Test mutation
    mut = mutate([0, 0, 0], num_zones=5, mutation_rate=1.0)
    assert len(mut) == 3
    assert all(0 <= gene < 5 for gene in mut)


def test_ga_run_allocates_critical_zones():
    data = load_scenario()
    ranked = calculate_all_fuzzy_priorities(data["zones"])
    priority_scores = {k: v["priority_score"] for k, v in ranked.items()}

    result = run_genetic_algorithm(
        zones_dict=data["zones"],
        teams_dict=data["rescue_teams"],
        priority_scores=priority_scores,
        population_size=30,
        generations=30,
        random_seed=42
    )

    assert "allocations" in result
    assert len(result["allocations"]) == 3
    assert len(result["fitness_history"]["best"]) == 30

    assigned_zones = [a["assigned_zone"] for a in result["allocations"]]
    # Critical zones (Zone A, Zone B) must receive rescue teams
    assert "Zone A" in assigned_zones
    assert "Zone B" in assigned_zones

    df = get_allocation_dataframe(result)
    assert len(df) == 3
    assert "Rescue Team" in df.columns
    assert "Assigned Zone" in df.columns
