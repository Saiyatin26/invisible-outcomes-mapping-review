# Optional: restore the abstracts omitted from the public data by downloading them from OpenAlex.
# Usage: python scripts/fetch_abstracts.py   (set OPENALEX_API_KEY if OpenAlex requires a key)
# Afterwards analysis_v5.py re-derives the application domains and fairness_v5.py can be re-run.
# OpenAlex may have changed or removed some abstracts since the search of 9-10 December 2026.
import json, os, time
from net import get_json
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "review_data", "deduplicated_v2.json")
recs = json.load(open(P, encoding="utf-8"))
need = {r["id"].rsplit("/", 1)[-1]: r for r in recs if r["has_abstract"] and not r.get("abstract")}
by_doi = {r["doi"].lower(): r for r in need.values() if r.get("doi")}
ids = list(need)
for i in range(0, len(ids), 50):
    out = get_json("https://api.openalex.org/works", {"filter": "openalex:" + "|".join(ids[i:i + 50]), "select": "id,doi,abstract_inverted_index", "per-page": 50})
    for w in out.get("results", []):
        inv = w.get("abstract_inverted_index") or {}
        pos = sorted((p, t) for t, ps in inv.items() for p in ps)
        rec = need.get(w["id"].rsplit("/", 1)[-1]) or by_doi.get((w.get("doi") or "").lower())  # OpenAlex merges some records
        if rec and pos:
            rec["abstract"] = " ".join(t for _, t in pos)
    time.sleep(0.2)
for r in recs: r.setdefault("abstract", "")
json.dump(recs, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("abstracts restored:", sum(1 for r in recs if r.get("abstract")), "of", sum(1 for r in recs if r["has_abstract"]))
