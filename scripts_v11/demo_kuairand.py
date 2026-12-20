"""Second real-data illustration of the workflow: KuaiRand-Pure (Gao et al. 2022; Zenodo 10439422, CC BY 4.0).
Selected data: videos that the recommender chose (standard log, 22 April to 8 May 2022, main tab). Random data: videos inserted at random for the same users and weeks.
Estimands: click rate (first) and long-view rate (second) if the videos had been shown as in the random log. Both were fixed before any random outcome was read.
Order: every estimate uses only the standard log, the earlier standard log and the user and video features; of the random log only who was shown what is read until the last block.
Usage: python demo_kuairand.py <folder KuaiRand-Pure/data> <output json>"""
import json, sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
D, out = sys.argv[1], sys.argv[2]; rng = np.random.default_rng(20261220); Y = ["is_click", "long_view"]; K = ["user_id", "video_id", "tab", "duration_ms"]
rd = lambda f, c: pd.read_csv(f"{D}/{f}", usecols=c)
e = rd("log_standard_4_08_to_4_21_pure.csv", K + Y); e = e[e.tab == 1]
s = rd("log_standard_4_22_to_5_08_pure.csv", K + Y); s = s[s.tab == 1].reset_index(drop=True)
r = rd("log_random_4_22_to_5_08_pure.csv", K); keep = (r.tab == 1) & r.user_id.isin(set(s.user_id)); r = r[keep].reset_index(drop=True)
u = pd.read_csv(f"{D}/user_features_pure.csv").set_index("user_id"); v = pd.read_csv(f"{D}/video_features_basic_pure.csv").set_index("video_id")
cu = ["user_active_degree", "is_live_streamer", "is_video_author", "follow_user_num_range", "fans_user_num_range", "friend_user_num_range", "register_days_range"]
U = pd.get_dummies(u[cu].astype(str), dtype=float); v["tag1"] = v.tag.astype(str).str.split(",").str[0]
for c in ("tag1", "upload_type"): v[c] = v[c].where(v[c].map(v[c].value_counts()) >= 50, "other").astype(str)
V = pd.get_dummies(v[["tag1", "upload_type", "music_type", "video_type"]].astype(str), dtype=float)
g = {y: e[y].mean() for y in Y}                       # history before the study weeks: volume and shrunk rates
for T, key, ix in ((U, "user_id", "u"), (V, "video_id", "v")):
    a = e.groupby(key)[Y].agg(["sum", "count"]).reindex(T.index).fillna(0)
    T[ix + "_n"] = np.log1p(a[(Y[0], "count")])
    for y in Y: T[f"{ix}_{y}"] = (a[(y, "sum")] + 10 * g[y]) / (a[(y, "count")] + 10)
def X(d):
    A = U.loc[d.user_id].to_numpy(); B = V.loc[d.video_id].to_numpy(); t = np.log1p(d.duration_ms.to_numpy(float))[:, None]
    h = np.hstack([A[:, -3:], B[:, -3:], t]); q = np.einsum("ij,ik->ijk", h, h)[:, np.triu_indices(7)[0], np.triu_indices(7)[1]]
    return np.hstack([A, B, t, q])
Xs, Xr = X(s), X(r); z = StandardScaler().fit(np.vstack([Xs, Xr])); Xs, Xr = z.transform(Xs), z.transform(Xr); n, m = len(Xs), len(Xr)
c = LogisticRegression(C=0.1, max_iter=1000).fit(np.vstack([Xs, Xr]), np.r_[np.zeros(n), np.ones(m)])
w = np.exp(c.decision_function(Xs)); w = np.minimum(w, np.percentile(w, 99.5)); w /= w.mean()      # odds random : selected, top 0.5% truncated
ids, inv = np.unique(np.r_[s.user_id, r.user_id], return_inverse=True); us, ur = inv[:n], inv[n:]; k = len(ids)
def boot(f, B=1000):
    q = np.array([f(np.bincount(rng.integers(0, k, k), minlength=k).astype(float)) for _ in range(B)]); return [float(x) for x in np.percentile(q, [2.5, 97.5])]
