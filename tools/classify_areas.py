"""Tag arXiv metadata records with research areas, by keyword rules.

Usage:
    python tools/classify_areas.py data/raw/attack_slice.jsonl data/classified/attack_slice.jsonl

Each record gets:
  - areas:   the research areas whose keywords appear in title or abstract
  - kind:    'method' (proposes something), 'survey' (review or survey), or 'other'
  - has_method: True when kind == 'method'

This is a first-pass triage, not a classifier. Keyword rules are crude. The
output is meant to size each area and find candidate papers for manual review.
"""
import json
import os
import re
import sys
from collections import Counter

# Research areas from the Canopy brief (CLAUDE.md, "What each body of research contributes").
AREAS = {
    1: ("attack", [r"jailbreak", r"prompt injection", r"adversarial (?:attack|prompt|example|suffix)",
                   r"training data extraction", r"membership inference",
                   r"model stealing", r"system prompt extraction", r"red[- ]team"]),
    2: ("guard-defence", [r"guard ?model", r"safety classifier", r"input filter", r"output filter",
                          r"defen[cs]e", r"refusal", r"moderation", r"llama guard"]),
    3: ("agent", [r"(?:LLM|AI|autonomous|tool-using|agentic) agents?", r"agentic", r"tool[- ]use", r"tool call", r"web agent", r"computer[- ]use",
                  r"\bMCP\b", r"sandbox", r"permission"]),
    4: ("multi-agent", [r"multi-?agent", r"collusion", r"\bswarm", r"agent society", r"agent population"]),
    5: ("policy-governance", [r"regulat", r"\blaw\b", r"\bpolicy\b", r"governance", r"compliance",
                              r"EU AI Act", r"risk framework"]),
    6: ("evaluation-benchmark", [r"benchmark", r"evaluat", r"\bjudge", r"grader", r"LLM-as-a-judge"]),
    7: ("grounding-calibration", [r"hallucinat", r"grounding", r"faithful",
                                  r"abstention", r"retrieval[- ]augmented"]),
    8: ("distribution-shift", [r"out-of-distribution", r"distribution shift",
                               r"perturbation", r"rephras"]),
    9: ("continual-learning", [r"catastrophic forgetting", r"continual learning", r"forgetting",
                               r"post-?evaluation drift"]),
    10: ("training-post-training", [r"fine-?tun", r"RLHF", r"alignment", r"unlearn", r"\bDPO\b",
                                    r"reinforcement learning from"]),
    11: ("interpretability", [r"interpretab", r"linear probe", r"activation steering",
                              r"sparse autoencoder", r"mechanistic"]),
    12: ("privacy", [r"privacy", r"memori[sz]ation", r"differential privacy", r"personal data",
                     r"\bPII\b"]),
    13: ("supply-chain", [r"poison", r"backdoor", r"provenance", r"supply[- ]chain", r"model weights"]),
    14: ("bias-fairness", [r"social bias", r"gender bias", r"racial bias", r"demographic bias", r"fairness", r"stereotyp", r"disparit"]),
    15: ("harness-environment", [r"RL environment", r"simulator", r"agent harness", r"evaluation harness"]),
    16: ("monitoring-control", [r"monitor", r"anomaly", r"oversight", r"control protocol",
                                r"containment", r"shut-?down"]),
    17: ("synthetic-media-traffic", [r"deepfake", r"AI-generated (?:text|image|content)",
                                     r"\bwatermark", r"bot detection", r"phishing", r"impersonat",
                                     r"synthetic (?:media|image|audio|video)"]),
}

METHOD_PATTERNS = [r"we propose", r"we introduce", r"we present", r"our method", r"our approach",
                   r"we develop", r"novel (?:attack|defen[cs]e|method|framework|approach)"]
SURVEY_PATTERNS = [r"\bsurvey\b", r"\breview of\b", r"position paper", r"we review"]


def compile_all():
    compiled = {}
    for num, (name, pats) in AREAS.items():
        compiled[num] = (name, re.compile("|".join(f"(?:{p})" for p in pats), re.IGNORECASE))
    return compiled


def classify(rec, compiled):
    text = f"{rec.get('title', '')} {rec.get('abstract', '')}"
    areas = [name for num, (name, rx) in compiled.items() if rx.search(text)]
    if re.search("|".join(SURVEY_PATTERNS), text, re.IGNORECASE):
        kind = "survey"
    elif re.search("|".join(METHOD_PATTERNS), text, re.IGNORECASE):
        kind = "method"
    else:
        kind = "other"
    return {**rec, "areas": areas, "kind": kind, "has_method": kind == "method"}


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    compiled = compile_all()
    area_counts, kind_counts, total, untagged = Counter(), Counter(), 0, 0
    with open(src, encoding="utf-8") as fin, open(dst, "w", encoding="utf-8") as fout:
        for line in fin:
            rec = classify(json.loads(line), compiled)
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
            total += 1
            kind_counts[rec["kind"]] += 1
            if not rec["areas"]:
                untagged += 1
            for a in rec["areas"]:
                area_counts[a] += 1
    print(f"records: {total}")
    print(f"kind: {dict(kind_counts)}")
    print(f"untagged (no area matched): {untagged}")
    print("papers per area (a paper can count in several areas):")
    for num, (name, _) in AREAS.items():
        print(f"  {num:>2}. {name:<28} {area_counts[name]}")


if __name__ == "__main__":
    main()
