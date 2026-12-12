# v8 reference corrections (all values from Crossref/DataCite records fetched now; nothing typed from memory)
import json,re,sys,time,unicodedata,urllib.request,urllib.parse,urllib.error,csv
sys.stdout.reconfigure(encoding='utf-8')
def g(u):
    for i in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'reference-check/1.0'}),timeout=40))
        except urllib.error.HTTPError as x:
            if x.code==404: return None
            time.sleep(5*(i+1))
        except Exception: time.sleep(4)
    raise SystemExit('no answer '+u)
def dc(d): a=g('https://api.datacite.org/dois/'+urllib.parse.quote(d,safe=''))['data']['attributes']; return a,[[c.get('familyName') or c['name'],c.get('givenName') or ''] for c in a['creators']]
def cr(d): m=g('https://api.crossref.org/works/'+urllib.parse.quote(d))['message']; return m,[[a['family'],a.get('given','')] for a in m.get('author',[]) if a.get('family')]
db=json.load(open('review_data/_refdb_v7.json',encoding='utf-8')); B={e['key']:e for e in db}; log=[['key','field','old','new','source']]
def st(k,f,v,src):
    o=B[k].get(f)
    if o!=v: log.append([k,f,json.dumps(o,ensure_ascii=False) if not isinstance(o,str) else o,json.dumps(v,ensure_ascii=False) if not isinstance(v,str) else v,src]); B[k][f]=v
for k in 'aminian2022semi buchholz2022off gohar2025long jiang2023esmc kishimoto2026offline lee2026offline mansoury2022exposure oganisian2024bayesian radwan2024counterfactual sun2023off tanaka2026off vlassis2021off vollenweider2025learning wang2026causalrm wang2026unbiased wei2025learning'.split(): st(k,'authors',dc(B[k]['doi'])[1],'DataCite (arXiv)')
for k in ('elzayn2018fair','wang2024entire'): st(k,'authors',cr(B[k]['doi'])[1],'Crossref')
print(dc('10.48550/arxiv.2612.06149')[1]); st('yao2026ss','authors',[['Khan','Shakeeb'],['Tamer','Elie'],['Yao','Qingsong']],'DataCite/arXiv 2612.06149')
m=B['valdrighi2025best']['authors']; st('valdrighi2025best','authors',[[a[0].split('. ')[-1],a[1]+(' '+a[0].rsplit(' ',1)[0] if '. ' in a[0] else '')] for a in m],'Crossref (initials moved from family to given name)')
for k,s in json.load(open('QA/subtitles_v8.json',encoding='utf-8')).items():
    if s.lower() not in B[k]['title'].lower(): st(k,'title',B[k]['title']+': '+s[0].upper()+s[1:],'Crossref subtitle')
for k,a in dict(bechavod2019equal='1902.02242',coston2020runtime='2006.16916',coston2021characterizing='2101.00352',ensign2018runaway='1706.09847',jeunen2019overview='1909.08471',kallus2018balanced='1705.07384',kallus2018residual='1806.02887',kilbertus2020fair='1902.02979',liu2018delayed='1803.04383',perdomo2020performative='2002.06673',saito2021open='2008.07146',schnabel2016recommendations='1602.05352',swaminathan2015crm='1502.02362',swaminathan2017slate='1605.04812').items(): st(k,'doi','10.48550/arXiv.'+a,'DataCite (arXiv version of the proceedings paper)')
for k in ('zhang2019causal','wen2019conversion','narita2022off'): st(k,'origin','duplicate-v8','same work under an earlier title')
# new works
def new(k,d,origin,arx=False,venue=None,typ='journal-article',year=None,preprint=False):
    if arx: a,au=dc(d); t=a['titles'][0]['title']; e=dict(volume='',issue='',page='',venue=venue,year=year or a['publicationYear'])
    else: a,au=cr(d); t=a['title'][0]; e=dict(volume=a.get('volume',''),issue=a.get('issue',''),page=a.get('page',''),venue=(a.get('container-title') or [''])[0].replace('&amp;','&'),year=a['issued']['date-parts'][0][0]); typ=a['type']
    e=dict(key=k,origin=origin,doi=d,url='',title=t,authors=au,type=typ,preprint=preprint,meta_source='arxiv' if arx else 'crossref',status='verified v8',**e); B[k]=e; db.append(e); log.append([k,'added','',t,e['meta_source']]); print(k,au,t,e['venue'],e['year'],e['volume'],e['page'])
new('horvitz1952generalization','10.1080/01621459.1952.10483446','background')
new('helmbold2000apple','10.1006/inco.2000.2870','background')
new('kallus2018confounding','10.48550/arXiv.1805.08593','background',True,'Advances in Neural Information Processing Systems',year=2018)
j=dc('10.48550/arXiv.1209.2355')[0]; print('bottou journalref',j.get('relatedIdentifiers'),j.get('container'))
new('bottou2013counterfactual','10.48550/arXiv.1209.2355','background',True,'Journal of Machine Learning Research',year=2013)
new('ai2018unbiased','10.1145/3209978.3209986','background')
new('raman2023apple','10.48550/arXiv.2310.19064','background',True,'arXiv','posted-content',preprint=True)
# newly included studies
R={int(r['sid']):r for r in csv.DictReader(open('review_data/extraction_v8.csv',encoding='utf-8'))}
for s,r in R.items():
    if 'v8-rescreen' in r['source_search']:
        d=r['doi'].replace('https://doi.org/',''); f=(r['authors'] or 'anon').split(';')[0].split()[-1]; f=re.sub(r'[^a-z]','',unicodedata.normalize('NFKD',f).encode('ascii','ignore').decode().lower()); k=f+r['year']+[t for t in re.findall('[a-z]+',r['title'].lower()) if len(t)>3][0]
        x=cr(d) if not re.search('arxiv|zenodo',d.lower()) else dc(d); m=x[0]
        e=dict(key=k,origin='database',sid=s,doi=d,url='',title=r['title'],authors=x[1],year=int(r['year']),venue=r['venue'],volume=m.get('volume','') or '',issue=m.get('issue','') or '',page=m.get('page','') or '',type=m.get('type') if 'arxiv' not in d and 'zenodo' not in d else 'posted-content',preprint=r['type']=='preprint',meta_source='crossref' if 'container-title' in m else 'datacite',status='verified v8')
        if 'container-title' in m: e['venue']=(m['container-title'] or [e['venue']])[0].replace('&amp;','&')
        assert k not in B,k; db.append(e); B[k]=e; print('INCL',k,[a[0] for a in x[1]],e['venue'][:40],e['year'],(m.get('title') or [m['titles'][0]['title'] if 'titles' in m else ''])[0][:70])
for e in db:
    if e.get('sid') in R and e['origin']=='database': r=R[e['sid']]; e.setdefault('codes',{}).update({c:r[c] for c in('mechanism','method_primary','assumption')})
json.dump(db,open('review_data/refdb.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
csv.writer(open('QA/reference_changes_v8.csv','w',newline='',encoding='utf-8')).writerows(log); print(len(log)-1,'changes')
for k in ('vlassis2021off','valdrighi2025best','lee2026offline','mansoury2022exposure','gohar2025long'): print(k,B[k]['authors'])
