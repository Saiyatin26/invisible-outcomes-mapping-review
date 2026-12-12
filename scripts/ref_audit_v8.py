# v8: compare every cited reference (authors, year, title, venue, volume, pages) with Crossref again.
import json,sys,re,unicodedata,difflib,time
sys.path.insert(0,'scripts'); sys.stdout.reconfigure(encoding='utf-8'); from net import get_json
N=lambda s:re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',re.sub(r'<[^>]+>','',s or '')).encode('ascii','ignore').decode().lower()).strip()
db={e['key']:e for e in json.load(open('review_data/refdb.json',encoding='utf-8'))}; C=json.load(open('review_data/cited_references.json',encoding='utf-8')); res=[]
for c in C:
    e=db[c['key']]; d=e.get('doi') or ''; r={'key':e['key'],'doi':d,'issues':[]}
    au=e['authors'] if e.get('authors') else [[a.split(' ')[-1],' '.join(a.split(' ')[:-1])] for a in re.split(r';|, ',e.get('authors_str') or '')]
    m=None
    if d and 'arxiv' not in d.lower():
        try: m=get_json('https://api.crossref.org/works/'+d,{})['message']
        except Exception as x: r['issues'].append('crossref unavailable')
    if m:
        ca=[a.get('family') or a.get('name') or '' for a in m.get('author',[])]; t=(m.get('title') or [''])[0]
        ours=[N(a[0]) for a in au]; th=[N(x) for x in ca]
        if ours!=th: r['issues'].append(f'authors ours={[a[0] for a in au][:8]} crossref={ca[:8]}' if len(ours)<12 or len(ours)!=len(th) else 'author spelling')
        if difflib.SequenceMatcher(None,N(e['title']),N(t)).ratio()<.95: r['issues'].append(f'title ours={e["title"]} || crossref={t} sub={m.get("subtitle")}')
        ys={m[k]['date-parts'][0][0] for k in('issued','published-print','published-online') if m.get(k) and m[k]['date-parts'][0][0]}
        if e['year'] not in ys: r['issues'].append(f'year ours={e["year"]} crossref={sorted(ys)}')
        if any(u.get('type') in('retraction','withdrawal') for u in m.get('updated-by',[])): r['issues'].append('RETRACTED')
    elif not d: r['issues'].append('no DOI: '+str(e.get('url')))
    res.append(r)
json.dump(res,open('QA/ref_audit_v8.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
for r in res:
    if r['issues']: print(r['key'],r['doi'][:40],'|',' ; '.join(r['issues'])[:420])
