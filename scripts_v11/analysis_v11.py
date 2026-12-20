"""All v11 numbers: database comparison, recall of known works, sensitivity analyses. Reads data/studies_v11.csv, search/works.json. Writes data/analysis_v11.json."""
import json,csv,re,collections,itertools,math,os,numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); p=lambda *a:os.path.join(R,*a)
W=json.load(open(p('search/works.json'),encoding='utf-8')); ST=list(csv.DictReader(open(p('data/studies_v11.csv'),encoding='utf-8'))); inc={int(r['work']) for r in ST}
N=lambda s:re.sub(r'[^a-z0-9 ]','',(s or '').lower()).strip(); DB=['OpenAlex','Semantic Scholar','Scopus']; O={}
def wil(k,n,z=1.96):
    if not n: return [0,0,0]
    q=k/n; d=1+z*z/n; c=(q+z*z/2/n)/d; h=z*math.sqrt(q*(1-q)/n+z*z/4/n/n)/d; return [round(100*q,1),round(100*(c-h),1),round(100*(c+h),1)]
def ov(ws):
    c=collections.Counter(' + '.join(d for d in DB if d in w['dbs']) for w in ws); return dict(c)
P2=lambda w:any(q.endswith(':P2') or 'P2' in q for q in w['queries'])
O['overlap_all']=ov(W); O['overlap_eligible']=ov([w for w in W if w['work'] in inc])
for d in DB:
    ws=[w for w in W if d in w['dbs']]; O['db_'+d]=dict(works=len(ws),eligible=sum(w['work'] in inc for w in ws),exclusive=sum(w['dbs']==[d] for w in ws),exclusive_eligible=sum(w['dbs']==[d] and w['work'] in inc for w in ws),doi=wil(sum(bool(w['doi']) for w in ws),len(ws)),abstract=wil(sum(bool(w['abstract']) for w in ws),len(ws)),years=dict(collections.Counter(str(w['year']) for w in ws)),types=dict(collections.Counter(w['type'] for w in ws)))
p2=[w for w in W if P2(w)]; O['P2']=dict(overlap=ov(p2),eligible=ov([w for w in p2 if w['work'] in inc]),n=len(p2),el=sum(w['work'] in inc for w in p2)); print(W[0]['queries'],W[0]['layers'],sorted({l for w in W for l in w['layers']}),sorted({q for w in W for q in w['queries']})[:60])
# P2 counted per database only for records that the P2 query itself returned
pdb={d:{w['work'] for w in W if any(q.startswith(d[:2]) and q.endswith('P2') for q in w['queries'])} for d in DB}
if not pdb['Scopus']: pdb['Scopus']={w['work'] for w in W if 'Scopus' in w['dbs']}
def v3(s): return {'+'.join(d for d,b in zip(DB,m) if b):len(set.intersection(*[s[d] for d,b in zip(DB,m) if b])-set().union(*[s[d] for d,b in zip(DB,m) if not b])) for m in itertools.product([1,0],repeat=3) if any(m)}
O['P2_venn']=v3(pdb); O['P2_venn_eligible']=v3({d:x&inc for d,x in pdb.items()}); O['P2_totals']={d:[len(x),len(x&inc)] for d,x in pdb.items()}; u=set().union(*pdb.values()); O['P2_union']=[len(u),len(u&inc)]
# known works
db=[e for e in json.load(open(p('review_data/refdb.json'),encoding='utf-8')) if 'added' not in e]; T={}   # the list of known works was fixed on 18 December
for w in W: T.setdefault(N(w['title']),[]).append(w)
seeds=[]
for l in open(p('scripts/seeds.txt'),encoding='utf-8'):
    if '|' not in l: continue
    t=l.split('|')[0]; n=N(t); m=[e for e in db if N(e['title'])==n or N(e['title']).startswith(n+' ') or (len(N(e['title']))>25 and n.startswith(N(e['title'])+' ')) or (n.startswith(N(e['title'])+' ') and 'lakk' in e['key'])]
    e=m[0] if m else None
    ws=[w for k,x in T.items() if k==n or (len(k)>18 and n.startswith(k+' ')) or (k.startswith(n+' ') and n!='performative prediction') for w in x]
    hit={d:any(d in w['dbs'] for w in ws) for d in DB}; lay={x for w in ws for x in w['layers']}
    seeds.append(dict(title=t,key=e and e['key'],origin=e and e['origin'],year=e and e['year'],works=[w['work'] for w in ws],**hit,layers=sorted(lay),v10=any(w['sids'] for w in ws)))
