"""Recomputes every headline number of version 11 from the released CSV files and checks that the manuscript states it.
Independent of analysis_v11.py: reads only studies, screening, crosswalk and the list of all studies. Exit code 1 on any failure."""
import csv,os,re,sys,glob,collections,math
# Works in three layouts: working folder (data/), public repository or ESM_1 (data_v11/), team package (datasets/). Optional argument: the root folder.
R=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
def first(name):
    for d in('data','data_v11','datasets','search/comparison','search_materials/comparison'):
        if os.path.exists(os.path.join(R,d,name)): return os.path.join(R,d,name)
    sys.exit(f'{name} not found under {R}. Give the root folder as argument: python qa_v11.py <folder>')
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
S=rd(first('studies_v11.csv')); C=rd(first('screening_v11.csv')); X=rd(first('dedup_crosswalk.csv')); ALL=rd(first('all_studies_v11.csv'))
M=next((os.path.join(R,x) for x in('manuscript','manuscript/latex_source','manuscript_anonymised/latex_source') if os.path.exists(os.path.join(R,x,'main.tex')) or os.path.exists(os.path.join(R,x,'sec3_methodology.tex'))),None)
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
says('flow',f'n={tot//1000} {tot%1000}' if f'n={tot//1000} {tot%1000}' in body else f'n={tot}',f'OpenAlex {rec["OpenAlex"]}',f'Semantic Scholar {rec["Semantic Scholar"]}',f'Scopus (one topic) {rec["Scopus"]}',f'removed n={tot-len(W)}',f'n={len(W)}',f'Excluded n={ex1+ex2}',f'first round {ex1}',f'second round {ex2} (classifier {ncl}, title {nti}, abstract {nab})',f'First round ({n1} works)',f'Second round ({n2} works)',f'This gave {r1} studies; {({5:"five"}).get(rev,rev)} further exclusions were reversed',f'In total {inc2} works of the second round were included',f'For the {n-r1} studies added in the second round')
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
# 4b. check of 174 works by two authors
Q=rd(first('author_check_174.csv'))
def kp(p):
    m=len(p); o=sum(a==b for a,b in p)/m; c,d=(collections.Counter(x[i] for x in p) for i in(0,1)); e=sum(c[k]*d[k] for k in c)/m/m; return pct(sum(a==b for a,b in p),m),f'{(o-e)/(1-e):.2f}',m
iA,iB,iK=(lambda q:q['author_a_include']),(lambda q:q['author_b_include']),(lambda q:q['assistant_include'])
w1=kp([(iA(q),iB(q)) for q in Q]); w2=kp([(q['author_a_mechanism'],q['author_b_mechanism']) for q in Q if q['author_a_mechanism'] and q['author_b_mechanism']]); w3,w4=(kp([(f(q),iK(q)) for q in Q]) for f in(iA,iB)); w5,w6=(kp([(q[f'author_{z}_mechanism'],q['assistant_mechanism']) for q in Q if q[f'author_{z}_include']=='yes'==iK(q) and q[f'author_{z}_mechanism']]) for z in 'ab')
says('check by two authors',f'sample of {len(Q)} works on title and abstract, {sum(q["stratum"][:2]=="r2" for q in Q)} from the second round and {sum(q["stratum"][:2]=="r1" for q in Q)} from the first',f'eligibility for {w1[0]}% of the works (\\kappa={w1[1]};',f'mechanism for {w2[0]}% of the {w2[2]} works that both included (\\kappa={w2[1]};',f'eligibility for {w3[0]}% and {w4[0]}% (\\kappa={w3[1]} and {w4[1]})',f'mechanism for {w5[0]}% and {w6[0]}% (\\kappa={w5[1]} and {w6[1]})')
chk('no included study rejected by both, four excluded works accepted by both',(sum(iA(q)==iB(q)=='no' and iK(q)=='yes' for q in Q),sum(iA(q)==iB(q)=='yes' and iK(q)=='no' for q in Q))==(0,4))
# 5. text hygiene
if not M: print(f'\n{sum(res)} of {len(res)} data checks passed'); sys.exit(not all(res))
stale={'681':r'(?<![\d.,])681(?!\d)','904':r'(?<![\d.,])904(?!\d)','3204':r'3\s?,?204','Systematic Mapping':'Systematic Mapping Review','placeholder':r'TODO|TBD|XXX|\?\?|\[ADD','old interval':r'4\.2--34\.2'}
ap=[f for f,v in T.items() for _ in re.findall('All authors (?:have )?(?:read and )?approved',v)]; chk('approval statement once, in the declarations',ap==['declarations.tex'],ap)
for k,p in stale.items():
    h=[f for f,v in T.items() if f!='references.tex' and re.search(p,v)]; chk('no stale text: '+k,not h,h)
