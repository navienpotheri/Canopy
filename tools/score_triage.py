"""Score triage predictions against the hand-labelled answer key.

    python tools/score_triage.py --pred data/classified/gold_pred.jsonl

Reports three numbers, each on all papers and on the papers not marked uncertain:
  on-topic   did it separate on-topic from off-topic
  kind       exact match on kind
  classes    micro precision / recall over failure-class tags (on-topic gold papers)
"""
import argparse
import json
from collections import Counter


def load(path):
    rows = {}
    for l in open(path, encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            if "error" not in r:
                rows[r["arxiv_id"]] = r  # last good row wins
    return rows


def score(gold, pred, ids):
    n = len(ids)
    topic = sum((gold[i]["kind"] == "off-topic") == (pred[i]["kind"] == "off-topic") for i in ids)
    kind = sum(gold[i]["kind"] == pred[i]["kind"] for i in ids)
    tp = fp = fn = 0
    for i in ids:
        if gold[i]["kind"] == "off-topic":
            continue
        g, p = set(gold[i]["failure_classes"]), set(pred[i]["failure_classes"])
        tp += len(g & p); fp += len(p - g); fn += len(g - p)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    return {"n": n, "on_topic": f"{topic}/{n} = {topic/n:.1%}", "kind": f"{kind}/{n} = {kind/n:.1%}",
            "class_precision": f"{tp}/{tp+fp} = {prec:.1%}", "class_recall": f"{tp}/{tp+fn} = {rec:.1%}"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", default="eval/triage/gold_labels.jsonl")
    ap.add_argument("--pred", required=True)
    ap.add_argument("--show-misses", action="store_true")
    a = ap.parse_args()
    gold, pred = load(a.gold), load(a.pred)
    ids = [i for i in gold if i in pred]
    print(f"{len(gold)} gold, {len(ids)} with predictions, {len(gold) - len(ids)} missing")
    print("all      ", json.dumps(score(gold, pred, ids)))
    sure = [i for i in ids if not gold[i].get("uncertain")]
    print("certain  ", json.dumps(score(gold, pred, sure)))
    conf = Counter((gold[i]["kind"], pred[i]["kind"]) for i in ids if gold[i]["kind"] != pred[i]["kind"])
    print("kind confusions (gold -> predicted):")
    for (g, p), c in conf.most_common():
        print(f"  {c:3d}  {g} -> {p}")
    if a.show_misses:
        for i in ids:
            if gold[i]["kind"] != pred[i]["kind"]:
                print(f"{i} | {gold[i]['title'][:80]} | gold {gold[i]['kind']} | pred {pred[i]['kind']} | {pred[i].get('reason','')}")


if __name__ == "__main__":
    main()
