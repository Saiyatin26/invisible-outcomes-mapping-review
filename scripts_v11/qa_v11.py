"""Recomputes every headline number of version 11 from the released CSV files and checks that the manuscript states it.
Independent of analysis_v11.py: reads only studies, screening, crosswalk and the list of all studies. Exit code 1 on any failure."""
import csv,os,re,sys,glob,collections,math
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def first(*c):
    for x in c:
        if os.path.exists(os.path.join(R,x)): return os.path.join(R,x)
    sys.exit('missing '+c[0])
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
S=rd(first('data/studies_v11.csv','data_v11/studies_v11.csv')); C=rd(first('data/screening_v11.csv','data_v11/screening_v11.csv')); X=rd(first('search/comparison/dedup_crosswalk.csv','data_v11/dedup_crosswalk.csv')); ALL=rd(first('data/all_studies_v11.csv','data_v11/all_studies_v11.csv'))
M=next((os.path.join(R,x) for x in('manuscript','manuscript_anonymised/latex_source') if os.path.exists(os.path.join(R,x))),None)
if not M: print('Manuscript source not found: values are recomputed and printed, text checks are skipped.')
T={os.path.basename(f):open(f,encoding='utf-8').read() for f in glob.glob(M+'/*.tex')} if M else {}
norm=lambda s:re.sub(r'\s+',' ',s.replace('$','').replace('\\,','').replace('{','').replace('}','').replace('\\%','%').replace('~',' ').replace('--','-'))
TX={k:norm(v) for k,v in T.items() if k!='references.tex'}; body=' '.join(TX.values())
res=[]
def chk(name,ok,info=''): res.append(bool(ok)); print(('OK   ' if ok else 'FAIL ')+name+(f' [{info}]' if info else ''))
def says(name,*pats):
    for p in pats:
        if not M: print('VALUE '+name+': '+p); continue
        chk(f'{name}: "{p}"',p in body)
n=len(S); pct=lambda a,b:round(100*a/b); cnt=collections.Counter(s['mechanism'][:2] for s in S)
# 1. integrity
chk('unique work ids',len({s['work'] for s in S})==n); chk('unique DOIs among studies',max(collections.Counter(s['doi'].lower() for s in S if s['doi']).values())==1)
nt=collections.Counter(re.sub(r'\W','',s['title'].lower()) for s in S); chk('no duplicate titles among studies',max(nt.values())==1,[t[:50] for t,c in nt.items() if c>1])
chk('all years 2010-2026',all(2010<=int(s['year'])<=2026 for s in S)); chk('every study has a mechanism',set(cnt)=={'A1','A2','A3','A4','A5'})
ids={s['work'] for s in S}; W=collections.defaultdict(set); 
for x in X: W[x['work_id']].add(x['database'])
chk('every study is in the crosswalk',ids<=set(W),sorted(ids-set(W))[:5])
chk('databases column agrees with crosswalk',all(set(s['databases'].split('; '))==W[s['work']] for s in S))
# 2. flow
rec=collections.Counter(x['database'] for x in X); first_round=len(W)-len([c for c in C]); d=collections.Counter(c['decision'] for c in C); orig=collections.Counter(s['origin'] for s in S)
print('     ',dict(rec),'works',len(W),'decisions',dict(d),'origin',dict(orig))
tot=len(X); ncl=sum(v for k,v in d.items() if 'classifier' in k); nti=d['excluded on title']; nab=d['excluded on abstract']; inc2=sum(v for k,v in d.items() if k.startswith('included')); ex2=ncl+nti+nab
n2=ex2+inc2; n1=len(W)-n2; r1=orig['v10.1']; rev=n-r1-inc2; ex1=n1-r1-rev
chk('flow adds up',ex1+ex2+n==len(W),f'{n1}+{n2}')
says('flow',f'n={tot//1000} {tot%1000}' if f'n={tot//1000} {tot%1000}' in body else f'n={tot}',f'OpenAlex {rec["OpenAlex"]}',f'Semantic Scholar {rec["Semantic Scholar"]}',f'Scopus (one topic) {rec["Scopus"]}',f'removed n={tot-len(W)}',f'n={len(W)}',f'Excluded n={ex1+ex2}',f'first round {ex1}',f'second round {ex2} (classifier {ncl}, title {nti}, abstract {nab})',f'First round ({n1} works)',f'Second round ({n2} works)',f'{r1} from the first round, {inc2} from the second and {rev} reversed',f'The remaining {inc2} were included',f'{n-r1} further studies')
# 3. totals and shares
extra=[a for a in ALL if a['in_database_set']=='no']; rt=collections.Counter(a['route'] for a in extra)
chk('list of all studies = database + other',len(ALL)==n+len(extra)); chk('other routes',True,dict(rt))
says('totals',f'n={n}',f'n={len(extra)}',f'{len(ALL)} studies',f'n={len(ALL)}')
for k in sorted(cnt): says('mechanism '+k,f'({k}, n={cnt[k]})')
def wil(k,m,z=1.96): p=k/m; c=(p+z*z/2/m)/(1+z*z/m); h=z*math.sqrt(p*(1-p)/m+z*z/4/m/m)/(1+z*z/m); return round(100*(c-h)),round(100*(c+h))
a23=cnt['A2']+cnt['A3']; lo,hi=wil(a23,n); says('A2+A3',f'{pct(a23,n)}% of the coded studies ({a23} of {n}; 95% confidence interval {lo}-{hi}%)')
grp=collections.defaultdict(collections.Counter)
for s in S:
    for q in {re.search(r'G\d|P2',q)[0].replace('P2','G2') for q in s['queries'].split('; ') if re.search(r'G\d|P2',q)}: grp[q][s['mechanism'][:2]]+=1
