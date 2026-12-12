# Build extraction_v3.csv and abstract_screen_v3_exclusions.txt by applying screening_v3_corrections.txt
# (objective E3 rule) to the v2 screening and coding. Usage: python code_studies_v3.py <review_data_dir>
import json, csv, re, os, sys, collections
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "review_data")
sys.path.insert(0, os.path.dirname(__file__))
d2 = {r["sid"]: r for r in json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))}
rows = list(csv.DictReader(open(os.path.join(D, "extraction_v2.csv"), encoding="utf-8")))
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

# exclusions v2
ex = {}
for f in ("abstract_screen_exclusions.txt", "abstract_screen_v2_new_exclusions.txt"):
    for l in open(os.path.join(D, f), encoding="utf-8"):
        if l.strip() and not l.startswith("#"):
            s, c = l.split()[:2]; ex[int(s)] = c
add, drop, recode = {}, {}, {}
for l in open(os.path.join(D, "screening_v3_corrections.txt"), encoding="utf-8"):
    if l.startswith("#") or not l.strip():
        continue
    m = re.match(r"^(\d+)\s+(\S+)\s+->\s+(\S+)\s*(\S*)", l)
    if m:
        s, old, new, codes = int(m.group(1)), m.group(2), m.group(3), m.group(4)
        if new == "INCLUDE":
            add[s] = codes.split(",")
        elif old == "INCLUDE":
            drop[s] = new
        else:
            recode[s] = new
    for s, c in re.findall(r"(\d+) (E3[ab])", l):
        if int(s) not in add and int(s) not in drop:
            recode.setdefault(int(s), c)
for s in add:
    assert ex.pop(s, None) is not None, s
for s, c in recode.items():
    ex[s] = c
for s, c in drop.items():
    ex[s] = c
# write the full v3 exclusion list
with open(os.path.join(D, "abstract_screen_v3_exclusions.txt"), "w", encoding="utf-8") as f:
    f.write("# Abstract-stage exclusions after the v3 objective re-application of E3 (see screening_v3_corrections.txt).\n")
    f.write("# Format: sid code. E3a = thesis/dissertation; E3b = not peer-reviewed and no abstract.\n")
    for s in sorted(ex):
        f.write(f"{s} {ex[s]}\n")
rows = [r for r in rows if int(r["sid"]) not in drop]
for s, (a, m, b, t) in add.items():
    R = d2[s]; text = (R["title"] or "") + " " + (R["abstract"] or ""); has_ab = bool(R["abstract"])
    rows.append({"sid": s, "group": R["groups"][0], "year": R["year"], "type": R["type"], "venue": R["venue"] or "",
                 "cited_by": R["cited_by"], "doi": R["doi"], "title": R["title"], "authors": R["authors"],
                 "mechanism": A[a], "method_primary": M[m], "method_all": "", "assumption": B[b],
                 "evaluation": ev(text, has_ab),
                 "llm_related": "yes" if re.search(r"large language model|\bLLMs?\b", text, re.I) else "no",
                 "fairness": "yes" if re.search(r"fair|discriminat|equit", text, re.I) else "no",
                 "extraction_source": "title+abstract" if has_ab else "title only", "contribution_type": t,
                 "source_search": "v3-rescreen"})
fields = list(csv.DictReader(open(os.path.join(D, "extraction_v2.csv"), encoding="utf-8")).fieldnames)
with open(os.path.join(D, "extraction_v3.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for r in sorted(rows, key=lambda r: int(r["sid"])):
        w.writerow({k: r.get(k, "") for k in fields})
c = collections.Counter(ex.values())
print("excluded:", len(ex), dict(c), "| included:", len(rows), "| added", len(add), "dropped", len(drop))
