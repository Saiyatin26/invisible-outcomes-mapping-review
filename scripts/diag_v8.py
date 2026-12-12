# v8 diagnostics: (1) are re-screened inclusions already in refdb; (2) why foundational works were missed; (3) arXiv coverage check.
import json,re,sys,os,time,urllib.parse,subprocess,csv,unicodedata
import xml.etree.ElementTree as ET
sys.path.insert(0,'scripts'); sys.stdout.reconfigure(encoding='utf-8'); from net import get_json
N=lambda s:re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()).strip()
db=json.load(open('review_data/refdb.json',encoding='utf-8')); D=json.load(open('review_data/deduplicated_v2.json',encoding='utf-8'))
by={N(e['title']):e for e in db}; T={N(r['title']):r['sid'] for r in D}
new=[155,225,242,321,539,1079,1192,1334,1335,1378,2128,2137,2324,2325,2385,2494,2498]; dd={r['sid']:r for r in D}
for s in new: print('NEW',s,dd[s]['title'][:60],'| in refdb:',(by.get(N(dd[s]['title'])) or {}).get('origin'))
print('\nFOUNDATIONAL'); src=open('scripts/queries.py',encoding='utf-8').read()
TERMS=["selective labels","selectively labeled","selective feedback","missing outcomes","unobserved outcomes","one-sided feedback","censored feedback","reject inference","rejected applicants","selection bias","missing not at random","exposure bias","off-policy evaluation","counterfactual evaluation","off-policy learning","bandit feedback","counterfactual risk minimization","treatment paradox","confounding by indication","counterfactual prediction","performative prediction","runaway feedback","feedback loop"]
for e in db:
    if e['origin'] not in('seed','seed-arxiv'): continue
    try:
        r=get_json('https://api.openalex.org/works',{'filter':'title.search:'+re.sub(r'[,:|&!?()]',' ',e['title'])[:150],'select':'title,publication_year,type,abstract_inverted_index','per-page':'5'})['results']
        r=[x for x in r if N(x['title'])==N(e['title'])]; 
        tx=[' '.join(t for _,t in sorted((p,t) for t,ps in (x['abstract_inverted_index'] or {}).items() for p in ps)) for x in r]
        hit=sorted({t for x,a in zip(r,tx) for t in TERMS if t in (x['title']+' '+a).lower().replace('-',' ') or t in (x['title']+' '+a).lower()})
        print(e['year'],e['title'][:75],'| records',len(r),'abstract',sum(bool(a) for a in tx),'| terms',hit)
    except Exception as x: print(e['title'][:60],'ERR',str(x)[:60])
print('\nARXIV'); out={}
for q in ['"selective labels"','"selectively labeled"','"reject inference"','"one-sided feedback"','"logged bandit feedback"','"counterfactual risk minimization"','"apple tasting"','"missing not at random" AND all:recommendation','"exposure bias" AND all:recommendation','"unbiased learning to rank"','"counterfactual learning to rank"','"performative prediction" AND all:"selective labels"','"censored feedback"','"delayed feedback" AND all:conversion']:
    u='http://export.arxiv.org/api/query?'+urllib.parse.urlencode({'search_query':'all:'+q,'max_results':300})
    x=subprocess.run(['curl','-sL','--max-time','60',u],capture_output=True).stdout
    try: es=ET.fromstring(x).findall('{http://www.w3.org/2005/Atom}entry')
    except Exception: print(q,'parse fail',x[:80]); continue
    a=[(re.sub(r'\s+',' ',z.find('{http://www.w3.org/2005/Atom}title').text),z.find('{http://www.w3.org/2005/Atom}published').text[:4],z.find('{http://www.w3.org/2005/Atom}id').text,re.sub(r'\s+',' ',z.find('{http://www.w3.org/2005/Atom}summary').text)) for z in es]
    k=[t for t in a if N(t[0]) in T]; c=[t for t in a if N(t[0]) not in T and (by.get(N(t[0])) or {}).get('origin')]
    m=[t for t in a if N(t[0]) not in T and not (by.get(N(t[0])) or {}).get('origin')]
    for t in m: out[t[2]]=t+(q,)
    print(q,'hits',len(a),'| in OpenAlex set',len(k),'| by citation only',len(c),'| new',len(m)); time.sleep(3.2)
json.dump(list(out.values()),open('review_data/arxiv_coverage_v8.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
for t in out.values(): print(t[1],t[0][:115],'<',t[4][:28])
