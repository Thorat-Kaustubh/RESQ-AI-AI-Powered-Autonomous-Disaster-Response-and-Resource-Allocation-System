"""
simulation/disaster_generator.py
--------------------------------
Purpose:
    Handles loading, creating, and converting disaster simulation data.
    Provides synthetic flood emergency data for zones, rescue teams,
    and road networks.
"""

import json
import os
import pandas as pd


DEFAULT_SCENARIO_PATH = os.path.join("data", "scenarios", "demo_flood.json")


def load_scenario(filepath=DEFAULT_SCENARIO_PATH):
    """
    Loads disaster scenario data from a JSON file.
    If the file is not found, returns None.
    """
    if not os.path.exists(filepath):
        print(f"Scenario file not found at: {filepath}")
        return None

    with open(filepath, "r") as file:
        data = json.load(file)

    return data


def save_scenario(scenario_data, filepath=DEFAULT_SCENARIO_PATH):
    """
    Saves disaster scenario data to a JSON file.
    """
    # Ensure directory exists
    directory = os.path.dirname(filepath)
    if directory and not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)

    with open(filepath, "w") as file:
        json.dump(scenario_data, file, indent=2)


def create_new_emergency_zone(
    name,
    lat,
    lon,
    water_level,
    people_affected,
    people_trapped,
    infrastructure_damage,
    accessibility,
    medical_emergencies
):
    """
    Creates a new emergency zone dictionary with calculated resource demands.
    Resource demands are estimated using simple, realistic proportions:
    - Medical kits: ~1 per medical emergency + 5% of affected people
    - Food packets: ~1 packet per affected person
    - Water packets: ~1.5 packets per affected person
    """
    medical_kits = int(medical_emergencies + (people_affected * 0.05))
    food_packets = int(people_affected * 1.0)
    water_packets = int(people_affected * 1.5)

    new_zone = {
        "name": name,
        "lat": float(lat),
        "lon": float(lon),
        "water_level": float(water_level),
        "people_affected": int(people_affected),
        "people_trapped": int(people_trapped),
        "infrastructure_damage": float(infrastructure_damage),
        "accessibility": float(accessibility),
        "medical_emergencies": int(medical_emergencies),
        "resource_demand": {
            "medical_kits": medical_kits,
            "food_packets": food_packets,
            "water_packets": water_packets
        }
    }
    return new_zone


def get_zones_dataframe(zones_dict):
    """
    Converts a dictionary of disaster zones into a clean Pandas DataFrame
    for easy display in Streamlit tables and data analysis.
    """
    rows = []
    for zone_id, info in zones_dict.items():
        rows.append({
            "Zone": info.get("name", zone_id),
            "Water Level (m)": info.get("water_level", 0.0),
            "People Affected": info.get("people_affected", 0),
            "People Trapped": info.get("people_trapped", 0),
            "Medical Emergencies": info.get("medical_emergencies", 0),
            "Infra Damage": info.get("infrastructure_damage", 0.0),
            "Accessibility": info.get("accessibility", 0.0),
            "Medical Kits Needed": info.get("resource_demand", {}).get("medical_kits", 0),
            "Food Needed": info.get("resource_demand", {}).get("food_packets", 0),
            "Water Needed": info.get("resource_demand", {}).get("water_packets", 0)
        })

    return pd.DataFrame(rows)
