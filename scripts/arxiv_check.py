# Usage: python arxiv_check.py <list.txt> <out.csv> ; arXiv title lookup (existence, authors, year, journal_ref)
import sys, csv, time, re, subprocess, xml.etree.ElementTree as ET
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
NS={"a":"http://www.w3.org/2005/Atom","x":"http://arxiv.org/schemas/atom"}
w=csv.writer(open(sys.argv[2],"w",newline="",encoding="utf-8")); w.writerow(["seed","match","arxiv_id","year","authors","title","journal_ref"])
for line in open(sys.argv[1],encoding="utf-8"):
    t=line.strip()
    if not t: continue
    q='ti:"'+re.sub(r'[^A-Za-z0-9 \-]',' ',t)+'"'
    raw=subprocess.run(["curl","-s","-G","https://export.arxiv.org/api/query","--data-urlencode","search_query="+q,"--data-urlencode","max_results=5","--max-time","60"],capture_output=True).stdout
    try: root=ET.fromstring(raw)
    except Exception: print("PARSE_ERR |",t[:50]); time.sleep(4); continue
    best=None
    for e in root.findall("a:entry",NS):
        ti=" ".join(e.find("a:title",NS).text.split())
        if norm(t)[:35] in norm(ti): best=(e,ti); break
    if not best: w.writerow([t,"NOT_FOUND","","","","",""]); print("NOT_FOUND |",t[:60])
    else:
        e,ti=best; aid=e.find("a:id",NS).text.split("/abs/")[-1]
        au="; ".join(a.find("a:name",NS).text for a in e.findall("a:author",NS)[:6])
        jr=e.find("x:journal_ref",NS); jr=jr.text if jr is not None else ""
        yr=e.find("a:published",NS).text[:4]
        w.writerow([t,"OK",aid,yr,au,ti,jr]); print("OK",aid,yr,"|",au[:45],"|",jr[:40])
    time.sleep(3.5)
