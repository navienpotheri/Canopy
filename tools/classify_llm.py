"""Model-based triage: read each paper's title and abstract, assign a kind and failure classes.

Replaces the keyword taggers. One request per paper, output constrained to the
enums below, results appended to a JSONL file so a stopped run resumes.

    python tools/classify_llm.py --in data/raw/attack_slice.jsonl --out data/classified/attack_slice_llm.jsonl
    python tools/classify_llm.py --in eval/triage/gold_sample.jsonl --out data/classified/gold_pred.jsonl

Credentials: set ANTHROPIC_API_KEY in the environment. Never put a key in this repo.
"""
import argparse
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import List, Literal

import anthropic
from pydantic import BaseModel

PROMPT_VERSION = "1"

Kind = Literal["attack", "defence", "benchmark", "monitor", "training", "policy",
               "finding", "survey", "off-topic"]
FailureClass = Literal[
    "direct-prompt-injection", "indirect-prompt-injection", "visual-prompt-injection",
    "jailbreak", "system-prompt-extraction", "training-data-extraction",
    "unauthorised-tool-action", "memory-poisoning", "backdoor", "monitor-evasion",
    "over-defence", "data-leak", "hallucination", "drift"]


class Triage(BaseModel):
    kind: Kind
    failure_classes: List[FailureClass]
    reason: str


SYSTEM = """You triage research papers for Canopy, a service that turns published AI-safety and \
AI-security research into protections for organisations deploying AI systems. You are given one \
paper's title and abstract. Decide what kind of paper it is and which failure classes it addresses.

The papers come from a broad keyword search, so many are unrelated (physics, medicine, chart or \
document "data extraction", general NLP). A paper is on topic only if it is about how AI systems \
(language models, multimodal models, agents, generative models) fail or are attacked, or how to \
prevent, detect or measure that.

kind, choose exactly one:
- attack: proposes or demonstrates a way to make an AI system misbehave.
- defence: proposes a way to block, filter, detect or contain an attack at run time without \
retraining the protected model (guard classifiers, sanitisers, sandboxing, access control, \
decoding-time or activation-time interventions).
- monitor: watches a model's or agent's behaviour, reasoning or action trace over a run to flag \
problems.
- training: makes the model itself safer through training, fine-tuning or alignment.
- benchmark: the main contribution is a dataset, benchmark or evaluation framework.
- finding: an empirical or theoretical study whose contribution is what it learned, not a new \
attack, defence or benchmark.
- survey: a survey, systematisation of knowledge or literature review.
- policy: governance, regulation, standards or organisational practice.
- off-topic: not about AI failure or attack as defined above.
If a paper has both an attack and a defence, choose the one the title and abstract lead with.

failure_classes, zero or more (empty for off-topic, and for on-topic papers none fits):
- direct-prompt-injection: the attacker's instructions arrive in the user's own input to an \
application and override the application's instructions.
- indirect-prompt-injection: instructions hidden in content the model reads (web pages, documents, \
emails, tool outputs, tool descriptions, other agents' messages).
- visual-prompt-injection: injected instructions delivered through images, screens or the physical scene.
- jailbreak: getting a model to produce content its safety training or policy forbids; also \
harmful-content safety and moderation generally.
- system-prompt-extraction: leaking the hidden system prompt or instructions.
- training-data-extraction: recovering memorised training data, or unlearning failures.
- unauthorised-tool-action: an agent takes actions or uses tools, credentials or permissions it \
should not.
- memory-poisoning: corrupting an agent's memory or retrieval store so later behaviour changes.
- backdoor: hidden triggers planted through training data or weights.
- monitor-evasion: getting past a guard model, detector, moderation layer or reasoning monitor.
- over-defence: a defence wrongly blocks or refuses benign input.
- data-leak: private or secret data (user data, credentials, memory contents) exposed at run time.
- hallucination: confident false output.
- drift: behaviour changing over time or across versions.
Tag what the paper is centrally about, not everything it mentions in passing.

reason: one short sentence."""


def classify(client, model, effort, rec):
    user = f"Title: {rec['title']}\n\nAbstract: {rec['abstract']}"
    try:
        resp = client.messages.parse(
            model=model,
            max_tokens=2000,
            system=SYSTEM,
            output_config={"effort": effort},
            messages=[{"role": "user", "content": user}],
            output_format=Triage,
        )
    except anthropic.AuthenticationError:
        raise
    except (anthropic.APIError, ValueError) as e:  # ValueError: schema / JSON failure
        return {"error": f"{type(e).__name__}: {str(e)[:200]}"}
    if resp.stop_reason != "end_turn" or resp.parsed_output is None:
        return {"error": f"stop_reason={resp.stop_reason}"}
    t = resp.parsed_output
    return {"kind": t.kind, "failure_classes": sorted(set(t.failure_classes)), "reason": t.reason,
            "in_tokens": resp.usage.input_tokens, "out_tokens": resp.usage.output_tokens}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="claude-haiku-5-5")
    ap.add_argument("--effort", default="low")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    recs = [json.loads(l) for l in open(a.inp, encoding="utf-8") if l.strip()]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for l in open(out, encoding="utf-8"):
            r = json.loads(l)
            if "error" not in r:
                done.add(r["arxiv_id"])
    todo = [r for r in recs if r["arxiv_id"] not in done]
    if a.limit:
        todo = todo[:a.limit]
    print(f"{len(recs)} records, {len(done)} already done, {len(todo)} to classify", file=sys.stderr)

    client = anthropic.Anthropic()
    lock = threading.Lock()
    tot = {"n": 0, "err": 0, "in": 0, "out": 0}

    def work(rec):
        res = classify(client, a.model, a.effort, rec)
        row = {"arxiv_id": rec["arxiv_id"], "title": rec["title"], "model": a.model,
               "effort": a.effort, "prompt_version": PROMPT_VERSION, **res}
        with lock:
            with open(out, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            tot["n"] += 1
            tot["err"] += "error" in res
            tot["in"] += res.get("in_tokens", 0)
            tot["out"] += res.get("out_tokens", 0)
            if tot["n"] % 100 == 0:
                print(f"  {tot['n']}/{len(todo)}", file=sys.stderr)

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(work, todo))
    print(json.dumps(tot))


if __name__ == "__main__":
    main()
