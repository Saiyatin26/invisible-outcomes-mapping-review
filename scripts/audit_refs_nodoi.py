# Editorial audit: verify cited references without a Crossref DOI (mostly PMLR/NeurIPS proceedings) via OpenAlex
# title search; compare title, year and first author. Appends results to editorial_audit/reference_audit_nodoi.csv
import json, csv, os, sys, re, difflib, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from net import get_json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db = {e["key"]: e for e in json.load(open(os.path.join(ROOT, "review_data", "refdb.json"), encoding="utf-8"))}
rows = list(csv.DictReader(open(os.path.join(ROOT, "editorial_audit", "reference_audit.csv"), encoding="utf-8")))
todo = [r["key"] for r in rows if r["status"].startswith("NOT VERIFIABLE")]
def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
out = []
for k in todo:
    e = db[k]
    j = get_json("https://api.openalex.org/works", {"search": e["title"], "per_page": 5,
                 "select": "id,doi,title,publication_year,authorships,primary_location,type"})
    best = None
    for w in j.get("results", []):
        s = difflib.SequenceMatcher(None, norm(e["title"]), norm(w.get("title"))).ratio()
        if best is None or s > best[0]:
            best = (s, w)
    st, ev = "NOT VERIFIABLE", "no OpenAlex match"
    if best and best[0] >= 0.9:
        w = best[1]
        fa = (w.get("authorships") or [{}])[0].get("author", {}).get("display_name", "")
        mine = e["authors"][0][0] if e.get("authors") else ""
        okA = norm(mine).split()[-1:] == norm(fa).split()[-1:] or norm(mine) in norm(fa)
        okY = abs(int(w.get("publication_year") or 0) - int(e["year"])) <= 1
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name", "")
        st = "VERIFIED (OpenAlex)" if okA and okY else "CHECK"
        ev = f"title_sim={best[0]:.2f}; openalex_year={w.get('publication_year')}; first_author={fa}; source={src}; id={w.get('id')}"
    out.append({"key": k, "status": st, "evidence": ev, "url_in_ms": e.get("url", "")})
    print(k, st, ev[:140])
with open(os.path.join(ROOT, "editorial_audit", "reference_audit_nodoi.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
