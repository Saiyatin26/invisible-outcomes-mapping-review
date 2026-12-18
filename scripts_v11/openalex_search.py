"""OpenAlex: runs the expansion and probe entries of strategy.py (core and supplementary layers were run on 9-10 and 16 December; raw files review_data/raw, update_raw.json, supp_raw_v10.json).
Usage: python openalex_search.py <folder with net.py>"""
import csv, datetime, json, os, sys, time
sys.path.insert(0, sys.argv[1]); from net import get_json; from strategy import S, openalex
F = "from_publication_date:2010-01-01,type:article|preprint|review|book-chapter|conference-paper"
SEL = "id,doi,title,publication_year,type,language,primary_location,authorships,cited_by_count,abstract_inverted_index,biblio"
os.makedirs("openalex/raw", exist_ok=True); new = not os.path.exists("openalex/query_log.csv")
lf = open("openalex/query_log.csv", "a", newline="", encoding="utf-8"); log = csv.writer(lf)
if new: log.writerow("id group layer field query filter started finished total_reported records_retrieved status".split())
for qid, g, layer, p, c, lit, _ in S:
    if layer not in ("expansion", "probe") or os.path.exists(f"openalex/raw/{qid}.json"): continue
    fld = "title_and_abstract.search.exact" if lit else "title_and_abstract.search"; query = openalex(p, c); t0 = datetime.datetime.now().isoformat(timespec="seconds")
    rows, cur, total, fails = [], "*", None, 0
    while cur:
        j = get_json("https://api.openalex.org/works", {"filter": f"{F},{fld}:{query}", "per-page": 200, "cursor": cur, "select": SEL})
        if "meta" not in j:
            fails += 1
            if fails > 8: sys.exit(qid + " FAILED " + str({k: j[k] for k in j if k != 'api_key'})[:300])
            time.sleep(3 * fails); continue
        total = j["meta"]["count"]; rows += j["results"]; cur = j["meta"].get("next_cursor") if j["results"] else None
    json.dump({"id": qid, "query": query, "field": fld, "filter": F, "total": total, "results": rows}, open(f"openalex/raw/{qid}.json", "w", encoding="utf-8"), ensure_ascii=False)
    log.writerow([qid, g, layer, fld, query, F, t0, datetime.datetime.now().isoformat(timespec="seconds"), total, len(rows), "OK" if total == len(rows) else "PARTIAL"]); lf.flush(); print(qid, total, len(rows), flush=True)
