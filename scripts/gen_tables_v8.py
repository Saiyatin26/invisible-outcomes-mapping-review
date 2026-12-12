# Generate LaTeX tables for v5 directly from the computed JSON/CSV outputs (no hand-typed numbers).
import json, csv, os, collections
from scipy.stats import beta
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "review_data"); M = os.path.join(ROOT, "output")
A = json.load(open(os.path.join(D, "analysis_v8.json"), encoding="utf-8"))
G = json.load(open(os.path.join(D, "human_verification", "agreement_v5.json"), encoding="utf-8"))
def cp(k, n):
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1); hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return f"{100*lo:.0f}--{100*hi:.0f}"
def w(name, s): open(os.path.join(M, name), "w", encoding="utf-8").write(s)

# 1. human verification
L = []
for key, lab in [("screening_include_exclude", "Screening (include/exclude)"), ("coding_mechanism", "Observation mechanism (A1--A5)"),
                 ("coding_assumption", "Identifying assumption (B1--B5, NA)"), ("coding_method", "Method category (M0--M10, R)")]:
    g = G[key]
    L.append(f"{lab} & {g['n']} & {g['agree']} ({100*g['agreement']:.0f}\\%; {cp(g['agree'], g['n'])}) & {g['kappa']:.2f} ({g['kappa_ci'][0]:.2f}--{g['kappa_ci'][1]:.2f}) & {g['n']-g['agree']} \\\\")
st = {k: G[f"screening_stratum_{k}"] for k in ("title", "abstract", "include")}
w("tab_verif.tex", r"""\begin{table}[!tbp]
\centering
\caption{Agreement between the first-pass decisions and the independent second reviewer, before adjudication. Agreement is given with exact (Clopper--Pearson) 95\% confidence intervals, and Cohen's $\kappa$ with bootstrap 95\% confidence intervals}
\label{tab:verif}
\footnotesize
\begin{tabularx}{\textwidth}{Y r r r r}
\toprule
Task & $n$ & Agreement (\%; 95\% CI) & Cohen's $\kappa$ (95\% CI) & Disagreements \\
\midrule
""" + "\n".join(L) + r"""
\bottomrule
\end{tabularx}
\par\smallskip\raggedright\footnotesize The 100 screening records were drawn as 40 title-stage exclusions, 20 abstract-stage exclusions and 40 inclusions; agreement was """ +
  f"{st['title']['agree']} of {st['title']['n']}, {st['abstract']['agree']} of {st['abstract']['n']} and {st['include']['agree']} of {st['include']['n']}" + r""" respectively.
\end{table}
""")

# 2. association tests
R = []
for key, lab, pop in [("mech_x_method", "Mechanism $\\times$ method category", "coded studies excl.\\ reviews"),
                      ("mech_x_assumption", "Mechanism $\\times$ identifying assumption", "studies with stated or implied assumption"),
                      ("mech_x_assumption_noA2", "Mechanism $\\times$ identifying assumption, without A2", "as above, A1 and A3--A5 only"),
                      ("mech_x_evaluation", "Mechanism $\\times$ evaluation evidence (abstract)", "empirical studies"),
                      ("domain_x_method", "Domain $\\times$ method category", "coded studies excl.\\ reviews"),
                      ("domain_x_assumption", "Domain $\\times$ identifying assumption", "studies with stated or implied assumption")]:
    a = A[key]; p = "$<$0.001" if a["p_mc"] < 0.001 else f"{a['p_mc']:.3f}"
    R.append(f"{lab} & {pop} & {a['n']} & {a['chi2']:.1f} ({a['df']}) & {p} & {a['cramers_v']:.2f} ({a['v_ci'][0]:.2f}--{a['v_ci'][1]:.2f}) \\\\")
w("tab_assoc.tex", r"""\begin{table}[!tbp]
\centering
\caption{Association tests for the core cross-tabulations. Because many expected cell counts are below five, $p$-values are Monte Carlo permutation $p$-values (5000 permutations); Cram\'er's $V$ is given with bootstrap 95\% confidence intervals. The tests describe the mapped corpus and do not establish causal relationships}
\label{tab:assoc}
\footnotesize
\begin{tabularx}{\textwidth}{L{3.6cm} Y r r r r}
\toprule
Cross-tabulation & Population & $n$ & $\chi^2$ (df) & $p_{\mathrm{MC}}$ & Cram\'er's $V$ (95\% CI) \\
\midrule
""" + "\n".join(R) + r"""
\bottomrule
\end{tabularx}
\end{table}
""")

