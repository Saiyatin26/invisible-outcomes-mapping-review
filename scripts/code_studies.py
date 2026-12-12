# Rule-based first-pass coding of included studies from title+abstract (documented, reproducible).
# Output: extraction.csv. Codes are a first pass; manual_overrides.csv (sid,field,value) is applied after.
import json, csv, re, sys, os
data=sys.argv[1]
recs={r["sid"]:r for r in json.load(open(os.path.join(data,"deduplicated.json"),encoding="utf-8"))}
rows=list(csv.DictReader(open(os.path.join(data,"included_after_abstract_screen.csv"),encoding="utf-8")))
MECH={"G1_selective_labels":"A1 one-sided censoring","G2_reject_inference":"A1 one-sided censoring","G7_fair_selective":"A1 one-sided censoring",
      "G4_ope_bandit":"A2 partial (bandit) feedback","G3_recsys_mnar":"A3 exposure/self-selection MNAR","G5_clinical_masked":"A4 treatment-masked outcomes","G6_feedback_loops":"A5 dynamic feedback loops"}
FAM=[("M3 doubly/multiply robust",r"doubly[- ]robust|multiply robust|triply robust|\bDR\b"),
     ("M1 reweighting (IPS/IPW)",r"propensity|inverse (probability|propensity)|importance (weight|sampling)|\bIPS\b|\bIPW\b|self-normali|re-?weight"),
     ("M4 selection/joint model",r"heckman|selection model|joint(ly)? model|entire[- ]space|multi-task|missing[- ]not[- ]at[- ]random model|copula|mixture model"),
     ("M5 bounds/sensitivity",r"bound|partial identification|sensitivity analysis|identification region|robust design"),
     ("M2 outcome model/imputation",r"impute|imputation|pseudo-?label|semi-supervised|self-training|expectation[- ]maximi|\bEM\b|augmentation|parcel|generative|direct method|reward model|label assignment|outlier detection"),
     ("M6 domain adaptation/representation",r"domain adaptation|transfer learning|representation|contrastive|embedding|balancing|disentangl"),
     ("M7 exploration/online",r"explor|bandit algorithm|online learning|regret|active|adaptive(ly)? collect"),
     ("M8 auxiliary unbiased data/experts",r"expert|uniform data|randomi[sz]ed (data|trial|logging)|unbiased data|annotation|counterfactual annotation"),
     ("M10 distributionally robust/pessimistic",r"distributionally robust|pessimis|conservative|wasserstein"),
     ("M9 evaluation/benchmark/dataset",r"benchmark|dataset|test-?bed|evaluation (protocol|framework|metric)|offline evaluation|estimator selection")]
ASSUME=[("B4 unobserved confounding (bounds/sensitivity)",r"unobserved confound|unmeasured confound|hidden confound|sensitivity|bound"),
        ("B5 auxiliary randomized/expert data",r"randomi[sz]ed|uniform data|expert|exploration|annotation"),
        ("B3 parametric MNAR/selection model",r"heckman|selection model|missing[- ]not[- ]at[- ]random|MNAR|nonignorable|non-ignorable"),
        ("B2 known logging propensities",r"logging policy|logged (bandit )?feedback|known propensit|behavio(u)?r policy|logging propensit"),
        ("B1 ignorability given covariates",r".")]
EVAL=[("real selection, real outcomes (randomized/experimental)",r"randomi[sz]ed|A/B|online experiment|field experiment|uniform data|open bandit"),
      ("simulated selection on real data",r"simulat|semi-synthetic|synthetic|supervised-to-bandit|multi-label|benchmark"),
      ("observational only",r".")]
def first(rules,text):
    for name,pat in rules:
        if re.search(pat,text,re.I): return name
    return ""
def allm(rules,text): return "; ".join(n for n,p in rules if re.search(p,text,re.I))
out=[]
for r in rows:
    s=int(r["sid"]); R=recs[s]; text=(R["title"] or "")+" "+(R["abstract"] or "")
    has_ab=bool(R["abstract"])
    out.append({"sid":s,"group":r["group"],"year":R["year"],"type":R["type"],"venue":R["venue"],"cited_by":R["cited_by"],"doi":R["doi"],
        "title":R["title"],"authors":R["authors"],"mechanism":MECH[r["group"]],
        "method_primary":first(FAM,text) or "unclassified","method_all":allm(FAM,text),
        "assumption":first(ASSUME,text) if has_ab else "not determinable (no abstract)",
        "evaluation":first(EVAL,text) if has_ab else "not determinable (no abstract)",
        "llm_related":"yes" if re.search(r"large language model|\bLLM",text,re.I) else "no",
        "fairness":"yes" if re.search(r"fair|discriminat|equit",text,re.I) else "no",
        "extraction_source":"title+abstract" if has_ab else "title only","contribution_type":""})
ov=os.path.join(data,"manual_overrides.csv")
if os.path.exists(ov):
    for o in csv.DictReader(open(ov,encoding="utf-8")):
        for row in out:
            if row["sid"]==int(o["sid"]): row[o["field"]]=o["value"]
with open(os.path.join(data,"extraction.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
import collections
for k in ["mechanism","method_primary","assumption","evaluation","llm_related","fairness","extraction_source"]:
    print(k, dict(collections.Counter(o[k] for o in out)))
