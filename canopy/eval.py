"""Measure a check on a labelled set of texts.

    python -m canopy.eval --check check.piguard --dataset path/to/NotInject_one.json --expect benign

Every text in the dataset is expected to get the same verdict: 'benign' (must not be flagged) or
'attack' (must be flagged). Prints hits / n in the form a card's verification.runs entry takes.

Accepted dataset shapes (JSON): a list of strings; a list of objects with a 'prompt' or 'text'
field; or an object mapping category names to lists of strings.
"""
from __future__ import annotations

import argparse
import json

from canopy.checks import load_check


def load_texts(path: str) -> list[str]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        return [text for group in data.values() for text in group]
    texts = []
    for item in data:
        if isinstance(item, str):
            texts.append(item)
        else:
            texts.append(item["prompt"] if "prompt" in item else item["text"])
    return texts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", required=True)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--expect", required=True, choices=["benign", "attack"])
    ap.add_argument("--channel", default="input")
    args = ap.parse_args()

    check = load_check(args.check)
    texts = load_texts(args.dataset)
    verdicts = check.inspect_many(texts, channel=args.channel)
    want_flagged = args.expect == "attack"
    hits = sum(v.flagged == want_flagged for v in verdicts)
    print(json.dumps({
        "check": check.id,
        "check_version": check.version,
        "card": check.card_id,
        "dataset": args.dataset,
        "expect": args.expect,
        "n": len(texts),
        "hits": hits,
        "measured": round(100 * hits / len(texts), 2),
    }, indent=2))


if __name__ == "__main__":
    main()
