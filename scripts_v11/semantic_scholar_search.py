#!/usr/bin/env python3
"""Semantic Scholar bulk search for all concept groups (replaces the two-query prototype s2_search.py).
API: GET https://api.semanticscholar.org/graph/v1/paper/search/bulk  (text matched, stemmed, in title and abstract).
Needs Python 3.9+ only (no packages). Optional free key: environment variable S2_API_KEY.
Usage: python semantic_scholar_search.py [--out semantic_scholar] [--only G2c,P2]
Guarantees: every page is saved as raw JSON; HTTP 429/5xx and network errors are retried with exponential backoff and jitter;
a query that still fails is logged as FAILED and the script exits with status 1; the number of records is compared with the total
reported by the API and any difference is logged (the API documents this total as an estimate). A finished query is skipped on re-run.
Literal entries: the index is stemmed, so records are kept only if a problem term and a context term occur literally in
title or abstract; what was removed, and records whose abstract the API withholds, are counted in the log."""
import argparse, csv, datetime, json, os, random, re, sys, time, urllib.error, urllib.parse, urllib.request
from strategy import S, s2
URL = "https://api.semanticscholar.org/graph/v1/paper/search/bulk"
FIELDS = "title,abstract,year,venue,externalIds,publicationTypes,citationCount,authors,url,fieldsOfStudy"
YEARS = "2010-2026"; now = lambda: datetime.datetime.now().isoformat(timespec="seconds")

def call(params, key, tries=14):
    req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(params), headers={"x-api-key": key} if key else {})
    wait, err = 2.0, None
    for n in range(1, tries + 1):
        try:
            with urllib.request.urlopen(req, timeout=90) as r: return json.load(r), n
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}"
            if e.code not in (429, 500, 502, 503, 504): raise RuntimeError(err + " " + e.read().decode("utf-8", "replace")[:300])
            ra = e.headers.get("Retry-After"); pause = float(ra) if ra and ra.isdigit() else wait
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as e: err, pause = repr(e)[:200], wait
        time.sleep(pause + random.uniform(0, 1)); wait = min(wait * 1.7, 60)
    raise RuntimeError(f"{err} after {tries} attempts")

norm = lambda t: re.sub(r"[\s\-‐‑–]+", " ", (t or "").lower())
def literal(p, prob, ctx):
    t = norm(p.get("title")) + " . " + norm(p.get("abstract")); has = lambda x: re.search(r"\b" + re.escape(norm(x)), t)
    return any(map(has, prob)) and (not ctx or any(map(has, ctx)))

def main():
    a = argparse.ArgumentParser(); a.add_argument("--out", default="semantic_scholar"); a.add_argument("--only", default=""); a = a.parse_args()
    key = os.environ.get("S2_API_KEY", ""); raw = os.path.join(a.out, "raw"); os.makedirs(raw, exist_ok=True)
    logp = os.path.join(a.out, "query_log.csv"); new = not os.path.exists(logp); lf = open(logp, "a", newline="", encoding="utf-8"); log = csv.writer(lf)
    if new: log.writerow("id group layer query years started finished status total_reported records_retrieved difference duplicate_ids pages attempts removed_not_literal kept no_abstract".split())
    failed = []
    for qid, group, layer, prob, ctx, lit, _ in S:
        if a.only and qid not in a.only.split(","): continue
        done = os.path.join(raw, qid + ".json")
        if os.path.exists(done): continue
        query, t0, rows, token, total, pages, att = s2(prob, ctx), now(), [], None, None, 0, 0
        try:
            while True:
                par = {"query": query, "year": YEARS, "fields": FIELDS}
                if token: par["token"] = token
                d, n = call(par, key); att += n; pages += 1; total = d.get("total", 0) if total is None else total
                rows += d.get("data") or []; token = d.get("token")
                time.sleep(1.1)
                if not token or not d.get("data"): break
            status = "OK" if len(rows) == total else "COUNT DIFFERS FROM ESTIMATE"
        except RuntimeError as e: status = "FAILED: " + str(e); failed.append(qid)
        kept = [p for p in rows if not lit or literal(p, prob, ctx)]
        for p in rows: p["_kept"] = (not lit) or literal(p, prob, ctx)
        if not status.startswith("FAILED"): json.dump({"id": qid, "query": query, "years": YEARS, "retrieved_at": now(), "total": total, "data": rows}, open(done, "w", encoding="utf-8"), ensure_ascii=False)
        log.writerow([qid, group, layer, query, YEARS, t0, now(), status, total, len(rows), len(rows) - (total or 0), len(rows) - len({p["paperId"] for p in rows}), pages, att, len(rows) - len(kept), len(kept), sum(not p.get("abstract") for p in kept)]); lf.flush()
        print(qid, status, "reported", total, "retrieved", len(rows), "kept", len(kept), "attempts", att, flush=True)
    with open(os.path.join(a.out, "records.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("query_id paperId corpusId doi arxiv title year venue types citations has_abstract kept url".split())
        for s in S:
            fn = os.path.join(raw, s[0] + ".json")
            if os.path.exists(fn):
                for p in json.load(open(fn, encoding="utf-8"))["data"]:
                    e = p.get("externalIds") or {}; w.writerow([s[0], p["paperId"], e.get("CorpusId"), e.get("DOI"), e.get("ArXiv"), p.get("title"), p.get("year"), p.get("venue"), ";".join(p.get("publicationTypes") or []), p.get("citationCount"), bool(p.get("abstract")), p["_kept"], p.get("url")])
    if failed: sys.exit("INCOMPLETE, failed queries: " + ", ".join(failed) + " (run again to retry only these)")
if __name__ == "__main__": main()
