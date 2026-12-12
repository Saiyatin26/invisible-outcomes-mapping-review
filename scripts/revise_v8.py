# Build extraction_v8.csv from extraction_v5.csv (nothing is overwritten):
#  1. merge three renamed duplicates (same abstract/arXiv record under an earlier title)
#  2. add the studies accepted in the v8 re-screening of all remaining title-stage exclusions (rescreen_v8.txt)
#  3. correct one LLM flag; 4. add 'assumption_basis' (how the assumption code was obtained)
#  5. apply the full-text check of A1/A3 studies coded B1 (fulltext_b1_v8.csv), if present
import csv, json, os, re, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "review_data")
d2 = {r["sid"]: r for r in json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))}
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from domain_rule_v8 import domain
rows = list(csv.DictReader(open(os.path.join(D, "extraction_v5.csv"), encoding="utf-8"))); fields = list(rows[0].keys())
full = lambda col, code: next(r[col] for r in rows if r[col].split()[0] == code) if code != "NA" else "not determinable"
DUP = {1042: 2061, 1052: 2479, 1348: 2216}
EVAL = [("real selection, real outcomes (randomized/experimental)", r"randomi[sz]ed|A/B|online experiment|field experiment|uniform data|open bandit|randomly exposed|fully[- ]observed"),
        ("simulated selection on real data", r"simulat|semi-synthetic|synthetic|supervised-to-bandit|multi-label|benchmark")]
log = [["sid", "change", "from", "to", "reason", "status"]]
for s, k in DUP.items(): log.append([s, "merged as duplicate", "separate study", f"duplicate of {k}", "Same work under an earlier title (identical abstract or same arXiv identifier)", "verified against arXiv/abstract"])
rows = [r for r in rows if int(r["sid"]) not in DUP]
for l in open(os.path.join(D, "rescreen_v8.txt"), encoding="utf-8"):
    p = [x.strip() for x in l.split("|")]
    if l.startswith("#") or p[1] != "INCLUDE": continue
    s = int(p[0]); a, m, b, t, llm = p[2].split(","); R = d2[s]; tx = (R["title"] or "") + " " + (R["abstract"] or "")
    rows.append({"sid": s, "group": R["groups"][0], "year": R["year"], "type": R["type"], "venue": R["venue"] or "", "cited_by": R["cited_by"], "doi": R["doi"],
                 "title": R["title"], "authors": R["authors"], "mechanism": full("mechanism", a), "method_primary": full("method_primary", m), "method_all": "",
                 "assumption": full("assumption", b), "evaluation": next((n for n, q in EVAL if re.search(q, tx, re.I)), "observational only"), "llm_related": llm,
                 "fairness": "yes" if re.search(r"fair|discriminat|equit", tx, re.I) else "no", "extraction_source": "title+abstract", "contribution_type": t,
                 "source_search": "v8-rescreen", "domain": ""})
    log.append([s, "added", "title-stage exclusion", "included: " + p[2], p[3], "AI-proposed, human confirmation pending"])
# Fairness flag: the keyword pattern fair|discriminat|equit also matched unrelated uses; these were checked one by one.
NOTFAIR = {210: "AUROC discrimination", 374: "discriminative capability", 499: "discriminatory power of a scorecard", 609: "discrimination (AUC)", 610: "discriminative autoencoder", 611: "discrimination (AUC)",
 1398: "arm-discrimination test", 1459: "discrimination and calibration of a prediction model", 1921: "discriminative performance", 2040: "indiscriminate", 2325: "a fair amount of", 2422: "indiscriminately",
 2446: "discriminative-invariant representation", 2486: "indiscriminately", 2493: "indiscriminately", 2508: "discrimination module"}
F = os.path.join(D, "fulltext_b1_v8.csv"); ft = {int(r["sid"]): r for r in csv.DictReader(open(F, encoding="utf-8"))} if os.path.exists(F) else {}
for q in csv.DictReader(open(os.path.join(D, "fulltext_validation_v5.csv"), encoding="utf-8")):
    if "B1 confirmed" in q["assumption_check"]: ft.setdefault(int(q["sid"]), {"finding": "stated", "new_code": "", "reason": ""})
IGN = r"ignorab|unconfounded|missing at random|\bMAR\b|exchangeab|no unmeasured|no unobserved|covariate shift|conditional(?:ly)? independen|selection on observables"
for r in rows:
    s = int(r["sid"]); m = r["method_primary"].split()[0]; b = r["assumption"][:2]
    if s == 1107: log.append([s, "LLM flag", "yes", "no", "Review of rating imputation; LLMs are only named as one technique", "rule correction"]); r["llm_related"] = "no"
    if s in NOTFAIR: log.append([s, "fairness flag", r["fairness"], "no", "Keyword matched another sense: " + NOTFAIR[s], "checked against the abstract by the AI assistant"]); r["fairness"] = "no"
    r["assumption_fulltext"] = ""; r["assumption_v7_rule"] = r["assumption"]
    if s == 2061: n = full("method_primary", "M3"); log.append([s, "method code", r["method_primary"], n, "Abstract and full text describe inverse-propensity and doubly robust estimators; the duplicate record 1042 was already coded M3", "verified in full text"]); r["method_primary"] = n; m = "M3"
    if s in ft:
        q = ft[s]; r["assumption_fulltext"] = q["finding"]
        if q["new_code"] and q["new_code"] != b:
            n = full("assumption", q["new_code"]); log.append([s, "assumption code", r["assumption"], n, q["reason"], "AI-assisted full-text reading, human confirmation pending"]); r["assumption"] = n; b = r["assumption"][:2]
    ab = d2[s].get("abstract") or ""; t = (r["title"] or "") + " " + ab
    if b == "no": v = "not determinable"
    elif s in ft and ft[s]["finding"] in ("stated", "contradicted") and b != "no": v = "stated in full text"
    elif not ab: v = "title only"
    elif b != "B1": v = "design or method named in abstract"
    elif re.search(IGN, t, re.I) and not re.search(r"not[- ]missing at random", t, re.I): v = "stated in abstract"
    elif m in ("M1", "M3") or (s in ft and ft[s]["finding"] == "estimator"): v = "implied by weighting estimator"
    elif m == "M2": v = "implied by outcome model"
    else: v = "default (nothing else reported)"
    r["assumption_basis"] = v
    if ab:
        n = domain(t)[0]
        if n != r["domain"] and r["source_search"] != "v8-rescreen": log.append([s, "domain", r["domain"], n, "Keyword rule corrected (word boundaries)", "rule correction"])
        r["domain"] = n
    if b == "B1" and v in ("default (nothing else reported)", "title only"): r["assumption"] = "not reported/unclear"  # v8 rule: B1 is no longer assigned by default
fields += ["assumption_basis", "assumption_fulltext", "assumption_v7_rule"]
rows.sort(key=lambda r: int(r["sid"]))
with open(os.path.join(D, "extraction_v8.csv"), "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
with open(os.path.join(D, "coding_changes_v8.csv"), "w", newline="", encoding="utf-8") as f: csv.writer(f).writerows(log)
print(len(rows), collections.Counter(x[1] for x in log[1:])); print(collections.Counter(r["assumption_basis"] for r in rows if r["assumption"].startswith("B1")))
for a in ("A1", "A3"): print(a, collections.Counter(r["assumption_basis"] for r in rows if r["assumption"].startswith("B1") and r["mechanism"].startswith(a)))
