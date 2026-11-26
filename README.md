# RESQ AI — Autonomous Disaster Response and Resource Allocation System

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red.svg)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/Tests-21%20Passed-brightgreen.svg)]()

**RESQ AI** is an AI-powered simulation system engineered to assist emergency management authorities in making optimal, data-driven decisions during catastrophic disasters (such as floods). It combines four foundational Artificial Intelligence methodologies into a unified autonomous loop:

1. **Rule-Based Expert System:** Immediate triage and operational hazard warnings.
2. **Mamdani Fuzzy Logic:** Continuous uncertainty-aware priority scoring ($0–100$).
3. **Genetic Algorithm (GA):** Multi-objective constrained resource and rescue team allocation.
4. **A* Search Algorithm:** Admissible heuristic navigation avoiding flood waters and road blockages.
5. **Dynamic Replanning Engine:** Real-time adaptation to emerging hazards, team breakdowns, and road collapses.

---

## 🏗️ System Architecture & Workflow

```mermaid
flowchart TD
    A[Disaster Sensor & Civilian Reports] --> B[Simulation State & Zone Data]
    B --> C[Rule-Based Expert System]
    B --> D[Mamdani Fuzzy Inference System]
    C -->|Hazard Flags & Warnings| E[Priority Ranking Engine]
    D -->|Continuous Priority Score 0-100| E
    E --> F[Genetic Algorithm Resource Optimizer]
    B -->|Available Rescue Fleet & Depot Supplies| F
    F -->|Optimal Team Allocations| G[A* Search Route Planner]
    B -->|Road Network & Blockage Status| G
    G --> H[Interactive Streamlit Dashboard & Folium Map]
    I[Live Simulation Events: Blocked Roads, New Emergencies] -->|State Mutation| J[Dynamic Replanning Engine]
    J -->|Targeted Re-execution| C
    J -->|Targeted Re-execution| D
    J -->|Targeted Re-execution| F
    J -->|Targeted Re-execution| G
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.11 installed
- Virtual environment (`venv`) located in the project root

### 2. Verify and Run Tests
Run the comprehensive test suite to confirm all 21 unit tests pass:
```powershell
.\venv\Scripts\python.exe -m pytest tests
```

### 3. Launch the Streamlit Dashboard
```powershell
.\venv\Scripts\streamlit.exe run app.py
```
Open your browser and navigate to `http://localhost:8501`.

---

## 📂 Project Structure

```text
RESQ_AI/
│
├── app.py                            # Main application entry point (Overview)
├── requirements.txt                  # Python dependencies
├── README.md                         # Project documentation and Viva guide
│
├── algorithms/                       # AI Core Algorithms
│   ├── expert_system.py              # Rule-Based Expert System
│   ├── fuzzy_logic.py                # Mamdani Fuzzy Inference System
│   ├── genetic_algorithm.py          # Custom Multi-Objective Genetic Algorithm
│   ├── astar.py                      # A* Search Navigation with Heuristic
│   └── dynamic_replanning.py         # Dynamic Event Replanning Engine
│
├── simulation/                       # Simulation Environment & State
│   ├── disaster_generator.py         # Synthetic scenario loader and DataFrame builder
│   └── state.py                      # In-memory runtime simulation state
│
├── services/                         # Application Service Layer
│   └── decision_pipeline.py          # Unified coordinator bridging UI and Algorithms
│
├── visualization/                    # UI Visualization Components
│   ├── map_visualization.py          # Interactive Folium map with routes & markers
│   ├── charts.py                     # Plotly fitness curves & priority charts
│   └── route_visualization.py        # Tabular route formatting
│
├── evaluation/                       # Performance Benchmarking
│   ├── metrics.py                    # Real empirical simulation metrics (Response time, coverage)
│   └── baselines.py                  # Comparative evaluation vs Greedy, FIFO, Random
│
├── pages/                            # Multi-Page Streamlit Frontend
│   ├── 1_Emergency_Zones.py          # Real-time zone monitoring & Folium map
│   ├── 2_AI_Analysis.py              # Expert alerts & Fuzzy priority rankings
│   ├── 3_Resource_Allocation.py      # Genetic Algorithm allocation & fitness curve
│   ├── 4_Route_Planning.py           # A* transit paths & blockage inspection
│   ├── 5_Live_Simulation.py          # Dynamic event injection cockpit
│   └── 6_Performance_Analytics.py    # Runtime metrics & baseline benchmarking
│
├── data/                             # Data and Scenarios
│   ├── configuration.json            # Category thresholds & GA parameters
│   └── scenarios/
│       └── demo_flood.json           # Baseline 5-zone urban flood scenario
│
└── tests/                            # Automated Pytest Suite (21 Tests)
    ├── test_stage3_data.py
    ├── test_stage4_expert.py
    ├── test_stage5_fuzzy.py
    ├── test_stage6_ga.py
    ├── test_stage7_astar.py
    ├── test_stage8_replanning.py
    └── test_stage12_metrics.py
```

