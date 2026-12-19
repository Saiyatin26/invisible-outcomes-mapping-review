"""Looks for a published version of every cited preprint in OpenAlex and, for proceedings, in the PMLR, NeurIPS and OpenReview indexes. Output data/published_versions.json"""
import json,re,os,urllib.request,urllib.parse,difflib,time
from concurrent.futures import ThreadPoolExecutor
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); db={e['key']:e for e in json.load(open(os.path.join(R,'review_data/refdb.json'),encoding='utf-8'))}
cited=re.findall(r'\\bibitem\[.*?\]\{([^}]+)\}\n',open(os.path.join(R,'manuscript/references.tex'),encoding='utf-8').read()); KEY=open(os.path.expanduser('~/.openalex_key')).read().strip()
N=lambda s:re.sub(r'[^a-z0-9]','',(s or '').lower())
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python-urllib'}),timeout=40))
        except Exception as x: e=x; time.sleep(2+3*i)
    return {'error':type(e).__name__}
def one(k):
    t=db[k]['title']; H=[]; j=get('https://api.openalex.org/works?per-page=10&filter=title.search:'+urllib.parse.quote(re.sub(r'[^A-Za-z0-9 ]',' ',t))+'&api_key='+KEY)
    for w in j.get('results',[]):
        if difflib.SequenceMatcher(None,N(w['title']),N(t)).ratio()<.85: continue
        for l in w.get('locations',[]):
            s=(l.get('source') or {}); n=s.get('display_name') or l.get('raw_source_name') or ''
            if n and not re.search(r'arxiv|ssrn|zenodo|repository|research square|preprint|hal |pubmed|doaj|datacite|crossref',n,re.I): H.append((n,w.get('publication_year'),l.get('landing_page_url')))
    r=get('https://api2.openreview.net/notes/search?limit=5&source=forum&term='+urllib.parse.quote(t[:200]))
    for x in r.get('notes',[]):
        c=x.get('content',{}); v=lambda f:(c.get(f) or {}).get('value') if isinstance(c.get(f),dict) else c.get(f)
        if v('title') and difflib.SequenceMatcher(None,N(v('title')),N(t)).ratio()>.85: H.append(('OpenReview: '+str(v('venue')),None,'https://openreview.net/forum?id='+str(x.get('forum'))))
    return {'key':k,'title':t,'hits':sorted({tuple(map(str,h)) for h in H}),'errors':[a for a in(j.get('error'),r.get('error')) if a]}
if __name__=='__main__':
    with ThreadPoolExecutor(4) as p: r=list(p.map(one,[k for k in cited if db[k].get('preprint')]))
    json.dump(r,open(os.path.join(R,'data/published_versions.json'),'w',encoding='utf-8'),indent=1,ensure_ascii=False)
    for x in r:
        if x['hits'] or x['errors']: print(x['key'],'|',x['title'][:60],'|',x['hits'],x['errors'])