chk('number of related reviews is the same wherever it is stated',set(re.findall(r'(\d+) (?:other |related )reviews',body))=={'34'},set(re.findall(r'(\d+) (?:other |related )reviews',body)))
E4=os.path.join(R,'submission/esm4/ESM_4_supplementary_tables.tex')
if os.path.exists(E4):
    t4=open(E4,encoding='utf-8').read(); t4=t4[t4.index('The 34 related reviews and tutorials compared'):]; t4=t4[:t4.index('end{longtable')]; rk=[k.strip() for l in t4.split('\n') if l.startswith('\\citet') and len(l.split(' & '))>3 for m in re.findall(r'\\citet\{([^}]+)\}',l.split(' & ')[0]) for k in m.split(',')]; chk('Table S3 lists 34 reviews, none twice',len(rk)==len(set(rk))==34,len(rk))
C3=next((os.path.join(R,x) for x in('data_v11/citation_round3_decisions.csv','search/citation_round3_decisions.csv','search_materials/citation_round3/citation_round3_decisions.csv') if os.path.exists(os.path.join(R,x))),None)
if C3: c3=rd(C3); z=collections.Counter(r['decision'] for r in c3); says('repeated citation search',f'{len(c3)} were new',f"{z['eligible']} met the criteria"); chk('eligible works of the third search are in the list of all studies',z['eligible']==sum('third search' in a['route'] for a in ALL))
chk('no unfilled marker',not any('%%' in v for k,v in T.items() if k!='main.tex'))
ab=re.search(r'begin\{abstract\}(.*?)\\end\{abstract\}',T['main.tex'],re.S)[1].replace('\\noindent','').split(); chk('abstract 150-250 words',150<=len(ab)<=250,len(ab))
lab=set(re.findall(r'\\label\{([^}]+)\}',' '.join(T.values()))); ref=set(re.findall(r'\\(?:eq)?ref\{([^}]+)\}',' '.join(T.values()))); chk('all cross-references defined',ref<=lab,sorted(ref-lab)); chk('every figure and table is cited',all(l in ref for l in lab if l[:3] in('fig','tab')),[l for l in lab if l[:3] in('fig','tab') and l not in ref])
cit={k.strip() for m in re.findall(r'\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}',' '.join(T.values())) for k in m.split(',')}; bib=set(re.findall(r'\\bibitem\[.*?\]\{([^}]+)\}\n',T['references.tex'])); chk('citations = reference list',cit==bib,f'{len(cit)} cited, {len(bib)} listed')
# 6. the separate flow-diagram file (used by the Word version and by the journal) must show the same numbers as the text
import shutil,subprocess,tempfile
if shutil.which('pdftotext') and os.path.exists(os.path.join(M,'Fig3.pdf')):
    TF=os.path.join(tempfile.mkdtemp(),'f.pdf'); shutil.copy(os.path.join(M,'Fig3.pdf'),TF)   # short path: pdftotext fails on long Windows paths
    g=set(re.findall(r'\d+',re.sub(r'(?<=\d)[\s\u2009]+(?=\d{3}\b)','',subprocess.run(['pdftotext','-raw',TF,'-'],capture_output=True).stdout.decode('utf-8','ignore')))); need={str(v) for v in(tot,tot-len(W),len(W),ex1+ex2,ex1,ex2,ncl,nti,nab,n,len(ALL),len(extra),*rec.values())}
    chk('Fig3.pdf shows the current flow numbers',need<=g,sorted(need-g))
else: print('SKIP Fig3.pdf check (pdftotext or the figure is missing)')
print(f'\n{sum(res)} of {len(res)} checks passed'); sys.exit(not all(res))
