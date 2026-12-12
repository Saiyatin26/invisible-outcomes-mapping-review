# Usage: python fetch_meta.py <candidates.json> <out.json> -- Crossref metadata for snowball candidate DOIs
import sys, json, time, os
sys.path.insert(0, os.path.dirname(__file__))
from net import get_json
cand=json.load(open(sys.argv[1])); out=[]
for n,doi in cand:
    try: m=get_json("https://api.crossref.org/works/"+doi,{})["message"]
    except Exception: continue
    out.append({"doi":doi,"n_citing_seeds":n,"title":(m.get("title") or [""])[0],"year":(m.get("issued",{}).get("date-parts") or [[None]])[0][0],
        "venue":(m.get("container-title") or [""])[0],"type":m.get("type"),
        "authors":[{"family":a.get("family",""),"given":a.get("given","")} for a in m.get("author",[])],
        "volume":m.get("volume",""),"issue":m.get("issue",""),"page":m.get("page",""),"publisher":m.get("publisher","")})
    time.sleep(0.1)
json.dump(out,open(sys.argv[2],"w",encoding="utf-8"),ensure_ascii=False)
print(len(out))
