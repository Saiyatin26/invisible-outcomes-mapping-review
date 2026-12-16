# Supplementary search (16 Dec 2026): adds the screened records to deduplicated_v2.json, extraction_v8.csv and the bibliography.
# Input: supp_work_v10.json (records with abstracts, not redistributed) and supp_screen_v10.txt (decisions). Metadata from Crossref/DataCite.
import csv, json, os, re, sys, time, unicodedata, collections, urllib.request, urllib.parse, urllib.error
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "review_data"); B0 = sys.argv[1]  # folder with the data before this step
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from domain_rule_v8 import domain
W = {w["sid"]: w for w in json.load(open(os.path.join(D, "supp_work_v10.json"), encoding="utf-8"))}
d2 = json.load(open(os.path.join(B0, "deduplicated_v2.json"), encoding="utf-8"))
rows = list(csv.DictReader(open(os.path.join(B0, "extraction_v8.csv"), encoding="utf-8"))); fields = list(rows[0])
full = {}
for r in rows:
    for c in ("mechanism", "method_primary", "assumption"): full[c, r[c].split()[0]] = r[c]
full["assumption", "NA"] = "not determinable"; full["assumption", "UN"] = "not reported/unclear"
EVAL = [("real selection, real outcomes (randomized/experimental)", r"randomi[sz]ed|A/B|online experiment|field experiment|uniform data|open bandit|randomly exposed|fully[- ]observed"),
        ("simulated selection on real data", r"simulat|semi-synthetic|synthetic|supervised-to-bandit|multi-label|benchmark")]
IGN = r"ignorab|unconfounded|missing at random|\bMAR\b|exchangeab|no unmeasured|no unobserved|covariate shift|conditional(?:ly)? independen|selection on observables"
NOTFAIR = {2628, 2684, 2730}
S = {}
for l in open(os.path.join(D, "supp_screen_v10.txt"), encoding="utf-8"):
    if not l.startswith("#"): p = [x.strip() for x in l.split("|")]; S[int(p[0])] = p[1:]
assert set(S) == set(W)
noev = next(r["evaluation"] for r in rows if r["extraction_source"] == "title only")
for s, w in sorted(W.items()):
    v = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""; au = "; ".join(a["author"]["display_name"] for a in w["authorships"])
    d2.append({"sid": s, "id": w["id"], "doi": w["doi"] or "", "title": w["title"], "year": w["publication_year"], "type": w["type"], "venue": v, "authors": au, "cited_by": w["cited_by_count"],
               "groups": ["G8_supplementary"], "queries": ["S:" + x for x in w["vocab"].split("; ")], "abstract": w["abstract"], "language": w["language"], "new_in_v2": False})
    if S[s][0] != "INCLUDE": continue
    a, m, b, t, llm = S[s][1].split(","); ab = w["abstract"] or ""; tx = w["title"] + " " + ab; B = full["assumption", b]
    if b == "NA": bas = "not determinable"
    elif not ab: bas = "title only"
    elif b != "B1": bas = "design or method named in abstract"
    elif re.search(IGN, tx, re.I) and not re.search(r"not[- ]missing at random", tx, re.I): bas = "stated in abstract"
    elif m in ("M1", "M3", "M10"): bas = "implied by weighting estimator"
    else: bas = "implied by outcome model"
    rows.append({"sid": s, "group": "G8_supplementary", "year": w["publication_year"], "type": w["type"], "venue": v, "cited_by": w["cited_by_count"], "doi": w["doi"] or "", "title": w["title"], "authors": au,
        "mechanism": full["mechanism", a], "method_primary": full["method_primary", m], "method_all": "", "assumption": B,
        "evaluation": noev if not ab else next((n for n, q in EVAL if re.search(q, tx, re.I)), "observational only"), "llm_related": llm,
        "fairness": "yes" if re.search(r"fair|discriminat|equit", tx, re.I) and s not in NOTFAIR else "no", "extraction_source": "title+abstract" if ab else "title only", "contribution_type": t,
        "source_search": "v10-supplementary", "domain": domain(tx)[0], "assumption_basis": bas, "assumption_fulltext": "", "assumption_v7_rule": B})
    if rows[-1]["fairness"] == "yes": print("fair?", s, re.findall(r".{30}(?:fair|discriminat|equit).{30}", tx, re.I)[:2])
json.dump(d2, open(os.path.join(D, "deduplicated_v2.json"), "w", encoding="utf-8"), ensure_ascii=False)
with open(os.path.join(D, "extraction_v8.csv"), "w", newline="", encoding="utf-8") as f: w_ = csv.DictWriter(f, fieldnames=fields); w_.writeheader(); w_.writerows(rows)
new = [r for r in rows if r["source_search"] == "v10-supplementary"]
for c in ("mechanism", "type", "domain", "evaluation", "year", "contribution_type"): print(c, collections.Counter(r[c] for r in new), collections.Counter(r[c] for r in rows) if c != "year" else "")
print(len(new), len(rows))
# bibliography
def g(u):
    for i in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "reference-check/1.0"}), timeout=40))
        except urllib.error.HTTPError as x:
            if x.code == 404: return None
            time.sleep(5 * (i + 1))
        except Exception: time.sleep(4)
    raise SystemExit("no answer " + u)
