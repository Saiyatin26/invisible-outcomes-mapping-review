# Reproduce the reported results from the coded data: agreement statistics, association tests, sensitivity analyses,
# LaTeX tables and data figures (written to output/), then compare the headline numbers with the recorded values.
# Usage: python scripts/reproduce.py     Exit code 0 means that every comparison matched.
import subprocess, sys, os, re, json, csv, collections, filecmp, shutil, tempfile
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
raw = sum(v["records_retrieved"] for v in J("search_counts.json").values()) + sum(int(r["hits"]) for r in csv.DictReader(open(os.path.join(D, "vocab_check_log_v9.csv"), encoding="utf-8")))
SS = {int(l.split("|")[0]): l.split("|")[1].split() for l in open(os.path.join(D, "supp_screen_v10.txt"), encoding="utf-8") if not l.startswith("#")}
merged = {s for s, v in SS.items() if v[0] == "DUPLICATE"}; uniq = len(J("deduplicated_v2.json")) - 3 - len(merged)
DUP = {1042, 1052, 1348}  # earlier versions of other included studies, merged in v8
ab = (ids("title_screen_includes.txt") | ids("title_screen_v2_new_includes.txt") | ids("title_rescreen_v5.txt") | ids("title_rescreen_v8.txt")) - DUP | (set(SS) - merged)
ex = {**codes("abstract_screen_v5_exclusions.txt"), **{s: v[1] for s, v in SS.items() if v[0] == "EXCLUDE"}}; ec = collections.Counter(ex.values())
org = collections.Counter(e["origin"] for e in J("refdb.json")); ag = J("human_verification/agreement_v5.json"); an = J("analysis_v8.json")
det = [r for r in rows if not r["assumption"].startswith("not")]; B = collections.Counter(r["assumption"][:2] for r in det); A = collections.Counter(r["mechanism"][:2] for r in rows)
emp = [r for r in rows if r["contribution_type"] in ("Meth", "Eval", "App") and not r["evaluation"].startswith("not")]; E = collections.Counter(r["evaluation"][:4] for r in emp)
pct = lambda a, b: int(100 * a / b + .5)
def share(m, b): s = [r for r in det if r["mechanism"].startswith(m)]; return (len(s), pct(sum(r["assumption"].startswith(b) for r in s), len(s)))
ft = list(csv.DictReader(open(os.path.join(D, "fulltext_validation_v5.csv"), encoding="utf-8"))); ev = J("evidence_claim_audit_v5_summary.json")
k = lambda t: (round(ag[t]["agreement"] * 100), round(ag[t]["kappa"], 2))
C = [  # (description, recomputed, recorded value)
 ("records retrieved", raw, 3204), ("unique records", uniq, 2745), ("duplicates", raw - uniq, 459), ("title-stage exclusions", uniq - len(ab), 1995),
 ("abstracts screened", len(ab), 750), ("abstract-stage exclusions", len(ex), 69), ("E1-E5", [ec[f"E{i}"] for i in range(1, 6)], [26, 6, 19, 4, 14]),
 ("coded studies", len(rows), 681), ("backward / forward / foundational", [org["snowball"], org["forward"], org["seed"] + org["seed-arxiv"]], [64, 141, 18]),
 ("included studies", sum(v for o, v in org.items() if o not in ("v11", "excluded-v3", "background", "duplicate-v8", "duplicate-v10")), 904),
 ("mechanisms A1-A5", [A[f"A{i}"] for i in range(1, 6)], [113, 220, 295, 23, 30]), ("studies with stated or implied assumption", len(det), 489),
 ("assumption shares B1-B5 (%)", [pct(B[f"B{i}"], len(det)) for i in range(1, 6)], [36, 34, 10, 4, 16]),
 ("A1 on B1", share("A1", "B1"), (70, 39)), ("A2 on B2", share("A2", "B2"), (206, 77)), ("A3 on B1", share("A3", "B1"), (192, 65)),
 ("empirical studies: randomised/simulated/none", [len(emp), E["real"], E["simu"], E["obse"]], [543, 75, 180, 288]),
 ("screening agreement, kappa", k("screening_include_exclude"), (84, .68)), ("mechanism agreement, kappa", k("coding_mechanism"), (90, .87)),
 ("assumption agreement, kappa", k("coding_assumption"), (60, .41)), ("method agreement, kappa", k("coding_method"), (56, .50)),
 ("Cramer's V", [round(an[x]["cramers_v"], 2) for x in ("mech_x_method", "mech_x_assumption", "mech_x_evaluation", "domain_x_method", "domain_x_assumption")], [0.40, 0.45, 0.15, 0.28, 0.26]),
 ("full texts / evaluation code agrees / randomised", [len(ft), sum(r["agree"] == "yes" for r in ft), sum(r["eval_fulltext"].startswith("randomised") for r in ft)], [40, 18, 13]),
 ("policy-value full texts with bounds (screen)", [ev["policy value"]["n"], ev["policy value"]["sensitivity_or_bounds"]], [20, 0]),
 ("fairness / LLM studies", [sum(r["fairness"] == "yes" for r in rows), sum(r["llm_related"] == "yes" for r in rows)], [63, 18])]
rank2 = sum(bool(re.search(r"learning.to.rank|position.bias|\brank(ing|er)?s?\b|click", r["title"], re.I)) for r in rows if r["mechanism"].startswith("A2"))
C += [("ranking studies coded A2; shares of A2, A3 if all were A3 (%)", [rank2, pct(A["A2"] - rank2, len(rows)), pct(A["A3"] + rank2, len(rows))], [31, 28, 48]),
      ("second-reviewer coding sample, first-pass A1-A5", [sum(r[2] == f"A{i}" for r in J("human_verification/matched.json")["coding"]) for i in range(1, 6)], [10, 16, 14, 6, 4]),
      ("AI re-reading of 100 title exclusions: possibly eligible, unclear", [sum(r["possibly_eligible"] == k for r in csv.DictReader(open(os.path.join(D, "title_exclusion_reread_v10.csv"), encoding="utf-8-sig"))) for k in ("yes", "unsure")], [3, 9]),
      ("A2 studies not resting on B2", sum(not r["assumption"].startswith("B2") for r in det if r["mechanism"].startswith("A2")), 47),
      ("A3 studies resting on B2", sum(r["assumption"].startswith("B2") for r in det if r["mechanism"].startswith("A3")), 5)]
bad = 0
for d, v, e in C:
    ok = v == e; bad += not ok; print("MATCH" if ok else "DIFF ", d, "| recomputed:", v, "" if ok else f"| reported: {e}")
print(f"{len(C) - bad} of {len(C)} comparisons match; tables and figures are in output/"); sys.exit(bad > 0)
