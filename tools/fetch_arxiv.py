"""Fetch arXiv metadata for a query, 2016 to now, into a JSONL file.

Usage:
    python tools/fetch_arxiv.py --query 'all:"prompt injection" OR all:jailbreak' --out data/raw/attack_slice.jsonl

Uses the arXiv API (https://export.arxiv.org/api/query). Pages 100 results at a
time and waits 3 seconds between requests, as arXiv asks API clients to do.
Stores metadata only (id, title, abstract, dates, categories, url), not full text.
"""
import argparse
import json
import os
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

API = "https://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom", "os": "http://a9.com/-/spec/opensearch/1.1/"}
PAGE = 100
DELAY = 3.0
USER_AGENT = "canopy-research-pipeline/0.1 (contact: project maintainer)"


def fetch_page(query, start):
    params = {
        "search_query": query,
        "start": start,
        "max_results": PAGE,
        "sortBy": "submittedDate",
        "sortOrder": "ascending",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def parse(xml_bytes):
    root = ET.fromstring(xml_bytes)
    total = int(root.findtext("os:totalResults", default="0", namespaces=NS))
    records = []
    for entry in root.findall("a:entry", NS):
        entry_id = entry.findtext("a:id", default="", namespaces=NS)
        if entry_id.endswith("/api/errors") or not entry_id:
            continue
        records.append({
            "arxiv_id": entry_id.rsplit("/", 1)[-1],
            "url": entry_id,
            "title": " ".join((entry.findtext("a:title", default="", namespaces=NS)).split()),
            "abstract": " ".join((entry.findtext("a:summary", default="", namespaces=NS)).split()),
            "published": entry.findtext("a:published", default="", namespaces=NS),
            "updated": entry.findtext("a:updated", default="", namespaces=NS),
            "categories": [c.get("term") for c in entry.findall("a:category", NS)],
        })
    return total, records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--since", default="2016-01-01")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    start, total, kept = 0, None, 0
    with open(args.out, "w", encoding="utf-8") as out:
        while total is None or start < total:
            total, records = parse(fetch_page(args.query, start))
            for rec in records:
                if rec["published"][:10] >= args.since:
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    kept += 1
            print(f"start={start} total={total} kept_so_far={kept}", flush=True)
            start += PAGE
            if not records:
                break
            time.sleep(DELAY)
    print(f"done: {kept} records written to {args.out}")


if __name__ == "__main__":
    main()
