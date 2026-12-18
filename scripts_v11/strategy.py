"""Shared search strategy for OpenAlex, Semantic Scholar and Scopus (v11, 18 December 2026).
One concept definition -> one query string per database. Layers:
  core          seven concept groups of the original search (G1-G7)
  supplementary four vocabularies added on 16 Dec 2026 (G8)
  expansion     terms added on 18 Dec 2026 (reason for each term in the last field)
  probe         context-free reject-inference query used only for the like-for-like three-database comparison
Each entry: id, group, layer, problem terms (OR), context terms (OR, may be empty), literal (phrase must occur unstemmed), rationale."""
ML = ["machine learning", "algorithm", "classifier", "decision"]
CR = ["credit scoring", "lending", "loan", "credit risk"]
RC = ["recommender", "recommendation", "implicit feedback", "ratings"]
BD = ["contextual bandit", "logged data", "logging policy", "recommendation", "ranking"]
PM = ["machine learning", "prediction model", "risk prediction"]
S = [
 ("G1c", "G1", "core", ["selective labels","selectively labeled","selective feedback","missing outcomes","unobserved outcomes","one-sided feedback","censored feedback"], ML, False, "original group"),
 ("G2c", "G2", "core", ["reject inference","rejected applicants","selection bias"], CR, False, "original group"),
 ("G3c", "G3", "core", ["missing not at random","exposure bias"], RC, False, "original group"),
 ("G3d", "G3", "core", ["selection bias"], ["recommender","recommendation","collaborative filtering","implicit feedback"], True, "original group; literal match because stemming maps 'recommended' in medical abstracts to 'recommender'"),
 ("G4c", "G4", "core", ["off-policy evaluation","counterfactual evaluation","off-policy learning","bandit feedback"], BD, False, "original group"),
 ("G4d", "G4", "core", ["counterfactual risk minimization","logged bandit feedback"], [], False, "original group"),
 ("G5c", "G5", "core", ["treatment paradox","treatment-masked","label indeterminacy","confounding by indication","counterfactual prediction"], PM, False, "original group"),
 ("G6c", "G6", "core", ["performative prediction"], [], True, "original group; literal match because stemming maps 'performance prediction' to the same form"),
 ("G6d", "G6", "core", ["runaway feedback"], [], False, "original group"),
 ("G6e", "G6", "core", ["feedback loop"], ["selective labels","predictive policing","label bias","lending"], False, "original group"),
 ("G7c", "G7", "core", ["selective labels","missing outcomes","unobserved outcomes","counterfactual risk assessment"], ["fairness"], False, "original group"),
 ("G8a", "G8", "supplementary", ["unbiased learning to rank","counterfactual learning to rank"], [], True, "supplementary search of 16 December"),
 ("G8b", "G8", "supplementary", ["delayed feedback"], ["conversion rate"], True, "supplementary search of 16 December"),
 ("G8c", "G8", "supplementary", ["apple tasting"], ["learning","feedback"], True, "supplementary search of 16 December"),
 ("G1x", "G1", "expansion", ["verification bias"], ["machine learning","algorithm","classifier","prediction"], True, "biostatistical name for one-sided outcome verification"),
 ("G1y", "G1", "expansion", ["partial feedback"], ["classification","learning"], True, "online-learning name for outcomes seen only after one action"),
 ("G2x", "G2", "expansion", ["sample selection","rejected applications","rejected loans"], ["credit scoring","credit risk"], True, "econometric wording of reject inference"),
 ("G3x", "G3", "expansion", ["unbiased recommendation","debiased recommendation","inverse propensity","debiasing"], ["recommender","recommendation"], True, "current name of exposure-bias correction in recommendation"),
 ("G3y", "G3", "expansion", ["missing not at random"], ["matrix completion"], True, "statistical name of the recommender problem"),
 ("G3z", "G3", "expansion", ["selection bias"], ["conversion rate","click-through rate"], True, "post-click conversion estimation in advertising"),
 ("G3w", "G3", "expansion", ["position bias"], ["click","implicit feedback"], True, "observation bias in ranked lists"),
 ("G4x", "G4", "expansion", ["off-policy evaluation","off-policy estimation","offline policy evaluation","off-policy learning"], ["bandit","inverse propensity","importance weighting","doubly robust"], True, "original context terms missed estimator papers"),
 ("G4y", "G4", "expansion", ["counterfactual learning","offline evaluation"], ["bandit","logged","ranking"], True, "alternative names of learning from logs"),
 ("G4z", "G4", "expansion", ["offline contextual bandit","offline contextual bandits","empirical welfare maximization"], [], True, "current ML name; econometric name of policy learning"),
 ("G4w", "G4", "expansion", ["policy learning"], ["observational data"], True, "statistical name of policy learning from one-arm outcomes"),
 ("G5x", "G5", "expansion", ["prediction under intervention","prediction under interventions","predictions under interventions","predictions under intervention","treatment drop-in"], [], True, "biostatistical names of treatment-masked prediction"),
 ("G6x", "G6", "expansion", ["feedback loop","feedback loops"], ["recommender systems","recommender system"], True, "feedback loops in recommendation, absent from original context terms"),
 ("G6y", "G6", "expansion", ["outcome performativity","algorithmic confounding"], [], True, "recent names of outcome-changing predictions"),
 ("G7x", "G7", "expansion", ["label bias","sample selection bias","risk assessment instruments"], ["fairness"], True, "fairness work that names the biased label instead of the missing one"),
 ("P2", "G2", "probe", ["reject inference","rejected applicants"], [], False, "reproduces the scope of the supplied Scopus export"),
]
q = lambda t: f'"{t}"' if (" " in t or "-" in t) else t
def openalex(p, c): return (p and "(" + " OR ".join(map(q, p)) + ")") + ((" AND (" + " OR ".join(map(q, c)) + ")") if c else "")
def s2(p, c): return "(" + " | ".join(map(q, p)) + ")" + ((" + (" + " | ".join(map(q, c)) + ")") if c else "")
def scopus(p, c):
    b = lambda t: "{" + t + "}"           # braces = exact phrase in Scopus
    return "TITLE-ABS-KEY(" + " OR ".join(f'"{t}"' for t in p) + ")" + ((" AND TITLE-ABS-KEY(" + " OR ".join(f'"{t}"' for t in c) + ")") if c else "") + " AND PUBYEAR > 2009 AND PUBYEAR < 2027"
