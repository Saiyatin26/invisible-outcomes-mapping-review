# Usage: python verify_seeds.py <seeds.txt> <out.csv>  -- Crossref top match per seed title
import sys, csv, time, re
sys.path.insert(0, __import__("os").path.dirname(__file__))
from net import get_json
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
out = csv.writer(open(sys.argv[2],"w",newline="",encoding="utf-8"))
out.writerow(["seed_title","seed_author","match","doi","year","venue","first_author","cr_title"])
for line in open(sys.argv[1],encoding="utf-8"):
    t,a = (line.rstrip("\n").split("|")+[""])[:2]
    if not t: continue
    j = get_json("https://api.crossref.org/works", {"query.bibliographic": t + (" "+a if a else ""), "rows": 3, "select":"DOI,title,author,issued,container-title,type"})
    best=None
    for it in j["message"]["items"]:
        ct=(it.get("title") or [""])[0]
        if norm(ct)[:40]==norm(t)[:40] or norm(t)[:40] in norm(ct): best=it; break
    it = best or j["message"]["items"][0]
    ct=(it.get("title") or [""])[0]; fa=(it.get("author") or [{}])[0].get("family","")
    yr=(it.get("issued",{}).get("date-parts") or [[None]])[0][0]
    out.writerow([t,a,"EXACT" if best else "CHECK",it["DOI"],yr,(it.get("container-title") or [""])[0],fa,ct])
    print("EXACT" if best else "CHECK", yr, it["DOI"], fa, "|", ct[:70])
    time.sleep(0.3)
