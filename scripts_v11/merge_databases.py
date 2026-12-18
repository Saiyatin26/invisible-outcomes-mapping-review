"""Builds one record table from the OpenAlex, Semantic Scholar and Scopus retrievals and links versions of the same work.
Rules, in order: (1) same normalised DOI or arXiv id; (2) same normalised title (>= 20 characters; shorter titles also need a shared author surname);
(3) near-identical titles (token Jaccard >= 0.75 or sequence ratio >= 0.92) with a shared author surname and years at most 2 apart are only listed as candidates
in fuzzy_candidates.csv; they are merged only if fuzzy_decisions.csv says 'same'. Work ids: earlier sid where the work was already in the v10 data, otherwise 3001 upwards (permanent, work_ids.json)."""
import collections, csv, difflib, glob, json, os, re, unicodedata
R = "../review_data/"; J = lambda f: json.load(open(f, encoding="utf-8"))
asc = lambda t: unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
clean = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", (t or "").replace("&amp;", "&"))).strip()
nt = lambda t: re.sub(r"[^a-z0-9]+", "", asc(clean(re.sub(r";\s*\[.*\]$", "", t or ""))))
nd = lambda d: re.sub(r"^(https?://)?(dx\.)?doi\.org/", "", (d or "").strip().lower()).rstrip(".")
def arx(*s):
    for x in s:
        m = re.search(r"(?:arxiv[.:/]|abs/)(\d{4}\.\d{4,5})", (x or "").lower()) or re.fullmatch(r"(\d{4}\.\d{4,5})(v\d+)?", (x or "").lower())
        if m: return m.group(1)
    return ""
def oaabs(i):
    if not i: return ""
    p = [(k, w) for w, ks in i.items() for k in ks]; return " ".join(w for _, w in sorted(p))
OAT = {"article": "journal article", "conference-paper": "conference paper", "preprint": "preprint", "review": "review", "book-chapter": "book chapter"}
rec = []
def add(db, rid, q, layer, date, doi, ax, title, year, typ, venue, auth, ab): rec.append(dict(db=db, rid=str(rid), query=q, layer=layer, date=date, doi=nd(doi), arxiv=ax, title=clean(title), year=int(year) if year else None, type=typ, venue=venue or "", authors=auth, abstract=ab or ""))
def oa(w, q, layer, date):
    pl = w.get("primary_location") or {}; v = (pl.get("source") or {}).get("display_name")
    add("OpenAlex", w["id"], q, layer, date, w.get("doi"), arx(w.get("doi"), pl.get("landing_page_url")), w.get("title"), w.get("publication_year"), OAT.get(w.get("type"), w.get("type")), v, [a["author"]["display_name"] for a in w.get("authorships", []) if a["author"].get("display_name")], w.get("abstract") or oaabs(w.get("abstract_inverted_index")))
for q, v in J(R + "update_raw.json").items():
    for w in v["results"]: oa(w, v["group"][:2] + ":" + q, "core", "2026-12-10")
sup = {"ULTR": "G8a", "CLTR": "G8a", "Delayed feedback": "G8b", "Apple tasting": "G8c"}; vc = list(csv.DictReader(open(R + "vocab_check_v9.csv", encoding="utf-8"))); raw = J(R + "supp_raw_v10.json")
hits = collections.Counter()
for r in vc:
    for x in r["vocabulary"].split("; "): oa(raw[r["openalex_id"]], "G8:" + x, "supplementary", "2026-12-16"); hits[x] += 1
print("supplementary hits", dict(hits))
for f in sorted(glob.glob("openalex/raw/*.json")):
    j = J(f); g = j["id"]
    for w in j["results"]: oa(w, g, "probe" if g == "P2" else "expansion", "2026-12-18")
from strategy import S; LY = {s[0]: s[2] for s in S}
for f in sorted(glob.glob("semantic_scholar/raw/*.json")):
    j = J(f)
    for p in j["data"]:
        if not p["_kept"]: continue
        e = p.get("externalIds") or {}; t = p.get("publicationTypes") or []; ax = arx(e.get("ArXiv"), e.get("DOI"))
        ty = "review" if "Review" in t else "conference paper" if "Conference" in t else "journal article" if "JournalArticle" in t and not (ax and re.search("arxiv", p.get("venue") or "arxiv", re.I)) else "book chapter" if {"Book", "BookSection"} & set(t) else "preprint" if ax else "not stated"
        add("Semantic Scholar", p["paperId"], j["id"], LY[j["id"]], "2026-12-18", e.get("DOI"), ax, p.get("title"), p.get("year"), ty, p.get("venue"), [a["name"] for a in p.get("authors") or []], p.get("abstract"))
