# Agreement between the first-pass review decisions/codes and the second reviewer's workbook
# (second-reviewer workbook kept privately by the authors; decisions matched to records in matched.json).
# Reports raw agreement with exact (Clopper-Pearson) 95% CI, Cohen's kappa with bootstrap 95% CI,
# confusion tables and the list of disagreements. Output: review_data/human_verification/agreement_v5.json
import json, os, random, collections, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(ROOT, "review_data", "human_verification")
m = json.load(open(os.path.join(H, "matched.json")))

def betainc_inv_cp(k, n, alpha=0.05):
    # Clopper-Pearson via bisection on the binomial CDF
    def cdf(p, k_):
        return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(0, k_ + 1))
    def solve(f, target):
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2
            if f(mid) > target: lo = mid
            else: hi = mid
        return (lo + hi) / 2
    lower = 0.0 if k == 0 else solve(lambda p: 1 - cdf(p, k - 1), alpha / 2) if False else (0.0 if k == 0 else 1 - solve(lambda q: cdf(1 - q, k - 1) if False else 0, 0))
    # simpler, robust implementation:
    def upper_fn(p): return cdf(p, k)
    def lower_fn(p): return 1 - (cdf(p, k - 1) if k > 0 else 0)
    up = 1.0 if k == n else solve(upper_fn, alpha / 2)
    lo = 0.0 if k == 0 else 1 - solve(lambda q: lower_fn(1 - q), alpha / 2)
    return lo, up

def kappa(a, b):
    n = len(a); cats = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[c] * cb[c] for c in cats) / n**2
    return (po - pe) / (1 - pe) if pe < 1 else 1.0

def summary(name, a, b, ids):
    n = len(a); k = sum(x == y for x, y in zip(a, b))
    lo, up = betainc_inv_cp(k, n)
    random.seed(1)
    boots = []
    for _ in range(2000):
        idx = [random.randrange(n) for _ in range(n)]
        boots.append(kappa([a[i] for i in idx], [b[i] for i in idx]))
    boots.sort()
    conf = collections.Counter(zip(a, b))
    dis = [(ids[i], a[i], b[i]) for i in range(n) if a[i] != b[i]]
    r = {"n": n, "agree": k, "agreement": round(k / n, 3), "agree_ci": [round(lo, 3), round(up, 3)],
         "kappa": round(kappa(a, b), 3), "kappa_ci": [round(boots[49], 3), round(boots[1949], 3)],
         "confusion_first_vs_second": {f"{x}|{y}": c for (x, y), c in sorted(conf.items())}, "disagreements": dis}
    print(f"{name}: n={n} agree={k} ({100*k/n:.0f}%, 95% CI {100*lo:.0f}-{100*up:.0f}) kappa={r['kappa']} [{r['kappa_ci'][0]}, {r['kappa_ci'][1]}]")
    return r

out = {}
S = m["screen"]
ids = [x[0] for x in S]
first = [x[4] for x in S]; second = [x[2] for x in S]
out["screening_include_exclude"] = summary("Screening include/exclude", first, second, ids)
# by stratum of the first decision
for stratum in ("title", "abstract", "include"):
    sel = [i for i, x in enumerate(S) if (stratum == "title" and x[5] == "title") or (stratum == "abstract" and x[4] == "Exclude" and x[5] != "title") or (stratum == "include" and x[4] == "Include")]
    k = sum(first[i] == second[i] for i in sel)
    out[f"screening_stratum_{stratum}"] = {"n": len(sel), "agree": k}
    print(f"   stratum {stratum}: {k}/{len(sel)}")
# exclusion reasons where both excluded at abstract stage
both = [(x[0], x[5], x[3]) for x in S if x[4] == "Exclude" and x[2] == "Exclude" and x[5] != "title"]
out["exclusion_reason_agreement"] = {"n": len(both), "agree": sum(1 for _, a, b in both if a == b[:2]), "pairs": both}
print("   exclusion reason (abstract-stage, both exclude):", out["exclusion_reason_agreement"]["agree"], "/", len(both))
C = m["coding"]
cid = [x[0] for x in C]
out["coding_mechanism"] = summary("Mechanism", [x[3] for x in C], [x[2] for x in C], cid)
out["coding_assumption"] = summary("Assumption", [x[5] for x in C], [x[4] for x in C], cid)
out["coding_method"] = summary("Method", [x[7] for x in C], [x[6] for x in C], cid)
json.dump(out, open(os.path.join(H, "agreement_v5.json"), "w"), indent=1)
