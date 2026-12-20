"""Step 3 of the repeated citation search: decisions of the AI assistant on title and abstract (no human check). Writes citation_round3_decisions.csv (no abstracts)."""
import json,csv,os,re,unicodedata
H=os.path.dirname(os.path.abspath(__file__)); U=json.load(open(os.path.join(H,'citation_round3_queue.json'),encoding='utf-8')); K=json.load(open(os.path.join(H,'_citation_round3_abstracts.json'),encoding='utf-8'))
nt=lambda s:re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',re.sub('<[^>]+>','',s or '').lower()))
VERSION={0,1}  # earlier versions of works the article already uses (Dudik et al. 2014; Bottou et al. 2013)
NO={38,48,50,106,249,269,389,406,415}
UNSURE={35,138,141,168,194,248,255,268,286,354,392,435,447}
rows=[]
for i,c in enumerate(U):
    if i in VERSION: d='other version of a work already used'
    elif i not in K['keep']: d='excluded on title'
    elif i in NO: d='excluded on abstract'
    elif i in UNSURE: d='uncertain'
    else: d='appears eligible'
    rows.append(dict(title=c['title'],year=c['year'],doi=c['doi'],cited_by_included=c['back'],cites_included=c['fwd'],decision=d))
with open(os.path.join(H,'citation_round3_decisions.csv'),'w',encoding='utf-8-sig',newline='') as f: w=csv.DictWriter(f,list(rows[0])); w.writeheader(); w.writerows(rows)
import collections; print(len(rows),collections.Counter(r['decision'] for r in rows))
O=json.load(open(os.path.join(H,'..','data','analysis_v11.json'),encoding='utf-8'))
for s in O['seeds']:
    if s['key'] and (s['year'] or 0)>=2010 and s['origin']!='background' and not(s['OpenAlex'] or s['Semantic Scholar'] or s['Scopus']):
        t=nt(s['title']); print(s['key'],'cited by included studies:',[ (k[:40],v) for k,v in K['included_back'].items() if k[:22]==t[:22]])
