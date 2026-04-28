#!/usr/bin/env python3
import json
from pathlib import Path

def validate_entities():
    with open(Path(__file__).parent.parent / "data" / "entities.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    entities = data.get("entities", [])
    required = ["id", "name", "type"]
    errors = []
    for e in entities:
        for f in required:
            if f not in e:
                errors.append(f"Entity {e.get('name')} missing '{f}'")
    print(f"[OK] {len(entities)} entities validated, {len(errors)} errors" if not errors else f"[ERROR] {len(errors)} issues")
    return len(errors) == 0

def validate_relationships():
    with open(Path(__file__).parent.parent / "data" / "relationships.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    rels = data.get("relationships", [])
    with open(Path(__file__).parent.parent / "data" / "entities.json", "r", encoding="utf-8") as f:
        ent_data = json.load(f)
    entity_ids = {e["id"] for e in ent_data.get("entities", [])}
    errors = []
    for r in rels:
        if r["subject"] not in entity_ids:
            errors.append(f"Subject {r['subject']} not in entities")
        if r["object"] not in entity_ids:
            errors.append(f"Object {r['object']} not in entities")
    print(f"[OK] {len(rels)} relationships, {len(errors)} errors" if not errors else f"[ERROR] {len(errors)} issues")
    return len(errors) == 0

def main():
    print("\n=== Turing KG Validator ===\n")
    success = validate_entities() and validate_relationships()
    print(f"\nValidation {'PASSED' if success else 'FAILED'}")
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())
