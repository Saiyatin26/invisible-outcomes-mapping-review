# v8 analyses on extraction_v8.csv (cross-tabulations, association tests, sensitivity analyses):
#  - rule-based application-domain coding (rules in domain_rule_v8.py)
#  - cross-tabulations with within-row shares, chi-square tests with Monte Carlo permutation p-values
#    (expected counts are small), Cramer's V with bootstrap 95% CIs
#  - expanded sensitivity analyses with primary estimate, alternative estimate and difference
# Writes review_data/analysis_v8.json and updates the 'domain' column of extraction_v8.csv.
import csv, json, os, re, collections, random
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "review_data")
d2 = {r["sid"]: r for r in json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))}
P = os.path.join(D, "extraction_v8.csv")
rows = list(csv.DictReader(open(P, encoding="utf-8")))
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from domain_rule_v8 import DOMAINS
GEN = "General / methodological (no domain)"
HAS_AB = any(r.get("abstract") for r in d2.values())  # the public data omit abstracts; stored domains are then used
for r in rows if HAS_AB else []:
    R = d2[int(r["sid"])]; t = (R["title"] or "") + " " + (R["abstract"] or "")
    r["domain"] = next((lab for lab, p in DOMAINS if re.search(p, t, re.I)), GEN)
with open(P, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

MECH = ["A1", "A2", "A3", "A4", "A5"]
METH = ["M0", "M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9", "M10"]
ASS = ["B1", "B2", "B3", "B4", "B5"]
EVC = ["real", "simu", "obse"]
DOM = [d for d, _ in DOMAINS] + [GEN]
mech = lambda r: r["mechanism"][:2]
meth = lambda r: r["method_primary"].split()[0]
ass = lambda r: r["assumption"][:2]
evc = lambda r: r["evaluation"][:4]
is_emp = lambda r: r["contribution_type"] in ("Meth", "Eval", "App") and not r["evaluation"].startswith("not")
rng = np.random.default_rng(20261211)

def table(sub, fr, fc, R, C):
    T = np.zeros((len(R), len(C)), dtype=int)
    for r in sub:
        a, b = fr(r), fc(r)
        if a in R and b in C: T[R.index(a), C.index(b)] += 1
    return T

def chi2(T):
    T = T[T.sum(1) > 0][:, T.sum(0) > 0]
    E = np.outer(T.sum(1), T.sum(0)) / T.sum()
    return float(((T - E) ** 2 / E).sum()), T

def cramer(T):
    x, T = chi2(T); n = T.sum(); k = min(T.shape) - 1
    return (x / (n * k)) ** 0.5 if k > 0 else 0.0

def test(sub, fr, fc, R, C, name, B_perm=5000, B_boot=1000):
    T = table(sub, fr, fc, R, C)
    x, Tn = chi2(T); n = int(T.sum())
    a = np.array([R.index(fr(r)) for r in sub if fr(r) in R and fc(r) in C])
    b = np.array([C.index(fc(r)) for r in sub if fr(r) in R and fc(r) in C])
    def stat(a, b):
        M = np.zeros((len(R), len(C)), dtype=int); np.add.at(M, (a, b), 1); return chi2(M)[0]
    ge = sum(stat(a, rng.permutation(b)) >= x - 1e-9 for _ in range(B_perm))
    vs = []
    for _ in range(B_boot):
        idx = rng.integers(0, n, n); M = np.zeros((len(R), len(C)), dtype=int); np.add.at(M, (a[idx], b[idx]), 1); vs.append(cramer(M))
    vs.sort()
    E = np.outer(Tn.sum(1), Tn.sum(0)) / Tn.sum()
    res = {"n": n, "table": T.tolist(), "rows": R, "cols": C, "chi2": round(x, 1), "df": int((Tn.shape[0] - 1) * (Tn.shape[1] - 1)),
           "p_mc": (ge + 1) / (B_perm + 1), "cramers_v": round(cramer(T), 3), "v_ci": [round(vs[24], 3), round(vs[974], 3)],
           "share_expected_lt5": round(float((E < 5).mean()), 2)}
    print(f"{name}: n={n} chi2={res['chi2']} df={res['df']} p_MC={res['p_mc']:.4f} V={res['cramers_v']} [{res['v_ci'][0]},{res['v_ci'][1]}] exp<5={res['share_expected_lt5']}")
    return res

out = {"n": len(rows)}
norev = [r for r in rows if not r["method_primary"].startswith("R ")]
det = [r for r in rows if not r["assumption"].startswith("not")]
emp = [r for r in rows if is_emp(r)]
out["mech_x_method"] = test(norev, mech, meth, MECH, METH, "Mechanism x method")
out["mech_x_assumption"] = test(det, mech, ass, MECH, ASS, "Mechanism x assumption")
out["mech_x_evaluation"] = test(emp, mech, evc, MECH, EVC, "Mechanism x evaluation")
out["domain_x_method"] = test(norev, lambda r: r["domain"], meth, DOM, METH, "Domain x method")
out["domain_x_assumption"] = test(det, lambda r: r["domain"], ass, DOM, ASS, "Domain x assumption")
out["domain_x_mech"] = {"rows": DOM, "cols": MECH, "table": table(rows, lambda r: r["domain"], mech, DOM, MECH).tolist()}
out["domain_x_eval"] = {"rows": DOM, "cols": EVC, "table": table(emp, lambda r: r["domain"], evc, DOM, EVC).tolist()}
# mechanism x method x assumption (three-way counts for the dominant combinations)
tri = collections.Counter((mech(r), meth(r), ass(r)) for r in det if not r["method_primary"].startswith("R "))
out["top_triples"] = [[list(k), v] for k, v in tri.most_common(15)]

def headline(sub):
    d = [r for r in sub if not r["assumption"].startswith("not")]; ac = collections.Counter(ass(r) for r in d)
    def sh(a, b):
        s = [r for r in d if mech(r) == a]; return (round(100 * sum(1 for r in s if ass(r) == b) / len(s)) if s else None, len(s))
    e = [r for r in sub if is_emp(r)]; ec = collections.Counter(evc(r) for r in e); a1 = [r for r in e if mech(r) == "A1"]
    return {"n": len(sub), "n_det": len(d), "B1": round(100 * ac["B1"] / len(d)) if d else None, "B4": round(100 * ac["B4"] / len(d)) if d else None,
            "A1B1": sh("A1", "B1"), "A3B1": sh("A3", "B1"), "A2B2": sh("A2", "B2"), "n_emp": len(e),
            "rand": round(100 * ec["real"] / len(e)) if e else None, "A1rand": [sum(1 for r in a1 if evc(r) == "real"), len(a1)]}
prim = headline(rows)
v3 = {int(r["sid"]): r for r in csv.DictReader(open(os.path.join(D, "extraction_v3.csv"), encoding="utf-8"))}
alt_codes = [dict(r, **{k: v3[int(r["sid"])][k] for k in ("mechanism", "assumption", "method_primary")}) if int(r["sid"]) in v3 else dict(r, assumption=r["assumption_v7_rule"]) for r in rows]
subsets = {
    "All coded studies (primary)": rows,
    "Excluding preprints": [r for r in rows if r["type"] != "preprint"],
    "Excluding studies coded from titles only": [r for r in rows if r["extraction_source"] != "title only"],
    "Excluding the 74 studies added by the three re-screening rounds": [r for r in rows if "rescreen" not in r["source_search"]],
    "Excluding the 110 studies of the supplementary search": [r for r in rows if r["source_search"] != "v10-supplementary"],
    "Excluding reviews and position papers": [r for r in rows if r["contribution_type"] not in ("Rev", "Pos")],
    "Codes before adjudication (broad rule)": alt_codes,
    "Broad rule: B1 also assigned by default (earlier rule)": [dict(r, assumption=r["assumption_v7_rule"]) for r in rows],
    "Strict rule: B1 implied only by an outcome model also set to unclear": [dict(r, assumption="not reported/unclear") if r["assumption"].startswith("B1") and r["assumption_basis"] == "implied by outcome model" else r for r in rows],
    "Published 2010-2019": [r for r in rows if int(r["year"]) <= 2019],
    "Published 2020-2023": [r for r in rows if 2020 <= int(r["year"]) <= 2023],
    "Published 2024-2026": [r for r in rows if int(r["year"]) >= 2024],
}
sens = {}
for k, s in subsets.items():
    h = headline(s)
    h["delta"] = {m: (None if h[m] is None or prim[m] is None else (h[m][0] - prim[m][0] if isinstance(h[m], tuple) else h[m] - prim[m]))
                  for m in ("B1", "B4", "A1B1", "A3B1", "A2B2", "rand")}
    sens[k] = h
    print(f"{k:52s} n={h['n']} B1={h['B1']} B4={h['B4']} A1B1={h['A1B1']} A3B1={h['A3B1']} A2B2={h['A2B2']} emp={h['n_emp']} rand={h['rand']} A1rand={h['A1rand']} delta={h['delta']}")
out["sensitivity"] = sens
# how the B1 codes were obtained, and conservative shares over all studies of a mechanism (unclear kept in the denominator)
BAS = ["stated in full text", "stated in abstract", "implied by weighting estimator", "implied by outcome model"]
out["b1_basis"] = {"rows": MECH, "cols": BAS, "table": [[sum(1 for r in rows if mech(r) == a and ass(r) == "B1" and r["assumption_basis"] == b) for b in BAS] for a in MECH],
                   "n_mech": [sum(1 for r in rows if mech(r) == a) for a in MECH], "n_other": [sum(1 for r in rows if mech(r) == a and ass(r) in ASS[1:]) for a in MECH],
                   "n_unclear": [sum(1 for r in rows if mech(r) == a and r["assumption"].startswith("not reported")) for a in MECH],
                   "n_nd": [sum(1 for r in rows if mech(r) == a and r["assumption"].startswith("not determinable")) for a in MECH]}
print("B1 basis", out["b1_basis"])
out["mech_x_assumption_broad"] = test([dict(r, assumption=r["assumption_v7_rule"]) for r in rows if not r["assumption_v7_rule"].startswith("not")], mech, ass, MECH, ASS, "Mechanism x assumption (broad rule)")
# association among non-online-logging data only: A2 and B2 are linked by definition of logged feedback
out["mech_x_assumption_noA2"] = test([r for r in det if mech(r) != "A2"], mech, ass, ["A1", "A3", "A4", "A5"], ASS, "Mechanism x assumption (without A2)")
json.dump(out, open(os.path.join(D, "analysis_v8.json"), "w", encoding="utf-8"), indent=1, default=lambda o: list(o) if isinstance(o, tuple) else o)
print("domain counts:", collections.Counter(r["domain"] for r in rows))
print("top triples:", out["top_triples"][:8])
