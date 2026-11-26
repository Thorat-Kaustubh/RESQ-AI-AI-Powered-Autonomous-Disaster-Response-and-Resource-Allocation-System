"""
tests/test_stage5_fuzzy.py
--------------------------
Verifies Stage 5: Mamdani Fuzzy Logic System
"""

from simulation.disaster_generator import load_scenario
from algorithms.fuzzy_logic import (
    triangular_membership,
    trapezoidal_membership,
    evaluate_fuzzy_priority,
    calculate_all_fuzzy_priorities,
    get_fuzzy_ranking_dataframe
)


def test_membership_functions():
    # Test triangular
    assert triangular_membership(10, 5, 10, 15) == 1.0
    assert triangular_membership(5, 5, 10, 15) == 0.0
    assert triangular_membership(15, 5, 10, 15) == 0.0
    assert triangular_membership(7.5, 5, 10, 15) == 0.5

    # Test trapezoidal
    assert trapezoidal_membership(10, 5, 8, 12, 15) == 1.0
    assert trapezoidal_membership(4, 5, 8, 12, 15) == 0.0
    assert trapezoidal_membership(16, 5, 8, 12, 15) == 0.0


def test_fuzzy_priority_critical_and_low():
    # Extreme Critical Case
    crit = evaluate_fuzzy_priority(water_level=4.5, population=500, damage=0.9, accessibility=0.1)
    assert crit["priority_score"] >= 76.0
    assert crit["category"] == "Critical"
    assert crit["category_strengths"]["critical"] > 0.5

    # Extreme Low Case
    low = evaluate_fuzzy_priority(water_level=0.4, population=20, damage=0.1, accessibility=0.95)
    assert low["priority_score"] <= 25.0
    assert low["category"] == "Low"
    assert low["category_strengths"]["low"] > 0.5


def test_demo_flood_scenario_ranking():
    data = load_scenario()
    ranked = calculate_all_fuzzy_priorities(data["zones"])

    zone_order = list(ranked.keys())
    assert zone_order[0] == "Zone A"
    assert ranked["Zone A"]["category"] == "Critical"
    assert ranked["Zone B"]["category"] == "Critical"
    assert ranked["Zone C"]["category"] == "High"
    assert ranked["Zone D"]["category"] == "Moderate"
    assert ranked["Zone E"]["category"] == "Low"

    df = get_fuzzy_ranking_dataframe(ranked)
    assert len(df) == 5
    assert df.iloc[0]["Zone"] == "Zone A"
    assert df.iloc[-1]["Zone"] == "Zone E"
