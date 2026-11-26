"""
algorithms/fuzzy_logic.py
-------------------------
Purpose:
    Mamdani Fuzzy Inference System for calculating emergency priority scores (0 to 100)
    under conditions of uncertainty and continuous environmental factors.

    Steps implemented:
    1. Fuzzification (Triangular and Trapezoidal membership functions)
    2. Rule Evaluation (Mamdani MIN operator for fuzzy AND)
    3. Aggregation (MAX operator across all activated rules)
    4. Defuzzification (Centroid / Center of Gravity method)
"""

import numpy as np
import pandas as pd


# -------------------------------------------------------------
# 1. MEMBERSHIP FUNCTIONS
# -------------------------------------------------------------

def triangular_membership(x, a, b, c):
    """
    Computes triangular fuzzy membership degree for input x.
    a: left foot, b: peak, c: right foot.
    """
    if x <= a or x >= c:
        return 0.0
    elif a < x <= b:
        return (x - a) / (b - a) if b > a else 1.0
    else:
        return (c - x) / (c - b) if c > b else 1.0


def trapezoidal_membership(x, a, b, c, d):
    """
    Computes trapezoidal fuzzy membership degree for input x.
    a: left foot, b: left plateau, c: right plateau, d: right foot.
    """
    if x <= a or x >= d:
        return 0.0
    elif a < x < b:
        return (x - a) / (b - a) if b > a else 1.0
    elif b <= x <= c:
        return 1.0
    else:
        return (d - x) / (d - c) if d > c else 1.0


# -------------------------------------------------------------
# 2. FUZZIFICATION
# -------------------------------------------------------------

def fuzzify_water_level(water_level):
    """Fuzzifies water level (0 to 5+ meters) into Low, Medium, High."""
    w = max(0.0, float(water_level))
    return {
        "low": trapezoidal_membership(w, 0.0, 0.0, 0.8, 1.8),
        "medium": triangular_membership(w, 1.0, 2.2, 3.4),
        "high": trapezoidal_membership(w, 2.6, 3.5, 10.0, 10.0)
    }


def fuzzify_population(population):
    """Fuzzifies affected population (0 to 600+ people) into Low, Medium, High."""
    p = max(0.0, float(population))
    return {
        "low": trapezoidal_membership(p, 0.0, 0.0, 50.0, 120.0),
        "medium": triangular_membership(p, 60.0, 180.0, 320.0),
        "high": trapezoidal_membership(p, 250.0, 400.0, 2000.0, 2000.0)
    }


def fuzzify_damage(damage):
    """Fuzzifies infrastructure damage (0.0 to 1.0) into Low, Medium, High."""
    d = min(1.0, max(0.0, float(damage)))
    return {
        "low": trapezoidal_membership(d, 0.0, 0.0, 0.20, 0.40),
        "medium": triangular_membership(d, 0.20, 0.45, 0.70),
        "high": trapezoidal_membership(d, 0.55, 0.75, 1.0, 1.0)
    }


def fuzzify_accessibility(accessibility):
    """Fuzzifies accessibility (0.0 to 1.0) into Poor, Moderate, Good."""
    a = min(1.0, max(0.0, float(accessibility)))
    return {
        "poor": trapezoidal_membership(a, 0.0, 0.0, 0.25, 0.45),
        "moderate": triangular_membership(a, 0.30, 0.55, 0.75),
        "good": trapezoidal_membership(a, 0.60, 0.80, 1.0, 1.0)
    }


# Output Priority Membership definitions over universe Y = [0, 100]
def output_priority_membership(y, category):
    if category == "low":
        return trapezoidal_membership(y, 0, 0, 15, 32)
    elif category == "moderate":
        return triangular_membership(y, 20, 40, 60)
    elif category == "high":
        return triangular_membership(y, 45, 65, 82)
    elif category == "critical":
        return trapezoidal_membership(y, 70, 85, 100, 100)
    return 0.0


# -------------------------------------------------------------
# 3. RULE INFERENCE & AGGREGATION & DEFUZZIFICATION
# -------------------------------------------------------------