eq={k:sum(g[k]/sum(g.values()) for g in grp.values())/len(grp) for k in cnt}; says('equal group weight',f'fall to {round(100*(eq["A2"]+eq["A3"]))}% together',f'largest group ({round(100*eq["A1"])}%)')
y=collections.Counter(int(s['year']) for s in S); rc=sum(v for k,v in y.items() if k>=2024); ea=sum(v for k,v in y.items() if k<=2017); says('years',f'from {y[2020]} in 2020 to {y[2025]} in 2025',f'{rc} of the {n} studies ({pct(rc,n)}%)',f'{ea} ({pct(ea,n)}%) in 2010-2017')
t=collections.Counter(s['type'] for s in S); says('types',f'{t["conference paper"]} studies ({pct(t["conference paper"],n)}%)',f'journal articles for {t["journal article"]} ({pct(t["journal article"],n)}%)',f'preprints for {t["preprint"]} ({pct(t["preprint"],n)}%)',f'{t["preprint"]} of the {n} coded studies are preprints')
# 4. databases
E=collections.Counter(); 
for s in S: E[frozenset(W[s['work']])]+=1
both=sum(v for k,v in E.items() if {'OpenAlex','Semantic Scholar'}<=k); oa=sum(v for k,v in E.items() if 'OpenAlex' in k and 'Semantic Scholar' not in k); s2=sum(v for k,v in E.items() if 'Semantic Scholar' in k and 'OpenAlex' not in k)
w=lambda db:sum(db in v for v in W.values()); says('databases',f'OpenAlex contributed {w("OpenAlex")} works, Semantic Scholar {w("Semantic Scholar")} and Scopus {w("Scopus")}',f'{both} of the {n} coded studies ({pct(both,n)}%)',f'{oa} for OpenAlex and {s2} for Semantic Scholar')
q2=collections.defaultdict(set)
for x in X:
    if x['query']=='P2': q2[x['database']].add(x['work_id'])
u=set().union(*q2.values()); ue=u&ids; only=(q2['Scopus']-q2['OpenAlex']-q2['Semantic Scholar'])&ids
says('same-query comparison',f'({len(u)} works, {len(ue)} coded)',f'{len(only)} of {len(ue)} coded studies'); M and chk('Table 3 lower block',f'Coded studies found & {len(q2["OpenAlex"]&ids)} & {len(q2["Semantic Scholar"]&ids)} & {len(q2["Scopus"]&ids)}' in body)
# 5. text hygiene
if not M: print(f'\n{sum(res)} of {len(res)} data checks passed'); sys.exit(not all(res))
stale={'681':r'(?<![\d.,])681(?!\d)','904':r'(?<![\d.,])904(?!\d)','3204':r'3\s?,?204','Systematic Mapping':'Systematic Mapping Review','approval claim':'All authors (have )?(read and )?approved','placeholder':r'TODO|TBD|XXX|\?\?|\[ADD','old interval':r'4\.2--34\.2'}
for k,p in stale.items():
    h=[f for f,v in T.items() if f!='references.tex' and re.search(p,v)]; chk('no stale text: '+k,not h,h)
t4=T['sec4_existing_reviews.tex']; t4=t4[t4.index('begin{longtable'):t4.index('end{longtable')]; rk=[k.strip() for l in t4.split('\n') if l.startswith('\\citet') and len(l.split(' & '))>3 for m in re.findall(r'\\citet\{([^}]+)\}',l.split(' & ')[0]) for k in m.split(',')]
chk('reviews table: no review twice, count stated',len(rk)==len(set(rk)) and f'lists {len(rk)} reviews' in body and f'{len(rk)} related reviews' in body and f'{len(rk)} other reviews' in body,len(rk))
ab=re.search(r'begin\{abstract\}(.*?)\\end\{abstract\}',T['main.tex'],re.S)[1].replace('\\noindent','').split(); chk('abstract 150-250 words',150<=len(ab)<=250,len(ab))
lab=set(re.findall(r'\\label\{([^}]+)\}',' '.join(T.values()))); ref=set(re.findall(r'\\(?:eq)?ref\{([^}]+)\}',' '.join(T.values()))); chk('all cross-references defined',ref<=lab,sorted(ref-lab)); chk('every figure and table is cited',all(l in ref for l in lab if l[:3] in('fig','tab')),[l for l in lab if l[:3] in('fig','tab') and l not in ref])
cit={k.strip() for m in re.findall(r'\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}',' '.join(T.values())) for k in m.split(',')}; bib=set(re.findall(r'\\bibitem\[.*?\]\{([^}]+)\}\n',T['references.tex'])); chk('citations = reference list',cit==bib,f'{len(cit)} cited, {len(bib)} listed')
print(f'\n{sum(res)} of {len(res)} checks passed'); sys.exit(not all(res))
