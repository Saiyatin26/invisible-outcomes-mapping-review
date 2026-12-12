# Backward snowballing via Crossref reference lists.
# Usage: python snowball.py <data_dir>
import sys, json, csv, time, re, collections, os
sys.path.insert(0, os.path.dirname(__file__))
from net import get_json
data=sys.argv[1]
def norm(s): return re.sub(r'[^a-z0-9]','',(s or '').lower())
recs=json.load(open(os.path.join(data,"deduplicated.json"),encoding="utf-8"))
keep={int(r[0]) for r in list(csv.reader(open(os.path.join(data,"included_after_abstract_screen.csv"),encoding="utf-8")))[1:]}
seeds=[ (r.get("doi") or "").replace("https://doi.org/","").lower() for r in recs if r["sid"] in keep and r.get("doi")]
seeds+= [row[3].lower() for row in list(csv.reader(open(os.path.join(data,"seed_verification.csv"),encoding="utf-8")))[1:] if row[2]=="EXACT"]
seeds=[s for s in dict.fromkeys(seeds) if s]
known={(r.get("doi") or "").replace("https://doi.org/","").lower() for r in recs}
cnt=collections.Counter(); src=collections.defaultdict(set); unstruct=collections.Counter()
for i,doi in enumerate(seeds):
    try: j=get_json("https://api.crossref.org/works/"+doi,{})
    except Exception: continue
    refs=j.get("message",{}).get("reference",[]) if isinstance(j,dict) else []
    for ref in refs:
        d=(ref.get("DOI") or "").lower()
        if d: cnt[d]+=1; src[d].add(doi)
    time.sleep(0.15)
json.dump({"seeds":seeds,"counts":cnt,"sources":{k:sorted(v) for k,v in src.items()}},open(os.path.join(data,"snowball_raw.json"),"w"))
print("seeds queried:",len(seeds),"| distinct referenced DOIs:",len(cnt),"| cited by >=2 seeds:",sum(1 for v in cnt.values() if v>=2),"| new (not in DB set) & >=2:",sum(1 for d,v in cnt.items() if v>=2 and d not in known))
