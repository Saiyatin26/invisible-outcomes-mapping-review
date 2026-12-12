# Build extraction_v5.csv and abstract_screen_v5_exclusions.txt from the v3 data plus the adjudication of the
# second-reviewer check (review_data/human_verification/adjudication_v5.txt). Also writes the title-stage
# re-screen record (title_rescreen_v5.txt) and updates refdb.json (origin 'database', v5 additions).
import json, csv, re, os, collections, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "review_data")
d2 = {r["sid"]: r for r in json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))}
rows = list(csv.DictReader(open(os.path.join(D, "extraction_v3.csv"), encoding="utf-8")))
fields = list(rows[0].keys())
M = {"M0": "M0 problem analysis", "M1": "M1 reweighting (IPS/IPW)", "M2": "M2 outcome model/imputation/semi-supervised",
     "M3": "M3 doubly/multiply robust", "M4": "M4 selection/joint model", "M5": "M5 bounds/sensitivity/partial identification",
     "M6": "M6 domain adaptation/representation", "M7": "M7 exploration/online learning", "M8": "M8 auxiliary unbiased data/experts/design",
     "M9": "M9 evaluation methodology/benchmark", "M10": "M10 distributionally robust/pessimistic", "R": "R review/survey"}
B = {"B1": "B1 ignorability given covariates", "B2": "B2 known/logged propensities", "B3": "B3 parametric MNAR/selection model",
     "B4": "B4 unobserved confounding allowed", "B5": "B5 auxiliary data/exploration", "NA": "not determinable"}
A = {"A1": "A1 one-sided censoring", "A2": "A2 partial (bandit) feedback", "A3": "A3 exposure/self-selection MNAR",
     "A4": "A4 treatment-masked outcomes", "A5": "A5 dynamic feedback loops"}
EVAL = [("real selection, real outcomes (randomized/experimental)", r"randomi[sz]ed|A/B|online experiment|field experiment|uniform data|open bandit|randomly exposed|fully[- ]observed"),
        ("simulated selection on real data", r"simulat|semi-synthetic|synthetic|supervised-to-bandit|multi-label|benchmark")]
def ev(text, has_ab):
    if not has_ab: return "not determinable (no abstract)"
    for n, p in EVAL:
        if re.search(p, text, re.I): return n
    return "observational only"
adj = open(os.path.join(D, "human_verification", "adjudication_v5.txt"), encoding="utf-8").read()
add = {}
for m in re.finditer(r"^(?:S\d+\s+)?(\d+)\s+.*?INCLUDE (A\d),(M\d+|R),(B\d|NA),(\w+)", adj, re.M):
    add[int(m.group(1))] = (m.group(2), m.group(3), m.group(4), m.group(5))
recode = {int(m.group(2)): (m.group(3), m.group(4), m.group(5)) for m in re.finditer(r"^(C\d+)\s+(\d+)\s+(A\d),(B\d|NA),(M\d+|R)\s", adj, re.M)}
have = {int(r["sid"]) for r in rows}
log = collections.Counter()
for r in rows:
    s = int(r["sid"])
    if s in recode:
        a, b, mm = recode[s]
        new = (A[a], B[b], M[mm])
        if (r["mechanism"], r["assumption"], r["method_primary"]) != new:
            log["adjudicated recodes"] += 1
        r["mechanism"], r["assumption"], r["method_primary"] = new
        r["source_search"] = r["source_search"] + ";v5-adjudicated"
for s, (a, mm, b, t) in add.items():
    if s in have:
        continue
    R = d2[s]; text = (R["title"] or "") + " " + (R["abstract"] or ""); has_ab = bool(R["abstract"])
    rows.append({"sid": s, "group": R["groups"][0], "year": R["year"], "type": R["type"], "venue": R["venue"] or "",
                 "cited_by": R["cited_by"], "doi": R["doi"], "title": R["title"], "authors": R["authors"],
                 "mechanism": A[a], "method_primary": M[mm], "method_all": "", "assumption": B[b], "evaluation": ev(text, has_ab),
                 "llm_related": "yes" if re.search(r"large language model|\bLLMs?\b", text, re.I) else "no",
                 "fairness": "yes" if re.search(r"fair|discriminat|equit", text, re.I) else "no",
                 "extraction_source": "title+abstract" if has_ab else "title only", "contribution_type": t,
                 "source_search": "v5-rescreen", "domain": ""})
    log["added"] += 1
