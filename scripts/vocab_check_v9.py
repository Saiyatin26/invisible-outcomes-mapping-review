# Usage: python vocab_check_v9.py <data_dir>
# Diagnostic (16 Dec 2026): runs the four vocabularies missing from the search on OpenAlex with the
# filter of the main search and reports how many records the review already held at that time.
# Became the supplementary search: the new records were screened in supp_screen_v10.txt.
import sys, os, csv, json, re, datetime, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from net import get_json
FILTER = "from_publication_date:2010-01-01,type:article|preprint|review|book-chapter|conference-paper"  # as in update_search.py
D = sys.argv[1]
V = [("ULTR", '"unbiased learning to rank"'), ("CLTR", '"counterfactual learning to rank"'),
     ("Delayed feedback", '"delayed feedback" AND "conversion rate"'),
     ("Apple tasting", '"apple tasting" AND (learning OR feedback)')]
nt = lambda t: re.sub(r"[^a-z0-9]+", "", (t or "").lower())
nd = lambda d: (d or "").lower().replace("https://doi.org/", "").strip()
ret = json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))
inc = list(csv.DictReader(open(os.path.join(D, "included_studies.csv"), encoding="utf-8-sig")))
def keys(rows): return ({nt(r["title"]) for r in rows} | {nd(r.get("doi")) for r in rows}) - {""}
RK, IK = keys(ret), keys(inc)
rows, log = {}, []
for name, q in V:
    recs, page = [], 1
    while True:
        j = get_json("https://api.openalex.org/works", {"filter": FILTER + ",title_and_abstract.search.exact:" + q, "per-page": 200, "page": page,
                     "select": "id,doi,title,publication_year,type,cited_by_count,abstract_inverted_index"})
        if "meta" not in j: sys.exit(str(j)[:300])
        recs += j["results"]; page += 1
        if not j["results"] or len(recs) >= j["meta"]["count"]: break
        time.sleep(1)
    log.append([datetime.datetime.now().isoformat(timespec="seconds"), "OpenAlex", name, "title_and_abstract.search.exact: " + q, FILTER, j["meta"]["count"]])
    for r in recs:
        k = nt(r["title"]) or r["id"]
        e = rows.setdefault(k, dict(vocabulary=[], openalex_id=r["id"], doi=r["doi"] or "", year=r["publication_year"], type=r["type"], title=r["title"], cited_by=r["cited_by_count"], abstract="yes" if r["abstract_inverted_index"] else "no"))
        if name not in e["vocabulary"]: e["vocabulary"].append(name)
for k, e in rows.items():
    e["in_review"] = "included" if k in IK or nd(e["doi"]) in IK else ("retrieved, not included" if k in RK or nd(e["doi"]) in RK else "not retrieved")
with open(os.path.join(D, "vocab_check_log_v9.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["timestamp", "database", "vocabulary", "query", "filters", "hits"]); w.writerows(log)
with open(os.path.join(D, "vocab_check_v9.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(next(iter(rows.values())))); w.writeheader()
    for e in sorted(rows.values(), key=lambda e: -e["cited_by"]): w.writerow({**e, "vocabulary": "; ".join(e["vocabulary"])})
for name in [v[0] for v in V] + ["ALL"]:
    s = [e for e in rows.values() if name == "ALL" or name in e["vocabulary"]]
    print(name, len(s), {x: sum(e["in_review"] == x for e in s) for x in ("included", "retrieved, not included", "not retrieved")})
