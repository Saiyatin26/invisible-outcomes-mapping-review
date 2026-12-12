# Analysis 6 (evidence-to-claim / identifiability audit) on the 40 full texts of the validation sample.
# For each full text, an automated keyword screen (patterns below) marks whether an item is REPORTED; every
# item not matched is "not found by the screen" (absence of reporting is not proof the analysis was not done).
# Ground-truth source is taken from the full-text judgement in fulltext_validation_v5.csv.
# Output: review_data/evidence_claim_audit_v5.csv and a summary printed by claim type.
import csv, os, re, sys, json, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "review_data")
TXT = sys.argv[1]  # folder with <sid>.txt full texts (untrusted data; read only)
ft = {r["sid"]: r for r in csv.DictReader(open(os.path.join(D, "fulltext_validation_v5.csv"), encoding="utf-8"))}
ext = {r["sid"]: r for r in csv.DictReader(open(os.path.join(D, "extraction_v5.csv"), encoding="utf-8"))}
PAT = {
    "estimand_stated": r"\bestimand\b|target (quantity|parameter|policy value)|value of (the|a) (target|evaluation) policy|policy value|population risk|counterfactual (risk|outcome)s? (of|for|under)|average treatment effect",
    "identification_assumption_stated": r"(assum\w*|condition)[^.]{0,80}(unconfound\w*|ignorab\w*|no unmeasured|exchangeab\w*|missing at random|positivity|overlap|common support|known (logging )?propensit\w*|logged propensit\w*|exclusion restriction|consistency)",
    "positivity_or_overlap_checked": r"(overlap|positivity|support)[^.]{0,60}(check|diagnos|assess|verif|violat|deficien|weak|limited|clip|trunc)|effective sample size|propensity (score )?distribution",
    "propensities_logged": r"logged propensit\w*|logging propensit\w*|propensit\w* (are|is|were) (known|logged|recorded)|known logging polic\w*|uniform(ly)? random (logging|policy)",
    "propensities_estimated": r"estimat\w* (the )?propensit\w*|propensit\w* (are|is|were) estimated|propensity model|learned propensit\w*",
    "sensitivity_or_bounds": r"sensitivity analys\w*|partial identification|sharp bounds|worst-case bound|bounds on (the )?(policy value|risk|performance|outcome)|identified set",
    "external_or_online_validation": r"online (A/B )?test|A/B test|online experiment|deployed (in|on|at)|production (system|traffic)|field (experiment|deployment)|randomi[sz]ed controlled trial",
}
CLAIM = {"A1": "population risk / fairness", "A2": "policy value", "A3": "debiased preference or ranking", "A4": "counterfactual outcome", "A5": "deployment dynamics"}
rows = []
for sid, f in ft.items():
    p = os.path.join(TXT, f"{sid}.txt")
    if not os.path.exists(p):
        continue
    t = re.sub(r"\s+", " ", open(p, encoding="utf-8", errors="ignore").read())
    t = t.split(" References ")[0] if " References " in t else t
    e = ext.get(sid, {})
    mech = (e.get("mechanism") or "")[:2]
    r = {"sid": sid, "mechanism": mech, "claim_type": CLAIM.get(mech, ""), "ground_truth_source": f["eval_fulltext"]}
    for k, pat in PAT.items():
        r[k] = "reported" if re.search(pat, t, re.I) else "not found"
    rows.append(r)
with open(os.path.join(D, "evidence_claim_audit_v5.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("audited:", len(rows))
items = list(PAT.keys())
summ = {}
for ct in list(CLAIM.values()) + ["ALL"]:
    sub = [r for r in rows if r["claim_type"] == ct or ct == "ALL"]
    if not sub: continue
    summ[ct] = {"n": len(sub), **{k: sum(1 for r in sub if r[k] == "reported") for k in items},
                "gt": dict(collections.Counter(r["ground_truth_source"] for r in sub))}
    print(ct, summ[ct])
json.dump(summ, open(os.path.join(D, "evidence_claim_audit_v5_summary.json"), "w"), indent=1)