def evaluate_fuzzy_priority(water_level, population, damage, accessibility):
    """
    Executes the complete Mamdani Fuzzy Inference System for a location.

    Parameters:
        water_level (float): Water height in meters
        population (int): Count of affected individuals
        damage (float): Infrastructure damage ratio (0.0 to 1.0)
        accessibility (float): Access quality ratio (0.0 to 1.0)

    Returns:
        dict: Priority score (0-100), category, firing strengths, and explanations.
    """
    # Step 1: Fuzzify inputs
    mu_w = fuzzify_water_level(water_level)
    mu_p = fuzzify_population(population)
    mu_d = fuzzify_damage(damage)
    mu_a = fuzzify_accessibility(accessibility)

    # Step 2: Evaluate Mamdani Fuzzy Rules using MIN operator (fuzzy AND)
    # Rule 1: High flood AND high population -> Critical
    r1 = min(mu_w["high"], mu_p["high"])

    # Rule 2: High flood AND high damage -> Critical
    r2 = min(mu_w["high"], mu_d["high"])

    # Rule 3: Poor accessibility AND high population -> Critical
    r3 = min(mu_a["poor"], mu_p["high"])

    # Rule 4: Medium flood AND high damage -> High
    r4 = min(mu_w["medium"], mu_d["high"])

    # Rule 5: Medium flood AND medium population -> High
    r5 = min(mu_w["medium"], mu_p["medium"])

    # Rule 6: Medium flood AND medium damage -> Moderate
    r6 = min(mu_w["medium"], mu_d["medium"])

    # Rule 7: Low flood AND medium damage -> Moderate
    r7 = min(mu_w["low"], mu_d["medium"])

    # Rule 8: Low flood AND medium population -> Moderate
    r8 = min(mu_w["low"], mu_p["medium"])

    # Rule 9: Low flood AND low population AND good accessibility -> Low
    r9 = min(mu_w["low"], mu_p["low"], mu_a["good"])

    # Rule firing strengths dictionary for transparency and explanation
    rule_activations = {
        "Rule 1 (High Water & High Pop -> CRITICAL)": round(float(r1), 3),
        "Rule 2 (High Water & High Damage -> CRITICAL)": round(float(r2), 3),
        "Rule 3 (Poor Access & High Pop -> CRITICAL)": round(float(r3), 3),
        "Rule 4 (Medium Water & High Damage -> HIGH)": round(float(r4), 3),
        "Rule 5 (Medium Water & Medium Pop -> HIGH)": round(float(r5), 3),
        "Rule 6 (Medium Water & Medium Damage -> MODERATE)": round(float(r6), 3),
        "Rule 7 (Low Water & Medium Damage -> MODERATE)": round(float(r7), 3),
        "Rule 8 (Low Water & Medium Pop -> MODERATE)": round(float(r8), 3),
        "Rule 9 (Low Water & Low Pop & Good Access -> LOW)": round(float(r9), 3),
    }

    # Step 3: Aggregation across output categories (Mamdani MAX)
    strength_critical = max(r1, r2, r3)
    strength_high = max(r4, r5)
    strength_moderate = max(r6, r7, r8)
    strength_low = r9

    # Prevent complete zero-activation on rare corner cases
    total_strength = strength_critical + strength_high + strength_moderate + strength_low
    if total_strength < 1e-4:
        strength_moderate = 0.2

    # Step 4: Discretize output universe Y = 0 to 100 and defuzzify via Centroid
    y_universe = np.linspace(0, 100, 201)  # step of 0.5
    c_m = np.array([min(strength_critical, output_priority_membership(y, "critical")) for y in y_universe])
    h_m = np.array([min(strength_high, output_priority_membership(y, "high")) for y in y_universe])
    m_m = np.array([min(strength_moderate, output_priority_membership(y, "moderate")) for y in y_universe])
    l_m = np.array([min(strength_low, output_priority_membership(y, "low")) for y in y_universe])

    # Aggregated fuzzy curve (Fuzzy Union: MAX)
    aggregated_membership = np.maximum.reduce([c_m, h_m, m_m, l_m])

    # Defuzzification: Center of Gravity (Centroid)
    # Score = sum(y * mu(y)) / sum(mu(y))
    sum_mu = np.sum(aggregated_membership)
    if sum_mu > 0:
        priority_score = float(np.sum(y_universe * aggregated_membership) / sum_mu)
    else:
        priority_score = 50.0  # fallback midpoint

    priority_score = round(priority_score, 1)
    priority_category = get_priority_category(priority_score)

    return {
        "priority_score": priority_score,
        "category": priority_category,
        "rule_activations": rule_activations,
        "category_strengths": {
            "critical": round(float(strength_critical), 3),
            "high": round(float(strength_high), 3),
            "moderate": round(float(strength_moderate), 3),
            "low": round(float(strength_low), 3)
        }
    }


def get_priority_category(score):
    """
    Maps continuous priority score (0-100) to standard emergency category.
    """
    if score >= 76.0:
        return "Critical"
    elif score >= 51.0:
        return "High"
    elif score >= 26.0:
        return "Moderate"
    else:
        return "Low"


def calculate_all_fuzzy_priorities(zones_dict):
    """
    Calculates fuzzy priority scores for all disaster zones,
    and returns a sorted ranking dictionary.
    """
    results = {}
    for zone_id, zone_data in zones_dict.items():
        score_info = evaluate_fuzzy_priority(
            water_level=zone_data.get("water_level", 0.0),
            population=zone_data.get("people_affected", 0),
            damage=zone_data.get("infrastructure_damage", 0.0),
            accessibility=zone_data.get("accessibility", 1.0)
        )
        results[zone_id] = {
            "name": zone_data.get("name", zone_id),
            "priority_score": score_info["priority_score"],
            "category": score_info["category"],
            "details": score_info
        }

    # Sort descending by priority score
    ranked = dict(sorted(results.items(), key=lambda item: item[1]["priority_score"], reverse=True))
    return ranked


def get_fuzzy_ranking_dataframe(ranked_results):
    """
    Converts fuzzy results into a clean Pandas DataFrame for Streamlit display.
    """
    rows = []
    rank = 1
    for zone_id, info in ranked_results.items():
        rows.append({
            "Rank": rank,
            "Zone": info["name"],
            "Priority Score (0-100)": info["priority_score"],
            "Category": info["category"],
            "Critical Strength": info["details"]["category_strengths"]["critical"],
            "High Strength": info["details"]["category_strengths"]["high"],
            "Moderate Strength": info["details"]["category_strengths"]["moderate"],
            "Low Strength": info["details"]["category_strengths"]["low"]
        })
        rank += 1

    return pd.DataFrame(rows)
