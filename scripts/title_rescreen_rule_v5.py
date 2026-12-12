# Keyword rule used on 11 December 2026 to select title-stage exclusions for re-screening (442 records).
# The rule was written AFTER the second reviewer's disagreements were known; "dyadic" occurs in one of the overturned titles.
# Usage: python title_rescreen_rule_v5.py <review_data folder>
import json, os, re, sys
D = sys.argv[1]
RULE = (r"recommend|bandit|collaborative filter|dyadic|off-policy|counterfactual|propensit|debias|exposure|logged|"
        r"reject inference|missing not at random|MNAR|selective label|selection bias|feedback loop|performativ|"
        r"implicit feedback|learning to rank|click|conversion|unbiased|causal")
# Records already decided in the verification sample and therefore not listed again.
ALREADY_DECIDED = {2447, 2471, 2239, 1512}
recs = json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))
passed = {int(x) for f in ("title_screen_includes.txt", "title_screen_v2_new_includes.txt")
          for l in open(os.path.join(D, f), encoding="utf-8") if not l.startswith("#") for x in l.split()}
excl = [r for r in recs if int(r["sid"]) not in passed]
hit = [r for r in excl if re.search(RULE, r["title"] or "", re.I)]
todo = [r for r in hit if int(r["sid"]) not in ALREADY_DECIDED]
print("title-stage exclusions before re-screening:", len(excl))
print("matched by the rule:", len(hit), "| re-screened:", len(todo), "| not re-screened:", len(excl) - len(todo))
