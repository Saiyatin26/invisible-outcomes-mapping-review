"""Checks every cited reference that has a DOI against Crossref (arXiv and other DataCite DOIs against doi.org) and searches a published version for each cited preprint. Output data/ref_verify.json"""
import json,re,os,urllib.request,urllib.parse,difflib
from concurrent.futures import ThreadPoolExecutor
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); db={e['key']:e for e in json.load(open(os.path.join(R,'review_data/refdb.json'),encoding='utf-8'))}
cited=re.findall(r'\\bibitem\[.*?\]\{([^}]+)\}',open(os.path.join(R,'manuscript/references.tex'),encoding='utf-8').read(),re.S); N=lambda s:re.sub(r'[^a-z0-9 ]','',re.sub('<[^>]+>','',(s or '')).lower())
def get(u,acc='application/json'):
    e=None
    for _ in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python-urllib','Accept':acc}),timeout=40))
        except Exception as x: e=x
    return {'error':str(e)}
sim=lambda a,b:difflib.SequenceMatcher(None,N(a),N(b)).ratio()
def one(k):
    e=db[k]; o={'key':k,'preprint':bool(e.get('preprint'))}; d=(e.get('doi') or '').replace('https://doi.org/','')
    if d:
        j=get('https://doi.org/'+urllib.parse.quote(d,safe='/().;:_-'),'application/vnd.citationstyles.csl+json')
        if 'error' in j: o['error']=j['error']
        else:
            t=j.get('title'); t=t[0] if isinstance(t,list) and t else t or ''; s=j.get('subtitle') or ''; s=s[0] if isinstance(s,list) and s else s or ''
            o['sim']=round(max(sim(t,e['title']),sim(f'{t} {s}',e['title'])),2); o['cr_title']=t; yrs={p['date-parts'][0][0] for p in(j.get(x) for x in('published-print','published-online','issued','published')) if p and p.get('date-parts') and p['date-parts'][0] and p['date-parts'][0][0]}
            o['year_ok']=int(e['year']) in {int(y) for y in yrs}; o['years']=sorted(yrs)
            for f,g in(('volume','volume'),('page','page')):
                if j.get(g) and (e.get(f) or '') and re.sub('[–—]','-',str(j[g]))!=re.sub('[–—]','-',str(e[f])): o[f]=[e[f],j[g]]
                elif j.get(g) and not e.get(f): o['missing_'+f]=j[g]
    else: o['no_doi']=e.get('url') or ''
    if e.get('preprint'):
        j=get('https://api.crossref.org/works?rows=5&query.bibliographic='+urllib.parse.quote(e['title'][:200])); H=[]
        for i in (j.get('message') or {}).get('items',[]):
            if i.get('type') in('journal-article','proceedings-article','book-chapter') and i.get('title') and sim(i['title'][0],e['title'])>.85: H.append([i['title'][0],(i.get('container-title') or [''])[0],i['DOI'],[a.get('family') for a in i.get('author',[])][:3]])
        o['published']=H; o['search_error']=j.get('error')
    return o
with ThreadPoolExecutor(6) as p: r=list(p.map(one,cited))
json.dump(r,open(os.path.join(R,'data/ref_verify.json'),'w',encoding='utf-8'),indent=1,ensure_ascii=False)
print(len(r),'with DOI',sum('no_doi' not in x for x in r),'errors',[ (x['key'],x['error'][:40]) for x in r if 'error' in x])
for x in r:
    if x.get('sim',1)<.9 or x.get('year_ok') is False or 'volume' in x or 'page' in x or any(q.startswith('missing_') for q in x) or x.get('published') or x.get('search_error'): print({a:b for a,b in x.items() if a not in('preprint',) and b not in([],None)})
print('no DOI:',[(x['key'],x['no_doi'][:60]) for x in r if 'no_doi' in x])