nt = lambda t: re.sub(r"[^a-z0-9]+", "", (t or "").lower()); nd = lambda d: (d or "").lower().replace("https://doi.org/", "").strip()
cl = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", (t or "").replace("&amp;", "&"))).strip()
DB = json.load(open(os.path.join(B0, "refdb.json"), encoding="utf-8")); K = {e["key"]: e for e in DB}; T = {nt(e["title"]): e for e in DB}; DO = {nd(e["doi"]): e for e in DB if e.get("doi")}
log = [["sid", "key", "change", "from", "to", "source", "title_match", "surname_match"]]
for s, w in sorted(W.items()):
    e = T.get(nt(w["title"])) or DO.get(nd(w["doi"])); st = S[s][0]
    if e:
        n = "database" if st == "INCLUDE" else "duplicate-v10" if st.startswith("DUPLICATE") else e["origin"]
        log.append([s, e["key"], "route", e["origin"], n, "", "", ""]); e["origin"] = n; e["sid"] = s if n == "database" else e.get("sid"); continue
    if st != "INCLUDE": continue
    d = nd(w["doi"]); m = src = None; b = w["biblio"] or {}
    oa = [[a["author"]["display_name"].split()[-1], " ".join(a["author"]["display_name"].split()[:-1])] for a in w["authorships"]]
    v = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    pg = "-".join(x for x in (b.get("first_page"), b.get("last_page")) if x)
    if d and not re.search(r"arxiv|zenodo", d):
        r = g("https://api.crossref.org/works/" + urllib.parse.quote(d))
        if r:
            m = r["message"]; src = "crossref"; ti = cl(m["title"][0]); sub = cl((m.get("subtitle") or [""])[0]); ti = ti + ": " + sub if sub and nt(sub) not in nt(ti) else ti
            e = dict(title=ti, authors=[[a["family"], a.get("given", "")] for a in m.get("author", []) if a.get("family")] or oa, venue=cl((m.get("container-title") or [v])[0]), volume=m.get("volume", ""), issue=m.get("issue", ""), page=m.get("page", ""), type=m["type"], year=w["publication_year"])
            iy = m["issued"]["date-parts"][0][0]
            if iy and iy != e["year"]: print("YEAR", s, e["year"], iy); e["year"] = iy
    elif d:
        r = g("https://api.datacite.org/dois/" + urllib.parse.quote(d, safe=""))
        if r:
            m = r["data"]["attributes"]; src = "datacite"
            e = dict(title=cl(m["titles"][0]["title"]), authors=[[c.get("familyName") or c["name"], c.get("givenName") or ""] for c in m["creators"]], venue="arXiv" if "arxiv" in d else "Zenodo", volume="", issue="", page="", type="posted-content", year=w["publication_year"])
    if not m: src = "openalex"; e = dict(title=cl(w["title"]), authors=oa, venue=v, volume=b.get("volume") or "", issue=b.get("issue") or "", page=pg, type="posted-content" if w["type"] == "preprint" else "proceedings-article", year=w["publication_year"])
    asc = lambda t: re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower())
    tw = [x for x in re.findall("[a-z]+", e["title"].lower()) if len(x) > 3 and x not in ("with", "from", "when", "that")][0]
    k0 = k = asc(e["authors"][0][0]) + str(e["year"]) + tw; i = 98
    while k in K: k = k0 + chr(i); i += 1
    tm = nt(w["title"])[:40] == nt(e["title"])[:40]; sm = {asc(x[0]) for x in oa} & {asc(x[0].split()[-1]) for x in e["authors"]}
    e.update(key=k, origin="database", sid=s, doi=d, url="" if d else ((w.get("primary_location") or {}).get("landing_page_url") or ""), preprint=w["type"] == "preprint" or "arxiv" in d, meta_source=src, status="verified v10")
    K[k] = e; DB.append(e); log.append([s, k, "added", "", "database", src, "yes" if tm else "CHECK", "yes" if sm else "CHECK"])
    if not (tm and sm) or src == "openalex": print("LOOK", s, k, src, "|", w["title"][:80], "|", e["title"][:80], "|", [x[0] for x in e["authors"]][:4], e["url"])
R = {int(r["sid"]): r for r in rows}
for e in DB:
    if e["origin"] == "database" and e.get("sid") in R: e.setdefault("codes", {}).update({c: R[e["sid"]][c] for c in ("mechanism", "method_primary", "assumption")})
json.dump(DB, open(os.path.join(D, "refdb.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
csv.writer(open(os.path.join(D, "supp_bibliography_v10.csv"), "w", newline="", encoding="utf-8")).writerows(log)
print(collections.Counter(e["origin"] for e in DB), collections.Counter(x[5] for x in log[1:]))
