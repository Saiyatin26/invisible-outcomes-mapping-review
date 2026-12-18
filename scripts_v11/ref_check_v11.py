"""Look for published versions of every cited preprint and check metadata of the references added in v11 (Crossref). Output data/ref_check_v11.json"""
import json,re,urllib.request,urllib.parse,difflib,os
from concurrent.futures import ThreadPoolExecutor
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); db={e['key']:e for e in json.load(open(os.path.join(R,'review_data/refdb.json'),encoding='utf-8'))}
bib=open(os.path.join(R,'manuscript/references.tex'),encoding='utf-8').read(); cited=re.findall(r'\\bibitem\[.*?\]\{([^}]+)\}',bib,re.S)
def get(u):
    for _ in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python-urllib'}),timeout=40))['message']
        except Exception as x: e=x
    return {'error':str(e)}
N=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower())
def pub(k):
    e=db[k]; m=get('https://api.crossref.org/works?rows=4&select=DOI,title,author,issued,type,container-title,volume,page&query.bibliographic='+urllib.parse.quote(e['title'][:200]))
    r=[]
    for i in m.get('items',[]):
        if i.get('title') and difflib.SequenceMatcher(None,N(e['title']),N(i['title'][0])).ratio()>.9 and i['type'] not in('posted-content','dataset','peer-review') and i['DOI']!=e['doi'] and 'ssrn' not in i['DOI']: r.append([i['DOI'],i['title'][0],[a.get('family') for a in i.get('author',[])][:2],i['issued']['date-parts'][0][0],(i.get('container-title') or [''])[0],i.get('volume'),i.get('page'),i['type']])
    return k,r,m.get('error')
pre=[k for k in cited if db[k].get('preprint') or 'arxiv' in (db[k].get('doi') or '').lower()]
with ThreadPoolExecutor(4) as x: P=list(x.map(pub,pre))
NEW=['10.1093/aje/kwv254','10.1097/ede.0000000000000078','10.1177/00031224211004187','10.1057/jors.2013.55','10.7326/annals-24-00279','10.52202/079017-1295','10.1287/mnsc.2023.4791','10.1002/bimj.70011','10.3389/fepid.2024.1326306','10.1016/j.jclinepi.2021.01.008','10.32604/cmc.2026.084278']
with ThreadPoolExecutor(4) as x: Q=dict(zip(NEW,x.map(lambda d:get('https://api.crossref.org/works/'+urllib.parse.quote(d)),NEW)))
print(len(cited),'cited;',len(pre),'cited as preprint')
for k,r,e in P:
    if r or e: print(k,db[k].get('venue'),'->',r,e or '')
K=('title','container-title','volume','issue','page','article-number','issued','type'); o={d:{**{k:q.get(k) for k in K},'author':[[a.get('family'),a.get('given')] for a in q.get('author',[])]} for d,q in Q.items()}
for d,q in o.items(): print(d,q['title'],q['container-title'],q['volume'],q['issue'],q['page'],q['article-number'],q['issued'],q['author'][:8])
json.dump(dict(preprints=P,new=o),open(os.path.join(R,'data/ref_check_v11.json'),'w',encoding='utf-8'),indent=1,ensure_ascii=False)
