"""Tag arXiv metadata records by attack type and by defence, from title and abstract.

Usage:
    python tools/classify_attack_types.py data/raw/attack_slice.jsonl data/classified/attack_slice_types.jsonl

Each record gets:
  - types:   attack and defence types whose keywords appear (a paper can have several)
  - kind:    'method' (proposes something), 'survey', or 'other'

First-pass triage for the attack slice. Keyword rules are crude; the output sizes
each type and finds candidates for manual review. It does not replace reading.
"""
import json
import os
import re
import sys
from collections import Counter

TYPES = {
    "prompt-injection": [r"prompt[- ]injection", r"injected (?:instruction|prompt|content)",
                         r"indirect injection", r"\bpromptware\b"],
    "jailbreak": [r"jailbreak", r"red[- ]team", r"harmful (?:prompt|request|query|instruction)s?"],
    "data-extraction": [r"training data extraction", r"system prompt (?:extraction|leak)",
                        r"membership inference", r"model extraction", r"model stealing",
                        r"\bmemori[sz]ation\b", r"data leakage", r"privacy leak"],
    "agent-tool-misuse": [r"(?:LLM|AI|autonomous|tool-using|agentic) agents?.{0,40}(?:attack|injection|misuse|unsafe|compromis)",
                          r"tool[- ]call", r"computer[- ]use", r"\bMCP\b", r"privilege escalation"],
    "multimodal-attack": [r"vision[- ]language", r"multi-?modal (?:jailbreak|attack|injection)",
                          r"visual (?:prompt|adversarial|injection)", r"audio (?:jailbreak|attack)",
                          r"image-based attack", r"\bVLM\b", r"\bMLLM\b"],
    "poisoning-backdoor": [r"poison", r"backdoor", r"trojan"],
    "adversarial-input": [r"adversarial (?:attack|example|suffix|prompt)", r"gradient-based attack",
                          r"universal adversarial"],
    "defence-or-detection": [r"defen[cs]e", r"defend", r"guardrail", r"safeguard", r"firewall",
                             r"\bshield", r"detect(?:ion|ing|or)", r"filter(?:ing)?\b", r"mitigat"],
    "evaluation-benchmark": [r"benchmark", r"evaluat", r"measurement", r"audit"],
}

SURVEY = r"\bsurvey\b|\breview of\b|position paper|systematization|\bSoK\b|we review"
METHOD = r"we propose|we introduce|we present|our method|our approach|novel (?:attack|defen[cs]e|method|framework|approach)"


def compile_types():
    return {name: re.compile("|".join(f"(?:{p})" for p in pats), re.IGNORECASE)
            for name, pats in TYPES.items()}


def classify(rec, compiled):
    text = f"{rec.get('title', '')} {rec.get('abstract', '')}"
    types = [name for name, rx in compiled.items() if rx.search(text)]
    if re.search(SURVEY, text, re.IGNORECASE):
        kind = "survey"
    elif re.search(METHOD, text, re.IGNORECASE):
        kind = "method"
    else:
        kind = "other"
    return {**rec, "types": types, "kind": kind}


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    compiled = compile_types()
    counts, kinds, untyped, total = Counter(), Counter(), 0, 0
    with open(src, encoding="utf-8") as fin, open(dst, "w", encoding="utf-8") as fout:
        for line in fin:
            rec = classify(json.loads(line), compiled)
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
            total += 1
            kinds[rec["kind"]] += 1
            if not rec["types"]:
                untyped += 1
            for t in rec["types"]:
                counts[t] += 1
    print(f"records: {total}")
    print(f"kind: {dict(kinds)}")
    print(f"untyped (no type matched): {untyped}")
    print("papers per type (a paper can count in several):")
    for name in TYPES:
        print(f"  {name:<22} {counts[name]}")


if __name__ == "__main__":
    main()
