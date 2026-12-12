# Reproduce the reported results from the coded data: agreement statistics, association tests, sensitivity analyses,
# LaTeX tables and data figures (written to output/), then compare the headline numbers with those in the article.
# Usage: python scripts/reproduce.py     Exit code 0 means that every comparison matched.
import subprocess, sys, os, json, csv, collections, filecmp, shutil, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, "review_data"); S = os.path.join(R, "scripts"); O = os.path.join(R, "output")
os.makedirs(O, exist_ok=True)
def run(*a):
    r = subprocess.run([sys.executable, os.path.join(S, a[0]), *a[1:]], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=R, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    print(("ok   " if r.returncode == 0 else "FAIL ") + a[0]); 
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
run("agreement_v5.py"); run("analysis_v8.py"); run("gen_tables_v8.py"); run("make_figs.py", D, O)
J = lambda f: json.load(open(os.path.join(D, f), encoding="utf-8"))
rows = list(csv.DictReader(open(os.path.join(D, "extraction_v8.csv"), encoding="utf-8")))
def ids(f): return {int(x) for l in open(os.path.join(D, f), encoding="utf-8") if not l.startswith("#") for x in l.split()}
def codes(f): return {int(l.split()[0]): l.split()[1][:2] for l in open(os.path.join(D, f), encoding="utf-8") if l.strip() and not l.startswith("#")}
raw = sum(v["records_retrieved"] for v in J("search_counts.json").values()); uniq = len(J("deduplicated_v2.json")) - 3
DUP = {1042, 1052, 1348}  # earlier versions of other included studies, merged in v8
ab = (ids("title_screen_includes.txt") | ids("title_screen_v2_new_includes.txt") | ids("title_rescreen_v5.txt") | ids("title_rescreen_v8.txt")) - DUP
ex = codes("abstract_screen_v5_exclusions.txt"); ec = collections.Counter(ex.values())
org = collections.Counter(e["origin"] for e in J("refdb.json")); ag = J("human_verification/agreement_v5.json"); an = J("analysis_v8.json")
det = [r for r in rows if not r["assumption"].startswith("not")]; B = collections.Counter(r["assumption"][:2] for r in det); A = collections.Counter(r["mechanism"][:2] for r in rows)
emp = [r for r in rows if r["contribution_type"] in ("Meth", "Eval", "App") and not r["evaluation"].startswith("not")]; E = collections.Counter(r["evaluation"][:4] for r in emp)
pct = lambda a, b: int(100 * a / b + .5)
def share(m, b): s = [r for r in det if r["mechanism"].startswith(m)]; return (len(s), pct(sum(r["assumption"].startswith(b) for r in s), len(s)))
ft = list(csv.DictReader(open(os.path.join(D, "fulltext_validation_v5.csv"), encoding="utf-8"))); ev = J("evidence_claim_audit_v5_summary.json")
k = lambda t: (round(ag[t]["agreement"] * 100), round(ag[t]["kappa"], 2))
C = [  # (description, recomputed, value reported in the article)
 ("records retrieved", raw, 3054), ("unique records", uniq, 2625), ("duplicates", raw - uniq, 429), ("title-stage exclusions", uniq - len(ab), 1995),
 ("abstracts screened", len(ab), 630), ("abstract-stage exclusions", len(ex), 59), ("E1-E5", [ec[f"E{i}"] for i in range(1, 6)], [18, 6, 19, 2, 14]),
 ("coded studies", len(rows), 571), ("backward / forward / foundational", [org["snowball"], org["forward"], org["seed"] + org["seed-arxiv"]], [67, 154, 18]),
 ("included studies", sum(v for o, v in org.items() if o not in ("excluded-v3", "background", "duplicate-v8")), 810),
 ("mechanisms A1-A5", [A[f"A{i}"] for i in range(1, 6)], [108, 219, 192, 23, 29]), ("studies with stated or implied assumption", len(det), 418),
 ("assumption shares B1-B5 (%)", [pct(B[f"B{i}"], len(det)) for i in range(1, 6)], [33, 38, 7, 5, 17]),
 ("A1 on B1", share("A1", "B1"), (65, 42)), ("A2 on B2", share("A2", "B2"), (205, 77)), ("A3 on B1", share("A3", "B1"), (127, 66)),
 ("empirical studies: randomised/simulated/none", [len(emp), E["real"], E["simu"], E["obse"]], [444, 70, 140, 234]),
 ("screening agreement, kappa", k("screening_include_exclude"), (84, .68)), ("mechanism agreement, kappa", k("coding_mechanism"), (90, .87)),
 ("assumption agreement, kappa", k("coding_assumption"), (60, .41)), ("method agreement, kappa", k("coding_method"), (56, .50)),
 ("Cramer's V", [round(an[x]["cramers_v"], 2) for x in ("mech_x_method", "mech_x_assumption", "mech_x_evaluation", "domain_x_method", "domain_x_assumption")], [0.42, 0.44, 0.18, 0.28, 0.26]),
 ("full texts / evaluation code agrees / randomised", [len(ft), sum(r["agree"] == "yes" for r in ft), sum(r["eval_fulltext"].startswith("randomised") for r in ft)], [40, 18, 13]),
 ("policy-value full texts with bounds (screen)", [ev["policy value"]["n"], ev["policy value"]["sensitivity_or_bounds"]], [20, 0]),
 ("fairness / LLM studies", [sum(r["fairness"] == "yes" for r in rows), sum(r["llm_related"] == "yes" for r in rows)], [62, 16])]
bad = 0
for d, v, e in C:
    ok = v == e; bad += not ok; print("MATCH" if ok else "DIFF ", d, "| recomputed:", v, "" if ok else f"| reported: {e}")
print(f"{len(C) - bad} of {len(C)} comparisons match; tables and figures are in output/"); sys.exit(bad > 0)
