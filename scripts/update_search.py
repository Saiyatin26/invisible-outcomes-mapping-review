# Update search (with API key): (1) run Q31 exact "performative prediction"; (2) re-run every active query
# WITHOUT the language filter to recover records lacking a language tag. New records are saved for screening.
# Usage: python update_search.py <scripts_dir> <data_dir>
import sys, os, json, csv, datetime, time
sys.path.insert(0, sys.argv[1]); data = sys.argv[2]
from queries import Q, FIELD, SUPERSEDED
from net import get_json, has_openalex_key
assert has_openalex_key(), "no API key file"
SEL = "id,doi,title,publication_year,type,primary_location,authorships,cited_by_count,abstract_inverted_index,language"
FILTER_NOLANG = "from_publication_date:2010-01-01,type:article|preprint|review|book-chapter|conference-paper"
log = open(os.path.join(data, "search_log.csv"), "a", newline="", encoding="utf-8"); w = csv.writer(log)
def fetch(q, field, filt, cap=1000):
    recs, cursor, total = [], "*", None
    while cursor and len(recs) < cap:
        j = get_json("https://api.openalex.org/works", {"filter": filt + "," + field + ":" + q, "per-page": 200, "cursor": cursor, "select": SEL})
        if "meta" not in j: raise RuntimeError(str(j)[:300])
        total = j["meta"]["count"]; recs += j["results"]; cursor = j["meta"].get("next_cursor")
        if not j["results"]: break
        time.sleep(0.2)
    return total, recs
out = {}
for i, (g, q) in enumerate(Q):
    key = f"Q{i:02d}"
    if key in SUPERSEDED: continue
    field = FIELD.get(i, "title_and_abstract.search")
    total, recs = fetch(q, field, FILTER_NOLANG)
    out[key] = {"group": g, "query": q, "field": field, "total": total, "results": recs}
    w.writerow([datetime.datetime.now().isoformat(timespec="seconds"), "OpenAlex (API key)", g, field + ": " + q, FILTER_NOLANG, f"update-run {key} no-language-filter ({len(recs)} retrieved)", total]); log.flush()
    print(key, g, total, len(recs))
json.dump(out, open(os.path.join(data, "update_raw.json"), "w", encoding="utf-8"))
