# Deduplicate the updated (v2) search, carry over earlier screening decisions, and list new records for screening.
import json, re, os, sys
D = sys.argv[1]
def norm(t): return re.sub(r'[^a-z0-9]', '', (t or '').lower())
def abstract(r):
    ii = r.get("abstract_inverted_index") or {}
    return " ".join(w for p, w in sorted((p, w) for w, ps in ii.items() for p in ps))
upd = json.load(open(os.path.join(D, "update_raw.json"), encoding="utf-8"))
old = json.load(open(os.path.join(D, "deduplicated.json"), encoding="utf-8"))
oldkey = {}
for r in old:
    if r.get("doi"): oldkey[r["doi"].lower()] = r["sid"]
    oldkey[norm(r["title"])] = r["sid"]
raw = sum(len(v["results"]) for v in upd.values())
recs = {}
for key, v in upd.items():
    for r in v["results"]:
        k = (r.get("doi") or "").lower() or norm(r.get("title"))
        if not k: continue
        e = recs.setdefault(k, {**r, "groups": set(), "queries": set()})
        e["groups"].add(v["group"]); e["queries"].add(key)
by_title = {}
for k, r in list(recs.items()):
    t = norm(r.get("title"))
    if t in by_title:
        o = recs[by_title[t]]; o["groups"] |= r["groups"]; o["queries"] |= r["queries"]; del recs[k]
    else:
        by_title[t] = k
nxt = max(r["sid"] for r in old) + 1
outl = []; new = []
for k, r in recs.items():
    sid = oldkey.get((r.get("doi") or "").lower()) or oldkey.get(norm(r.get("title")))
    if sid is None:
        sid = nxt; nxt += 1; new.append(sid)
    loc = (r.get("primary_location") or {}); src = (loc.get("source") or {})
    outl.append({"sid": sid, "id": r["id"], "doi": r.get("doi"), "title": r.get("title"), "year": r.get("publication_year"), "type": r.get("type"),
                 "venue": src.get("display_name"), "authors": "; ".join(a["author"]["display_name"] for a in (r.get("authorships") or [])[:6]),
                 "cited_by": r.get("cited_by_count"), "groups": sorted(r["groups"]), "queries": sorted(r["queries"]), "abstract": abstract(r),
                 "language": r.get("language"), "new_in_v2": sid in new})
json.dump(outl, open(os.path.join(D, "deduplicated_v2.json"), "w", encoding="utf-8"), ensure_ascii=False)
oldsids = {r["sid"] for r in old}; v2sids = {r["sid"] for r in outl}
print("v2 retrieved:", raw, "| unique:", len(outl), "| duplicates:", raw - len(outl), "| new vs v1:", len(new), "| v1 records not in v2:", len(oldsids - v2sids))
newrecs = sorted([r for r in outl if r["new_in_v2"]], key=lambda r: (r["groups"][0], -(r["cited_by"] or 0)))
with open(os.path.join(D, "titles_v2_new.txt"), "w", encoding="utf-8") as f:
    for r in newrecs: f.write(f'{r["sid"]}|{r["year"]}|{r["type"][:4] if r["type"] else ""}|{r["groups"][0][:2]}|{(r["title"] or "")[:100]}\n')
