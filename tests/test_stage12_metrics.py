"""
tests/test_stage12_metrics.py
----------------------------
Verifies Stage 12: Performance Evaluation and Baselines
"""

from simulation.state import SimulationState
from algorithms.dynamic_replanning import execute_full_pipeline
from evaluation.metrics import compute_simulation_metrics, benchmark_algorithm_runtimes
from evaluation.baselines import evaluate_baseline_comparison


def test_compute_simulation_metrics():
    state = SimulationState()
    plan = execute_full_pipeline(state)
    metrics = compute_simulation_metrics(state, plan)

    assert "avg_response_time_minutes" in metrics
    assert "critical_satisfaction_pct" in metrics
    assert metrics["critical_satisfaction_pct"] == 100.0  # Both Zone A and B covered
    assert metrics["team_utilization_pct"] == 100.0


def test_benchmark_runtimes():
    state = SimulationState()
    runtimes = benchmark_algorithm_runtimes(state)

    assert "expert_system_ms" in runtimes
    assert "fuzzy_logic_ms" in runtimes
    assert "genetic_algorithm_ms" in runtimes
    assert "astar_search_ms" in runtimes
    assert runtimes["total_pipeline_ms"] > 0


def test_baseline_comparison():
    state = SimulationState()
    plan = execute_full_pipeline(state)
    df = evaluate_baseline_comparison(state, plan)

    assert len(df) == 4
    assert df.iloc[0]["Strategy"] == "RESQ AI (Fuzzy + GA + A*)"
    assert df.iloc[0]["Critical Zone Coverage (%)"] == 100.0