def scopus_rows():   # first export = P2; later exports are named scopus_<query id>_<date>.csv
    for f in sorted(glob.glob("scopus/*.csv")):
        q = "P2" if "ORIGINAL" in f else re.search(r"scopus_(G\d\w)_", f)[1]
        for r in csv.DictReader(open(f, encoding="utf-8-sig")): yield r, q, ("2026-12-16" if q == "P2" else re.search(r"\d{4}-\d\d-\d\d", f)[0])
for r, q, when in scopus_rows():
    add("Scopus", r["EID"], q, "probe" if q == "P2" else LY[q], when, r["DOI"], "", re.sub(r";\s*\[.*\]$", "", r["Title"]), r["Year"], {"Article": "journal article", "Conference paper": "conference paper", "Review": "review"}.get(r["Document Type"], r["Document Type"].lower()), r["Source title"], [a.split(",")[0].strip() for a in r["Authors"].split(";")], "" if r["Abstract"].startswith("[No abstract") else r["Abstract"])
# union-find over records plus earlier works and citation-route studies
par = {}
def find(x):
    par.setdefault(x, x)
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
def join(a, b):
    a, b = find(a), find(b)
    if a != b: par[max(a, b)] = min(a, b)
sn = lambda A: {re.sub(r"[^a-z]", "", asc(a).split()[-1]) for a in A if asc(a).split()} | {re.sub(r"[^a-z]", "", asc(a).split()[0]) for a in A if asc(a).split()}
items = []   # (node, doi, arxiv, title, surnames)
for i, r in enumerate(rec): items.append((("r", i), r["doi"], r["arxiv"], r["title"], sn(r["authors"]), r["year"]))
D2 = J(R + "deduplicated_v2.json"); RB = J(R + "refdb.json")
for w in D2: items.append((("a", w["sid"]), nd(w["doi"]), arx(w["doi"]), w["title"], sn((w["authors"] or "").split("; ")), w["year"]))
cite = [e for e in RB if e["origin"] in ("forward", "snowball", "seed", "seed-arxiv", "background")]
for e in cite: items.append((("c", e["key"]), nd(e.get("doi")), arx(e.get("doi"), e.get("url")), e["title"], sn([a[0] for a in e["authors"]]), e.get("year")))
by = collections.defaultdict(list)
for n, d, a, t, s, y in items:
    if d: by["d" + d].append((n, s))
    if a: by["x" + a].append((n, s))
    k = nt(t)
    if len(k) >= 20: by["t" + k].append((n, None))
    elif k: by["t" + k].append((n, s))
for k, v in by.items():
    for n, s in v[1:]:
        if k[0] in "dx" or s is None or (s & v[0][1]): join(v[0][0], n)
# earlier manual merges
for f, pat in ((R + "supp_screen_v10.txt", r"^(\d+) \| DUPLICATE of (\d+)"),):
    for m in re.finditer(pat, open(f, encoding="utf-8").read(), re.M): join(("a", int(m.group(1))), ("a", int(m.group(2))))
if os.path.exists("fuzzy_decisions.csv"):
    for a, b, d in csv.reader(open("fuzzy_decisions.csv", encoding="utf-8")):
        if d == "same":
            P = {x: n for n, dd, ax, t, s, y in items for x in (nt(t),)}; join(P[a], P[b]) if a in P and b in P else None
# fuzzy candidates between different clusters that contain a retrieved record
tok = lambda t: set(re.findall(r"[a-z0-9]+", asc(t))) - {"a", "an", "the", "of", "for", "in", "on", "and", "with", "to", "from", "by", "via", "using"}
C = collections.defaultdict(list)
for it in items: C[find(it[0])].append(it)
rep = {}
for c, v in C.items():
    b = max(v, key=lambda x: len(x[4])); rep[c] = (b[3], tok(b[3]), set().union(*(x[4] for x in v)), b[5], any(x[0][0] == "r" for x in v))
inv = collections.defaultdict(list)
for c, x in rep.items():
    for w in x[1]: inv[w].append(c)