res = {"selected": n, "random": m, "users": int(s.user_id.nunique()), "videos_selected": int(s.video_id.nunique()), "videos_random": int(r.video_id.nunique()),
       "share_of_random_videos_never_selected": float((~r.video_id.isin(set(s.video_id))).mean()), "ess_share": float(w.sum() ** 2 / (w ** 2).sum() / n), "max_weight": float(w.max())}
one = np.ones(k)
for y in Y:
    o = s[y].to_numpy(float); f = LogisticRegression(C=0.1, max_iter=1000).fit(Xs, o); ps, pr = f.predict_proba(Xs)[:, 1], f.predict_proba(Xr)[:, 1]
    nv = lambda b: (b[us] * o).sum() / b[us].sum(); ip = lambda b: (b[us] * w * o).sum() / (b[us] * w).sum()
    dr = lambda b: (b[ur] * pr).sum() / b[ur].sum() + (b[us] * w * (o - ps)).sum() / (b[us] * w).sum()
    q = ip(one); od = q / (1 - q)
    res[y] = {"naive": [nv(one), *boot(nv)], "ipw": [q, *boot(ip)], "dr": [dr(one), *boot(dr)], "sensitivity": {str(G): od / G / (1 + od / G) for G in (1, 1.25, 1.5, 2, 3)}}
json.dump(res, open(out, "w"), indent=1)               # saved before the random outcomes are opened
t = rd("log_random_4_22_to_5_08_pure.csv", Y)[keep.to_numpy()].reset_index(drop=True)
for y in Y:
    o = t[y].to_numpy(float); f = lambda b: (b[ur] * o).sum() / b[ur].sum(); x = f(one); q = res[y]["ipw"][0]; a = res[y]["naive"][0]
    res[y]["random_sample"] = [x, *boot(f)]; res[y]["G_matching_random_sample"] = (q / (1 - q)) / (x / (1 - x))
    res[y]["error_removed"] = {j: 1 - abs(res[y][j][0] - x) / abs(a - x) for j in ("ipw", "dr")}
# robustness check added after the main result was known: boosted trees with five folds instead of logistic regression
from sklearn.ensemble import HistGradientBoostingClassifier as H
from sklearn.model_selection import GroupKFold
def cols(d):
    A = U.loc[d.user_id].to_numpy(); B = V.loc[d.video_id].to_numpy(); return np.hstack([A, B, d.duration_ms.to_numpy(float)[:, None]])
Zs, Zr = cols(s), cols(r); G = GroupKFold(5); gp = np.r_[us, ur]; ZZ = np.vstack([Zs, Zr]); L = np.r_[np.zeros(n), np.ones(m)]; pp = np.zeros(n + m)
for i, j in G.split(ZZ, L, gp): pp[j] = H(max_iter=200, learning_rate=0.1, random_state=0).fit(ZZ[i], L[i]).predict_proba(ZZ[j])[:, 1]
wb = pp[:n] / (1 - pp[:n]); wb = np.minimum(wb, np.percentile(wb, 99.5)); wb /= wb.mean(); alt = {"ess_share": float(wb.sum() ** 2 / (wb ** 2).sum() / n)}
for y in Y:
    o = s[y].to_numpy(float); ps, pr = np.zeros(n), np.zeros(m)
    for f5 in range(5):
        i = us % 5 != f5; h = H(max_iter=200, learning_rate=0.1, random_state=0).fit(Zs[i], o[i]); ps[~i] = h.predict_proba(Zs[~i])[:, 1]; b = ur % 5 == f5; pr[b] = h.predict_proba(Zr[b])[:, 1]
    alt[y] = {"ipw": float((wb * o).sum() / wb.sum()), "dr": float(pr.mean() + (wb * (o - ps)).sum() / wb.sum())}
res["post_hoc_boosted_trees"] = alt
json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1))
