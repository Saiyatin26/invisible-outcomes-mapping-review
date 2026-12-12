# Editorial audit: re-verify every cited reference against Crossref / arXiv.
# Output: editorial_audit/reference_audit.csv and reference_audit_raw.json
import json, csv, re, time, difflib, unicodedata, os, sys, subprocess
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
from net import get_json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
refdb = {r["key"]: r for r in json.load(open(os.path.join(ROOT, "review_data", "refdb.json"), encoding="utf-8"))}
cited = json.load(open(os.path.join(ROOT, "review_data", "cited_references.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "editorial_audit")
RAW = os.path.join(OUT, "reference_audit_raw.json")
raw = json.load(open(RAW, encoding="utf-8")) if os.path.exists(RAW) else {}

def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

def sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()

def crossref_doi(doi):
    try:
        j = get_json(f"https://api.crossref.org/works/{doi}", {})
        return j.get("message")
    except Exception:
        return None

def crossref_search(title):
    try:
        j = get_json("https://api.crossref.org/works", {"query.bibliographic": title, "rows": 5,
                     "select": "DOI,title,author,issued,container-title,type"})
        return j.get("message", {}).get("items", [])
    except Exception:
        return []

def arxiv_id(doi):
    m = re.search(r"arxiv\.(.+)$", doi, re.I)
    return m.group(1) if m else None

def arxiv_lookup(aid):
    out = subprocess.run(["curl", "-s", "--max-time", "60", f"https://export.arxiv.org/api/query?id_list={aid}"],
                         capture_output=True).stdout.decode("utf-8", "ignore")
    try:
        root = ET.fromstring(out)
    except Exception:
        return None
    ns = {"a": "http://www.w3.org/2005/Atom"}
    e = root.find("a:entry", ns)
    if e is None or e.find("a:title", ns) is None:
        return None
    return {"title": " ".join(e.find("a:title", ns).text.split()),
            "authors": [a.find("a:name", ns).text for a in e.findall("a:author", ns)],
            "year": int(e.find("a:published", ns).text[:4])}

def cr_year(m):
    for k in ("published-print", "published-online", "issued", "published"):
        p = m.get(k, {}).get("date-parts", [[None]])
        if p and p[0] and p[0][0]:
            return p[0][0]
    return None

def fam(m):
    a = m.get("author") or []
    return a[0].get("family", a[0].get("name", "")) if a else ""

rows = []
for i, c in enumerate(cited):
    k = c["key"]; r = refdb.get(k, {})
    title = r.get("title") or c["title"]; year = r.get("year") or c["year"]
    first = (r.get("authors") or [[""]])[0][0]
    doi = (r.get("doi") or c.get("doi") or "").strip()
    if k not in raw:
        rec = {}
        if doi and not doi.lower().startswith("10.48550"):
            rec["crossref"] = crossref_doi(doi)
        elif doi:
            rec["arxiv"] = arxiv_lookup(arxiv_id(doi)); time.sleep(3)
        if not doi or doi.lower().startswith("10.48550"):
            rec["search"] = crossref_search(title)
        raw[k] = rec
        if i % 20 == 0:
            json.dump(raw, open(RAW, "w", encoding="utf-8"))
    rec = raw[k]
    status, note, pub = "", "", ""
    if "crossref" in rec:
        m = rec["crossref"]
        if not m:
            status, note = "UNVERIFIED", "DOI did not resolve in Crossref"
        else:
            t = (m.get("title") or [""])[0]; s = sim(title, t); y = cr_year(m); f = fam(m)
            fa = norm(first).split()[-1:] ; fb = norm(f).split()[-1:]
            okA = (not first) or (fa == fb) or (norm(f) in norm(first)) or (norm(first) in norm(f))
            okY = (y is None) or abs(int(y) - int(year)) <= 1
            if s >= 0.85 and okA and okY:
                status = "VERIFIED"
            elif s >= 0.85:
                status = "CHECK"
            else:
                status = "MISMATCH"
            note = f"title_sim={s:.2f}; crossref_year={y}; crossref_first_author={f}"
            if y and int(y) != int(year):
                note += f"; year differs (ms {year})"
    elif "arxiv" in rec:
        a = rec["arxiv"]
        if not a:
            status, note = "UNVERIFIED", "arXiv id not found"
        else:
            s = sim(title, a["title"])
            status = "VERIFIED (arXiv)" if s >= 0.85 else "MISMATCH"
            note = f"title_sim={s:.2f}; arxiv_year={a['year']}; arxiv_first_author={a['authors'][0] if a['authors'] else ''}"
    else:
        status = "NO DOI"
    # published version search for arXiv / no-DOI items
    if "search" in rec:
        best = None
        for it in rec["search"] or []:
            t = (it.get("title") or [""])[0]
            if it.get("DOI", "").lower().startswith("10.48550"):
                continue
            s = sim(title, t)
            if s >= 0.92 and (best is None or s > best[0]):
                best = (s, it.get("DOI"), (it.get("container-title") or [""])[0], cr_year(it), it.get("type"))
        if best:
            pub = f"10.{best[1].split('10.',1)[1]} | {best[2]} | {best[3]} | {best[4]} | sim={best[0]:.2f}"
            if status == "NO DOI":
                status = "VERIFIED (title search)"
        elif status == "NO DOI":
            status = "NOT VERIFIABLE (no DOI; no Crossref match)"
    rows.append({"key": k, "year": year, "first_author": first, "title": title, "doi": doi,
                 "meta_source": r.get("meta_source", c.get("meta_source")), "status": status,
                 "evidence": note, "published_version_candidate": pub})

json.dump(raw, open(RAW, "w", encoding="utf-8"))
with open(os.path.join(OUT, "reference_audit.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
from collections import Counter
print(Counter(r["status"] for r in rows))
print("published candidates:", sum(1 for r in rows if r["published_version_candidate"]))
