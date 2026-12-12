# Record title-screening decisions for forward-citation candidates (threshold >= 5 included studies cited) and fetch metadata.
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__)); from net import get_json
D = sys.argv[1]
INC = [0,1,2,3,4,6,7,8,9,11,12,13,15,16,17,18,19,21,22,23,24,27,28,29,31,32,33,34,35,36,39,44,45,46,47,48,49,50,51,52,54,55,56,57,
       77,78,79,80,81,82,83,86,89,90,91,92,93,94,96,97,98,99,100,102,103,104,105,106,107,109,112,113,114,115,116,118,120,122,123,125,127,
       129,130,131,132,133,136,137,139,140,141,142,143,144,145,146,147,148,155,160,162,164,165,166,168,169,170,171,173,174,176,177,181,184,
       185,186,187,188,189,191,192,194,195,196,198,199,200,202,203,204,205,206,208,211,215,220,225,226,233,234,238,241,247,248,255,256,257,
       258,259,260,261,264,266,267,269,272,275,276,277,280,282,284,286,287,289,290,291,298,303,304,306]
fs = json.load(open(os.path.join(D, "forward_snowball.json"), encoding="utf-8"))
cand = [r for r in fs["candidates"] if r["n_included_cited"] >= 5]
sel = [cand[i] for i in INC]
ids = [r["id"].split("/")[-1] for r in sel]; auth = {}
for i in range(0, len(ids), 50):
    j = get_json("https://api.openalex.org/works", {"filter": "openalex_id:" + "|".join(ids[i:i+50]), "per-page": 50,
                                                      "select": "id,authorships,primary_location"})
    for r in j.get("results", []):
        auth[r["id"]] = ("; ".join(a["author"]["display_name"] for a in (r.get("authorships") or [])[:6]),
                         ((r.get("primary_location") or {}).get("source") or {}).get("display_name"))
    time.sleep(0.2)
out = []
for r in sel:
    a, v = auth.get(r["id"], ("", None))
    out.append({"id": r["id"], "doi": r.get("doi"), "title": r["title"], "year": r["publication_year"], "type": r["type"],
                "authors": a, "venue": v or "", "n_included_cited": r["n_included_cited"]})
json.dump(out, open(os.path.join(D, "forward_included.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("forward candidates (>=5):", len(cand), "| included at title screening:", len(out), "| counts at thresholds:",
      {t: sum(1 for r in fs["candidates"] if r["n_included_cited"] >= t) for t in (3, 4, 5, 6, 8, 10)}, "| distinct citing works:", fs["n_distinct_citing"])
