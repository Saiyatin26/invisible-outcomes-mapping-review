# Build master reference DB (refdb.json) with citation keys from: included DB studies, snowball inclusions, extra verified DOIs, arXiv-verified works.
import json, re, sys, os, time, csv, unicodedata
sys.path.insert(0, os.path.dirname(__file__)); from net import get_json
D="review_data"
def ascii(s): return unicodedata.normalize("NFKD",s or "").encode("ascii","ignore").decode()
STOP={"a","an","the","on","of","for","in","to","and","with","via","from","is","are","under","by","towards","toward","when","how","what","do","does","can","using","beyond","not"}
def mkkey(fam,year,title,used):
    w=[x for x in re.findall(r"[a-z]+",ascii(title).lower()) if x not in STOP] or ["x"]
    k=re.sub(r"[^a-z]","",ascii(fam).lower())+str(year or "nd")+w[0]
    base=k;i=2
    while k in used: k=base+chr(96+i); i+=1
    used.add(k); return k
def crossref(doi):
    try: m=get_json("https://api.crossref.org/works/"+doi,{})["message"]
    except Exception: return None
    return {"authors":[(a.get("family",""),a.get("given","")) for a in m.get("author",[]) if a.get("family")] or [(a.get("name",""),"") for a in m.get("author",[])],
            "year":(m.get("issued",{}).get("date-parts") or [[None]])[0][0],"title":(m.get("title") or [""])[0],
            "venue":(m.get("container-title") or [""])[0],"volume":m.get("volume",""),"issue":m.get("issue",""),"page":m.get("page","") or m.get("article-number",""),
            "type":m.get("type",""),"publisher":m.get("publisher","")}
recs={r["sid"]:r for r in json.load(open(f"{D}/deduplicated.json",encoding="utf-8"))}
ext={int(r["sid"]):r for r in csv.DictReader(open(f"{D}/extraction.csv",encoding="utf-8"))}
items=[]
for s,x in ext.items():
    r=recs[s]; items.append({"origin":"database","sid":s,"doi":(r.get("doi") or "").replace("https://doi.org/","").lower(),"oa":r,"codes":x})
for x in json.load(open(f"{D}/snowball_included.json",encoding="utf-8")):
    items.append({"origin":"snowball","doi":x["doi"],"snow":x})
for x in json.load(open(f"{D}/extra_verified.json",encoding="utf-8")):
    if x["doi"]: items.append({"origin":"seed","doi":x["doi"].lower()})
seen=set(); uniq=[]
for it in items:
    if it["doi"] and it["doi"] in seen: continue
    if it["doi"]: seen.add(it["doi"])
    uniq.append(it)
used=set(); db=[]
for it in uniq:
    meta=crossref(it["doi"]) if it["doi"] else None
    if meta and meta["authors"]:
        authors=meta["authors"]; year=meta["year"]; title=meta["title"]; venue=meta["venue"]; vol=meta["volume"]; iss=meta["issue"]; pg=meta["page"]; typ=meta["type"]; src="crossref"
    else:
        r=it.get("oa") or {}
        authors=[(n.split()[-1]," ".join(n.split()[:-1])) for n in (r.get("authors") or "").split("; ") if n]
        year=r.get("year"); title=r.get("title"); venue=r.get("venue") or ""; vol=iss=pg=""; typ=r.get("type",""); src="openalex"
    preprint = (typ in ("posted-content","preprint")) or bool(re.search(r"arxiv|ssrn|research square|preprints|medrxiv|repec|psyarxiv",venue or "",re.I)) or (it.get("oa",{}).get("type")=="preprint")
    fam=authors[0][0] if authors else "anon"
    e={"key":mkkey(fam,year,title,used),"origin":it["origin"],"sid":it.get("sid"),"doi":it["doi"],"authors":authors,"year":year,"title":title,"venue":venue,
       "volume":vol,"issue":iss,"page":pg,"type":typ,"meta_source":src,"preprint":preprint}
    if it.get("codes"): e["codes"]={k:it["codes"][k] for k in ("mechanism","method_primary","assumption","evaluation","contribution_type","llm_related","fairness")}
    db.append(e); time.sleep(0.08)
for x in json.load(open(f"{D}/extra_arxiv.json",encoding="utf-8")):
    au=[(n.split()[0],n.split()[1] if len(n.split())>1 else "") for n in x["authors"].split(", ")]
    used.add(x["key"])
    db.append({"key":x["key"],"origin":"seed-arxiv","doi":"","url":x["url"],"authors":au,"authors_str":x["authors"],"year":x["year"],"title":x["title"],"venue":x["venue"],"volume":"","issue":"","page":"","type":"proceedings","meta_source":"arxiv+manual","preprint":"preprint" in x["status"],"status":x["status"]})
json.dump(db,open(f"{D}/refdb.json","w",encoding="utf-8"),ensure_ascii=False,indent=0)
print("refdb entries:",len(db),"| crossref meta:",sum(1 for e in db if e["meta_source"]=="crossref"),"| preprints:",sum(1 for e in db if e["preprint"]))
