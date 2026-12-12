# Analysis 7 (fairness with invisible outcomes): structured keyword coding of the fairness-flagged coded studies
# from titles and abstracts (no full-text extraction). Codes: whether the fairness notion needs outcomes for the
# unlabelled group (error-rate/calibration metrics), how unlabelled units are treated (method family / assumption),
# whether bounds or uncertainty are reported, and whether post-deployment feedback is considered.
import csv, json, os, re, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "review_data")
dd = {r["sid"]: r for r in json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))}
rows = [r for r in csv.DictReader(open(os.path.join(D, "extraction_v8.csv"), encoding="utf-8")) if r["fairness"] == "yes"]
OUTCOME_METRIC = r"equal(ized)? opportunit|equali[sz]ed odds|false (positive|negative) rate|true positive rate|calibrat|predictive parity|error rate|accuracy (parity|gap)|disparit\w* in (accuracy|error)"
PARITY_METRIC = r"demographic parity|statistical parity|exposure fairness|fairness of exposure|equal exposure|group exposure"
BOUNDS = r"bound|partial identification|sensitivity|confidence|uncertaint|interval"
out = []
for r in rows:
    R = dd[int(r["sid"])]; t = (R["title"] or "") + " " + (R["abstract"] or "")
    m = r["method_primary"].split()[0]; a = r["assumption"][:2]
    treat = ("exploration / data collection" if m == "M7" or a == "B5" else "bounds / partial identification" if m == "M5" or a == "B4"
             else "imputation / outcome modelling" if m in ("M2", "M6") else "reweighting / doubly robust" if m in ("M1", "M3")
             else "selection model" if m == "M4" or a == "B3" else "problem analysis / evaluation" if m in ("M0", "M9") else "other")
    out.append({"sid": r["sid"], "mechanism": r["mechanism"][:2], "assumption": a,
                "metric_needs_unobserved_outcomes": "yes" if re.search(OUTCOME_METRIC, t, re.I) else ("no (parity/exposure)" if re.search(PARITY_METRIC, t, re.I) else "not stated"),
                "treatment_of_unlabelled": treat, "uncertainty_or_bounds_mentioned": "yes" if re.search(BOUNDS, t, re.I) else "no",
                "post_deployment_feedback": "yes" if r["mechanism"].startswith("A5") or re.search(r"feedback loop|long-term|dynamic|repeated|sequential", t, re.I) else "no"})
with open(os.path.join(D, "fairness_v8.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
S = {"n": len(out)}
for k in ("mechanism", "metric_needs_unobserved_outcomes", "treatment_of_unlabelled", "uncertainty_or_bounds_mentioned", "post_deployment_feedback", "assumption"):
    S[k] = dict(collections.Counter(o[k] for o in out))
# claims that need unobserved outcomes, by treatment of unlabelled units
S["outcome_metric_x_treatment"] = dict(collections.Counter(o["treatment_of_unlabelled"] for o in out if o["metric_needs_unobserved_outcomes"] == "yes"))
S["outcome_metric_B1"] = sum(1 for o in out if o["metric_needs_unobserved_outcomes"] == "yes" and o["assumption"] == "B1")
S["outcome_metric_n"] = sum(1 for o in out if o["metric_needs_unobserved_outcomes"] == "yes")
json.dump(S, open(os.path.join(D, "fairness_v8_summary.json"), "w"), indent=1)
print(json.dumps(S, indent=1))
