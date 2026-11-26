"""
algorithms/expert_system.py
---------------------------
Purpose:
    Rule-Based Expert System for disaster emergency triage.
    Applies transparent, explainable IF-ELSE production rules to classify
    emergency severity and generate operational warnings (trapped people,
    infrastructure damage, poor accessibility, medical urgency).
"""


def evaluate_zone(zone_data):
    """
    Evaluates a single emergency zone against domain expert rules.

    Parameters:
        zone_data (dict): Dictionary with zone attributes:
            - water_level (meters)
            - people_affected
            - people_trapped
            - infrastructure_damage (0.0 to 1.0)
            - accessibility (0.0 to 1.0, where lower means worse access)
            - medical_emergencies

    Returns:
        dict: Evaluation results containing severity level, triggered rules,
              specific warnings, and human-readable explanation.
    """
    zone_name = zone_data.get("name", "Unknown Zone")
    water_level = float(zone_data.get("water_level", 0.0))
    people_affected = int(zone_data.get("people_affected", 0))
    people_trapped = int(zone_data.get("people_trapped", 0))
    infrastructure_damage = float(zone_data.get("infrastructure_damage", 0.0))
    accessibility = float(zone_data.get("accessibility", 1.0))
    medical_emergencies = int(zone_data.get("medical_emergencies", 0))

    triggered_rules = []
    warnings = []
    severity_level = "LOW"
    primary_reason = "Normal conditions or minimal flood impact."

    # -------------------------------------------------------------
    # RULE 1: CRITICAL LIFE THREAT (Trapped population in high flood)
    # -------------------------------------------------------------
    if people_trapped > 0 and water_level >= 3.0:
        severity_level = "CRITICAL"
        primary_reason = f"High flood level ({water_level:.1f}m) with {people_trapped} people trapped."
        triggered_rules.append({
            "rule_id": "RULE_CRITICAL_TRAPPED_FLOOD",
            "condition": "people_trapped > 0 AND water_level >= 3.0m",
            "action": "Set severity to CRITICAL; Immediate boat rescue required"
        })

    # -------------------------------------------------------------
    # RULE 2: CRITICAL MEDICAL SURGE
    # -------------------------------------------------------------
    elif medical_emergencies >= 10:
        severity_level = "CRITICAL"
        primary_reason = f"Mass medical emergency with {medical_emergencies} critical patients."
        triggered_rules.append({
            "rule_id": "RULE_CRITICAL_MASS_CASUALTY",
            "condition": "medical_emergencies >= 10",
            "action": "Set severity to CRITICAL; Urgent medical evacuation required"
        })

    # -------------------------------------------------------------
    # RULE 3: HIGH SEVERITY (Moderate trapped count or high flood)
    # -------------------------------------------------------------
    elif people_trapped > 0 or water_level >= 2.0 or people_affected >= 150:
        severity_level = "HIGH"
        primary_reason = f"Substantial hazard ({water_level:.1f}m water, {people_affected} affected, {people_trapped} trapped)."
        triggered_rules.append({
            "rule_id": "RULE_HIGH_HAZARD",
            "condition": "people_trapped > 0 OR water_level >= 2.0m OR people_affected >= 150",
            "action": "Set severity to HIGH; Prioritize relief dispatch"
        })

    # -------------------------------------------------------------
    # RULE 4: MODERATE SEVERITY
    # -------------------------------------------------------------
    elif water_level >= 1.0 or people_affected >= 50:
        severity_level = "MODERATE"
        primary_reason = f"Moderate water level ({water_level:.1f}m) affecting {people_affected} people."
        triggered_rules.append({
            "rule_id": "RULE_MODERATE_HAZARD",
            "condition": "water_level >= 1.0m OR people_affected >= 50",
            "action": "Set severity to MODERATE; Schedule regular assistance"
        })

    # -------------------------------------------------------------
    # RULE 5: LOW SEVERITY (Default)
    # -------------------------------------------------------------
    else:
        severity_level = "LOW"
        primary_reason = f"Minor impact ({water_level:.1f}m water, {people_affected} affected). Area stable."
        triggered_rules.append({
            "rule_id": "RULE_LOW_HAZARD",
            "condition": "water_level < 1.0m AND people_affected < 50 AND people_trapped == 0",
            "action": "Set severity to LOW; Continue periodic monitoring"
        })

    # -------------------------------------------------------------
    # OPERATIONAL WARNING CHECKS
    # -------------------------------------------------------------
    # Warning 1: People trapped
    if people_trapped > 0:
        warnings.append({
            "type": "TRAPPED_PERSONS",
            "level": "URGENT",
            "message": f"{people_trapped} people trapped requiring specialized extraction units."
        })

    # Warning 2: Infrastructure breakdown
    if infrastructure_damage >= 0.6:
        warnings.append({
            "type": "INFRASTRUCTURE_FAILURE",
            "level": "WARNING",
            "message": f"Severe infrastructure collapse ({infrastructure_damage*100:.0f}% damaged). Heavy vehicle transit unsafe."
        })

    # Warning 3: Access barrier
    if accessibility <= 0.4:
        warnings.append({
            "type": "POOR_ACCESSIBILITY",
            "level": "WARNING",
            "message": f"Accessibility severely restricted ({accessibility*100:.0f}% passable). Boat or air access advised."
        })

    # Warning 4: Medical emergencies present
    if medical_emergencies > 0:
        warnings.append({
            "type": "MEDICAL_CARE_NEEDED",
            "level": "ALERT",
            "message": f"{medical_emergencies} individuals require immediate triage and medical kits."
        })

    # Determine whether immediate dispatch is mandatory
    requires_immediate_dispatch = severity_level in ["CRITICAL", "HIGH"]

    return {
        "zone_name": zone_name,
        "severity_level": severity_level,
        "primary_reason": primary_reason,
        "triggered_rules": triggered_rules,
        "warnings": warnings,
        "requires_immediate_dispatch": requires_immediate_dispatch
    }


def evaluate_all_zones(zones_dict):
    """
    Evaluates all disaster zones in the scenario.

    Parameters:
        zones_dict (dict): Dictionary mapping zone names to their attribute dicts.

    Returns:
        dict: Mapping of zone_name -> evaluation result dict.
    """
    evaluations = {}
    for zone_id, zone_data in zones_dict.items():
        evaluations[zone_id] = evaluate_zone(zone_data)
    return evaluations


def get_expert_summary_dataframe(evaluations):
    """
    Converts expert system evaluations into a Pandas DataFrame for dashboard display.
    """
    import pandas as pd

    rows = []
    for zone_name, result in evaluations.items():
        warnings_str = "; ".join([w["message"] for w in result["warnings"]]) if result["warnings"] else "None"
        rows.append({
            "Zone": zone_name,
            "Severity Alert": result["severity_level"],
            "Immediate Dispatch?": "YES" if result["requires_immediate_dispatch"] else "NO",
            "Primary Reason": result["primary_reason"],
            "Operational Warnings": warnings_str
        })

    return pd.DataFrame(rows)