O['seeds']=seeds
# sensitivity of the mechanism shares
M=['A1','A2','A3','A4','A5']
def sh(rows): c=collections.Counter(r['mechanism'][:2] for r in rows); n=len(rows); return dict(n=n,**{m:[c[m]]+wil(c[m],n) for m in M})
has=lambda r,x:x in r['databases']; S={}
S['All databases']=sh(ST); S['v10.1 studies only']=sh([r for r in ST if r['origin']=='v10.1']); S['New studies only']=sh([r for r in ST if r['origin']!='v10.1'])
S['OpenAlex']=sh([r for r in ST if has(r,'OpenAlex')]); S['Semantic Scholar']=sh([r for r in ST if has(r,'Semantic Scholar')]); S['In both OpenAlex and Semantic Scholar']=sh([r for r in ST if has(r,'OpenAlex') and has(r,'Semantic Scholar')])
S['Original seven-group queries']=sh([r for r in ST if '/core' in r['layers']]); S['Expansion queries only']=sh([r for r in ST if '/core' not in r['layers'] and '/supp' not in r['layers']])
S['Without preprints']=sh([r for r in ST if r['type']!='preprint']); S['Journal articles']=sh([r for r in ST if 'journal' in r['type'] or r['type']=='article'])
for a,b in [(2010,2017),(2018,2021),(2022,2024),(2025,2026)]: S[f'{a}-{b}']=sh([r for r in ST if a<=int(r['year'] or 0)<=b])
groups=sorted({re.sub(r'^\w+:(G\d).*',r'\1',q) for r in ST for q in r['queries'].split('; ') if re.match(r'\w+:G\d',q)})
for g in groups: S['Without '+g]=sh([r for r in ST if any(not re.match(r'\w+:'+g,q) and 'P2' not in q for q in r['queries'].split('; '))])
# equal weight per concept group: each group counts the same, whatever its size
eq={m:np.mean([np.mean([r['mechanism'][:2]==m for r in ST if re.search(r':'+g,r['queries'])]) for g in groups]) for m in M}; S['Each concept group weighted equally']=dict(n=len(ST),**{m:[None,round(100*eq[m],1),None,None] for m in M})
O['sensitivity']=S; O['types']=collections.Counter(r['type'] for r in ST); O['years']={y:collections.Counter(r['mechanism'][:2] for r in ST if r['year']==y) for y in sorted({r['year'] for r in ST})}
for f in ('domain','contribution_type','evaluation','fairness'): O[f]=dict(collections.Counter(r[f] for r in ST))
O['domain_x_mech']={d:collections.Counter(r['mechanism'][:2] for r in ST if r['domain']==d) for d in O['domain']}
sc=list(csv.DictReader(open(p('data/screening_v11.csv'),encoding='utf-8'))); O['audit']=sum('audit' in r['decision'] for r in sc)
json.dump(O,open(p('data/analysis_v11.json'),'w'),indent=1,default=dict)
if __name__=='__main__':
    for k in ['overlap_all','overlap_eligible','P2_venn','P2_venn_eligible','P2_totals','P2_union','types','domain','contribution_type','evaluation']: print(k,dict(O[k]) if not isinstance(O[k],list) else O[k])
    for d in DB: print(d,{k:v for k,v in O['db_'+d].items() if k not in('years','types')})
    for k,v in S.items(): print(f"{k:40}{v['n']:5}",' '.join(f"{m} {v[m][1]}" for m in M))
    for s in seeds: print(s['origin'],s['key'],s['year'],'|',s['title'][:50],'|',''.join('OSC'[i] if s[d] else '-' for i,d in enumerate(DB)),s['v10'],[x.split('/')[1][:4] for x in s['layers']])
