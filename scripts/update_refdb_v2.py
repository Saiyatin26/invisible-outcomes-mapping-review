# Merge newly included database studies (and forward-snowball inclusions) into refdb.json.
# Existing entries matched by DOI or normalised title are relabelled origin="database" (key kept).
import json, re, sys, os, time, csv, unicodedata
sys.path.insert(0, os.path.dirname(__file__)); from net import get_json
D = sys.argv[1]
def norm(t): return re.sub(r"[^a-z0-9]", "", (t or "").lower())
def ascii(s): return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
STOP = {"a","an","the","on","of","for","in","to","and","with","via","from","is","are","under","by","towards","toward","when","how","what","do","does","can","using","beyond","not"}
db = json.load(open(os.path.join(D, "refdb.json"), encoding="utf-8"))
used = {e["key"] for e in db}
bydoi = {(e.get("doi") or "").lower(): e for e in db if e.get("doi")}
bytitle = {norm(e["title"])[:60]: e for e in db}
def mkkey(fam, year, title):
    w = [x for x in re.findall(r"[a-z]+", ascii(title).lower()) if x not in STOP] or ["x"]
    k = re.sub(r"[^a-z]", "", ascii(fam).lower()) + str(year or "nd") + w[0]; base = k; i = 2
    while k in used: k = base + chr(96 + i); i += 1
    used.add(k); return k
def crossref(doi):
    try: m = get_json("https://api.crossref.org/works/" + doi, {})["message"]
    except Exception: return None
    return {"authors": [[a.get("family", ""), a.get("given", "")] for a in m.get("author", []) if a.get("family")],
            "year": (m.get("issued", {}).get("date-parts") or [[None]])[0][0], "title": (m.get("title") or [""])[0],
            "venue": (m.get("container-title") or [""])[0], "volume": m.get("volume", ""), "issue": m.get("issue", ""),
            "page": m.get("page", "") or m.get("article-number", ""), "type": m.get("type", ""), "publisher": m.get("publisher", "")}
def fix(n): return "-".join(w.capitalize() for w in n.split("-")) if n.isupper() and len(n) > 1 else n
ext = {int(r["sid"]): r for r in csv.DictReader(open(os.path.join(D, "extraction_v2.csv"), encoding="utf-8"))}
d2 = {r["sid"]: r for r in json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))}
items = [("database", s, d2[s], ext[s]) for s in ext if ext[s]["source_search"] == "v2-new"]
fw = os.path.join(D, "forward_included.json")
if os.path.exists(fw):
    for r in json.load(open(fw, encoding="utf-8")): items.append(("forward", None, r, None))
added = relabel = 0
for origin, sid, r, codes in items:
    doi = (r.get("doi") or "").replace("https://doi.org/", "").lower()
    hit = bydoi.get(doi) if doi else None
    hit = hit or bytitle.get(norm(r.get("title"))[:60])
    if hit:
        if origin == "database":
            hit["prev_origin"] = hit.get("prev_origin", hit["origin"]); hit["origin"] = "database"; hit["sid"] = sid
            hit["codes"] = {k: codes[k] for k in ("mechanism","method_primary","assumption","evaluation","contribution_type","llm_related","fairness")}
            relabel += 1
        continue
    meta = crossref(doi) if doi else None
    if meta and meta["authors"]:
        authors = [[fix(a), g] for a, g in meta["authors"]]; year = meta["year"]; title = meta["title"]; venue = meta["venue"]
        vol, iss, pg, typ, src = meta["volume"], meta["issue"], meta["page"], meta["type"], "crossref"
    else:
        names = (r.get("authors") or "")
        if isinstance(names, list): names = "; ".join(names)
        authors = [[n.split()[-1], " ".join(n.split()[:-1])] for n in names.split("; ") if n]
        year = r.get("year") or r.get("publication_year"); title = r.get("title"); venue = r.get("venue") or ""; vol = iss = pg = ""; typ = r.get("type", ""); src = "openalex"
    pre = (typ in ("posted-content", "preprint")) or bool(re.search(r"arxiv|ssrn|research square|preprints|medrxiv|repec", venue or "", re.I)) or r.get("type") == "preprint"
    title = re.sub(r"<[^>]+>", "", title or "").strip("{} ")
    e = {"key": mkkey(authors[0][0] if authors else "anon", year, title), "origin": origin, "sid": sid, "doi": doi, "authors": authors, "year": year,
         "title": title, "venue": venue, "volume": vol, "issue": iss, "page": pg, "type": typ, "meta_source": src, "preprint": pre}
    if not doi and r.get("id"): e["url"] = r["id"]
    if codes: e["codes"] = {k: codes[k] for k in ("mechanism","method_primary","assumption","evaluation","contribution_type","llm_related","fairness")}
    db.append(e); bydoi[doi] = e; bytitle[norm(title)[:60]] = e; added += 1
    time.sleep(0.05)
for e in db:
    if e.get("year") and int(e["year"]) > 2026: e["year"] = 2026
json.dump(db, open(os.path.join(D, "refdb.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
import collections
print("added:", added, "| relabelled existing as database:", relabel, "| total refdb:", len(db), collections.Counter(e["origin"] for e in db))