done, cand = set(), []
if os.path.exists("fuzzy_decisions.csv"): done = {(a, b) for a, b, _ in csv.reader(open("fuzzy_decisions.csv", encoding="utf-8"))}
for c, x in rep.items():
    if not x[4]: continue
    cnt = collections.Counter(o for w in x[1] if len(inv[w]) < 800 for o in inv[w])
    for o, k in cnt.items():
        y = rep[o]
        if o == c or (y[4] and o < c) or not (x[2] & y[2]) or (x[3] and y[3] and abs(x[3] - y[3]) > 2): continue
        jac = len(x[1] & y[1]) / max(1, len(x[1] | y[1]))
        if jac >= .6 or difflib.SequenceMatcher(None, nt(x[0]), nt(y[0])).ratio() >= .85:
            if (nt(x[0]), nt(y[0])) not in done: cand.append((round(jac, 2), x[3], x[0], y[3], y[0], "; ".join(sorted(x[2] & y[2])[:4])))
csv.writer(open("fuzzy_candidates.csv", "w", newline="", encoding="utf-8")).writerows([("jaccard", "year1", "title1", "year2", "title2", "shared_names")] + sorted(cand, reverse=True))
# works
inc = {int(r["sid"]) for r in csv.DictReader(open(R + "extraction_v8.csv", encoding="utf-8"))}; ids = J("work_ids.json") if os.path.exists("work_ids.json") else {}; nxt = max([3000, *ids.values()]) + 1
works = []; cross = []; used = set()
for c, v in C.items():
    rs = [n[1] for n, *_ in v if n[0] == "r"]
    if not rs: continue
    sids = sorted(n[1] for n, *_ in v if n[0] == "a"); keys = [n[1] for n, *_ in v if n[0] == "c"]; k = [s for s in sids if s in inc]
    if len(k) > 1: print("TWO INCLUDED SIDS IN ONE WORK", k, [x[3][:60] for x in v if x[0][0] == "a"])
    if sids: w = (k or sids)[0]
    else:
        kk = next((x for x in (nt(rec[i]["title"]) for i in rs) if x in ids and ids[x] not in used), None); w = ids[kk] if kk else nxt; nxt += 0 if kk else 1
        used.add(w)
        for i in rs: ids.setdefault(nt(rec[i]["title"]), w)
    best = max(rs, key=lambda i: (rec[i]["type"] != "preprint", bool(rec[i]["abstract"]), rec[i]["db"] == "OpenAlex", len(rec[i]["abstract"])))
    ab = rec[best]["abstract"] or max((rec[i]["abstract"] for i in rs), key=len)
    works.append(dict(work=w, sids=sids, cite=keys, v10="included" if k else "screened" if sids else "", dbs=sorted({rec[i]["db"] for i in rs}), queries=sorted({rec[i]["db"][0:2] + ":" + rec[i]["query"] for i in rs}), layers=sorted({rec[i]["db"] + "/" + rec[i]["layer"] for i in rs}), abstract=ab, abstract_from=next((rec[i]["db"] for i in rs if rec[i]["abstract"] == ab and ab), ""), n=len(rs), **{f: rec[best][f] for f in ("doi", "arxiv", "title", "year", "type", "venue", "authors")}))
    for i in rs: cross.append((rec[i]["db"], rec[i]["rid"], rec[i]["query"], rec[i]["layer"], rec[i]["date"], rec[i]["doi"], rec[i]["arxiv"], rec[i]["title"], rec[i]["year"], rec[i]["type"], w))
json.dump(ids, open("work_ids.json", "w"), indent=0); json.dump(sorted(works, key=lambda w: w["work"]), open("works.json", "w", encoding="utf-8"), ensure_ascii=False)
w = csv.writer(open("comparison/dedup_crosswalk.csv", "w", newline="", encoding="utf-8")); w.writerow("database record_id query layer retrieved doi arxiv title year type work_id".split()); w.writerows(sorted(cross, key=lambda x: (x[-1], x[0])))
print("records", collections.Counter(r["db"] for r in rec), "works", len(works), collections.Counter(w["v10"] or ("citation" if w["cite"] else "new") for w in works), "fuzzy", len(cand)); print(collections.Counter(tuple(w["dbs"]) for w in works))
print("new by db", collections.Counter(tuple(w["dbs"]) for w in works if not w["v10"]), "no abstract", sum(not w["abstract"] for w in works if not w["v10"]))
dup = [k for k, v in collections.Counter(w["work"] for w in works).items() if v > 1]; print("DUP", dup[:10], [w["title"] for w in works if w["work"] in dup][:10])
assert len({w["work"] for w in works}) == len(works)
