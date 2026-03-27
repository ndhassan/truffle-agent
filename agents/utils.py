"""Shared utilities for all TartufAI agents."""

import json
import os
import re
import sys
from datetime import datetime


# Project root (parent of agents/)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

# Make project root importable for db module
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def load_data(filename):
    """Load a JSON file from the data/ directory."""
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath) as f:
        return json.load(f)


def save_data(filename, data):
    """Save data to a JSON file in the data/ directory."""
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def strip_json_fences(text):
    """Strip ```json ... ``` markdown fences from Gemini output."""
    text = text.strip()
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        text = text.split("```")[1].split("```")[0].strip()
    return text


def generate_id(prefix, existing_ids=None):
    """Generate next sequential ID like ORD-2026-0148."""
    year = datetime.now().year
    if existing_ids:
        nums = [int(id_str.split("-")[-1]) for id_str in existing_ids]
        next_num = max(nums) + 1
    else:
        next_num = 1
    return f"{prefix}-{year}-{next_num:04d}"


def fuzzy_match_client(name, clients):
    """Fuzzy match client name. Requires strong overlap to avoid false matches."""
    name_lower = name.lower().strip()
    for client in clients:
        client_lower = client["name"].lower()
        # Exact substring match (either direction)
        if name_lower in client_lower or client_lower in name_lower:
            return client

    # Word-overlap matching: require at least 60% of the shorter name's words to match
    name_words = set(name_lower.split())
    for client in clients:
        client_words = set(client["name"].lower().split())
        common = name_words & client_words
        min_len = min(len(name_words), len(client_words))
        if min_len > 0 and len(common) / min_len >= 0.6 and len(common) >= 2:
            return client
    return None


def get_destination_region(destination):
    """Determine region from destination string (city, country)."""
    dest_lower = destination.lower()

    EU_COUNTRIES = [
        "germany", "france", "spain", "netherlands", "belgium", "austria",
        "portugal", "greece", "sweden", "denmark", "finland", "ireland",
        "poland", "czech republic", "hungary", "romania", "croatia",
        "slovakia", "slovenia", "estonia", "latvia", "lithuania",
        "luxembourg", "malta", "cyprus", "bulgaria"
    ]

    if "italy" in dest_lower or "italia" in dest_lower:
        return "domestic"
    for country in EU_COUNTRIES:
        if country in dest_lower:
            return "EU"
    us_cities = ["new york", "manhattan", "los angeles", "chicago", "miami",
                  "san francisco", "boston", "washington", "houston", "seattle"]
    if "united states" in dest_lower or "usa" in dest_lower or "us" in dest_lower.split(",")[-1].strip().split():
        return "US"
    if any(city in dest_lower for city in us_cities):
        return "US"
    if "united kingdom" in dest_lower or "uk" in dest_lower or "england" in dest_lower or "london" in dest_lower:
        return "UK"
    if "japan" in dest_lower or "tokyo" in dest_lower:
        return "JP"
    if "switzerland" in dest_lower or "swiss" in dest_lower:
        return "CH"
    return "international"
