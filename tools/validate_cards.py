"""Validate every method card against the schema and against the registry.

    python tools/validate_cards.py

Exits non-zero if any card is invalid. Checks beyond the schema: the file name matches the id,
ids are unique, measured rates equal hits / n, relations point at cards that exist, and a card's
implementation exists in the registry and points back at that card.
"""
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


def load_cards():
    return {p: yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "cards").glob("*.yaml"))}


def main():
    schema = json.loads((ROOT / "schema" / "card.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    registry = yaml.safe_load((ROOT / "registry" / "implementations.yaml").read_text(encoding="utf-8"))
    impls = {e["id"]: e for e in registry["implementations"]}
    cards = load_cards()
    ids = [c.get("id") for c in cards.values()]
    errors = []

    for path, card in cards.items():
        def err(msg):
            errors.append(f"{path.name}: {msg}")

        for e in validator.iter_errors(card):
            err(f"{'/'.join(str(x) for x in e.path) or '(root)'}: {e.message}")
        cid = card.get("id")
        if path.stem != cid:
            err(f"file name does not match id {cid}")
        if ids.count(cid) > 1:
            err(f"duplicate id {cid}")
        for run in card.get("verification", {}).get("runs", []):
            if run["hits"] > run["n"]:
                err(f"run on {run['dataset']}: hits exceed n")
            elif abs(100 * run["hits"] / run["n"] - run["measured"]) > 0.01:
                err(f"run on {run['dataset']}: measured {run['measured']} is not hits/n")
        for rel, targets in card.get("relations", {}).items():
            for t in targets:
                if t not in ids:
                    err(f"relations.{rel} names unknown card {t}")
        impl = card.get("canopy", {}).get("implementation")
        if impl and impl not in impls:
            err(f"implementation {impl} is not in the registry")
        if impl and impl in impls and impls[impl]["card"] != cid:
            err(f"registry entry {impl} points at {impls[impl]['card']}, not this card")

    for impl_id, entry in impls.items():
        if entry["card"] not in ids:
            errors.append(f"registry: {impl_id} names unknown card {entry['card']}")

    for line in errors:
        print(line)
    print(f"{len(cards)} cards, {len(impls)} implementations, {len(errors)} errors")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
