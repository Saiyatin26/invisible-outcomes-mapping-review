"""Automation-assisted title/abstract pre-screening of the new works. A TF-IDF + logistic-regression classifier is trained on the v10 decisions
(included vs not included) and applied to works without an earlier decision. The threshold is the score that keeps 99% of the included studies in 10-fold cross-validation.
Works below it are marked 'ineligible by automation' (PRISMA 2020 box); a random sample of 150 of them (seed 20261218) is read to estimate what is lost."""
import json, csv, numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import cross_val_predict, StratifiedKFold
W = json.load(open("works.json", encoding="utf-8")); tx = lambda w: (w["title"] + " ") * 2 + w["abstract"][:2500]
A = [w for w in W if w["v10"]]; N = [w for w in W if not w["v10"]]; y = np.array([w["v10"] == "included" for w in A])
mk = lambda: make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, stop_words="english"), LogisticRegression(C=10, class_weight="balanced", max_iter=3000))
p = cross_val_predict(mk(), [tx(w) for w in A], y, cv=StratifiedKFold(10, shuffle=True, random_state=20261218), method="predict_proba")[:, 1]
th = float(np.quantile(p[y], .01)); print("train", len(A), y.sum(), "threshold", round(th, 4), "CV recall", (p[y] >= th).mean(), "specificity", (p[~y] < th).mean())
m = mk().fit([tx(w) for w in A], y); s = m.predict_proba([tx(w) for w in N])[:, 1]; citing = [bool(w["cite"]) for w in N]
keep = [bool(a >= th or c) for a, c in zip(s, citing)]; print("new", len(N), "to read", sum(keep), "automation", len(N) - sum(keep))
out = [dict(work=w["work"], score=round(float(a), 4), read=k) for w, a, k in zip(N, s, keep)]
ex = [o["work"] for o in out if not o["read"]]; smp = sorted(np.random.default_rng(20261218).choice(ex, min(150, len(ex)), replace=False).tolist())
json.dump(dict(threshold=th, cv_recall=float((p[y] >= th).mean()), cv_specificity=float((p[~y] < th).mean()), n_train=len(A), records=out, audit_sample=smp), open("prescreen.json", "w"))
import collections; print(np.histogram(s[np.array(keep)], bins=[0, .05, .1, .2, .3, .5, .7, .9, 1]))
