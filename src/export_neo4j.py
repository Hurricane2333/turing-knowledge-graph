#!/usr/bin/env python3
"""Generate Cypher for Neo4j from knowledge graph triplets."""

import json
from pathlib import Path

def load_triplets():
    """Load triplets from JSON file with validation."""
    triplets_path = Path(__file__).parent.parent / "data" / "triplets.json"
    if not triplets_path.exists():
        raise FileNotFoundError(f"triplets.json not found at {triplets_path}")
    
    with open(triplets_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    triplets = data.get("triplets", [])
    print(f"[INFO] Loaded {len(triplets)} triplets")
    return triplets

def entities_dict():
    """Load entities from JSON file with validation."""
    entities_path = Path(__file__).parent.parent / "data" / "entities.json"
    if not entities_path.exists():
        raise FileNotFoundError(f"entities.json not found at {entities_path}")
    
    with open(entities_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    entities = data.get("entities", [])
    print(f"[INFO] Loaded {len(entities)} entities")
    return {e["id"]: e for e in entities}

def validate_triplets(triplets, entity_lookup):
    """Validate that all triplets reference existing entities."""
    errors = []
    for i, t in enumerate(triplets):
        if t["subject"] not in entity_lookup:
            errors.append(f"Triplet {i}: Subject '{t['subject']}' not found in entities")
        if t["object"] not in entity_lookup:
            errors.append(f"Triplet {i}: Object '{t['object']}' not found in entities")
    
    if errors:
        print("[ERROR] Validation failed:")
        for error in errors:
            print(f"  {error}")
        return False
    
    print(f"[OK] All {len(triplets)} triplets validated successfully")
    return True

def to_cypher():
    """Convert knowledge graph to Neo4j Cypher format."""
    triplets = load_triplets()
    entity_lookup = entities_dict()

    # Validate data consistency
    if not validate_triplets(triplets, entity_lookup):
        raise ValueError("Data validation failed")

    cypher = ["// Knowledge Graph of Alan Turing (Neo4j)", ""]

    # Create node constraints
    cypher.append("CREATE CONSTRAINT FOR (n:Entity) REQUIRE n.id IS UNIQUE;")
    cypher.append("")

    # Create nodes
    seen = set()
    for t in triplets:
        for nid in [t["subject"], t["object"]]:
            if nid not in seen and nid in entity_lookup:
                ent = entity_lookup[nid]
                node_type = ent.get("type", "Entity")
                props = {k: v for k, v in ent.get("attributes", {}).items() if isinstance(v, (str, int, bool))}
                # Convert lists to strings or multiple props
                if "field" in props and isinstance(props["field"], list):
                    props["fields"] = ", ".join(props["field"])
                    del props["field"]
                cypher.append(
                    f"CREATE (:{node_type} {{id: '{nid}', name: '{ent['name']}'"
                    + (", " + ", ".join(f"{k}: '{v}'" for k, v in props.items()) if props else "")
                    + "});"
                )
                seen.add(nid)

    cypher.append("")

    # Create relationships
    for t in triplets:
        # Escape single quotes in relation name if needed — safe because relation names are keys, not user text
        cypher.append(
            f"MATCH (a {{id: '{t['subject']}'}}), (b {{id: '{t['object']}'}}) "
            f"CREATE (a)-[:{t['relation'].upper().replace(' ', '_')}]->(b);"
        )

    return "\n".join(cypher)

def main():
    try:
        cypher = to_cypher()
        output_path = Path(__file__).parent.parent / "data" / "import.cypher"
        output_path.write_text(cypher, encoding="utf-8")
        print(f"[OK] Neo4j Cypher exported to {output_path}")
        print(f"[INFO] Total statements: {sum(1 for line in cypher.splitlines() if line.strip())}")
        print(f"[INFO] Generated for {len(entities_dict())} entities and {len(load_triplets())} relationships")
    except Exception as e:
        print(f"[ERROR] Export failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
