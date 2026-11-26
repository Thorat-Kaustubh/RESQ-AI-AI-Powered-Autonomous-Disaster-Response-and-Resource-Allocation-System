"""
tests/test_stage4_expert.py
---------------------------
Verifies Stage 4: Rule-Based Expert System
"""

from simulation.disaster_generator import load_scenario
from algorithms.expert_system import (
    evaluate_zone,
    evaluate_all_zones,
    get_expert_summary_dataframe
)


def test_critical_zone_evaluation():
    critical_zone = {
        "name": "Zone A",
        "water_level": 4.2,
        "people_affected": 500,
        "people_trapped": 85,
        "infrastructure_damage": 0.85,
        "accessibility": 0.15,
        "medical_emergencies": 25
    }
    result = evaluate_zone(critical_zone)
    assert result["severity_level"] == "CRITICAL"
    assert result["requires_immediate_dispatch"] is True
    assert len(result["triggered_rules"]) >= 1
    assert any("CRITICAL" in r["rule_id"] for r in result["triggered_rules"])
    assert len(result["warnings"]) == 4  # trapped, infra, access, medical


def test_low_zone_evaluation():
    low_zone = {
        "name": "Zone E",
        "water_level": 0.5,
        "people_affected": 30,
        "people_trapped": 0,
        "infrastructure_damage": 0.15,
        "accessibility": 0.95,
        "medical_emergencies": 0
    }
    result = evaluate_zone(low_zone)
    assert result["severity_level"] == "LOW"
    assert result["requires_immediate_dispatch"] is False
    assert len(result["warnings"]) == 0


def test_evaluate_all_zones_demo_scenario():
    data = load_scenario()
    zones = data["zones"]
    evaluations = evaluate_all_zones(zones)

    assert len(evaluations) == 5
    assert evaluations["Zone A"]["severity_level"] == "CRITICAL"
    assert evaluations["Zone B"]["severity_level"] == "CRITICAL"
    assert evaluations["Zone C"]["severity_level"] == "HIGH"
    assert evaluations["Zone D"]["severity_level"] == "MODERATE"
    assert evaluations["Zone E"]["severity_level"] == "LOW"

    df = get_expert_summary_dataframe(evaluations)
    assert len(df) == 5
    assert "Severity Alert" in df.columns