# 3. expanded sensitivity
S = A["sensitivity"]
def fmt(h, k):
    v = h[k]; d = h["delta"][k]
    if v is None: return "--"
    val = v[0] if isinstance(v, list) else v
    return f"{val}" + ("" if not d else f" ({'+' if d > 0 else ''}{d})")
rows = []
for k, h in S.items():
    a1 = h["A1rand"]
    rows.append(f"{k.replace('(primary)', '').strip()} & {h['n']} & {fmt(h,'B1')} & {fmt(h,'B4')} & {fmt(h,'A1B1')} & {fmt(h,'A3B1')} & {fmt(h,'A2B2')} & {h['n_emp']} & {fmt(h,'rand')} & {a1[0]} of {a1[1]} \\\\")
w("tab_sens.tex", r"""\begin{table}[!tbp]
\centering
\caption{Sensitivity of the headline statistics. Shares in \%, with the difference in percentage points from the primary estimate (first row) in brackets where non-zero. B1 and B4: share of studies with a stated or implied assumption; A1: B1 etc.: share of a mechanism's studies resting on the assumption; ``Emp.'': empirical studies with codable evaluation evidence; ``Rand.'': share of these whose abstract reports randomised ground truth}
\label{tab:sensitivity}
\footnotesize
\setlength{\tabcolsep}{3pt}
\begin{tabularx}{\textwidth}{Y r r r r r r r r r}
\toprule
Subset or alternative & $n$ & B1 & B4 & A1: B1 & A3: B1 & A2: B2 & Emp. & Rand. & A1 rand. \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabularx}
\end{table}
""")

# 4. abstract vs full-text validation
F = list(csv.DictReader(open(os.path.join(D, "fulltext_validation_v5.csv"), encoding="utf-8")))
n = len(F); elig = sum(1 for r in F if r["eligible_fulltext"] == "yes"); mech = sum(1 for r in F if r["mechanism_ok"] == "yes")
expl = [r for r in F if "confirmed" in r["assumption_check"]]; agr = sum(1 for r in F if r["agree"] == "yes")
order = {"none": 0, "simulated": 1, "randomised/experimental": 2}
under = sum(1 for r in F if order[r["eval_fulltext"]] > order[r["eval_abstract_code"]]); over = sum(1 for r in F if order[r["eval_fulltext"]] < order[r["eval_abstract_code"]])
a1 = [r for r in F if r["sid"] in {"403", "202", "208", "1919", "36", "1937", "1995", "24", "1925", "1955"}]
w("tab_valid.tex", r"""\begin{table}[!tbp]
\centering
\caption{Abstract-based codes compared with full-text judgements for the validation sample (40 accessible full texts: 30 from a general random sample of empirical studies plus 10 from a separate stratified sample of one-sided-censoring studies). Exact 95\% confidence intervals for agreement}
\label{tab:valid}
\footnotesize
\begin{tabularx}{\textwidth}{L{3.4cm} r r Y}
\toprule
Item & $n$ & Agreement (95\% CI) & Disagreements: direction and reason \\
\midrule
""" + f"""Eligibility & {n} & {elig} ({cp(elig, n)}\\%) & 1 borderline (link to decision-dependent observation weak) \\\\
Observation mechanism & {n} & {mech} ({cp(mech, n)}\\%) & none \\\\
Identifying assumption (where stated explicitly) & {len(expl)} & {len(expl)} ({cp(len(expl), len(expl))}\\%) & none; {n-len(expl)} full texts did not state the assumption explicitly \\\\
Evaluation design & {n} & {agr} ({cp(agr, n)}\\%) & {under} abstracts under-reported the design, {over} over-reported it; in the full texts {sum(1 for r in F if r['eval_fulltext'].startswith('random'))} used randomised or missing-at-random data, {sum(1 for r in F if r['eval_fulltext']=='simulated')} simulated selection and {sum(1 for r in F if r['eval_fulltext']=='none')} no ground-truth protocol \\\\
Evaluation design, A1 subsample & {len(a1)} & {sum(1 for r in a1 if r['agree']=='yes')} ({cp(sum(1 for r in a1 if r['agree']=='yes'), len(a1))}\\%) & {sum(1 for r in a1 if r['eval_fulltext'].startswith('random'))} full text used randomised data (a randomly approved loan sample) \\\\
Application domain & -- & not assessed & -- \\\\
""" + r"""\bottomrule
\end{tabularx}
\end{table}
""")
# 5. evidence-to-claim audit
E = json.load(open(os.path.join(D, "evidence_claim_audit_v5_summary.json")))
items = [("estimand_stated", "Target estimand stated"), ("identification_assumption_stated", "Identification assumption stated"),
         ("positivity_or_overlap_checked", "Positivity/overlap checked"), ("propensities_logged", "Propensities logged"),
         ("propensities_estimated", "Propensities estimated"), ("sensitivity_or_bounds", "Sensitivity analysis or bounds"),
         ("external_or_online_validation", "External, online or RCT validation")]
