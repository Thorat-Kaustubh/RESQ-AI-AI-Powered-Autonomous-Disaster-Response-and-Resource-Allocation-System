"""
algorithms/genetic_algorithm.py
-------------------------------
Purpose:
    Genetic Algorithm (GA) for optimal multi-team disaster rescue allocation.
    Determines which rescue teams should be dispatched to which emergency zones,
    maximizing critical zone coverage and resource satisfaction while minimizing
    unmet demand, transit cost, and redundant allocations.

Operations implemented:
    1. Population Initialization
    2. Multi-Objective Fitness Evaluation
    3. Tournament Selection
    4. Single-Point Crossover
    5. Mutation
    6. Elitism (Preserves best solutions across generations)
"""

import random
import copy
import pandas as pd


def initialize_population(population_size, num_teams, num_zones):
    """
    Initializes a random population of chromosomes.
    Each chromosome is a list of length `num_teams`.
    Value at chromosome[team_index] = zone_index assigned to that team.
    """
    population = []
    for _ in range(population_size):
        chromosome = [random.randint(0, num_zones - 1) for _ in range(num_teams)]
        population.append(chromosome)
    return population


def calculate_chromosome_fitness(
    chromosome,
    zones_list,
    teams_list,
    priority_scores,
    distances=None
):
    """
    Evaluates fitness of a chromosome candidate.

    Higher fitness is better:
    + Priority coverage: assigns teams to higher-priority zones
    + Trapped person rescue reward
    - Penalty for leaving Critical zones uncovered
    - Penalty for redundant over-allocation if other critical zones need help
    - Travel distance penalty
    """
    num_zones = len(zones_list)
    teams_per_zone = {z_idx: 0 for z_idx in range(num_zones)}

    for team_idx, zone_idx in enumerate(chromosome):
        teams_per_zone[zone_idx] += 1

    fitness = 0.0
    covered_zones = set()

    # 1. Reward covering zones based on their AI Priority Score
    for z_idx, team_count in teams_per_zone.items():
        if team_count > 0:
            zone_info = zones_list[z_idx]
            p_score = priority_scores.get(zone_info["name"], 50.0)
            # Base priority reward
            fitness += p_score * 12.0
            # Trapped people rescue capacity reward (100 people per team)
            trapped = zone_info.get("people_trapped", 0)
            rescued_capacity = min(trapped, team_count * 100)
            fitness += rescued_capacity * 5.0
            covered_zones.add(z_idx)

    # 2. Penalty for uncovered Critical/High zones
    for z_idx, zone_info in enumerate(zones_list):
        if z_idx not in covered_zones:
            p_score = priority_scores.get(zone_info["name"], 50.0)
            if p_score >= 76.0:  # Critical zone left without rescue
                fitness -= 600.0
            elif p_score >= 51.0:  # High zone left without rescue
                fitness -= 250.0

    # 3. Penalty for redundant clustering (e.g. 3 teams at a low/moderate zone)
    for z_idx, team_count in teams_per_zone.items():
        if team_count > 1:
            zone_info = zones_list[z_idx]
            p_score = priority_scores.get(zone_info["name"], 50.0)
            if p_score < 76.0:
                # Excess teams in non-critical zone penalized
                fitness -= (team_count - 1) * 200.0

    # 4. Travel distance penalty (prefer closer depots if distances provided)
    if distances:
        for team_idx, zone_idx in enumerate(chromosome):
            zone_name = zones_list[zone_idx]["name"]
            dist = distances.get(zone_name, 5.0)
            fitness -= dist * 2.0

    return max(0.0, fitness)


def tournament_selection(population, fitness_scores, tournament_size=3):
    """
    Selects one parent using tournament selection.
    Picks `tournament_size` random candidates and chooses the best one.
    """
    selected_indices = random.sample(range(len(population)), tournament_size)
    best_idx = selected_indices[0]
    best_fitness = fitness_scores[best_idx]

    for idx in selected_indices[1:]:
        if fitness_scores[idx] > best_fitness:
            best_idx = idx
            best_fitness = fitness_scores[idx]

    return copy.deepcopy(population[best_idx])


def crossover(parent1, parent2, crossover_rate=0.8):
    """
    Applies single-point crossover between two parent chromosomes.
    """
    if len(parent1) <= 1 or random.random() > crossover_rate:
        return copy.deepcopy(parent1), copy.deepcopy(parent2)

    point = random.randint(1, len(parent1) - 1)
    child1 = parent1[:point] + parent2[point:]
    child2 = parent2[:point] + parent1[point:]
    return child1, child2