# systematic recodes D1, D2
for r in rows:
    if r["method_primary"].startswith("R ") and not r["assumption"].startswith("not"):
        r["assumption"] = B["NA"]; log["D1 reviews->NA"] += 1
    if r["method_primary"].startswith("M7 ") and r["assumption"].startswith("B1"):
        r["assumption"] = B["B5"]; log["D2 M7 B1->B5"] += 1
with open(os.path.join(D, "extraction_v5.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for r in sorted(rows, key=lambda r: int(r["sid"])): w.writerow({k: r.get(k, "") for k in fields})
# exclusions v5
ex = {int(l.split()[0]): l.split()[1] for l in open(os.path.join(D, "abstract_screen_v3_exclusions.txt")) if l.strip() and not l.startswith("#")}
t1 = set(int(x) for fn in ["title_screen_includes.txt", "title_screen_v2_new_includes.txt"] for l in open(os.path.join(D, fn)) if not l.startswith("#") for x in l.split())
abs_added = [s for s in add if s in ex]; title_added = [s for s in add if s not in ex and s not in t1]
for s in abs_added: ex.pop(s)
with open(os.path.join(D, "abstract_screen_v5_exclusions.txt"), "w", encoding="utf-8") as f:
    f.write("# Abstract-stage exclusions after v5 adjudication and re-screening (see human_verification/adjudication_v5.txt)\n")
    for s in sorted(ex): f.write(f"{s} {ex[s]}\n")
with open(os.path.join(D, "title_rescreen_v5.txt"), "w", encoding="utf-8") as f:
    f.write("# Title-stage exclusions re-included in v5 (moved to the abstract stage and included).\n")
    for s in sorted(title_added): f.write(f"{s}\n")
# refdb
P = os.path.join(D, "refdb.json"); db = json.load(open(P, encoding="utf-8"))
keys = {e["key"] for e in db}; sids = {e.get("sid") for e in db if e.get("origin") == "database"}
byext = {int(r["sid"]): r for r in rows}
for e in db:
    s = e.get("sid")
    if e.get("origin") == "database" and s in byext:
        r = byext[s]; e.setdefault("codes", {}).update({"mechanism": r["mechanism"], "method_primary": r["method_primary"], "assumption": r["assumption"]})
for s, r in byext.items():
    if s in sids: continue
    R = d2[s]
    first = (R["authors"] or "anon").split(",")[0].split()[-1] if R["authors"] else "anon"
    wkey = re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", first).encode("ascii", "ignore").decode().lower()) or "anon"
    tw = [t for t in re.findall(r"[a-z]+", (R["title"] or "").lower()) if len(t) > 3][:1] or ["x"]
    k = f"{wkey}{R['year']}{tw[0]}"
    while k in keys: k += "b"
    keys.add(k)
    db.append({"key": k, "origin": "database", "sid": s, "doi": (R["doi"] or "").replace("https://doi.org/", ""),
               "authors_str": R["authors"] or "", "authors": [], "year": R["year"], "title": R["title"], "venue": R["venue"] or "",
               "volume": "", "issue": "", "page": "", "type": R["type"], "meta_source": "openalex", "preprint": R["type"] == "preprint",
               "codes": {"mechanism": r["mechanism"], "method_primary": r["method_primary"], "assumption": r["assumption"],
                         "evaluation": r["evaluation"], "contribution_type": r["contribution_type"]}})
json.dump(db, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
c = collections.Counter(e["origin"] for e in db)
print(dict(log), "| included db:", len(rows), "| abstract-stage added:", len(abs_added), "| title-stage added:", len(title_added),
      "| exclusions:", len(ex), dict(collections.Counter(v[:2] for v in ex.values())), "| refdb origins:", dict(c))