---

## 🧠 AI Algorithms Explained

### 1. Rule-Based Expert System
- **Purpose:** Immediate triage based on domain thresholds.
- **Rule Example:**
  $$\text{IF } \text{people\_trapped} > 0 \text{ AND } \text{water\_level} \ge 3.0\text{m} \implies \text{CRITICAL ALERT}$$
- **Outputs:** Severity category, human-readable primary reason, domain warnings (trapped victims, infrastructure collapse, accessibility barriers, medical urgency).

### 2. Mamdani Fuzzy Inference System
- **Purpose:** Handles uncertainty in environmental variables.
- **Inputs:** Water Level ($0–5\text{m}$), Population ($0–600+$), Infrastructure Damage ($0–1.0$), Accessibility ($0–1.0$).
- **Fuzzification:** Triangular ($\text{trimf}$) and Trapezoidal ($\text{trapmf}$) membership functions.
- **Inference:** Mamdani MIN operator for fuzzy AND across 9 rules.
- **Aggregation:** Fuzzy MAX union across output sets (Low, Moderate, High, Critical).
- **Defuzzification:** Center of Gravity (Centroid):
  $$Y^* = \frac{\sum y \cdot \mu(y)}{\sum \mu(y)}$$

### 3. Genetic Algorithm (Resource Allocation)
- **Chromosome:** List of length $M$ (teams), where gene $i$ is the zone index assigned to team $i$.
- **Fitness Function:**
  $$\text{Fitness} = \sum_{\text{covered}} (\text{Priority} \times 12) + \sum (\text{Rescued} \times 5) - \text{Penalty}_{\text{uncovered critical}} - \text{Penalty}_{\text{redundancy}} - \text{Cost}_{\text{distance}}$$
- **Operators:** Tournament Selection ($k=3$), Single-Point Crossover ($p_c=0.8$), Gene Mutation ($p_m=0.15$), and Elitism ($n=2$).

### 4. A* Search Navigation
- **Evaluation Function:** $f(n) = g(n) + h(n)$
  - $g(n)$: Exact travel distance on traversed road segments.
  - $h(n)$: Euclidean distance to destination coordinates (strictly admissible: $h(n) \le d_{\text{road}}$).
- **Rerouting:** When a road segment is marked `blocked: true`, A* automatically detours around the obstacle.

---

## 🎓 Viva Defense Q&A Cheatsheet

### Q1: Why use Fuzzy Logic instead of simple weighted average?
**Answer:** A weighted average assumes linear independence and crisp values. Real-world flood conditions feature non-linear risk and gradual transitions (e.g., $2.9\text{m}$ vs $3.0\text{m}$ water level should not cause a harsh step function). Fuzzy Logic maps linguistic nuances ("High Water" AND "Poor Access") through membership functions and linguistic rules, modeling real human expert decision-making under uncertainty.

### Q2: Why is your A* heuristic admissible?
**Answer:** An admissible heuristic never overestimates the actual cost to the goal ($h(n) \le h^*(n)$). We use straight-line Euclidean distance between latitude/longitude coordinates. Because any physical road network contains turns, curves, and junctions, the straight-line distance is always less than or equal to the true road distance. Hence, $h(n)$ is admissible, guaranteeing that A* finds the mathematically shortest available path.

### Q3: Why use a Genetic Algorithm instead of integer linear programming?
**Answer:** Disaster allocation is an NP-hard multi-objective combinatorial optimization problem involving non-linear penalties (penalizing uncovered critical zones, redundant team clustering, and transit costs simultaneously). A Genetic Algorithm efficiently navigates the discrete search space, finds near-optimal solutions in under $50\text{ms}$, and adapts dynamically when available teams or zones change.

### Q4: How does Dynamic Replanning avoid re-running everything?
**Answer:** The replanning engine uses targeted re-execution:
- If a road is blocked, zone priorities and team allocations do not change; only A* search re-runs to find alternative paths.
- If a new emergency is added or a team becomes unavailable, the Genetic Algorithm reallocates teams across the new priority ranking.
