# Build extraction_v2.csv: all database-included studies of the updated search (v1 included + newly included), with manual codes.
import json, csv, re, os, sys
D = sys.argv[1]
d2 = {r["sid"]: r for r in json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))}
old = {int(r["sid"]): r for r in csv.DictReader(open(os.path.join(D, "extraction.csv"), encoding="utf-8"))}
M = {"M0":"M0 problem analysis","M1":"M1 reweighting (IPS/IPW)","M2":"M2 outcome model/imputation/semi-supervised","M3":"M3 doubly/multiply robust","M4":"M4 selection/joint model","M5":"M5 bounds/sensitivity/partial identification","M6":"M6 domain adaptation/representation","M7":"M7 exploration/online learning","M8":"M8 auxiliary unbiased data/experts/design","M9":"M9 evaluation methodology/benchmark","M10":"M10 distributionally robust/pessimistic","R":"R review/survey"}
B = {"B1":"B1 ignorability given covariates","B2":"B2 known/logged propensities","B3":"B3 parametric MNAR/selection model","B4":"B4 unobserved confounding allowed","B5":"B5 auxiliary data/exploration","NA":"not determinable"}
A = {"A1":"A1 one-sided censoring","A2":"A2 partial (bandit) feedback","A3":"A3 exposure/self-selection MNAR","A4":"A4 treatment-masked outcomes","A5":"A5 dynamic feedback loops"}
EVAL = [("real selection, real outcomes (randomized/experimental)", r"randomi[sz]ed|A/B|online experiment|field experiment|uniform data|open bandit|randomly exposed|fully[- ]observed"),
        ("simulated selection on real data", r"simulat|semi-synthetic|synthetic|supervised-to-bandit|multi-label|benchmark")]
def ev(text, has_ab):
    if not has_ab: return "not determinable (no abstract)"
    for n, p in EVAL:
        if re.search(p, text, re.I): return n
    return "observational only"
rows = []
for s, r in old.items():
    r = dict(r); r["source_search"] = "v1"; rows.append(r)
for l in open(os.path.join(D, "manual_codes_v2_new.txt")):
    if l.startswith("#"): continue
    for tok in l.split():
        s, v = tok.split(":"); s = int(s); a, m, b, t = v.split(",")
        R = d2[s]; text = (R["title"] or "") + " " + (R["abstract"] or ""); has_ab = bool(R["abstract"])
        rows.append({"sid": s, "group": R["groups"][0], "year": R["year"], "type": R["type"], "venue": R["venue"], "cited_by": R["cited_by"], "doi": R["doi"],
                     "title": R["title"], "authors": R["authors"], "mechanism": A[a], "method_primary": M[m], "method_all": "", "assumption": B[b],
                     "evaluation": ev(text, has_ab), "llm_related": "yes" if re.search(r"large language model|\bLLMs?\b", text, re.I) else "no",
                     "fairness": "yes" if re.search(r"fair|discriminat|equit", text, re.I) else "no",
                     "extraction_source": "title+abstract" if has_ab else "title only", "contribution_type": t, "source_search": "v2-new"})
# v1 studies: refresh type (conference-paper info) from v2 metadata where available
for r in rows:
    s = int(r["sid"])
    if s in d2 and r["source_search"] == "v1":
        r["type"] = d2[s]["type"]
        R = d2[s]; r["evaluation"] = ev((R["title"] or "") + " " + (R["abstract"] or ""), bool(R["abstract"]))
fields = list(rows[-1].keys())
with open(os.path.join(D, "extraction_v2.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for r in rows: w.writerow({k: r.get(k, "") for k in fields})
import collections
print("total coded:", len(rows), collections.Counter(r["mechanism"][:2] for r in rows))
