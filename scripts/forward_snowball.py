# Forward citation searching via OpenAlex (requires API key). For every database-included study, retrieve works that cite it.
# Candidates = citing works (2010+, eligible types) not already retrieved, that cite >= THRESH included studies.
# Usage: python forward_snowball.py <scripts_dir> <data_dir>
import sys, os, json, time, collections, re
sys.path.insert(0, sys.argv[1]); D = sys.argv[2]
from net import get_json, has_openalex_key
assert has_openalex_key()
THRESH = 3
d2 = {r["sid"]: r for r in json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))}
old_inc = {int(l.split(",")[0]) for l in list(open(os.path.join(D, "included_after_abstract_screen.csv"), encoding="utf-8"))[1:]}
new_inc = set(int(x.split(":")[0]) for l in open(os.path.join(D, "manual_codes_v2_new.txt")) if not l.startswith("#") for x in l.split())
inc = sorted(old_inc | new_inc)
known_ids = {r["id"] for r in d2.values()}
cnt = collections.Counter(); meta = {}; log = []
for i, s in enumerate(inc):
    wid = d2[s]["id"].split("/")[-1]
    cursor = "*"; got = 0
    while cursor and got < 2000:
        j = get_json("https://api.openalex.org/works", {"filter": f"cites:{wid},from_publication_date:2010-01-01,type:article|preprint|review|book-chapter|conference-paper",
                                                          "per-page": 200, "cursor": cursor, "select": "id,doi,title,publication_year,type,cited_by_count"})
        if "meta" not in j:
            print("ERR", s, str(j)[:200]); break
        for r in j["results"]:
            cnt[r["id"]] += 1; meta[r["id"]] = r
        got += len(j["results"]); cursor = j["meta"].get("next_cursor")
        if not j["results"]: break
        time.sleep(0.1)
    log.append((s, wid, got))
    if i % 50 == 0: print(i, "/", len(inc), "citing so far:", len(cnt), flush=True)
cand = [meta[k] | {"n_included_cited": v} for k, v in cnt.items() if v >= THRESH and k not in known_ids]
json.dump({"log": log, "n_distinct_citing": len(cnt), "candidates": sorted(cand, key=lambda r: -r["n_included_cited"])},
          open(os.path.join(D, "forward_snowball.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("included sources:", len(inc), "| distinct citing works:", len(cnt), "| candidates (>=%d, new):" % THRESH, len(cand))
