"""Real-data illustration of the workflow on the Coat data (Schnabel et al. 2016): 290 users, 300 coats.
Training ratings were chosen by the users (self-selection, A3); 16 further ratings per user were for randomly drawn coats (B5 evidence).
Order: every estimate from the self-selected data is computed before the random sample is read. Seed 20261218.
Usage: python demo_coat.py <folder coat> <output json>"""
import json, sys, numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
D, out = sys.argv[1], sys.argv[2]; rng = np.random.default_rng(20261218); L = lambda f: np.loadtxt(f"{D}/{f}")
R = L("train.ascii"); U = L("user_item_features/user_features.ascii"); V = L("user_item_features/item_features.ascii"); n, m = R.shape; O = R > 0
# fixed model under evaluation: user mean + item mean - grand mean, shrunk, fitted on half of the self-selected ratings; the other half is the (selected) test set
A = np.zeros_like(O)
for u in range(n): A[u, rng.permutation(np.flatnonzero(O[u]))[:12]] = True
T = O & ~A; g = R[A].mean(); k = 5
bu = ((R - g) * A).sum(1) / (A.sum(1) + k); bi = ((R - g - bu[:, None]) * A).sum(0) / (A.sum(0) + k)
P = np.clip(g + bu[:, None] + bi[None, :], 1, 5)
Y1 = (R >= 4).astype(float)              # estimand 1: share of all user-coat pairs that the user would rate 4 or 5
Y2 = np.abs(R - P)                       # estimand 2: mean absolute error of the fixed model over all pairs
# step 4: propensities P(observed | user and item features), logistic main effects + user-group x item interactions
X = np.hstack([np.repeat(U, m, 0), np.tile(V, (n, 1)), np.hstack([np.repeat(U[:, [j]], m, 0) * np.tile(V, (n, 1)) for j in range(2)])])
def prop(S):
    f = LogisticRegression(C=0.1, max_iter=2000).fit(X, S.ravel()); return f.predict_proba(X)[:, 1].reshape(n, m)
pO, pT = prop(O), prop(T)
def est(Y, S, p, w=None):
    c = np.ones(n) if w is None else w; s = S * c[:, None]
    return (s * Y).sum() / s.sum(), (s * Y / p).sum() / (s / p).sum()
# outcome model for augmented (doubly robust) estimate
def aug(Y, S, p, w=None):
    c = np.ones(n) if w is None else w; s = (S * c[:, None]).ravel(); i = s > 0
    from sklearn.linear_model import Ridge
    f = Ridge(alpha=10).fit(X[i], Y.ravel()[i], s[i]); h = f.predict(X).reshape(n, m)
    cw = c[:, None] * np.ones((1, m)); return (cw * h).sum() / cw.sum() + ((S * cw) * (Y - h) / p).sum() / ((S * cw) / p).sum()
def boot(f, B=1000):
    v = np.array([f(np.bincount(rng.integers(0, n, n), minlength=n).astype(float)) for _ in range(B)]); return np.percentile(v, [2.5, 97.5], axis=0)
res = {"pairs": n * m, "observed": int(O.sum()), "observed_share": float(O.mean()), "propensity": {"min": float(pO.min()), "p1": float(np.percentile(pO, 1)), "median": float(np.median(pO)), "max": float(pO.max()), "ess_share": float((1 / pO[O]).sum() ** 2 / (1 / pO[O] ** 2).sum() / O.sum())}}
for nm, Y, S, p in (("share_liked", Y1, O, pO), ("model_mae", Y2, T, pT)):
    a, b = est(Y, S, p); ci = boot(lambda w: est(Y, S, p, w)); d = aug(Y, S, p); cd = boot(lambda w: aug(Y, S, p, w), 200)
    r = {"n": int(S.sum()), "naive": [a, *ci[:, 0]], "ipw": [b, *ci[:, 1]], "dr": [d, *cd]}
    hi = 1.0 if nm == "share_liked" else 4.0; q = S.mean(); r["bounds_no_assumption"] = [a * q, a * q + hi * (1 - q)]
    if nm == "share_liked":   # step 6 sensitivity: odds of liking an unrated coat = odds in the weighted observed data / G
        f = lambda G: a * q + (1 - q) * (b / (1 - b) / G) / (1 + b / (1 - b) / G); r["sensitivity"] = {str(G): f(G) for G in (1, 1.25, 1.5, 2, 3)}
    res[nm] = r
# only now: the random sample
Q = L("test.ascii"); Z = Q > 0; assert Z.sum() == 16 * n
for nm, Y in (("share_liked", (Q >= 4).astype(float)), ("model_mae", np.abs(Q - P))):
    f = lambda w: (Z * w[:, None] * Y).sum() / (Z * w[:, None]).sum(); res[nm]["random_sample"] = [f(np.ones(n)), *boot(f)]; res[nm]["n_random"] = int(Z.sum())
s = res["share_liked"]; t, a, q = s["random_sample"][0], s["naive"][0], s["n"] / (n * m); pu = (t - a * q) / (1 - q); b = s["ipw"][0]; s["G_matching_random_sample"] = (b / (1 - b)) / (pu / (1 - pu))
res["overlap_random_selected"] = int((Z & O).sum()); json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1))
