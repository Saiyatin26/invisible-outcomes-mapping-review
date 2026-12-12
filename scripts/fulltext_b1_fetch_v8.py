# v8: find open arXiv versions (exact title match) of A1/A3 studies coded B1 and extract passages about identifying assumptions.
import csv,json,re,subprocess,sys,time,os,urllib.parse,unicodedata
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8'); out=sys.argv[1]; os.makedirs(out,exist_ok=True); A='{http://www.w3.org/2005/Atom}'
N=lambda s:re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip()
R=[r for r in csv.DictReader(open('review_data/extraction_v8.csv',encoding='utf-8')) if r['assumption'][:2]=='B1' and r['mechanism'][:2] in('A1','A3') and r['method_primary'].split()[0] not in ('M1','M3')]
print(len(R)); L=[]
# open copies are located through OpenAlex (arXiv first, then any open PDF)
sys.path.insert(0,'scripts'); from net import get_json
oa={}; ds=[r['doi'].replace('https://doi.org/','').lower() for r in R if r['doi']]
for i in range(0,len(ds),40):
    for w in get_json('https://api.openalex.org/works',{'filter':'doi:'+'|'.join(d.replace(',','%2C') for d in ds[i:i+40]),'select':'doi,locations','per-page':'100'}).get('results',[]):
        u=[l.get('pdf_url') or l.get('landing_page_url') or '' for l in w['locations'] if l.get('is_oa')]
        ax=[re.search(r'arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})',x) for x in u]+[re.search(r'arxiv\.(\d{4}\.\d{4,5})',x.lower()) for x in u]; ax=[x[1] for x in ax if x]
        oa[(w['doi'] or '').replace('https://doi.org/','')]=(ax[0] if ax else None,[l['pdf_url'] for l in w['locations'] if l.get('is_oa') and l.get('pdf_url')])
print('arXiv via OpenAlex',sum(bool(v[0]) for v in oa.values()),'other pdf',sum(bool(v[1]) and not v[0] for v in oa.values()))
for r in R:
    m=re.search(r'arxiv\.(\d{4}\.\d{4,5})',r['doi'].lower()); d=r['doi'].replace('https://doi.org/','').lower()
    aid=m[1] if m else oa.get(d,(None,))[0]; url='https://arxiv.org/pdf/'+aid if aid else (oa.get(d,(None,[]))[1] or [None])[0]
    rec={'sid':int(r['sid']),'arxiv':url,'title':r['title'],'mech':r['mechanism'][:2],'method':r['method_primary'].split()[0],'hits':[]}
    if url:
        p=f'{out}/{r["sid"]}.pdf'
        if not os.path.exists(p) or open(p,'rb').read(4)!=b'%PDF': subprocess.run(['curl','-sL','--max-time','45','-o',p,url]); time.sleep(3)
        t=subprocess.run(['pdftotext','-q',p,'-'],capture_output=True).stdout.decode('utf-8','ignore'); t=re.sub(r'\s+',' ',t); rec['chars']=len(t)
        t0=re.split(r'\bReferences\b|REFERENCES',t); body=' '.join(t0[:-1]) if len(t0)>1 else t
        for k in re.finditer(r'missing[ -](?:completely )?(?:not )?at[ -]random|\bMN?AR\b|\bMCAR\b|unconfounded|ignorab|exchangeab|unobserved confound|unmeasured confound|unobservables|selection on observ|hidden confound|covariate shift|conditional(?:ly)? independen|Heckman|exclusion restriction|positivity|\boverlap\b',body):
            rec['hits'].append(body[max(0,k.start()-110):k.end()+130])
    L.append(rec); json.dump(L,open('review_data/fulltext_b1_raw_v8.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print('with arXiv',sum(bool(x['arxiv']) for x in L),'text ok',sum(x.get('chars',0)>5000 for x in L))
