"""Citation searching repeated on ALL included studies (20 December 2026). Backward: works that at least BK included studies cite. Forward: works that cite at least FW included studies.
OpenAlex only; the key is read from the user's profile and never printed. Output: citation_round3.json (metadata, counts; abstracts stay local)."""
import json,csv,os,re,time,collections,urllib.request,urllib.parse,unicodedata
from concurrent.futures import ThreadPoolExecutor
K=open(os.path.join(os.environ['USERPROFILE'],'.openalex_key')).read().strip(); H=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(H,'..')
def get(u,**q):
    q['api_key']=K
    for a in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u+'?'+urllib.parse.urlencode(q),headers={'User-Agent':'review-citation-search'}),timeout=90))
        except Exception as e: err=type(e).__name__+' '+str(getattr(e,'code','')); time.sleep(2*(a+1))
    raise SystemExit('request failed: '+err)
A='https://api.openalex.org/works'; nt=lambda s:re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',re.sub('<[^>]+>','',s or '').lower())); nd=lambda d:(d or '').lower().replace('https://doi.org/','').strip()
ch=lambda L,n:[L[i:i+n] for i in range(0,len(L),n)]
ALL=list(csv.DictReader(open(os.path.join(V,'data','all_studies_v11.csv'),encoding='utf-8-sig'))) if os.path.exists(os.path.join(V,'data','all_studies_v11.csv')) else None
W=json.load(open(os.path.join(H,'works.json'),encoding='utf-8'))
known_t={nt(w['title']) for w in W}|{nt(r['title']) for r in ALL}; known_d={nd(w['doi']) for w in W}|{nd(r.get('doi')) for r in ALL}; known_d.discard('')
F='id,doi,title,publication_year,type,referenced_works'
# 1 OpenAlex ids of the included studies, by DOI and otherwise by title
inc={}; dois=sorted({nd(r['doi']) for r in ALL if nd(r.get('doi'))})
def bydoi(b): return get(A,filter='doi:'+'|'.join(b),select=F,**{'per-page':100})['results']
with ThreadPoolExecutor(4) as ex:
    for rs in ex.map(bydoi,ch(dois,40)):
        for w in rs: inc[w['id']]=w
got={nd(w['doi']) for w in inc.values()}; rest=[r for r in ALL if nd(r.get('doi')) not in got]
def bytitle(r):
    q=re.sub(r'[^\w\s]',' ',r['title'])[:250]; rs=get(A,filter='title.search:'+q,select=F,**{'per-page':10})['results']
    return [w for w in rs if nt(w['title'])==nt(r['title'])]
with ThreadPoolExecutor(4) as ex: res=list(ex.map(bytitle,rest))
miss=[r['title'] for r,x in zip(rest,res) if not x]
for x in res:
    for w in x: inc[w['id']]=w
print('included',len(ALL),'matched records',len(inc),'not matched',len(miss),flush=True)
I=set(inc)
# 2 backward
back=collections.Counter(x for w in inc.values() for x in set(w['referenced_works']) if x not in I)
# 3 forward
def fw(b):
    out=[]; cur='*'
    while cur:
        j=get(A,filter='cites:'+'|'.join(x.rsplit('/',1)[1] for x in b)+',from_publication_date:2010-01-01',select=F,cursor=cur,**{'per-page':200}); out+=j['results']; cur=j['meta'].get('next_cursor') if j['results'] else None
    return out
cit={}
with ThreadPoolExecutor(4) as ex:
    for rs in ex.map(fw,ch(sorted(I),25)):
        for w in rs: cit[w['id']]=w
fwd={i:len(I&set(w['referenced_works'])) for i,w in cit.items() if i not in I}
print('distinct citing works',len(fwd),'distinct cited works',len(back),flush=True)
need=[i for i,n in back.items() if n>=3 and i not in cit]; meta=dict(cit)
def byid(b): return get(A,filter='openalex:'+'|'.join(x.rsplit('/',1)[1] for x in b),select=F,**{'per-page':100})['results']
with ThreadPoolExecutor(4) as ex:
    for rs in ex.map(byid,ch(need,50)):
        for w in rs: meta[w['id']]=w
out=[]
for i in set(back)|set(fwd):
    b,f=back.get(i,0),fwd.get(i,0)
    if (b>=3 or f>=5) and i in meta and meta[i]['title']:
        w=meta[i]; out.append(dict(id=i,title=w['title'],year=w['publication_year'],doi=nd(w['doi']),type=w['type'],back=b,fwd=f,seen=nt(w['title']) in known_t or nd(w['doi']) in known_d))
json.dump(dict(date='2026-12-20',included=len(ALL),matched=len(I),not_matched=miss,citing=len(fwd),cited=len(back),cand=out),open(os.path.join(H,'citation_round3.json'),'w',encoding='utf-8'),ensure_ascii=False)
for n in (3,4,5,6,8,10): print('back >=',n,sum(o['back']>=n for o in out),'unseen 2010+',sum(o['back']>=n and not o['seen'] and (o['year'] or 0)>=2010 for o in out))
for n in (5,6,8,10,15): print('fwd >=',n,sum(o['fwd']>=n for o in out),'unseen',sum(o['fwd']>=n and not o['seen'] for o in out))
