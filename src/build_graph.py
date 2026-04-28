#!/usr/bin/env python3
"""Basic graph builder for constructing data structures from entities.json and relationships.json."""

import json
from pathlib import Path
from collections import defaultdict

def load_data():
    data_dir = Path(__file__).parent.parent / "data"

    with open(data_dir / "entities.json", "r", encoding="utf-8") as f:
        entities = json.load(f)
    with open(data_dir / "relationships.json", "r", encoding="utf-8") as f:
        relationships = json.load(f)

    return entities, relationships

def build_graph():
    entities, relationships = load_data()

    # Build adjacency list
    adjacency = defaultdict(list)
    degree = defaultdict(int)

    for rel in relationships.get("relationships", []):
        if "subject" in rel and "object" in rel:
            adjacency[rel["subject"]].append(rel["object"])
            degree[rel["subject"]] += 1
            degree[rel["object"]] += 1

    # Find central entities
    central = sorted(degree.items(), key=lambda x: x[1], reverse=True)[:10]

    # Count by type
    entity_type_count = defaultdict(int)
    for ent in entities.get("entities", []):
        entity_type_count[ent.get("type", "unknown")] += 1

    print("\n=== Turing Knowledge Graph ===\n")
    print("Entity types:")
    for t, cnt in sorted(entity_type_count.items(), key=lambda x: x[1], reverse=True):
        print(f"  {t}: {cnt}")

    print("\nTop 10 central entities (by degree):")
    for name, deg in central:
        entity_name = next((e["name"] for e in entities.get("entities", []) if e["id"] == name), name)
        print(f"  {entity_name}: {deg}")

    return adjacency

if __name__ == "__main__":
    build_graph()