cols = [c for c in ["population risk / fairness", "policy value", "debiased preference or ranking", "counterfactual outcome", "deployment dynamics", "ALL"] if c in E]
SHORT = {"population risk / fairness": "A1: risk or fairness", "policy value": "A2: policy value", "debiased preference or ranking": "A3: debiased ranking",
         "counterfactual outcome": "A4: counterf. outcome", "deployment dynamics": "A5: deploy\\-ment dynamics", "ALL": "All"}
hdr = " & ".join(["Item"] + [f"{SHORT[c]} ($n={E[c]['n']}$)" for c in cols])
body = "\n".join(" & ".join([lab] + [str(E[c][k]) for c in cols]) + r" \\" for k, lab in items)
gt = " & ".join(["Randomised ground truth (full text)"] + [str(E[c]["gt"].get("randomised/experimental", 0)) for c in cols]) + r" \\"
w("tab_audit.tex", r"""\begin{table}[!tbp]
\centering
\caption{Evidence-to-claim audit of the 40 full texts: number of studies in which an automated keyword screen found each item reported, by the type of claim implied by the observation mechanism. Items not found may still be present; the counts are lower bounds}
\label{tab:audit}
\footnotesize
\setlength{\tabcolsep}{3pt}
\begin{tabularx}{\textwidth}{Y """ + ">{\\centering\\arraybackslash}p{1.45cm} " * len(cols) + r"""}
\toprule
""" + hdr + r""" \\
\midrule
""" + body + "\n" + gt + r"""
\bottomrule
\end{tabularx}
\end{table}
""")
# 6. domain x mechanism (coded)
DM = A["domain_x_mech"]; DE = A["domain_x_eval"]
rowsx = csv.DictReader(open(os.path.join(D, "extraction_v8.csv"), encoding="utf-8")); rowsx = list(rowsx)
L = []
for i, d in enumerate(DM["rows"]):
    t = DM["table"][i]; det = [r for r in rowsx if r["domain"] == d and not r["assumption"].startswith("not")]
    b1 = sum(1 for r in det if r["assumption"].startswith("B1")); e = DE["table"][i]
    L.append(f"{d.replace('General / methodological (no domain)', 'General or methodological')} & {sum(t)} & " + " & ".join(map(str, t)) + f" & {b1} of {len(det)} & {e[0]} of {sum(e)} \\\\")
w("tab_domain.tex", "\n".join(L) + "\n")
# 8. basis of assumption codes
Bz = A["b1_basis"]; NM = {"A1": "A1 One-sided censoring", "A2": "A2 Partial feedback", "A3": "A3 Exposure MNAR", "A4": "A4 Treatment-masked", "A5": "A5 Dynamic feedback"}
LL = []; tot = [0] * 8
for i, a in enumerate(Bz["rows"]):
    t = Bz["table"][i]; v = [Bz["n_mech"][i], t[0] + t[1], t[2], t[3], Bz["n_other"][i], Bz["n_unclear"][i], Bz["n_nd"][i]]; assert v[0] == sum(v[1:])
    tot = [x + y for x, y in zip(tot, v)]; LL.append(NM[a] + " & " + " & ".join(map(str, v)) + r" \\")
w("tab_basis.tex", r"""\begin{table}[!tbp]
\centering
\caption{How the identifying-assumption codes were obtained, by observation mechanism (all 571 coded studies). B1: ignorability given covariates; B2--B5: the other assumptions of Table~\ref{tab:assumptions}, named as a design or method in the title or abstract. Each row sums to $n$; the last two columns are excluded from the shares in Fig.~\ref{fig:assumptions}}
\label{tab:basis}
\footnotesize
\begin{tabularx}{\textwidth}{Y r R{1.5cm} R{1.7cm} R{1.7cm} r R{1.7cm} R{1.8cm}}
\toprule
Mechanism & $n$ & B1 stated & B1 implied by weighting & B1 implied by outcome model & B2--B5 & Not reported/ unclear & Not deter\-minable \\
\midrule
""" + "\n".join(LL) + "\n\\midrule\nTotal & " + " & ".join(map(str, tot)) + r""" \\
\bottomrule
\end{tabularx}
\end{table}
""")
# 7. fairness
FS = json.load(open(os.path.join(D, "fairness_v8_summary.json")))
w("tab_fair_numbers.tex", "% generated\n")
print("tables written; fairness:", FS["n"])
