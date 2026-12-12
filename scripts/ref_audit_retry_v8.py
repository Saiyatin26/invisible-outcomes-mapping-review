# retry the references for which Crossref did not answer (rate limit); DataCite is tried for non-Crossref DOIs
import json,re,unicodedata,difflib,time,urllib.request,urllib.parse,urllib.error,sys
sys.stdout.reconfigure(encoding='utf-8')
N=lambda s:re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',re.sub(r'<[^>]+>','',(s or '').replace('&amp;','&'))).encode('ascii','ignore').decode().lower()).strip()
db={e['key']:e for e in json.load(open('review_data/refdb.json',encoding='utf-8'))}; res=json.load(open('QA/ref_audit_v8.json',encoding='utf-8'))
def g(u):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'reference-check/1.0'}),timeout=40))
        except urllib.error.HTTPError as x:
            if x.code==404: return None
            time.sleep(6*(i+1))
        except Exception: time.sleep(4)
    return 'ERR'
for r in res:
    e=db[r['key']]
    ax='arxiv' in r['doi'].lower()
    if 'crossref unavailable' not in r['issues'] and not ax: r.setdefault('checked','crossref' if r['doi'] else 'none'); continue
    r['issues']=[]; m=None
    if not ax:
        x=g('https://api.crossref.org/works/'+urllib.parse.quote(r['doi']))
        if x=='ERR': r['issues'].append('NO ANSWER'); r['checked']='failed'; continue
        if x: m=x['message']; ca=[a.get('family') or a.get('name') or '' for a in m.get('author',[])]; t=(m.get('title') or [''])[0]; ys={m[k]['date-parts'][0][0] for k in('issued','published-print','published-online') if m.get(k) and m[k]['date-parts'][0][0]}; r['checked']='crossref'
    if not m:
        x=g('https://api.datacite.org/dois/'+urllib.parse.quote(r['doi'],safe=''))
        if not x or x=='ERR': r['issues'].append('NOT RESOLVED'); r['checked']='failed'; continue
        m=x['data']['attributes']; ca=[a.get('familyName') or a.get('name') or '' for a in m['creators']]; t=m['titles'][0]['title']; ys={m['publicationYear']}; r['checked']='datacite'
    au=e.get('authors') or []
    if [N(a[0]) for a in au]!=[N(c) for c in ca]: r['issues'].append(f'authors ours={[a[0] for a in au][:9]} reg={ca[:9]}')
    if difflib.SequenceMatcher(None,N(e['title']),N(t)).ratio()<.95: r['issues'].append(f'title ours={e["title"]} || reg={t} sub={m.get("subtitle")}')
    if e['year'] not in ys: r['issues'].append(f'year ours={e["year"]} reg={sorted(ys)}')
    if any(u.get('type') in('retraction','withdrawal') for u in m.get('updated-by',[]) or []): r['issues'].append('RETRACTED')
    time.sleep(.25)
json.dump(res,open('QA/ref_audit_v8.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
from collections import Counter; print(Counter(r.get('checked') for r in res))
for r in res:
    if r['issues'] and not r['issues'][0].startswith('no DOI'): print(r['key'],r['checked'],'|',' ; '.join(r['issues'])[:430])