def mutate(chromosome, num_zones, mutation_rate=0.15):
    """
    Randomly mutates genes (team assignments) with probability `mutation_rate`.
    """
    mutated = copy.deepcopy(chromosome)
    for i in range(len(mutated)):
        if random.random() < mutation_rate:
            mutated[i] = random.randint(0, num_zones - 1)
    return mutated


def run_genetic_algorithm(
    zones_dict,
    teams_dict,
    priority_scores,
    distances=None,
    population_size=30,
    generations=40,
    crossover_rate=0.8,
    mutation_rate=0.15,
    elitism_count=2,
    random_seed=42
):
    """
    Main entry point for running the Genetic Algorithm.

    Returns:
        dict: Contains best allocation mapping, initial vs best chromosome,
              fitness history curve, and summary statistics.
    """
    if random_seed is not None:
        random.seed(random_seed)

    zones_list = list(zones_dict.values())
    teams_list = list(teams_dict.values())
    num_zones = len(zones_list)
    num_teams = len(teams_list)

    if num_zones == 0 or num_teams == 0:
        return {"error": "No zones or teams available for allocation."}

    # Step 1: Initialize population
    population = initialize_population(population_size, num_teams, num_zones)

    # Initial best tracking
    initial_fitness_scores = [
        calculate_chromosome_fitness(c, zones_list, teams_list, priority_scores, distances)
        for c in population
    ]
    initial_best_idx = initial_fitness_scores.index(max(initial_fitness_scores))
    initial_best_chromosome = copy.deepcopy(population[initial_best_idx])
    initial_best_fitness = initial_fitness_scores[initial_best_idx]

    best_fitness_history = []
    avg_fitness_history = []

    current_population = copy.deepcopy(population)

    # Step 2: Generational evolution loop
    for gen in range(generations):
        fitness_scores = [
            calculate_chromosome_fitness(c, zones_list, teams_list, priority_scores, distances)
            for c in current_population
        ]

        current_max = max(fitness_scores)
        current_avg = sum(fitness_scores) / len(fitness_scores)
        best_fitness_history.append(round(current_max, 2))
        avg_fitness_history.append(round(current_avg, 2))

        # Sort population by fitness descending for elitism
        sorted_pairs = sorted(zip(current_population, fitness_scores), key=lambda x: x[1], reverse=True)
        new_population = []

        # Elitism: carry forward the top N individuals directly
        for e in range(min(elitism_count, len(sorted_pairs))):
            new_population.append(copy.deepcopy(sorted_pairs[e][0]))

        # Produce children to fill the new population
        while len(new_population) < population_size:
            parent1 = tournament_selection(current_population, fitness_scores)
            parent2 = tournament_selection(current_population, fitness_scores)

            child1, child2 = crossover(parent1, parent2, crossover_rate)
            child1 = mutate(child1, num_zones, mutation_rate)
            child2 = mutate(child2, num_zones, mutation_rate)

            new_population.append(child1)
            if len(new_population) < population_size:
                new_population.append(child2)

        current_population = new_population

    # Final evaluation
    final_fitness_scores = [
        calculate_chromosome_fitness(c, zones_list, teams_list, priority_scores, distances)
        for c in current_population
    ]
    best_final_idx = final_fitness_scores.index(max(final_fitness_scores))
    best_chromosome = current_population[best_final_idx]
    best_fitness = final_fitness_scores[best_final_idx]

    # Map chromosome back to team and zone names
    allocations = []
    zone_team_map = {z["name"]: [] for z in zones_list}

    for team_idx, zone_idx in enumerate(best_chromosome):
        team_name = teams_list[team_idx]["id"]
        zone_name = zones_list[zone_idx]["name"]
        allocations.append({
            "team_id": team_name,
            "assigned_zone": zone_name,
            "zone_priority": priority_scores.get(zone_name, 0.0),
            "distance_km": distances.get(zone_name, 0.0) if distances else 0.0
        })
        zone_team_map[zone_name].append(team_name)

    return {
        "best_chromosome": best_chromosome,
        "initial_best_chromosome": initial_best_chromosome,
        "best_fitness": round(best_fitness, 2),
        "initial_best_fitness": round(initial_best_fitness, 2),
        "fitness_gain": round(best_fitness - initial_best_fitness, 2),
        "fitness_history": {
            "best": best_fitness_history,
            "average": avg_fitness_history
        },
        "allocations": allocations,
        "zone_team_map": zone_team_map
    }


def get_allocation_dataframe(allocation_results):
    """
    Formats the GA allocation into a clean Pandas DataFrame for display.
    """
    rows = []
    for item in allocation_results.get("allocations", []):
        rows.append({
            "Rescue Team": item["team_id"],
            "Assigned Zone": item["assigned_zone"],
            "Zone Priority Score": item["zone_priority"],
            "Estimated Distance (km)": item["distance_km"]
        })
    return pd.DataFrame(rows)
