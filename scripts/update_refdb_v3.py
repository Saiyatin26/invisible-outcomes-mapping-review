# Update refdb.json to the v3 screening: mark the 3 studies excluded under the objective E3 rule, and add the
# 14 studies re-included after re-screening (origin "database", with their codes).
import json, csv, os, re, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "review_data")
db = json.load(open(os.path.join(D, "refdb.json"), encoding="utf-8"))
d2 = {r["sid"]: r for r in json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))}
ext = {int(r["sid"]): r for r in csv.DictReader(open(os.path.join(D, "extraction_v3.csv"), encoding="utf-8"))}
drop = {147: "E3b", 520: "E3b", 1511: "E3a"}
for e in db:
    if e.get("sid") in drop and e["origin"] == "database":
        e["origin"] = "excluded-v3"; e["exclusion"] = drop[e["sid"]]
have = {e.get("sid") for e in db if e.get("origin") == "database"}
keys = {e["key"] for e in db}
for s, r in ext.items():
    if s in have:
        continue
    R = d2[s]
    first = (R["authors"] or "Anon").split(",")[0].split()[-1] if R["authors"] else "anon"
    w = re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", first).encode("ascii", "ignore").decode().lower()) or "anon"
    tw = [t for t in re.findall(r"[a-z]+", (R["title"] or "").lower()) if len(t) > 3][:1] or ["x"]
    k = f"{w}{R['year']}{tw[0]}"
    while k in keys:
        k += "b"
    keys.add(k)
    db.append({"key": k, "origin": "database", "sid": s, "doi": (R["doi"] or "").replace("https://doi.org/", ""),
               "authors_str": R["authors"] or "", "authors": [], "year": R["year"], "title": R["title"],
               "venue": R["venue"] or "", "volume": "", "issue": "", "page": "", "type": R["type"],
               "meta_source": "openalex", "preprint": R["type"] == "preprint",
               "codes": {"mechanism": r["mechanism"], "method_primary": r["method_primary"], "assumption": r["assumption"],
                         "evaluation": r["evaluation"], "contribution_type": r["contribution_type"],
                         "llm_related": r["llm_related"], "fairness": r["fairness"]}})
json.dump(db, open(os.path.join(D, "refdb.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
import collections
c = collections.Counter(e["origin"] for e in db)
print(c, "| included total:", sum(v for k, v in c.items() if k != "excluded-v3"))
